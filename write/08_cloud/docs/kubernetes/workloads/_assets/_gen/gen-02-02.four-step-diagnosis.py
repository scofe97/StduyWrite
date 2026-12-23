#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-steps — 비정상 종료 4단계 진단 루틴. describe(State·Last State) → logs --previous(RESTARTS=0/빈 출력 분기) → events(1h TTL·events.k8s.io/v1 eventTime 주의) → debug --copy-to(general·distroless 분기) 4단계 순차 레일을 그린다. focal 은 즉시 종료 파드 구제 진입인 4단계 1곳.
"""비정상 종료 파드 4단계 진단 순차 단계 도식.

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


class D2(D):
    """공용 dd.py 수정 없이 본문·요약·범례 한글을 13px 이상으로 유지한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W, H = 960, 476
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "STEPS · 02-02 §4",
    "비정상 종료 파드 4단계 진단 루틴",
    "비정상 종료 파드를 1 describe(State와 Last State), 2 logs --previous(RESTARTS=0 및 빈 출력 분기), 3 events(1시간 TTL과 events.k8s.io/v1 eventTime 주의), 4 debug --copy-to(general 프로파일 및 distroless 분기) 4단계 순서로 좁혀 들어가는 진단 단계 도식.",
    lead="describe → logs --previous → events → debug --copy-to 순서로 좁혀 원인을 특정합니다",
)

# ── Steps 레이아웃 공식 (4단계, stage_w=224, outer_x=32 → 32 + 4*224 + 32 = 960) ──
OUTER_X = 32
STAGE_W = 224
RAIL_Y = 160
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2  # 182
MED_R = 26
NUM_Y = 116
GUIDE_Y1, GUIDE_Y2 = 126, 154
TITLE_Y = 240
SUB_Y = 264
CARD_Y = 280
CARD_W = 204
CARD_H = 112

STAGES = [
    (
        "01",
        "1",
        "1 describe",
        "State · Last State",
        ("Exit Code · Reason", "재시작: Last State", "삭제: State.Terminated"),
        False,
    ),
    (
        "02",
        "2",
        "2 logs --previous",
        "직전 컨테이너 출력",
        ("kubectl logs -p -c", "RESTARTS=0 → 현재 로그", "빈 출력 → 다음 단계"),
        False,
    ),
    (
        "03",
        "3",
        "3 events",
        "시간순 이벤트 대조",
        ("--sort-by=.lastTimestamp", "events.k8s.io/v1 eventTime", "1h TTL 만료 · 중앙 로그"),
        False,
    ),
    (
        "04",
        "4",
        "4 debug --copy-to",
        "즉시 종료 복제 진입",
        ("--profile=general", "셸 있음 → -- /bin/sh", "distroless → 볼륨·환경"),
        True,
    ),
]

for idx, (num, badge, title, sub, lines, focal) in enumerate(STAGES):
    sx = OUTER_X + idx * STAGE_W
    cx = sx + STAGE_W // 2
    col = ACC if focal else INFO

    # 1) 상단 단계 번호 + 세로 가이드
    d.t(cx, NUM_Y, f"STEP {num}", 12, col if focal else MUTED, MONO, "middle", 700)
    d.line(cx, GUIDE_Y1, cx, GUIDE_Y2, ACC if focal else RULE, 1.2 if focal else 1.0)

    # 2) 연속 가로 레일 세그먼트 (화살표 없이 레일 자체가 순서를 표현)
    if focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}1A" stroke="none"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.2)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.2)
    else:
        shade = "0A" if idx % 2 == 0 else "14"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{INK}{shade}" stroke="none"/>'
        )

    # 3) 메달리온 원 (불투명 PAPER 마스킹 + 테두리 + 숫자 배지)
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}" stroke="none"/>')
    d.o.append(
        f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" '
        f'fill="{col}1C" stroke="{col}" stroke-width="1.5"/>'
    )
    d.t(cx, MED_CY + 6, badge, 16, col, MONO, "middle", 700)

    # 4) 단계 제목 + 보조 라벨
    d.t(cx, TITLE_Y, title, 14, ACC if focal else INK, MONO, "middle", 700)
    d.t(cx, SUB_Y, sub, 13, col, KR, "middle", 600)

    # 5) 실제 명령·분기 카드
    bx = cx - CARD_W // 2
    d.tone(bx, CARD_Y, CARD_W, CARD_H, col, r=6, op="16" if focal else "10", sw=1.5 if focal else 1.1)
    for li, line in enumerate(lines):
        is_kr = any("가" <= ch <= "힣" for ch in line)
        ly = CARD_Y + 30 + li * 30
        if li == 0:
            d.t(cx, ly, line, 12, INK, MONO, "middle", 600)
        else:
            d.t(cx, ly, line, 13 if is_kr else 12, MUTED, KR if is_kr else MONO, "middle", 400)

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 424
d.legend(
    LEGEND_Y,
    [
        ("순차 진단 단계 (1~3)", INFO),
        ("즉시 종료 구제 진입 (4)", ACC),
    ],
)

out = d.save("02-02.four-step-diagnosis.svg")
print("saved:", out)
