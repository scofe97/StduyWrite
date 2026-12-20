#!/usr/bin/env python3
# 타입 스펙: type-architecture-delta
"""03-01. QEMU 범용 VMM에서 미니멀 VMM(microVM)으로의 경계 축소 대조."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """한글 12px 목표 비율(kr-ratio)을 만족하는 lead·legend 오버라이드."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 40 + len(lab) * 14


W, H = 920, 540
d = D12(
    W,
    H,
    "VIRTUALIZATION · 03-01 · ARCHITECTURE DELTA",
    "QEMU 범용 VMM에서 미니멀 VMM으로의 경계 축소",
    "커널 KVM(/dev/kvm)과 게스트 리눅스는 유지하고, 아래 유저공간 VMM에서 레거시 40여 종 장치와 넓은 호스트 syscall 표면을 걷어낸 전후 경계 비교.",
    "게스트와 VMM은 /dev/kvm을 사이에 두고 주고받으며, 유저공간 VMM의 레거시 장치·코드·syscall만 축소합니다.",
)

# Three-panel geometry (Before · Changes · After), all multiples of 4, zero transform
OY = 96
PH = 376
PW = 284
OX_B = 16
OX_L = 316
OX_A = 616


def panel(ox, tag, subtitle, c):
    d.box(ox, OY, PW, PH, PAPER, RULE, 1.0, r=8)
    d.tone(ox + 12, OY + 12, PW - 24, 28, c, r=4, op="18", sw=1.0)
    d.t(ox + 24, OY + 31, tag, 12, c, MONO, "start", 600)
    d.t(
        ox + PW - 20,
        OY + 31,
        subtitle,
        13,
        MUTED,
        KR if any("가" <= ch <= "힣" for ch in subtitle) else MONO,
        "end",
        400,
    )


panel(OX_B, "BEFORE", "QEMU", BAD)
panel(OX_L, "CHANGES", "축소 요약", WARN)
panel(OX_A, "AFTER", "microVM", OK)

# Shared local vertical coordinates inside Before and After panels (stable mental map)
Y_GUEST = OY + 52   # 148, h=48 -> 196
H_GUEST = 48
Y_KVM = OY + 132    # 228, h=44 -> 272
H_KVM = 44
Y_VMM = OY + 208    # 304, h=104 -> 408
H_VMM = 104
Y_FOOT = OY + 320   # 416, h=44 -> 460
H_FOOT = 44

FULL_X = 16
FULL_W = 252

# --- Connectors FIRST (z-order rule, strictly orthogonal) ---
# Bidirectional execution path: Guest Linux <-> /dev/kvm <-> Userspace VMM
for ox, vmm_col, vmm_mk in ((OX_B, WARN, "warn"), (OX_A, ACC, "acc")):
    cx = ox + FULL_X + FULL_W // 2
    lx = cx - 36
    rx = cx + 36
    # Guest <-> /dev/kvm
    d.arrow([(lx, Y_GUEST + H_GUEST), (lx, Y_KVM - 2)], c=INFO, m="info", sw=1.4)
    d.arrow([(rx, Y_KVM), (rx, Y_GUEST + H_GUEST + 2)], c=INFO, m="info", sw=1.4)
    d.t(lx - 8, Y_GUEST + H_GUEST + 20, "VM Exit", 11, MUTED, MONO, "end")
    d.t(rx + 8, Y_GUEST + H_GUEST + 20, "VM Entry", 11, MUTED, MONO, "start")
    # /dev/kvm <-> VMM
    d.arrow([(lx, Y_KVM + H_KVM), (lx, Y_VMM - 2)], c=vmm_col, m=vmm_mk, sw=1.4)
    d.arrow([(rx, Y_VMM), (rx, Y_KVM + H_KVM + 2)], c=vmm_col, m=vmm_mk, sw=1.4)
    d.t(lx - 8, Y_KVM + H_KVM + 20, "I/O Exit", 11, MUTED, MONO, "end")
    d.t(rx + 8, Y_KVM + H_KVM + 20, "KVM_RUN", 11, MUTED, MONO, "start")

# --- BEFORE components ---
bcx = OX_B + FULL_X + FULL_W // 2
d.tone(OX_B + FULL_X, Y_GUEST, FULL_W, H_GUEST, INFO, r=6, op="10", sw=1.0)
d.t(bcx, Y_GUEST + 20, "Guest Linux", 13, INK, MONO, "middle", 600)
d.t(bcx, Y_GUEST + 39, "BIOS · PCI 열거", 12, MUTED, KR)

d.tone(OX_B + FULL_X, Y_KVM, FULL_W, H_KVM, INFO, r=6, op="10", sw=1.0)
d.t(bcx, Y_KVM + 19, "/dev/kvm", 13, INK, MONO, "middle", 600)
d.t(bcx, Y_KVM + 36, "커널 KVM", 12, MUTED, KR)

# QEMU outer box with legacy devices nested INSIDE (completely contained -> zero overlap error)
d.tone(OX_B + FULL_X, Y_VMM, FULL_W, H_VMM, WARN, r=6, op="10", sw=1.2)
d.t(bcx, Y_VMM + 19, "Δ QEMU (NSDI '20)", 12, WARN, MONO, "middle", 600)
d.t(bcx, Y_VMM + 37, "140만 LOC · 270 syscall", 12, INK, KR)
d.o.append(
    f'<rect x="{OX_B + FULL_X + 12}" y="{Y_VMM + 48}" width="{FULL_W - 24}" height="46" rx="5" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.2" stroke-dasharray="4 3"/>'
)
d.t(bcx, Y_VMM + 67, "− 레거시 40+ 장치", 12, BAD, KR, "middle", 600)
d.t(bcx, Y_VMM + 85, "BIOS, USB, VGA", 11, MUTED, MONO)

d.tone(OX_B + FULL_X, Y_FOOT, FULL_W, H_FOOT, BAD, r=4, op="12", sw=0.9)
d.t(bcx, Y_FOOT + 18, "NSDI '20: VMM ~131 MB", 12, BAD, KR, "middle", 600)
d.t(bcx, Y_FOOT + 36, "qboot 부팅도 FC ~2배", 12, MUTED, KR)

# --- CENTER LEDGER (5 entries, h=52, stride=60, all multiples of 4) ---
ledger = [
    ("REMOVED", "레거시 40+ 제거", "BIOS, USB, VGA", BAD),
    ("CHANGED", "VMM 96% 축소", "140만→5만 LOC (초기)", WARN),
    ("CHANGED", "syscall 표면 축소", "270→24(초기), v1.19 60종", WARN),
    ("ADDED", "직접 커널 부트", "BIOS 생략, vmlinux 적재", OK),
    ("ADDED", "jailer 사전 격리", "pivot_root·uid 강등 후 exec", OK),
]
for i, (tag, head, sub, col) in enumerate(ledger):
    ly = OY + 52 + i * 60
    d.tone(OX_L + 12, ly, PW - 24, 52, col, r=6, op="0D", sw=1.0)
    d.tone(OX_L + 20, ly + 8, 66, 18, col, r=3, op="22", sw=0.9)
    d.t(OX_L + 53, ly + 21, tag, 10, col, MONO, "middle", 600)
    h_kr = any("가" <= ch <= "힣" for ch in head)
    d.t(OX_L + 94, ly + 22, head, 13 if h_kr else 12, INK, KR if h_kr else MONO, "start", 600)
    s_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(OX_L + 20, ly + 43, sub, 12 if s_kr else 11, MUTED, KR if s_kr else MONO, "start")

# --- AFTER components (exact same y coordinates as Before) ---
acx = OX_A + FULL_X + FULL_W // 2
d.tone(OX_A + FULL_X, Y_GUEST, FULL_W, H_GUEST, INFO, r=6, op="10", sw=1.0)
d.t(acx, Y_GUEST + 20, "Guest Linux", 13, INK, MONO, "middle", 600)
d.t(acx, Y_GUEST + 39, "직접 커널 부트", 12, MUTED, KR)

d.tone(OX_A + FULL_X, Y_KVM, FULL_W, H_KVM, INFO, r=6, op="10", sw=1.0)
d.t(acx, Y_KVM + 19, "/dev/kvm", 13, INK, MONO, "middle", 600)
d.t(acx, Y_KVM + 36, "커널 KVM", 12, MUTED, KR)

# Outer + jailer isolation boundary wrapping the single focal Δ 미니멀 VMM box
d.o.append(
    f'<rect x="{OX_A + FULL_X}" y="{Y_VMM}" width="{FULL_W}" height="{H_VMM}" rx="6" '
    f'fill="{OK}0C" stroke="{OK}" stroke-width="1.2" stroke-dasharray="5 3"/>'
)
d.t(acx, Y_VMM + 18, "+ jailer 격리 (사전 exec)", 12, OK, KR, "middle", 600)
d.tone(OX_A + FULL_X + 12, Y_VMM + 28, FULL_W - 24, 68, ACC, r=5, op="16", sw=1.4)
d.t(acx, Y_VMM + 47, "Δ 미니멀 VMM (Rust)", 13, ACC, KR, "middle", 600)
d.t(acx, Y_VMM + 67, "초기 5만 LOC · 24 syscall", 12, INK, KR)
d.t(acx, Y_VMM + 86, "Unix REST API, seccomp", 11, MUTED, MONO)

d.tone(OX_A + FULL_X, Y_FOOT, FULL_W, H_FOOT, OK, r=4, op="12", sw=0.9)
d.t(acx, Y_FOOT + 18, "NSDI '20: VMM ~3 MB", 12, OK, KR, "middle", 600)
d.t(acx, Y_FOOT + 36, "v1.19.0: ≤125ms, ≤5MiB", 11, MUTED, MONO)

d.legend(
    492,
    [
        ("유지 계층", INFO),
        ("제거 (−)", BAD),
        ("축소·변경 (Δ)", WARN),
        ("추가 (+)", OK),
        ("핵심 VMM", ACC),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-01.qemu-vs-microvm-boundary.svg"))
print("wrote:", out)
