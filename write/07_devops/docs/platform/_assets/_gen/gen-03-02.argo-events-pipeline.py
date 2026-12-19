#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""Argo Events 구성요소(EventSource·EventBus·Sensor·Trigger) 간 CloudEvent 파이프라인.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

# ── 레이아웃 공식 (§2 parametric grid, 모든 좌표 4의 배수) ──────────────────
W, H = 960, 632
LABEL_W = 120
STEP_W = 164
RIGHT_PAD = 20
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 108
NODE_W = 140
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 12
Y_END = Y_LANES + N_LANES * LANE_H  # 568
LEG_Y = 584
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
    "DATA FLOW · 03-02 · ARGO EVENTS PIPELINE",
    "Argo Events 구성요소 CloudEvent 흐름",
    "외부 소스(Alertmanager Webhook, Kafka, K8s Watch)에서 발생한 이벤트를 EventSource 가 CloudEvents v1.0 형식으로 변환해 "
    "NATS JetStream 기반 EventBus 에 발행한다. Sensor 가 조건 필터를 평가하고 podName 파라미터를 추출해 "
    "Argo Workflow CR 생성과 Slack 알림 Trigger 를 실행한다.",
    lead="외부 이벤트가 EventSource 에서 CloudEvent 로 표준화된 뒤 EventBus 와 Sensor 를 거쳐 Workflow CR 과 알림으로 이어집니다",
)

# ── 1. 단계 헤더 (01..05, 04 SENSOR 가 유일한 Focal 단계) ────────────────────
steps = [
    ("01", "SOURCE", False),
    ("02", "INGEST", False),
    ("03", "BUS", False),
    ("04", "SENSOR", True),
    ("05", "TRIGGER", False),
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
    ("외부 소스", "EXT", INFO),
    ("수집 · 버스", "BUS", INFO),
    ("센서 · 실행", "CTL", ACC),
    ("알림 채널", "OPS", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 44, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 66, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# ── 3. 화살표 먼저 그림 (z-order 규칙, 직각 단일 꺾임만 허용, Focal 1개만 라벨) ─
# (0,0) -> (1,1) 직각 꺾임 (수평 후 수직 하강)
x00, _, w00, _ = node_rect(0, 0)
x11, y11, w11, _ = node_rect(1, 1)
d.arrow([(x00 + w00, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y11)], INFO, "info", 1.5)

# (1,1) -> (1,2) 수평
x12, _, w12, _ = node_rect(1, 2)
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], INFO, "info", 1.5)

# (1,2) -> (2,3) Focal 교차 레인 화살표 (유일한 라벨 화살표)
x23, y23, w23, h23 = node_rect(2, 3)
d.arrow([(x12 + w12, lane_cy(1)), (step_cx(3), lane_cy(1)), (step_cx(3), y23)], ACC, "acc", 1.8)
# paper 마스크 라벨 (빈 셀 (1,3) 안쪽, 수평선 위로 20px 띄움)
d.o.append(f'<rect x="{step_cx(3) - 56}" y="{lane_cy(1) - 34}" width="112" height="20" rx="4" fill="{PAPER}"/>')
d.t(step_cx(3), lane_cy(1) - 20, "CloudEvent v1", 11, ACC, MONO, "middle", 600)

# (2,3) -> (2,4) 수평 (Workflow CR 트리거)
x24, _, _, _ = node_rect(2, 4)
d.arrow([(x23 + w23, lane_cy(2)), (x24, lane_cy(2))], OK, "ok", 1.5)

# (2,3) -> (3,4) 직각 꺾임 (수직 하강 후 수평 진입 — Slack 알림 트리거)
x34, _, _, _ = node_rect(3, 4)
d.arrow([(step_cx(3), y23 + h23), (step_cx(3), lane_cy(3)), (x34, lane_cy(3))], OK, "ok", 1.5)

# ── 4. 노드 사각형 (빈 셀은 그리지 않음) ────────────────────────────────────
# (lane, step, title, sub, tool, focal, col)
nodes = [
    (0, 0, "외부 소스", "Alertmanager Hook", "Kafka · K8s Watch", False, INFO),
    (1, 1, "EventSource", "CloudEvent 변환", "20+ 소스 지원", False, INFO),
    (1, 2, "EventBus", "NATS JetStream", "내구성 스트림", False, INFO),
    (2, 3, "Sensor", "필터 · 조건 평가", "추출: podName", True, ACC),
    (2, 4, "Workflow CR", "Argo Workflows", "복구 DAG 생성", False, OK),
    (3, 4, "Slack 알림", "운영 채널 통지", "Slack Trigger", False, OK),
]

for k, j, title, sub, tool, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else INK

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s_sz = 13 if has_kr(sub) else 11
    d.t(cx, y + 48, sub, s_sz, INK if focal else MUTED, KR if has_kr(sub) else MONO, "middle", 600 if focal else 400)

    tl_sz = 13 if has_kr(tool) else 11
    d.t(cx, y + 72, tool, tl_sz, MUTED, KR if has_kr(tool) else MONO, "middle")

# ── 5. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("수집 · 내구성 전송", INFO),
        ("필터 · 매핑(Focal)", ACC),
        ("트리거 실행 · 알림", OK),
    ],
)

out = ASSETS / "03-02.argo-events-pipeline.svg"
d.save(str(out))
print(f"wrote {out.name}")
