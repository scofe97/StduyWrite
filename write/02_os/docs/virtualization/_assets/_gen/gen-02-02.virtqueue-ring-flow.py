#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""02-02 e1000 풀 에뮬레이션 vs virtio + Virtqueue 공유 RAM 배치 비교 흐름."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 712
d = D(
    W,
    H,
    "VIRTUALIZATION · 02-02 · ARCHITECTURE",
    "e1000 풀 에뮬레이션 vs virtio Virtqueue 배치 흐름",
    "게스트 VM(Ring 3/0), 호스트 커널(Ring 0·KVM), 호스트 유저공간(Ring 3·QEMU)과 공유 RAM(Virtqueue) 위에서 상단 트랙 A(e1000 풀 에뮬레이션: A1 MMIO 쓰기 → A2 매 접근 VM Exit → A3 KVM·QEMU 왕복과 BQL → A4 호스트 커널 전송)와 하단 트랙 B(virtio 배치: B1 Descriptor·Available Ring N개 적재와 VM Exit 0회 → B2 Doorbell 1회 kick과 VM Exit 1회 → B3 KVM ioeventfd → B4 QEMU 공유 RAM 배치 읽기·호스트 커널 전송 → B5 Used Ring 기록과 irqfd 완료 주입 → B6 게스트 버퍼 회수)를 비교한다.",
    "e1000은 MMIO마다 VM Exit과 QEMU(BQL) 왕복이 겹치고, virtio는 공유 RAM(EPT 직행) 배치 뒤 kick 1회로 줄입니다.",
)


def trigger_card(x, y, w, h, badge, label, color):
    """시작 요청 카드 (배지 rx=10, 상자 변·텍스트와 >8px 여백)."""
    d.tone(x, y, w, h, color, 6, "14", 1.1)
    d.o.append(
        f'<rect x="{x + 10}" y="{y + 6}" width="24" height="20" rx="10" '
        f'fill="{color}28" stroke="{color}" stroke-width="1.1"/>'
    )
    d.t(x + 22, y + 20, badge, 11, color, MONO, "middle", 700)
    d.t(x + 44, y + 21, label, 13, INK, KR, "start", 600)


# 1. 좌→우 3개 실행 계층 구획 (D.zone, 4의 배수 좌표, 마스크 완전 내포)
Z_TOP, Z_H = 104, 360  # y = 104..464
d.zone(12, Z_TOP, 248, Z_H, "게스트 VM (Ring 3/0)", 12, MUTED)
d.zone(352, Z_TOP, 260, Z_H, "호스트 커널 (Ring 0·KVM)", 12, MUTED)
d.zone(692, Z_TOP, 296, Z_H, "호스트 유저공간 (Ring 3·QEMU)", 12, MUTED)

# 트랙 A / 트랙 B 구분선 (점선)
d.line(20, 272, 980, 272, RULE, 0.9, "4 4")

# 공유 RAM 컨테이너 (게스트와 호스트를 잇는 핵심 전환 1곳: focal ACC)
SR_X, SR_Y, SR_W, SR_H = 12, 512, 976, 136  # y = 512..648
d.tone(SR_X, SR_Y, SR_W, SR_H, ACC, 8, "10", 1.4)
d.t(500, SR_Y + 22, "공유 RAM · Virtqueue (GPA↔HVA · EPT 직행)", 13, ACC, KR, "middle", 600)

# 2. 연결선 (노드 뒤에 배치, 전부 직각 · 무교차)
# ── 트랙 A: 기존 e1000 풀 에뮬레이션 (WARN) ──
# A1: 시작 요청 → e1000 드라이버 (길이 36px)
d.arrow([(136, 160), (136, 196)], WARN, "warn", 1.5)
d.t(146, 182, "A1 MMIO 쓰기", 13, WARN, KR, "start", 600)

# A2: e1000 드라이버 → kvm.ko (길이 116px)
d.arrow([(248, 224), (364, 224)], WARN, "warn", 1.5)
d.t(306, 212, "A2 VM Exit", 12, WARN, MONO, "middle", 600)
d.t(306, 242, "매 접근", 13, WARN, KR, "middle")

# A3: kvm.ko → QEMU e1000 (길이 104px)
d.arrow([(600, 224), (704, 224)], WARN, "warn", 1.5)
d.t(652, 212, "A3 왕복·BQL", 13, WARN, KR, "middle", 600)

# A4: QEMU e1000 → 호스트 커널 전송 (길이 104px)
d.arrow([(704, 156), (600, 156)], WARN, "warn", 1.5)
d.t(652, 144, "A4 커널 전송", 13, WARN, KR, "middle", 600)

# ── 트랙 B: 개선 virtio + Virtqueue 배치 (OK) ──
# 시작 요청 → virtio 프론트엔드 (길이 36px >= 116/4)
d.arrow([(136, 320), (136, 356)], OK, "ok", 1.5)

# B1: virtio 프론트엔드 → 공유 RAM Descriptor Table (N개 적재 · Exit 0회)
d.arrow([(184, 448), (184, 544)], OK, "ok", 1.5)
d.t(194, 482, "B1 N개 적재", 13, OK, KR, "start", 600)
d.t(194, 500, "Exit 0 · EPT", 12, OK, MONO, "start")

# Descriptor Table → Available Ring (길이 60px)
d.arrow([(320, 564), (380, 564)], OK, "ok", 1.4)

# B2: virtio 프론트엔드 → kvm.ko ioeventfd (Doorbell 1회 kick · VM Exit 1회)
d.arrow([(248, 380), (364, 380)], OK, "ok", 1.5)
d.t(306, 368, "B2 kick 1회", 13, OK, KR, "middle", 600)
d.t(306, 398, "VM Exit 1회", 13, OK, KR, "middle")

# B3: kvm.ko ioeventfd → QEMU virtio 백엔드 (길이 104px)
d.arrow([(600, 380), (704, 380)], OK, "ok", 1.5)
d.t(652, 368, "B3 ioeventfd", 11, OK, MONO, "middle", 600)

# B4 (1): Available Ring → QEMU virtio 백엔드 (배치 읽기)
d.path(
    "M 640,564 H 776 Q 784,564 784,556 V 458",
    OK,
    1.5,
    m="ok",
)
d.t(774, 490, "B4 배치 읽기", 13, OK, KR, "end", 600)

# B4 (2): QEMU virtio 백엔드 → 호스트 커널 전송 (길이 104px)
d.arrow([(704, 312), (600, 312)], OK, "ok", 1.5)
d.t(652, 300, "B4 커널 전송", 13, OK, KR, "middle", 600)

# B5 (1): QEMU virtio 백엔드 → Used Ring (완료 기록)
d.path(
    "M 916,456 V 608 Q 916,616 908,616 H 642",
    INFO,
    1.5,
    m="info",
    dash="4 3",
)
d.t(906, 490, "B5 Used 기록", 13, INFO, KR, "end", 600)

# B5 (2): QEMU virtio 백엔드 → kvm.ko irqfd → virtio 프론트엔드 (완료 인터럽트 주입)
d.arrow([(704, 434), (600, 434)], INFO, "info", 1.4, dash="4 3")
d.t(652, 422, "B5 irqfd", 11, INFO, MONO, "middle", 600)

d.arrow([(364, 434), (248, 434)], INFO, "info", 1.4, dash="4 3")
d.t(306, 422, "B5 irqfd 주입", 13, INFO, KR, "middle", 600)

# B6: Used Ring → virtio 프론트엔드 (게스트 버퍼 회수)
d.path(
    "M 380,616 H 64 Q 56,616 56,608 V 450",
    INFO,
    1.5,
    m="info",
    dash="4 3",
)
d.t(66, 490, "B6 버퍼 회수", 13, INFO, KR, "start", 600)

# 3. 노드 상자
# ── 트랙 A 노드 (WARN) ──
trigger_card(24, 128, 224, 32, "A", "시작: 게스트 패킷 송신", WARN)

d.tone(24, 196, 224, 56, WARN, 6, "14", 1.2)
d.t(136, 220, "e1000 드라이버", 13, INK, KR, "middle", 600)
d.t(136, 240, "MMIO 레지스터", 13, MUTED, KR)

d.tone(364, 128, 236, 56, WARN, 6, "14", 1.2)
d.t(482, 152, "호스트 커널", 13, INK, KR, "middle", 600)
d.t(482, 172, "물리 NIC 전송", 13, MUTED, KR)

d.tone(364, 196, 236, 56, WARN, 6, "14", 1.2)
d.t(482, 220, "kvm.ko · /dev/kvm", 12, INK, MONO, "middle", 600)
d.t(482, 240, "Exit 판별", 13, MUTED, KR)

d.tone(704, 128, 272, 124, WARN, 6, "14", 1.2)
d.t(840, 182, "QEMU e1000 모델", 13, INK, KR, "middle", 600)
d.t(840, 206, "BQL · 시스템 콜", 13, WARN, KR)

# ── 트랙 B 노드 (OK / INFO) ──
trigger_card(24, 288, 224, 32, "B", "시작: 게스트 배치 송신", OK)

d.tone(24, 356, 224, 92, OK, 6, "14", 1.2)
d.t(136, 394, "virtio 프론트엔드", 13, INK, KR, "middle", 600)
d.t(136, 418, "배치 적재 · 버퍼 회수", 13, MUTED, KR)

d.tone(364, 288, 236, 48, OK, 6, "14", 1.2)
d.t(482, 310, "호스트 커널", 13, INK, KR, "middle", 600)
d.t(482, 328, "NIC · 디스크", 13, MUTED, KR)

d.tone(364, 356, 236, 44, OK, 6, "14", 1.2)
d.t(482, 376, "kvm.ko · ioeventfd", 12, INK, MONO, "middle", 600)
d.t(482, 392, "Doorbell 신호", 13, MUTED, KR)

d.tone(364, 412, 236, 44, INFO, 6, "14", 1.2)
d.t(482, 432, "kvm.ko · irqfd", 12, INK, MONO, "middle", 600)
d.t(482, 448, "완료 IRQ 주입", 13, MUTED, KR)

d.tone(704, 288, 272, 168, OK, 6, "14", 1.2)
d.t(840, 354, "QEMU virtio 백엔드", 13, INK, KR, "middle", 600)
d.t(840, 380, "배치 읽기 · 커널 전송", 13, OK, KR)
d.t(840, 404, "Used · irqfd 통지", 13, INFO, KR)

# ── 공유 RAM 내부 3링 ──
d.box(112, 544, 208, 40, PAPER2, OK, 1.1, 6)
d.t(216, 562, "Descriptor Table", 12, INK, MONO, "middle", 600)
d.t(216, 578, "GPA · len · next", 11, MUTED, MONO)

d.box(380, 544, 260, 40, PAPER2, OK, 1.1, 6)
d.t(510, 562, "Available Ring", 12, INK, MONO, "middle", 600)
d.t(510, 578, "avail.idx++", 11, MUTED, MONO)

d.box(380, 596, 260, 40, PAPER2, INFO, 1.1, 6)
d.t(510, 614, "Used Ring", 12, INK, MONO, "middle", 600)
d.t(510, 630, "used.idx++", 11, MUTED, MONO)

# 4. 범례
LEG_Y = 664
d.legend(
    LEG_Y,
    [
        ("A e1000", WARN),
        ("B virtio", OK),
        ("완료·irqfd", INFO),
        ("공유 RAM", ACC),
    ],
)
d.line(688, LEG_Y + 18, 712, LEG_Y + 18, MUTED, 1.5)
d.t(720, LEG_Y + 22, "실선 요청·전송", 11, MUTED, KR, "start")
d.line(820, LEG_Y + 18, 844, LEG_Y + 18, MUTED, 1.5, "4 3")
d.t(852, LEG_Y + 22, "점선 완료·회수", 11, MUTED, KR, "start")

out = d.save(os.path.join(HERE, "..", "02-02.virtqueue-ring-flow.svg"))
print("wrote:", out)
