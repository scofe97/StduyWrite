#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""Karpenter v1 CRD 계층과 노드 생성 흐름: NodePool·EC2NodeClass 선언이 Pending Pod를 만나 NodeClaim·EC2·Node로 이어지는 경로.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 620
LABEL_W = 88
STEP_W = 172
RIGHT_PAD = 12
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 44
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 136
NODE_W = 148
NODE_H = 104
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 548
LEG_Y = 572
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · KARPENTER V1 CRD LIFECYCLE",
    "Karpenter v1 CRD 계층과 NodeClaim 생명주기",
    "선언 계층의 NodePool(requirements, weight, limits)이 nodeClassRef로 EC2NodeClass(AMI, Subnet, SG, IAM)를 참조한다. "
    "컨트롤러 계층에서 Pending Pod의 자원·토폴로지 제약이 감지되면 정책과 인프라 설정을 합쳐 불변 NodeClaim을 생성하고, "
    "AWS EC2 Fleet API로 인스턴스를 기동해 Kubernetes Node 등록과 Pod 바인딩을 완료한다.",
    lead="NodePool 정책과 EC2NodeClass 인프라 선언이 Pending Pod 제약을 만나 NodeClaim·EC2·Node 로 이어집니다",
)

# ── 1. Step Headers (01..05, 03 CLAIM is the single Focal step) ─────────────
steps = [
    ("01", "POOL", False),
    ("02", "CLASS", False),
    ("03", "CLAIM", True),
    ("04", "EC2", False),
    ("05", "NODE", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 33, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# ── 2. Lane Backgrounds & Labels ────────────────────────────────────────────
lanes = [
    ("정책 선언", "CRD", INFO),
    ("컨트롤러", "CTRL", ACC),
    ("노드 실행", "INFRA", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 12, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 56, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 80, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 12, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# ── 3. Connectors (drawn before nodes, zero crossings, orthogonal only) ─────
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)

# (0,0) NodePool -> (0,1) EC2NodeClass (nodeClassRef reference)
d.arrow([(x00 + w00, lane_cy(0)), (x01, lane_cy(0))], INFO, "info", 1.5, dash="4 3")

# (0,1) EC2NodeClass -> (1,2) NodeClaim (Focal cross-role handoff into focal node)
d.arrow(
    [(x01 + w01, lane_cy(0)), (step_cx(2), lane_cy(0)), (step_cx(2), y12)],
    ACC,
    "acc",
    1.8,
)
# Single labelled focal arrow inside empty cell (0,2), clear of the vertical segment
lbl_cx = step_cx(2) - 28
lbl_y = lane_cy(0) - 20
d.o.append(f'<rect x="{lbl_cx - 24}" y="{lbl_y - 14}" width="48" height="20" rx="4" fill="{PAPER}"/>')
d.t(lbl_cx, lbl_y, "매칭", 13, ACC, KR, "middle", 600)

# (1,1) Pending Pod -> (1,2) NodeClaim
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], WARN, "warn", 1.5)

# (1,2) NodeClaim -> (2,3) EC2 Fleet
d.arrow(
    [(x12 + w12, lane_cy(1)), (step_cx(3), lane_cy(1)), (step_cx(3), y23)],
    OK,
    "ok",
    1.5,
)

# (2,3) EC2 Fleet -> (2,4) K8s Node
d.arrow([(x23 + w23, lane_cy(2)), (x24, lane_cy(2))], OK, "ok", 1.5)

# ── 4. Nodes ────────────────────────────────────────────────────────────────
nodes = [
    (0, 0, "NodePool", ["requirements", "weight·limits", "nodeClassRef"], False, INFO),
    (0, 1, "EC2NodeClass", ["amiSelectorTerms", "subnet·SG", "role·profile"], False, INFO),
    (1, 1, "Pending Pod", ["requests·PVC", "affinity·spread", "미배치"], False, WARN),
    (1, 2, "NodeClaim", ["karpenter.sh/v1", "60종·AZ", "1:1 요청"], True, ACC),
    (2, 3, "EC2 Fleet", ["CreateFleet", "Spot·OD", "EC2 기동"], False, OK),
    (2, 4, "K8s Node", ["Registered", "Initialized", "Pod 바인딩"], False, OK),
]

for k, j, title, lines, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == WARN:
        d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.2)
        t_col = WARN
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="12", sw=1.2)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    d.t(cx, y + 24, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    ys = [y + 48, y + 70, y + 92]
    for idx, line in enumerate(lines):
        kr = has_kr(line)
        lc = INK if (focal and idx == 0) else MUTED
        d.t(cx, ys[idx], line, 13 if kr else 11, lc, KR if kr else MONO, "middle")

# ── 5. Legend ───────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("CRD 정책 선언", INFO),
        ("Pending 제약", WARN),
        ("NodeClaim 핵심", ACC),
        ("EC2·Node 완료", OK),
    ],
)

out = ASSETS / "01-01.karpenter-crd-hierarchy.svg"
d.save(str(out))
print(f"wrote {out.name}")
