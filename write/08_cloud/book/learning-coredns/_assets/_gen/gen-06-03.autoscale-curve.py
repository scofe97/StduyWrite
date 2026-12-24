# 06-03 §5 — cluster-proportional 오토스케일러가 클러스터 크기에서 복제본 수를 정하는 방식.
# 원서 근거: 6장 "Kubernetes" p.31("Autoscaling") — 최소 2, 256코어당 1개 또는 16노드당 1개 중 큰 값.
#            두 계열(노드당 8코어 · 32코어)은 가정으로 명시. 값 = max(2, ceil(노드/16), ceil(노드×코어/256)).
#            X축은 8·16·32·64·128·256 의 2배 간격(로그 축)이므로 축 라벨에 크게 명시하고 두 계열 모두 데이터 점을 찍는다.
# 타입 스펙: type-line — 순차 지표 위의 추세이고, 두 계열이 갈리는 지점이 논지다.
import sys, math; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, RULE, INFO, KR, MONO

W, H = 1000, 644
d = D(W, H, "LEARNING COREDNS · 06-03 §5",
      "클러스터가 커질 때 복제본이 어떻게 느는가",
      "가로축은 2배 간격(로그 축)으로 놓은 노드 수, 세로축은 CoreDNS 복제본 수다. 최소 둘을 깔고 16노드당 하나와 "
      "256코어당 하나 중 큰 쪽을 따르므로, 노드당 코어가 16개보다 많으면 코어 규칙이 먼저 이긴다.",
      "노드당 코어 수는 가정 값 · 가로축은 2배 간격(로그 축)입니다")

NODES = [8, 16, 32, 64, 128, 256]
SERIES = [(8, INFO, "노드당 8코어"), (32, ACC, "노드당 32코어")]
PX0, PX1, PY0, PY1 = 104, 944, 124, 424
YMAX = 32


def replicas(n, cores_per_node):
    return max(2, math.ceil(n / 16), math.ceil(n * cores_per_node / 256))


def px(i):
    return PX0 + i * (PX1 - PX0) / (len(NODES) - 1)


def py(v):
    return PY1 - v * (PY1 - PY0) / YMAX


for g in (0, 8, 16, 24, 32):
    d.line(PX0, py(g), PX1, py(g), RULE, 0.8)
    d.t(PX0 - 14, py(g) + 5, str(g), 13, SOFT, MONO, "end")
d.t(PX0 - 14, py(32) - 20, "복제본", 13, SOFT, KR, "end", 600)

for i, n in enumerate(NODES):
    d.line(px(i), PY1, px(i), PY1 + 6, SOFT, 1.0)
    d.t(px(i), PY1 + 26, str(n), 13, SOFT, MONO)
d.t(PX1, PY1 + 52, "노드 수 (2배 간격 · 로그 축)", 14, INK, KR, "end", 600)
d.t(PX0, PY1 + 52, "눈금마다 2배 증가 · 직선 비례 아님", 13, MUTED, KR, "start")

for cores, color, label in SERIES:
    pts = " ".join(f"{px(i):.1f},{py(replicas(n, cores)):.1f}" for i, n in enumerate(NODES))
    sw = 2.0 if color is ACC else 1.6
    d.o.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"/>')
    for i, n in enumerate(NODES):
        d.o.append(f'<circle cx="{px(i):.1f}" cy="{py(replicas(n, cores)):.1f}" r="4.5" fill="{color}"/>')

d.line(PX0, py(2), PX1, py(2), MUTED, 1.0, "5 4")
d.t(PX1 - 6, py(2) - 10, "최소 2 · 작은 클러스터의 자리", 13, MUTED, KR, "end")

d.t(20, 524, "노드당 32코어 · 256코어 규칙이 8노드마다 하나 · 16노드 규칙보다 먼저", 14, MUTED, KR, "start")
d.t(20, 550, "노드당 16코어가 경계 · 실제 필요는 워크로드에 달려 HPA 와 구분", 14, MUTED, KR, "start")

d.legend(584, [("노드당 32코어", ACC), ("노드당 8코어", INFO)])
d.save("06-03.autoscale-curve.svg")
