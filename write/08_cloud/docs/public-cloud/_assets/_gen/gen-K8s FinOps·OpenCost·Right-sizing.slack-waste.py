#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-bar
"""8 vCPU 노드 Allocatable(7.5 vCPU) 기준 Pod Requests(5.4 vCPU)와 실제 P95 Usage(2.1 vCPU) 비교.

Request Slack(3.3 vCPU)과 Idle Slack(2.1 vCPU)의 두 낭비 층을 단일 선형 축(0~8 vCPU)에서 대조한다.
선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 960, 504
PX0, PX1 = 204, 876  # 폭 672px -> 84 px / vCPU (0..8 vCPU)
PY0, PY1 = 104, 384
VMAX = 8.0
SCALE = (PX1 - PX0) / VMAX  # 84.0 px / vCPU
LEG_Y = 452
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def vx(v):
    return round(PX0 + v * SCALE)


d = D(
    W,
    H,
    "BAR · K8S NODE RESOURCE SLACK",
    "8 vCPU 노드의 Request Slack 과 Idle Slack 대조",
    "m6i.2xlarge(8 vCPU Capacity, 7.5 vCPU Allocatable) 노드에서 실제 P95 Usage는 2.1 vCPU(28%), "
    "Pod Requests 합계는 5.4 vCPU(72%)입니다. Requests와 Usage의 격차인 Request Slack 3.3 vCPU(44%)는 "
    "팀의 과다 예약이고, Allocatable과 Requests의 격차인 Idle Slack 2.1 vCPU(28%)는 미할당 빈 공간입니다.",
    lead="m6i.2xlarge(Allocatable 7.5 vCPU) 기준 · 과다 예약(Request Slack 3.3)과 빈 공간(Idle Slack 2.1)을 분리합니다",
)

# 1. 수직 그리드선 (0..8 vCPU) + 축선
for v in (0, 2, 4, 6, 8):
    x = vx(v)
    if v == 0:
        d.line(x, PY0, x, PY1, MUTED, 1.0)
    else:
        d.line(x, PY0, x, PY1, RULE, 0.8)
    d.t(x, PY1 + 20, f"{v}", 11, MUTED, MONO, "middle")

d.line(PX0, PY1, PX1, PY1, MUTED, 1.0)
d.t((PX0 + PX1) // 2, PY1 + 42, "CPU 자원량 (vCPU · 0 기준 선형 축)", 13, MUTED, KR, "middle")

# 핵심 경계 수직 점선 (2.1, 5.4, 7.5 vCPU)
x_use = vx(2.1)    # 380
x_req = vx(5.4)    # 658
x_alloc = vx(7.5)  # 834
x_cap = vx(8.0)    # 876

for xb, col in ((x_use, OK), (x_req, ACC), (x_alloc, MUTED)):
    d.line(xb, PY0, xb, PY1, col, 0.9, "3 4")

# 2. 4개 수평 막대 (row stride = 68, bar_h = 44)
ROW_Y = [116, 184, 252, 320]
BAR_H = 44


def row_label(y, title, sub):
    d.t(PX0 - 16, y + 18, title, 13, INK, KR, "end", 600)
    d.t(PX0 - 16, y + 36, sub, 13, MUTED, KR, "end")


# Row 0: 노드 Allocatable (7.5 vCPU) + 시스템 예약 (0.5 vCPU)
y0 = ROW_Y[0]
row_label(y0, "노드 Allocatable", "파드 배치 상한")
d.o.append(f'<rect x="{PX0}" y="{y0}" width="{x_alloc - PX0}" height="{BAR_H}" fill="{PAPER}"/>')
d.box(PX0, y0, x_alloc - PX0, BAR_H, fill=PAPER2, stroke=MUTED, sw=1.1, r=4)
d.t((PX0 + x_alloc) // 2, y0 + 27, "7.5 vCPU (Capacity 8.0 - 시스템 예약 0.5)", 13, INK, KR, "middle", 600)
# 7.5..8.0 시스템 예약 구간
d.o.append(
    f'<rect x="{x_alloc}" y="{y0}" width="{x_cap - x_alloc}" height="{BAR_H}" rx="4" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1" stroke-dasharray="3 3"/>'
)
d.t(x_cap + 10, y0 + 27, "0.5C", 11, MUTED, MONO, "start")

# Row 1: Pod Requests 합계 (5.4 vCPU, Focal) + Idle Slack 격차 (2.1 vCPU)
y1 = ROW_Y[1]
row_label(y1, "Pod Requests 합계", "스케줄·과금 기준")
d.o.append(f'<rect x="{PX0}" y="{y1}" width="{x_req - PX0}" height="{BAR_H}" fill="{PAPER}"/>')
d.tone(PX0, y1, x_req - PX0, BAR_H, ACC, r=4, op="22", sw=1.5)
d.t((PX0 + x_req) // 2, y1 + 27, "5.4 vCPU (payments 3.4 + search 2.0)", 13, ACC, KR, "middle", 600)
# Idle Slack 5.4 -> 7.5
d.o.append(
    f'<rect x="{x_req}" y="{y1}" width="{x_alloc - x_req}" height="{BAR_H}" rx="4" '
    f'fill="{WARN}14" stroke="{WARN}" stroke-width="1.2" stroke-dasharray="5 3"/>'
)
d.t((x_req + x_alloc) // 2, y1 + 19, "Idle Slack (빈 공간)", 13, WARN, KR, "middle", 600)
d.t((x_req + x_alloc) // 2, y1 + 36, "2.1 vCPU (28%)", 11, WARN, MONO, "middle")

# Row 2: 실제 P95 Usage (2.1 vCPU) + Request Slack 격차 (3.3 vCPU)
y2 = ROW_Y[2]
row_label(y2, "실제 P95 Usage", "cAdvisor 실사용")
d.o.append(f'<rect x="{PX0}" y="{y2}" width="{x_use - PX0}" height="{BAR_H}" fill="{PAPER}"/>')
d.tone(PX0, y2, x_use - PX0, BAR_H, OK, r=4, op="20", sw=1.2)
d.t((PX0 + x_use) // 2, y2 + 27, "2.1 vCPU (28%)", 12, OK, MONO, "middle", 600)
# Request Slack 2.1 -> 5.4
d.o.append(
    f'<rect x="{x_use}" y="{y2}" width="{x_req - x_use}" height="{BAR_H}" rx="4" '
    f'fill="{BAD}16" stroke="{BAD}" stroke-width="1.2" stroke-dasharray="5 3"/>'
)
d.t((x_use + x_req) // 2, y2 + 19, "Request Slack (과다 예약)", 13, BAD, KR, "middle", 600)
d.t((x_use + x_req) // 2, y2 + 36, "3.3 vCPU (44%)", 11, BAD, MONO, "middle")

# Row 3: Allocatable 7.5 vCPU 누적 분해 막대 (2.1 + 3.3 + 2.1 = 7.5)
y3 = ROW_Y[3]
row_label(y3, "낭비 구성 합계", "Allocatable 7.5 기준")
d.o.append(f'<rect x="{PX0}" y="{y3}" width="{x_alloc - PX0}" height="{BAR_H}" fill="{PAPER}"/>')
# Segment 1: 실제 사용 2.1
d.tone(PX0, y3, x_use - PX0, BAR_H, OK, r=4, op="24", sw=1.2)
d.t((PX0 + x_use) // 2, y3 + 27, "실사용 2.1", 13, OK, KR, "middle", 600)
# Segment 2: Request Slack 3.3
d.tone(x_use, y3, x_req - x_use, BAR_H, BAD, r=4, op="20", sw=1.2)
d.t((x_use + x_req) // 2, y3 + 27, "Request Slack 3.3", 13, BAD, KR, "middle", 600)
# Segment 3: Idle Slack 2.1
d.tone(x_req, y3, x_alloc - x_req, BAR_H, WARN, r=4, op="20", sw=1.2)
d.t((x_req + x_alloc) // 2, y3 + 27, "Idle Slack 2.1", 13, WARN, KR, "middle", 600)
d.t(x_alloc + 10, y3 + 27, "7.5 vCPU", 11, INK, MONO, "start", 600)

d.legend(
    LEG_Y,
    [
        ("Pod Requests", ACC),
        ("P95 실사용", OK),
        ("Request Slack", BAD),
        ("Idle Slack", WARN),
    ],
)

out = ASSETS / "K8s FinOps·OpenCost·Right-sizing.slack-waste.svg"
d.save(str(out))
print(f"wrote {out.name}")
