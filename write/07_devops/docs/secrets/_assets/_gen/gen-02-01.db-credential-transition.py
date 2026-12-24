#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""DB Dual Password / 이중 계정 전환 시 앱 커넥션 풀·배치·잔여 세션 확인 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# ── 레이아웃 공식 (§2 parametric grid, 모든 좌표 4의 배수) ──────────────────
W, H = 996, 656
LABEL_W = 96
STEP_W = 176
RIGHT_PAD = 20
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 152
NODE_W = 144
NODE_H = 88
NODE_PAD = (LANE_H - NODE_H) // 2  # 32
Y_END = Y_LANES + N_LANES * LANE_H  # 592
LEG_Y = 608
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


def step_badge(d_obj, cx, cy, label, col):
    """화살표 옆 아라비아 숫자 원형 배지 (r=11, 글자를 온전히 감싸 shape-text 회피)."""
    d_obj.o.append(
        f'<circle cx="{cx}" cy="{cy}" r="11" fill="{PAPER}" stroke="{col}" stroke-width="1.2"/>'
    )
    d_obj.t(cx, cy + 4, label, 10, col, MONO, "middle", 600)


d = D(
    W,
    H,
    "DATA FLOW · DB CREDENTIAL TRANSITION · CONNECTION POOL",
    "DB 자격증명 전환 시 커넥션 풀·배치·방식별 판정 흐름",
    "DB 서버에서 공존 창을 연 뒤 앱 설정과 배치 설정을 갱신하고, 롤링 재기동·비밀번호 주입 뒤 기존 연결 교체와 "
    "배치 1회 실행 검증을 거쳐 방식별(이중 계정 0건, Dual Password 배포·실행 기록)로 판정한 뒤 "
    "가역 잠금(LOCK·NOLOGIN)과 비가역 삭제·폐기(DROP·DISCARD)로 이어지는 흐름이다.",
    lead="재기동·비밀번호 주입으로 풀에 새 값을 넣은 뒤 방식별 판정을 통과해야 가역 잠금과 비가역 삭제로 넘어갑니다",
)

# 1. 단계 헤더 (01..05, 04 VERIFY 가 유일한 Focal 단계)
steps = [
    ("01", "COEXIST", False),
    ("02", "MIGRATE", False),
    ("03", "RELOAD", False),
    ("04", "VERIFY", True),
    ("05", "RETIRE", False),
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
    ("DB 서버", "DB", INFO),
    ("앱 풀", "POOL", OK),
    ("배치·백업", "BATCH", WARN),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 64, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 86, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 직각 경로만 사용)
x00, y00, w00, h00 = node_rect(0, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x21, y21, w21, h21 = node_rect(2, 1)
x22, y22, w22, h22 = node_rect(2, 2)
x03, y03, w03, h03 = node_rect(0, 3)

# 05 RETIRE (Lane 0 상·하 분할 상자: 가역 잠금 / 비가역 삭제·폐기)
x04 = step_cx(4) - NODE_W // 2
w04 = NODE_W
y04_lock, h04_lock = Y_LANES + 8, 52      # 144..196
y04_drop, h04_drop = Y_LANES + 92, 52     # 228..280

# 1a: (0,0) DB 공존 창 -> (1,1) 앱 설정 갱신 (우측 출구 -> 하강)
d.arrow([(x00 + w00, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y11)], INFO, "info", 1.5)
step_badge(d, 308, lane_cy(0) - 20, "1a", INFO)

# 1b: (0,0) DB 공존 창 -> (2,1) 배치 점검·갱신 (하단 출구 -> 우측, 빈 셀 (1,0)·(2,0) 경유)
d.arrow([(step_cx(0), y00 + h00), (step_cx(0), lane_cy(2)), (x21, lane_cy(2))], INFO, "info", 1.5)
step_badge(d, 232, lane_cy(2) - 20, "1b", INFO)

# 2a: (1,1) 앱 설정 갱신 -> (1,2) 재기동·비밀번호 주입 (같은 레인 수평)
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], WARN, "warn", 1.5)
step_badge(d, (x11 + w11 + x12) // 2, lane_cy(1) - 20, "2a", WARN)

# 2b: (2,1) 배치 점검·갱신 -> (2,2) 배치 전환 검증 (같은 레인 수평)
d.arrow([(x21 + w21, lane_cy(2)), (x22, lane_cy(2))], WARN, "warn", 1.5)
step_badge(d, (x21 + w21 + x22) // 2, lane_cy(2) - 20, "2b", WARN)

# 3a: Focal 교차 레인 화살표 (유일한 텍스트 라벨 화살표): (1,2) 앱 풀 -> (0,3) 방식별 전환 판정
d.arrow([(x12 + w12, lane_cy(1)), (step_cx(3) - 16, lane_cy(1)), (step_cx(3) - 16, y03 + h03)], ACC, "acc", 1.8)
step_badge(d, 648, lane_cy(1) - 20, "3a", ACC)
d.t(652, lane_cy(1) + 27, "신 연결 전환", 13, ACC, KR, "middle", 600)

# 3b: (2,2) 배치 전환 검증 -> (0,3) 방식별 전환 판정 (우측 오프셋 +20px로 수직선 분리, 무라벨)
d.arrow([(x22 + w22, lane_cy(2)), (step_cx(3) + 20, lane_cy(2)), (step_cx(3) + 20, y03 + h03)], OK, "ok", 1.5)
step_badge(d, 668, lane_cy(2) - 20, "3b", OK)

# 4a: (0,3) 방식별 전환 판정 -> (0,4 상단) 가역 잠금 (이중 계정, 수평)
y_arr_4a = 180
d.arrow([(x03 + w03, y_arr_4a), (x04, y_arr_4a)], WARN, "warn", 1.5)
step_badge(d, (x03 + w03 + x04) // 2, y_arr_4a - 20, "4a", WARN)

# 4b: (0,3) 방식별 전환 판정 -> (0,4 하단) 비가역 삭제·폐기 (Dual Password, 수평)
y_arr_4b = 244
d.arrow([(x03 + w03, y_arr_4b), (x04, y_arr_4b)], BAD, "bad", 1.5)
step_badge(d, (x03 + w03 + x04) // 2, y_arr_4b + 20, "4b", BAD)

# 5: (0,4 상단) 가역 잠금 -> (0,4 하단) 비가역 삭제·폐기 (관찰 뒤 삭제, 수직)
d.arrow([(step_cx(4), y04_lock + h04_lock), (step_cx(4), y04_drop)], BAD, "bad", 1.5)
step_badge(d, step_cx(4) + 22, (y04_lock + h04_lock + y04_drop) // 2, "5", BAD)

# 4. 노드 사각형 (빈 셀은 그리지 않음)
# (lane, step, title, line1, line2, focal, col)
nodes = [
    (0, 0, "시작: 공존 창", "RETAIN CURRENT", "또는 app_svc_b", False, INFO),
    (1, 1, "앱 설정 갱신", "신 값 설정 배포", "구 유휴 연결 잔존", False, WARN),
    (1, 2, "재기동·비밀번호 주입", "롤링·setPassword", "이후 연결 교체", False, OK),
    (2, 1, "배치 점검·갱신", "cron·exporter 탐색", "배치 설정 갱신", False, WARN),
    (2, 2, "배치 전환 검증", "신 값 1회 실행", "인증 성공 확인", False, OK),
    (0, 3, "방식별 전환 판정", "이중 계정: 구 0건", "Dual: 배포·실행 기록", True, ACC),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col in (WARN, BAD):
        d.tone(x, y, w, h, col, r=6, op="12", sw=1.1)
        t_col = col
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else INK

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 11
    d.t(cx, y + 50, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle", 600 if focal else 400)

    s2_sz = 13 if has_kr(l2) else 11
    d.t(cx, y + 74, l2, s2_sz, col if (col in (WARN, OK) and j in (1, 2)) else MUTED, KR if has_kr(l2) else MONO, "middle")

# 05 RETIRE 분할 노드 2개 (가역 잠금 / 비가역 삭제·폐기)
cx4 = step_cx(4)
d.tone(x04, y04_lock, w04, h04_lock, WARN, r=6, op="12", sw=1.1)
d.t(cx4, y04_lock + 21, "잠금 (되돌림 가능)", 13, WARN, KR, "middle", 600)
d.t(cx4, y04_lock + 41, "LOCK · NOLOGIN", 11, MUTED, MONO, "middle", 400)

d.tone(x04, y04_drop, w04, h04_drop, BAD, r=6, op="12", sw=1.1)
d.t(cx4, y04_drop + 21, "삭제 · 폐기 (비가역)", 13, BAD, KR, "middle", 600)
d.t(cx4, y04_drop + 41, "DROP · DISCARD", 11, MUTED, MONO, "middle", 400)

d.legend(
    LEG_Y,
    [
        ("공존 창 개시", INFO),
        ("전환 중·가역 잠금", WARN),
        ("신 연결·검증 완료", OK),
        ("방식별 판정(핵심)", ACC),
        ("삭제·폐기(비가역)", BAD),
    ],
)

out = ASSETS / "02-01.db-credential-transition.svg"
d.save(str(out))
print(f"wrote {out.name}")
