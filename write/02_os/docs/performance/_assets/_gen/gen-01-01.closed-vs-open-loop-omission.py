#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-gantt
# 01-01 §2 — 서버 5초 정지(1s~6s) 구간에서 Closed-Loop(1건 기록·4건 누락)과 Open-Loop(5건 순차 적체 측정) 대조.
# 본문 근거: 01-01 §1 「측정이 지연을 숨기는 원리」 · §2 「Closed vs Open Loop」.
# 공식 근거: Gil Tene wrk2 README · Grafana k6 Open and closed models.
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

# Layout constants (모든 좌표·간격 4의 배수)
W, H = 960, 616
LX = 28
TX = 160
SEC_W = 72          # 1s = 72px (8s = 576px -> TX..736)
TW = 8 * SEC_W      # 576
VAL_X = 848         # 우측 기록 지연 열 중앙 (752..944)
AXIS_Y = 140
ROW_H = 36
BAR_H = 24
BAR_PAD = 6

P1_TOP = 152
P1_ROWS = 3
P1_H = 36 + P1_ROWS * ROW_H + 12  # 156 -> ends 308

P2_TOP = 324
P2_ROWS = 5
P2_H = 36 + P2_ROWS * ROW_H + 12  # 228 -> ends 552

LEG_Y = 572
assert all(
    v % 4 == 0
    for v in (W, H, LX, TX, SEC_W, TW, VAL_X, AXIS_Y, ROW_H, BAR_H, P1_TOP, P1_H, P2_TOP, P2_H, LEG_Y)
)
assert H - (LEG_Y + 24) >= 16


def x_sec(sec):
    return int(round(TX + sec * SEC_W))


def row_top(phase_top, idx):
    return phase_top + 36 + idx * ROW_H


d = D(
    W,
    H,
    "PERFORMANCE · 01-01 · GANTT",
    "5초 정지 구간의 Closed·Open Loop 지연 기록 차이",
    "시간축 0초에서 8초 사이 서버가 1초부터 6초까지 5초 멈출 때, 상단 Closed-Loop은 1초 요청 1건(5,010ms)만 기록하고 2초에서 5초 예정 요청 4건을 발행하지 않아 p99가 왜곡된다. 하단 Open-Loop은 1초부터 5초까지 매초 도착한 요청 5건이 순차 적체되어 5,010ms, 4,010ms, 3,010ms, 2,010ms, 1,010ms로 모두 측정되어 실제 p99를 드러낸다.",
    lead="서버가 1s~6s 동안 멈추면 Closed-Loop 은 4건을 누락하고 Open-Loop 은 적체된 5건을 모두 측정합니다",
)

# ── 1. 서버 5초 정지 음영 영역 (1s ~ 6s) ───────────────────────────────
px0, px1 = x_sec(1), x_sec(6)  # 232 .. 592 (w=360)
d.o.append(
    f'<rect x="{px0}" y="{AXIS_Y}" width="{px1 - px0}" height="{P2_TOP + P2_H - AXIS_Y}" '
    f'fill="{BAD}0E"/>'
)
d.line(px0, AXIS_Y, px0, P2_TOP + P2_H, BAD, 1.0, "4 3")
d.line(px1, AXIS_Y, px1, P2_TOP + P2_H, BAD, 1.0, "4 3")

# 상단 정지 구간 배너 (눈금 라벨과 16px 이상 이격)
d.tone(px0 + 76, 88, 208, 22, BAD, r=4, op="18", sw=1.0)
d.t((px0 + px1) // 2, 103, "Server Pause 5s (1s~6s)", 11, BAD, MONO, "middle", 600)

# ── 2. 시간축 눈금 (0s ~ 8s) ───────────────────────────────────────────
for sec in range(9):
    gx = x_sec(sec)
    if sec not in (1, 6):
        d.line(gx, AXIS_Y, gx, P2_TOP + P2_H, RULE, 0.8)
    d.t(gx, AXIS_Y - 8, f"{sec}s", 11, BAD if sec in (1, 6) else SOFT, MONO, "middle", 600 if sec in (1, 6) else 400)

d.line(TX, AXIS_Y, TX + TW, AXIS_Y, RULE, 1.0)
d.t(LX, AXIS_Y - 8, "요청 시점", 13, MUTED, KR, "start", 600)
d.t(VAL_X, AXIS_Y - 8, "기록 지연", 13, MUTED, KR, "middle", 600)

# ── 3. Phase 1: Closed-Loop ────────────────────────────────────────────
d.o.append(
    f'<rect x="{LX - 12}" y="{P1_TOP}" width="{W - (LX - 12) * 2}" height="{P1_H}" '
    f'rx="8" fill="{INK}05" stroke="{INK}1A" stroke-width="0.9"/>'
)
d.t(LX, P1_TOP + 22, "CLOSED-LOOP · 응답 후 발행", 13, WARN, KR, "start", 600)
d.t(W - LX, P1_TOP + 22, "1건 기록 · p99 왜곡", 13, BAD, KR, "end", 600)

# Row 0: 정상 (0s, 7s)
r0 = row_top(P1_TOP, 0)
d.t(LX, r0 + 22, "정상 (0s·7s)", 13, INK, KR, "start", 600)
d.tone(x_sec(0), r0 + BAR_PAD, 8, BAR_H, OK, r=3, op="28", sw=1.1)
d.t(x_sec(0) + 16, r0 + 22, "10ms", 11, OK, MONO, "start", 600)
d.tone(x_sec(7), r0 + BAR_PAD, 8, BAR_H, OK, r=3, op="28", sw=1.1)
d.t(x_sec(7) + 16, r0 + 22, "10ms", 11, OK, MONO, "start", 600)
d.t(VAL_X, r0 + 22, "10ms", 11, OK, MONO, "middle", 600)

# Row 1: 1s 요청 (1s -> 6.01s, 5,010ms; 10ms=0.72px이므로 6s 경계에 정렬)
r1 = row_top(P1_TOP, 1)
d.t(LX, r1 + 22, "1s 요청", 13, INK, KR, "start", 600)
d.tone(x_sec(1), r1 + BAR_PAD, x_sec(6) - x_sec(1), BAR_H, WARN, r=4, op="22", sw=1.2)
d.t(VAL_X, r1 + 22, "5,010ms", 11, WARN, MONO, "middle", 600)

# Row 2: 2s~5s 예정 요청 4건 미발행 (각 초 구간에 점선 빈 슬롯)
r2 = row_top(P1_TOP, 2)
d.t(LX, r2 + 22, "2s~5s 예정", 13, BAD, KR, "start", 600)
for s_miss in (2, 3, 4, 5):
    mx = x_sec(s_miss) + 8
    mw = SEC_W - 16  # 56px, 세로 눈금선과 비접촉
    d.o.append(
        f'<rect x="{mx}" y="{r2 + BAR_PAD}" width="{mw}" height="{BAR_H}" rx="4" '
        f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.0" stroke-dasharray="4 3"/>'
    )
    d.t(mx + mw // 2, r2 + 22, "×", 12, BAD, MONO, "middle", 700)
d.t(VAL_X, r2 + 22, "미발행 · 4건 누락", 13, BAD, KR, "middle", 600)

# ── 4. Phase 2: Open-Loop (1 RPS 고정 도착) ────────────────────────────
d.o.append(
    f'<rect x="{LX - 12}" y="{P2_TOP}" width="{W - (LX - 12) * 2}" height="{P2_H}" '
    f'rx="8" fill="{INK}05" stroke="{INK}1A" stroke-width="0.9"/>'
)
d.t(LX, P2_TOP + 22, "OPEN-LOOP · 1 RPS 고정 도착", 13, ACC, KR, "start", 600)
d.t(W - LX, P2_TOP + 22, "5건 적체 · 실제 p99", 13, ACC, KR, "end", 600)

open_rows = [
    (1, "1s 도착", "5,010ms", True),
    (2, "2s 도착", "4,010ms", False),
    (3, "3s 도착", "3,010ms", False),
    (4, "4s 도착", "2,010ms", False),
    (5, "5s 도착", "1,010ms", False),
]

for idx, (start_s, lab, lat, is_focal) in enumerate(open_rows):
    ry = row_top(P2_TOP, idx)
    bx = x_sec(start_s)
    bw = x_sec(6) - bx  # 6.01s 완료 시각 (10ms=0.72px이므로 6s 경계에 정렬)
    col = ACC if is_focal else WARN
    d.t(LX, ry + 22, lab, 13, ACC if is_focal else INK, KR, "start", 600)
    d.tone(bx, ry + BAR_PAD, bw, BAR_H, col, r=4, op="26" if is_focal else "1C", sw=1.5 if is_focal else 1.1)
    d.t(VAL_X, ry + 22, lat, 11, col, MONO, "middle", 700 if is_focal else 600)

# ── 5. 범례 ────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("정상 (10ms)", OK),
        ("최대 적체(Focal)", ACC),
        ("적체 지연 측정", WARN),
        ("정지·누락", BAD),
    ],
)

out = ASSETS / "01-01.closed-vs-open-loop-omission.svg"
d.save(str(out))
print("ok", out.name, W, H)
