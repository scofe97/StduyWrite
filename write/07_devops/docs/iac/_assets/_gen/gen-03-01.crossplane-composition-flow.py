#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""03-01 §2 — Crossplane XR 요청부터 XRD 검증·Composition Function 렌더링·MR 3종 조정·AWS API 생성·K8s Secret 출력 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 03-01 §2 「핵심 구성 요소 — Provider·MR·XRD·Composition·Function」.
공식 근거: Crossplane Docs v2.5 (Providers, Managed Resources, XRDs, Compositions, Functions).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO

# ── 레이아웃 공식 (§2 parametric grid, 모든 좌표 4의 배수) ──────────────────
W, H = 960, 648
LABEL_W = 120
STEP_W = 164
RIGHT_PAD = 20
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 112
NODE_W = 144
NODE_H = 88
NODE_PAD = (LANE_H - NODE_H) // 2  # 12
Y_END = Y_LANES + N_LANES * LANE_H  # 584
LEG_Y = 600
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def use_kr(txt):
    s = str(txt)
    return any("가" <= ch <= "힣" for ch in s) or "·" in s


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · 03-01 · CROSSPLANE COMPOSITION",
    "Crossplane XR 요청에서 AWS 리소스·Secret 생성 흐름",
    "개발자가 Git과 Argo CD로 추상 XR(XPostgreSQL: 50GB)을 선언하면 XRD가 스키마를 검증하고, "
    "Composition과 Composition Function 파이프라인이 RDS Instance, SubnetGroup, SecurityGroup 3개 MR을 렌더링한다. "
    "Provider 조정 루프가 AWS API로 실제 클라우드 리소스를 생성·유지하고 접속 정보를 앱 네임스페이스의 K8s Secret으로 출력한다.",
    lead="추상 XR 선언(XPostgreSQL: 50GB) 한 번이 Composition 파이프라인을 거쳐 MR 3종 조정과 AWS·Secret 생성으로 이어집니다",
)

# ── 1. 단계 헤더 (01..05, 03 COMPOSE 가 유일한 Focal 단계) ────────────────────
steps = [
    ("01", "REQUEST", False),
    ("02", "SCHEMA", False),
    ("03", "COMPOSE", True),
    ("04", "RECONCILE", False),
    ("05", "PROVISION", False),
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

# ── 2. 레인 배경 및 라벨 (4개 역할 레인) ──────────────────────────────────────
lanes = [
    ("개발자 · 앱", "DEV", INFO),
    ("플랫폼 API", "API", ACC),
    ("Provider 루프", "PRV", OK),
    ("클라우드 API", "AWS", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# ── 3. 화살표 먼저 그림 (z-order 규칙, 직각 단일 꺾임, Focal 1개만 라벨) ────
# (0,0) -> (1,1) 직각 꺾임: XR 제출 -> XRD 스키마 검증
x00, _, w00, _ = node_rect(0, 0)
_, y11, _, _ = node_rect(1, 1)
d.arrow([(x00 + w00, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y11)], INFO, "info", 1.5)

# (1,1) -> (1,2) 수평: XRD 스키마 검증 -> Composition + Function
x11, _, w11, _ = node_rect(1, 1)
x12, _, w12, _ = node_rect(1, 2)
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], INFO, "info", 1.5)

# (1,2) -> (2,3) Focal 교차 레인 화살표 (유일한 라벨 화살표): Composition -> MR 3개
_, y23, _, _ = node_rect(2, 3)
d.arrow([(x12 + w12, lane_cy(1)), (step_cx(3), lane_cy(1)), (step_cx(3), y23)], ACC, "acc", 1.8)
# paper 마스크 라벨 (빈 셀 (1,3) 안쪽, 수평선 위로 20px 띄워 text-line 회피)
d.o.append(f'<rect x="{step_cx(3) - 52}" y="{lane_cy(1) - 34}" width="104" height="20" rx="4" fill="{PAPER}"/>')
d.t(step_cx(3), lane_cy(1) - 20, "MR 3종 렌더링", 13, ACC, KR, "middle", 600)

# (2,3) -> (3,4) 직각 꺾임: Provider 루프 -> AWS API 생성
x23, _, w23, _ = node_rect(2, 3)
_, y34, _, _ = node_rect(3, 4)
d.arrow([(x23 + w23, lane_cy(2) + 16), (step_cx(4), lane_cy(2) + 16), (step_cx(4), y34)], OK, "ok", 1.5)

# (2,3) -> (0,4) 직각 꺾임: Provider 루프 -> K8s Secret 출력 (빈 셀 (1,4) 통과)
_, y04, _, h04 = node_rect(0, 4)
d.arrow([(x23 + w23, lane_cy(2) - 16), (step_cx(4), lane_cy(2) - 16), (step_cx(4), y04 + h04)], OK, "ok", 1.5)

# ── 4. 노드 사각형 (빈 셀은 그리지 않음) ────────────────────────────────────
# (lane, step, title, lines[], focal, col)
nodes = [
    (0, 0, "XR 생성 요청", ["XPostgreSQL: 50GB", "Git · Argo CD"], False, INFO),
    (1, 1, "XRD 스키마 검증", ["storageGB · version", "XR CRD 계약"], False, INFO),
    (1, 2, "Composition · Fn", ["Function 파이프라인", "Go · Python · KCL"], True, ACC),
    (2, 3, "MR 3개 조정 루프", ["RDS Instance", "SubnetGroup", "SecurityGroup"], False, OK),
    (3, 4, "AWS API 생성", ["RDS · Subnet · SG", "드리프트 자동 복구"], False, OK),
    (0, 4, "K8s Secret 출력", ["endpoint · password", "App Namespace"], False, OK),
]

for k, j, title, lines, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else INK

    t_sz = 13 if use_kr(title) else 12
    if len(lines) == 3:
        d.t(cx, y + 22, title, t_sz, t_col, KR if use_kr(title) else MONO, "middle", 600)
        ys = [y + 42, y + 60, y + 78]
    else:
        d.t(cx, y + 26, title, t_sz, t_col, KR if use_kr(title) else MONO, "middle", 600)
        ys = [y + 50, y + 72]

    for idx, line in enumerate(lines):
        has_hangul = any("가" <= ch <= "힣" for ch in line)
        sz = 13 if has_hangul else (12 if use_kr(line) else 11)
        lc = INK if (focal and idx == 0) else MUTED
        d.t(cx, ys[idx], line, sz, lc, KR if use_kr(line) else MONO, "middle", 600 if (focal and idx == 0) else 400)

# ── 5. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("XR 선언 · 스키마", INFO),
        ("Composition(Focal)", ACC),
        ("MR 조정 · AWS · Secret", OK),
    ],
)

out = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "03-01.crossplane-composition-flow.svg")
d.save(out)
print("wrote", pathlib.Path(out).name, W, H)
