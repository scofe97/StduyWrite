#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""02-02 기존 QEMU virtio(A) vs vhost-net 커널(B) vs vhost-user 커널 우회(C) 3경로 비교."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 684
d = D(
    W,
    H,
    "VIRTUALIZATION · 02-02 · ARCHITECTURE",
    "기존 QEMU virtio vs vhost-net vs vhost-user 3경로 비교",
    "게스트 virtio 프론트엔드가 게스트·호스트 경계의 공유 RAM Virtqueue에 요청을 쌓고 보내는 kick에서 세 경로를 대조한다: 경로 A(기존 QEMU virtio: A1 kick → A2 kvm.ko ioeventfd → QEMU virtio 백엔드 BQL → A3 TAP 송신 syscall → A4 TAP·물리 NIC), 경로 B(vhost-net: B1 kick → B2 kvm.ko ioeventfd → B3 커널 vhost-<pid> 스레드·Ring 3 미경유 → B4 TAP·커널 스택·물리 NIC·irqfd 완료), 경로 C(vhost-user: C1 kick 폴링 시 억제 → C2 ioeventfd → C3 전용 코어 PMD·memfd/hugetlbfs 공유 RAM 직접 읽기·쓰기 → C4 vfio-pci/uio 직결 물리 NIC/NVMe). QEMU 제어 평면은 회색 점선(ioctl, AF_UNIX·SCM_RIGHTS)으로 초기화만 맡는다.",
    "같은 공유 RAM Virtqueue에서 QEMU 경유(A), 커널 오프로드(B), 유저공간 PMD 커널 우회(C)가 데이터 경로를 줄입니다.",
)

# 1. 좌→우 실행 계층 구획 (D.zone, 4의 배수 좌표, 마스크 완전 내포)
# 게스트 VM은 프론트엔드만 감싸고, 공유 RAM Virtqueue는 경계 외부에 별도 배치
d.zone(12, 104, 152, 108, "게스트 VM", 12, MUTED)

# 호스트 커널 (Ring 0)
d.zone(264, 104, 260, 444, "호스트 커널 (Ring 0)", 12, MUTED)

# 호스트 유저공간 (Ring 3) — A4·B4 비경유 통로(y=200..364)를 열어 Ring 3 관통 제거
d.zone(616, 104, 200, 96, "유저공간 (Ring 3)", 12, MUTED)
d.zone(616, 368, 200, 180, "유저공간 (Ring 3)", 12, MUTED)

# 우측 물리 HW 열 제목 (D.zone 기준선 y=108 정렬)
d.t(934, 108, "물리 NIC / NVMe", 12, MUTED, KR, "middle", 600)

# 트랙 A / 트랙 B 구분 점선 (호스트 커널 ~ 물리 HW)
d.line(272, 268, 988, 268, RULE, 0.9, "4 4")

# 2. 연결선 (노드 뒤에 배치, 전부 직각 · 무교차)
# virtio 프론트엔드(게스트 VM) → 공유 RAM Virtqueue(경계)
d.arrow([(88, 196), (88, 260)], ACC, "acc", 1.5)
d.t(98, 234, "링 적재", 13, ACC, KR, "start", 600)

# ── 경로 A: 기존 QEMU virtio 백엔드 (WARN) ──
# A1: 공유 Virtqueue → kvm.ko ioeventfd (bus x=184)
d.path(
    "M 164,284 H 176 Q 184,284 184,276 V 160 Q 184,152 192,152 H 274",
    WARN,
    1.5,
    m="warn",
)
d.t(224, 140, "A1 kick", 11, WARN, MONO, "middle", 600)

# A2: kvm.ko ioeventfd → QEMU virtio 백엔드
d.arrow([(508, 152), (628, 152)], WARN, "warn", 1.5)
d.t(568, 140, "A2 ioeventfd", 11, WARN, MONO, "middle", 600)

# A3: QEMU virtio 백엔드 → TAP·커널 스택 (TAP 송신 syscall)
d.path(
    "M 688,184 V 216 Q 688,224 680,224 H 510",
    WARN,
    1.5,
    m="warn",
)
d.t(604, 212, "A3 TAP 송신(syscall)", 13, WARN, KR, "middle", 600)

# A4: TAP·커널 스택 → 물리 NIC (Ring 3 비경유 개방 통로 직행, A3 꺾임 x=688 우측 중앙 배치)
d.arrow([(508, 244), (880, 244)], WARN, "warn", 1.5)
d.t(784, 232, "A4 TAP·물리 NIC", 13, WARN, KR, "middle", 600)

# ── 경로 B: vhost-net 커널 오프로드 (INFO) ──
# B1: 공유 Virtqueue → kvm.ko
d.arrow([(164, 316), (276, 316)], INFO, "info", 1.5)
d.t(220, 304, "B1 kick", 11, INFO, MONO, "middle", 600)

# B2: kvm.ko → B3 vhost-net (ioeventfd, y=268 구분선과 16px+ 이격)
d.arrow([(344, 316), (424, 316)], INFO, "info", 1.5)
d.t(384, 294, "B2", 11, INFO, MONO, "middle", 700)
d.t(384, 308, "ioeventfd", 11, INFO, MONO, "middle", 600)

# 완료 irqfd (파랑 점선: A·B·C 공통 표기, C1 하단 분기로 무교차)
d.arrow([(424, 344), (344, 344)], INFO, "info", 1.3, dash="4 3")
d.arrow([(276, 344), (164, 344)], INFO, "info", 1.3, dash="4 3")
d.t(220, 360, "irqfd (A·B·C)", 11, INFO, MONO, "middle", 600)

# B4: B3 vhost-net → 물리 NIC (Ring 3 비경유 개방 통로 직행)
d.arrow([(512, 328), (880, 328)], INFO, "info", 1.5)
d.t(716, 316, "B4 TAP·커널 (R3 우회)", 13, INFO, KR, "middle", 600)

# ── 제어 평면: QEMU 초기화 점선 (회색 점선 MUTED) ──
# QEMU 제어 평면 → vhost-net (/dev/vhost-net ioctl)
d.path(
    "M 628,412 H 476 Q 468,412 468,404 V 362",
    MUTED,
    1.4,
    m="ar",
    dash="3 3",
)
d.t(458, 398, "/dev/vhost-net ioctl", 11, MUTED, MONO, "end", 600)

# QEMU 제어 평면 → vhost-user PMD (AF_UNIX · SCM_RIGHTS, Zone 내부 정렬)
d.arrow([(644, 436), (644, 464)], MUTED, "ar", 1.4, dash="3 3")
d.t(654, 454, "AF_UNIX·SCM_RIGHTS", 11, MUTED, MONO, "start", 600)

# ── 경로 C: vhost-user 커널 우회 (OK) ──
# C1: 공유 Virtqueue 하단 우측(x=136) → kvm.ko eventfd (irqfd 라벨과 완전 분리)
d.path(
    "M 136,360 V 488 Q 136,496 144,496 H 274",
    OK,
    1.5,
    m="ok",
)
d.t(208, 484, "C1 kick", 11, OK, MONO, "middle", 600)
d.t(208, 514, "폴링 시 억제", 13, OK, KR, "middle", 600)

# C2: kvm.ko eventfd → vhost-user PMD (커널 우회)
d.arrow([(404, 496), (628, 496)], OK, "ok", 1.5)
d.t(568, 484, "C2 ioeventfd", 11, OK, MONO, "middle", 600)
d.t(466, 518, "커널 우회", 13, OK, KR, "middle", 600)

# C4: vhost-user PMD → 물리 NIC·NVMe (vfio-pci·uio 직결)
d.arrow([(804, 496), (880, 496)], OK, "ok", 1.5)
d.t(848, 484, "C4 직결", 13, OK, KR, "middle", 600)
d.t(848, 516, "직접 DMA", 13, OK, KR, "middle")

# 공유 RAM 직접 읽기·쓰기: 공유 Virtqueue 하단 좌측(x=56) → vhost-user PMD (초록 점선 y=576)
d.path(
    "M 56,360 V 568 Q 56,576 64,576 H 708 Q 716,576 716,568 V 534",
    OK,
    1.4,
    m="ok",
    dash="6 3",
)
d.t(404, 564, "memfd·hugetlbfs 공유 RAM 읽기·쓰기", 13, OK, KR, "middle", 600)

# 3. 노드 상자
# ── Zone 1: 게스트 VM (중립 색으로 B와 혼동 방지) ──
d.box(24, 136, 128, 60, PAPER2, MUTED, 1.2, 6)
d.t(88, 162, "virtio 프론트엔드", 13, INK, KR, "middle", 600)
d.t(88, 182, "게스트", 13, MUTED, KR)

# Focal 1곳: 공유 RAM 경계의 시작 Virtqueue (게스트 VM 존 외부 배치)
d.tone(12, 260, 152, 100, ACC, 8, "14", 1.4)
d.t(88, 286, "공유 RAM", 13, ACC, KR, "middle", 600)
d.t(88, 312, "시작: Virtqueue", 13, INK, KR, "middle", 600)
d.t(88, 338, "kick · 공유 링", 13, MUTED, KR)

# ── 경로 A 노드 (WARN) ──
d.tone(276, 128, 232, 48, WARN, 6, "14", 1.2)
d.t(392, 150, "kvm.ko · ioeventfd", 11, INK, MONO, "middle", 600)
d.t(392, 168, "Doorbell·irqfd", 12, MUTED, MONO)

d.tone(276, 204, 232, 48, WARN, 6, "14", 1.2)
d.t(392, 226, "TAP · 커널 스택", 13, INK, KR, "middle", 600)
d.t(392, 244, "가상 L2 NIC", 13, MUTED, KR)

d.tone(628, 128, 176, 56, WARN, 6, "14", 1.2)
d.t(716, 152, "QEMU virtio 백엔드", 13, INK, KR, "middle", 600)
d.t(716, 172, "BQL 경합", 13, WARN, KR)

d.tone(880, 204, 108, 48, WARN, 6, "14", 1.2)
d.t(934, 226, "물리 NIC", 13, INK, KR, "middle", 600)
d.t(934, 244, "커널 드라이버", 13, MUTED, KR)

# ── 경로 B 노드 (INFO) ──
d.tone(276, 296, 68, 64, INFO, 6, "14", 1.2)
d.t(310, 318, "kvm.ko", 11, INK, MONO, "middle", 600)
d.t(310, 336, "ioeventfd", 10, MUTED, MONO)
d.t(310, 350, "irqfd", 10, MUTED, MONO)

d.tone(424, 296, 88, 64, INFO, 6, "14", 1.2)
d.t(468, 316, "B3 vhost-net", 10, INK, MONO, "middle", 600)
d.t(468, 334, "vhost-<pid>", 10, INFO, MONO)
d.t(468, 352, "TAP · 스택", 12, MUTED, KR)

d.tone(880, 296, 108, 64, INFO, 6, "14", 1.2)
d.t(934, 324, "물리 NIC", 13, INK, KR, "middle", 600)
d.t(934, 344, "커널 드라이버", 13, MUTED, KR)

# ── 제어 평면 노드 (QEMU 초기화) ──
d.box(628, 388, 176, 48, PAPER2, MUTED, 1.1, 6)
d.t(716, 410, "QEMU 제어 평면", 13, INK, KR, "middle", 600)
d.t(716, 428, "초기화 · 이주", 13, MUTED, KR)

# ── 경로 C 노드 (OK) ──
d.tone(276, 468, 128, 56, OK, 6, "14", 1.2)
d.t(340, 490, "kvm.ko · eventfd", 11, INK, MONO, "middle", 600)
d.t(340, 510, "알림 전달", 13, MUTED, KR)

d.tone(628, 464, 176, 68, OK, 6, "14", 1.2)
d.t(716, 486, "C3 vhost-user PMD", 12, INK, MONO, "middle", 600)
d.t(716, 506, "코어 폴링", 13, OK, KR)
d.t(716, 524, "DPDK · SPDK", 11, MUTED, MONO)

d.tone(880, 464, 108, 64, OK, 6, "14", 1.2)
d.t(934, 490, "물리 NIC·NVMe", 13, INK, KR, "middle", 600)
d.t(934, 512, "vfio-pci·uio", 11, OK, MONO)

# 4. 범례 (1행: 경로 색, 2행: 선 종류·점선 3의미 분리)
LEG_Y = 600
d.legend(
    LEG_Y,
    [
        ("A QEMU", WARN),
        ("B vhost-net", INFO),
        ("C vhost-user", OK),
        ("공유 RAM·시작", ACC),
    ],
)
ROW2_Y = LEG_Y + 46  # 646
d.line(100, ROW2_Y - 4, 124, ROW2_Y - 4, MUTED, 1.5)
d.t(132, ROW2_Y, "실선 데이터", 11, MUTED, KR, "start")
d.line(232, ROW2_Y - 4, 256, ROW2_Y - 4, MUTED, 1.5, "3 3")
d.t(264, ROW2_Y, "회색 점선 제어", 11, MUTED, KR, "start")
d.line(384, ROW2_Y - 4, 408, ROW2_Y - 4, INFO, 1.5, "4 3")
d.t(416, ROW2_Y, "파랑 점선 irqfd", 11, INFO, KR, "start")
d.line(540, ROW2_Y - 4, 564, ROW2_Y - 4, OK, 1.5, "6 3")
d.t(572, ROW2_Y, "초록 점선 공유 RAM", 11, OK, KR, "start")

out = d.save(os.path.join(HERE, "..", "02-02.vhost-offload-paths.svg"))
print("wrote:", out)
