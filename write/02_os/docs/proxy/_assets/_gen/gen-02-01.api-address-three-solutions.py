#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 노드가 apiserver 주소를 하나만 적는 문제의 세 해결 — A 밖에 LB 한 대 / B VIP+keepalived / C 노드마다 localhost LB.
# 축약: 세 칸을 나란히 두고, 칸마다 노드 → 적는 주소 → 그 뒤의 장치 → 컨트롤 플레인 3대 분산을 맞춘다.
# C 는 워커의 kubelet 과 nginx-proxy static pod 가 같은 워커 노드 안에 있음을 점선 영역으로 보인다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, MONO, KR

d = D(1000, 520,
      "PROXY · LAYER 1 · API ADDRESS",
      "kubelet 이 적는 apiserver 주소 하나 — 세 가지 해결",
      "노드는 주소를 하나만 적는다. 세 해결은 그 주소 뒤에 무엇을 두느냐가 다르다: 밖의 HAProxy 한 대, VIP 와 keepalived, 노드 안 nginx.",
      "적는 주소는 셋 다 하나다. 달라지는 것은 그 주소 뒤의 장치다.")

COLS = [24, 340, 656]   # 칸 왼쪽 x (폭 300, 간격 16)
CW = 300
HEAD = [("A", "밖에 LB 한 대", ACC), ("B", "VIP + keepalived", INFO), ("C", "노드마다 localhost LB", WARN)]


def cx(i):
    return COLS[i] + CW / 2


def inner_zone(x, y, w, h, label, c=WARN, size=12):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{c}08" stroke="{c}" stroke-width="0.9" stroke-dasharray="4 4"/>')
    d.t(x + 12, y + 18, label, size, c, KR, "start", 600)


# 칸 틀
for i, (tag, name, c) in enumerate(HEAD):
    x = COLS[i]
    d.box(x, 92, CW, 364, PAPER2, RULE, 0.9)
    d.chip(x + 28, 116, tag, c, 12)
    d.t(x + 52, 121, name, 14, INK, KR, "start", 600)

# C: 같은 워커 노드 영역 (kubelet + localhost:6443 + nginx-proxy static pod)
inner_zone(COLS[2] + 16, 136, CW - 32, 212, "같은 워커 노드", WARN, 12)

# 행 1: 노드
for i in range(3):
    d.box(COLS[i] + 40, 164, 220, 36, PAPER, RULE, 0.9)
    d.t(cx(i), 187, "kubelet 이 도는 노드" if i < 2 else "워커의 kubelet", 12, INK, KR, "middle", 600)

# 행 2: 적는 주소(칩)
ADDR = ["외부 HAProxy 이름 :9443", "VIP (주소 하나)", "localhost:6443"]
ADDR_C = [ACC, INFO, WARN]
for i in range(3):
    d.arrow([(cx(i), 200), (cx(i), 224)], MUTED, "ar", 1.4)
    d.chip(cx(i), 236, ADDR[i], ADDR_C[i], 12)
    d.arrow([(cx(i), 246), (cx(i), 272)], MUTED, "ar", 1.4)

# 행 3: 그 뒤의 것 + apiserver 3대 분산 화살표(1-to-3 직각 버스)
BEHIND = [
    ("HAProxy 한 대", "노드 밖에 설치"),
    ("VIP 쥔 마스터의 haproxy", "keepalived 가 주인을 뽑음"),
    ("nginx-proxy static pod", "같은 노드 안에서 동작"),
]
MK = ["acc", "info", "warn"]
for i in range(3):
    c = ADDR_C[i]
    d.tone(COLS[i] + 30, 272, 240, 64, c, op="14", sw=1.2)
    d.t(cx(i), 298, BEHIND[i][0], 13, INK, KR, "middle", 600)
    d.t(cx(i), 320, BEHIND[i][1], 12, MUTED, KR)
    xs = [COLS[i] + 58, COLS[i] + 150, COLS[i] + 242]
    d.line(cx(i), 336, cx(i), 356, c, 1.5)
    d.line(xs[0], 356, xs[2], 356, c, 1.5)
    for tx in xs:
        d.arrow([(tx, 356), (tx, 380)], c, MK[i], 1.5)

# 행 4: apiserver 3대
for i in range(3):
    for k in range(3):
        x = COLS[i] + 20 + k * 92
        d.box(x, 380, 76, 40, PAPER, RULE, 0.9)
        d.t(x + 38, 405, "apiserver", 12, INK, KR, "middle", 600)
    d.t(cx(i), 440, "컨트롤 플레인 3대 · :6443", 12, MUTED, KR)

d.legend(476, [("A — 외부 LB", ACC), ("B — VIP", INFO), ("C — localhost", WARN)])

out_path = Path(__file__).resolve().parent.parent / "02-01.api-address-three-solutions.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
