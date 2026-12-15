#!/usr/bin/env python3
# 타입 스펙: type-process
"""01-02 메모리 가상화·EPT·NPT 학습 지도 (4단계 프로세스)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 384

STAGES = [
    {
        "num": "01",
        "sec": "§1",
        "title": "2단계 주소 분리",
        "slot1": "GVA → GPA → HPA",
        "slot2": "게스트 CR3 = GPA",
        "metric": "0x1000_0000 격리",
        "color": INFO,
        "marker": "info",
        "focal": False,
    },
    {
        "num": "02",
        "sec": "§2",
        "title": "Shadow PT",
        "slot1": "Write-Protect #PF",
        "slot2": "SPT 동기화 · Exit",
        "metric": "1D 4회 · Exit 폭증",
        "color": BAD,
        "marker": "bad",
        "focal": False,
    },
    {
        "num": "03",
        "sec": "§3",
        "title": "EPT · NPT",
        "slot1": "CR3 + EPTP 하드웨어",
        "slot2": "2D Page Walk 24회",
        "metric": "Exit 제거 · 6배 비용",
        "color": ACC,
        "marker": "acc",
        "focal": True,
    },
    {
        "num": "04",
        "sec": "§4",
        "title": "VPID · Hugepage",
        "slot1": "VPID 태그 · PWC",
        "slot2": "2MB 15회 · 1GB 8회",
        "metric": "JVM · THP 진단",
        "color": OK,
        "marker": "ok",
        "focal": False,
    },
]

d = D(
    W,
    H,
    "VIRTUALIZATION · 01-02 · PROCESS",
    "메모리 가상화·EPT·NPT 학습 지도",
    "2단계 주소 분리(§1)에서 Shadow PT의 Write-Protect·VM Exit 병목(§2), EPT·NPT 하드웨어 2D Page Walk 24회(§3), VPID·Hugepage 15회·8회 완화와 JVM 운영(§4)으로 이어지는 4단계 지도",
    "주소 공간 분리에서 Shadow PT 병목, 하드웨어 2D Walk 24회, VPID·Hugepage 완화까지 네 단계로 잇습니다.",
)

N = len(STAGES)
CARD_W = 204
GAP = 24
START_X = (W - (N * CARD_W + (N - 1) * GAP)) // 2  # 36
PILL_Y = 100
PILL_H = 28
CARD_Y = 148
CARD_H = 152
ARR_Y = CARD_Y + CARD_H // 2  # 224


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 1) Connectors drawn before cards (z-order rule)
for i in range(N - 1):
    x1 = START_X + i * (CARD_W + GAP) + CARD_W
    x2 = START_X + (i + 1) * (CARD_W + GAP) - 2
    next_st = STAGES[i + 1]
    c = ACC if next_st["focal"] or STAGES[i]["focal"] else MUTED
    mk = "acc" if c == ACC else "ar"
    d.arrow([(x1, ARR_Y), (x2, ARR_Y)], c, mk, 1.4)

# 2) Stage pills & cards
for i, st in enumerate(STAGES):
    x = START_X + i * (CARD_W + GAP)
    cx = x + CARD_W // 2
    c = st["color"]

    # Step header pill
    pill_w = 88
    if st["focal"]:
        d.tone(cx - pill_w // 2, PILL_Y, pill_w, PILL_H, ACC, r=14, op="22", sw=1.4)
    else:
        d.box(cx - pill_w // 2, PILL_Y, pill_w, PILL_H, PAPER2, c, 1.0, r=14)
    d.t(cx, PILL_Y + 19, f'{st["num"]} · {st["sec"]}', 12, c, MONO, "middle", 600)
    d.line(cx, PILL_Y + PILL_H, cx, CARD_Y, c if st["focal"] else RULE, 1.0)

    # Stage card
    if st["focal"]:
        d.tone(x, CARD_Y, CARD_W, CARD_H, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(x, CARD_Y, CARD_W, CARD_H, PAPER2, RULE, 0.9, r=6)
        d.line(x + 12, CARD_Y, x + CARD_W - 12, CARD_Y, c, 2.0)

    d.t(cx, CARD_Y + 30, st["title"], 14, ACC if st["focal"] else INK, fam_of(st["title"]), "middle", 600)
    d.line(x + 16, CARD_Y + 44, x + CARD_W - 16, CARD_Y + 44, RULE, 0.8)

    d.t(cx, CARD_Y + 70, st["slot1"], 13, INK, fam_of(st["slot1"]), "middle")
    d.t(cx, CARD_Y + 96, st["slot2"], 13, MUTED, fam_of(st["slot2"]), "middle")

    d.line(x + 16, CARD_Y + 112, x + CARD_W - 16, CARD_Y + 112, RULE, 0.8)
    d.t(cx, CARD_Y + 136, st["metric"], 13, c, fam_of(st["metric"]), "middle", 600)

d.legend(
    332,
    [
        ("주소 분리 (§1)", INFO),
        ("SPT 병목 (§2)", BAD),
        ("2D Walk (§3)", ACC),
        ("완화 · 운영 (§4)", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "01-02.chapter-overview.svg"))
print("wrote:", out)
