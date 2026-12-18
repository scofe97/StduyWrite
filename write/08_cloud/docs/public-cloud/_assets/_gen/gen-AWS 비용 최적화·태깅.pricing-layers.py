#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""AWS 컴퓨트 구매 모델 3계층 적층 — 베이스라인(Savings Plan·RI) → 변동 피크(On-Demand) → 내결함성 배치(Spot).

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

W, H = 920, 448
LX, LW = 104, 800
LH = 72
GAP = 12
STRIDE = LH + GAP  # 84
Y0 = 124
LEG_Y = 396
assert all(v % 4 == 0 for v in (W, H, LX, LW, LH, GAP, STRIDE, Y0, LEG_Y))
assert H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "AWS COMPUTE · PRICING LAYERS",
    "컴퓨트 구매 모델 3계층 적층",
    "상시 베이스라인(경험칙 60~70%)을 Savings Plans·RI(1~3년 약정, 최대 66~72% 할인)로 바닥에 깔고, "
    "중간층은 예측 불가 피크와 신규 서비스용 On-Demand(정가, 중단 없음), "
    "상단층은 배치·무상태·내결함성 워크로드용 Spot Instance(최대 90% 할인, 2분 중단 알림)로 쌓는 계층 구조입니다.",
    lead="바닥층 베이스라인 약정(경험칙 60~70%) 위에 On-Demand 버퍼와 Spot 탄력층을 쌓아 할인율과 가용성을 균형 있게 배치합니다",
)

# 왼쪽 방향 축 (transform 회전 없이 가로 2줄 + 수직 화살표)
AX = 52
d.t(AX, 112, "탄력·위험", 13, MUTED, KR, "middle", 600)
d.arrow([(AX, 344), (AX, 128)], MUTED, "ar", 1.4)
d.t(AX, 368, "안정·약정", 13, MUTED, KR, "middle", 600)

# 열 헤더
d.t(LX + 96, 112, "구매 모델 · 워크로드", 13, MUTED, KR, "start", 600)
d.t(LX + LW - 16, 112, "할인율 · 유연성 · 중단 위험", 13, MUTED, KR, "end", 600)

# 위(L3 상단층) → 아래(L1 바닥층, Focal)
layers = [
    (
        "L3",
        "Spot Instance",
        "배치 · 무상태 · 내결함성 · 2분 중단 핸들러",
        "최대 90% 할인 · 다각화 필수",
        "중단 위험 높음 · price-capacity-optimized",
        WARN,
        False,
    ),
    (
        "L2",
        "On-Demand",
        "예측 불가 피크 · 신규 서비스 · 단기 실험",
        "정가 0% 할인 · 유연성 최고",
        "중단 위험 없음 · 초 단위 종량제",
        INFO,
        False,
    ),
    (
        "L1",
        "Savings Plans · RI",
        "상시 베이스라인(경험칙 60~70%) · 1~3년 약정",
        "최대 66~72% 할인 · Compute SP 유연",
        "중단 위험 없음 · 약정 미사용 주의",
        ACC,
        True,
    ),
]

for idx, (tag, name, workload, rate_flex, risk_note, col, focal) in enumerate(layers):
    y = Y0 + idx * STRIDE
    if focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(LX, y, LW, LH, PAPER2, col, sw=1.0, r=6)

    # 왼쪽 인덱스 배지
    d.o.append(
        f'<rect x="{LX + 16}" y="{y + 24}" width="56" height="24" rx="4" '
        f'fill="{col}22" stroke="{col}" stroke-width="0.9"/>'
    )
    d.t(LX + 44, y + 40, tag, 12, col, MONO, "middle", 700)

    # 구매 모델 및 대상 워크로드
    d.t(LX + 96, y + 28, name, 15, ACC if focal else INK, MONO, "start", 600)
    d.t(LX + 96, y + 54, workload, 13, INK if focal else MUTED, KR, "start", 400)

    # 오른쪽 할인율·유연성·중단 위험 축
    d.t(LX + LW - 16, y + 28, rate_flex, 13, col, KR, "end", 600)
    d.t(LX + LW - 16, y + 54, risk_note, 13, MUTED, KR, "end", 400)

d.legend(
    LEG_Y,
    [
        ("바닥 베이스라인 약정(Focal)", ACC),
        ("피크·유연 버퍼(On-Demand)", INFO),
        ("내결함성·회수 위험(Spot)", WARN),
    ],
)

out = ASSETS / "AWS 비용 최적화·태깅.pricing-layers.svg"
d.save(str(out))
print(f"wrote {out.name}")
