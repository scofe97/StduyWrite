#!/usr/bin/env python3
# 타입 스펙: type-layers
"""03-01. QEMU와 Firecracker·Cloud Hypervisor의 계층·공격 표면·격리 경계 대조."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, BAD, INFO, KR, MONO


class D12(D):
    """한글 12px 목표 비율(kr-ratio)을 만족하는 lead·legend 오버라이드."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 56 + w_est


W, H = 920, 548
d = D12(
    W,
    H,
    "VIRTUALIZATION · 03-01 · LAYERS",
    "QEMU와 미니멀 VMM의 계층·격리 경계",
    "Guest Linux와 호스트 커널 KVM(/dev/kvm)을 공유하는 세 VMM(QEMU, Firecracker, Cloud Hypervisor)의 부트 경로, 공격 표면 크기, 프로세스 격리 경계를 3층 스택으로 대조한다.",
    "게스트와 커널 KVM(/dev/kvm)은 공유하고, 유저공간 VMM의 공격 표면과 격리 경계만 갈립니다.",
)

# Shared layer stack geometry (all multiples of 4, symmetric 20px margins)
X0 = 20
SW = 880
COL_W = 272
COL_XS = (36, 324, 612)
COL_CX = tuple(x + COL_W // 2 for x in COL_XS)  # (172, 460, 748)

# --- Layer 1: Guest Linux (shared neutral band + 3 aligned boot paths) ---
Y_L1, H_L1 = 96, 80
d.box(X0, Y_L1, SW, H_L1, PAPER2, RULE, 1.0, r=8)
d.t(36, Y_L1 + 24, "L1 · Guest Linux", 14, INK, KR, "start", 600)
d.t(884, Y_L1 + 24, "부트 경로 차이", 12, MUTED, KR, "end")
d.line(36, Y_L1 + 36, 884, Y_L1 + 36, RULE, 0.8)
d.line(316, Y_L1 + 44, 316, Y_L1 + 72, RULE, 0.8)
d.line(604, Y_L1 + 44, 604, Y_L1 + 72, RULE, 0.8)

for cx, boot in zip(COL_CX, ("BIOS·PCI 열거", "직접 커널 부트", "직접·PVH·UEFI")):
    d.t(cx, Y_L1 + 63, boot, 13, INK, KR, "middle", 500)

# --- Layer 2: /dev/kvm shared kernel boundary (neutral full-width bar) ---
Y_L2, H_L2 = 188, 52
d.box(X0, Y_L2, SW, H_L2, PAPER2, f"{MUTED}66", 1.2, r=8)
d.t(36, Y_L2 + 31, "L2 · /dev/kvm · 호스트 커널 KVM", 14, INK, KR, "start", 600)
d.t(884, Y_L2 + 31, "세 VMM 공통 경계", 12, MUTED, KR, "end")

# --- Layer 3: Userspace VMM attack surface & process isolation (3 columns) ---
Y_L3, H_L3 = 252, 236
d.box(X0, Y_L3, SW, H_L3, PAPER, RULE, 1.0, r=8)
d.t(36, Y_L3 + 24, "L3 · 호스트 유저공간 VMM", 14, INK, KR, "start", 600)

Y_COL, H_COL = 292, 180

# Column 0: QEMU (BAD, monolithic full-height surface)
qx, qcx = COL_XS[0], COL_CX[0]
d.tone(qx, Y_COL, COL_W, H_COL, BAD, r=8, op="12", sw=1.3)
d.t(qcx, Y_COL + 36, "QEMU", 15, BAD, MONO, "middle", 600)
d.t(qcx, Y_COL + 56, "범용 C VMM (NSDI '20)", 12, MUTED, KR)
d.o.append(
    f'<rect x="{qx + 12}" y="{Y_COL + 76}" width="{COL_W - 24}" height="88" rx="6" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.0" stroke-dasharray="4 3"/>'
)
d.t(qcx, Y_COL + 110, "레거시 40+ 장치 · 140만+ LOC", 12, BAD, KR, "middle", 600)
d.t(qcx, Y_COL + 136, "최대 270 syscall · ~131 MB", 12, INK, KR)

# Column 1: Firecracker (ACC focal core + dashed outer jailer cage)
fx, fcx = COL_XS[1], COL_CX[1]
d.o.append(
    f'<rect x="{fx}" y="{Y_COL}" width="{COL_W}" height="{H_COL}" rx="8" '
    f'fill="{ACC}08" stroke="{ACC}" stroke-width="1.2" stroke-dasharray="5 3"/>'
)
d.t(fcx, Y_COL + 22, "jailer 내장 격리 (pivot_root·cgroup)", 12, ACC, KR, "middle", 600)
d.tone(fx + 12, Y_COL + 34, COL_W - 24, 108, ACC, r=6, op="18", sw=1.6)
d.t(fcx, Y_COL + 58, "Firecracker", 15, ACC, MONO, "middle", 600)
d.t(fcx, Y_COL + 78, "Rust 최소 VMM · virtio-mmio", 12, MUTED, KR)
d.t(fcx, Y_COL + 102, "~5만 LOC · 24→60 syscall", 12, INK, KR)
d.t(fcx, Y_COL + 124, "VMM ~3 MB · 명세 ≤5 MiB", 12, INK, KR)
d.t(fcx, Y_COL + 164, "스레드별 seccomp · uid 강등", 12, ACC, KR, "middle", 600)

# Column 2: Cloud Hypervisor (INFO core + dashed outer external ns·cgroup frame)
cx2, ccx = COL_XS[2], COL_CX[2]
d.o.append(
    f'<rect x="{cx2}" y="{Y_COL}" width="{COL_W}" height="{H_COL}" rx="8" '
    f'fill="{INFO}08" stroke="{INFO}" stroke-width="1.2" stroke-dasharray="5 3"/>'
)
d.t(ccx, Y_COL + 22, "외부 ns·cgroup 격리", 12, INFO, KR, "middle", 600)
d.tone(cx2 + 12, Y_COL + 34, COL_W - 24, 108, INFO, r=6, op="14", sw=1.2)
d.t(ccx, Y_COL + 58, "Cloud Hypervisor", 15, INFO, MONO, "middle", 600)
d.t(ccx, Y_COL + 78, "Rust 범용 VMM · rust-vmm", 12, MUTED, KR)
d.t(ccx, Y_COL + 102, "virtio-pci, virtio-fs, VFIO", 11, INK, MONO)
d.t(ccx, Y_COL + 124, "VMM ~13 MB (NSDI '20)", 11, INK, MONO)
d.t(ccx, Y_COL + 164, "스레드별 seccomp · Landlock", 12, INFO, KR, "middle", 600)

d.legend(
    504,
    [
        ("QEMU · 넓은 공격 표면", BAD),
        ("Firecracker · 최소 격리 (핵심)", ACC),
        ("Cloud Hypervisor · 범용 확장", INFO),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-01.qemu-vs-microvm-boundary.svg"))
print("wrote:", out)
