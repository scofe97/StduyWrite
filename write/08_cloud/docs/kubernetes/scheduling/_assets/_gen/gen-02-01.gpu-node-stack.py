# -*- coding: utf-8 -*-
"""GPU 노드 인식·스케줄링·주입의 다섯 층과 GPU Operator 관리 경계.

# 타입 스펙: type-architecture
"""
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 620
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "ARCHITECTURE · GPU NODE FIVE LAYERS",
    "드라이버 인식부터 컨테이너 주입까지",
    "호스트 드라이버, Device Plugin, kubelet, 스케줄러, CDI 가 파드에 GPU를 붙이는 순서와 GPU Operator 가 설치하는 구성요소입니다.",
    lead="1~3은 자원 등록, 4는 배치, 5~6은 컨테이너 생성입니다",
)

d.zone(24, 108, 912, 100, "CONTROL PLANE", size=12, c=MUTED)
d.zone(24, 232, 912, 224, "WORKER NODE · KUBERNETES & RUNTIME", size=12, c=MUTED)
d.zone(24, 480, 912, 88, "HOST OS & HARDWARE", size=12, c=MUTED)

# connectors first
d.arrow([(360, 496), (360, 346)], INFO, "info", 1.4)
d.arrow([(456, 304), (494, 304)], INFO, "info", 1.4)
d.arrow([(504, 264), (504, 194)], OK, "ok", 1.4)
d.arrow([(600, 162), (514, 162)], OK, "ok", 1.4)
d.arrow([(684, 304), (722, 304)], ACC, "acc", 1.5)
d.arrow([(820, 344), (820, 366)], ACC, "acc", 1.5)
d.arrow([(820, 496), (820, 434)], ACC, "acc", 1.5)
d.path("M 212 304 H 266", MUTED, 1.1, m="ar", dash="4,3")

def node_box(x, y, w, h, title, subs, col):
    d.box(x, y, w, h, PAPER2, col, sw=1.1, r=6)
    cx = x + w // 2
    top = y + h // 2 - 10 * len(subs)
    d.t(cx, top + 4, title, 13, INK, KR if any("가" <= c <= "힣" for c in title) else MONO, "middle", 600)
    for n, sub in enumerate(subs):
        d.t(cx, top + 24 + 20 * n, sub, 12, MUTED, KR, "middle", 400)

node_box(288, 132, 224, 60, "kube-apiserver", ["Node allocatable 갱신"], OK)
node_box(600, 132, 224, 60, "kube-scheduler", ["노드 선택 후 바인딩"], OK)
node_box(44, 264, 168, 160, "GPU Operator", ["ClusterPolicy CRD", "driver · toolkit", "device plugin", "DCGM · GFD"], MUTED)
node_box(268, 264, 188, 80, "Device Plugin", ["ListAndWatch · Allocate"], INFO)
node_box(496, 264, 188, 80, "kubelet", ["자원 등록 · 파드 실행"], INFO)
d.tone(724, 264, 192, 80, ACC, r=6, op="16", sw=1.4)
d.t(820, 298, "containerd · CDI", 13, INK, MONO, "middle", 600)
d.t(820, 320, "CDI 명세대로 주입", 12, ACC, KR, "middle", 600)
node_box(724, 368, 192, 64, "GPU Pod", ["privileged 불필요"], OK)
node_box(268, 496, 648, 56, "호스트 NVIDIA 드라이버 · 물리 GPU", ["/dev/nvidia0~N · libcuda.so"], INFO)

d.chip(360, 420, "1", INFO, 11, 5)
d.chip(476, 284, "2", INFO, 11, 5)
d.chip(504, 220, "3", OK, 11, 5)
d.chip(556, 144, "4", OK, 11, 5)
d.chip(704, 284, "5", ACC, 11, 5)
d.chip(820, 468, "6", ACC, 11, 5)

LEG_Y = 580
d.legend(LEG_Y, [
    ("노드·드라이버 보고", INFO),
    ("스케줄링·바인딩", OK),
    ("런타임·CDI 주입", ACC),
    ("Operator 설치", MUTED),
])

d.save("02-01.gpu-node-stack.svg")
