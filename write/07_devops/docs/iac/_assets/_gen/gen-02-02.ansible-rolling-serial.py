#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-steps
"""02-02 100대 호스트 serial 롤링 배포 단계와 max_fail_percentage 중단 게이트.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

# ── 레이아웃 좌표 (type-steps grammar, 모든 좌표 4의 배수) ──────────────────
W = 920
LEG_Y = 440
H = 484  # LEG_Y + 44 -> 아래 여백 20px >= 16px

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "STEPS · 02-02 · ROLLING DEPLOYMENT (100 HOSTS)",
    "100대 호스트 serial 롤링 배포와 실패 중단 게이트",
    "100대 호스트를 대상으로 check·diff 사전 확인, serial: 1 카나리 1대 검증, "
    "serial: 10% 10대 적용, serial: 25% 순차 완료(25×3+14대) 4단계로 롤링 배포하며 "
    "어느 배치든 실패율이 max_fail_percentage 를 초과하면 잔여 배치를 즉시 중단한다.",
    lead="serial: [1, '10%', '25%'] 로 폭발 반경을 1대 → 10대 → 25대로 넓히며 실패율 초과 시 즉시 중단합니다",
)

# ── 1. 4단계 연속 레일과 번호 메달리온 ──────────────────────────────────────
STEPS = [
    ("01", "사전 확인", "--check --diff", "변경 0대 · diff 확인", False, "dry"),
    ("02", "배치 1 · 카나리", "serial: 1", "1대 검증 · 99대 대기", True, "canary"),
    ("03", "배치 2 · 10% 확산", "serial: 10%", "10대 적용 · 누적 11", False, "wave10"),
    ("04", "배치 3~6 · 완료", "serial: 25%", "25×3+14 · 100 완료", False, "wave25"),
]

STAGE_W = 216
TOTAL_W = len(STEPS) * STAGE_W
START_X = (W - TOTAL_W) // 2  # 28
RAIL_Y = 144
RAIL_H = 36
MED_CY = RAIL_Y + RAIL_H // 2  # 162
MED_R = 20

CARD_Y = 252
CARD_H = 92
CARD_W = 192  # 간격 216 - 192 = 24px >= 16px

for i, (num, title, spec_txt, foot_txt, focal, mode) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    cx = sx + STAGE_W // 2

    # 연속 레일 구간
    if focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}18" stroke="{ACC}" stroke-width="1.2"/>'
        )
    else:
        fill = f"{INK}08" if i % 2 == 0 else f"{INK}0E"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{fill}" stroke="{RULE}" stroke-width="0.9"/>'
        )

    # 상단 번호와 가이드 선
    d.t(cx, 112, f"STEP {num}", 10, ACC if focal else MUTED, MONO, "middle", 600)
    d.line(cx, 120, cx, RAIL_Y, ACC if focal else RULE, 1.2 if focal else 0.9)

    # 원형 메달리온 (불투명 배경 마스크 후 테두리)
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}"/>')
    if focal:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.5"/>'
        )
    else:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.1"/>'
        )
    d.t(cx, MED_CY + 5, num, 13, ACC if focal else INK, MONO, "middle", 600)

    # 단계 제목 및 serial 표기
    d.t(cx, 212, title, 14, ACC if focal else INK, KR, "middle", 600)
    spec_color = ACC if focal else (INFO if mode == "dry" else OK)
    d.t(cx, 234, spec_txt, 11, spec_color, MONO, "middle", 600)

    # ── 2. 100대 호스트 단위 격자 카드 (20열 × 5행 = 정확히 100대) ──────────
    card_x = cx - CARD_W // 2
    border_c = ACC if focal else (INFO if mode == "dry" else RULE)
    d.box(card_x, CARD_Y, CARD_W, CARD_H, PAPER2, border_c, 1.2 if focal else 0.9, 6)

    # 20 × 5 = 100 host cells (6×6px, stride 8px -> 158×38px, 카드 내 중앙 배치)
    grid_x0 = cx - 79
    grid_y0 = CARD_Y + 16
    for idx in range(100):
        row, col = divmod(idx, 20)
        gx = grid_x0 + col * 8
        gy = grid_y0 + row * 8
        if mode == "dry":
            cf, cs = f"{INFO}24", INFO
        elif mode == "canary":
            if idx == 0:
                cf, cs = ACC, ACC
            else:
                cf, cs = PAPER, RULE
        elif mode == "wave10":
            if idx == 0:
                cf, cs = f"{OK}55", OK
            elif idx < 11:
                cf, cs = OK, OK
            else:
                cf, cs = PAPER, RULE
        else:  # wave25
            if idx < 11:
                cf, cs = f"{OK}55", OK
            else:
                cf, cs = OK, OK
        d.o.append(
            f'<rect x="{gx}" y="{gy}" width="6" height="6" rx="1" '
            f'fill="{cf}" stroke="{cs}" stroke-width="0.7"/>'
        )

    # 카드 하단 노드 상태 요약
    d.t(cx, CARD_Y + 78, foot_txt, 12, ACC if focal else MUTED, KR, "middle", 600 if focal else 400)

# ── 3. 하단 중단 게이트 스트립 (max_fail_percentage) ────────────────────────
GATE_Y = 372
GATE_H = 48
for i in (1, 2, 3):
    cx = START_X + i * STAGE_W + STAGE_W // 2
    d.arrow([(cx, CARD_Y + CARD_H), (cx, GATE_Y)], BAD, "bad", 1.2, dash="3 3")

d.tone(START_X, GATE_Y, TOTAL_W, GATE_H, BAD, 6, "12", 1.2)
d.t(START_X + 20, GATE_Y + 29, "ABORT GATE", 11, BAD, MONO, "start", 600)
d.t(START_X + 128, GATE_Y + 29, "배치 실패율 > max_fail_percentage", 13, INK, KR, "start", 600)
d.t(START_X + TOTAL_W - 20, GATE_Y + 29, "예: 10대 중 3대(30% > 20%) → 잔여 중단", 12, BAD, KR, "end", 600)

# ── 4. 범례 ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("사전 확인", INFO),
        ("카나리 1대 (Focal)", ACC),
        ("적용·완료 호스트", OK),
        ("임계 초과 중단", BAD),
    ],
)

out = ASSETS / "02-02.ansible-rolling-serial.svg"
d.save(str(out))
print(f"saved: {out}")
