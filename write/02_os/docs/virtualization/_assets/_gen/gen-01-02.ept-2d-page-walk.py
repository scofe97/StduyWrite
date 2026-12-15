#!/usr/bin/env python3
# 타입 스펙: type-data-flow
"""01-02 2D Page Walk 24회 계산 흐름 및 Hugepage 축소 (GVA 0x7fff_1234_5678)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 540

d = D(
    W,
    H,
    "VIRTUALIZATION · 01-02 · DATA-FLOW",
    "2D Page Walk 24회 흐름 (GVA 0x7fff_1234_5678)",
    "48비트 GVA 0x7fff_1234_5678(PML4 0x0ff·PDPT 0x1fc·PD 0x091·PT 0x145·off 0x678)이 게스트 4단계와 호스트 EPT 4단계를 중첩해 16+4+4=24회(데이터 포함 25회) 참조하는 경로와, 2MB×2MB 15회·1GB×1GB 8회 축소를 함께 보인다.",
    "게스트 4단계마다 EPT 4단계가 중첩되어 16+4+4=24회 테이블을 읽고, Hugepage로 15회·8회까지 줄어듭니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# Deterministic grid geometry (all multiples of 4)
LABEL_X = 76
DIV_X = 140
STEP_W = 156
NW = 128
NH = 56
CX = [DIV_X + 16 + j * STEP_W + NW // 2 for j in range(5)]  # [220, 376, 532, 688, 844]
NX = [c - NW // 2 for c in CX]                               # [156, 312, 468, 624, 780]

# Row y positions
GVA_Y = 100
GVA_H = 36
L1_TOP, L1_H = 152, 88
L1_NY = L1_TOP + 16  # 168
L2_TOP, L2_H = 264, 88
L2_NY = L2_TOP + 16  # 280
SUM_TOP = 376
SUM_Y = 396
SUM_H = 68

# 1) Lane dividers & label column separator
d.line(DIV_X, GVA_Y, DIV_X, SUM_TOP + 92, RULE, 0.9)
d.line(20, L1_TOP - 8, W - 20, L1_TOP - 8, RULE, 0.8)
d.line(20, L2_TOP - 12, W - 20, L2_TOP - 12, RULE, 0.8)
d.line(20, SUM_TOP - 8, W - 20, SUM_TOP - 8, RULE, 0.8)

# Lane labels (left column)
d.t(LABEL_X, GVA_Y + 14, "GVA (48b)", 12, INFO, MONO, "middle", 600)
d.t(LABEL_X, GVA_Y + 32, "5개 비트 구간", 13, MUTED, KR, "middle")

d.t(LABEL_X, L1_TOP + 34, "GUEST PT", 12, INFO, MONO, "middle", 600)
d.t(LABEL_X, L1_TOP + 54, "GVA → GPA", 12, MUTED, MONO, "middle")
d.t(LABEL_X, L1_TOP + 74, "엔트리 4회", 13, INFO, KR, "middle")

d.t(LABEL_X, L2_TOP + 34, "HOST EPT", 12, WARN, MONO, "middle", 600)
d.t(LABEL_X, L2_TOP + 54, "GPA → HPA", 12, MUTED, MONO, "middle")
d.t(LABEL_X, L2_TOP + 74, "16 + 4 = 20회", 13, WARN, KR, "middle")

d.t(LABEL_X, SUM_Y + 26, "HUGEPAGE", 12, OK, MONO, "middle", 600)
d.t(LABEL_X, SUM_Y + 46, "g×h + g + h", 12, MUTED, MONO, "middle")

# 2) Connectors (drawn before all node boxes — z-order rule)
# GVA field -> Guest PT downward arrows
for j in range(5):
    d.arrow([(CX[j], GVA_Y + GVA_H), (CX[j], L1_NY - 2)], MUTED, "ar", 1.1)

# Guest PT horizontal progression arrows (Col 0->1->2->3->4)
for j in range(4):
    d.arrow([(NX[j] + NW, L1_NY + NH // 2), (NX[j + 1] - 2, L1_NY + NH // 2)], INFO, "info", 1.3)

# Guest PT <-> Host EPT vertical 2D lookup pairs (Col 0..3)
for j in range(4):
    # Down: GPA to EPT
    d.arrow([(CX[j] - 16, L1_NY + NH), (CX[j] - 16, L2_NY - 2)], WARN, "warn", 1.3)
    # Up: HPA back to read guest entry
    d.arrow([(CX[j] + 16, L2_NY), (CX[j] + 16, L1_NY + NH + 2)], INFO, "info", 1.3, dash="4 3")

# Focal arrow: Col 4 Data GPA -> Final EPT 4-level (accent)
d.arrow([(CX[4], L1_NY + NH), (CX[4], L2_NY - 2)], ACC, "acc", 1.6)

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

# 4) Lane 1: Guest PT nodes
GUEST_NODES = [
    ("gPML4", "+1회"),
    ("gPDPT", "+1회"),
    ("gPD", "+1회"),
    ("gPT", "+1회"),
    ("데이터 GPA", "off 0x678"),
]
for j, (title, sub) in enumerate(GUEST_NODES):
    d.box(NX[j], L1_NY, NW, NH, PAPER2, INFO, 1.1, r=6)
    d.t(CX[j], L1_NY + 24, title, 13, INK, fam_of(title), "middle", 600)
    d.t(CX[j], L1_NY + 44, sub, 12 if fam_of(sub) == MONO else 13, INFO, fam_of(sub), "middle")

# 5) Lane 2: Host EPT nodes (Col 0..3 WARN, Col 4 ACC focal)
for j in range(4):
    d.box(NX[j], L2_NY, NW, NH, f"{WARN}12", WARN, 1.1, r=6)
    d.t(CX[j], L2_NY + 24, "EPT 4단계", 13, WARN, KR, "middle", 600)
    d.t(CX[j], L2_NY + 44, "4회", 13, INK, KR, "middle")

# Focal node: Final data EPT 4-level
d.tone(NX[4], L2_NY, NW, NH, ACC, r=6, op="16", sw=1.4)
d.t(CX[4], L2_NY + 24, "최종 EPT", 13, ACC, KR, "middle", 600)
d.t(CX[4], L2_NY + 44, "4회 → HPA", 13, INK, KR, "middle", 600)

# 6) Bottom summary strip: 4KB vs 2MB vs 1GB
SUM_CARDS = [
    (156, 240, "4KB × 4KB", "24회 (데이터 25회)", WARN, f"{WARN}12"),
    (424, 240, "2MB × 2MB", "15회 (PT 생략)", INFO, PAPER2),
    (692, 216, "1GB × 1GB", "8회 (PD·PT 생략)", OK, f"{OK}12"),
]
# Arrows between summary cards
d.arrow([(156 + 240, SUM_Y + SUM_H // 2), (424 - 2, SUM_Y + SUM_H // 2)], MUTED, "ar", 1.3)
d.arrow([(424 + 240, SUM_Y + SUM_H // 2), (692 - 2, SUM_Y + SUM_H // 2)], OK, "ok", 1.3)

for x, w, title, sub, c, fill in SUM_CARDS:
    d.box(x, SUM_Y, w, SUM_H, fill, c, 1.2, r=6)
    d.t(x + w / 2, SUM_Y + 26, title, 13, c, MONO, "middle", 600)
    d.t(x + w / 2, SUM_Y + 50, sub, 13, INK, KR, "middle")

# Legend
d.legend(
    492,
    [
        ("게스트 PT (+4회)", INFO),
        ("EPT 중첩 (16회 · 24회)", WARN),
        ("최종 EPT (+4회)", ACC),
        ("Hugepage 축소 (8회)", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "01-02.ept-2d-page-walk.svg"))
print("wrote:", out)
