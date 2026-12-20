#!/usr/bin/env python3
# 타입 스펙: type-layers
# Bare-metal(Type 1)·Hosted(Type 2)·Linux KVM(커널 내장) 3열 스택과 게스트 I/O 경로 대비
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 620
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · LAYER STACK",
    "하이퍼바이저 유형별 계층 배치와 I/O 경로",
    "Bare-metal(Type 1), Hosted(Type 2), Linux KVM 3열 스택에서 ESXi VMkernel 내장 드라이버, Hosted의 호스트 OS 추가 계층(이중화), KVM 리눅스 커널 통합과 유저공간 QEMU 협업을 대비한다.",
    "Hosted만 호스트 OS 층이 하나 더 쌓입니다. ESXi는 VMkernel에 드라이버를 내장하고, KVM은 리눅스 커널 드라이버를 재사용합니다.",
)

# 좌표 공식 (4의 배수)
IDX_X = 16
IDX_W = 88
COL_X0 = 120
COL_W = 256
COL_GAP = 24
COL_STRIDE = COL_W + COL_GAP  # 280 -> 끝 120 + 2*280 + 256 = 936
HW_Y = 456
HW_H = 52


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 왼쪽 축 안내 (스택 높이 = I/O 경유 깊이)
idx_cx = IDX_X + IDX_W // 2
d.t(idx_cx, 112, "I/O 요청 ↓", 13, MUTED, KR, "middle", 600)
d.box(IDX_X, 132, IDX_W, 56, PAPER2, RULE, 0.9, r=6)
d.t(idx_cx, 156, "높을수록", 13, INK, KR, "middle", 600)
d.t(idx_cx, 176, "경유 증가", 13, MUTED, KR, "middle", 400)
d.line(idx_cx, 196, idx_cx, 446, MUTED, 1.4, dash="4 3")
d.box(IDX_X, HW_Y, IDX_W, HW_H, PAPER2, RULE, 0.9, r=6)
d.t(idx_cx, HW_Y + 22, "L0", 13, INK, MONO, "middle", 600)
d.t(idx_cx, HW_Y + 42, "하드웨어", 13, MUTED, KR, "middle", 400)

# 열 제목
col_titles = [
    ("Type 1 · 자체 드라이버형", OK),
    ("Hosted (Type 2)", BAD),
    ("Linux KVM (커널 내장)", ACC),
]
for ci, (title, tc) in enumerate(col_titles):
    cx = COL_X0 + ci * COL_STRIDE + COL_W // 2
    d.t(cx, 112, title, 14, tc, KR, "middle", 600)

# ---------- Col 0: Type 1 · 자체 드라이버형 (VMware ESXi) — 4단(호스트 OS 없음) ----------
c0x = COL_X0
c0c = c0x + COL_W // 2
d.t(c0c, 160, "호스트 OS 없음 · 단일 커널", 13, OK, KR, "middle", 600)

# 화살표 먼저
d.arrow([(c0c, 236), (c0c, 254)], c=MUTED, m="ar", sw=1.5)
d.arrow([(c0c, 304), (c0c, 326)], c=OK, m="ok", sw=1.5)
d.arrow([(c0c, 424), (c0c, HW_Y - 2)], c=OK, m="ok", sw=1.5)

# 게스트 앱 · 게스트 OS
d.tone(c0x, 188, COL_W, 48, INFO, r=6, op="10", sw=1.0)
d.t(c0c, 208, "게스트 앱", 14, INK, KR, "middle", 600)
d.t(c0c, 228, "VM별 격리 실행", 13, MUTED, KR, "middle", 400)

d.tone(c0x, 256, COL_W, 48, INFO, r=6, op="10", sw=1.0)
d.t(c0c, 276, "게스트 OS", 14, INK, KR, "middle", 600)
d.t(c0c, 296, "독립 OS 커널", 13, MUTED, KR, "middle", 400)

# VMkernel 통합 커널 블록 (드라이버 내장)
d.tone(c0x, 328, COL_W, 96, OK, r=6, op="10", sw=1.2)
d.t(c0c, 350, "ESXi · VMkernel", 14, INK, KR, "middle", 600)
d.t(c0c, 368, "하이퍼바이저 자체 커널 (VMM)", 13, OK, KR, "middle", 400)
d.tone(c0x + 12, 378, COL_W - 24, 36, WARN, r=4, op="12", sw=1.0)
d.t(c0c, 401, "전용·인증 드라이버 내장 · HCL", 13, WARN, KR, "middle", 500)

# 물리 하드웨어
d.box(c0x, HW_Y, COL_W, HW_H, PAPER2, RULE, 0.9, r=6)
d.t(c0c, HW_Y + 22, "물리 하드웨어", 14, INK, KR, "middle", 600)
d.t(c0c, HW_Y + 42, "CPU · 메모리 · NIC 직접 접근", 13, MUTED, KR, "middle", 400)

# ---------- Col 1: Hosted (Type 2) — 5단(호스트 OS 추가 경유) ----------
c1x = COL_X0 + COL_STRIDE
c1c = c1x + COL_W // 2

d.arrow([(c1c, 180), (c1c, 198)], c=MUTED, m="ar", sw=1.5)
d.arrow([(c1c, 248), (c1c, 270)], c=BAD, m="bad", sw=1.5)
d.arrow([(c1c, 328), (c1c, 354)], c=BAD, m="bad", sw=1.5, dash="4 3")
d.arrow([(c1c, 424), (c1c, HW_Y - 2)], c=BAD, m="bad", sw=1.5, dash="4 3")

d.tone(c1x, 132, COL_W, 48, INFO, r=6, op="10", sw=1.0)
d.t(c1c, 152, "게스트 앱", 14, INK, KR, "middle", 600)
d.t(c1c, 172, "VM별 격리 실행", 13, MUTED, KR, "middle", 400)

d.tone(c1x, 200, COL_W, 48, INFO, r=6, op="10", sw=1.0)
d.t(c1c, 220, "게스트 OS", 14, INK, KR, "middle", 600)
d.t(c1c, 240, "독립 OS 커널", 13, MUTED, KR, "middle", 400)

d.tone(c1x, 272, COL_W, 56, BAD, r=6, op="0D", sw=1.0)
d.t(c1c, 294, "Hosted 하이퍼바이저", 14, INK, KR, "middle", 600)
d.t(c1c, 316, "VirtualBox · Workstation", 12, BAD, MONO, "middle", 400)

d.tone(c1x, 356, COL_W, 68, BAD, r=6, op="14", sw=1.2)
d.t(c1c, 380, "호스트 OS · 드라이버", 14, INK, KR, "middle", 600)
d.t(c1c, 404, "범용 OS 추가 경유 · 계층 이중화", 13, BAD, KR, "middle", 500)

d.box(c1x, HW_Y, COL_W, HW_H, PAPER2, RULE, 0.9, r=6)
d.t(c1c, HW_Y + 22, "물리 하드웨어", 14, INK, KR, "middle", 600)
d.t(c1c, HW_Y + 42, "CPU 가속 + OS 경유 스케줄링·I/O", 13, MUTED, KR, "middle", 400)

# ---------- Col 2: Linux KVM — 4단(Linux 커널 통합 + 유저공간 QEMU 협업) ----------
c2x = COL_X0 + 2 * COL_STRIDE
c2c = c2x + COL_W // 2
d.t(c2c, 160, "커널 통합 · 유저공간 QEMU 협업", 13, ACC, KR, "middle", 600)

# 왼쪽 VM 폭 152, 오른쪽 QEMU 폭 92 (간격 12)
VM_W = 152
Q_X = c2x + VM_W + 12
Q_W = COL_W - VM_W - 12  # 92
vm_c = c2x + VM_W // 2
q_c = Q_X + Q_W // 2

d.arrow([(vm_c, 236), (vm_c, 254)], c=MUTED, m="ar", sw=1.5)
d.arrow([(vm_c, 304), (vm_c, 326)], c=ACC, m="acc", sw=1.5)
d.arrow([(q_c, 304), (q_c, 326)], c=MUTED, m="ar", sw=1.4, dash="4 3")
d.arrow([(c2c, 424), (c2c, HW_Y - 2)], c=OK, m="ok", sw=1.5)

d.tone(c2x, 188, VM_W, 48, INFO, r=6, op="10", sw=1.0)
d.t(vm_c, 208, "게스트 앱", 14, INK, KR, "middle", 600)
d.t(vm_c, 228, "VM별 격리", 13, MUTED, KR, "middle", 400)

d.tone(c2x, 256, VM_W, 48, INFO, r=6, op="10", sw=1.0)
d.t(vm_c, 276, "게스트 OS", 14, INK, KR, "middle", 600)
d.t(vm_c, 296, "독립 OS 커널", 13, MUTED, KR, "middle", 400)

# QEMU 협업 블록 (유저공간)
d.box(Q_X, 188, Q_W, 116, PAPER2, MUTED, 1.0, r=6)
d.t(q_c, 212, "QEMU", 13, INK, MONO, "middle", 600)
d.t(q_c, 234, "유저공간", 13, MUTED, KR, "middle", 400)
d.t(q_c, 254, "장치 모델", 13, MUTED, KR, "middle", 400)
d.t(q_c, 276, "/dev/kvm", 11, ACC, MONO, "middle", 500)
d.t(q_c, 294, "(02-01)", 11, MUTED, MONO, "middle", 400)

# Linux 커널 통합 블록 (focal 1곳)
d.tone(c2x, 328, COL_W, 96, ACC, r=6, op="12", sw=1.4)
d.t(c2c, 350, "Linux 커널 + KVM", 14, ACC, KR, "middle", 600)
d.t(c2c, 368, "kvm.ko · 하드웨어 직접 제어", 13, INK, KR, "middle", 400)
d.tone(c2x + 12, 378, COL_W - 24, 36, OK, r=4, op="12", sw=1.0)
d.t(c2c, 401, "리눅스 커널 드라이버 재사용", 13, OK, KR, "middle", 500)

# 물리 하드웨어
d.box(c2x, HW_Y, COL_W, HW_H, PAPER2, RULE, 0.9, r=6)
d.t(c2c, HW_Y + 22, "물리 하드웨어", 14, INK, KR, "middle", 600)
d.t(c2c, HW_Y + 42, "CPU · 메모리 · NIC 직접 접근", 13, MUTED, KR, "middle", 400)

# Type 1 특권 도메인형 주석 (y=536)
d.t(
    480,
    536,
    "※ Type 1 특권 도메인형: Xen(dom0) · Hyper-V(부모 파티션) — 특권 OS 드라이버로 I/O 중계",
    13,
    MUTED,
    KR,
    "middle",
    400,
)

# 범례 (y=568, 바닥 여백 28px >= 16px)
d.legend(
    568,
    [
        ("게스트 계층", INFO),
        ("직접 제어·재사용", OK),
        ("KVM 커널 통합", ACC),
        ("HCL 제약", WARN),
        ("호스트 OS 경유", BAD),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.hypervisor-types-stack.svg"))
print("wrote:", out)
