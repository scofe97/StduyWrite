#!/usr/bin/env python3
# 타입 스펙: type-data-flow
"""01-02 2D Page Walk 24회 계산 흐름 및 Hugepage 비례 축소 (GVA 0x7fff_1234_5678)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 600

d = D(
    W,
    H,
    "VIRTUALIZATION · 01-02 · DATA-FLOW",
    "2D Page Walk 24회 흐름 (GVA 0x7fff_1234_5678)",
    "gCR3에서 출발해 48비트 GVA 0x7fff_1234_5678(PML4 0x0ff·PDPT 0x1fc·PD 0x091·PT 0x145·off 0x678)이 게스트 4계층과 호스트 EPT 4계층을 1↓·2↑ 왕복해 16+4+4=24회(DRAM 데이터 +1회 포함 총 25회) 참조하는 경로와, §4 Hugepage 비례 축소(24:15:8)를 함께 보인다.",
    "gCR3에서 출발해 게스트 4계층마다 EPT 4계층을 왕복(1↓·2↑)해 테이블 24회(데이터 포함 25회)를 읽습니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# Deterministic grid geometry (all multiples of 4)
LABEL_X = 72
DIV_X = 140
CR3_X, CR3_W = 148, 68
NW = 120
NH = 52
GAP = 24
STEP_W = NW + GAP  # 144
NX = [240 + j * STEP_W for j in range(5)]  # [240, 384, 528, 672, 816]
CX = [x + NW // 2 for x in NX]             # [300, 444, 588, 732, 876]

# Row y positions
GVA_Y, GVA_H = 100, 36
L1_DIV_Y = 148
L1_NY = 164
L2_DIV_Y = 252
L2_NY = 288
SUM_Y, SUM_H = 364, 48
HP_DIV_Y = 428
BAR_X = 256
BAR_H = 22
BAR_YS = [440, 472, 504]

# 1) Lane dividers & label column separator
d.line(DIV_X, GVA_Y, DIV_X, 536, RULE, 0.9)
d.line(20, L1_DIV_Y, W - 20, L1_DIV_Y, RULE, 0.8)
d.line(20, L2_DIV_Y, W - 20, L2_DIV_Y, RULE, 0.8)
d.line(20, HP_DIV_Y, W - 20, HP_DIV_Y, RULE, 0.8)

# Lane labels (left column)
d.t(LABEL_X, GVA_Y + 14, "GVA (48b)", 12, INFO, MONO, "middle", 600)
d.t(LABEL_X, GVA_Y + 32, "5개 비트 구간", 13, MUTED, KR, "middle")

d.t(LABEL_X, L1_NY + 10, "GUEST PT", 12, INFO, MONO, "middle", 600)
d.t(LABEL_X, L1_NY + 30, "GVA → GPA", 12, MUTED, MONO, "middle")
d.t(LABEL_X, L1_NY + 50, "엔트리 4회", 13, INFO, KR, "middle")

d.t(LABEL_X, L2_NY + 10, "HOST EPT", 12, WARN, MONO, "middle", 600)
d.t(LABEL_X, L2_NY + 30, "GPA → HPA", 12, MUTED, MONO, "middle")
d.t(LABEL_X, L2_NY + 50, "16 + 4 = 20회", 13, WARN, KR, "middle")

d.t(LABEL_X, SUM_Y + 29, "합계 · DRAM", 13, MUTED, KR, "middle", 600)

d.t(LABEL_X, BAR_YS[0] + 22, "HUGEPAGE", 12, OK, MONO, "middle", 600)
d.t(LABEL_X, BAR_YS[1] + 16, "§4 미리보기", 13, MUTED, KR, "middle")
d.t(LABEL_X, BAR_YS[2] + 14, "g×h + g + h", 12, MUTED, MONO, "middle")

# 2) Connectors (drawn before all node boxes — z-order rule)
# GVA field -> Guest PT downward arrows
for j in range(5):
    d.arrow([(CX[j], GVA_Y + GVA_H), (CX[j], L1_NY - 2)], MUTED, "ar", 1.1)

# gCR3 -> gPML4 start arrow
d.arrow([(CR3_X + CR3_W, L1_NY + NH // 2), (NX[0] - 2, L1_NY + NH // 2)], INFO, "info", 1.3)

# Guest PT horizontal progression arrows (Col 0->1->2->3->4)
for j in range(4):
    d.arrow([(NX[j] + NW, L1_NY + NH // 2), (NX[j + 1] - 2, L1_NY + NH // 2)], INFO, "info", 1.3)

# Guest PT <-> Host EPT vertical 2D lookup pairs (Col 0..3)
for j in range(4):
    # 1↓ Down: GPA to EPT
    d.arrow([(CX[j] - 18, L1_NY + NH), (CX[j] - 18, L2_NY - 2)], WARN, "warn", 1.3)
    d.t(CX[j] - 26, L2_DIV_Y - 12, "1↓", 12, WARN, MONO, "end", 600)
    # 2↑ Up: HPA back to read guest entry
    d.arrow([(CX[j] + 18, L2_NY), (CX[j] + 18, L1_NY + NH + 2)], INFO, "info", 1.3, dash="4 3")
    d.t(CX[j] + 26, L2_DIV_Y - 12, "2↑", 12, INFO, MONO, "start", 600)

# Focal arrow: Col 4 Data GPA -> Final EPT 4-level (accent)
d.arrow([(CX[4], L1_NY + NH), (CX[4], L2_NY - 2)], ACC, "acc", 1.6)

# Final EPT -> DRAM data (+1) downward arrow
d.arrow([(CX[4], L2_NY + NH), (CX[4], SUM_Y - 2)], ACC, "acc", 1.4)

# Summary bar -> DRAM data horizontal arrow
d.arrow([(792, SUM_Y + SUM_H // 2), (NX[4] - 2, SUM_Y + SUM_H // 2)], MUTED, "ar", 1.3)

# 3) Top GVA bit-split cells
GVA_FIELDS = [
    ("PML4", "0x0ff"),
    ("PDPT", "0x1fc"),
    ("PD", "0x091"),
    ("PT", "0x145"),
    ("off", "0x678"),
]
for j, (name, val) in enumerate(GVA_FIELDS):
    d.box(NX[j], GVA_Y, NW, GVA_H, PAPER2, INFO, 1.0, r=4)
    d.t(CX[j], GVA_Y + 23, f"{name} {val}", 12, INK, MONO, "middle", 600)

# 4) Lane 1: gCR3 start node + Guest PT nodes
d.box(CR3_X, L1_NY, CR3_W, NH, PAPER2, INFO, 1.1, r=6)
d.t(CR3_X + CR3_W / 2, L1_NY + 22, "gCR3", 12, INFO, MONO, "middle", 600)
d.t(CR3_X + CR3_W / 2, L1_NY + 41, "시작", 13, MUTED, KR, "middle")

GUEST_NODES = [
    ("gPML4", "+1회"),
    ("gPDPT", "+1회"),
    ("gPD", "+1회"),
    ("gPT", "+1회"),
    ("데이터 GPA", "+ off 0x678"),
]
for j, (title, sub) in enumerate(GUEST_NODES):
    d.box(NX[j], L1_NY, NW, NH, PAPER2, INFO, 1.1, r=6)
    d.t(CX[j], L1_NY + 22, title, 13, INK, fam_of(title), "middle", 600)
    d.t(CX[j], L1_NY + 42, sub, 12 if fam_of(sub) == MONO else 13, INFO, fam_of(sub), "middle")

# 5) Lane 2: Host EPT nodes (Col 0..3 WARN, Col 4 ACC focal)
for j in range(4):
    d.box(NX[j], L2_NY, NW, NH, f"{WARN}12", WARN, 1.1, r=6)
    d.t(CX[j], L2_NY + 22, "EPT 4계층", 13, WARN, KR, "middle", 600)
    d.t(CX[j], L2_NY + 42, "4회", 13, INK, KR, "middle")

# Focal node: Final data EPT 4-level
d.tone(NX[4], L2_NY, NW, NH, ACC, r=6, op="16", sw=1.4)
d.t(CX[4], L2_NY + 22, "최종 EPT", 13, ACC, KR, "middle", 600)
d.t(CX[4], L2_NY + 42, "4회 → HPA", 13, INK, KR, "middle", 600)

# 6) Total + DRAM data access (+1 = 25)
d.box(CR3_X, SUM_Y, 792 - CR3_X, SUM_H, PAPER2, RULE, 0.9, r=6)
d.t((CR3_X + 792) / 2, SUM_Y + 29, "테이블 합계: EPT 16 + 게스트 4 + 최종 4 = 24회", 13, INK, KR, "middle", 600)

d.box(NX[4], SUM_Y, NW, SUM_H, PAPER2, RULE, 1.1, r=6)
d.t(CX[4], SUM_Y + 21, "DRAM 데이터", 13, INK, KR, "middle", 600)
d.t(CX[4], SUM_Y + 40, "+1회 (총 25회)", 13, MUTED, KR, "middle")

# 7) Bottom proportional comparison bars (24 : 15 : 8, NO arrows)
HP_BARS = [
    ("4KB × 4KB", 24, "24회 (기준 · 100%)", MUTED, "#8B98A922", MUTED),
    ("2MB × 2MB", 15, "15회 (PT 생략 · 63%)", OK, f"{OK}22", INK),
    ("1GB × 1GB", 8, "8회 (PD·PT 생략 · 33%)", OK, f"{OK}22", INK),
]
PX_PER_WALK = 20  # 24 -> 480px, 15 -> 300px, 8 -> 160px

for row_y, (label, walks, desc_txt, stroke_c, fill_c, txt_c) in zip(BAR_YS, HP_BARS):
    bar_w = walks * PX_PER_WALK
    d.t(BAR_X - 12, row_y + 15, label, 12, stroke_c, MONO, "end", 600)
    d.box(BAR_X, row_y, bar_w, BAR_H, fill_c, stroke_c, 1.2, r=4)
    d.t(BAR_X + bar_w + 12, row_y + 16, desc_txt, 13, txt_c, KR, "start")

# Legend
d.legend(
    552,
    [
        ("게스트 PT (+4회)", INFO),
        ("EPT 중첩 (16회)", WARN),
        ("최종 EPT (+4회)", ACC),
        ("Hugepage 축소 (§4)", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "01-02.ept-2d-page-walk.svg"))
print("wrote:", out)
