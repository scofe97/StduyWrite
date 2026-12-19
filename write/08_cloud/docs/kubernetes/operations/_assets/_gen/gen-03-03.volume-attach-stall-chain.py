#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""볼륨 Attach→Mount 2단계 체인과 FailedMount 없는 정체 분기 흐름.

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

# 스펙 §2 결정론적 좌표 공식 (4레인 × 5단계, W=920)
W = 920
LABEL_W = 104
STEP_W = 160
RIGHT_PAD = 16
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

HEADER_Y = 92
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 144
LANE_H = 84
NODE_W = 140
NODE_H = 60
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 20  # 500
H = LEGEND_Y + 44  # 544
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "스케줄링", False),
    ("02", "VA 생성", False),
    ("03", "CSI Attach", True),
    ("04", "상태 분기", False),
    ("05", "최종 결과", False),
]

LANES = [
    ("CONTROL", "PLANE"),
    ("CSI", "CLOUD"),
    ("KUBELET", "정체 경로"),
    ("KUBELET", "정상 경로"),
]

# nodes: (lane_idx, step_idx, title, sub, state)
NODES = [
    (0, 0, "Pod 스케줄링", "nodeName 배정", "info"),
    (0, 1, "AttachDetachCtrl", "VA 생성 (false)", "info"),
    (1, 2, "external-attacher", "ControllerPublish", "focal"),
    (1, 3, "attached=false", "VolumeInUse·AZ", "bad"),
    (2, 3, "FailedMount 없음", "ContainerCreating", "warn"),
    (2, 4, "2m3s 타임아웃", "FailedMount 출력", "bad"),
    (3, 3, "NodeStage·Publish", "attached=true", "ok"),
    (3, 4, "컨테이너 기동", "Pod Running", "ok"),
]


def is_ascii(text):
    return all(ord(ch) < 128 or ch in "·=()" for ch in text)


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def node_rect(lane, step):
    x = step_cx(step) - NODE_W // 2
    y = LANE_Y0 + lane * LANE_H + (LANE_H - NODE_H) // 2
    return x, y, NODE_W, NODE_H


d = D(
    W,
    H,
    "KUBERNETES · VOLUME ATTACH STALL CHAIN",
    "볼륨 Attach→Mount 2단계 체인과 정체 분기",
    "Pod 스케줄링 뒤 AttachDetachController 와 CSI external-attacher 가 클라우드 Attach 를 완료해야 kubelet 이 마운트를 시작하며, attached=false 정체 시 2m3s 동안 FailedMount 없이 멈추는 흐름을 보인다.",
    lead="external-attacher 가 VolumeAttachment.status.attached=true 를 기록해야 kubelet 마운트가 시작됩니다",
)

# Lane stripes and dividers
for k in range(N_LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(f'<rect x="12" y="{ly}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(12, ly, W - 12, ly, RULE, 0.8)

d.line(12, LANE_Y0 + N_LANES * LANE_H, W - 12, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# Step header chips (y=94..112, text at y=130, clear 14px above divider y=144)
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
    f1 = MONO if is_ascii(l1) else KR
    f2 = MONO if is_ascii(l2) else KR
    d.t(58, my - 4, l1, 12 if f1 == KR else 11, INK, f1, weight=600)
    d.t(58, my + 14, l2, 12 if f2 == KR else 11, MUTED, f2)

# Arrows (drawn before nodes per z-order rule; orthogonal only)
# 1. (0,0) -> (0,1)
x0, y0, w0, h0 = node_rect(0, 0)
x1, y1, w1, h1 = node_rect(0, 1)
d.arrow([(x0 + w0, y0 + h0 // 2), (x1 - 2, y1 + h1 // 2)], INFO, m="info", sw=1.4)

# 2. (0,1) -> (1,2) focal cross-lane handoff (right then down)
x2, y2, w2, h2 = node_rect(1, 2)
cx2 = step_cx(2)
d.arrow([(x1 + w1, y1 + h1 // 2), (cx2, y1 + h1 // 2), (cx2, y2 - 2)], ACC, m="acc", sw=1.6)
lbl_x = cx2
lbl_y = y1 + h1 // 2 - 14
d.t(lbl_x, lbl_y + 1, "VA watch", 11, ACC, MONO, weight=600)

# 3. (1,2) -> (1,3) stall branch (horizontal)
x3, y3, w3, h3 = node_rect(1, 3)
d.arrow([(x2 + w2, y2 + h2 // 2), (x3 - 2, y3 + h3 // 2)], BAD, m="bad", sw=1.4)

# 4. (1,3) -> (2,3) vertical drop to kubelet stall
x4, y4, w4, h4 = node_rect(2, 3)
cx3 = step_cx(3)
d.arrow([(cx3, y3 + h3), (cx3, y4 - 2)], WARN, m="warn", sw=1.4, dash="4 3")

# 5. (2,3) -> (2,4) horizontal to 2m3s timeout
x5, y5, w5, h5 = node_rect(2, 4)
d.arrow([(x4 + w4, y4 + h4 // 2), (x5 - 2, y5 + h5 // 2)], BAD, m="bad", sw=1.4)

# 6. (1,2) -> (3,3) normal attach branch (down through empty lane 2 col 2, then right)
x6, y6, w6, h6 = node_rect(3, 3)
d.arrow([(cx2, y2 + h2), (cx2, y6 + h6 // 2), (x6 - 2, y6 + h6 // 2)], OK, m="ok", sw=1.4)

# 7. (3,3) -> (3,4) horizontal to Pod Running
x7, y7, w7, h7 = node_rect(3, 4)
d.arrow([(x6 + w6, y6 + h6 // 2), (x7 - 2, y7 + h7 // 2)], OK, m="ok", sw=1.4)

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
    st_sz = 13 if ft == KR else 11
    sub_sz = 12 if fs == KR else 11
    d.t(cx, ny + 25, title, st_sz, col if st in ("focal", "bad") else INK, ft, weight=600)
    d.t(cx, ny + 45, sub, sub_sz, MUTED, fs)

d.legend(
    LEGEND_Y,
    [
        ("CSI 분기", ACC),
        ("컨트롤 플레인", INFO),
        ("정체 대기", WARN),
        ("실패·타임아웃", BAD),
        ("정상 마운트", OK),
    ],
)

out = ASSETS / "03-03.volume-attach-stall-chain.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
