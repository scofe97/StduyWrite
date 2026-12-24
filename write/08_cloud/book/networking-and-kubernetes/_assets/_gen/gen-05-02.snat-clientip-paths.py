# 05-02.snat-clientip-paths — 경로마다 Pod 가 보는 출발지 주소가 달라진다
# 본문 요구: 1 ClusterIP(원본) → 2 Cluster(무조건 MASQ·2차 홉·응답 경유) → 3 Local(원본,
#           빈 노드는 NodePort 폐기 vs LB 는 healthCheckNodePort 로 제외, 불균형 잔존)
# 타입 스펙: type-data-flow — 주소(src)가 단계를 건너가며 바뀌거나 남는다
import sys
sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, PAPER, KR, MONO

W, H = 1000, 736
d = D(W, H, "CLIENT IP · SOURCE ADDRESS BY PATH",
      "클라이언트 IP 는 어느 경로에서 남는가",
      "ClusterIP, externalTrafficPolicy Cluster, Local 세 경로에서 백엔드 Pod 가 보는 출발지 주소를 비교한다.",
      lead="예시 주소 · iptables 모드 기준")

ddx.band(d, 96, 224, "1. 클러스터 안 ClusterIP", x=16, w=968)
ddx.band(d, 236, 440, "2. NodePort·LB, Cluster (기본)", x=16, w=968)
ddx.band(d, 452, 672, "3. externalTrafficPolicy: Local", x=16, w=968)

# 1
ddx.node(d, 128, 172, "client Pod", "10.244.1.5", w=176, h=64, c=INFO)
ddx.node(d, 472, 172, "kube-proxy 규칙", "DNAT", w=208, h=64)
ddx.node(d, 856, 172, "백엔드 Pod", "src 10.244.1.5", w=232, h=64, c=OK)
d.path("M 218 172 L 366 172", MUTED, 1.5, m="ar")
d.path("M 578 172 L 738 172", MUTED, 1.5, m="ar")

# 2
ddx.node(d, 128, 316, "외부 클라이언트", "203.0.113.9", w=176, h=64, c=INFO)
ddx.node(d, 472, 316, "노드 A · 192.168.1.7", "DNAT + SNAT", w=208, h=64, focal=True)
ddx.node(d, 856, 316, "노드 B 의 Pod", "src 192.168.1.7", w=232, h=64, c=WARN)
d.path("M 218 316 L 366 316", MUTED, 1.5, m="ar")
d.path("M 578 316 L 738 316", MUTED, 1.5, m="ar")
d.t(658, 306, "2차 홉", 11, MUTED, KR)
d.path("M 856 350 L 856 392 L 520 392 L 520 350", MUTED, 1.4, m="ar", dash="6 5")
d.path("M 424 350 L 424 392 L 128 392 L 128 350", MUTED, 1.4, m="ar", dash="6 5")
d.t(690, 414, "응답은 노드 A 로", 11, MUTED, KR)
d.t(276, 414, "A 가 되돌려 보냄", 11, MUTED, KR)
d.t(472, 428, "같은 노드 Pod 여도 SNAT", 11, ACC, KR)

# 3
ddx.node(d, 128, 564, "외부 클라이언트", "203.0.113.9", w=176, h=64, c=INFO)
ddx.node(d, 472, 516, "노드 A · Pod 있음", "SNAT 없음", w=208, h=64)
ddx.node(d, 856, 516, "A 의 Pod", "src 203.0.113.9", w=232, h=64, c=OK)
ddx.node(d, 472, 616, "노드 B · Pod 없음", "NodePort 직접 → 폐기", w=208, h=64, c=BAD)
ddx.node(d, 856, 616, "LB 라면 B 를 제외", "healthCheckNodePort", w=232, h=64)
d.path("M 218 564 L 290 564 L 290 516 L 366 516", MUTED, 1.5, m="ar")
d.path("M 290 564 L 290 616 L 366 616", BAD, 1.5, m="bad")
d.path("M 578 516 L 738 516", MUTED, 1.5, m="ar")
d.path("M 578 616 L 738 616", MUTED, 1.4, m="ar", dash="6 5")
d.t(657, 606, "503 응답", 11, MUTED, KR)
d.t(856, 664, "Pod 수 불균형은 남음", 11, WARN, KR)

d.legend(688, [("클라이언트", INFO), ("원본 남음", OK), ("원본 사라짐", WARN), ("폐기", BAD), ("SNAT 자리", ACC)])
d.save("05-02.snat-clientip-paths.svg")
print("ok snat-clientip-paths")
