#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-tree
"""플랫폼 성과 지표 3축 분해 트리 — 전달 속도·안정성, 개발자 경험, 플랫폼 채택.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 880, 720
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "PLATFORM METRICS · HIERARCHY TREE",
    "플랫폼 성과 지표 3축 분해",
    "플랫폼 성과 루트에서 DORA 전달 지표, SPACE·DevEx 개발자 경험, 내부 플랫폼 제품 채택 지표로 갈라지는 3단 계층 트리",
    lead="전달 결과(DORA)와 일상 마찰(SPACE·DevEx) 위에 플랫폼 고유 채택 지표를 함께 조합합니다",
)

# 2 widths max (트리 규약): 루트·가지 176px, 리프 344px
ROOT_X, ROOT_W, ROOT_H = 24, 176, 64
BUS1_X = 232
BR_X, BR_W, BR_H = 264, 176, 56
BUS2_X = 472
LEAF_X, LEAF_W, LEAF_H = 504, 344, 40
LEAF_STRIDE = 48
GROUP_GAP = 24

GROUPS = [
    (
        "전달 속도·안정성",
        "DORA 4지표",
        INFO,
        False,
        [
            ("배포 빈도", "DF"),
            ("변경 리드 타임", "LT"),
            ("변경 실패율", "CFR"),
            ("복구 시간", "FDRT · MTTR"),
        ],
    ),
    (
        "개발자 경험",
        "SPACE · DevEx",
        OK,
        False,
        [
            ("피드백 루프", "DevEx"),
            ("인지 부하", "DevEx"),
            ("몰입 · 만족", "SPACE 3축+"),
        ],
    ),
    (
        "플랫폼 채택",
        "내부 제품 지표",
        ACC,
        True,
        [
            ("자발적 채택률", "Golden Path"),
            ("첫 배포 시간", "Time-to-First-Deploy"),
            ("셀프서비스 비율", "vs 수동 티켓"),
            ("개발자 NPS", "CSAT"),
        ],
    ),
]

# 레이아웃 계산 (모든 좌표 4의 배수)
layout = []
cur_y = 100
for title, sub, col, is_focal, leaves in GROUPS:
    leaf_ys = [cur_y + i * LEAF_STRIDE for i in range(len(leaves))]
    leaf_cys = [y + LEAF_H // 2 for y in leaf_ys]
    br_cy = (leaf_cys[0] + leaf_cys[-1]) // 2
    assert br_cy % 4 == 0
    layout.append((title, sub, col, is_focal, br_cy, list(zip(leaves, leaf_ys, leaf_cys))))
    cur_y = leaf_ys[-1] + LEAF_H + GROUP_GAP

root_cy = (layout[0][4] + layout[-1][4]) // 2
assert root_cy % 4 == 0

# 1. 직교 연결선 (트리 규약: 노드보다 먼저 그린다)
d.line(ROOT_X + ROOT_W, root_cy, BUS1_X, root_cy, MUTED, 1.0)
d.line(BUS1_X, layout[0][4], BUS1_X, layout[-1][4], MUTED, 1.0)

for _, _, col, is_focal, br_cy, leaf_rows in layout:
    c_line = ACC if is_focal else MUTED
    d.line(BUS1_X, br_cy, BR_X, br_cy, c_line, 1.0)
    d.line(BR_X + BR_W, br_cy, BUS2_X, br_cy, c_line, 1.0)
    d.line(BUS2_X, leaf_rows[0][2], BUS2_X, leaf_rows[-1][2], c_line, 1.0)
    for _, _, lcy in leaf_rows:
        d.line(BUS2_X, lcy, LEAF_X, lcy, c_line, 1.0)

# 2. 루트 노드
d.box(ROOT_X, root_cy - ROOT_H // 2, ROOT_W, ROOT_H, PAPER2, RULE, 1.0, 6)
d.t(ROOT_X + ROOT_W // 2, root_cy - 4, "플랫폼 성과", 14, INK, KR, "middle", 600)
d.t(ROOT_X + ROOT_W // 2, root_cy + 16, "Outcomes", 12, MUTED, MONO, "middle")

# 3. 1단 가지 노드 (Coral focal 은 단 1곳: 플랫폼 채택)
for title, sub, col, is_focal, br_cy, leaf_rows in layout:
    by = br_cy - BR_H // 2
    if is_focal:
        d.tone(BR_X, by, BR_W, BR_H, ACC, 6, "14", 1.4)
        d.t(BR_X + BR_W // 2, br_cy - 4, title, 13, ACC, KR, "middle", 600)
        d.t(BR_X + BR_W // 2, br_cy + 15, sub, 12, ACC, KR, "middle")
    else:
        d.box(BR_X, by, BR_W, BR_H, PAPER2, col, 1.2, 6)
        d.t(BR_X + BR_W // 2, br_cy - 4, title, 13, INK, KR, "middle", 600)
        sub_fam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
        d.t(BR_X + BR_W // 2, br_cy + 15, sub, 12, col, sub_fam, "middle")

    # 4. 2단 리프 노드 (얇은 0.8px 테두리로 터미널 계층 구분)
    for (name, tag), ly, lcy in leaf_rows:
        d.box(LEAF_X, ly, LEAF_W, LEAF_H, PAPER2, RULE, 0.8, 6)
        d.t(LEAF_X + 16, lcy + 5, name, 13, INK, KR, "start", 500)
        tag_fam = KR if any("가" <= ch <= "힣" for ch in tag) else MONO
        d.t(LEAF_X + LEAF_W - 16, lcy + 5, tag, 12, MUTED, tag_fam, "end", 400)

LEG_Y = 676
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("전달 지표 (DORA)", INFO),
        ("개발자 경험 (DevEx)", OK),
        ("플랫폼 채택 (핵심)", ACC),
    ],
)

out_path = ASSETS / "01-03.platform-metrics-tree.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
