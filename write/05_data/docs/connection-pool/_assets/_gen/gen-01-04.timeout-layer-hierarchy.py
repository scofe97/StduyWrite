#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""바깥(API·Gateway)에서 안쪽(DB 락·쿼리)까지의 계층별 타임아웃 포함 관계 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 536
MARGIN_L = 76
CARD_X = MARGIN_L
CARD_W = 860
CARD_H = 76
CARD_GAP = 12
Y0 = 100
N_LAYERS = 4
STACK_BOT = Y0 + N_LAYERS * CARD_H + (N_LAYERS - 1) * CARD_GAP  # 440
RULER_Y = STACK_BOT + 12  # 452
LEG_Y = 492
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 우측 시간 포함 트랙 (0s..10s = 280px, 1s당 28px)
TRACK_X = CARD_X + CARD_W - 296
TRACK_W = 280
PX_PER_SEC = 28

d = D(
    W,
    H,
    "LAYER STACK · TIMEOUT HIERARCHY",
    "바깥에서 안쪽으로 줄어드는 계층별 타임아웃 정렬",
    "1층 API·Gateway 10초 안에 2층 Hikari connectionTimeout 3초와 JDBC socketTimeout 6초(합 9초)가 들어가고, "
    "그 안쪽에 3층 DB statement_timeout 5초와 4층 lock_timeout 2초가 포함되도록 정렬한 예시 구조.",
    lead="안쪽 계층이 바깥보다 먼저 끊어져야 클라이언트 재시도 폭풍과 DB 좀비 쿼리 누적을 막습니다 (수치 예시)",
)

# 좌측 방향 지시자 (회전 transform 없이 가로 2줄 + 수직 화살표)
d.t(38, Y0 + 16, "OUTER", 11, MUTED, MONO, "middle", 600)
d.arrow([(38, Y0 + 28), (38, STACK_BOT - 28)], MUTED, "ar", 1.4)
d.t(38, STACK_BOT - 12, "INNER", 11, MUTED, MONO, "middle", 600)

# 4개 계층 정의: (tag, title, sub, segs[(start_s, dur_s, lab, col)], col, focal)
LAYERS = [
    (
        "L1 · EDGE",
        "API · Gateway 요청",
        "클라이언트 총 대기 상한",
        [(0, 10, "10s", INFO)],
        INFO,
        False,
    ),
    (
        "L2 · POOL·JDBC",
        "HikariCP · JDBC 소켓",
        "connectionTimeout 3s + socketTimeout 6s",
        [(0, 3, "3s", ACC), (3, 6, "6s", ACC)],
        ACC,
        True,
    ),
    (
        "L3 · DB QUERY",
        "DB 쿼리 실행 한도",
        "statement_timeout · max_execution_time",
        [(3, 5, "5s", OK)],
        OK,
        False,
    ),
    (
        "L4 · DB LOCK",
        "DB 락 · 유휴 트랜잭션",
        "lock_timeout 2s · idle_in_transaction_session_timeout 10s",
        [(3, 2, "2s", WARN)],
        WARN,
        False,
    ),
]

for i, (tag, title, sub, segs, col, focal) in enumerate(LAYERS):
    cy = Y0 + i * (CARD_H + CARD_GAP)
    if focal:
        d.tone(CARD_X, cy, CARD_W, CARD_H, ACC, r=6, op="16", sw=1.5)
    else:
        fill = PAPER2 if i % 2 == 1 else PAPER
        d.box(CARD_X, cy, CARD_W, CARD_H, fill=fill, stroke=RULE, sw=1.0, r=6)

    # 좌측 인덱스 태그
    d.t(CARD_X + 16, cy + 28, tag, 10, col, MONO, "start", 600)
    # 계층 이름 + 보조 라벨
    d.t(CARD_X + 144, cy + 32, title, 15, ACC if focal else INK, KR, "start", 600)
    d.t(CARD_X + 144, cy + 56, sub, 13 if any("가" <= ch <= "힣" for ch in sub) else 11, MUTED, KR if any("가" <= ch <= "힣" for ch in sub) else MONO, "start")

    # 우측 시간 포함 트랙 배경
    ty = cy + 24
    th = 28
    d.box(TRACK_X, ty, TRACK_W, th, fill=PAPER, stroke=RULE, sw=0.8, r=4)

    # 각 구간 막대
    for s0, dur, lab, sc in segs:
        bx = TRACK_X + s0 * PX_PER_SEC
        bw = dur * PX_PER_SEC
        d.o.append(
            f'<rect x="{bx + 2}" y="{ty + 2}" width="{bw - 4}" height="{th - 4}" rx="3" '
            f'fill="{sc}28" stroke="{sc}" stroke-width="1.2"/>'
        )
        d.t(bx + bw // 2, ty + 18, lab, 11, sc, MONO, "middle", 600)

# 하단 시간 눈금선 (트랙 아래 정렬)
d.line(TRACK_X, RULER_Y, TRACK_X + TRACK_W, RULER_Y, RULE, 0.8)
for sec in (0, 3, 5, 8, 9, 10):
    tx = TRACK_X + sec * PX_PER_SEC
    d.line(tx, RULER_Y - 4, tx, RULER_Y + 4, MUTED, 0.9)
    d.t(tx, RULER_Y + 18, f"{sec}s", 11, MUTED, MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("API 상한(10s)", INFO),
        ("풀·JDBC 경계(Focal)", ACC),
        ("쿼리 한도(5s)", OK),
        ("락 한도(2s)", WARN),
    ],
)

out = ASSETS / "01-04.timeout-layer-hierarchy.svg"
d.save(str(out))
print(f"wrote {out.name}")
