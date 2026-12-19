#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""Micrometer Observation API 단일 계측이 메트릭(Prometheus Pull)과 트레이스(OTLP Push)로 분기되는 흐름.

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

W, H = 1000, 560
LABEL_W = 100
STEP_W = 176
RIGHT_PAD = 20
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 116
NODE_W = 148
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 484
LEG_Y = 508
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
    "MICROMETER · OBSERVATION PIPELINE",
    "Observation API 단일 계측의 메트릭·트레이스 분기",
    "앱의 @Observed 와 HTTP 요청 계측은 ObservationRegistry 를 거쳐 상단 MeterRegistry 와 하단 Tracer 로 분기된다. "
    "JVM·Tomcat·HikariCP 바인더는 MeterRegistry 에 직접 등록된다. "
    "메트릭 경로는 LowCardinality 태그만 /actuator/prometheus 로 노출해 Prometheus 가 Pull 로 수집하고, "
    "트레이스 경로는 Low 와 HighCardinality 속성을 모두 OTLP Push 로 OTel Collector 와 Trace Backend 에 보낸다.",
    lead="단일 Observation 계측이 메트릭(Low 태그 Pull)과 트레이스(Low+High Push)로 분기하고, 자동 바인더는 MeterRegistry 로 직결됩니다",
)

# 1. 단계 헤더 (01..05, 02 OBSERVATION 이 유일한 Focal)
steps = [
    ("01", "INSTRUMENT", False),
    ("02", "OBSERVATION", True),
    ("03", "HANDLER", False),
    ("04", "EXPORT", False),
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
    ("메트릭 경로", "METRIC", OK),
    ("통합 계측", "OBS", ACC),
    ("트레이스 경로", "TRACE", INFO),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 44, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙 — 직각 경로만 사용)
x00, y00, w00, h00 = node_rect(0, 0)
x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x02, y02, w02, h02 = node_rect(0, 2)
x03, y03, w03, h03 = node_rect(0, 3)
x04, y04, w04, h04 = node_rect(0, 4)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)

# (0,0) -> (0,2): MeterBinder -> MeterRegistry 직결
d.arrow([(x00 + w00, lane_cy(0)), (x02, lane_cy(0))], OK, "ok", 1.4)

# (1,0) -> (1,1): 앱 계측 -> ObservationRegistry
d.arrow([(x10 + w10, lane_cy(1)), (x11, lane_cy(1))], ACC, "acc", 1.6)

# (1,1) -> (0,2): 상단 메트릭 분기 (LowCardinality 만)
d.arrow(
    [(x11 + w11, lane_cy(1) - 16), (step_cx(2), lane_cy(1) - 16), (step_cx(2), y02 + h02)],
    OK,
    "ok",
    1.6,
)
# (1,1) -> (2,2): 하단 트레이스 분기 (Low + HighCardinality)
d.arrow(
    [(x11 + w11, lane_cy(1) + 16), (step_cx(2), lane_cy(1) + 16), (step_cx(2), y22)],
    INFO,
    "info",
    1.6,
)

# 분기 경계 라벨 (세로 선 오른쪽 16px 간격, start 정렬, 가로선과 충분히 이격)
d.t(step_cx(2) + 16, Y_LANES + LANE_H + 22, "Low 만", 13, OK, KR, "start", 600)
d.t(step_cx(2) + 16, Y_LANES + 2 * LANE_H - 14, "Low + High", 12, INFO, MONO, "start", 600)

# 상단 메트릭 파이프라인: (0,2) -> (0,3) -> (0,4)
d.arrow([(x02 + w02, lane_cy(0)), (x03, lane_cy(0))], OK, "ok", 1.5)
d.arrow([(x03 + w03, lane_cy(0)), (x04, lane_cy(0))], OK, "ok", 1.5, "5 4")

# 하단 트레이스 파이프라인: (2,2) -> (2,3) -> (2,4)
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], INFO, "info", 1.5)
d.arrow([(x23 + w23, lane_cy(2)), (x24, lane_cy(2))], INFO, "info", 1.5)

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: 자동 바인더 + 메트릭 경로
    (0, 0, "MeterBinder", "JVM · Tomcat", "HikariCP", False, OK),
    (0, 2, "MeterRegistry", "MeterHandler", "Low 태그만", False, OK),
    (0, 3, "/actuator/prometheus", "OpenMetrics", "Pull 노출", False, OK),
    (0, 4, "Prometheus", "Pull 스크랩", "histogram_quantile", False, OK),
    # Lane 1: 통합 계측
    (1, 0, "App 계측", "@Observed", "MVC · WebClient", False, MUTED),
    (1, 1, "ObservationRegistry", "통합 계측 허브", "Low · High 분리", True, ACC),
    # Lane 2: 트레이스 경로
    (2, 2, "Tracer (Bridge)", "TracingHandler", "Low + High", False, INFO),
    (2, 3, "OTLP Exporter", "Span · traceId", "OTLP Push", False, INFO),
    (2, 4, "OTel Collector", "Tail 샘플링", "Trace Backend", False, INFO),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="10", sw=1.1)
        t_col = OK
    elif col == INFO:
        d.tone(x, y, w, h, INFO, r=6, op="10", sw=1.1)
        t_col = INFO
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=RULE, sw=1.0, r=6)
        t_col = INK

    t_sz = 13 if has_kr(title) else 11
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 11
    d.t(cx, y + 48, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")

    s2_sz = 13 if has_kr(l2) else 11
    d.t(cx, y + 70, l2, s2_sz, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("통합 허브(Focal)", ACC),
        ("메트릭 · Pull", OK),
        ("트레이스 · Push", INFO),
    ],
)

out = ASSETS / "01-02.micrometer-observation-pipeline.svg"
d.save(str(out))
print(f"wrote {out.name}")
