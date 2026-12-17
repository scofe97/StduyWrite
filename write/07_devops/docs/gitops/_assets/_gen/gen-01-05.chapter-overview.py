#!/usr/bin/env python3
# 타입 스펙: type-steps
# 01-05 ## 학습 목표 — 미들웨어·서비스 배포 순서 충돌부터 Day-2 스키마 진화까지 5단계 학습 지도.
# 본문 근거: 01-05 §1~§5.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, KR, MONO

W, H = 920, 404
STAGES = [
    {
        "num": "01",
        "sec": "§1",
        "title": "선행·후행 구분",
        "lines": ["미들웨어 · 서비스", "sync-wave · Hook 한계"],
        "focal": False,
    },
    {
        "num": "02",
        "sec": "§2",
        "title": "3층 방어 분담",
        "lines": ["배포 · 기동 · 런타임", "재연결 · readiness"],
        "focal": False,
    },
    {
        "num": "03",
        "sec": "§3",
        "title": "가짜 Healthy 차단",
        "lines": ["TCP 뚫림 · CRD 누락", "Lua Health · 검증 Job"],
        "focal": True,
    },
    {
        "num": "04",
        "sec": "§4",
        "title": "영향 범위 분리",
        "lines": ["단일 App 교착 위험", "App 분리 · RollingSync"],
        "focal": False,
    },
    {
        "num": "05",
        "sec": "§5",
        "title": "Day-2 스키마 진화",
        "lines": ["구·신버전 공존", "Expand and Contract"],
        "focal": False,
    },
]

d = D(
    W,
    H,
    "GITOPS · 01-05 · STEPS",
    "배포 순서와 Sync Wave 경계 학습 지도",
    "선행·후행 충돌(§1)에서 3층 방어 분담(§2), 가짜 Healthy 차단(§3, 핵심 병목), 영향 범위 분리(§4), Day-2 Expand and Contract(§5)로 이어지는 5단계 지도",
    "균등 간격은 경과 시간이 아니라 설계 순서입니다. §3 가짜 Healthy 차단이 모든 순서 제어의 전제입니다.",
)

N = len(STAGES)
STAGE_W = 176
START_X = (W - N * STAGE_W) // 2  # 20
RAIL_Y = 160
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2
MED_R = 24


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 수평 레일 — 레일 자체가 순서를 표현하므로 인접 화살표를 두지 않는다
for i, st in enumerate(STAGES):
    x = START_X + i * STAGE_W
    cx = x + STAGE_W // 2
    focal = st["focal"]
    c = ACC if focal else MUTED

    if focal:
        d.o.append(
            f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}18" stroke="none"/>'
        )
        d.line(x, RAIL_Y, x + STAGE_W, RAIL_Y, ACC, 1.4)
        d.line(x, RAIL_Y + RAIL_H, x + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.4)
    else:
        fill = PAPER2 if i % 2 == 0 else "#1B222C"
        d.o.append(
            f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{fill}" stroke="none"/>'
        )
        d.line(x, RAIL_Y, x + STAGE_W, RAIL_Y, RULE, 0.9)
        d.line(x, RAIL_Y + RAIL_H, x + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.9)

    if i > 0:
        d.line(x, RAIL_Y, x, RAIL_Y + RAIL_H, RULE, 0.8)

    # 상단 단계 번호 + 절 표식
    d.t(cx, 120, f'{st["num"]} · {st["sec"]}', 13, c, MONO, "middle", 600)
    d.line(cx, 130, cx, RAIL_Y - 4, ACC if focal else RULE, 1.0)

    # 레일 중앙 메달리온
    d.o.append(
        f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="{1.6 if focal else 1.2}"/>'
    )
    d.t(cx, MED_CY + 5, st["num"], 14, c, MONO, "middle", 600)

    # 하단 요약 카드
    card_x = x + 6
    card_w = STAGE_W - 12
    card_y = 228
    card_h = 104
    if focal:
        d.tone(card_x, card_y, card_w, card_h, ACC, r=6, op="12", sw=1.4)
    else:
        d.box(card_x, card_y, card_w, card_h, PAPER2, RULE, 0.9, r=6)

    d.t(cx, card_y + 30, st["title"], 13, ACC if focal else INK, KR, "middle", 600)
    d.t(cx, card_y + 58, st["lines"][0], 12, MUTED, fam(st["lines"][0]), "middle")
    d.t(cx, card_y + 82, st["lines"][1], 12, MUTED, fam(st["lines"][1]), "middle")

d.legend(
    356,
    [
        ("설계 단계 (§1·§2·§4·§5)", MUTED),
        ("핵심 병목 (§3 · focal)", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-05.chapter-overview.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
