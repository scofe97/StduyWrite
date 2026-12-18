#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""HTTP(Istio) → Kafka → Consumer → 후속 HTTP 전 구간 헤더 전파와 3단절 지점 대비 데이터 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 1000, 560
LABEL_W = 96
STEP_W = 148
RIGHT_PAD = 16
N_STEPS = 6
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 100
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 116
NODE_W = 128
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 488
LEG_Y = 512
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
    "DATA FLOW · E2E CONTEXT & ROUTING PROPAGATION",
    "HTTP·Kafka·후속 HTTP 전 구간 헤더 전파와 3단절 지점",
    "Ingress(Istio) 에서 유입된 traceparent(00-4bf9…-01), baggage(x-env=canary,x-swimlane=v2), "
    "x-swimlane: v2 헤더가 Service A, Kafka Record Headers, Service B(RecordInterceptor 와 RestClient), "
    "Envoy Sidecar 를 거쳐 Service C(v2) 에 도달하는 복구 경로와 3곳의 단절 지점 탈락을 대비한다.",
    lead="traceparent(00-4bf9…-01)·baggage(x-env=canary,x-swimlane=v2)·x-swimlane: v2 의 복구 경로와 3단절 탈락 대비",
)

# 1. 단계 헤더 (01..06, 04 CONSUMER 가 유일한 Focal)
steps = [
    ("01", "INGRESS", False),
    ("02", "PRODUCER", False),
    ("03", "KAFKA", False),
    ("04", "CONSUMER", True),
    ("05", "SIDECAR", False),
    ("06", "TARGET", False),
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
    ("HTTP·메시", "MESH", INFO),
    ("Kafka·앱", "BRIDGE", ACC),
    ("3단절 탈락", "DROP", BAD),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙: 모든 연결선은 노드 사각형보다 뒤에 위치)
# 3-1. Ingress(0,0) -> Service A(1,1): 오른쪽으로 나가 빈 셀(0,1)에서 직각 하강
x0, y0, w0, h0 = node_rect(0, 0)
x1, y1, w1, h1 = node_rect(1, 1)
d.arrow([(x0 + w0, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y1)], INFO, "info", 1.5)

# 3-2. Service A(1,1) -> Kafka Headers(1,2) -> Service B(1,3)
x2, y2, w2, h2 = node_rect(1, 2)
x3, y3, w3, h3 = node_rect(1, 3)
d.arrow([(x1 + w1, lane_cy(1)), (x2, lane_cy(1))], OK, "ok", 1.5)
d.arrow([(x2 + w2, lane_cy(1)), (x3, lane_cy(1))], OK, "ok", 1.5)

# 3-3. Focal 화살표: Service B(1,3) -> Envoy Sidecar(0,4) (유일한 라벨 화살표)
x4, y4, w4, h4 = node_rect(0, 4)
x5, y5, w5, h5 = node_rect(0, 5)
d.arrow([(step_cx(3), y3), (step_cx(3), lane_cy(0)), (x4, lane_cy(0))], ACC, "acc", 1.8)
# paper 마스크 라벨 (빈 셀 (0,3) 안쪽, 선 위쪽에 배치해 text-line 회피)
d.o.append(f'<rect x="{step_cx(3) - 40}" y="{lane_cy(0) - 34}" width="104" height="20" rx="4" fill="{PAPER}"/>')
d.t(step_cx(3) + 12, lane_cy(0) - 20, "x-swimlane: v2", 11, ACC, MONO, "middle", 600)

# 3-4. Envoy Sidecar(0,4) -> Service C v2(0,5)
d.arrow([(x4 + w4, lane_cy(0)), (x5, lane_cy(0))], OK, "ok", 1.5)

# 3-5. 3단절 탈락 경로 (수직 하강 점선 BAD + Lane 2 실패 전파)
d1x, d1y, d1w, d1h = node_rect(2, 1)
d2x, d2y, d2w, d2h = node_rect(2, 2)
d3x, d3y, d3w, d3h = node_rect(2, 3)
d4x, d4y, d4w, d4h = node_rect(2, 4)
d5x, d5y, d5w, d5h = node_rect(2, 5)

d.arrow([(step_cx(1), y1 + h1), (step_cx(1), d1y)], BAD, "bad", 1.3, "4 3")
d.arrow([(step_cx(2), y2 + h2), (step_cx(2), d2y)], BAD, "bad", 1.3, "4 3")
d.arrow([(step_cx(3), y3 + h3), (step_cx(3), d3y)], BAD, "bad", 1.3, "4 3")
d.arrow([(d1x + d1w, lane_cy(2)), (d2x, lane_cy(2))], BAD, "bad", 1.2, "4 3")
d.arrow([(d2x + d2w, lane_cy(2)), (d3x, lane_cy(2))], BAD, "bad", 1.2, "4 3")
d.arrow([(d3x + d3w, lane_cy(2)), (d4x, lane_cy(2))], BAD, "bad", 1.2, "4 3")
d.arrow([(d4x + d4w, lane_cy(2)), (d5x, lane_cy(2))], BAD, "bad", 1.2, "4 3")

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: HTTP·메시
    (0, 0, "Ingress (Istio)", "00-4bf9…-01", "x-swimlane: v2", False, INFO),
    (0, 4, "Envoy Sidecar", "VS exact: v2", "x-swimlane: v2", False, INFO),
    (0, 5, "Service C (v2)", "v2 라우팅 성공", "trace 4bf9…", False, OK),
    # Lane 1: Kafka·앱 브리지
    (1, 1, "Service A", "obs=true", "헤더 직렬화", False, OK),
    (1, 2, "Kafka Headers", "traceparent", "baggage·v2", False, OK),
    (1, 3, "Service B", "RecordInterceptor", "RestClient 주입", True, ACC),
    # Lane 2: 3단절 지점 및 실패 결과
    (2, 1, "✕ 단절 1", "obs=false·Outbox", "Kafka 헤더 누락", False, BAD),
    (2, 2, "✕ 단절 2", "컨슈머 스레드", "컨텍스트 미복원", False, BAD),
    (2, 3, "✕ 단절 3", "사이드카 한계", "HTTP 재주입 누락", False, BAD),
    (2, 4, "Envoy (기본)", "헤더 없음", "기본 라우트 v1", False, BAD),
    (2, 5, "Service C (v1)", "v1 폴백 오라우팅", "고아 Span 분리", False, BAD),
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
        t_col = OK if col == OK and k == 0 else INK

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 10.5
    d.t(cx, y + 48, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")

    s2_sz = 13 if has_kr(l2) else 10.5
    d.t(cx, y + 70, l2, s2_sz, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("HTTP·메시 경유", INFO),
        ("정상 전파·복구", OK),
        ("브리지 핵심(Focal)", ACC),
        ("3단절 탈락 경로", BAD),
    ],
)

out = ASSETS / "03-01.e2e-context-propagation.svg"
d.save(str(out))
print(f"wrote {out.name}")
