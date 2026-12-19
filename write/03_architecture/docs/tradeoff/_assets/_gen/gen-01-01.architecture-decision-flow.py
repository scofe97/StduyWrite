#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-steps
"""정량 요구사항에서 4축 아키텍처 설계를 고르고 재평가하는 4단계 의사결정 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, KR, MONO

W, H = 920, 376
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "ARCHITECTURE DECISION FLOW · 4 QUANTITATIVE STEPS",
    "요구사항에서 설계를 고르는 4단계 의사결정 흐름",
    "1단계 SLO·RTO·RPO 하한 정의에서 시작해 2단계 피크 RPS·p99·단위 비용 실측, 3단계 양보 축과 완화 가드레일 ADR 고정, 4단계 부하·장애 실험과 FinOps 분기 재평가로 이어지는 4단계 순서다.",
    lead="막연한 최고 가용성 대신 하한 수치와 실측 프로파일로 양보할 축을 명시합니다",
)

STEPS = [
    ("01", "SLO·RTO·RPO 하한", ["99.9% vs 99.99%", "허용 중단·손실 고정"], False),
    ("02", "피크·단위 비용 실측", ["피크 RPS · p99 측정", "요청당 단위 원가"], False),
    ("03", "양보 축 · ADR 고정", ["포기 축 명시 선언", "완화 가드레일 기록"], True),
    ("04", "분기별 재평가", ["부하 · 장애 실험", "FinOps 경제 재점검"], False),
]

RAIL_Y = 152
RAIL_H = 40
STAGE_W = 212
TOTAL_W = len(STEPS) * STAGE_W  # 848
START_X = (W - TOTAL_W) // 2    # 36
MED_CY = RAIL_Y + RAIL_H // 2   # 172
MED_R = 24
assert START_X % 4 == 0 and STAGE_W % 4 == 0 and MED_CY % 4 == 0

# 연속 수평 레일 (화살표 없음 — 단계 순서가 레일 위치로 드러남)
for i, (num, title, desc, is_focal) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    cx = sx + STAGE_W // 2
    if is_focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}18" stroke="{ACC}" stroke-width="1.2"/>'
        )
    else:
        fill = f"{INK}08" if i % 2 == 0 else f"{INK}0D"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{fill}" stroke="{RULE}" stroke-width="0.9"/>'
        )

    # 상단 단계 번호 및 세로 가이드
    num_col = ACC if is_focal else MUTED
    d.t(cx, 116, f"STEP {num}", 11, num_col, MONO, "middle", 600)
    d.line(cx, 124, cx, RAIL_Y, ACC if is_focal else RULE, 1.2 if is_focal else 0.9)

    # 불투명 paper 마스크 원 + 메달리온 테두리
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}"/>')
    if is_focal:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.5"/>'
        )
    else:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.1"/>'
        )
    d.t(cx, MED_CY + 5, num, 13, ACC if is_focal else INK, MONO, "middle", 600)

    # 하단 제목 + 핵심 2줄 (12~14px, 1.3%+ 비율 확보)
    d.t(cx, 236, title, 14, ACC if is_focal else INK, KR, "middle", 600)
    d.t(cx, 264, desc[0], 12, MUTED, KR, "middle")
    d.t(cx, 288, desc[1], 12, MUTED, KR, "middle")

LEG_Y = 324
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("핵심 결정 · 양보 축 선언 (focal)", ACC),
        ("순차 의사결정 단계", MUTED),
    ],
)

out_path = ASSETS / "01-01.architecture-decision-flow.svg"
d.save(str(out_path))
print("wrote", out_path)
