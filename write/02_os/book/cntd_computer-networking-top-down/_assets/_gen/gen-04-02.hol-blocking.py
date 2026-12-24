# 04-02 §3 — HOL 블로킹. 두 입력 큐의 맨 앞 패킷이 같은 출력으로 가면 하나가 막히고,
# 막힌 큐의 두 번째 패킷이 자기 출력이 비어 있는데도 함께 기다린다.
# 타입 스펙: type-swimlane — 행마다 한 입력 포트, 레인을 건너는 화살표가 패브릭 인계다. 막힌 뒤 패킷에 강조색.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, WARN, PAPER2, RULE, KR, MONO

W, H = 1000, 588
LX, LR = 164, 968
LANES = [("입력 큐 1", "FIFO · 앞쪽 →", 128), ("입력 큐 2", "FIFO · 앞쪽 →", 272)]
LH = 128
PW, PH = 96, 48

d = D(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §3",
      "자기 출구가 비어 있는데도 앞 패킷에 막힙니다",
      "두 입력 큐의 맨 앞 패킷 A1과 B1이 같은 출력 포트 1을 노려 B1이 막히고, 그 뒤에 선 B2까지 출력 포트 2가 비어 있는데도 함께 멈춘다.",
      "막힌 것은 앞 패킷 B1인데 출력 2로 갈 B2까지 함께 기다립니다")

for name, sub, y in LANES:
    d.line(LX, y, LR, y, RULE, 0.8)
    d.t(16, y + 54, name, 13, INK, KR, "start", 600)
    d.t(16, y + 76, sub, 13, SOFT, KR, "start")
d.line(LX, LANES[-1][2] + LH, LR, LANES[-1][2] + LH, RULE, 0.8)


def pkt(cx, cy, lab, dst, c=MUTED, focal=False):
    if focal:
        d.tone(cx - PW / 2, cy - PH / 2, PW, PH, c, 5, "14", 1.4)
    else:
        d.box(cx - PW / 2, cy - PH / 2, PW, PH, PAPER2, c, 1.0, 5)
    d.t(cx, cy - 4, lab, 13, c if focal else INK, MONO, "middle", 600)
    d.t(cx, cy + 16, dst, 13, SOFT, KR)


Y1, Y2 = LANES[0][2] + LH / 2, LANES[1][2] + LH / 2
pkt(332, Y1, "A1", "→ 출력 1", OK, True)
pkt(224, Y1, "A2", "→ 출력 2")
d.t(224, Y1 + 42, "A1 뒤 대기", 13, SOFT, KR)

pkt(332, Y2, "B1", "→ 출력 1", WARN, True)
pkt(224, Y2, "B2", "→ 출력 2", ACC, True)

OX, OW, OH = 796, 168, 64
OY = [Y1, Y2]
for i, y in enumerate(OY):
    c = OK if i == 0 else MUTED
    d.box(OX - OW / 2, y - OH / 2, OW, OH, PAPER2, c, 1.2, 6)
    d.t(OX, y - 4, f"출력 포트 {i + 1}", 13, c, KR, "middle", 600)
    d.t(OX, y + 18, "비어 있음" if i else "A1 수신 중", 13, SOFT, KR)

# A1 → 출력 1 통과
d.path(f"M {332 + PW / 2 + 6} {Y1 - 8} L {OX - OW / 2 - 8} {Y1 - 8}", OK, 1.5, m="ok")
d.t((386 + OX - OW / 2) / 2, Y1 - 20, "패브릭 통과", 13, OK, KR, "middle", 600)

# B1 → 출력 1 경합·충돌 (출력 1 왼쪽 경계까지 직교 연결 + × 표식)
CX, CY = OX - OW / 2 - 28, Y1 + 14
d.path(f"M {332 + PW / 2 + 6} {Y2} L {564} {Y2} L {564} {CY} L {CX - 10} {CY}", WARN, 1.5, m="warn", dash="5 4")
d.line(CX - 6, CY - 6, CX + 6, CY + 6, WARN, 2.0)
d.line(CX - 6, CY + 6, CX + 6, CY - 6, WARN, 2.0)
d.t(584, Y2 - 12, "출력 1 경합 충돌", 13, WARN, KR, "start", 600)

# B2 → 출력 2 비어 있는데 막힘
d.path(f"M {224} {Y2 + PH / 2 + 6} L {224} {Y2 + 54} L {OX - OW / 2 - 8} {Y2 + 54} L {OX - OW / 2 - 8} {Y2 + 12}",
       ACC, 1.5, m="acc", dash="4 4")
d.t(448, Y2 + 44, "출력 2 비어 있음 · B1 뒤 HOL 대기", 13, ACC, KR, "middle", 600)

# 하단 요약 (13px 이상 · 귀속과 조건 정확히 명시)
d.t(20, 444, "단일 FIFO · N→∞ · 고정 길이 셀 · 균등 도착 → 처리량 상한 2−√2 ≈ 58.6%",
    13, MUTED, KR, "start")
d.t(20, 472, "근거: Karol·Hluchyj·Morgan 1987 (McKeown 1999 인용 [16]) · 해법: 가속 · VOQ",
    13, SOFT, KR, "start")

d.legend(H - 44, [("출구 비었는데 막힘 (HOL)", ACC), ("출력 1 경합 패배", WARN), ("출력 1 통과", OK)])
d.save("04-02.hol-blocking.svg")
