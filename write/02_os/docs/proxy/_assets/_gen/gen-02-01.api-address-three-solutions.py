#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 노드가 api-server 주소를 하나만 적는 문제의 세 해결 — A 밖에 LB 한 대 / B VIP+keepalived / C 노드마다 localhost LB.
# 축약: 세 칸을 나란히 두고, 칸마다 같은 다섯 행(노드 → 적는 주소 → 그 뒤의 것 → api-server → 구성·약점)을 맞춘다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, MONO, KR

d = D(1000, 560,
      "PROXY · LAYER 1 · API ADDRESS",
      "kubelet 이 적는 api-server 주소 하나 — 세 가지 해결",
      "노드는 주소를 하나만 적는다. 세 해결은 그 주소 뒤에 무엇을 두느냐가 다르다: 밖의 HAProxy 한 대, VIP 와 keepalived, 노드 안 nginx.",
      "적는 주소는 셋 다 하나다. 달라지는 것은 그 주소 뒤의 장치다.")

COLS = [24, 340, 656]   # 칸 왼쪽 x (폭 300, 간격 16)
CW = 300
HEAD = [("A", "밖에 LB 한 대", ACC), ("B", "VIP + keepalived", INFO), ("C", "노드마다 localhost LB", WARN)]


def cx(i):
    return COLS[i] + CW / 2


# 칸 틀
for i, (tag, name, c) in enumerate(HEAD):
    x = COLS[i]
    d.box(x, 92, CW, 400, PAPER2, RULE, 0.9)
    d.chip(x + 28, 118, tag, c, 12)
    d.t(x + 52, 123, name, 14, INK, KR, "start", 600)

# 행 1: 노드
for i in range(3):
    d.box(COLS[i] + 40, 140, 220, 40, PAPER, RULE, 0.9)
    d.t(cx(i), 165, "kubelet 이 도는 노드" if i < 2 else "워커의 kubelet", 12, INK, KR, "middle", 600)

# 행 2: 적는 주소(칩)
ADDR = ["외부 HAProxy 이름 :9443", "VIP (주소 하나)", "localhost:6443"]
ADDR_C = [ACC, INFO, WARN]
for i in range(3):
    d.arrow([(cx(i), 180), (cx(i), 210)], MUTED, "ar", 1.4)
    d.chip(cx(i), 224, ADDR[i], ADDR_C[i], 12)
    d.arrow([(cx(i), 236), (cx(i), 262)], MUTED, "ar", 1.4)

# 행 3: 그 뒤의 것
BEHIND = [
    ("HAProxy 한 대", "노드 밖에 설치"),
    ("VIP 쥔 마스터의 haproxy", "keepalived 가 주인을 뽑음"),
    ("nginx-proxy static pod", "같은 노드 안에서 동작"),
]
for i in range(3):
    c = ADDR_C[i]
    d.tone(COLS[i] + 30, 264, 240, 64, c, op="14", sw=1.2)
    d.t(cx(i), 290, BEHIND[i][0], 13, INK, KR, "middle", 600)
    d.t(cx(i), 312, BEHIND[i][1], 12, MUTED, KR)
    d.arrow([(cx(i), 328), (cx(i), 356)], c, "acc" if i == 0 else ("info" if i == 1 else "warn"), 1.5)

# 행 4: api-server 3대
for i in range(3):
    for k in range(3):
        x = COLS[i] + 24 + k * 90
        d.box(x, 358, 78, 40, PAPER, RULE, 0.9)
        d.t(x + 39, 383, "api-server", 12, INK, KR, "middle", 600)
    d.t(cx(i), 416, "컨트롤 플레인 3대 · :6443", 12, MUTED, KR)

# 행 5: 구성과 약점
ENV = [
    ("한 대만 두는 구성", "약점: 그 한 대가 단일 장애점"),
    ("VIP 로 옮겨 가는 구성", "약점: keepalived 를 운영해야 함"),
    ("노드마다 두는 구성", "약점: 마스터가 바뀌면 전 노드 재설정"),
]
for i in range(3):
    d.line(COLS[i] + 16, 432, COLS[i] + CW - 16, 432, RULE, 0.8)
    d.t(COLS[i] + 16, 454, ENV[i][0], 12, INK, KR, "start", 600)
    d.t(COLS[i] + 16, 476, ENV[i][1], 12, MUTED, KR, "start")

d.legend(508, [("A — 외부 LB", ACC), ("B — VIP", INFO), ("C — localhost", WARN)])
d.t(12, 548, "실측 2026-11-09 · A 세 곳 모두 :9443 · B haproxy 파드 3개 · C nginx-proxy 파드 0개", 12, MUTED, KR, "start")

out_path = Path(__file__).resolve().parent.parent / "02-01.api-address-three-solutions.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
