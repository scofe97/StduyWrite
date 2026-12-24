# 06-03 §3 — Prometheus 는 Service 에서 포트 이름과 번호를 찾고, 메트릭은 파드마다 직접 긁는다.
# 본문 근거: 이 노트 §3 「메트릭 포트가 서비스에 있는 이유」.
# 1차 근거: coredns/deployment coredns.yaml.sed(L179-201) Service annotations(prometheus.io/scrape · port 9153)
#           및 kubeadm manifests.go ports(53/UDP · 53/TCP · 9153/TCP).
# 타입 스펙: type-architecture — 구성요소 셋 사이에서 어느 화살표가 실제 데이터를 나르는지가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, INFO, KR, MONO

W, H = 880, 456
d = D(W, H, "LEARNING COREDNS · 06-03 §3",
      "포트는 서비스에서 찾고 메트릭은 파드에서 긁는다",
      "서비스로 긁으면 요청마다 다른 파드가 답해 값이 섞인다. 그래서 Prometheus 는 Service 의 어노테이션과 "
      "endpoints 디스커버리로 metrics 포트를 찾고, 실제 스크레이프는 파드마다 직접 보낸다.",
      "주황 화살표가 실제로 메트릭이 오가는 길입니다")

d.box(20, 200, 170, 80, PAPER2, RULE, 1.0, 8)
d.t(105, 236, "Prometheus", 14, INK, KR, "middle", 600)
d.t(105, 260, "스크레이프", 12, MUTED, KR)

d.box(330, 100, 250, 148, PAPER2, RULE, 1.0, 8)
d.t(346, 126, "Service kube-dns", 14, INK, KR, "start", 600)
for j, txt in enumerate(["dns 53/UDP", "dns-tcp 53/TCP", "metrics 9153/TCP"]):
    d.t(346, 152 + j * 22, txt, 12, INK if j == 2 else MUTED, MONO, "start", 600 if j == 2 else 400)
d.t(346, 218, 'prometheus.io/scrape: "true"', 11, SOFT, MONO, "start")
d.t(346, 238, "포트의 이름표 · 디스커버리 기준점", 12, MUTED, KR, "start")

d.path("M 192 222 L 248 222 L 248 176 L 326 176", INFO, 1.3, m="info", dash="4 4")
d.t(248, 144, "포트 발견", 12, INFO, KR, "middle", 600)
d.t(248, 162, "(endpoints)", 12, INFO, MONO, "middle")

pods = [("coredns 파드 1", ":9153", 132), ("coredns 파드 2", ":9153", 252)]
for name, ep, y in pods:
    d.box(650, y, 210, 72, PAPER2, RULE, 1.0, 8)
    d.t(666, y + 28, name, 13, INK, KR, "start", 600)
    d.t(666, y + 52, ep, 12, MUTED, MONO, "start")
    d.path(f"M 192 260 L 620 260 L 620 {y + 36} L 646 {y + 36}", ACC, 1.4, m="acc")
d.t(410, 284, "파드별 직접 스크레이프", 13, ACC, KR, "middle", 600)

d.t(20, 372, "서비스 경유 시 매번 다른 백엔드 · 파드마다 따로 스크레이프", 13, MUTED, KR, "start")

d.legend(408, [("포트 발견 (endpoints)", INFO), ("실제 스크레이프", ACC)])
d.save("06-03.metrics-port.svg")
