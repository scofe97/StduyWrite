# 타입 스펙: type-architecture
# 02-01.management-cluster-control — 관리 클러스터가 워크로드 클러스터를 만드는 제어 방향과 증설 요청의 의존
# 선언: 클러스터 경계 안팎에서 어느 컨트롤러가 어느 클러스터를 건드리는지가 논지라 존으로 묶은 architecture 다.
# 방향: 실선은 프로비저닝 제어(관리 클러스터 → 워크로드 클러스터), 점선은 Cluster Autoscaler 의 증설 요청이다. 두 방향이 반대라 선 모양으로 가른다.
# 윗줄은 원서 그림 2-1, 아랫줄은 원서 그림 2-2 를 대신한다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, INK, MUTED, SOFT, ACC, OK, BAD, INFO, KR, MONO

W, H = 1000, 540
NODE_H = 44
MX, MW = 48, 240                 # 관리 클러스터 노드 x, 폭
WX, WW = 712, 240                # 워크로드 클러스터 노드 x, 폭
ZL, ZR = 316, 684                # 화살표는 클러스터 상자(관리 24~312, 워크로드 688~976) 경계에 닿는다

d = D(W, H, "CONTROL DIRECTION · 02-01",
      "관리 클러스터가 워크로드 클러스터를 다루는 방향",
      "윗줄은 증설 요청이 관리 클러스터로 올라가는 기본 구성, 아랫줄은 Cluster API 를 워크로드 클러스터 안에 둔 구성.",
      lead="클러스터 생성과 삭제는 두 구성 모두 관리 클러스터가 맡는다")


def node(x, y, w, lines, c=INFO, focal=False):
    if focal:
        d.tone(x, y, w, NODE_H, ACC, 6, "12", 1.4)
        c = ACC
    else:
        d.tone(x, y, w, NODE_H, c, 6, "10", 1.1)
    if len(lines) == 1:
        d.t(x + w / 2, y + 27, lines[0], 13, c, KR, "middle", 600)
    else:
        d.t(x + w / 2, y + 19, lines[0], 13, c, KR, "middle", 600)
        d.t(x + w / 2, y + 36, lines[1], 13, MUTED, KR)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#F5F5F3" fill-opacity="0.02" '
               f'stroke="#F5F5F3" stroke-opacity="0.18" stroke-width="0.9" stroke-dasharray="5 4"/>')
    d.t(x + 12, y + 18, label, 13, SOFT, KR, "start")


# ---- 윗줄: 기본 구성 ----
h0 = 100
n1 = h0 + 44
n2 = h0 + 124
d.t(12, h0, "기본 구성", 14, INK, KR, "start", 600)
zone(24, h0 + 12, 288, 172, "관리 클러스터")
zone(688, h0 + 12, 288, 172, "워크로드 클러스터")
node(MX, n1, MW, ("Cluster API 컨트롤러",))
node(MX, n2, MW, ("Cluster · Machine", "리소스"))
node(WX, n1, WW, ("워커 노드",))
node(WX, n2, WW, ("Cluster Autoscaler",))
d.path(f"M {ZL} {n1 + NODE_H / 2} L {ZR} {n1 + NODE_H / 2}", INFO, 1.6, m="info")
d.chip(500, n1 + NODE_H / 2 - 20, "클러스터 생성 · 삭제", INFO, 11)
d.path(f"M {ZR} {n2 + NODE_H / 2} L {ZL} {n2 + NODE_H / 2}", BAD, 1.6, m="bad", dash="6 4")
d.chip(500, n2 + NODE_H / 2 - 20, "증설 요청 · 외부 의존", BAD, 11)

# ---- 아랫줄: 자립 구성 ----
h1 = 308
m1 = h1 + 44
m2 = h1 + 124
d.t(12, h1, "Cluster API 를 워크로드 클러스터 안에 둔 구성", 14, INK, KR, "start", 600)
zone(24, h1 + 12, 288, 92, "관리 클러스터")
zone(688, h1 + 12, 288, 172, "워크로드 클러스터")
node(MX, m1, MW, ("Cluster API 컨트롤러",))
node(WX, m1, WW, ("Cluster API", "Cluster · Machine"), focal=True)
node(WX, m2, WW, ("Cluster Autoscaler",))
d.path(f"M {ZL} {m1 + NODE_H / 2} L {ZR} {m1 + NODE_H / 2}", INFO, 1.6, m="info")
d.chip(500, m1 + NODE_H / 2 - 20, "클러스터 생성 · 삭제", INFO, 11)
d.path(f"M 760 {m2 - 4} L 760 {m1 + NODE_H + 4}", OK, 1.6, m="ok")
d.chip(842, (m1 + NODE_H + m2) / 2, "증설 요청 · 로컬", OK, 11)

d.legend(500, [("프로비저닝 제어", INFO), ("관리 클러스터에 기대는 요청", BAD),
               ("클러스터 안에서 끝나는 요청", OK), ("자립한 Cluster API", ACC)])
d.save(str(Path(__file__).resolve().parent.parent / "02-01.management-cluster-control.svg"))
print("ok 02-01.management-cluster-control")
