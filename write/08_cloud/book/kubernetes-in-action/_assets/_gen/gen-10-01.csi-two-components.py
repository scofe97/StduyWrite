# 10-01 §3 — 만들고 attach하는 쪽과 마운트하는 쪽이 다른 자리에 있다
# CSI 드라이버를 한 상자로 그리면 "왜 둘인가"가 안 보인다. 클러스터 어디서 도는지가 다르고
# 그래서 하는 일이 갈린다는 것이 요점이다.
# 타입 스펙: type-deployment.md — 밴드 둘이 "클러스터에 하나(Deployment)" 와 "노드마다 하나(DaemonSet)" 라는 배치 자체를
#           말한다 — 정본이 요구하는 존과 복제 수가 여기 있다. 하는 일이 갈리는 이유가 도는 자리이므로
#           배치가 곧 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO
import ddx

d = D(920, 532, "KUBERNETES IN ACTION · 10-01",
      "만들고 attach하는 일과 마운트하는 일은 자리가 다르다",
      "볼륨 프로비저닝과 노드 attach(ControllerPublishVolume)는 컨트롤러가 수행한다. "
      "노드 포맷과 컨테이너 마운트(NodeStageVolume·NodePublishVolume)는 워커 노드의 노드 에이전트가 수행한다.",
      "CSI — 컨트롤러와 노드 에이전트 역할 분담")

ddx.band(d, 96, 272, "컨트롤러 — 어느 노드든 가능", x=20, w=880)
ddx.node(d, 160, 192, "CSI 컨트롤러", "프로비저닝 · attach 담당", 240, 88, ACC)
for i, (t, s) in enumerate((("PV 동적 프로비저닝", "PVC 요청 시 스토리지 생성"),
                            ("ControllerPublishVolume", "블록 장치를 워커 노드에 attach"))):
    d.box(310, 142 + i * 56, 570, 44, PAPER2, RULE, 1.0, 5)
    f = KR if i == 0 else MONO
    d.t(330, 170 + i * 56, t, 13, INK, f, "start", 600)
    d.t(564, 170 + i * 56, s, 12, MUTED, KR, "start")

ddx.band(d, 292, 468, "노드 에이전트 — 모든 워커 노드", x=20, w=880)
ddx.node(d, 160, 388, "노드 에이전트", "kubelet 과 함께 마운트", 240, 88, OK)
for i, (t, s) in enumerate((("NodeStageVolume", "노드 장치 포맷·마운트"),
                            ("NodePublishVolume", "컨테이너 경로로 바인드 마운트"))):
    d.box(310, 338 + i * 56, 570, 44, PAPER2, RULE, 1.0, 5)
    d.t(330, 366 + i * 56, t, 13, INK, MONO, "start", 600)
    d.t(564, 366 + i * 56, s, 12, MUTED, KR, "start")

d.legend(490, [("컨트롤러가 하는 일", ACC), ("노드 에이전트가 하는 일", OK)])
d.save("10-01-csi-two-components.svg")
print("ok")
