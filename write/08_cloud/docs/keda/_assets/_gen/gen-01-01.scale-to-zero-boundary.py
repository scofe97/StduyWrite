#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state
"""KEDA ScaledObject 의 0↔1↔N 상태 전이와 Fallback 장애 보호 경계.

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

W, H = 960, 464
LEG_Y = 416
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 3상태 가로 일렬 배치 (모든 좌표 4의 배수)
SY, SH = 216, 104
SCY = SY + SH // 2  # 268

S1_X, S1_W = 64, 176    # Idle: 64..240
S2_X, S2_W = 408, 184   # Active: 408..592
S3_X, S3_W = 760, 176   # Fallback: 760..936

d = D(
    W,
    H,
    "STATE MACHINE · SCALE-TO-ZERO BOUNDARY",
    "Scale-to-Zero 와 1↔N 제어권·Fallback 전이",
    "Idle(replicas=0) 상태에서 lag 가 activationThreshold(5)를 넘으면 KEDA Operator 가 Active(1..20)로 기동하고, "
    "Active 내부의 1↔N 스케일은 HPA 가 threshold(100) 기준으로 15초마다 조정합니다. "
    "비활성이 cooldownPeriod(300s) 유지되면 Operator 가 0 으로 축소하며, Scaler 연속 오류가 failureThreshold(3)를 초과하면 Fallback(6)으로 보호합니다.",
    lead="0↔1 활성·축소는 KEDA Operator 가, 1↔N 조정은 HPA 가 맡고 Scaler 연속 장애는 Fallback 이 보호합니다",
)

# 1. 시작 표지 (filled ink dot r=6) -> Idle
d.o.append(f'<circle cx="28" cy="{SCY}" r="6" fill="{INK}"/>')
d.arrow([(34, SCY), (S1_X - 2, SCY)], MUTED, "ar", 1.4)

# 2. 전이 곡선 (상자보다 먼저 그림)
# (a) Idle -> Active (0→1 활성화, Focal ACC)
d.path(f"M {S1_X + S1_W} {SY + 24} Q 324 {SY - 8} {S2_X} {SY + 24}", ACC, 1.8, m="acc")
d.t(324, SY - 30, "lag > activation(5)", 12, ACC, MONO, "middle", 600)
d.t(324, SY - 12, "Operator: 0 → 1", 12, ACC, MONO, "middle")

# (b) Active -> Idle (1→0 축소, Focal ACC)
d.path(f"M {S2_X} {SY + SH - 24} Q 324 {SY + SH + 8} {S1_X + S1_W} {SY + SH - 24}", ACC, 1.6, m="acc")
d.t(324, SY + SH + 28, "lag ≤ 5 · cooldown 300s", 11, ACC, MONO, "middle", 600)
d.t(324, SY + SH + 46, "Operator: 1 → 0", 12, ACC, MONO, "middle")

# (c) Active 자기 루프 (위쪽 곡선, HPA 1↔N)
cx2 = S2_X + S2_W // 2  # 500
d.path(f"M {cx2 - 36} {SY} C {cx2 - 36} {SY - 68} {cx2 + 36} {SY - 68} {cx2 + 36} {SY - 2}", OK, 1.6, m="ok")
d.t(cx2, SY - 88, "lag / threshold(100)", 12, OK, MONO, "middle", 600)
d.t(cx2, SY - 68, "HPA 15s 주기 · 1 ↔ N", 13, OK, KR, "middle")

# (d) Active -> Fallback (Scaler 연속 오류 초과, WARN)
d.path(f"M {S2_X + S2_W} {SY + 24} Q 676 {SY - 8} {S3_X} {SY + 24}", WARN, 1.6, m="warn")
d.t(676, SY - 30, "오류 > failureThreshold(3)", 13, WARN, KR, "middle", 600)
d.t(676, SY - 12, "정규화 메트릭 반환", 13, WARN, KR, "middle")

# (e) Fallback -> Active (Scaler 복구, 점선 OK)
d.path(f"M {S3_X} {SY + SH - 24} Q 676 {SY + SH + 8} {S2_X + S2_W} {SY + SH - 24}", OK, 1.4, m="ok", dash="4 3")
d.t(676, SY + SH + 28, "Scaler 정상 복구", 13, OK, KR, "middle", 600)
d.t(676, SY + SH + 46, "실패 카운트 초기화", 13, MUTED, KR, "middle")

# 3. 상태 상자 (rx=8; Idle=INFO, Active=OK, Fallback=WARN)
states = [
    (S1_X, SY, S1_W, SH, "Idle", "replicas = 0", "min=0 · poll 30s", INFO, "12", 1.2),
    (S2_X, SY, S2_W, SH, "Active", "replicas = 1..20", "HPA sync 15s", OK, "16", 1.5),
    (S3_X, SY, S3_W, SH, "Fallback", "replicas = 6", "behavior: static", WARN, "14", 1.3),
]

for x, y, w, h, title, sub1, sub2, col, op, sw in states:
    cx = x + w // 2
    d.tone(x, y, w, h, col, r=8, op=op, sw=sw)
    d.t(cx, y + 32, title, 15, col, MONO, "middle", 600)
    d.t(cx, y + 60, sub1, 13, INK, MONO, "middle", 600)
    d.t(cx, y + 84, sub2, 11, MUTED, MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("Idle 대기 (0)", INFO),
        ("KEDA Operator (0↔1)", ACC),
        ("HPA 제어 (1↔N)", OK),
        ("Fallback 보호", WARN),
    ],
)

out = ASSETS / "01-01.scale-to-zero-boundary.svg"
d.save(str(out))
print(f"wrote {out.name}")
