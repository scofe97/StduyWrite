#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""미정규화 태그의 카테시안 곱 시계열 폭발과 HighCardinality 분리·MeterFilter 상한 방어 대비.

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

W, H = 1000, 572
ZONE_X = 16
ZONE_W = 968
BOX_W = 200
GAP = 44
COLS = [32 + i * (BOX_W + GAP) for i in range(4)]  # 32, 276, 520, 764
assert COLS[-1] + BOX_W <= ZONE_X + ZONE_W - 16

TOP_ZY, TOP_ZH = 100, 136
TOP_NY, TOP_NH = 128, 92

BOT_ZY, BOT_ZH = 264, 240
BOT_NY, BOT_NH = 296, 92
SUB_NY, SUB_NH = 424, 60

LEG_Y = 524
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def draw_card(d, x, y, w, h, title, l1, l2, col, focal=False):
    cx = x + w // 2
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.1)
        t_col = BAD
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="10", sw=1.1)
        t_col = OK
    elif col == INFO:
        d.tone(x, y, w, h, INFO, r=6, op="10", sw=1.1)
        t_col = INFO
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=RULE, sw=1.0, r=6)
        t_col = INK

    if l2:
        d.t(cx, y + 24, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
        d.t(cx, y + 50, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
        d.t(cx, y + 74, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")
    else:
        d.t(cx, y + 24, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
        d.t(cx, y + 46, l1, 13 if has_kr(l1) else 11, MUTED, KR if has_kr(l1) else MONO, "middle")


d = D(
    W,
    H,
    "CARDINALITY · EXPLOSION VS METERFILTER",
    "고카디널리티 시계열 폭발과 3단계 방어 경로",
    "상단 위험 경로는 미정규화 URI 10,000개와 userId 500명과 status 5종이 카테시안 곱으로 결합해 2,500만 시계열을 만들고 "
    "Prometheus 스크랩 타임아웃과 TSDB Head OOM 을 일으킨다. "
    "하단 방어 경로는 URI 를 /orders/{id} 와 404 NOT_FOUND 로 정규화하고 userId 를 HighCardinality 트레이스 속성으로 분리하며 "
    "MeterFilter.maximumAllowableTags(100) 로 상한 초과 태그를 차단해 시계열 수를 안정 범위로 고정한다.",
    lead="무한 태그 조합은 카테시안 곱으로 TSDB OOM 을 부르며, 정규화·High 분리·MeterFilter 상한으로 시계열을 고정합니다",
)

# 1. 존 먼저 그림 (z-order: zones -> arrows -> nodes)
d.zone(ZONE_X, TOP_ZY, ZONE_W, TOP_ZH, "위험 경로 · 태그 폭발", 13, BAD)
d.zone(ZONE_X, BOT_ZY, ZONE_W, BOT_ZH, "방어 경로 · 3단계 통제", 13, OK)

# 2. 화살표 그림 (직각 경로만 사용)
top_cy = TOP_NY + TOP_NH // 2
bot_cy = BOT_NY + BOT_NH // 2

for i in range(3):
    x1 = COLS[i] + BOX_W
    x2 = COLS[i + 1]
    d.arrow([(x1, top_cy), (x2, top_cy)], BAD, "bad", 1.5)

d.arrow([(COLS[0] + BOX_W, bot_cy), (COLS[1], bot_cy)], OK, "ok", 1.5)
d.arrow([(COLS[1] + BOX_W, bot_cy), (COLS[2], bot_cy)], ACC, "acc", 1.6)
d.arrow([(COLS[2] + BOX_W, bot_cy), (COLS[3], bot_cy)], OK, "ok", 1.5)

# HighCardinality 트레이스 분리 화살표 (수직 점선, 36px 길이)
c1_cx = COLS[1] + BOX_W // 2
d.arrow([(c1_cx, BOT_NY + BOT_NH), (c1_cx, SUB_NY)], INFO, "info", 1.5, "4 3")
d.t(c1_cx + 14, BOT_NY + BOT_NH + 22, "High 전용", 13, INFO, KR, "start", 600)

# 3. 상단 위험 경로 카드
draw_card(d, COLS[0], TOP_NY, BOX_W, TOP_NH, "미정규화 태그", "uri=/orders/1..10000", "userId=1..500 · status 5", BAD)
draw_card(d, COLS[1], TOP_NY, BOX_W, TOP_NH, "카테시안 곱", "10,000 × 500 × 5", "= 25,000,000 시계열", BAD)
draw_card(d, COLS[2], TOP_NY, BOX_W, TOP_NH, "Registry 누적", "404 공격 경로 포함", "힙 · 스크랩 비대", BAD)
draw_card(d, COLS[3], TOP_NY, BOX_W, TOP_NH, "TSDB 장애", "스크랩 타임아웃", "Head OOM", BAD)

# 4. 하단 방어 경로 카드 (MeterFilter 가 유일한 Focal)
draw_card(d, COLS[0], BOT_NY, BOX_W, BOT_NH, "URI 정규화", "uri=/orders/{id}", "404 → NOT_FOUND", OK)
draw_card(d, COLS[1], BOT_NY, BOX_W, BOT_NH, "Low · High 분리", "Low: uri · status (5)", "High: userId 분리", OK)
draw_card(d, COLS[2], BOT_NY, BOX_W, BOT_NH, "MeterFilter 상한", "maximumAllowableTags", "uri ≤ 100 · DENY", ACC, focal=True)
draw_card(d, COLS[3], BOT_NY, BOX_W, BOT_NH, "TSDB 안정", "주문 API 5 시계열", "상한 ≤ 500 고정", OK)

# HighCardinality 트레이스 전용 하위 카드
draw_card(d, COLS[1], SUB_NY, BOX_W, SUB_NH, "Trace Span 속성", "userId=1..500 (메트릭 0)", None, INFO)

d.legend(
    LEG_Y,
    [
        ("폭발 · OOM", BAD),
        ("정규화 · 안정", OK),
        ("상한 차단(Focal)", ACC),
        ("Trace 전용", INFO),
    ],
)

out = ASSETS / "01-02.cardinality-explosion-filter.svg"
d.save(str(out))
print(f"wrote {out.name}")
