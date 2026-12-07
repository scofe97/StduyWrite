# 15-02 §4 — anti-affinity 와 maxUnavailable 0 의 교착
# 노드 다섯 칸에 새 파드가 놓일 자리가 하나도 없음을 보인다.
# 화살표 방향은 새 파드 → 노드(배치 시도)이고, 선 위의 X 가 거절이다.
# 타입 스펙: type-deployment — 노드 칸 나열에 어떤 파드가 어디서 도는지 배치
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, ".")
from dd import D, ACC, OK, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 900, 448
d = D(W, H, "KUBERNETES IN ACTION · 15-02",
      "anti-affinity 아래 새 파드의 자리",
      "control-plane 3대는 taint 로, worker1 과 worker2 는 옛 파드와의 anti-affinity 로 새 파드를 거절한다. "
      "새 파드는 Pending 에 머물고 옛 파드 둘은 Running 으로 남는다.",
      "replicas 2 · 호스트마다 파드 하나 · maxUnavailable 0")

NW, GAP, X0, NY, NH = 164, 12, 16, 96, 120
BUS, PY = 284, 316
nodes = [("control-plane", None), ("control-plane", None), ("control-plane", None),
         ("worker1", "옛 파드"), ("worker2", "옛 파드")]
centers = [X0 + i * (NW + GAP) + NW // 2 for i in range(len(nodes))]

# 연결선을 먼저 그려 상자가 위에 오게 한다
d.path(f"M 450 {PY} L 450 {BUS}", BAD, 1.2, dash="4 4")
d.path(f"M {centers[0]} {BUS} L {centers[-1]} {BUS}", BAD, 1.2, dash="4 4")
for cx, (_, pod) in zip(centers, nodes):
    d.path(f"M {cx} {BUS} L {cx} {NY + NH + 2}", BAD, 1.2, m="bad", dash="4 4")
    my = 252
    d.line(cx - 6, my - 6, cx + 6, my + 6, BAD, 2.2)
    d.line(cx - 6, my + 6, cx + 6, my - 6, BAD, 2.2)
    # worker 쪽 긴 라벨은 선 왼쪽에 둬 캔버스 밖으로 나가지 않게 한다
    if pod:
        d.t(cx - 12, my + 4, "anti-affinity", 12, BAD, MONO, "end")
    else:
        d.t(cx + 12, my + 4, "taint", 12, BAD, MONO, "start")

for cx, (name, pod) in zip(centers, nodes):
    x = cx - NW // 2
    if pod:
        d.box(x, NY, NW, NH, PAPER2, MUTED, 1.1, 6)
        d.t(cx, NY + 26, name, 14, INK, MONO, "middle", 600)
        d.box(x + 12, NY + 48, NW - 24, 56, PAPER, OK, 1.2, 4)
        d.t(cx, NY + 71, pod, 13, OK, KR, "middle", 600)
        d.t(cx, NY + 91, "Running", 12, MUTED, MONO)
    else:
        d.box(x, NY, NW, NH, PAPER, RULE, 0.9, 6)
        d.t(cx, NY + 26, name, 13, SOFT, MONO)
        d.t(cx, NY + 68, "taint", 12, SOFT, MONO)
        d.t(cx, NY + 90, "일반 파드 배치 불가", 12, SOFT, KR)

# 새 파드 (칸 밖)
d.box(300, PY, 300, 64, PAPER2, ACC, 1.4, 6)
d.t(450, PY + 25, "새 파드 · Pending", 14, ACC, KR, "middle", 600)
d.t(450, PY + 48, "0/5 nodes are available", 12, MUTED, MONO)

d.legend(404, [("옛 파드 실행", OK), ("배치 거절", BAD), ("자리 없는 새 파드", ACC)])

d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "15-02-antiaffinity-no-seat.svg"))
print("ok")
