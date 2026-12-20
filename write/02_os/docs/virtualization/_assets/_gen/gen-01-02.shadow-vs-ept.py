#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""01-02 Shadow PT와 EPT·NPT 주소 변환 경로 대비 (상하 2존 아키텍처)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 580

d = D(
    W,
    H,
    "VIRTUALIZATION · 01-02 · ARCHITECTURE",
    "Shadow PT와 EPT·NPT 주소 변환 경로 대비",
    "위 Shadow PT는 게스트 PT 쓰기 시 Write-Protect #PF(A1→A2), CR3 교체 시 제어 레지스터 Exit 28(A1')로 VMM이 SPT를 물리 CR3에 적재(A3)하고 VM Entry로 복귀(A4)한 뒤 MMU가 호스트 DRAM에 접근(A5)한다. 아래 EPT·NPT는 게스트 GVA·CR3(B1)와 VMM EPTP·nCR3(B1')를 하드웨어 MMU가 직접 2D Walk(B2)해 DRAM에 닿고(B3) 예외 시에만 VMM으로 빠진다(B3').",
    "Shadow PT는 PT 쓰기·CR3 교체마다 VMM 개입과 VM Entry를 거치고, EPT·NPT는 MMU가 직접 변환합니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


def node(x, y, w, h, title, sub, stroke=RULE, sw=1.0, fill=PAPER2, title_c=INK, sub_c=MUTED):
    d.box(x, y, w, h, fill, stroke, sw, r=6)
    d.t(x + w / 2, y + 23, title, 13, title_c, fam_of(title), "middle", 600)
    d.t(x + w / 2, y + 43, sub, 12 if fam_of(sub) == MONO else 13, sub_c, fam_of(sub), "middle")


def alabel(x, y, txt, c=MUTED, anchor="middle"):
    is_ko = any("가" <= ch <= "힣" for ch in txt)
    sz = 13 if is_ko else 12
    w = sum(sz * 1.0 if "가" <= ch <= "힣" else sz * 0.62 for ch in txt) + 12
    rx = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x - 4)
    d.o.append(f'<rect x="{rx:.1f}" y="{y - 12}" width="{w:.1f}" height="18" rx="3" fill="{PAPER}"/>')
    d.t(x, y + 2, txt, sz, c, KR if is_ko else MONO, anchor, 600)


# 1) Zones (drawn first)
d.zone(24, 104, 912, 196, "SHADOW PT · 소프트웨어 동기화", 13, BAD)
d.zone(24, 324, 912, 188, "EPT · NPT · 하드웨어 2단계 변환", 13, OK)

# ── TOP ZONE: SHADOW PT ───────────────────────────────────────────────────────
TY = 128
TH = 56
TX = [44, 268, 500, 740]
TW = [160, 168, 176, 176]
DRAM_TY, DRAM_TH = 232, 52

# Connectors (drawn before boxes)
# A1: Guest PT write -> Write-Protect #PF
d.arrow([(TX[0] + TW[0], TY + 28), (TX[1] - 2, TY + 28)], BAD, "bad", 1.5)
# A2: Write-Protect -> VMM (VM Exit)
d.arrow([(TX[1] + TW[1], TY + 28), (TX[2] - 2, TY + 28)], BAD, "bad", 1.5)
# A3: VMM -> Physical CR3 · MMU (load SPT HPA)
d.arrow([(TX[2] + TW[2], TY + 28), (TX[3] - 2, TY + 28)], WARN, "warn", 1.5)
# A5: Physical CR3 · MMU -> Host DRAM (HPA)
d.arrow([(TX[3] + TW[3] / 2, TY + TH), (TX[3] + TW[3] / 2, DRAM_TY - 2)], MUTED, "ar", 1.4)

# A1': CR3 replacement -> CR-access Exit 28 straight to VMM (bypasses Write-Protect #PF)
CR3_Y = 224
d.arrow(
    [(160, TY + TH), (160, CR3_Y), (552, CR3_Y), (552, TY + TH + 2)],
    BAD,
    "bad",
    1.4,
)

# A4: VMM -> Guest OS via VM Entry (concentric outer return, zero crossings)
RET_Y = 276
d.arrow(
    [(624, TY + TH), (624, RET_Y), (92, RET_Y), (92, TY + TH + 2)],
    MUTED,
    "ar",
    1.3,
    dash="5 3",
)

# Boxes (top zone)
node(TX[0], TY, TW[0], TH, "게스트 OS", "Non-Root · GVA", RULE, 1.0)
node(TX[1], TY, TW[1], TH, "Write-Protect", "#PF 트랩 · VM Exit", BAD, 1.2, f"{BAD}12", BAD, INK)
node(TX[2], TY, TW[2], TH, "VMM (Root)", "SPT(GVA→HPA)", WARN, 1.2, f"{WARN}12", WARN, INK)
node(TX[3], TY, TW[3], TH, "물리 CR3 · MMU", "SPT 1D 4계층", RULE, 1.0)
node(TX[3], DRAM_TY, TW[3], DRAM_TH, "호스트 DRAM (HPA)", "SPT 변환 접근", RULE, 1.0)

# Edge labels (top zone)
alabel((TX[0] + TW[0] + TX[1]) / 2, TY + 12, "A1 쓰기", BAD)
alabel((TX[1] + TW[1] + TX[2]) / 2, TY + 12, "A2 Exit", BAD)
alabel((TX[2] + TW[2] + TX[3]) / 2, TY + 12, "A3 적재", WARN)
alabel(356, CR3_Y - 12, "A1' CR3 교체 · Exit 28", BAD)
alabel(356, RET_Y - 12, "A4 VM Entry (복귀)", MUTED)
alabel(TX[3] + TW[3] / 2 + 12, (TY + TH + DRAM_TY) / 2, "A5 HPA", MUTED, "start")

# ── BOTTOM ZONE: EPT · NPT ────────────────────────────────────────────────────
BY1, BY2 = 348, 432
BH = 56
LX, LW = 44, 200
MX, MW, MY, MH = 368, 224, 356, 124
RX, RW = 716, 200

# Connectors (drawn before boxes)
d.arrow([(LX + LW, BY1 + BH / 2), (MX - 2, BY1 + BH / 2)], OK, "ok", 1.5)
d.arrow([(LX + LW, BY2 + BH / 2), (MX - 2, BY2 + BH / 2)], MUTED, "ar", 1.5)
d.arrow([(MX + MW, BY1 + BH / 2), (RX - 2, BY1 + BH / 2)], OK, "ok", 1.5)
d.arrow([(MX + MW, BY2 + BH / 2), (RX - 2, BY2 + BH / 2)], WARN, "warn", 1.4, dash="5 3")

# Left inputs
node(LX, BY1, LW, BH, "게스트 OS (Non-Root)", "GVA + 게스트 CR3", OK, 1.1)
node(LX, BY2, LW, BH, "VMM (Root 설정)", "EPTP · nCR3 (GPA→HPA)", RULE, 1.0)

# Center focal: Hardware MMU
d.tone(MX, MY, MW, MH, ACC, r=6, op="14", sw=1.4)
d.t(MX + MW / 2, MY + 32, "하드웨어 MMU", 14, ACC, KR, "middle", 600)
d.t(MX + MW / 2, MY + 64, "CR3 + EPTP·nCR3 직접 변환", 13, INK, KR, "middle")
d.t(MX + MW / 2, MY + 94, "B2 2D Walk (최악 24회)", 13, MUTED, KR, "middle")

# Right outputs
node(RX, BY1, RW, BH, "호스트 DRAM (HPA)", "VM Exit 없이 접근", OK, 1.1)
node(RX, BY2, RW, BH, "VMM 예외 (Root)", "EPT Violation", WARN, 1.1, f"{WARN}12", WARN, INK)

# Edge labels (bottom zone)
alabel((LX + LW + MX) / 2, BY1 + BH / 2 - 14, "B1 GVA, CR3", OK)
alabel((LX + LW + MX) / 2, BY2 + BH / 2 - 14, "B1' EPTP, nCR3", MUTED)
alabel((MX + MW + RX) / 2, BY1 + BH / 2 - 14, "B3 HPA", OK)
alabel((MX + MW + RX) / 2, BY2 + BH / 2 - 14, "B3' 예외 시", WARN)

# Legend
d.legend(
    532,
    [
        ("하드웨어 MMU", ACC),
        ("Write-Protect · Exit 28", BAD),
        ("VMM 동기화 · 예외", WARN),
        ("Exit 없는 직접 경로", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "01-02.shadow-vs-ept.svg"))
print("wrote:", out)
