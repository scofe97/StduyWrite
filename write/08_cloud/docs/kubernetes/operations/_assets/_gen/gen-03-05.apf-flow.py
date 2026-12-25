#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""APF(API Priority and Fairness) 요청 분류, 동시성 좌석 격리, 셔플 샤딩 큐와 429 분기 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (4레인 × 5단계, W=1000)
W = 1000
LABEL_W = 100
STEP_W = 176
RIGHT_PAD = 20
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

HEADER_Y = 92
HEADER_H = 68
LANE_Y0 = HEADER_Y + HEADER_H  # 160
LANE_H = 88
NODE_W = 160
NODE_H = 60
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 20  # 532
H = LEGEND_Y + 48  # 580
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "시작", "", False),
    ("02", "FlowSchema", "순위(작을수록 우선)", False),
    ("03", "좌석·큐", "", True),
    ("04", "실행", "", False),
    ("05", "결과", "", False),
]

LANES = [
    ("1", "NODE"),
    ("2", "다른 SA"),
    ("3", "폭주 SA"),
    ("4", "LIMIT"),
]

# nodes: (lane_idx, step_idx, title, sub, state)
NODES = [
    (0, 0, "kubelet", "PUT leases", "info"),
    (0, 1, "system-node-high", "순위 400", "info"),
    (0, 2, "node-high", "지분 40·64큐", "ok"),
    (0, 3, "보장된 몫", "요청당 1 seat", "ok"),
    (0, 4, "200 OK", "생존 유지", "ok"),
    (1, 0, "다른 SA 파드", "GET /pods", "info"),
    (1, 3, "다른 큐(해시 배정)", "충돌 시 지연 가능", "ok"),
    (1, 4, "200 OK", "대부분 통과", "ok"),
    (2, 0, "폭주 파드", "LIST /pods", "warn"),
    (2, 1, "service-accounts", "순위 9000", "info"),
    (2, 2, "workload-low", "128큐·6개 배정", "focal"),
    (2, 3, "6개 큐 적체", "예: 10 seats", "warn"),
    (2, 4, "지연 실행", "큐 대기", "warn"),
    (3, 3, "대기 한도 초과", "큐 상한 6×50=300", "bad"),
    (3, 4, "429 거절", "queue-full", "bad"),
]


def has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def node_rect(lane, step):
    x = step_cx(step) - NODE_W // 2
    y = LANE_Y0 + lane * LANE_H + (LANE_H - NODE_H) // 2
    return x, y, NODE_W, NODE_H


d = D(
    W,
    H,
    "KUBERNETES · APF · FAN-IN QUEUE & ISOLATION",
    "APF 요청 격리와 셔플 샤딩 큐 흐름",
    "kubelet Lease 요청은 순위 400(작을수록 우선)으로 node-high 보장된 몫(요청당 1 seat)에 격리되고, 같은 workload-low(128큐·6개 배정) 안에서 폭주하는 파드의 대량 LIST(예: 10 seats)는 6개 큐에 갇혀 큐 상한 6×50=300 초과 시 429 queue-full 로 거절되는 동안, 다른 ServiceAccount 파드는 해시 배정으로 대부분 통과하되 큐 충돌 시 지연될 수 있는 흐름을 보인다.",
    lead=None,
)
d.t(12, 74, "총 600좌석(400+200)을 PriorityLevel 로 나누고, 순위가 작은 FlowSchema 부터 매칭해 격리합니다", 13, MUTED, KR, "start")

# Lane stripes and dividers (x1=16 so legend_band matches only bottom legend divider at x1=12)
for k in range(N_LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{ly}" width="{W - 32}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, ly, W - 16, ly, RULE, 0.8)

d.line(16, LANE_Y0 + N_LANES * LANE_H, W - 16, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# Step header chips
for j, (num, label, sub_hdr, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    col = ACC if is_focal else MUTED
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if is_focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, weight=600)
    fam = KR if has_kr(label) else MONO
    d.t(cx, HEADER_Y + 36, label, 13 if fam == KR else 12, col if is_focal else MUTED, fam, weight=600 if is_focal else 400)
    if sub_hdr:
        d.t(cx, HEADER_Y + 54, sub_hdr, 13, MUTED, KR)

# Lane labels
for k, (l1, l2) in enumerate(LANES):
    my = LANE_Y0 + k * LANE_H + LANE_H // 2
    f1 = KR if has_kr(l1) else MONO
    f2 = KR if has_kr(l2) else MONO
    d.t(54, my - 4, l1, 13 if f1 == KR else 12, INK, f1, weight=600)
    d.t(54, my + 16, l2, 13 if f2 == KR else 12, MUTED, f2)

# Arrows (drawn before nodes per z-order rule; 100% orthogonal)
# Lane 0 (A: kubelet Lease -> node-high -> 200 OK)
for s in range(4):
    xa, ya, wa, ha = node_rect(0, s)
    xb, yb, wb, hb = node_rect(0, s + 1)
    c = INFO if s < 1 else OK
    mk = "info" if s < 1 else "ok"
    d.arrow([(xa + wa, ya + ha // 2), (xb - 2, yb + hb // 2)], c, m=mk, sw=1.4)

# Lane 1 (0) -> Fan-in into Lane 2 (1) service-accounts
x10, y10, w10, h10 = node_rect(1, 0)
x21, y21, w21, h21 = node_rect(2, 1)
cx1 = step_cx(1)
d.arrow([(x10 + w10, y10 + h10 // 2), (cx1, y10 + h10 // 2), (cx1, y21 - 2)], INFO, m="info", sw=1.4)

# Lane 2 (0) -> Lane 2 (1)
x20, y20, w20, h20 = node_rect(2, 0)
d.arrow([(x20 + w20, y20 + h20 // 2), (x21 - 2, y21 + h21 // 2)], WARN, m="warn", sw=1.4)

# Lane 2 (1) -> Lane 2 (2) FOCAL arrow
x22, y22, w22, h22 = node_rect(2, 2)
d.arrow([(x21 + w21, y21 + h21 // 2), (x22 - 2, y22 + h22 // 2)], ACC, m="acc", sw=1.6)

# Lane 2 (2) -> Lane 1 (3) -> Lane 1 (4) (ByUser shuffle sharding bypass)
cx2 = step_cx(2)
x13, y13, w13, h13 = node_rect(1, 3)
x14, y14, w14, h14 = node_rect(1, 4)
d.arrow([(cx2, y22), (cx2, y13 + h13 // 2), (x13 - 2, y13 + h13 // 2)], OK, m="ok", sw=1.5)
d.t(cx2 + 8, y13 + h13 // 2 - 10, "ByUser", 12, OK, MONO, "start", 600)
d.arrow([(x13 + w13, y13 + h13 // 2), (x14 - 2, y14 + h14 // 2)], OK, m="ok", sw=1.4)

# Lane 2 (2) -> Lane 2 (3) -> Lane 2 (4)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)
d.arrow([(x22 + w22, y22 + h22 // 2), (x23 - 2, y23 + h23 // 2)], WARN, m="warn", sw=1.4)
d.arrow([(x23 + w23, y23 + h23 // 2), (x24 - 2, y24 + h24 // 2)], WARN, m="warn", sw=1.4)

# Lane 2 (2) -> Lane 3 (3) -> Lane 3 (4) (overflow reject)
x33, y33, w33, h33 = node_rect(3, 3)
x34, y34, w34, h34 = node_rect(3, 4)
d.arrow([(cx2, y22 + h22), (cx2, y33 + h33 // 2), (x33 - 2, y33 + h33 // 2)], BAD, m="bad", sw=1.5, dash="4 3")
d.t(cx2 + 8, y33 + h33 // 2 - 10, "포화", 13, BAD, KR, "start", 600)
d.arrow([(x33 + w33, y33 + h33 // 2), (x34 - 2, y34 + h34 // 2)], BAD, m="bad", sw=1.4)

# Nodes
STATE_STYLE = {
    "focal": (ACC, "18", 1.5),
    "info": (INFO, "12", 1.0),
    "ok": (OK, "12", 1.0),
    "warn": (WARN, "12", 1.0),
    "bad": (BAD, "14", 1.1),
}

for lane, step, title, sub, st in NODES:
    nx, ny, nw, nh = node_rect(lane, step)
    cx = nx + nw // 2
    col, op, sw = STATE_STYLE[st]
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)

    ft = KR if has_kr(title) else MONO
    fs = KR if has_kr(sub) else MONO
    st_sz = 13 if ft == KR else 12
    sub_sz = 13 if fs == KR else 11
    d.t(cx, ny + 25, title, st_sz, col if st in ("focal", "bad") else INK, ft, weight=600)
    d.t(cx, ny + 45, sub, sub_sz, MUTED, fs)

# Custom legend at 13px
d.line(12, LEGEND_Y, W - 48, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 96
for lab, c in [
    ("분기 지점", ACC),
    ("요청 진입", INFO),
    ("격리 통과 (200)", OK),
    ("적체·지연", WARN),
    ("초과 거절 (429)", BAD),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 40 + int(text_w(lab, 13))

out = ASSETS / "03-05.apf-flow.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
