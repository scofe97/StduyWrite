#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 환경 Z OpenShift Router — ingress-operator 가 router-default 파드(HAProxy) 관리, Ingress 는 Route 로 자동 변환.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, MONO, KR

d = D(1000, 492,
      "PROXY · LAYER 2 · OPENSHIFT",
      "환경 Z — OpenShift Router 와 ingress-operator 관리 구조",
      "ingress-operator 가 ingresscontroller 설정에 따라 router-default HAProxy 파드 묶음을 관리하고, Ingress 는 Route 로 자동 변환된다.",
      "설정은 파드가 아니라 ingresscontroller 를 고치며, HAProxy router 는 Route 를 참조해 트래픽을 분기한다.")


def node(x, y, w, h, name, sub=None, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    if sub:
        d.t(x + w / 2, y + 24, name, 13, INK, KR, "middle", 600)
        d.t(x + w / 2, y + 42, sub, 12, MUTED, MONO if any(c.isascii() and c.isalnum() for c in sub) else KR)
    else:
        d.t(x + w / 2, y + 33, name, 13, INK, KR, "middle", 600)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.8" stroke-dasharray="5 4"/>')
    lw = len(label) * 11 + 20
    d.o.append(f'<rect x="{x + 16}" y="{y + 4}" width="{lw}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x + 16 + lw / 2, y + 16, label, 11, SOFT, KR, "middle")


def alabel(x, y, txt, c=MUTED):
    is_ko = any('가' <= ch <= '힣' for ch in txt)
    w = len(txt) * (11.0 if is_ko else 7.2) + 8
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, KR if is_ko else MONO, "middle", 600)


# Zones (z-order first)
zone(24, 100, 952, 120, "openshift-ingress-operator 네임스페이스")
zone(24, 240, 952, 172, "openshift-ingress 네임스페이스")

# Group rect for router-default pods (z-order before arrows & nodes)
d.o.append(f'<rect x="416" y="256" width="536" height="144" rx="8" '
           f'fill="{PAPER2}55" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 3"/>')
d.t(684, 272, "router-default 파드 2개 · 워커 노드 2대", 11, SOFT, KR, "middle", 600)

# Arrows (behind boxes)
# Top zone: ingresscontroller -> ingress-operator
d.arrow([(400, 168), (520, 168)], MUTED, "ar", 1.4)

# Cross-zone management: ingress-operator -> router-default group top edge
d.arrow([(684, 204), (684, 256)], MUTED, "ar", 1.5)

# Routing declaration: Ingress -> Route
d.arrow([(160, 318), (232, 318)], ACC, "acc", 1.6)

# Route -> router-default group left edge
d.arrow([(368, 318), (416, 318)], MUTED, "ar", 1.5)

# Zone 1 (Top) nodes
# Focal: ingresscontroller/default
d.tone(60, 132, 340, 72, ACC, op="14", sw=1.4)
d.t(230, 158, "ingresscontroller/default", 13, INK, KR, "middle", 600)
d.t(230, 178, "CRD · 라우터 설정 원본", 12, MUTED, KR)
d.chip(230, 194, "설정 변경 대상 (focal)", ACC, 11)

node(520, 132, 340, 72, "ingress-operator", "오퍼레이터 파드")
d.chip(690, 194, "파드 수명 · 배포 관리", MUTED, 11)

# Zone 2 (Bottom) nodes
# Routing declaration
node(48, 284, 112, 68, "Ingress", "k8s 표준 리소스")
node(232, 284, 136, 76, "Route", "OpenShift 고유")
d.chip(300, 342, "1차 자료", INFO, 11)

# Router pods inside the group
node(436, 284, 236, 104, "router-default #1", "HAProxy 파드")
d.t(554, 348, "worker-1", 11, SOFT, MONO)
d.chip(554, 370, "Running", OK, 11)

node(696, 284, 236, 104, "router-default #2", "HAProxy 파드")
d.t(814, 348, "worker-2", 11, SOFT, MONO)
d.chip(814, 370, "Running", OK, 11)

# Arrow labels
alabel(460, 156, "설정 감시")
alabel(730, 230, "파드 관리")
alabel(196, 306, "자동 변환", ACC)
alabel(392, 306, "참조")

# Legend
d.legend(432, [("ingresscontroller — 라우터 설정 변경 원본", ACC), ("파드 상태 정상 (Running)", OK), ("네임스페이스 경계", INFO)])

out_path = Path(__file__).resolve().parent.parent / "02-02.openshift-router.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
