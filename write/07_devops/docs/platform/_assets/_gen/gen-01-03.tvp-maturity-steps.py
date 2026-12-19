#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-steps
"""TVP 4단계 플랫폼 성숙도 진화 경로 — 표준 문서·템플릿에서 지표 기반 개선까지.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, KR, MONO

W, H = 920, 368
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "THINNEST VIABLE PLATFORM · 4-STAGE EVOLUTION",
    "TVP 4단계 플랫폼 진화 경로",
    "1단계 표준 문서와 CI·Helm 템플릿 파일럿에서 시작해 2단계 PR·CLI 셀프서비스, 3단계 포털·정책·관측 통합, 4단계 DORA·DevEx 지표 기반 개선으로 확장하는 4단계 순서",
    lead="빅뱅 포털 구축 대신 1단계 얇은 플랫폼(TVP)으로 파일럿 가치를 검증한 뒤 확장합니다",
)

STEPS = [
    ("01", "표준 문서 · 템플릿", ["CI · Helm 템플릿", "파일럿 1~2팀 · 2~4주"], True),
    ("02", "PR · CLI 셀프서비스", ["인프라 · 배포 코드화", "티켓 대기 제거"], False),
    ("03", "포털 · 정책 · 관측", ["서비스 카탈로그 · 가드레일", "관측 · 권한 통합"], False),
    ("04", "지표 기반 지속 개선", ["DORA · DevEx 피드백", "채택률 · ROI 최적화"], False),
]

RAIL_Y = 152
RAIL_H = 40
STAGE_W = 212
TOTAL_W = len(STEPS) * STAGE_W  # 848
START_X = (W - TOTAL_W) // 2    # 36
MED_CY = RAIL_Y + RAIL_H // 2   # 172
MED_R = 24
assert START_X % 4 == 0 and STAGE_W % 4 == 0 and MED_CY % 4 == 0

# 연속 레일(화살표 없음 — 단계도 규약)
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
    d.t(cx, 116, f"STAGE {num}", 11, num_col, MONO, "middle", 600)
    d.line(cx, 124, cx, RAIL_Y, ACC if is_focal else RULE, 1.2 if is_focal else 0.9)

    # 불투명 배경 마스크 원 + 메달리온 테두리 (단계도 규약)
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

    # 하단 제목 + 산출물 2줄 (12~14px, 1.3%+ 비율 확보)
    d.t(cx, 236, title, 14, ACC if is_focal else INK, KR, "middle", 600)
    d.t(cx, 264, desc[0], 12, MUTED, KR, "middle")
    d.t(cx, 288, desc[1], 12, MUTED, KR, "middle")

LEG_Y = 320
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("TVP 출발점 · 파일럿 검증", ACC),
        ("단계적 확장 구간", MUTED),
    ],
)

out_path = ASSETS / "01-03.tvp-maturity-steps.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
