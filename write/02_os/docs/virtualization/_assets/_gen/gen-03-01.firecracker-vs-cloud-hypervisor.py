#!/usr/bin/env python3
# 타입 스펙: type-dp-security-matrix
"""03-01. Firecracker(v1.19.0)와 Cloud Hypervisor(v55.0)의 핵심 축 지원·절충 비교 행렬."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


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
            x += 36 + len(lab) * 14


# Parametric matrix layout (all multiples of 4)
LEFT_PAD = 16
RIGHT_PAD = 24
COMP_COL_W = 200
COMP_ROLE_GAP = 16
ROLE_COL_W = 312
ROLE_COL_GAP = 16

HEADER_Y = 96
HEADER_H = 52
ROW_H = 48
ROW_STRIDE = 52
ROW0_Y = HEADER_Y + HEADER_H + 16  # 164

roles = [
    ("Firecracker", "v1.19.0"),
    ("Cloud Hypervisor", "v55.0"),
]

components = [
    "최소 표면 · 기동",
    "장치 버스",
    "VFIO 패스스루",
    "핫플러그",
    "virtio-fs",
    "스냅샷 · 이주",
    "보안 경계",
    "주 사용처",
]

# Matrix cells: (text, level_color_or_None_neutral, focal, sub)
cells = [
    [
        ("≤125ms, ≤5MiB", OK, False, "최소 장치 · 고밀도"),
        ("범용 IaaS 확장", INFO, False, "ACPI, UEFI, Windows"),
    ],
    [
        ("virtio-mmio (PCI 선택)", INFO, False, None),
        ("virtio-pci 전용", INFO, False, "다중 PCI 세그먼트"),
    ],
    [
        ("개발자 프리뷰", WARN, False, "레거시 VFIO만"),
        ("정식 · iommufd", OK, False, None),
    ],
    [
        ("메모리만 정식", WARN, False, "PCI 프리뷰 · vCPU 없음"),
        ("vCPU(x86)·메모리·PCI", OK, False, None),
    ],
    [
        ("의도적 미지원", BAD, False, "vhost-user-blk만"),
        ("지원 (virtiofsd)", OK, False, None),
    ],
    [
        ("CoW·Uffd 복원", INFO, False, "라이브 이주 없음"),
        ("스냅샷 · 라이브 이주", OK, False, None),
    ],
    [
        ("jailer + seccomp", ACC, True, "단독 멀티테넌트"),
        ("seccomp + Landlock", INFO, False, "ns·cgroup 외부 위임"),
    ],
    [
        ("Lambda, Fargate", None, False, None),
        ("범용 VM · Kata", None, False, None),
    ],
]

N_ROLES = len(roles)
N_COMP = len(components)

W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_COL_GAP + RIGHT_PAD  # 896
ROWS_BOTTOM = ROW0_Y + (N_COMP - 1) * ROW_STRIDE + ROW_H  # 576
LEGEND_Y = ROWS_BOTTOM + 20  # 596
H = LEGEND_Y + 48  # 644

d = D12(
    W,
    H,
    "VIRTUALIZATION · 03-01 · MATRIX",
    "Firecracker와 Cloud Hypervisor 핵심 축 비교",
    "Firecracker v1.19.0과 Cloud Hypervisor v55.0의 최소 표면·기동, 장치 버스, VFIO 패스스루, 핫플러그, virtio-fs, 스냅샷·이주, 보안 경계, 주 사용처 절충 비교 행렬.",
    "두 VMM은 같은 rust-vmm 기반이지만 최소 격리(Firecracker)와 범용 확장(Cloud Hypervisor)으로 갈립니다.",
)


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


# Header row
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 31, "비교 축", 13, INK, KR, "middle", 600)

for j, (name, code) in enumerate(roles):
    rx = role_x(j)
    cx = rx + ROLE_COL_W // 2
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, "#1F2937", RULE, 1.0, r=6)
    d.t(cx, HEADER_Y + 22, name, 13, INK, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 40, code, 11, MUTED, MONO)

# Data rows (zero connectors — value-driven matrix)
for k, comp_name in enumerate(components):
    ry = ROW0_Y + k * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, 0.8, r=4)
    d.t(
        LEFT_PAD + 14,
        ry + 29,
        comp_name,
        13,
        INK,
        KR if has_kr(comp_name) else MONO,
        "start",
        600,
    )

    for j in range(N_ROLES):
        rx = role_x(j)
        cx = rx + ROLE_COL_W // 2
        val, col, focal, sub = cells[k][j]
        if focal:
            d.tone(rx, ry, ROLE_COL_W, ROW_H, ACC, r=4, op="16", sw=1.4)
            d.t(cx, ry + 20, val, 13, ACC, MONO if not has_kr(val) else KR, "middle", 600)
            if sub:
                d.t(cx, ry + 39, sub, 12, INK, KR if has_kr(sub) else MONO, "middle", 400)
        elif col is None:
            d.box(rx, ry, ROLE_COL_W, ROW_H, PAPER2, RULE, 0.8, r=4)
            fam = KR if has_kr(val) else MONO
            d.t(cx, ry + 29, val, 13, INK, fam, "middle", 400)
        else:
            op = "12" if col in (OK, WARN, BAD) else "0C"
            sw = 1.0 if col in (OK, WARN, BAD) else 0.8
            d.tone(rx, ry, ROLE_COL_W, ROW_H, col, r=4, op=op, sw=sw)
            fam = KR if has_kr(val) else MONO
            weight = 600 if col in (OK, BAD) else 400
            txt_col = col if col in (OK, WARN, BAD) else INK
            if sub:
                d.t(cx, ry + 20, val, 13, txt_col, fam, "middle", weight)
                sfam = KR if has_kr(sub) else MONO
                d.t(cx, ry + 39, sub, 12 if has_kr(sub) else 11, MUTED, sfam, "middle", 400)
            else:
                d.t(cx, ry + 29, val, 13, txt_col, fam, "middle", weight)

d.legend(
    LEGEND_Y,
    [
        ("정식 지원 · 강점", OK),
        ("제한 · 프리뷰", WARN),
        ("의도적 미지원", BAD),
        ("특화 설계", INFO),
        ("다층 격리 핵심", ACC),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-01.firecracker-vs-cloud-hypervisor.svg"))
print("wrote:", out)
