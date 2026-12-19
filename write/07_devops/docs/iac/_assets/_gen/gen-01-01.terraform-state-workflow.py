#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""01-01 Terraform State 3자 비교(Code·State·Cloud API)와 Lock·Apply 데이터 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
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

# ── 1. Parametric Inputs (type-data-flow §1) ──────────────────────────────────
LANES = [
    {"key": "CODE", "name": ("CODE", ".tf 선언"), "color": INFO},
    {"key": "STATE", "name": ("STATE", "S3 Backend"), "color": WARN},
    {"key": "ENGINE", "name": ("ENGINE", "Terraform"), "color": ACC},
    {"key": "CLOUD", "name": ("CLOUD", "Cloud API"), "color": OK},
]

STEPS = [
    {"num": "01", "label": "LOCK", "focal": False},
    {"num": "02", "label": "REFRESH", "focal": False},
    {"num": "03", "label": "PLAN", "focal": True},
    {"num": "04", "label": "APPLY", "focal": False},
    {"num": "05", "label": "COMMIT", "focal": False},
]

# ── 2. Layout Formulas (type-data-flow §2, 모든 좌표 4의 배수) ────────────────
LABEL_COL_W = 112
STEP_SLOT_W = 156
RIGHT_PAD = 28
N_STEPS = len(STEPS)
N_LANES = len(LANES)

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 112 + 780 + 28 = 920
HDR_TOP = 92
HDR_H = 44
LANE_H = 88
Y_LANES_TOP = HDR_TOP + HDR_H  # 136
Y_LANES_BOT = Y_LANES_TOP + N_LANES * LANE_H  # 136 + 352 = 488

LEG_Y = Y_LANES_BOT + 20  # 508
H = LEG_Y + 44  # 552

NODE_W = 112  # 슬롯 156 - 노드 112 = 열 간격 44px 확보
NODE_H = 60

assert W == 920 and W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def lane_top(k):
    return Y_LANES_TOP + k * LANE_H


def lane_mid(k):
    return lane_top(k) + LANE_H // 2


def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2


def node_xy(k, j):
    return step_cx(j) - NODE_W // 2, lane_top(k) + (LANE_H - NODE_H) // 2


d = D(
    W,
    H,
    "DATA FLOW · 01-01 · TERRAFORM STATE 3-WAY DIFF",
    "코드 · Remote State · Cloud API 3자 비교와 잠금 흐름",
    "Terraform 실행 시 S3 .tflock 잠금을 획득한 뒤 Remote State 로드와 Cloud API Refresh 를 거쳐 "
    "선언 코드(.tf)·State·실상태 3자를 비교(plan)하고, apply 로 API 를 반영한 뒤 tfstate 갱신과 잠금 해제로 마무리하는 흐름.",
    lead="S3 잠금(.tflock)으로 동시 쓰기를 막은 뒤 코드·State·실상태 3자 차이만 계산해 적용합니다",
)

# ── 3. 배경 레인 띠 · 구분선 · 단계 헤더 ─────────────────────────────────────
for k, lane in enumerate(LANES):
    yt = lane_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{LANE_H}" fill="#F5F5F305"/>')
    d.line(16, yt, W - 16, yt, RULE, 1.0)
    cx_l = 16 + (LABEL_COL_W - 16) // 2
    d.t(cx_l, lane_mid(k) - 6, lane["name"][0], 11, lane["color"], MONO, "middle", 600)
    sub_l = lane["name"][1]
    fam_l = KR if any("가" <= ch <= "힣" for ch in sub_l) else MONO
    sz_l = 12 if fam_l == KR else 11
    d.t(cx_l, lane_mid(k) + 14, sub_l, sz_l, MUTED, fam_l, "middle", 400)

d.line(16, Y_LANES_BOT, W - 16, Y_LANES_BOT, RULE, 1.0)
d.line(LABEL_COL_W, HDR_TOP, LABEL_COL_W, Y_LANES_BOT, RULE, 1.0)

for j, st in enumerate(STEPS):
    cx = step_cx(j)
    is_focal = st["focal"]
    pill_fill = f"{ACC}33" if is_focal else f"{INK}1E"
    pill_stroke = ACC if is_focal else RULE
    num_col = ACC if is_focal else INK
    lbl_col = ACC if is_focal else MUTED
    d.o.append(
        f'<rect x="{cx - 20}" y="{HDR_TOP + 2}" width="40" height="18" rx="9" '
        f'fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="0.9"/>'
    )
    d.t(cx, HDR_TOP + 15, st["num"], 11, num_col, MONO, "middle", 600)
    d.t(cx, HDR_TOP + 36, st["label"], 11, lbl_col, MONO, "middle", 600 if is_focal else 400)

# ── 4. 직각 화살표 (노드보다 먼저 그려 z-order 보장) ─────────────────────────
# 01 STATE(Lock) -> 02 STATE(tfstate 로드)
x0, y0 = node_xy(1, 0)
x1, y1 = node_xy(1, 1)
d.arrow([(x0 + NODE_W, lane_mid(1)), (x1, lane_mid(1))], WARN, "warn", 1.5)

# 02 STATE(tfstate 로드) -> 02 CLOUD(API Refresh) — 수직 하강(빈 ENGINE[1] 통과)
d.arrow([(step_cx(1), y1 + NODE_H), (step_cx(1), node_xy(3, 1)[1])], INFO, "info", 1.4, dash="4 3")

# 3자 입력 -> 03 ENGINE(3자 Diff, Focal)
x_eng2, y_eng2 = node_xy(2, 2)
corridor_x = x_eng2 - 20  # col 1 과 col 2 사이 수직 통로

# (a) 03 CODE(main.tf) -> 03 ENGINE(3자 Diff) — 수직 하강(빈 STATE[2] 통과)
x_c2, y_c2 = node_xy(0, 2)
d.arrow([(step_cx(2), y_c2 + NODE_H), (step_cx(2), y_eng2)], INFO, "info", 1.5)

# (b) 02 STATE(tfstate 로드) -> 03 ENGINE(3자 Diff 좌상단 포트)
d.arrow(
    [(x1 + NODE_W, lane_mid(1)), (corridor_x, lane_mid(1)), (corridor_x, lane_mid(2) - 12), (x_eng2, lane_mid(2) - 12)],
    INFO,
    "info",
    1.5,
)

# (c) 02 CLOUD(API Refresh) -> 03 ENGINE(3자 Diff 좌하단 포트)
x_cl1, y_cl1 = node_xy(3, 1)
d.arrow(
    [(x_cl1 + NODE_W, lane_mid(3)), (corridor_x, lane_mid(3)), (corridor_x, lane_mid(2) + 12), (x_eng2, lane_mid(2) + 12)],
    INFO,
    "info",
    1.5,
)

# 03 ENGINE(3자 Diff) -> 04 ENGINE(apply 실행) — 유일한 Focal 화살표 + 라벨
x_eng3, y_eng3 = node_xy(2, 3)
d.arrow([(x_eng2 + NODE_W, lane_mid(2)), (x_eng3, lane_mid(2))], ACC, "acc", 1.8)
mid_34 = (x_eng2 + NODE_W + x_eng3) // 2
d.t(mid_34, lane_mid(2) - 10, "Plan", 10.5, ACC, MONO, "middle", 600)

# 04 ENGINE(apply 실행) -> 04 CLOUD(API 반영)
x_cl3, y_cl3 = node_xy(3, 3)
d.arrow([(step_cx(3), y_eng3 + NODE_H), (step_cx(3), y_cl3)], OK, "ok", 1.5)

# 04 CLOUD(API 반영) -> 05 STATE(tfstate 갱신 · Lock 해제) — 우측 후 수직 상승
x_st4, y_st4 = node_xy(1, 4)
d.arrow(
    [(x_cl3 + NODE_W, lane_mid(3)), (step_cx(4), lane_mid(3)), (step_cx(4), y_st4 + NODE_H)],
    OK,
    "ok",
    1.5,
)

# ── 5. 노드 카드 배치 (빈 셀은 그리지 않음) ──────────────────────────────────
NODES = [
    # (lane_idx, step_idx, title, sub, color, focal, title_kr, sub_kr)
    (1, 0, "Lock 획득", "prod.tflock", WARN, False, True, False),
    (1, 1, "tfstate 로드", "t3.medium", INFO, False, True, False),
    (3, 1, "API Refresh", "i-0a9f 조회", INFO, False, False, True),
    (0, 2, "main.tf", "t3.large", INFO, False, False, False),
    (2, 2, "3자 Diff", "+add ~chg -del", ACC, True, True, False),
    (2, 3, "apply 실행", "DAG 순 호출", OK, False, True, True),
    (3, 3, "API 반영", "리소스 갱신", OK, False, True, True),
    (1, 4, "tfstate 갱신", ".tflock 해제", OK, False, True, True),
]

for k, j, title, sub, col, focal, t_kr, s_kr in NODES:
    x, y = node_xy(k, j)
    cx = step_cx(j)
    d.o.append(f'<rect x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, 6, "1E", 1.6)
        t_col = ACC
        s_col = INK
    else:
        d.tone(x, y, NODE_W, NODE_H, col, 6, "12", 1.1)
        t_col = WARN if col == WARN else INK
        s_col = MUTED
    t_fam = KR if t_kr else MONO
    s_fam = KR if s_kr else MONO
    t_sz = 13 if t_kr else 12
    s_sz = 12 if s_kr else 10.5
    d.t(cx, y + 25, title, t_sz, t_col, t_fam, "middle", 600)
    d.t(cx, y + 46, sub, s_sz, s_col, s_fam, "middle", 600 if focal else 400)

# ── 6. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("잠금 제어", WARN),
        ("3자 입력", INFO),
        ("핵심 비교(Focal)", ACC),
        ("적용·갱신", OK),
    ],
)

out = ASSETS / "01-01.terraform-state-workflow.svg"
d.save(str(out))
print(f"wrote {out.name}")
