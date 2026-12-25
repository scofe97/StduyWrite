# 13-03 §4 — north/south(Gateway) vs east/west GAMMA(Service Frontend -> Backend) 경로 비교
# 타입 스펙: type-flowchart
# 외부 남북 트래픽과 클러스터 내부 동서 GAMMA 트래픽에서 parentRefs 진입점이 Gateway 에서 Service Frontend 로 바뀌는 흐름을 상하 트랙으로 대조한다.
# 모든 좌표는 4의 배수이며, viewBox 폭 920 으로 본문 가독성을 유지한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 480
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-03",
    "남북 Gateway 경로와 동서 GAMMA 경로 비교",
    "north/south 트래픽은 parentRefs 에 Gateway 를 두고, east/west GAMMA 트래픽은 Service Frontend 를 진입점으로 삼아 백엔드 v1 과 v2 로 분할하는 흐름을 비교합니다.",
    lead="parentRefs 는 진입점 선언이므로, 동서 통신에서는 Gateway 대신 Service Frontend 에 Route 를 붙입니다",
)

# 시작 트리거
d.tone(24, 88, 232, 28, INFO, r=14, op="14", sw=1.1)
d.t(140, 106, "시작: HTTP 요청 진입 경로 분기", 12, INFO, KR, "middle", 600)

# Track A: North/South
d.box(24, 132, 872, 112, PAPER, RULE, 0.9, 8)
d.t(40, 154, "A. 남북 경로 · parentRefs: Gateway", 12, MUTED, KR, "start", 600)

# A 노드들 (y=168, h=56, cy=196)
d.box(40, 168, 132, 56, PAPER2, INFO, 1.1, 18)
d.t(106, 192, "외부 클라이언트", 12, INFO, KR, "middle", 600)
d.t(106, 210, "https://api", 11, MUTED, MONO, "middle")

d.path("M 172 196 L 236 196", INFO, 1.4, m="info")
d.t(204, 186, "A1", 11, INFO, MONO, "middle", 600)

d.box(240, 168, 156, 56, PAPER2, OK, 1.1, 6)
d.t(318, 192, "Gateway", 13, OK, MONO, "middle", 600)
d.t(318, 210, "외부 진입 리스너", 12, MUTED, KR, "middle")

d.path("M 396 196 L 460 196", OK, 1.4, m="ok")
d.t(428, 186, "A2", 11, OK, MONO, "middle", 600)

d.box(464, 168, 172, 56, PAPER2, OK, 1.1, 6)
d.t(550, 192, "HTTPRoute", 13, OK, MONO, "middle", 600)
d.t(550, 210, "parentRef: Gateway", 11, MUTED, MONO, "middle")

d.path("M 636 196 L 700 196", OK, 1.4, m="ok")
d.t(668, 186, "A3", 11, OK, MONO, "middle", 600)

d.box(704, 168, 172, 56, PAPER2, OK, 1.1, 6)
d.t(790, 192, "Service 백엔드", 13, OK, KR, "middle", 600)
d.t(790, 210, "파드 엔드포인트", 12, MUTED, KR, "middle")

# Track B: East/West GAMMA
d.box(24, 260, 872, 156, PAPER, RULE, 0.9, 8)
d.t(40, 282, "B. 동서 GAMMA · parentRefs: Service", 12, MUTED, KR, "start", 600)

# B 노드들 (중앙 y=324, h=56, cy=352)
d.box(40, 324, 132, 56, PAPER2, INFO, 1.1, 18)
d.t(106, 348, "내부 앱 파드", 12, INFO, KR, "middle", 600)
d.t(106, 366, "http://pay-api", 11, MUTED, MONO, "middle")

d.path("M 172 352 L 236 352", INFO, 1.4, m="info")
d.t(204, 342, "B1", 11, INFO, MONO, "middle", 600)

# focal 1곳: Service Frontend
d.tone(240, 324, 156, 56, ACC, r=6, op="14", sw=1.4)
d.t(318, 348, "Service Frontend", 13, ACC, MONO, "middle", 600)
d.t(318, 366, "ClusterIP · DNS", 11, INK, MONO, "middle")

d.path("M 396 352 L 460 352", ACC, 1.4, m="acc")
d.t(428, 342, "B2", 11, ACC, MONO, "middle", 600)

d.box(464, 324, 172, 56, PAPER2, WARN, 1.1, 6)
d.t(550, 348, "HTTPRoute", 13, WARN, MONO, "middle", 600)
d.t(550, 366, "parentRef: Service", 11, MUTED, MONO, "middle")

# 직각 분기 -> Backend v1 (99%) / Backend v2 (1%)
d.path("M 636 340 L 664 340 L 664 320 L 708 320", OK, 1.4, m="ok")
d.t(684, 310, "B3a 99%", 11, OK, MONO, "middle", 600)

d.path("M 636 364 L 664 364 L 664 384 L 708 384", WARN, 1.4, m="warn")
d.t(684, 402, "B3b 1%", 11, WARN, MONO, "middle", 600)

d.box(712, 296, 164, 48, PAPER2, OK, 1.1, 6)
d.t(794, 316, "Backend v1", 13, OK, MONO, "middle", 600)
d.t(794, 334, "안정 엔드포인트", 12, MUTED, KR, "middle")

d.box(712, 360, 164, 48, PAPER2, WARN, 1.1, 6)
d.t(794, 380, "Backend v2", 13, WARN, MONO, "middle", 600)
d.t(794, 398, "카나리 엔드포인트", 12, MUTED, KR, "middle")

d.legend(432, [("요청 발신", INFO), ("기본 경로", OK), ("GAMMA · 카나리", WARN), ("Service 진입점", ACC)])
d.save("13-03.gamma-east-west.svg")
print("ok")
