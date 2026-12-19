#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
# 01-07 §4 — Staging 배포 완료 → k6 Job 실행(arrival-rate + thresholds) → Prometheus Remote Write · Grafana 상관 분석 및 exit 0/99 승격 분기.
# 본문 근거: 01-07 §4 「파이프라인 편입과 측정 함정」.
# 공식 근거: Grafana k6 Thresholds · Exit Codes(v2.4.0 codes.go) · Prometheus Remote Write Output · Kargo Verification.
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
NODE_W = 160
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
    "GITOPS · 01-07 · DATA FLOW",
    "스테이징 k6 성능 게이트와 메트릭 흐름",
    "Staging 배포가 Healthy에 도달하면 k6 Job이 arrival-rate 200/s 부하를 실행한다. 실행 중 k6는 Prometheus Remote Write로 5초마다 k6_* 시계열을 보내 Grafana에서 앱 CPU·DB 풀과 상관 분석하고, Thresholds 판정 결과에 따라 exit 0이면 Kargo/CI가 Prod 승격을 허용하고 exit 99면 승격을 차단하고 회귀 리포트를 남긴다.",
    lead="k6 Job 은 부하 메트릭을 Prometheus 로 전송하고 Thresholds 종료 코드(0·99)로 Prod 승격을 가릅니다",
)

# ── 1. 단계 헤더 (03 GATE 가 유일한 Focal Step) ────────────────────────
steps = [
    ("01", "DEPLOY", False),
    ("02", "LOAD", False),
    ("03", "GATE", True),
    ("04", "ACTION", False),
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

# ── 2. 레인 배경 및 라벨 (3개 역할 레인) ───────────────────────────────
lanes = [
    ("CD", "배포·승격", INFO),
    ("K6", "부하·판정", ACC),
    ("OBS", "관측·분석", WARN),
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

# ── 3. 화살표 먼저 그림 (z-order 규칙, 교차 0건, 전부 직각) ────────────
# (1) Staging 배포(0,0) -> k6 Job(1,1): right edge -> step_cx(1) -> top edge
x00, y00, w00, h00 = node_rect(0, 0)
x11, y11, w11, h11 = node_rect(1, 1)
d.path(ortho_l(x00 + w00, lane_cy(0), step_cx(1), y11, horiz_first=True), c=INFO, sw=1.4, m="info")

# (2) k6 Job(1,1) -> Thresholds 판정(1,2): 유일한 Focal 화살표 + 유일한 라벨
x12, y12, w12, h12 = node_rect(1, 2)
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], ACC, "acc", 1.8)
mx = (x11 + w11 + x12) // 2
d.o.append(f'<rect x="{mx - 20}" y="{lane_cy(1) - 26}" width="40" height="16" rx="3" fill="{PAPER}"/>')
d.t(mx, lane_cy(1) - 14, "SLO", 11, ACC, MONO, "middle", 700)

# (3) k6 Job(1,1) -> Prometheus RW(2,2): bottom edge -> lane_cy(2) -> left edge (비동기 스트림 점선)
x22, y22, w22, h22 = node_rect(2, 2)
d.path(ortho_l(step_cx(1), y11 + h11, x22, lane_cy(2), horiz_first=False), c=WARN, sw=1.3, m="warn", dash="4 3")

# (4) Prometheus RW(2,2) -> Grafana(2,3): straight right
x23, y23, w23, h23 = node_rect(2, 3)
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], WARN, "warn", 1.4)

# (5) Thresholds 판정(1,2) -> Prod 승격(0,3): top edge -> lane_cy(0) -> left edge (exit 0)
x03, y03, w03, h03 = node_rect(0, 3)
d.path(ortho_l(step_cx(2), y12, x03, lane_cy(0), horiz_first=False), c=OK, sw=1.5, m="ok")

# (6) Thresholds 판정(1,2) -> 승격 차단(1,3): straight right (exit 99)
x13, y13, w13, h13 = node_rect(1, 3)
d.arrow([(x12 + w12, lane_cy(1)), (x13, lane_cy(1))], BAD, "bad", 1.5)

# ── 4. 노드 (빈 셀은 그리지 않음, Focal 노드 1곳: Thresholds 판정) ─────
nodes = [
    # Lane 0: CD / GitOps
    (0, 0, "Staging 배포", "Argo CD Healthy", "v1.8.0", False, INFO),
    (0, 3, "Prod 승격 허용", "exit 0 · verifiedIn", "Kargo·Rollouts", False, OK),
    # Lane 1: k6 Runner
    (1, 1, "k6 Job 실행", "rate 200/s", "pre 50·max 200", False, INFO),
    (1, 2, "Thresholds 판정", "p99<500ms·err<1%", "exit 0 / 99", True, ACC),
    (1, 3, "승격 차단", "exit 99 Failed", "회귀 리포트", False, BAD),
    # Lane 2: Observability
    (2, 2, "Prometheus RW", "remote_write 5s", "k6_* 시계열", False, WARN),
    (2, 3, "Grafana 분석", "p99 × CPU·DB", "병목 상관", False, WARN),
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
    d.t(cx, y + 48, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")

    s2_sz = 13 if has_kr(l2) else 11
    s2_col = BAD if col == BAD else (ACC if focal else (OK if col == OK else MUTED))
    d.t(cx, y + 70, l2, s2_sz, s2_col, KR if has_kr(l2) else MONO, "middle", 600 if col in (BAD, ACC, OK) else 400)

# ── 5. 범례 ────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("배포·실행", INFO),
        ("Thresholds(Focal)", ACC),
        ("exit 0 승격", OK),
        ("exit 99 차단", BAD),
        ("RW·상관 분석", WARN),
    ],
)

out = ASSETS / "01-07.k6-ci-perf-gate.svg"
d.save(str(out))
print("ok", out.name, W, H)
