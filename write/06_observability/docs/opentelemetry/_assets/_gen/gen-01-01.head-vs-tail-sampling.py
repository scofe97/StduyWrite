#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""Head Sampling 과 Tail Sampling(load_balancing + Gateway 버퍼) 실제 트레이스 값 흐름 대비.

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

W, H = 1000, 568
LABEL_W = 100
STEP_W = 176
RIGHT_PAD = 20
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 100
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 120
NODE_W = 148
NODE_H = 88
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 500
LEG_Y = 520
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
    "DATA FLOW · HEAD VS TAIL SAMPLING",
    "Head 샘플링과 Tail 샘플링(2티어)의 트레이스 선별 흐름",
    "상단 Head 샘플링은 진입 시 10% 결정으로 trace-B(500) 도 90% 확률로 드롭된다. "
    "하단 Tail 샘플링은 DaemonSet Agent 의 load_balancing exporter(routing_key: traceID) 가 "
    "같은 traceID 스팬을 동일 Gateway Collector 로 모아 decision_wait 후 "
    "trace-B(500) 와 trace-C(2.4s) 를 100% 보존하고 정상 trace-A(200) 는 5% 만 저장한다.",
    lead="Head 는 진입 시 10% 결정으로 500 에러를 잃고, Tail 은 traceID 라우팅 뒤 버퍼에서 에러·고지연을 100% 보존합니다",
)

# 1. 단계 헤더 (01..05, 03 GATEWAY 가 유일한 Focal)
steps = [
    ("01", "APP SDK", False),
    ("02", "AGENT", False),
    ("03", "GATEWAY", True),
    ("04", "POLICY", False),
    ("05", "BACKEND", False),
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
    ("Head 방식", "HEAD", BAD),
    ("Tail Agent", "AGENT", INFO),
    ("Tail GW", "GW", ACC),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 48, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 70, name, 13 if has_kr(name) else 12, INK, KR if has_kr(name) else MONO, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙)
# 3-1. Lane 0 (Head): (0,0) -> (0,1) -> (0,4)
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x04, y04, w04, h04 = node_rect(0, 4)
d.arrow([(x00 + w00, lane_cy(0)), (x01, lane_cy(0))], BAD, "bad", 1.4)
d.arrow([(x01 + w01, lane_cy(0)), (x04, lane_cy(0))], BAD, "bad", 1.3, "5 4")

# 3-2. Lane 1 (Tail Agent): (1,0) -> (1,1)
x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
d.arrow([(x10 + w10, lane_cy(1)), (x11, lane_cy(1))], INFO, "info", 1.5)

# 3-3. Focal 교차 레인 화살표: (1,1) Agent -> (2,2) Gateway #2 (유일한 라벨 화살표)
x22, y22, w22, h22 = node_rect(2, 2)
d.arrow([(x11 + w11, lane_cy(1)), (step_cx(2), lane_cy(1)), (step_cx(2), y22)], ACC, "acc", 1.8)
# paper 마스크 라벨 (빈 셀 (1,2) 안쪽, 선 위쪽에 배치해 text-line 회피)
d.o.append(f'<rect x="{step_cx(2) - 56}" y="{lane_cy(1) - 34}" width="112" height="20" rx="4" fill="{PAPER}"/>')
d.t(step_cx(2), lane_cy(1) - 20, "traceID → GW#2", 11, ACC, MONO, "middle", 600)

# 3-4. Lane 2 (Tail Gateway): (2,2) -> (2,3) -> (2,4)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], OK, "ok", 1.5)
d.arrow([(x23 + w23, lane_cy(2)), (x24, lane_cy(2))], OK, "ok", 1.5)

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: Head Sampling
    (0, 0, "App SDK (진입)", "ParentBased(0.1)", "✕ B(500) 90% 드롭", False, BAD),
    (0, 1, "Agent (단순 전달)", "flags=01 만 수신", "무작위 10% 통과", False, BAD),
    (0, 4, "Backend 저장", "무작위 10%만 저장", "trace-B(500) 누락", False, BAD),
    # Lane 1: Tail Sampling - Agent Tier
    (1, 0, "App SDK (100%)", "trace-A·B(500)", "trace-C(2.4s) 전수", False, INFO),
    (1, 1, "DaemonSet Agent", "load_balancing", "key: traceID", False, INFO),
    # Lane 2: Tail Sampling - Gateway Tier
    (2, 2, "Gateway #2 버퍼", "동일 traceID 집계", "decision_wait: 30s", True, ACC),
    (2, 3, "tail_sampling", "B(500)·C(2.4s) 100%", "정상 A(200) 5%", False, OK),
    (2, 4, "Backend 저장", "B(500)·C(2.4s) 보존", "정상 A(200) 5%", False, OK),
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
    d.t(cx, y + 48, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")

    s2_sz = 13 if has_kr(l2) else 11
    d.t(cx, y + 72, l2, s2_sz, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("수집·traceID 라우팅", INFO),
        ("Gateway 집계(Focal)", ACC),
        ("Tail 정책 선별 저장", OK),
        ("Head 드롭·에러 누락", BAD),
    ],
)

out = ASSETS / "01-01.head-vs-tail-sampling.svg"
d.save(str(out))
print(f"wrote {out.name}")
