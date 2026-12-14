"""온프레미스 LLM 서빙 기초 전체 흐름 지도."""
# 타입 스펙: type-steps
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, KR, MONO

W, H = 920, 344
d = D(
    W, H,
    "LLM SERVING · CHAPTER OVERVIEW",
    "온프레미스 LLM 서빙과 폐쇄망 교체 전체 지도",
    "웹 앱 대비 제약에서 VRAM 사이징, GPU 세대 변경 드리프트, 폐쇄망 4영역 교체로 이어지는 4단계 학습 경로",
    lead="가중치와 KV 캐시 제약을 먼저 세운 뒤 GPU 세대 교체와 폐쇄망 운영 절차로 확장합니다",
)

STEPS = [
    ("01", "§1 웹 대비 제약", ["수십 GB 상주 메모리", "토큰 단위 지연 분리"], False),
    ("02", "§2 VRAM · 추론 SLO", ["가중치 · KV 캐시 산정", "Prefill · Decode 병목"], True),
    ("03", "§3 GPU 세대 교체", ["H100 · H200 · B200", "설정 드리프트 · CUDA"], False),
    ("04", "§4 폐쇄망 4영역", ["도구 · 엔진 · 파서 · 반입", "스테이징 검증 · 롤백"], False),
]

RAIL_Y = 148
RAIL_H = 36
STAGE_W = 204
TOTAL_W = len(STEPS) * STAGE_W
START_X = (W - TOTAL_W) // 2

for i, (num, title, desc, focal) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    cx = sx + STAGE_W // 2
    if focal:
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

    num_color = ACC if focal else MUTED
    d.t(cx, 112, f"STAGE {num}", 10, num_color, MONO, "middle", 600)
    d.line(cx, 120, cx, RAIL_Y, ACC if focal else RULE, 1.2 if focal else 0.9)

    cy = RAIL_Y + RAIL_H // 2
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="22" fill="{PAPER}"/>')
    if focal:
        d.o.append(
            f'<circle cx="{cx}" cy="{cy}" r="22" fill="{ACC}18" stroke="{ACC}" stroke-width="1.5"/>'
        )
    else:
        d.o.append(
            f'<circle cx="{cx}" cy="{cy}" r="22" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.1"/>'
        )
    d.t(cx, cy + 5, num, 13, ACC if focal else INK, MONO, "middle", 600)

    d.t(cx, 224, title, 14, ACC if focal else INK, KR, "middle", 600)
    d.t(cx, 248, desc[0], 13, MUTED, KR, "middle")
    d.t(cx, 268, desc[1], 13, MUTED, KR, "middle")

Y_LEG = 300
d.legend(Y_LEG, [
    ("학습 흐름 단계", MUTED),
    ("핵심 사이징 구간 (focal)", ACC),
])

d.save(str(_HERE.parent / "01-01.chapter-overview.svg"))
