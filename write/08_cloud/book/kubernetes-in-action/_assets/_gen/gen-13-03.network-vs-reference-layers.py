# 13-03 §3 — 네트워크 층(허용)과 오브젝트 참조 층(기본 차단) 분리
# 타입 스펙: type-layers
# 같은 두 네임스페이스 사이에서도 파드 네트워크 층은 열려 있고 API 오브젝트 참조 층은 기본 차단됨을 위아래 2개 계층으로 대조한다.
# 모든 좌표는 4의 배수이며, viewBox 폭 920 으로 본문 가독성을 유지한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 428
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-03",
    "네트워크 층과 오브젝트 참조 층의 분리",
    "네임스페이스가 달라도 파드 간 네트워크 통신은 기본 허용되지만, Gateway API 오브젝트 참조는 별도 허가 없이 기본 차단되는 두 계층 차이를 보여 줍니다.",
    lead="트래픽이 막히는 원인은 네트워크 단절이 아니라 상위 API 오브젝트 층의 참조 권한 부재입니다",
)

# Layer 1: L3·L4 네트워크 층 (허용)
L1_Y, L_H = 100, 124
d.box(24, L1_Y, 872, L_H, PAPER2, OK, 1.1, 8)
d.t(44, L1_Y + 26, "L3/L4 NETWORK", 11, MUTED, MONO, "start")
d.t(44, L1_Y + 54, "네트워크 층", 15, OK, KR, "start", 600)
d.t(44, L1_Y + 78, "flat 파드 네트워크", 12, MUTED, KR, "start")
d.t(44, L1_Y + 100, "FQDN 호출 기본 허용", 12, OK, KR, "start")

d.box(316, L1_Y + 28, 176, 68, PAPER, OK, 1.1, 6)
d.t(404, L1_Y + 56, "파드 A", 13, INK, KR, "middle", 600)
d.t(404, L1_Y + 78, "ns: kiada", 12, MUTED, MONO, "middle")

d.path(f"M 492 {L1_Y + 62} L 688 {L1_Y + 62}", OK, 1.6, m="ok")
d.t(590, L1_Y + 48, "직접 통신 허용", 12, OK, KR, "middle", 600)

d.box(692, L1_Y + 28, 180, 68, PAPER, OK, 1.1, 6)
d.t(782, L1_Y + 56, "파드 B", 13, INK, KR, "middle", 600)
d.t(782, L1_Y + 78, "ns: payments", 12, MUTED, MONO, "middle")

# Layer 2: API 오브젝트 참조 층 (focal 1곳)
L2_Y = 240
d.tone(24, L2_Y, 872, L_H, ACC, r=8, op="12", sw=1.4)
d.t(44, L2_Y + 26, "API OBJECT REF", 11, MUTED, MONO, "start")
d.t(44, L2_Y + 54, "오브젝트 참조 층", 15, ACC, KR, "start", 600)
d.t(44, L2_Y + 78, "backendRefs · certRefs", 11, MUTED, MONO, "start")
d.t(44, L2_Y + 100, "소유자 허가 필수", 12, ACC, KR, "start")

d.box(316, L2_Y + 28, 176, 68, PAPER, INFO, 1.1, 6)
d.t(404, L2_Y + 56, "Route · Gateway", 13, INFO, MONO, "middle", 600)
d.t(404, L2_Y + 78, "ns: kiada", 12, MUTED, MONO, "middle")

d.path(f"M 492 {L2_Y + 62} L 688 {L2_Y + 62}", BAD, 1.6, m="bad", dash="6 4")
d.line(590, L2_Y + 48, 590, L2_Y + 76, BAD, 2.2)
d.t(590, L2_Y + 40, "기본 차단", 12, BAD, KR, "middle", 600)
d.t(590, L2_Y + 94, "RefNotPermitted", 11, BAD, MONO, "middle")

d.box(692, L2_Y + 28, 180, 68, PAPER, BAD, 1.1, 6)
d.t(782, L2_Y + 56, "Service · Secret", 13, INK, MONO, "middle", 600)
d.t(782, L2_Y + 78, "ns: payments", 12, MUTED, MONO, "middle")

d.legend(380, [("네트워크 허용", OK), ("참조 발신", INFO), ("기본 차단", BAD), ("허가 필요 층", ACC)])
d.save("13-03-network-vs-reference-layers.svg")
print("ok")
