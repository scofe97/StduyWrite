#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 환경 Z 플랫폼 관리 특이점 — OpenShift 설치가 마스터마다 haproxy+keepalived static pod 를
# 자동 생성(MCO 관리)하고, keepalived VIP 로 HA. 마스터 localhost kubeconfig 는 VIP 우회.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 384,
      "PROXY · LAYER 1 · PLATFORM-MANAGED",
      "환경 Z — OpenShift 가 LB 를 static pod 로 자동 생성한다",
      "플랫폼 관리형 API 로드밸런서. 설치가 마스터마다 haproxy+keepalived 를 깔고 MCO 가 설정을 관리한다.",
      "사람이 haproxy.cfg 를 안 고친다. keepalived VIP 로 HA, 노드 localhost 는 VIP 를 우회한다.")


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 22, name, 13, INK, KR, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 40, sub, 13, MUTED, MONO)


def alabel(x, y, txt, c=MUTED):
    w = len(txt) * 7.2 + 12
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, MONO, "middle", 600)


def vlabel(x, y, txt, c=INFO):
    w = len(txt) * 11.5 + 12
    d.o.append(f'<rect x="{x + 8}" y="{y - 9}" width="{w}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x + 8 + w / 2, y + 3, txt, 11, c, KR, "middle", 600)


# arrows (behind boxes)
d.arrow([(182, 192), (240, 192)], MUTED, "ar", 1.5)          # 클라이언트 -> VIP
d.arrow([(360, 192), (452, 192)], MUTED, "ar", 1.5)          # VIP -> static pod
d.arrow([(642, 158), (724, 158)], ACC, "acc", 1.7)           # static pod -> apiserver
d.path("M 222 296 L 752 296 Q 760 296 760 288 L 760 184",    # localhost -> apiserver (bypass)
       INFO, 1.5, m="info", dash="5 4")

# nodes
node(32, 168, 150, 48, "kubectl 클라이언트", "클러스터 밖")
node(240, 168, 120, 48, "API VIP", "keepalived")
d.tone(452, 120, 190, 150, ACC, op="14", sw=1.4)             # focal: static pod
d.t(547, 150, "haproxy + keepalived", 13, INK, KR, "middle", 600)
d.t(547, 170, "static pod · 마스터별", 13, MUTED, MONO)
d.chip(547, 206, "MCO 자동 생성", ACC)
d.chip(547, 240, "VIP = HA", MUTED)
node(724, 132, 152, 52, "apiserver", ":6443 ×3")
node(32, 272, 190, 48, "localhost kubeconfig", "마스터 노드 안")

# arrow labels on top
alabel(211, 180, "요청")
alabel(406, 180, "VIP")
alabel(683, 146, "6443", ACC)
vlabel(760, 240, "VIP 우회")

d.legend(344, [("static pod — 설치가 자동 생성·MCO 관리", ACC), ("localhost 직결 — VIP 우회", INFO)])
d.save(str(Path(__file__).resolve().parent.parent / "02-01.static-pod-lb.svg"))
print("saved 02-01.static-pod-lb.svg")
