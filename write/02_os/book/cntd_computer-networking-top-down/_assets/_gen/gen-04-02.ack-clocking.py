# 04-02 §5 버퍼블로트 — ACK 클록킹의 정상 상태 흐름.
# 가정: 윈도 25개 고정 · 기준 RTT 400 ms · 병목 전송 20 ms/패킷 (BDP 20개) → 정상 상태 큐 5개(+100 ms) · 관측 RTT 500 ms.
# 타입 스펙: type-sequence — 참여자 넷 사이의 시간순 메시지 교환.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, OK, INFO, PAPER2, RULE, KR, MONO

W, H = 1000, 616


def _kr(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


class SeqKR(Seq):
    """Seq 의 레인·메시지·상태에 한글 13px 스택을 적용한다."""
    def lanes(s, names, y0=132, lane_w=196):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 13, INK, KR, "middle", 600)
            s.t(x, y0 + 40, sub, 13 if _kr(sub) == KR else 12, MUTED, _kr(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        dxn = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dxn} {y} L {x2 - 12 * dxn} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 9, label, 13, c, _kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 13, MUTED, _kr(sub))

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = sum(13.0 if "가" <= ch <= "힣" else 7.5 for ch in str(txt)) + 22
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
                   f'fill="{c}22" stroke="{c}" stroke-width="1.2"/>')
        s.t(x, y + 5, txt, 13, c, _kr(txt), "middle", 600)


d = SeqKR(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §5",
          "하나가 나가면 ACK가 새 패킷 하나를 불러들입니다",
          "고정 윈도 25개 조건에서 가정용 라우터 출력 큐에서 세그먼트 하나가 나가고 앞서 보낸 패킷의 ACK가 20 ms마다 돌아와 "
          "새 세그먼트 하나를 다시 큐에 넣으므로, 손실 없이 큐 5개와 관측 RTT 500 ms가 고정된다.",
          "나간 만큼 들어와 큐 길이 5개(+100 ms)가 유지됩니다")

# 상단 가정 띠
d.box(24, 88, 928, 32, PAPER2, RULE, 0.9, 5)
d.t(488, 109, "가정: 윈도 25개 고정 · 기준 RTT 400 ms · 전송 20 ms/패킷 · BDP = 400 ms × (1개 ÷ 20 ms) = 20개",
    13, MUTED, KR, "middle", 600)

d.lanes([
    ("TCP 송신자", "윈도 25개 고정"),
    ("가정 라우터 큐", "출력 버퍼"),
    ("병목 링크", "20 ms / 패킷"),
    ("원격 서버", "ACK 응답"),
], y0=132, lane_w=192)
d.rails(496)

# 정상 상태 한 바퀴 (1~4 순서)
d.state("가정 라우터 큐", "큐 5개 (+100 ms)", 202, ACC)

d.msg("가정 라우터 큐", "병목 링크", "1 세그먼트 1개 송출", 248, OK, "ok", sub="큐 5 → 4")
d.msg("병목 링크", "원격 서버", "2 서버까지 전달", 296, MUTED, "ar", sub="링크 전송에 20 ms")
d.msg("원격 서버", "TCP 송신자", "3 ACK 회신 (20 ms마다)", 348, INFO, "info", sub="앞선 패킷 ACK · RTT 400 ms")
d.msg("TCP 송신자", "가정 라우터 큐", "4 새 세그먼트 1개 투입", 400, ACC, "acc", sub="큐 4 → 5")

d.state("가정 라우터 큐", "큐 5개 유지", 452, ACC)

# 하단 기준 RTT vs 관측 RTT 구분 박스 (유일한 focal 요약 박스)
d.tone(172, 504, 632, 52, ACC, 6, "14", 1.4)
d.t(488, 526, "정상 상태 큐 = 고정 윈도 25 − BDP 20 = 5개 · +100 ms 지연", 13, ACC, KR, "middle", 600)
d.t(488, 546, "기준 RTT 400 ms (큐 0) · 관측 RTT 500 ms (기준 400 + 큐 100 ms)", 13, INK, KR, "middle")

d.legend(H - 44, [("큐에서 송출", OK), ("ACK 회신", INFO), ("ACK가 부른 투입 · 큐 5개 유지", ACC)])
d.save("04-02.ack-clocking.svg")
