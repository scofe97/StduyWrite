# -*- coding: utf-8 -*-
# 타입 스펙: type-steps
# 01-05.chapter-overview — 빌드 캐시 소멸에서 원격 레지스트리·PV·GC 관리까지 5단계 지도
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 368
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 01-05 OVERVIEW",
    "빌드 캐시와 원격 레지스트리·PV 관리 지도",
    "일회성 CI 빌더의 캐시 소멸부터 레이어·마운트 구분, buildx 원격 캐시, Harbor·Nexus 호환, 양쪽 PV·GC 회수까지의 5단계 흐름",
    lead="1절 캐시 소멸 원인에서 출발해 3절 원격 캐시 구성과 5절 PV·GC 회수까지 차례로 짚습니다",
)

STEPS = [
    ("01", "§1", "캐시 소멸", "동적 Pod", "중간 레이어 누락", WARN, False),
    ("02", "§2", "레이어·마운트", "COPY 무효화", "cache mount", INFO, False),
    ("03", "§3", "원격 캐시", "buildx 드라이버", "registry max", ACC, True),
    ("04", "§4", "레지스트리 호환", "Harbor 수용", "Nexus 검증", INFO, False),
    ("05", "§5", "PV·GC 회수", "untagged 정리", "StatefulSet PVC", OK, False),
]

N = len(STEPS)
STAGE_W = 184
START_X = (W - N * STAGE_W) // 2  # 20
RAIL_Y = 152
RAIL_H = 40
MED_CY = RAIL_Y + RAIL_H // 2  # 172
MED_R = 24
NUM_Y = 112
GUIDE_Y1 = 120
GUIDE_Y2 = 148
TITLE_Y = 232
RULE_Y = 244
LINE1_Y = 268
LINE2_Y = 290

# 1. Contiguous horizontal rail (steps order expressed by rail segments, no inter-stage arrows)
for i, (_, _, _, _, _, col, is_focal) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    if is_focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}22"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.4)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.4)
    else:
        seg_fill = PAPER2 if i % 2 == 0 else "#1B222C"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{seg_fill}" stroke="{RULE}" stroke-width="0.8"/>'
        )

# 2. Numbers, vertical guides, medallions, and copy blocks
for i, (num, sec, title, l1, l2, col, is_focal) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    cx = sx + STAGE_W // 2

    # Number + vertical guide rule
    d.t(cx, NUM_Y, num, 12, ACC if is_focal else MUTED, MONO, "middle", 700)
    d.line(cx, GUIDE_Y1, cx, GUIDE_Y2, ACC if is_focal else RULE, 1.2 if is_focal else 1.0)

    # Medallion with opaque paper mask
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}"/>')
    med_fill = f"{ACC}24" if is_focal else PAPER
    d.o.append(
        f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{med_fill}" '
        f'stroke="{col}" stroke-width="{1.6 if is_focal else 1.2}"/>'
    )
    d.t(cx, MED_CY + 5, sec, 13, col, MONO, "middle", 700)

    # Copy block
    d.t(cx, TITLE_Y, title, 14, ACC if is_focal else INK, KR, "middle", 600)
    d.line(sx + 20, RULE_Y, sx + STAGE_W - 20, RULE_Y, ACC if is_focal else RULE, 0.8)
    l1_kr = any("가" <= c <= "힣" for c in l1)
    l2_kr = any("가" <= c <= "힣" for c in l2)
    d.t(cx, LINE1_Y, l1, 13, col, KR if l1_kr else MONO, "middle", 500)
    d.t(cx, LINE2_Y, l2, 13, INK if is_focal else MUTED, KR if l2_kr else MONO, "middle", 400)

LEG_Y = 320
d.legend(
    LEG_Y,
    [
        ("문제 원인", WARN),
        ("구조·호환", INFO),
        ("핵심 전환", ACC),
        ("용량 회수", OK),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-05.chapter-overview.svg")
d.save(out_path)
print("ok gen-01-05.chapter-overview")
