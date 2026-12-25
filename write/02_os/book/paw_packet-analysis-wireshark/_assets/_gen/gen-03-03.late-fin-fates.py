# 03-03 §3 — 서버가 먼저 닫고 고아가 된 뒤, 클라이언트의 FIN 이 언제 오느냐로 갈리는 세 갈래.
# 타입 스펙: type-sequence — 클라이언트·서버 두 레인의 시간순 메시지 교환.
#           좌측 거터(x=20..228)에 구획 제목을 분리해 레일 점선과 겹치지 않게 하고,
#           Band A(a2b 단일 기준)·Band B(a2c 둘째 연결, 단독 ACK 포함)·Band C(a2e, 단독 ACK + 60초 소멸 경계 focal)를
#           실측 프레임 번호·시각으로 대조한다. Seq.msg 의 MONO 하드코딩은 서브클래스로 감싼다.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, OK, BAD, INFO, PAPER, PAPER2, RULE, KR, MONO


def _kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


def _w(t, size=12):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in str(t)) + 24


class SeqKR(Seq):
    def lanes_custom(s, items, y0=104, lane_w=208):
        s.LX = {}
        for nm, sub, cx in items:
            s.LX[nm] = cx
            s.box(cx - lane_w / 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            s.t(cx, y0 + 20, nm, 13, INK, KR, "middle", 600)
            s.t(cx, y0 + 38, sub, 12, MUTED, _kr(sub))
        s.lane_top = y0 + 44

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dd} {y} L {x2 - 12 * dd} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 9, label, 12, c, _kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 12, MUTED, _kr(sub))

    def pill(s, cx, y, txt, c, focal=False):
        w = _w(txt, 12)
        fill = f"{c}18" if focal else f"{c}22"
        sw = 1.4 if focal else 1.1
        # 레일 점선이 칩 글자를 통과하지 않게 배경 PAPER 를 먼저 깔고 칩을 올린다
        s.o.append(f'<rect x="{cx - w / 2}" y="{y - 12}" width="{w}" height="24" rx="12" fill="{PAPER}"/>')
        s.o.append(
            f'<rect x="{cx - w / 2}" y="{y - 12}" width="{w}" height="24" rx="12" '
            f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
        )
        s.t(cx, y + 4, txt, 12, c, _kr(txt), "middle", 600)


W, H = 900, 924
d = SeqKR(
    W, H,
    "PACKET ANALYSIS WITH WIRESHARK · 03-03 §3",
    "뒤늦은 FIN 의 세 갈래",
    "서버가 먼저 닫아 고아가 된 소켓은 tcp_fin_timeout(60초)을 센다. "
    "A(a2b)는 끝내 닫지 않아 60초 뒤 0장으로 소멸하고, B(a2c)는 33.08초 뒤 정상 ACK 를 받으며, "
    "C(a2e)는 60초 소멸 뒤 86.00초(85.995초)에 온 FIN 에 ack=0 RST 로 답한다.",
    "기준 시각은 캡처 0초가 아니라 각 연결의 서버 FIN 입니다",
)

# 레인을 오른쪽(368, 760)으로 배치해 좌측 거터(20..244)에 구획 제목을 완전히 분리한다
d.lanes_custom([
    ("클라이언트", "tcp-client", 368),
    ("서버", "tcp-server :8082", 760),
], y0=104, lane_w=208)
d.rails(848)

# ── A: 끝내 닫지 않음 (a2b 단일 기준)
d.t(20, 192, "A · 끝내 닫지 않음", 13, INK, KR, "start", 600)
d.t(20, 212, "a2b-fin-wait2.pcap", 12, MUTED, MONO, "start")
d.t(20, 232, "7프레임 (포트 57944)", 12, MUTED, KR, "start")

d.msg("서버", "클라이언트", "A1 f6 FIN, ACK", 196, INFO, "info", sub="t=0.003s · 서버 선종료")
d.msg("클라이언트", "서버", "A2 f7 ACK", 248, MUTED, "ar", dash="5 3", sub="t=0.044s · +40.6ms · FIN_WAIT_2 시작")
d.pill(760, 296, "A3 60초 만료 · 소켓 소멸 · 0장", BAD)

d.line(20, 332, W - 24, 332, RULE, 0.8, "4 6")

# ── B: 60초 이내 닫음 (a2c 둘째 연결)
d.t(20, 368, "B · 60초 이내 닫음", 13, OK, KR, "start", 600)
d.t(20, 388, "a2c-late-fin.pcap", 12, MUTED, MONO, "start")
d.t(20, 408, "둘째 연결 (포트 38954)", 12, MUTED, KR, "start")

d.msg("서버", "클라이언트", "B1 f16 FIN, ACK", 372, INFO, "info", sub="t=32.700s")
d.msg("클라이언트", "서버", "B2 f17 ACK", 424, MUTED, "ar", dash="5 3", sub="t=32.742s · +41.6ms · FIN_WAIT_2 시작")
d.msg("클라이언트", "서버", "B3 f18 FIN, ACK", 476, OK, "ok", sub="t=65.781s · 서버 FIN 후 33.08초")
d.msg("서버", "클라이언트", "B4 f19 ACK", 528, OK, "ok", dash="5 3", sub="t=65.781s · 정상 확인 · TIME_WAIT")

d.line(20, 568, W - 24, 568, RULE, 0.8, "4 6")

# ── C: 60초 초과 닫음 (a2e)
d.t(20, 604, "C · 60초 초과 닫음", 13, BAD, KR, "start", 600)
d.t(20, 624, "a2e-orphan.pcap", 12, MUTED, MONO, "start")
d.t(20, 644, "9프레임 (포트 48946)", 12, MUTED, KR, "start")

d.msg("서버", "클라이언트", "C1 f6 FIN, ACK", 608, INFO, "info", sub="t=0.003s")
d.msg("클라이언트", "서버", "C2 f7 ACK", 660, MUTED, "ar", dash="5 3", sub="t=0.046s · +42.8ms · FIN_WAIT_2 시작")

# 60초 만료 경계선 (focal 1곳) — 알약 좌우로 나눠 그려 글자·선 닿음 회피
pill_txt = "60초 만료 · 서버 TCB 소멸 · 프레임 0장"
pw = _w(pill_txt, 12)
d.line(264, 712, 564 - pw / 2 - 4, 712, ACC, 1.2, "6 4")
d.line(564 + pw / 2 + 4, 712, 864, 712, ACC, 1.2, "6 4")
d.pill(564, 712, pill_txt, ACC, focal=True)

d.msg("클라이언트", "서버", "C3 f8 FIN, ACK", 764, MUTED, "ar", sub="t=85.998s · 서버 FIN 후 86.00초(85.995s)")
d.msg("서버", "클라이언트", "C4 f9 RST", 816, BAD, "bad", sub="t=85.999s · seq=31 · ack=0 (연결 없음)")

d.legend(872, [
    ("FIN 시작", INFO),
    ("단독 ACK·늦은 FIN", MUTED),
    ("60초 만료 경계", ACC),
    ("정상 확인", OK),
    ("소멸·RST", BAD),
])
d.save("03-03.late-fin-fates.svg")
