#!/usr/bin/env python3
# 타입 스펙: type-steps
"""01-06 Server-First 프록시 교착 장 개요 (4단계 지도)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 412
STAGES = [
    {
        "num": "01",
        "sec": "§1",
        "title": "연결 · 첫 바이트",
        "lines": ["TCP 3-way handshake", "Client vs Server-First"],
        "color": INFO,
        "focal": False,
    },
    {
        "num": "02",
        "sec": "§2",
        "title": "초기 바이트 감지 · 교착",
        "lines": ["프록시 첫 바이트 대기", "상호 대기 · payload 0B"],
        "color": ACC,
        "focal": True,
    },
    {
        "num": "03",
        "sec": "§3",
        "title": "프록시별 회피",
        "lines": ["ssl_preread · inspect-delay", "tls_inspector · appProtocol"],
        "color": OK,
        "focal": False,
    },
    {
        "num": "04",
        "sec": "§4",
        "title": "계층별 진단",
        "lines": ["nc -vz (L4) · nc -w 5 (L7)", "백엔드 직결 · tcpdump"],
        "color": WARN,
        "focal": False,
    },
]

d = D(
    W,
    H,
    "PROXY · 01-06 · STEPS",
    "Server-First 프록시 교착 학습 지도",
    "TCP 연결과 첫 바이트 주체(§1)에서 초기 바이트 감지 교착(§2), 프록시별 회피 설정(§3), 계층별 진단 흐름(§4)으로 이어지는 4단계 지도",
    "연결 성립부터 교착 원인, 프록시별 회피 설정, 계층 분리 진단까지 네 단계로 따라갑니다.",
)

N = len(STAGES)
STAGE_W = 212
START_X = (W - N * STAGE_W) // 2  # 36
RAIL_Y = 160
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2
MED_R = 24

# ── 수평 레일 (순서를 표현하므로 인접 화살표 없음) ──────────────────────────
for i, st in enumerate(STAGES):
    x = START_X + i * STAGE_W
    cx = x + STAGE_W // 2
    c = st["color"]

    # 레일 세그먼트
    if st["focal"]:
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

    # 위쪽 단계 번호 + 절 표식
    d.t(cx, 120, f'{st["num"]} · {st["sec"]}', 13, c, MONO, "middle", 600)
    d.line(cx, 130, cx, RAIL_Y - 4, c if st["focal"] else RULE, 1.0)

    # 레일 중앙 메달리온
    d.o.append(
        f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="{1.6 if st["focal"] else 1.2}"/>'
    )
    d.t(cx, MED_CY + 5, st["num"], 14, c, MONO, "middle", 600)

    # 아래쪽 카드(제목 + 키워드 2줄)
    card_x = x + 10
    card_w = STAGE_W - 20
    card_y = 228
    card_h = 104
    if st["focal"]:
        d.tone(card_x, card_y, card_w, card_h, ACC, r=6, op="12", sw=1.4)
    else:
        d.box(card_x, card_y, card_w, card_h, PAPER2, RULE, 0.9, r=6)
        d.line(card_x + 12, card_y, card_x + card_w - 12, card_y, c, 2.0)

    d.t(cx, card_y + 30, st["title"], 13, ACC if st["focal"] else INK, KR, "middle", 600)
    d.t(cx, card_y + 58, st["lines"][0], 12, MUTED, MONO if all(ord(ch) < 128 for ch in st["lines"][0]) else KR, "middle")
    d.t(cx, card_y + 82, st["lines"][1], 12, MUTED, MONO if all(ord(ch) < 128 for ch in st["lines"][1]) else KR, "middle")

d.legend(
    360,
    [
        ("프로토콜 규격 (§1)", INFO),
        ("교착 메커니즘 (§2)", ACC),
        ("프록시 회피 (§3)", OK),
        ("계층별 진단 (§4)", WARN),
    ],
)

out = d.save("01-06.chapter-overview.svg")
print("wrote:", out)
