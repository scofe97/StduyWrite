#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""처리 시간 편차에서 라운드 로빈과 최소 연결의 백엔드별 활성 연결 수 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 448
LEG_Y = 400
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "PROXY · 01-08 · RR VS LEAST CONN",
    "처리 시간 편차에서 라운드 로빈과 최소 연결 비교",
    "동일 사양 백엔드 B1·B2 에 1초 간격으로 R1(5초)과 R2~R5(각 1초)가 도착할 때 "
    "라운드 로빈과 최소 연결의 배정 대상과 활성 연결 수 변화를 단계별로 비교한다.",
    lead="시작: R1(5초) 뒤 R2~R5(각 1초)가 1초 간격으로 도착할 때 B1·B2 활성 연결 수",
)

# Parametric grid: 2 lanes x 5 steps (all multiples of 4)
LABEL_W = 136
X0 = 148
NODE_W = 124
GAP = 28
STRIDE = NODE_W + GAP  # 152
NODE_H = 80

LANE_Y = [160, 280]
LANE_MID = [y + NODE_H // 2 for y in LANE_Y]  # 200, 320

steps = [
    ("1 · t=0s", "R1 (5초)", INFO),
    ("2 · t=1s", "R2 (1초)", MUTED),
    ("3 · t=2s", "R3 (1초)", ACC),
    ("4 · t=3s", "R4 (1초)", MUTED),
    ("5 · t=4s", "R5 (1초)", MUTED),
]

rr_nodes = [
    ("R1 → B1", "B1:1 · B2:0", "R1 진행", INFO, False),
    ("R2 → B2", "B1:1 · B2:1", "R1 진행", INFO, False),
    ("R3 → B1", "B1:2 · B2:0", "B2 유휴·쏠림", BAD, True),
    ("R4 → B2", "B1:1 · B2:1", "R3 완료", INFO, False),
    ("R5 → B1", "B1:2 · B2:0", "B2 유휴·쏠림", BAD, True),
]

lc_nodes = [
    ("R1 → B1", "B1:1 · B2:0", "동률 0:0", INFO, False),
    ("R2 → B2", "B1:1 · B2:1", "B2(0) < B1(1)", INFO, False),
    ("R3 → B2", "B1:1 · B2:1", "B2(0) < B1(1)", ACC, True),
    ("R4 → B2", "B1:1 · B2:1", "B2(0) < B1(1)", OK, True),
    ("R5 → B2", "B1:1 · B2:1", "B2(0) < B1(1)", OK, True),
]

# 1. Subtle dividers and step header strip
d.line(12, 140, 888, 140, RULE, 0.9)
d.line(12, 260, 888, 260, RULE, 0.9)
d.line(LABEL_W, 96, LABEL_W, 376, RULE, 0.9)

for j, (tag, req, c) in enumerate(steps):
    cx = X0 + j * STRIDE + NODE_W // 2
    if c == ACC:
        d.tone(cx - 52, 92, 104, 40, ACC, r=6, op="14", sw=1.2)
    d.t(cx, 108, tag, 12, c if c != MUTED else INK, MONO, "middle", 600)
    d.t(cx, 126, req, 12, c if c == ACC else MUTED, KR, "middle", 600 if c == ACC else 400)

# 2. Lane labels
d.t(74, 194, "라운드 로빈", 13, INK, KR, "middle", 600)
d.t(74, 214, "B1→B2 순번", 12, MUTED, KR, "middle")

d.t(74, 314, "최소 연결", 13, INK, KR, "middle", 600)
d.t(74, 334, "활성 수 최소", 12, MUTED, KR, "middle")

# 3. Connectors (drawn before nodes; all 28px horizontal)
rr_arrow_colors = [(INFO, "info"), (BAD, "bad"), (INFO, "info"), (BAD, "bad")]
lc_arrow_colors = [(INFO, "info"), (ACC, "acc"), (OK, "ok"), (OK, "ok")]

for j in range(4):
    x1 = X0 + j * STRIDE + NODE_W
    x2 = X0 + (j + 1) * STRIDE
    c0, m0 = rr_arrow_colors[j]
    c1, m1 = lc_arrow_colors[j]
    d.arrow([(x1, LANE_MID[0]), (x2, LANE_MID[0])], c0, m0, 1.5)
    d.arrow([(x1, LANE_MID[1]), (x2, LANE_MID[1])], c1, m1, 1.5)

# 4. Nodes
def draw_node(x, y, title, counts, note, c, tinted, is_focal=False):
    if is_focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="14", sw=1.6)
    elif tinted:
        d.tone(x, y, NODE_W, NODE_H, c, r=6, op="14", sw=1.2)
    else:
        d.box(x, y, NODE_W, NODE_H, PAPER2, c, 1.0)
    cx = x + NODE_W // 2
    d.t(cx, y + 24, title, 13, c if tinted else INK, MONO, "middle", 600)
    d.t(cx, y + 46, counts, 12, INK if tinted else MUTED, MONO, "middle", 600 if tinted else 400)
    d.t(cx, y + 66, note, 12, c if tinted else MUTED, MONO if note.startswith("B2(0)") else KR, "middle")


for j, (title, counts, note, c, tinted) in enumerate(rr_nodes):
    draw_node(X0 + j * STRIDE, LANE_Y[0], title, counts, note, c, tinted)

for j, (title, counts, note, c, tinted) in enumerate(lc_nodes):
    draw_node(X0 + j * STRIDE, LANE_Y[1], title, counts, note, c, tinted, is_focal=(j == 2))

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("공통 구간", INFO),
        ("첫 분기 (focal)", ACC),
        ("유휴 B2 우회", OK),
        ("B1 편중 (2:0)", BAD),
    ],
)

out_path = ASSETS / "01-08.rr-vs-least-conn.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
