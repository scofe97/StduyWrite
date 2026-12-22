#!/usr/bin/env python3
# 타입 스펙: type-layers
# macOS 저수준 Hypervisor.framework(HVF)와 고수준 Virtualization.framework(VF) 2갈래 계층 대비
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 544
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-03 · LAYER STACK",
    "macOS 가상화 두 층 — HVF vs VF",
    "macOS XNU 커널과 Apple Silicon EL2·VT-x 위에서 저수준 Hypervisor.framework(vCPU·메모리 직접 제어, macOS 15.0+ Apple Silicon GICv3 포함)와 고수준 Virtualization.framework(VZLinuxBootLoader·virtio-fs·Rosetta 내장)가 나란히 갈라지는 5계층 구조를 대비한다.",
    "저수준 HVF는 vCPU·메모리 중심 API라 VMM 구현이 필요하고, 고수준 VF는 부트로더·virtio·Rosetta까지 기본 제공합니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 좌표 공식 (전부 4의 배수)
IDX_X = 16
IDX_W = 88
COL_X0 = 116
COL_W = 332
COL_GAP = 24
COL_X1 = COL_X0 + COL_W + COL_GAP  # 472 -> 끝 804
FULL_W = COL_W * 2 + COL_GAP       # 688 -> 끝 804

ROW_Y0 = 124
ROW_H = 56
ROW_GAP = 20
ROW_STRIDE = ROW_H + ROW_GAP       # 76 -> L4:124, L3:200, L2:276, L1:352, L0:428 (바닥 484)

# 상단 방향 표시 및 열 제목 (y=108)
d.t(IDX_X + IDX_W // 2, 108, "실행 기반 ↓", 13, MUTED, KR, "middle", 600)
d.t(COL_X0 + COL_W // 2, 108, "저수준 · HVF", 14, WARN, KR, "middle", 600)
d.t(COL_X1 + COL_W // 2, 108, "고수준 · VF", 14, ACC, KR, "middle", 600)

# 왼쪽 층 인덱스 태그 (L4 -> L0)
layers = [
    ("L4", "앱"),
    ("L3", "게스트"),
    ("L2", "VMM"),
    ("L1", "API"),
    ("L0", "기반"),
]
for ri, (tag, sub) in enumerate(layers):
    y = ROW_Y0 + ri * ROW_STRIDE
    d.box(IDX_X, y, IDX_W, ROW_H, PAPER2, RULE, 0.9, r=6)
    d.t(IDX_X + IDX_W // 2, y + 24, tag, 13, INK, MONO, "middle", 600)
    d.t(IDX_X + IDX_W // 2, y + 44, sub, 13, MUTED, KR, "middle", 400)

# 세로 연결 화살표 (z-order: 상자보다 먼저 그림)
cx0 = COL_X0 + COL_W // 2  # 282
cx1 = COL_X1 + COL_W // 2  # 638
left_arrows = [(INFO, "info"), (WARN, "warn"), (WARN, "warn"), (WARN, "warn")]
right_arrows = [(INFO, "info"), (OK, "ok"), (ACC, "acc"), (ACC, "acc")]

for ri in range(4):
    y_from = ROW_Y0 + ri * ROW_STRIDE + ROW_H
    y_to = ROW_Y0 + (ri + 1) * ROW_STRIDE - 2
    c0, m0 = left_arrows[ri]
    c1, m1 = right_arrows[ri]
    d.arrow([(cx0, y_from), (cx0, y_to)], c=c0, m=m0, sw=1.4)
    d.arrow([(cx1, y_from), (cx1, y_to)], c=c1, m=m1, sw=1.5)

# 우열 VF 기본 제공 범위 측면 괄호 (L1 Virtualization.framework 영역만: y=352..408)
BR_X = COL_X1 + COL_W + 12               # 816
BR_Y0 = ROW_Y0 + 3 * ROW_STRIDE          # 352 (L1 상단)
BR_Y1 = ROW_Y0 + 3 * ROW_STRIDE + ROW_H  # 408 (L1 하단)
BR_MID = (BR_Y0 + BR_Y1) // 2            # 380
d.path(f"M {BR_X},{BR_Y0 + 4} H {BR_X + 8} V {BR_Y1 - 4} H {BR_X}", ACC, 1.4)
d.t(BR_X + 16, BR_MID - 16, "VF 내장 범위", 13, ACC, KR, "start", 600)
d.t(BR_X + 16, BR_MID + 4, "부트 · virtio", 13, MUTED, KR, "start", 400)
d.t(BR_X + 16, BR_MID + 24, "Rosetta 연동", 13, MUTED, KR, "start", 400)

# 좌열(HVF) 및 우열(VF) L4~L1 셀
cells = [
    # (col_x, row, title, sub, color, focal)
    (COL_X0, 0, "컨테이너 · 리눅스 앱", "namespace, cgroup", INFO, False),
    (COL_X0, 1, "리눅스 커널 · Sentry", "QEMU(커널) · gvx(유저 공간 시스콜)", INFO, False),
    (COL_X0, 2, "직접 구현 VMM", "QEMU(hvf), gvx", WARN, False),
    (COL_X0, 3, "Hypervisor.framework", "hv_vcpu_run · 메모리 · GIC(15+)", WARN, False),
    (COL_X1, 0, "리눅스 컨테이너", "namespace, cgroup", INFO, False),
    (COL_X1, 1, "경량 리눅스 VM", "게스트 리눅스 커널", INFO, False),
    (COL_X1, 2, "컨테이너 런타임", "Docker, OrbStack, Lima", OK, False),
    (COL_X1, 3, "Virtualization.framework", "VZLinuxBootLoader, virtio-fs, Rosetta", ACC, True),
]

for x, ri, title, sub, tc, focal in cells:
    y = ROW_Y0 + ri * ROW_STRIDE
    cx = x + COL_W // 2
    if focal:
        d.tone(x, y, COL_W, ROW_H, ACC, r=6, op="12", sw=1.4)
    else:
        d.tone(x, y, COL_W, ROW_H, tc, r=6, op="0E", sw=1.0)
    t_sz = 13 if fam_of(title) == MONO else 14
    s_sz = 12 if fam_of(sub) == MONO else 13
    d.t(cx, y + 24, title, t_sz, ACC if focal else INK, fam_of(title), "middle", 600)
    d.t(cx, y + 44, sub, s_sz, tc if focal else MUTED, fam_of(sub), "middle", 600 if focal else 400)

# L0 공통 기반층 (풀폭)
y0 = ROW_Y0 + 4 * ROW_STRIDE  # 428
d.box(COL_X0, y0, FULL_W, ROW_H, PAPER2, RULE, 1.0, r=6)
d.t(COL_X0 + FULL_W // 2, y0 + 24, "macOS XNU 커널 · CPU", 14, INK, KR, "middle", 600)
d.t(COL_X0 + FULL_W // 2, y0 + 44, "Apple Silicon EL2, Intel VT-x", 12, MUTED, MONO, "middle", 400)

# 범례 (y=500, 바닥 여백 20px >= 16px)
d.legend(
    500,
    [
        ("게스트·컨테이너", INFO),
        ("저수준 HVF·직접 VMM", WARN),
        ("표준 런타임", OK),
        ("고수준 VF (핵심)", ACC),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-03.macos-hvf-vs-vf-layers.svg"))
print("wrote:", out)
