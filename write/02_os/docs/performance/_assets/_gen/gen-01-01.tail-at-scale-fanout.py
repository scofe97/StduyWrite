#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
# 01-01 §3 — 단일 요청이 N개 백엔드(p99=1%)로 병렬 팬아웃될 때 꼬리 확률 1-(0.99)^N 증폭과 Hedged Request 완화 경로.
# 본문 근거: 01-01 §3 「백분위수 합산과 꼬리 증폭」.
# 공식 근거: Jeffrey Dean & Luiz André Barroso, "The Tail at Scale" (CACM 2013).
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# Layout formulas (§2, 모든 값 4의 배수)
W, H = 960, 560
LABEL_W = 108
STEP_W = 208
RIGHT_PAD = 20
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 100
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 116
NODE_W = 156
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 488
LEG_Y = 512
assert all(
    v % 4 == 0
    for v in (W, H, LABEL_W, STEP_W, RIGHT_PAD, Y_START, HEADER_H, Y_LANES, LANE_H, NODE_W, NODE_H, NODE_PAD, Y_END, LEG_Y)
)
assert H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


def ortho_l(x1, y1, x2, y2, horiz_first=True, r=8):
    dx = 1 if x2 > x1 else -1
    dy = 1 if y2 > y1 else -1
    if horiz_first:
        return f"M {x1} {y1} H {x2 - dx * r} Q {x2} {y1} {x2} {y1 + dy * r} V {y2}"
    return f"M {x1} {y1} V {y2 - dy * r} Q {x1} {y2} {x1 + dx * r} {y2} H {x2}"


d = D(
    W,
    H,
    "PERFORMANCE · 01-01 · DATA FLOW",
    "팬아웃 꼬리 증폭과 Hedged Request 완화",
    "각 백엔드 노드의 p99 지연 확률이 1%일 때 단일 요청이 N개 노드를 병렬 팬아웃 호출하면 적어도 하나가 느릴 확률 1-(0.99)^N이 N=1에서 1.0%, N=10에서 9.6%, N=50에서 39.5%, N=100에서 63.4%로 급증한다. 하단 완화 경로는 1차 요청이 p95 지연을 넘길 때 보조 Hedged Request를 발행해 선착 응답을 채택하고 나머지를 취소한다.",
    lead="단일 노드 p99 가 1%여도 N=100 병렬 팬아웃에서는 63.4% 가 지연되며 Hedged Request 로 꼬리를 자릅니다",
)

# ── 1. 단계 헤더 (03 AMPLIFY 가 유일한 Focal Step) ─────────────────────
steps = [
    ("01", "ENTRY", False),
    ("02", "FAN-OUT", False),
    ("03", "AMPLIFY", True),
    ("04", "OUTCOME", False),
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
    d.t(cx, Y_START + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# ── 2. 레인 배경 및 라벨 (3개 경로 레인) ───────────────────────────────
lanes = [
    ("BASE", "단일·소규모", INFO),
    ("FAN", "대규모 팬아웃", WARN),
    ("HEDGE", "완화 경로", OK),
]
for k, (code, name, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 11, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# ── 3. 화살표 먼저 그림 (z-order, 교차 0건, 전부 직각) ──────────────────
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x02, y02, w02, h02 = node_rect(0, 2)
x03, y03, w03, h03 = node_rect(0, 3)

x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x13, y13, w13, h13 = node_rect(1, 3)

x21, y21, w21, h21 = node_rect(2, 1)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)

# (1) 단일 요청(0,0) -> 소규모 팬아웃(0,1)
d.arrow([(x00 + w00, lane_cy(0)), (x01, lane_cy(0))], INFO, "info", 1.4)
# (2) 단일 요청(0,0) -> 대규모 팬아웃(1,1) (단일 직각 꺾임)
d.path(ortho_l(step_cx(0), y00 + h00, x11, lane_cy(1), horiz_first=False), c=WARN, sw=1.4, m="warn")
# (3) 소규모 팬아웃(0,1) -> 소규모 확률(0,2) -> 영향 제한(0,3)
d.arrow([(x01 + w01, lane_cy(0)), (x02, lane_cy(0))], INFO, "info", 1.4)
d.arrow([(x02 + w02, lane_cy(0)), (x03, lane_cy(0))], OK, "ok", 1.4)
# (4) 대규모 팬아웃(1,1) -> 꼬리 증폭(1,2) (유일한 Focal 화살표 + 유일한 라벨)
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], ACC, "acc", 1.8)
mx = (x11 + w11 + x12) // 2
d.o.append(f'<rect x="{mx - 24}" y="{lane_cy(1) - 26}" width="48" height="16" rx="3" fill="{PAPER}"/>')
d.t(mx, lane_cy(1) - 14, "p99 1%", 11, ACC, MONO, "middle", 700)
# (5) 꼬리 증폭(1,2) -> 전체 지연 폭발(1,3)
d.arrow([(x12 + w12, lane_cy(1)), (x13, lane_cy(1))], BAD, "bad", 1.5)
# (6) 대규모 팬아웃(1,1) -> p95 경과 트리거(2,1) (점선 완화 트리거)
d.arrow([(step_cx(1), y11 + h11), (step_cx(1), y21)], INFO, "info", 1.3, dash="4 3")
# (7) p95 경과(2,1) -> Hedged Request(2,2) -> 선착 응답(2,3)
d.arrow([(x21 + w21, lane_cy(2)), (x22, lane_cy(2))], INFO, "info", 1.4)
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], OK, "ok", 1.5)

# ── 4. 노드 (빈 셀은 그리지 않음, Focal 노드 1곳: 꼬리 확률 증폭) ──────
nodes = [
    # Lane 0: 단일·소규모
    (0, 0, "단일 요청", "노드 p99 = 1%", "1 - (0.99)^N", False, INFO),
    (0, 1, "단일 · 소규모", "N=1 · N=10 병렬", "최장 응답 대기", False, INFO),
    (0, 2, "소규모 확률", "N=1 → 1.0%", "N=10 → 9.6%", False, WARN),
    (0, 3, "꼬리 영향 제한", "지연 노출 <10%", "기본 타임아웃", False, OK),
    # Lane 1: 대규모 팬아웃
    (1, 1, "대규모 팬아웃", "N=50 · N=100", "1노드 지연=전체", False, WARN),
    (1, 2, "꼬리 확률 증폭", "N=50 → 39.5%", "N=100 → 63.4%", True, ACC),
    (1, 3, "꼬리 지연 폭발", "63.4% 요청 지연", "SLO 위반 위험", False, BAD),
    # Lane 2: Hedged Request 완화 경로
    (2, 1, "p95 경과 감지", "1차 응답 지연", "예: 10ms 대기", False, INFO),
    (2, 2, "Hedged Request", "보조 요청 발행", "타 레플리카 병렬", False, INFO),
    (2, 3, "선착 응답 채택", "잔여 요청 취소", "추가 부하 ~2%", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.2)
        t_col = BAD
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="12", sw=1.2)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = col if col == WARN else INK

    t_sz = 14 if has_kr(title) else 13
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 11
    d.t(cx, y + 48, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle", 600 if focal else 400)

    s2_sz = 13 if has_kr(l2) else 11
    s2_col = BAD if col == BAD else (ACC if focal else (OK if col == OK else MUTED))
    d.t(cx, y + 70, l2, s2_sz, s2_col, KR if has_kr(l2) else MONO, "middle", 600 if col in (BAD, ACC, OK) else 400)

# ── 5. 범례 ────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("요청·완화", INFO),
        ("팬아웃 증가", WARN),
        ("꼬리 증폭(Focal)", ACC),
        ("SLO 위반", BAD),
        ("완화·안정", OK),
    ],
)

out = ASSETS / "01-01.tail-at-scale-fanout.svg"
d.save(str(out))
print("ok", out.name, W, H)
