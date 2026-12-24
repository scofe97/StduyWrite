# 04-02 §3 — 단일 입력 FIFO(HOL 막힘)와 목적지별 가상 출력 큐 VOQ(우회 통과)의 상하 비교 흐름.
# 같은 입력 패킷 B1(→출력 1)·B2(→출력 2)가 들어왔을 때, 단일 FIFO 에서는 B2 가 B1 뒤에 묶이지만
# VOQ 에서는 출력별 큐로 분리되어 B2 가 유휴 출력 2로 즉시 건너간다.
# 타입 스펙: type-swimlane — 기존 방식과 개선 방식 두 수평 트랙으로 인계 경로와 우회 메커니즘을 대조한다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, WARN, BAD, PAPER, PAPER2, RULE, KR, MONO

W, H = 1000, 588
LX, LR = 160, 976

d = D(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §3",
      "목적지별 VOQ로 B2가 유휴 출력 2를 통과합니다",
      "같은 패킷 B1(출력 1행)과 B2(출력 2행)가 도착할 때, 단일 FIFO 입력 큐에서는 B2가 B1 뒤에 막히지만 "
      "목적지별 가상 출력 큐(VOQ)에서는 출력 2용 큐가 따로 있어 B2가 곧장 통과한다.",
      "시작: 입력 2에 B1(→출력 1)·B2(→출력 2) 도착 · 출력 1은 A1 수신 중, 출력 2는 유휴")

# ── 상단 트랙: 기존 단일 FIFO (y = 108..264) ──
T1Y, T1H = 108, 156
d.line(LX, T1Y, LR, T1Y, RULE, 0.9)
d.t(16, T1Y + 62, "기존 방식", 14, BAD, KR, "start", 600)
d.t(16, T1Y + 84, "단일 FIFO 큐", 13, SOFT, KR, "start")

# 단일 FIFO 상자
FQX, FQY, FQW, FQH = 188, T1Y + 34, 240, 76
d.box(FQX, FQY, FQW, FQH, PAPER2, RULE, 1.0, 6)
d.t(FQX + FQW / 2, FQY - 10, "입력 2 단일 큐 (FCFS)", 13, MUTED, KR)
d.tone(FQX + 16, FQY + 16, 92, 44, BAD, 4, "16", 1.2)
d.t(FQX + 62, FQY + 36, "B2", 13, BAD, MONO, "middle", 600)
d.t(FQX + 62, FQY + 52, "→ 출력 2", 13, SOFT, KR)
d.tone(FQX + 128, FQY + 16, 96, 44, WARN, 4, "16", 1.2)
d.t(FQX + 176, FQY + 36, "B1", 13, WARN, MONO, "middle", 600)
d.t(FQX + 176, FQY + 52, "→ 출력 1", 13, SOFT, KR)

# 상단 출력 포트 2개
OX, OW, OH = 804, 156, 48
O1Y1, O2Y1 = T1Y + 20, T1Y + 88
d.box(OX, O1Y1, OW, OH, PAPER2, WARN, 1.1, 6)
d.t(OX + OW / 2, O1Y1 + 20, "출력 포트 1", 13, INK, KR, "middle", 600)
d.t(OX + OW / 2, O1Y1 + 38, "A1 수신 중", 13, WARN, KR)
d.box(OX, O2Y1, OW, OH, PAPER2, RULE, 1.0, 6)
d.t(OX + OW / 2, O2Y1 + 20, "출력 포트 2", 13, MUTED, KR, "middle", 600)
d.t(OX + OW / 2, O2Y1 + 38, "유휴 (대기)", 13, SOFT, KR)

# 상단 경로 1 (B1 경합 막힘) · 2 (B2 HOL 정지)
d.path(f"M {FQX + FQW + 6} {FQY + 38} L {568} {FQY + 38} L {568} {O1Y1 + 24} L {OX - 28} {O1Y1 + 24}",
       WARN, 1.5, m="warn", dash="5 4")
d.line(OX - 20, O1Y1 + 18, OX - 8, O1Y1 + 30, WARN, 2.0)
d.line(OX - 20, O1Y1 + 30, OX - 8, O1Y1 + 18, WARN, 2.0)
d.t(676, O1Y1 + 14, "1 B1 출력 1 경합 막힘", 13, WARN, KR, "middle", 600)

d.path(f"M {FQX + 62} {FQY + FQH + 4} L {FQX + 62} {T1Y + 140} L {OX - 8} {T1Y + 140} L {OX - 8} {O2Y1 + 24}",
       BAD, 1.5, m="bad", dash="4 4")
d.t(584, T1Y + 128, "2 B2가 B1 뒤에서 정지 (HOL)", 13, BAD, KR, "middle", 600)

# ── 하단 트랙: 개선 가상 출력 큐 VOQ (y = 284..484) ──
T2Y, T2H = 284, 200
d.line(LX, T2Y, LR, T2Y, RULE, 0.9)
d.t(16, T2Y + 84, "개선 방식", 14, OK, KR, "start", 600)
d.t(16, T2Y + 106, "목적지별 VOQ", 13, ACC, KR, "start", 600)

# VOQ 2개 (입력 2 내부 분리)
VX, VW, VH = 188, 240, 56
V1Y, V2Y = T2Y + 28, T2Y + 116
d.box(VX, V1Y, VW, VH, PAPER2, WARN, 1.1, 6)
d.t(VX + 14, V1Y + 33, "VOQ(→출력1)", 13, WARN, KR, "start", 600)
d.tone(VX + 144, V1Y + 12, 82, 32, WARN, 4, "16", 1.1)
d.t(VX + 185, V1Y + 33, "B1 대기", 13, WARN, KR, "middle", 600)

# Focal 1곳: VOQ(→출력2) 분리 상자
d.tone(VX, V2Y, VW, VH, ACC, 6, "14", 1.5)
d.t(VX + 14, V2Y + 33, "VOQ(→출력2)", 13, ACC, KR, "start", 600)
d.tone(VX + 144, V2Y + 12, 82, 32, OK, 4, "18", 1.2)
d.t(VX + 185, V2Y + 33, "B2 선두", 13, OK, KR, "middle", 600)

# 매칭 스케줄러 상자 (양 VOQ 행을 모두 포괄하는 높이)
MX, MY, MW, MH = 532, T2Y + 44, 152, 112
d.box(MX, MY, MW, MH, PAPER2, RULE, 1.1, 6)
d.t(MX + MW / 2, MY + 48, "짝짓기 스케줄러", 13, INK, KR, "middle", 600)
d.t(MX + MW / 2, MY + 72, "매 슬롯 매칭", 13, SOFT, KR)

# 하단 출력 포트 2개
O1Y2, O2Y2 = T2Y + 32, T2Y + 120
d.box(OX, O1Y2, OW, OH, PAPER2, WARN, 1.1, 6)
d.t(OX + OW / 2, O1Y2 + 20, "출력 포트 1", 13, INK, KR, "middle", 600)
d.t(OX + OW / 2, O1Y2 + 38, "A1 수신 중", 13, WARN, KR)
d.tone(OX, O2Y2, OW, OH, OK, 6, "14", 1.3)
d.t(OX + OW / 2, O2Y2 + 20, "출력 포트 2", 13, OK, KR, "middle", 600)
d.t(OX + OW / 2, O2Y2 + 38, "B2 즉시 수신", 13, OK, KR)

# 하단 경로: B1 대기 (점선 WARN) · 3 VOQ 분리 → 4 출력 2 매칭 통과 (실선 OK)
d.path(f"M {VX + VW + 6} {V1Y + 28} L {MX - 8} {V1Y + 28}", WARN, 1.3, m="warn", dash="5 4")
d.t((VX + VW + MX) / 2, V1Y + 16, "출력 1 대기", 13, WARN, KR)

d.path(f"M {VX + VW + 6} {V2Y + 28} L {MX - 8} {V2Y + 28}", OK, 1.5, m="ok")
d.t((VX + VW + MX) / 2, V2Y + 14, "3 VOQ 분리", 13, ACC, KR, "middle", 600)

d.path(f"M {MX + MW + 6} {O2Y2 + 24} L {OX - 8} {O2Y2 + 24}", OK, 1.6, m="ok")
d.t((MX + MW + OX) / 2, O2Y2 + 10, "4 B2 통과", 13, OK, KR, "middle", 600)

d.line(LX, T2Y + T2H, LR, T2Y + T2H, RULE, 0.9)
d.t(20, 514, "VOQ 비용: 입력 N × 출력 N = 총 N²개 큐 · 매 슬롯 입력-출력 짝짓기 (iSLIP 등)", 13, MUTED, KR, "start")

d.legend(H - 44, [("VOQ 목적지 분리", ACC), ("B2 우회 통과", OK), ("출력 1 경합 대기", WARN), ("단일 FIFO HOL 정지", BAD)])
d.save("04-02.voq-comparison.svg")
