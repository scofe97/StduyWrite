#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""KEDA 내부 구조와 외부 트리거·HPA·워크로드 연결 흐름.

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

W, H = 960, 540
LEG_Y = 492
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 3단 존 · 3행 고정 그리드 (모든 좌표 4의 배수)
Z1_X, Z1_W = 16, 204
Z2_X, Z2_W = 296, 256
Z3_X, Z3_W = 672, 272
Z_Y = 104
Z1_H = 248  # Row 0~1 만 감싸 빈 공간 제거
Z_H = 368   # Row 0~2

B1_X, B1_W = 28, 180   # right = 208
B2_X, B2_W = 308, 232  # right = 540
B3_X, B3_W = 684, 248  # right = 932

ROW_Y = [136, 260, 384]
ROW_H = 72
ROW_CY = [y + ROW_H // 2 for y in ROW_Y]  # [172, 296, 420]


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def elbow(x1, y1, xm, y2, x2):
    """둥근 직각 2절 경로(r=8)."""
    dy = 8 if y2 > y1 else -8
    return f"M {x1} {y1} H {xm - 8} Q {xm} {y1} {xm} {y1 + dy} V {y2 - dy} Q {xm} {y2} {xm + 8} {y2} H {x2}"


def label_pill(d, cx, cy, txt, c, size=13):
    kr = has_kr(txt)
    tw = sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in txt) + 12
    d.o.append(
        f'<rect x="{cx - tw / 2:.1f}" y="{cy - 12}" width="{tw:.1f}" height="20" rx="4" fill="{PAPER}"/>'
    )
    d.t(cx, cy + 3, txt, size, c, KR if kr else MONO, "middle", 600)


d = D(
    W,
    H,
    "ARCHITECTURE · KEDA CONTROL PLANE",
    "KEDA 3컴포넌트와 HPA·워크로드 연결 구조",
    "외부 이벤트 소스(Kafka·SQS·Prometheus)와 TriggerAuthentication 인증 정보를 "
    "Metrics API Server 와 KEDA Operator 가 읽어 0↔1 직접 제어, HPA 1↔N 위임, "
    "ScaledJob 배치 기동으로 연결하며 Admission Webhooks 가 CRD 적용 시 충돌을 차단합니다.",
    lead="KEDA Operator 가 0↔1 활성과 HPA 생성을 맡고 Metrics API Server 가 외부 메트릭을 HPA 에 전달합니다",
)

# 1. 존 배경 (z-order: 배경 -> 존 -> 화살표 -> 상자)
d.zone(Z1_X, Z_Y, Z1_W, Z1_H, "EXTERNAL", size=12, c=MUTED)
d.zone(Z2_X, Z_Y, Z2_W, Z_H, "KEDA", size=12, c=MUTED)
d.zone(Z3_X, Z_Y, Z3_W, Z_H, "WORKLOADS", size=12, c=MUTED)

# 2. 직각 화살표 (교차 0건, 상자보다 먼저 그림)
# (a) 외부 이벤트 소스 -> Metrics API Server (수평)
d.arrow([(B1_X + B1_W, ROW_CY[0]), (B2_X, ROW_CY[0])], INFO, "info", 1.5)
d.t((B1_X + B1_W + B2_X) // 2, ROW_CY[0] - 10, "메트릭", 13, INFO, KR, "middle", 600)

# (b) 외부 이벤트 소스 -> KEDA Operator (둥근 직각 2절, x=252)
d.path(elbow(B1_X + B1_W, ROW_Y[0] + 56, 252, ROW_Y[1] + 20, B2_X), INFO, 1.4, m="info")
label_pill(d, 252, 232, "30s", INFO, 11)

# (c) TriggerAuth -> KEDA Operator (점선 수평, y=312)
d.arrow([(B1_X + B1_W, ROW_Y[1] + 52), (B2_X, ROW_Y[1] + 52)], WARN, "warn", 1.3, dash="4 3")
d.t((B1_X + B1_W + B2_X) // 2, ROW_Y[1] + 42, "인증", 13, WARN, KR, "middle", 600)

# (d) Admission Webhooks -> KEDA Operator (수직 상향, 점선)
d.arrow([(B2_X + B2_W // 2, ROW_Y[2]), (B2_X + B2_W // 2, ROW_Y[1] + ROW_H)], WARN, "warn", 1.3, dash="4 3")
d.t(B2_X + B2_W // 2 + 12, ROW_Y[1] + ROW_H + 30, "CRD 검증", 13, WARN, KR, "start", 600)

# (e) Metrics API Server -> K8s HPA (수평, y=164)
d.arrow([(B2_X + B2_W, ROW_Y[0] + 28), (B3_X, ROW_Y[0] + 28)], INFO, "info", 1.5)
d.t((B2_X + B2_W + B3_X) // 2, ROW_Y[0] + 18, "메트릭 제공", 13, INFO, KR, "middle", 600)

# (f) KEDA Operator -> K8s HPA (점선 둥근 직각, x=592, y=272 -> y=192)
d.path(elbow(B2_X + B2_W, ROW_Y[1] + 12, 592, ROW_Y[0] + 56, B3_X), ACC, 1.3, m="acc", dash="4 3")
label_pill(d, 592, 232, "HPA 생성", ACC, 13)

# (g) KEDA Operator -> Deployment · StatefulSet (Focal 수평, y=296)
d.arrow([(B2_X + B2_W, ROW_CY[1]), (B3_X, ROW_CY[1])], ACC, "acc", 1.8)
d.t(638, ROW_CY[1] - 10, "0↔1 직접", 13, ACC, KR, "middle", 600)

# (h) K8s HPA -> Deployment · StatefulSet (수직 하향)
d.arrow([(B3_X + B3_W // 2, ROW_Y[0] + ROW_H), (B3_X + B3_W // 2, ROW_Y[1])], OK, "ok", 1.6)
d.t(B3_X + B3_W // 2 + 12, ROW_Y[0] + ROW_H + 30, "1↔N 조정", 13, OK, KR, "start", 600)

# (i) KEDA Operator -> K8s Batch Job (점선 둥근 직각, x=592, y=320 -> y=420)
d.path(elbow(B2_X + B2_W, ROW_Y[1] + 60, 592, ROW_CY[2], B3_X), ACC, 1.3, m="acc", dash="4 3")
label_pill(d, 592, 376, "Job 생성", ACC, 13)

# 3. 노드 상자 (유일한 Focal = KEDA Operator)
nodes = [
    (B1_X, ROW_Y[0], B1_W, ROW_H, "외부 소스", "Kafka lag=120", "SQS · Prom", "box", INFO),
    (B1_X, ROW_Y[1], B1_W, ROW_H, "TriggerAuth", "Secret · Vault", "IRSA", "tone", WARN),
    (B2_X, ROW_Y[0], B2_W, ROW_H, "Metrics API Server", "external.metrics.k8s.io", None, "box", INFO),
    (B2_X, ROW_Y[1], B2_W, ROW_H, "KEDA Operator", "0↔1 활성 · HPA", None, "focal", ACC),
    (B2_X, ROW_Y[2], B2_W, ROW_H, "Admission Webhooks", "중복 타깃 차단", None, "tone", WARN),
    (B3_X, ROW_Y[0], B3_W, ROW_H, "K8s HPA", "1↔N 계산 · 15s", None, "tone", OK),
    (B3_X, ROW_Y[1], B3_W, ROW_H, "Deployment · StatefulSet", "replicas 0 ↔ 1 ↔ N", None, "tone", OK),
    (B3_X, ROW_Y[2], B3_W, ROW_H, "Batch Job", "ScaledJob 대상", None, "box", INFO),
]

for x, y, w, h, title, sub1, sub2, style, col in nodes:
    cx = x + w // 2
    if style == "focal":
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif style == "tone":
        d.tone(x, y, w, h, col, r=6, op="12", sw=1.2)
        t_col = col
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    t_kr = has_kr(title)
    if sub2 is None:
        d.t(cx, y + 29, title, 13, t_col, KR if t_kr else MONO, "middle", 600)
        s_kr = has_kr(sub1)
        sc = INK if style == "focal" else MUTED
        d.t(cx, y + 53, sub1, 13 if s_kr else 12, sc, KR if s_kr else MONO, "middle")
    else:
        d.t(cx, y + 23, title, 13, t_col, KR if t_kr else MONO, "middle", 600)
        for idx, sub in enumerate((sub1, sub2)):
            s_kr = has_kr(sub)
            d.t(cx, y + 44 + idx * 18, sub, 13 if s_kr else 11, MUTED, KR if s_kr else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("외부 지표·Job", INFO),
        ("KEDA Operator (0↔1)", ACC),
        ("HPA · 워크로드 (1↔N)", OK),
        ("인증·Webhook 검증", WARN),
    ],
)

out = ASSETS / "01-01.keda-architecture-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")
