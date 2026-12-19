#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""Build Once, Deploy Many 단일 빌드 digest 고정 승격과 환경별 재빌드 안티패턴 대조.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

# ── 레이아웃 공식 (§2 parametric grid, 모든 좌표 4의 배수) ──────────────────
W, H = 960, 548
LABEL_W = 104
STEP_W = 168
RIGHT_PAD = 16
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 116
NODE_W = 144
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 484
LEG_Y = 500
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
    "DATA FLOW · BUILD ONCE DEPLOY MANY · DIGEST PROMOTION",
    "단일 빌드 digest 고정 승격과 환경별 재빌드 대조",
    "상단 안티패턴 레인은 Commit a1b2c3 을 환경마다 재빌드해 dev(sha256:2a09), staging(sha256:4d11), "
    "prod(sha256:7c22) 가 서로 다른 바이너리가 되는 문제를 보여 준다. "
    "하단 두 레인은 CI 가 단 한 번 빌드·스캔·서명해 Registry 에 저장한 불변 아티팩트 app@sha256:9f8a 를 "
    "dev, staging, prod 까지 동일한 digest 로 승격하는 흐름을 보여 준다.",
    lead="환경마다 재빌드하면 staging(4d11)과 prod(7c22)가 갈라지고, 단일 빌드 후 app@sha256:9f8a 만 승격하면 동일 바이트가 유지됩니다",
)

# 1. 단계 헤더 (01..05, 02 REGISTRY 가 유일한 Focal 단계)
steps = [
    ("01", "CI BUILD", False),
    ("02", "REGISTRY", True),
    ("03", "DEV", False),
    ("04", "STAGING", False),
    ("05", "PROD", False),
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

# 2. 레인 배경 및 라벨
lanes = [
    ("재빌드", "ANTI", BAD),
    ("단일 빌드", "CI", INFO),
    ("환경 승격", "PROMOTE", OK),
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

# 3. 화살표 먼저 그림 (z-order 규칙, 직각 경로만 사용)
# 3-1. Lane 0 (안티패턴): (0,0) -> (0,1) -> (0,2) -> (0,3) -> (0,4)
for j in range(4):
    x1, _, w1, _ = node_rect(0, j)
    x2, _, _, _ = node_rect(0, j + 1)
    d.arrow([(x1 + w1, lane_cy(0)), (x2, lane_cy(0))], BAD, "bad", 1.3, "5 4")

# 3-2. Lane 1 (CI 단일 빌드): (1,0) -> (1,1)
x10, _, w10, _ = node_rect(1, 0)
x11, _, w11, _ = node_rect(1, 1)
d.arrow([(x10 + w10, lane_cy(1)), (x11, lane_cy(1))], INFO, "info", 1.5)

# 3-3. Focal 교차 레인 화살표 (유일한 라벨 화살표): (1,1) Registry -> (2,2) dev 승격
x22, y22, w22, _ = node_rect(2, 2)
d.arrow([(x11 + w11, lane_cy(1)), (step_cx(2), lane_cy(1)), (step_cx(2), y22)], ACC, "acc", 1.8)
# paper 마스크 라벨 (빈 셀 (1,2) 안쪽, 수평선에서 20px 위로 띄워 text-line 회피)
d.o.append(f'<rect x="{step_cx(2) - 62}" y="{lane_cy(1) - 34}" width="124" height="20" rx="4" fill="{PAPER}"/>')
d.t(step_cx(2), lane_cy(1) - 20, "app@sha256:9f8a", 11, ACC, MONO, "middle", 600)

# 3-4. Lane 2 (동일 digest 승격): (2,2) -> (2,3) -> (2,4)
for j in (2, 3):
    x1, _, w1, _ = node_rect(2, j)
    x2, _, _, _ = node_rect(2, j + 1)
    d.arrow([(x1 + w1, lane_cy(2)), (x2, lane_cy(2))], OK, "ok", 1.5)

# 4. 노드 사각형 (빈 셀은 그리지 않음)
# (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: 안티패턴 — 환경별 재빌드
    (0, 0, "Commit a1b2c3", "환경마다 재빌드", "패치·시각 변동", False, BAD),
    (0, 1, "가변 태그 push", "app:stg · :prod", "digest 불일치", False, BAD),
    (0, 2, "dev 배포", "sha256:2a09", "별개 바이너리", False, BAD),
    (0, 3, "staging 배포", "sha256:4d11", "E2E 통과", False, BAD),
    (0, 4, "prod 재빌드", "sha256:7c22", "4d11 ≠ 7c22", False, BAD),
    # Lane 1: CI 단일 빌드 + Registry 불변 저장 (Focal)
    (1, 0, "Commit a1b2c3", "CI 단일 빌드", "스캔 · cosign", False, INFO),
    (1, 1, "Registry 저장", "app@sha256:9f8a", "서명 · SBOM", True, ACC),
    # Lane 2: 동일 digest 승격
    (2, 2, "dev 승격", "app@sha256:9f8a", "통합 검증 통과", False, OK),
    (2, 3, "staging 승격", "app@sha256:9f8a", "E2E 검증 통과", False, OK),
    (2, 4, "prod 배포", "app@sha256:9f8a", "동일 바이트 실행", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.1)
        t_col = BAD
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else INK

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 11
    d.t(cx, y + 48, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle", 600 if focal else 400)

    s2_sz = 13 if has_kr(l2) else 11
    d.t(cx, y + 72, l2, s2_sz, BAD if (k == 0 and j == 4) else MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("환경별 재빌드", BAD),
        ("CI 단일 빌드", INFO),
        ("불변 저장(Focal)", ACC),
        ("동일 digest 승격", OK),
    ],
)

out = ASSETS / "01-02.build-once-promote.svg"
d.save(str(out))
print(f"wrote {out.name}")
