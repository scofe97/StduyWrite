#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""커넥션 풀 고갈에서 웹 스레드 포화·재시도 폭풍·DB 연쇄 장애로 번지는 흐름 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, KR, MONO

W, H = 1000, 540
LABEL_W = 104
STEP_W = 176
RIGHT_PAD = 16
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 112
NODE_W = 140
NODE_H = 80
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 472
LEG_Y = 492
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
    "DATA FLOW · POOL EXHAUSTION CASCADE",
    "커넥션 풀 고갈에서 재시도 폭풍·DB 포화까지의 장애 연쇄",
    "앱 외부 HTTP·OSIV·REQUIRES_NEW 교착과 DB 슬로우쿼리·락 대기가 HikariCP active 10/10 포화를 일으킨다. "
    "이후 pending 85 대기열과 30,000ms 타임아웃이 Tomcat 스레드 200/200 점유와 504 재시도 3배 폭풍으로 번지고, "
    "무분별한 풀 증설(10에서 100)이 DB CPU와 락 경합을 더 빨리 포화시킨다.",
    lead="점유 장기화로 active가 max에 닿으면 대기·스레드 포화·재시도 폭풍이 겹치며, 풀 크기만 키우면 DB 병목이 가속됩니다",
)

# 1. 단계 헤더 (01..05, 02 POOL 이 유일한 Focal)
steps = [
    ("01", "TRIGGER", False),
    ("02", "POOL", True),
    ("03", "QUEUE", False),
    ("04", "THREAD", False),
    ("05", "CASCADE", False),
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
    ("웹·클라이언트", "WEB", WARN),
    ("HikariCP", "POOL", ACC),
    ("DB 서버", "DB", INFO),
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
    d.t(LABEL_W // 2, ly + 68, name, 13 if has_kr(name) else 12, INK, KR if has_kr(name) else MONO, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙 — 수직·수평 직각만 사용)
x03, y03, w03, h03 = node_rect(0, 3)
x04, y04, w04, h04 = node_rect(0, 4)
x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x20, y20, w20, h20 = node_rect(2, 0)
x24, y24, w24, h24 = node_rect(2, 4)

# Lane 1 (0 -> 1): 앱 점유 원인 -> 풀 포화
d.arrow([(x10 + w10, lane_cy(1)), (x11, lane_cy(1))], INFO, "info", 1.5)

# Focal 교차 레인 화살표: Lane 2 (2,0) -> Lane 1 (1,1) (유일한 라벨 화살표)
d.arrow([(x20 + w20, lane_cy(2)), (step_cx(1), lane_cy(2)), (step_cx(1), y11 + h11)], ACC, "acc", 1.8)
# 빈 셀 (2,1) 내부에 paper 마스크 라벨 (가로선 아래쪽에 두어 text-line 회피)
d.o.append(f'<rect x="{step_cx(1) - 52}" y="{lane_cy(2) + 12}" width="104" height="20" rx="4" fill="{PAPER}"/>')
d.t(step_cx(1), lane_cy(2) + 26, "active = max", 11, ACC, MONO, "middle", 600)

# Lane 1 (1 -> 2): 풀 포화 -> 대기열·타임아웃
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], BAD, "bad", 1.5)

# 교차 레인: Lane 1 (1,2) -> Lane 0 (0,3) (스레드 풀 포화)
d.arrow([(x12 + w12, lane_cy(1)), (step_cx(3), lane_cy(1)), (step_cx(3), y03 + h03)], WARN, "warn", 1.5)

# Lane 0 (3 -> 4): 스레드 풀 포화 -> 재시도 폭풍
d.arrow([(x03 + w03, lane_cy(0)), (x04, lane_cy(0))], BAD, "bad", 1.5)

# 같은 단계 교차 레인: Lane 0 (0,4) -> Lane 2 (2,4) (재시도+증설 -> DB 포화)
d.arrow([(step_cx(4), y04 + h04), (step_cx(4), y24)], BAD, "bad", 1.5, "5 4")

# 4. 노드 배치 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: 웹·클라이언트
    (0, 3, "스레드 풀 포화", "Tomcat 200/200", "getConnection 대기", False, WARN),
    (0, 4, "재시도 폭풍", "504 · 재시도 반복", "부하 증폭 루프", False, BAD),
    # Lane 1: HikariCP
    (1, 0, "앱 점유 장기화", "HTTP · OSIV", "REQUIRES_NEW", False, INFO),
    (1, 1, "풀 포화 (고갈)", "active 10/10", "idle 0", True, ACC),
    (1, 2, "대기열·타임아웃", "pending 85", "30,000ms 초과", False, BAD),
    # Lane 2: DB 서버
    (2, 0, "DB 점유 지연", "슬로우쿼리 · 락", "점유 12s 지속", False, INFO),
    (2, 4, "증설 시 DB 포화", "pool 10→100", "CPU · 락 경합", False, BAD),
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
    elif col == WARN:
        d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.1)
        t_col = WARN
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    d.t(cx, y + 22, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 46, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 68, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("점유 원인", INFO),
        ("풀 고갈 지점(Focal)", ACC),
        ("스레드 점유 확산", WARN),
        ("타임아웃·연쇄 과부하", BAD),
    ],
)

out = ASSETS / "01-04.pool-exhaustion-cascade.svg"
d.save(str(out))
print(f"wrote {out.name}")
