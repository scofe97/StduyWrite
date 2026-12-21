#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""kube-apiserver 감사 파이프라인: Audit Policy 첫 매칭 분기, Stage 필터, Log/Webhook 백엔드 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (3레인 × 5단계, W=920)
W = 920
LABEL_W = 104
STEP_W = 160
RIGHT_PAD = 16
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

TRIGGER_Y = 92
HEADER_Y = 128
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 180
LANE_H = 92
NODE_W = 136
NODE_H = 60
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 24  # 480
H = LEGEND_Y + 48  # 528
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "요청 수신", False),
    ("02", "정책 매칭", True),
    ("03", "수준 분기", False),
    ("04", "단계 필터", False),
    ("05", "백엔드 (독립)", False),
]

LANES = [
    ("REQUEST", "고위험 요청"),
    ("METADATA", "민감·일반"),
    ("NOISE DROP", "노이즈 제외"),
]

# nodes: (lane_idx, step_idx, title, sub, state)
NODES = [
    (0, 0, "kube-apiserver", "인증 뒤·인가 앞", "info"),
    (0, 1, "Audit Policy", "첫 매칭 규칙 적용", "focal"),
    (0, 2, "pods/exec", "Level: Request", "warn"),
    (1, 2, "secrets", "Level: Metadata", "ok"),
    (2, 2, "kube-proxy watch", "Level: None", "bad"),
    (1, 3, "ResponseComplete", "ReqReceived 생략", "info"),
    (0, 4, "Log 백엔드", "blocking (기본)", "info"),
    (2, 4, "Webhook 백엔드", "batch (기본)", "info"),
]


def is_ascii(text):
    return all(ord(ch) < 128 or ch in "·/:()" for ch in text)


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def node_rect(lane, step):
    x = step_cx(step) - NODE_W // 2
    y = LANE_Y0 + lane * LANE_H + (LANE_H - NODE_H) // 2
    return x, y, NODE_W, NODE_H


d = D(
    W,
    H,
    "KUBERNETES · AUDIT POLICY & BACKEND FLOW",
    "Audit Policy 첫 매칭 분기와 Stage·백엔드 파이프라인",
    "API 요청이 kube-apiserver 에 들어오면 Audit Policy 가 위에서부터 첫 일치 규칙으로 "
    "pods/exec 은 Request, secrets 는 Metadata, kube-proxy watch 는 None 으로 분기하고, "
    "RequestReceived 생략 뒤 ResponseComplete 이벤트가 감사 수준과 독립으로 Log(blocking 기본) 와 Webhook(batch 기본) 백엔드로 기록되는 흐름이다.",
    lead="Audit Policy 는 첫 일치 규칙으로 감사 수준을 확정하며, 남은 이벤트는 수준과 독립으로 백엔드에 기록됩니다",
)

# 시작 요청 트리거 배지 (col 0 위, 헤더 위쪽 16px 여유)
c0x = step_cx(0)
d.box(c0x - 68, TRIGGER_Y, 136, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(c0x, TRIGGER_Y + 16, "시작: API 요청", 12, INFO, KR, weight=600)

# Lane stripes and dividers (감사 수준 레인: col 0~3 까지만, col 4 백엔드는 수준과 독립)
COL4_X = LABEL_W + 4 * STEP_W
for k in range(N_LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(f'<rect x="12" y="{ly}" width="{COL4_X - 12}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(12, ly, COL4_X, ly, RULE, 0.8)

d.line(12, LANE_Y0 + N_LANES * LANE_H, COL4_X, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
# col 4 독립 백엔드 배경 및 경계
d.o.append(f'<rect x="{COL4_X}" y="{LANE_Y0}" width="{W - 12 - COL4_X}" height="{N_LANES * LANE_H}" fill="{INFO}0A"/>')
d.line(COL4_X, HEADER_Y, COL4_X, LANE_Y0 + N_LANES * LANE_H, RULE, 0.9)
d.line(COL4_X, LANE_Y0, W - 12, LANE_Y0, RULE, 0.8)
d.line(COL4_X, LANE_Y0 + N_LANES * LANE_H, W - 12, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.t(step_cx(4), LANE_Y0 + N_LANES * LANE_H // 2 + 4, "수준 독립 · 동시 활성", 12, MUTED, KR)

# Step header chips
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    col = ACC if is_focal else MUTED
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if is_focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, weight=600)
    fam = MONO if is_ascii(label) else KR
    d.t(cx, HEADER_Y + 38, label, 13 if fam == KR else 12, col if is_focal else MUTED, fam, weight=600 if is_focal else 400)

# Lane labels
for k, (l1, l2) in enumerate(LANES):
    my = LANE_Y0 + k * LANE_H + LANE_H // 2
    d.t(58, my - 4, l1, 11, INK, MONO, weight=600)
    d.t(58, my + 14, l2, 12, MUTED, KR)

# Arrows (z-order: drawn before nodes; strictly orthogonal, zero crossings)
x0, y0, w0, h0 = node_rect(0, 0)
x1, y1, w1, h1 = node_rect(0, 1)
x2a, y2a, w2a, h2a = node_rect(0, 2)
x2b, y2b, w2b, h2b = node_rect(1, 2)
x2c, y2c, w2c, h2c = node_rect(2, 2)
x3, y3, w3, h3 = node_rect(1, 3)
x4a, y4a, w4a, h4a = node_rect(0, 4)
x4b, y4b, w4b, h4b = node_rect(2, 4)

cx1 = step_cx(1)
cx3 = step_cx(3)

# 1: (0,0) -> (0,1)
d.arrow([(x0 + w0, y0 + h0 // 2), (x1 - 2, y1 + h1 // 2)], INFO, m="info", sw=1.4)
d.t((x0 + w0 + x1) // 2, y0 + h0 // 2 - 10, "1", 11, INFO, MONO, weight=600)

# 2a (focal): (0,1) -> (0,2)
d.arrow([(x1 + w1, y1 + h1 // 2), (x2a - 2, y2a + h2a // 2)], ACC, m="acc", sw=1.6)
d.t((x1 + w1 + x2a) // 2, y1 + h1 // 2 - 10, "2a", 11, ACC, MONO, weight=600)

# 2b: (0,1) bottom-right -> down -> right to (1,2)
bx_2b = cx1 + 20
d.arrow([(bx_2b, y1 + h1), (bx_2b, y2b + h2b // 2), (x2b - 2, y2b + h2b // 2)], OK, m="ok", sw=1.4)
d.t((bx_2b + x2b) // 2, y2b + h2b // 2 - 10, "2b", 11, OK, MONO, weight=600)

# 2c: (0,1) bottom-left -> down -> right to (2,2) (dashed drop path)
bx_2c = cx1 - 20
d.arrow([(bx_2c, y1 + h1), (bx_2c, y2c + h2c // 2), (x2c - 2, y2c + h2c // 2)], BAD, m="bad", sw=1.4, dash="4 3")
d.t((bx_2c + x2c) // 2, y2c + h2c // 2 - 10, "2c", 11, BAD, MONO, weight=600)

# 3a: (0,2) right -> right to (cx3 - 20) -> down into (1,3) top-left
tx_3a = cx3 - 20
d.arrow([(x2a + w2a, y2a + h2a // 2), (tx_3a, y2a + h2a // 2), (tx_3a, y3 - 2)], WARN, m="warn", sw=1.4)
d.t((x2a + w2a + tx_3a) // 2, y2a + h2a // 2 - 10, "3a", 11, WARN, MONO, weight=600)

# 3b: (1,2) right -> (1,3) left
d.arrow([(x2b + w2b, y2b + h2b // 2), (x3 - 2, y3 + h3 // 2)], OK, m="ok", sw=1.4)
d.t((x2b + w2b + x3) // 2, y2b + h2b // 2 - 10, "3b", 11, OK, MONO, weight=600)

# 4a: (1,3) top-right -> up to lane 0 mid -> right to (0,4) left (수준과 독립, INFO)
tx_4a = cx3 + 20
d.arrow([(tx_4a, y3), (tx_4a, y4a + h4a // 2), (x4a - 2, y4a + h4a // 2)], INFO, m="info", sw=1.4)
d.t((tx_4a + x4a) // 2, y4a + h4a // 2 - 10, "4a", 11, INFO, MONO, weight=600)

# 4b: (1,3) bottom-right -> down to lane 2 mid -> right to (2,4) left (수준과 독립, INFO)
tx_4b = cx3 + 20
d.arrow([(tx_4b, y3 + h3), (tx_4b, y4b + h4b // 2), (x4b - 2, y4b + h4b // 2)], INFO, m="info", sw=1.4)
d.t((tx_4b + x4b) // 2, y4b + h4b // 2 - 10, "4b", 11, INFO, MONO, weight=600)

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

    ft = MONO if is_ascii(title) else KR
    fs = MONO if is_ascii(sub) else KR
    t_sz = 13 if ft == KR else 11
    s_sz = 12 if fs == KR else 11
    t_col = col if st in ("focal", "bad") else INK
    d.t(cx, ny + 25, title, t_sz, t_col, ft, weight=600)
    d.t(cx, ny + 45, sub, s_sz, MUTED, fs)

d.legend(
    LEGEND_Y,
    [
        ("정책 분기", ACC),
        ("Stage·백엔드", INFO),
        ("Level: Request", WARN),
        ("Level: Metadata", OK),
        ("기록 생략", BAD),
    ],
)

out = ASSETS / "05-01.audit-stage-level-flow.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
