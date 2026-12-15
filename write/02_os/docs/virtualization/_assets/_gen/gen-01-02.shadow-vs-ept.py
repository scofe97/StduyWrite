#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""01-02 Shadow PT와 EPT·NPT 주소 변환 경로 대비 (상하 2존 아키텍처)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 520

d = D(
    W,
    H,
    "VIRTUALIZATION · 01-02 · ARCHITECTURE",
    "Shadow PT와 EPT·NPT 주소 변환 경로 대비",
    "위 Shadow PT는 게스트 PT 쓰기마다 Write-Protect #PF와 VM Exit으로 VMM이 SPT(GVA→HPA)를 동기화해 물리 CR3에 적재한다. 아래 EPT·NPT는 게스트 CR3와 VMM EPTP를 하드웨어 MMU가 직접 걷고 EPT Violation 시에만 VMM으로 빠진다.",
    "Shadow PT는 게스트 PT 수정마다 VM Exit을 거치고, EPT·NPT는 MMU가 CR3와 EPTP를 직접 걷습니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


def node(x, y, w, h, title, sub, stroke=RULE, sw=1.0, fill=PAPER2, title_c=INK, sub_c=MUTED):
    d.box(x, y, w, h, fill, stroke, sw, r=6)
    d.t(x + w / 2, y + 24, title, 13, title_c, fam_of(title), "middle", 600)
    d.t(x + w / 2, y + 46, sub, 12 if fam_of(sub) == MONO else 13, sub_c, fam_of(sub), "middle")


def alabel(x, y, txt, c=MUTED):
    is_ko = any("가" <= ch <= "힣" for ch in txt)
    sz = 13 if is_ko else 12
    w = len(txt) * (13.0 if is_ko else 7.5) + 12
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="18" rx="3" fill="{PAPER}"/>')
    d.t(x, y + 2, txt, sz, c, KR if is_ko else MONO, "middle", 600)


# 1) Zones (drawn first)
d.zone(24, 108, 912, 160, "SHADOW PT", 13, BAD)
d.zone(24, 292, 912, 160, "EPT · NPT", 13, OK)

# ── TOP ZONE: SHADOW PT ───────────────────────────────────────────────────────
TY = 140
TH = 60
TX = [48, 272, 496, 720]
TW = 180

# Connectors (drawn before boxes)
d.arrow([(TX[0] + TW, TY + 30), (TX[1] - 2, TY + 30)], BAD, "bad", 1.5)
d.arrow([(TX[1] + TW, TY + 30), (TX[2] - 2, TY + 30)], BAD, "bad", 1.5)
d.arrow([(TX[2] + TW, TY + 30), (TX[3] - 2, TY + 30)], WARN, "warn", 1.5)

# Return path: VM Entry back to Guest OS
RY = 240
d.arrow(
    [(TX[3] + TW / 2, TY + TH), (TX[3] + TW / 2, RY), (TX[0] + TW / 2, RY), (TX[0] + TW / 2, TY + TH + 2)],
    MUTED,
    "ar",
    1.3,
    dash="5 3",
)

# Boxes (top zone)
node(TX[0], TY, TW, TH, "게스트 OS", "PT 쓰기 · CR3 교체", RULE, 1.0)
node(TX[1], TY, TW, TH, "Write-Protect", "#PF 트랩 · VM Exit", BAD, 1.2, f"{BAD}12", BAD, INK)
node(TX[2], TY, TW, TH, "VMM", "SPT(GVA→HPA)", WARN, 1.2, f"{WARN}12", WARN, INK)
node(TX[3], TY, TW, TH, "물리 CR3 · MMU", "SPT 1D 4회", RULE, 1.0)

# Edge labels (top zone)
alabel((TX[0] + TW + TX[1]) / 2, TY + 14, "쓰기", BAD)
alabel((TX[1] + TW + TX[2]) / 2, TY + 14, "Exit", BAD)
alabel((TX[2] + TW + TX[3]) / 2, TY + 14, "적재", WARN)
alabel(480, RY - 12, "VM Entry", MUTED)

# ── BOTTOM ZONE: EPT · NPT ────────────────────────────────────────────────────
BY1, BY2 = 316, 384
BH = 52
LX, LW = 48, 200
MX, MW, MY, MH = 336, 240, 324, 104
RX, RW = 668, 244

# Connectors (drawn before boxes)
d.arrow([(LX + LW, BY1 + BH / 2), (MX - 2, BY1 + BH / 2)], OK, "ok", 1.5)
d.arrow([(LX + LW, BY2 + BH / 2), (MX - 2, BY2 + BH / 2)], MUTED, "ar", 1.5)
d.arrow([(MX + MW, BY1 + BH / 2), (RX - 2, BY1 + BH / 2)], OK, "ok", 1.5)
d.arrow([(MX + MW, BY2 + BH / 2), (RX - 2, BY2 + BH / 2)], WARN, "warn", 1.4, dash="5 3")

# Left inputs
node(LX, BY1, LW, BH, "게스트 CR3", "GVA → GPA", OK, 1.1)
node(LX, BY2, LW, BH, "VMM EPTP · nCR3", "GPA → HPA", RULE, 1.0)

# Center focal: Hardware MMU
d.tone(MX, MY, MW, MH, ACC, r=6, op="14", sw=1.4)
d.t(MX + MW / 2, MY + 28, "하드웨어 MMU", 14, ACC, KR, "middle", 600)
d.t(MX + MW / 2, MY + 56, "CR3 + EPTP 직접 변환", 13, INK, KR, "middle")
d.t(MX + MW / 2, MY + 82, "2D Walk 24회", 13, MUTED, KR, "middle")

# Right outputs
node(RX, BY1, RW, BH, "호스트 DRAM (HPA)", "Exit 없이 접근", OK, 1.1)
node(RX, BY2, RW, BH, "VMM 예외", "EPT Violation", WARN, 1.1)

# Edge labels (bottom zone)
alabel((LX + LW + MX) / 2, BY1 + BH / 2 - 14, "GPA", OK)
alabel((LX + LW + MX) / 2, BY2 + BH / 2 - 14, "EPTP", MUTED)
alabel((MX + MW + RX) / 2, BY1 + BH / 2 - 14, "HPA", OK)
alabel((MX + MW + RX) / 2, BY2 + BH / 2 - 14, "예외 시", WARN)

# Legend
d.legend(
    472,
    [
        ("하드웨어 MMU", ACC),
        ("Write-Protect · Exit", BAD),
        ("VMM 동기화 · 예외", WARN),
        ("Exit 없는 직접 경로", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "01-02.shadow-vs-ept.svg"))
print("wrote:", out)
