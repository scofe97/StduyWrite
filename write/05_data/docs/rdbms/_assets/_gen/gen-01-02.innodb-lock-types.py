#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""InnoDB B+Tree 인덱스 키 축 위 Record·Gap·Next-Key Lock 구간과 행 잠금 선택자 분기 도식.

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

W, H = 920, 572
LEG_Y = 528
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "ARCHITECTURE · INNODB INDEX LOCKS & ROW SELECTORS",
    "InnoDB 인덱스 잠금 구간과 행 잠금 선택자",
    "인덱스 리프 키 축 (-∞), [10], (10,20), [20], (20,30), [30], (+∞) 위에 Record Lock [20], "
    "Gap Lock (10,20), Next-Key Lock (10,20] 범위를 대비하고, T1 이 [20] 에 X-Lock 을 보유한 "
    "상태에서 T2 가 FOR UPDATE(대기), NOWAIT(즉시 오류), SKIP LOCKED([30] 획득)로 분기하는 구조.",
    lead="인덱스 키 10·20·30 위 잠금 범위와 행 [20] 점유 시 후속 트랜잭션 선택자 3종 분기",
)

# ── Z-ORDER 1: Zones ────────────────────────────────────────────────────────
d.zone(24, 104, 872, 224, "B+TREE 리프 키 축")
d.zone(24, 356, 872, 148, "[20] X-LOCK 점유 · T2 선택자")

# ── Z-ORDER 2: Orthogonal connectors (drawn before boxes) ───────────────────
# Symmetric 7 slots across x=44..876 with [20] centered at x=460:
# (-∞,10): 44..184, [10]: 196..268, (10,20): 280..412, [20]: 424..496,
# (20,30): 508..640, [30]: 652..724, (30,+∞): 736..876
AXIS_Y = 152
for lx1, lx2 in ((184, 196), (268, 280), (412, 424), (496, 508), (640, 652), (724, 736)):
    d.line(lx1, AXIS_Y, lx2, AXIS_Y, MUTED, 1.2)

# Single entry stem from [20] column (x=460, clear of Zone 2 label on left) to bus inside Zone 2
BUS_Y = 384
d.line(460, 328, 460, BUS_Y, MUTED, 1.4)
d.arrow([(460, BUS_Y), (172, BUS_Y), (172, 410)], WARN, "warn", 1.4)
d.arrow([(460, BUS_Y), (460, 410)], BAD, "bad", 1.4)
d.arrow([(460, BUS_Y), (748, BUS_Y), (748, 410)], OK, "ok", 1.4)

# ── Z-ORDER 3: Zone 1 — Index Key Axis & 3 Lock Span Rows ───────────────────
SLOTS = [
    (44, 140, "(-∞, 10)", False),
    (196, 72, "[10]", True),
    (280, 132, "(10, 20)", False),
    (424, 72, "[20]", True),
    (508, 132, "(20, 30)", False),
    (652, 72, "[30]", True),
    (736, 140, "(30, +∞)", False),
]

for sx, sw, label, is_rec in SLOTS:
    if is_rec:
        stroke = INK if label == "[20]" else MUTED
        sw_px = 1.3 if label == "[20]" else 1.0
        d.box(sx, 136, sw, 32, fill=PAPER2, stroke=stroke, sw=sw_px, r=5)
        d.t(sx + sw // 2, 157, label, 13, INK, MONO, "middle", 600)
    else:
        d.o.append(
            f'<rect x="{sx}" y="140" width="{sw}" height="24" rx="4" '
            f'fill="{PAPER}" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="3 3"/>'
        )
        d.t(sx + sw // 2, 156, label, 11, MUTED, MONO, "middle", 400)

# Row 1: Record Lock [20]
ROW1_Y = 192
d.t(44, ROW1_Y + 21, "Record Lock", 13, INFO, MONO, "start", 600)
d.tone(424, ROW1_Y, 72, 32, INFO, r=5, op="20", sw=1.3)
d.t(460, ROW1_Y + 20, "[20]", 12, INFO, MONO, "middle", 600)
d.t(516, ROW1_Y + 21, "WHERE id = 20 (PK)", 12, MUTED, MONO, "start")

# Row 2: Gap Lock (10, 20)
ROW2_Y = 236
d.t(44, ROW2_Y + 21, "Gap Lock", 13, WARN, MONO, "start", 600)
d.o.append(
    f'<rect x="280" y="{ROW2_Y}" width="132" height="32" rx="5" '
    f'fill="{WARN}18" stroke="{WARN}" stroke-width="1.3" stroke-dasharray="4 3"/>'
)
d.t(346, ROW2_Y + 20, "(10, 20)", 12, WARN, MONO, "middle", 600)
d.t(516, ROW2_Y + 21, "INSERT id=15 차단 (RR)", 12, MUTED, KR, "start")

# Row 3: Next-Key Lock (10, 20] — single FOCAL
ROW3_Y = 280
d.t(44, ROW3_Y + 21, "Next-Key Lock", 13, ACC, MONO, "start", 600)
d.tone(280, ROW3_Y, 216, 32, ACC, r=5, op="18", sw=1.5)
d.t(388, ROW3_Y + 20, "(10, 20]", 12, ACC, MONO, "middle", 600)
d.t(516, ROW3_Y + 21, "범위 · 비유니크 기본", 12, ACC, KR, "start", 600)

# ── Z-ORDER 4: Zone 2 — 3 Locking Read Selector Cards ───────────────────────
CARDS = [
    (44, "FOR UPDATE", "[20] 해제 대기", "초과 시 1205", WARN),
    (332, "NOWAIT", "즉시 오류 반환", "3572 · 55P03", BAD),
    (620, "SKIP LOCKED", "[30] 즉시 획득", "작업 큐 · Outbox", OK),
]

for cx0, head, mid, foot, col in CARDS:
    d.tone(cx0, 412, 256, 76, col, r=6, op="12", sw=1.2)
    d.t(cx0 + 128, 434, head, 14, col, MONO, "middle", 600)
    d.t(cx0 + 128, 456, mid, 13, INK, KR, "middle", 500)
    d.t(cx0 + 128, 476, foot, 12, MUTED, KR, "middle", 400)

d.legend(
    LEG_Y,
    [
        ("Record", INFO),
        ("Gap·대기", WARN),
        ("Next-Key(Focal)", ACC),
        ("즉시 오류", BAD),
        ("SKIP 획득", OK),
    ],
)

out = ASSETS / "01-02.innodb-lock-types.svg"
d.save(str(out))
print(f"wrote {out.name}")
