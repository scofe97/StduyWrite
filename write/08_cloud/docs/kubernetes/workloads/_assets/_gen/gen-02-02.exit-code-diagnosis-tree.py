#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 실제 값 갈림길. kubectl describe Last State의 종료 코드(126/127, 1, 139, 143, 137)별로 1차 점검 지점을 분기하고, 137(SIGKILL)은 Last State.Reason과 Events를 기준으로 OOMKilled·Liveness 실패·GracePeriod 만료 3갈래로 세분한다. focal 은 137의 3갈래 판정 마름모 1곳.
"""kubectl describe 종료 코드 분기 및 137 세 갈래 진단 플로우차트.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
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

W, H = 920, 580
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "FLOWCHART · 02-02 §1",
    "kubectl describe 종료 코드 분기 진단",
    "kubectl describe pod의 Last State 종료 코드를 126/127, 1, 137, 139, 143으로 분기하고, 137(SIGKILL)을 Last State.Reason과 Events 기준으로 OOMKilled, Liveness Probe 실패, GracePeriod 만료 세 갈래로 나누는 진단 흐름도.",
    lead="Exit Code로 1차 점검 지점을 가르고, 137은 Reason과 Events로 세 원인을 분리합니다",
)

# ── 1. 시작 타원 (Oval, rx=20) ─────────────────────────────────────────────
SX, SY, SW, SH = 336, 92, 248, 36
SCX = SX + SW // 2  # 460
d.o.append(
    f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="18" '
    f'fill="{INFO}18" stroke="{INFO}" stroke-width="1.2"/>'
)
d.t(SCX, SY + 23, "시작: kubectl describe", 13, INK, KR, "middle", 600)

# 시작 → 분기 버스 (직교 세로선 + 가로 버스 + 5개 수직 화살표)
BUS_Y = 156
ROW2_Y = 188
ROW2_H = 72
d.line(SCX, SY + SH, SCX, BUS_Y, MUTED, 1.4)
d.t(SCX + 12, 146, "1 Exit Code 확인", 12, MUTED, KR, "start", 600)

# 5개 열 배치: 폭 160, 간격 20 → 20 + 5*160 + 4*20 = 900 (좌우 20 여백)
COL_W = 160
COL_GAP = 20
COLS = [
    ("126 · 127", "실행·권한 오류", "ENTRYPOINT 점검", WARN, "warn"),
    ("1", "앱 예외·설정", "logs --previous", WARN, "warn"),
    ("137 (SIGKILL)", "강제 종료 시그널", "Reason·Events 분기", BAD, "bad"),
    ("139 (SIGSEGV)", "메모리 참조 오류", "네이티브·코어 점검", BAD, "bad"),
    ("143 (SIGTERM)", "종료 요청 수신", "롤아웃·축출 확인", INFO, "info"),
]

col_cxs = [20 + i * (COL_W + COL_GAP) + COL_W // 2 for i in range(len(COLS))]
# col_cxs = [100, 280, 460, 640, 820]
d.line(col_cxs[0], BUS_Y, col_cxs[-1], BUS_Y, MUTED, 1.4)

for idx, (code, title, action, col, mk) in enumerate(COLS):
    cx = col_cxs[idx]
    bx = cx - COL_W // 2
    d.arrow([(cx, BUS_Y), (cx, ROW2_Y - 2)], col, mk, 1.4)
    d.tone(bx, ROW2_Y, COL_W, ROW2_H, col, r=6, op="14", sw=1.2)
    d.t(cx, ROW2_Y + 22, code, 13, col, MONO, "middle", 700)
    d.t(cx, ROW2_Y + 42, title, 12, INK, KR, "middle", 600)
    d.t(cx, ROW2_Y + 60, action, 12, MUTED, KR, "middle", 400)

# ── 2. 137 전용 핵심 분기 마름모 (Focal 1곳: ACC) ──────────────────────────
DIA_CX = col_cxs[2]  # 460
DIA_CY = 324
DIA_HW = 108
DIA_HH = 32

d.arrow([(DIA_CX, ROW2_Y + ROW2_H), (DIA_CX, DIA_CY - DIA_HH - 2)], ACC, "acc", 1.5)
d.t(DIA_CX + 12, 278, "2 Reason · Events 대조", 12, ACC, KR, "start", 600)

pts = (
    f"{DIA_CX},{DIA_CY - DIA_HH} "
    f"{DIA_CX + DIA_HW},{DIA_CY} "
    f"{DIA_CX},{DIA_CY + DIA_HH} "
    f"{DIA_CX - DIA_HW},{DIA_CY}"
)
d.o.append(
    f'<polygon points="{pts}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.5"/>'
)
d.t(DIA_CX, DIA_CY + 5, "Reason · Events?", 13, INK, MONO, "middle", 600)

# ── 3. 137 세 갈래 결과 카드 (3a OOMKilled / 3b Liveness / 3c GracePeriod) ─
CARD_Y = 396
CARD_W = 280
CARD_H = 108
# 3장 배치: 20 + 280 + 20 + 280 + 20 + 280 = 900 (좌우 20 여백, 중심 160 / 460 / 760)
CARD_CXS = [160, 460, 760]

CARDS = [
    ("3a OOMKilled", "Reason: OOMKilled", "dmesg · memory.events 확인", None, BAD, "bad"),
    ("3b Liveness 실패", "Events: Unhealthy·Killing", "프로브 경로·임계치 점검", None, WARN, "warn"),
    ("3c GracePeriod 만료", "Reason: Error (Pod Terminating 중)", "PID 1 셸·유예 시간 점검", "삭제 뒤 describe 불가 · Events·로그", INFO, "info"),
]

# 왼쪽 갈래 (3a): 마름모 좌측 → 좌로 직선 → 아래로 화살표
d.arrow(
    [(DIA_CX - DIA_HW, DIA_CY), (CARD_CXS[0], DIA_CY), (CARD_CXS[0], CARD_Y - 2)],
    BAD,
    "bad",
    1.5,
)
d.t(256, DIA_CY - 10, "OOMKilled", 12, BAD, MONO, "middle", 600)

# 가운데 갈래 (3b): 마름모 하단 → 수직 화살표
d.arrow([(DIA_CX, DIA_CY + DIA_HH), (CARD_CXS[1], CARD_Y - 2)], WARN, "warn", 1.5)
d.t(DIA_CX + 12, 378, "Unhealthy", 12, WARN, MONO, "start", 600)

# 오른쪽 갈래 (3c): 마름모 우측 → 우로 직선 → 아래로 화살표
d.arrow(
    [(DIA_CX + DIA_HW, DIA_CY), (CARD_CXS[2], DIA_CY), (CARD_CXS[2], CARD_Y - 2)],
    INFO,
    "info",
    1.5,
)
d.t(664, DIA_CY - 10, "Error + 삭제", 12, INFO, KR, "middle", 600)

for idx, (title, sub1, sub2, sub3, col, _) in enumerate(CARDS):
    cx = CARD_CXS[idx]
    bx = cx - CARD_W // 2
    d.tone(bx, CARD_Y, CARD_W, CARD_H, col, r=6, op="12", sw=1.2)
    if sub3:
        d.t(cx, CARD_Y + 24, title, 14, col, KR, "middle", 700)
        d.t(cx, CARD_Y + 48, sub1, 12, INK, KR, "middle", 500)
        d.t(cx, CARD_Y + 70, sub2, 12, MUTED, KR, "middle", 400)
        d.t(cx, CARD_Y + 92, sub3, 12, MUTED, KR, "middle", 400)
    else:
        d.t(cx, CARD_Y + 34, title, 14, col, KR, "middle", 700)
        d.t(cx, CARD_Y + 58, sub1, 12, INK, MONO, "middle", 500)
        d.t(cx, CARD_Y + 82, sub2, 12, MUTED, KR, "middle", 400)

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 528
d.legend(
    LEGEND_Y,
    [
        ("제어·정상 경로", INFO),
        ("설정·앱·프로브 오류", WARN),
        ("치명 시그널·OOM", BAD),
        ("핵심 3갈래 분기", ACC),
    ],
)

out = d.save("02-02.exit-code-diagnosis-tree.svg")
print("saved:", out)
