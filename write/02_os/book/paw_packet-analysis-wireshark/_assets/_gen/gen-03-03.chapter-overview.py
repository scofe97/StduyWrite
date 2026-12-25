# 03-03 실습 편 전체 지도 — 묶음 A(연결의 생애·고아 소켓)·묶음 B(RST·DROP·재전송)·판독 검증 흐름.
# 타입 스펙: type-flowchart — 타원(시작) → 사각형(묶음 A) → 마름모(실패 조건 분기, focal) → 사각형(RST / DROP) → 사각형(판독 검증).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, BAD, INFO, MUTED, INK, PAPER2, RULE, KR, MONO


def kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


class Flow(D):
    def oval(s, cx, y, w, h, txt, c=INFO):
        s.o.append(
            f'<rect x="{cx - w / 2}" y="{y}" width="{w}" height="{h}" rx="20" '
            f'fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>'
        )
        s.t(cx, y + h / 2 + 5, txt, 13, c, kr(txt), "middle", 600)

    def diamond(s, cx, y, hw, hh, txt, focal=False):
        cy, c = y + hh, (ACC if focal else INK)
        fill = f"{ACC}14" if focal else PAPER2
        s.o.append(
            f'<polygon points="{cx},{y} {cx + hw},{cy} {cx},{y + 2 * hh} {cx - hw},{cy}" '
            f'fill="{fill}" stroke="{c}" stroke-width="{1.4 if focal else 1.1}"/>'
        )
        s.t(cx, cy + 5, txt, 13, c, kr(txt), "middle", 600)


W, H = 880, 616
d = Flow(
    W, H,
    "PACKET ANALYSIS WITH WIRESHARK · 03-03 OVERVIEW",
    "실습 흐름 · 연결 생애에서 실패·판독까지",
    "컨테이너 2대(:8082)에서 묶음 A(a1~a3, 7개)로 40ms 지연 ACK 창과 60초 고아 소켓을 확인하고, "
    "묶음 B(b4~b6b, 4개)로 닫힌 포트 RST·SO_LINGER 0·OUTPUT DROP SYN 재전송을 실측한 뒤 중복 캡처를 분리한다.",
    "각 묶음이 남기는 pcap 파일과 핵심 실측값을 순서대로 잇습니다",
)

CX = 440
LX, RX = 232, 648

# 시작
d.oval(CX, 96, 444, 40, "시작: docker compose up · tcp-server :8082", INFO)
d.arrow([(CX, 136), (CX, 172)], MUTED, "ar", 1.4)

# 1 묶음 A
d.tone(56, 172, 768, 72, INFO, 6)
d.t(CX, 200, "1 묶음 A · 연결의 생애 (a1~a3 · 7개 캡처)", 13, INFO, KR, "middle", 600)
d.t(CX, 224, "a1(3.1ms · 3세그먼트) · a2b~a2e(60초 고아 → ACK/RST) · a3(42.7ms · 20초 대기)", 12, MUTED, KR)
d.arrow([(CX, 244), (CX, 280)], MUTED, "ar", 1.4)

# 2 묶음 B 분기 (focal 1곳)
d.diamond(CX, 280, 152, 36, "2 묶음 B · 실패 조건", focal=True)

# 2a RST 경로 (왼쪽)
d.arrow([(CX - 152, 316), (LX, 316), (LX, 372)], MUTED, "ar", 1.4)
d.t(CX - 164, 308, "미기동 · --abort", 12, MUTED, KR, "end", 600)
d.tone(40, 372, 384, 68, BAD, 6)
d.t(LX, 398, "2a RST 즉각 종료 (b4 · b5)", 13, BAD, KR, "middle", 600)
d.t(LX, 422, "b4(0.24ms RST,ACK) · b5(4.50ms SO_LINGER 0)", 12, MUTED, KR)

# 2b DROP 경로 (오른쪽)
d.arrow([(CX + 152, 316), (RX, 316), (RX, 372)], MUTED, "ar", 1.4)
d.t(CX + 164, 308, "OUTPUT DROP", 12, MUTED, MONO, "start", 600)
d.tone(456, 372, 384, 68, WARN, 6)
d.t(RX, 398, "2b 차단·SYN 재전송 (b6 · b6b)", 13, WARN, KR, "middle", 600)
d.t(RX, 422, "b6(--dport 무효) · b6b(--sport DROP · 9회 재전송)", 12, MUTED, KR)

# 3 판독 검증 (합류)
d.arrow([(LX, 440), (LX, 476)], MUTED, "ar", 1.4)
d.arrow([(RX, 440), (RX, 476)], MUTED, "ar", 1.4)
d.tone(56, 476, 768, 68, OK, 6)
d.t(CX, 502, "3 판독 검증 · 중복 캡처와 실제 재전송 분리 (§6)", 13, OK, KR, "middle", 600)
d.t(CX, 526, "동일 ip.id·<1ms(중복) vs 증가 ip.id·TSval·≥200ms RTO(실제 재전송)", 12, MUTED, KR)

d.legend(568, [
    ("연결 생애", INFO),
    ("실패 분기", ACC),
    ("RST 종료", BAD),
    ("DROP 재전송", WARN),
    ("판독 검증", OK),
])
d.save("03-03.chapter-overview.svg")
