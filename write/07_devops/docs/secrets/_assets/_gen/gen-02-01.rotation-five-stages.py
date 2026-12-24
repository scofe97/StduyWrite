#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-timeline
"""운영 자격증명 5단계 일괄 교체 절차와 공존 창·롤백 경계 타임라인.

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

# ── 레이아웃 상수 (모든 좌표 4의 배수, 비균등 시간축 간격) ──────────────────
W, H = 960, 532
Y_AXIS = 216
X_START = 40
X_END = 932

# 비균등 타임라인 눈금: 준비(T0~T2)보다 소비처 전환·검증 공존 창(T2~T4)이 넓다
TX = {
    "T0": 104,
    "T1": 244,
    "T2": 408,
    "T3": 620,
    "T4": 768,
    "T5": 916,
}

CARD_H = 64
Y_UP = 116      # 116..180 (축까지 36px 여유)
Y_DN = 252      # 252..316 (축에서 36px 아래)
ROW_H = 28
ROW_Y = [356, 396, 436]  # stride 40
LEG_Y = 484
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "TIMELINE · 5-STAGE CREDENTIAL ROTATION · ROLLBACK BOUNDARY",
    "운영 자격증명 5단계 일괄 교체와 롤백 경계",
    "공존 가능 대상 기준으로 운영 자격증명을 T0 사용처 목록, T1 영향 분류, T2 신 값 추가·소비처 전환(공존 창 개시), "
    "T3 전환 판정·가역 잠금(이중 계정 0건·Dual 대체 판정), T4 비가역 삭제·정리(폐기 관문), 종료 순으로 교체하는 시간축과 "
    "각 시점의 구·신 활성 상태 및 폐기 전후 롤백 가능 경계를 보여 준다.",
    lead="공존 가능 대상은 T2~T4 공존 창에서 전환 판정과 가역 잠금·관찰을 마친 뒤 T4에서 비가역 삭제합니다",
)

# 0. 시작 트리거 표지 및 적용 범위 표기 (상단 좌·우)
d.t(24, 96, "시작: 교체 대상 확정", 13, INFO, KR, "start", 600)
d.t(X_END, 96, "공존 가능 대상 기준 (root 제외)", 13, MUTED, KR, "end", 600)

# 1. T2 공존 시작선 · T4 폐기 관문 수직 경계선 (z-order: 축·카드·바 아래)
d.line(TX["T2"], 244, TX["T2"], 468, OK, 1.1, "4 4")
d.line(TX["T4"], 244, TX["T4"], 468, ACC, 1.4, "4 4")
d.t((TX["T2"] + TX["T4"]) // 2, 344, "공존 창 (T2~T4)", 13, OK, KR, "middle", 600)

# 2. 시간축 기준선 (hairline 1px) 및 눈금
d.line(X_START, Y_AXIS, X_END, Y_AXIS, RULE, 1.2)
for key, x in TX.items():
    d.line(x, Y_AXIS - 5, x, Y_AXIS + 5, MUTED, 1.0)

# 종료 눈금 라벨
d.t(TX["T5"], Y_AXIS + 22, "종료", 13, MUTED, KR, "middle", 600)

# 3. 5단계 이벤트 카드 (상단 1·3·5, 하단 2·4 교대 배치)
# (tk, pos, card_w, title, sub, col, focal)
events = [
    ("T0", "up", 160, "1 사용처 목록", "앱·배치·백업 조사", INFO, False),
    ("T1", "dn", 168, "2 영향 분류", "공존·재기동 확인", INFO, False),
    ("T2", "up", 192, "3 신 값 추가·전환", "공존 개시 · 소비처 전환", OK, False),
    ("T3", "dn", 216, "4 판정 · 가역 잠금", "0건 · Dual 대체 · 관찰", OK, False),
    ("T4", "up", 192, "5 구 삭제 · 정리", "폐기 관문 · 비가역 삭제", ACC, True),
]

for tk, pos, cw, title, sub, col, focal in events:
    cx = TX[tk]
    r = 6 if focal else 4
    if pos == "up":
        cy_card = Y_UP
        # 카드 밑변 -> 축 위 연결 드롭선
        d.line(cx, cy_card + CARD_H, cx, Y_AXIS - r, col, 1.0)
        # 눈금 라벨은 축 아래
        d.t(cx, Y_AXIS + 22, tk, 11, ACC if focal else MUTED, MONO, "middle", 600)
    else:
        cy_card = Y_DN
        # 축 아래 -> 카드 윗변 연결 드롭선
        d.line(cx, Y_AXIS + r, cx, cy_card, col, 1.0)
        # 눈금 라벨은 축 위
        d.t(cx, Y_AXIS - 12, tk, 11, MUTED, MONO, "middle", 600)

    # 카드 사각형
    x0 = cx - cw // 2
    if focal:
        d.tone(x0, cy_card, cw, CARD_H, ACC, r=6, op="18", sw=1.5)
    else:
        d.box(x0, cy_card, cw, CARD_H, fill=PAPER2, stroke=col, sw=1.1, r=6)
    d.t(cx, cy_card + 26, title, 13, col if focal else INK, KR, "middle", 600)
    d.t(cx, cy_card + 50, sub, 13, INK if focal else MUTED, KR, "middle", 400)

    # 타임라인 이벤트 점 (r=6 focal, r=4 일반)
    d.o.append(
        f'<circle cx="{cx}" cy="{Y_AXIS}" r="{r}" fill="{col}" stroke="{PAPER}" stroke-width="1.5"/>'
    )

# 4. 시점별 활성 자격증명·롤백 경계 트랙 (T0..T5 정렬)
# Row 0: 구 자격증명 (T0..T2 단독 활성, T2..T4 공존 유지 WARN, T4..T5 폐기 BAD)
y0 = ROW_Y[0]
d.t(16, y0 + 19, "구 자격증명", 13, WARN, KR, "start", 600)
d.tone(TX["T0"], y0, TX["T2"] - TX["T0"], ROW_H, WARN, r=4, op="18", sw=1.1)
d.t((TX["T0"] + TX["T2"]) // 2, y0 + 19, "구 단독 활성", 13, WARN, KR, "middle", 600)
d.tone(TX["T2"], y0, TX["T4"] - TX["T2"], ROW_H, WARN, r=4, op="18", sw=1.1)
d.t((TX["T2"] + TX["T4"]) // 2, y0 + 19, "공존·가역 잠금 (old)", 13, WARN, KR, "middle", 600)
d.tone(TX["T4"], y0, TX["T5"] - TX["T4"], ROW_H, BAD, r=4, op="18", sw=1.1)
d.t((TX["T4"] + TX["T5"]) // 2, y0 + 19, "폐기 완료", 13, BAD, KR, "middle", 600)

# Row 1: 신 자격증명 (T0..T2 미발급, T2..T5 활성 OK)
y1 = ROW_Y[1]
d.t(16, y1 + 19, "신 자격증명", 13, OK, KR, "start", 600)
d.box(TX["T0"], y1, TX["T2"] - TX["T0"], ROW_H, fill=PAPER2, stroke=RULE, sw=0.9, r=4)
d.t((TX["T0"] + TX["T2"]) // 2, y1 + 19, "미발급", 13, MUTED, KR, "middle", 400)
d.tone(TX["T2"], y1, TX["T4"] - TX["T2"], ROW_H, OK, r=4, op="18", sw=1.1)
d.t((TX["T2"] + TX["T4"]) // 2, y1 + 19, "공존 창 활성 (new)", 13, OK, KR, "middle", 600)
d.tone(TX["T4"], y1, TX["T5"] - TX["T4"], ROW_H, OK, r=4, op="22", sw=1.1)
d.t((TX["T4"] + TX["T5"]) // 2, y1 + 19, "신 단독 운영", 13, OK, KR, "middle", 600)

# Row 2: 롤백 경계 (T0..T2 교체 전, T2..T4 롤백 가능 OK, T4..T5 재발급 필요 BAD)
y2 = ROW_Y[2]
d.t(16, y2 + 19, "롤백 경계", 13, ACC, KR, "start", 600)
d.box(TX["T0"], y2, TX["T2"] - TX["T0"], ROW_H, fill=PAPER2, stroke=RULE, sw=0.9, r=4)
d.t((TX["T0"] + TX["T2"]) // 2, y2 + 19, "교체 전", 13, MUTED, KR, "middle", 400)
d.tone(TX["T2"], y2, TX["T4"] - TX["T2"], ROW_H, OK, r=4, op="18", sw=1.1)
d.t((TX["T2"] + TX["T4"]) // 2, y2 + 19, "롤백 가능 (원복·잠금 해제)", 13, OK, KR, "middle", 600)
d.tone(TX["T4"], y2, TX["T5"] - TX["T4"], ROW_H, BAD, r=4, op="18", sw=1.1)
d.t((TX["T4"] + TX["T5"]) // 2, y2 + 19, "재발급 필요", 13, BAD, KR, "middle", 600)

# 5. 범례
d.legend(
    LEG_Y,
    [
        ("준비·분류", INFO),
        ("구 활성", WARN),
        ("공존·롤백 가능", OK),
        ("폐기·롤백 불가", BAD),
        ("폐기 관문(핵심)", ACC),
    ],
)

out = ASSETS / "02-01.rotation-five-stages.svg"
d.save(str(out))
print(f"wrote {out.name}")
