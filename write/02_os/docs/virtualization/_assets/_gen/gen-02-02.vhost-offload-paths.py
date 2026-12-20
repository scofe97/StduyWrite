#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""02-02 기존 QEMU virtio(A) vs vhost-net 커널(B) vs vhost-user 커널 우회(C) 3경로 비교."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 632
d = D(
    W,
    H,
    "VIRTUALIZATION · 02-02 · ARCHITECTURE",
    "기존 QEMU virtio vs vhost-net vs vhost-user 3경로 비교",
    "게스트 VM의 동일 시작 요청(공유 Virtqueue kick)이 호스트 커널(Ring 0), 호스트 유저공간(Ring 3), 물리 NIC/NVMe를 거치는 세 경로를 대조한다: 경로 A(기존 QEMU virtio: A1 kick → A2 KVM ioeventfd → A3 QEMU BQL 경합 → A4 TAP·물리 NIC), 경로 B(vhost-net: B1 kick → B2 KVM ioeventfd → B3 커널 vhost-<pid> 스레드·QEMU 미경유 → B4 TAP·커널 스택·물리 NIC·irqfd 완료), 경로 C(vhost-user: C1 kick → C2 ioeventfd → C3 전용 코어 PMD·memfd/hugetlbfs 공유 RAM 직접 읽기 → C4 vfio-pci/uio 직결 물리 NIC/NVMe). QEMU 제어 평면은 점선(ioctl, AF_UNIX·SCM_RIGHTS)으로 초기화만 맡는다.",
    "같은 Virtqueue kick에서 QEMU 경유(A), 커널 오프로드(B), 유저공간 PMD 커널 우회(C)가 데이터 경로를 줄입니다.",
)

# 1. 좌→우 3개 실행 계층 구획 (D.zone, 4의 배수 좌표, 마스크 완전 내포) + 우측 물리 HW 열
Z_TOP, Z_H = 104, 428  # y = 104..532
d.zone(12, Z_TOP, 148, Z_H, "게스트 VM", 12, MUTED)
d.zone(232, Z_TOP, 240, Z_H, "호스트 커널 (Ring 0)", 12, MUTED)
d.zone(560, Z_TOP, 236, Z_H, "호스트 유저공간 (Ring 3)", 12, MUTED)

# 우측 물리 HW 열 제목 (4번째 zone 없이 중립 열 헤더, D.zone 기준선 y=108 정렬)
d.t(932, 108, "물리 NIC / NVMe", 12, MUTED, KR, "middle", 600)

# 트랙 A / 트랙 B 구분 점선 (Zone 2~Col 4)
d.line(240, 264, 988, 264, RULE, 0.9, "4 4")

# 2. 연결선 (노드 뒤에 배치, 전부 직각 · 무교차)
# 게스트 드라이버 → 시작 요청(공유 Virtqueue)
d.arrow([(86, 232), (86, 268)], ACC, "acc", 1.5)

# ── 경로 A: 기존 QEMU virtio 백엔드 (WARN) ──
# A1: 공유 Virtqueue → KVM ioeventfd (bus x=176)
d.path(
    "M 148,284 H 168 Q 176,284 176,276 V 164 Q 176,156 184,156 H 242",
    WARN,
    1.5,
    m="warn",
)
d.t(204, 144, "A1 kick", 11, WARN, MONO, "middle", 600)

# A2: KVM ioeventfd → QEMU virtio 백엔드
d.arrow([(460, 156), (572, 156)], WARN, "warn", 1.5)
d.t(516, 144, "A2 ioeventfd", 11, WARN, MONO, "middle", 600)

# A3: QEMU virtio 백엔드(BQL) → TAP·호스트 커널 스택
d.path(
    "M 604,188 V 204 Q 604,212 596,212 H 462",
    WARN,
    1.5,
    m="warn",
)
d.t(516, 200, "A3 BQL", 11, WARN, MONO, "middle", 600)

# A4: TAP·호스트 커널 스택 → 물리 NIC (QEMU 상자 아래 직행)
d.arrow([(460, 236), (876, 236)], WARN, "warn", 1.5)
d.t(678, 224, "A4 TAP·물리 NIC", 13, WARN, KR, "middle", 600)

# ── 경로 B: vhost-net 커널 오프로드 (INFO) ──
# B1: 공유 Virtqueue → KVM ioeventfd
d.arrow([(148, 304), (244, 304)], INFO, "info", 1.5)
d.t(196, 292, "B1 kick", 11, INFO, MONO, "middle", 600)

# B2: KVM ioeventfd → vhost-<pid>
d.arrow([(332, 304), (360, 304)], INFO, "info", 1.5)
d.t(346, 292, "B2", 11, INFO, MONO, "middle", 700)

# 완료 irqfd (vhost-<pid> → KVM → 게스트, 점선)
d.arrow([(360, 328), (332, 328)], INFO, "info", 1.3, dash="4 3")
d.arrow([(244, 328), (148, 328)], INFO, "info", 1.3, dash="4 3")
d.t(196, 344, "irqfd", 11, INFO, MONO, "middle", 600)

# B4: vhost-<pid>·TAP → 물리 NIC (유저공간 QEMU 미경유)
d.arrow([(460, 312), (876, 312)], INFO, "info", 1.5)
d.t(678, 300, "B4 TAP·커널 (QEMU 미경유)", 13, INFO, KR, "middle", 600)

# ── 제어 평면: QEMU 초기화 점선 (MUTED) ──
# QEMU 제어 평면 → vhost-net (/dev/vhost-net ioctl)
d.path(
    "M 572,390 H 418 Q 410,390 410,382 V 346",
    MUTED,
    1.4,
    m="ar",
    dash="4 3",
)
d.t(400, 376, "/dev/vhost-net ioctl", 11, MUTED, MONO, "end", 600)

# QEMU 제어 평면 → vhost-user PMD (AF_UNIX · SCM_RIGHTS)
d.arrow([(620, 416), (620, 452)], MUTED, "ar", 1.4, dash="4 3")
d.t(630, 438, "AF_UNIX · SCM_RIGHTS", 11, MUTED, MONO, "start", 600)

# ── 경로 C: vhost-user 커널 우회 (OK) ──
# C1: 공유 Virtqueue → KVM ioeventfd (bus x=176)
d.path(
    "M 148,344 H 168 Q 176,344 176,352 V 480 Q 176,488 184,488 H 242",
    OK,
    1.5,
    m="ok",
)
d.t(204, 476, "C1 kick", 11, OK, MONO, "middle", 600)

# C2: KVM ioeventfd → vhost-user PMD (커널 스택 우회)
d.arrow([(356, 488), (572, 488)], OK, "ok", 1.5)
d.t(516, 476, "C2 ioeventfd", 11, OK, MONO, "middle", 600)
d.t(414, 508, "커널 스택 우회", 13, OK, KR, "middle", 600)

# C4: vhost-user PMD → 물리 NIC·NVMe (vfio-pci/uio 직결)
d.arrow([(784, 488), (876, 488)], OK, "ok", 1.5)
d.t(830, 476, "C4 직결", 13, OK, KR, "middle", 600)
d.t(830, 506, "커널 우회", 13, OK, KR, "middle")

# 공유 RAM 직접 읽기: 공유 Virtqueue → vhost-user PMD (하단 전용 통로 y=568)
d.path(
    "M 86,360 V 560 Q 86,568 94,568 H 670 Q 678,568 678,560 V 522",
    OK,
    1.4,
    m="ok",
    dash="4 3",
)
d.t(396, 556, "memfd · hugetlbfs 공유 RAM 직접 읽기", 13, OK, KR, "middle", 600)

# 3. 노드 상자
# ── Zone 1: 게스트 VM ──
d.tone(24, 176, 124, 56, INFO, 6, "14", 1.2)
d.t(86, 200, "Guest Driver", 12, INK, MONO, "middle", 600)
d.t(86, 220, "virtio 드라이버", 13, MUTED, KR)

# Focal 1곳: 동일 시작 요청 (공유 Virtqueue kick)
d.tone(24, 268, 124, 92, ACC, 6, "14", 1.4)
d.t(86, 294, "시작: Virtqueue", 13, INK, KR, "middle", 600)
d.t(86, 318, "kick 요청", 13, ACC, KR, "middle", 600)
d.t(86, 342, "공유 RAM 링", 13, MUTED, KR)

# ── 경로 A 노드 (WARN) ──
d.tone(244, 132, 216, 48, WARN, 6, "14", 1.2)
d.t(352, 154, "KVM · ioeventfd", 12, INK, MONO, "middle", 600)
d.t(352, 172, "Doorbell 신호", 13, MUTED, KR)

d.tone(244, 200, 216, 48, WARN, 6, "14", 1.2)
d.t(352, 222, "TAP · 커널 스택", 13, INK, KR, "middle", 600)
d.t(352, 240, "가상 L2 인터페이스", 13, MUTED, KR)

d.tone(572, 132, 212, 56, WARN, 6, "14", 1.2)
d.t(678, 156, "QEMU virtio 백엔드", 13, INK, KR, "middle", 600)
d.t(678, 176, "A3 BQL 경합", 13, WARN, KR)

d.tone(876, 200, 112, 48, WARN, 6, "14", 1.2)
d.t(932, 222, "물리 NIC", 13, INK, KR, "middle", 600)
d.t(932, 240, "커널 드라이버", 13, MUTED, KR)

# ── 경로 B 노드 (INFO) ──
d.tone(244, 280, 88, 64, INFO, 6, "14", 1.2)
d.t(288, 304, "KVM", 12, INK, MONO, "middle", 600)
d.t(288, 322, "ioeventfd", 11, MUTED, MONO)
d.t(288, 336, "irqfd", 11, MUTED, MONO)

d.tone(360, 280, 100, 64, INFO, 6, "14", 1.2)
d.t(410, 302, "B3 vhost-net", 11, INK, MONO, "middle", 600)
d.t(410, 320, "vhost-<pid>", 11, INFO, MONO)
d.t(410, 336, "TAP · 스택", 13, MUTED, KR)

d.tone(876, 280, 112, 64, INFO, 6, "14", 1.2)
d.t(932, 308, "물리 NIC", 13, INK, KR, "middle", 600)
d.t(932, 328, "커널 드라이버", 13, MUTED, KR)

# ── 제어 평면 노드 (QEMU 초기화) ──
d.box(572, 364, 212, 52, PAPER2, MUTED, 1.1, 6)
d.t(678, 386, "QEMU 제어 평면", 13, INK, KR, "middle", 600)
d.t(678, 406, "초기화 · 마이그레이션", 13, MUTED, KR)

# ── 경로 C 노드 (OK) ──
d.tone(244, 460, 112, 56, OK, 6, "14", 1.2)
d.t(300, 484, "KVM ioeventfd", 11, INK, MONO, "middle", 600)
d.t(300, 504, "알림만 전달", 13, MUTED, KR)

d.tone(572, 452, 212, 68, OK, 6, "14", 1.2)
d.t(678, 474, "C3 vhost-user PMD", 12, INK, MONO, "middle", 600)
d.t(678, 494, "전용 코어 폴링", 13, OK, KR)
d.t(678, 512, "DPDK · SPDK", 11, MUTED, MONO)

d.tone(876, 456, 112, 64, OK, 6, "14", 1.2)
d.t(932, 482, "물리 NIC·NVMe", 13, INK, KR, "middle", 600)
d.t(932, 504, "vfio-pci·uio", 11, OK, MONO)

# 4. 범례
LEG_Y = 584
d.legend(
    LEG_Y,
    [
        ("A QEMU", WARN),
        ("B vhost-net", INFO),
        ("C vhost-user", OK),
        ("시작·링", ACC),
    ],
)
d.line(716, LEG_Y + 18, 738, LEG_Y + 18, MUTED, 1.5)
d.t(744, LEG_Y + 22, "실선 데이터", 11, MUTED, KR, "start")
d.line(820, LEG_Y + 18, 842, LEG_Y + 18, MUTED, 1.5, "4 3")
d.t(848, LEG_Y + 22, "점선 제어·완료·RAM", 11, MUTED, KR, "start")

out = d.save(os.path.join(HERE, "..", "02-02.vhost-offload-paths.svg"))
print("wrote:", out)
