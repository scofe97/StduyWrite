# 05-02.clusterip-peel — 요청 한 건이 ClusterIP 뒤에서 실제로 지나는 경계
# 본문 요구: DNS 레코드 → ClusterIP → KUBE-SVC/KUBE-SEP DNAT → veth → Pod:8080,
#           그리고 규칙의 원천인 EndpointSlice. 어느 일이 어느 netns 에서 벌어지는지가 논지다.
# 타입 스펙: type-architecture — 경계(netns) 안팎의 연결을 번호 화살표로 보인다
import sys
sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER2, PAPER, KR, MONO

W, H = 1000, 620
d = D(W, H, "CLUSTERIP · PATH ACROSS NETNS",
      "ClusterIP 요청이 지나는 경계",
      "클라이언트 Pod 가 이름을 ClusterIP 로 풀고, 노드의 iptables 가 목적지를 Pod IP 로 바꿔 veth 너머로 넘긴다.",
      lead="예시 주소 · iptables 모드 · 같은 노드에 있는 Pod 기준")

ddx.band(d, 96, 476, "클라이언트 Pod netns", x=16, w=216)
ddx.band(d, 184, 476, "워커 노드 · 호스트 netns", x=240, w=528)
ddx.band(d, 96, 476, "백엔드 Pod netns", x=776, w=208)

ddx.node(d, 500, 136, "CoreDNS", "web → 10.96.0.20", w=216, h=52, c=INFO)
ddx.node(d, 124, 300, "curl web", "eth0@if5", w=176, h=72, c=INFO)
ddx.node(d, 500, 300, "iptables nat", "KUBE-SVC → KUBE-SEP", w=240, h=88, focal=True)
ddx.node(d, 880, 300, "eth0", "10.244.1.12:8080", w=184, h=72, c=INFO)
ddx.node(d, 880, 420, "/pause", "netns 를 붙잡음", w=184, h=56)

d.path("M 124 262 L 124 136 L 390 136", MUTED, 1.5, m="ar")
d.t(312, 126, "1 이름 조회", 11, MUTED, KR)
d.path("M 214 300 L 378 300", MUTED, 1.5, m="ar")
d.t(304, 290, "2 10.96.0.20:80", 11, MUTED, MONO)
d.t(304, 322, "veth 짝", 11, SOFT, KR)
d.t(500, 334, "3 DNAT", 11, ACC, KR, "middle", 600)
d.path("M 622 300 L 786 300", MUTED, 1.5, m="ar")
d.t(696, 290, "4 10.244.1.12:8080", 11, MUTED, MONO)
d.t(696, 322, "veth 짝", 11, SOFT, KR)

ddx.node(d, 500, 520, "EndpointSlice", "10.244.1.12:8080 ready", w=240, h=52, c=OK)
d.path("M 500 492 L 500 346", OK, 1.4, m="ok", dash="6 5")
d.t(512, 420, "kube-proxy 가 규칙으로 옮김", 11, OK, KR, "start")

d.legend(568, [("요청이 지나는 자리", INFO), ("주소를 바꾸는 자리", ACC), ("규칙의 원천", OK)])
d.save("05-02.clusterip-peel.svg")
print("ok clusterip-peel")
