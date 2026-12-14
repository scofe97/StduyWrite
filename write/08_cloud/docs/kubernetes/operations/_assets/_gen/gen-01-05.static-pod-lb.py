#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 환경 Z 플랫폼 관리 특이점 — OpenShift 설치가 마스터마다 haproxy+keepalived static pod 를
# 자동 생성(MCO 관리)하고, keepalived VIP 로 HA. 마스터 localhost kubeconfig 는 VIP 를 우회해 그 노드 apiserver 로 직접 붙는다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 432,
      "PROXY · LAYER 1 · PLATFORM-MANAGED",
      "환경 Z — OpenShift 가 LB 를 static pod 로 자동 생성한다",
      "플랫폼 관리형 API 로드밸런서. 설치가 마스터마다 haproxy+keepalived 를 깔고 MCO 가 설정을 관리한다.",
      "사람이 haproxy.cfg 를 안 고친다. keepalived VIP 로 HA, 노드 localhost 는 VIP 를 우회한다.")


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 20, name, 13, INK, KR, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 38, sub, 13, MUTED, MONO)


def alabel(x, y, txt, c=MUTED):
    w = len(txt) * 7.2 + 12
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, MONO, "middle", 600)


def vlabel(x, y, txt, c=INFO):
    w = len(txt) * 11.5 + 12
    d.o.append(f'<rect x="{x + 8}" y="{y - 9}" width="{w}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x + 8 + w / 2, y + 3, txt, 11, c, KR, "middle", 600)


# arrows (behind boxes)
d.arrow([(188, 196), (244, 196)], MUTED, "ar", 1.5)          # 클라이언트 -> VIP
d.arrow([(364, 196), (432, 196)], MUTED, "ar", 1.5)          # VIP -> static pod
# static pod -> master-0/1/2 apiserver (1-to-3 orthogonal bus)
d.line(620, 196, 696, 196, ACC, 1.7)
d.line(696, 128, 696, 264, ACC, 1.7)
d.arrow([(696, 128), (740, 128)], ACC, "acc", 1.7)
d.arrow([(696, 196), (740, 196)], ACC, "acc", 1.7)
d.arrow([(696, 264), (740, 264)], ACC, "acc", 1.7)
# localhost -> 그 노드(master-2) apiserver 하나만 직결 (VIP 우회)
d.path("M 224 340 L 824 340 Q 832 340 832 332 L 832 288",
       INFO, 1.5, m="info", dash="5 4")

# nodes
node(32, 172, 156, 48, "kubectl 클라이언트", "클러스터 밖")
node(244, 172, 120, 48, "API VIP", "keepalived")
d.tone(432, 120, 188, 152, ACC, op="14", sw=1.4)             # focal: static pod
d.t(526, 150, "haproxy + keepalived", 13, INK, KR, "middle", 600)
d.t(526, 170, "static pod · 마스터별", 13, MUTED, MONO)
d.chip(526, 206, "MCO 자동 생성", ACC)
d.chip(526, 240, "VIP = HA", MUTED)

node(740, 104, 184, 48, "master-0", "apiserver :6443")
node(740, 172, 184, 48, "master-1", "apiserver :6443")
node(740, 240, 184, 48, "master-2", "apiserver :6443")
node(32, 316, 192, 48, "localhost kubeconfig", "master-2 안")

# arrow labels on top
alabel(216, 184, "요청")
alabel(398, 184, "VIP")
alabel(658, 184, "6443", ACC)
vlabel(832, 316, "VIP 우회")

d.legend(388, [("static pod — 설치가 자동 생성·MCO 관리", ACC), ("localhost 직결 — VIP 우회", INFO)])
d.save(str(Path(__file__).resolve().parent.parent / "01-05.static-pod-lb.svg"))
print("saved 01-05.static-pod-lb.svg")
