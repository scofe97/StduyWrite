#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""02-02 e1000 풀 에뮬레이션 vs virtio + Virtqueue 공유 RAM 배치 비교 흐름."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 764
d = D(
    W,
    H,
    "VIRTUALIZATION · 02-02 · ARCHITECTURE",
    "e1000 풀 에뮬레이션 vs virtio Virtqueue 배치 흐름",
    "게스트 VM(Ring 3/0), 호스트 커널(Ring 0·KVM), 유저공간(Ring 3·QEMU)과 공유 RAM(Virtqueue, KVM 슬롯 GPA↔HVA · 기매핑 시 EPT GPA→HPA) 위에서 상단 트랙 A(e1000 풀 에뮬레이션 ×N 반복: A1 MMIO 쓰기 → A2 매 접근 VM Exit → A3 KVM·QEMU 왕복과 BQL → A4 호스트 커널 전송 → A5a/A5b 완료 IRQ 주입)와 하단 트랙 B(virtio 배치: B1 Descriptor Table·Available Ring N개 적재와 기매핑 시 Exit 0회 → B2 Doorbell 1회 kick과 VM Exit 1회 → B3 KVM ioeventfd → B4 QEMU 배치 읽기 → B5 호스트 커널 전송 → B6 Used Ring 기록 → B7a/B7b irqfd 완료 주입 → B8 게스트 버퍼 회수)를 비교한다.",
    "e1000은 패킷마다 MMIO Exit·QEMU 왕복·IRQ 주입이 ×N 반복되고, virtio는 기매핑 공유 RAM 배치 뒤 kick 1회로 줄입니다.",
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
Z_TOP, Z_H = 104, 388  # y = 104..492
d.zone(12, Z_TOP, 236, Z_H, "게스트 VM (Ring 3/0)", 12, MUTED)
d.zone(352, Z_TOP, 244, Z_H, "호스트 커널 (Ring 0)", 12, MUTED)
d.zone(700, Z_TOP, 288, Z_H, "유저공간 (Ring 3·QEMU)", 12, MUTED)

# 트랙 A / 트랙 B 구분선 (점선)
d.line(20, 292, 980, 292, RULE, 0.9, "4 4")

# 트랙 A 패킷당 ×N 반복 강조 배지 (열려 있는 Zone 1~2 사이 상단 여백)
d.tone(264, 128, 72, 24, WARN, 12, "22", 1.2)
d.t(300, 145, "×N 반복", 13, WARN, KR, "middle", 700)

# 공유 RAM 컨테이너 (게스트와 호스트를 잇는 핵심 전환 1곳: focal ACC)
SR_X, SR_Y, SR_W, SR_H = 12, 548, 976, 152  # y = 548..700
d.tone(SR_X, SR_Y, SR_W, SR_H, ACC, 8, "10", 1.4)
d.t(
    500,
    SR_Y + 20,
    "공유 RAM · Virtqueue (슬롯 GPA↔HVA · 기매핑 EPT GPA→HPA)",
    13,
    ACC,
    KR,
    "middle",
    600,
)

# 2. 연결선 (노드 뒤에 배치, 전부 직각 · 무교차)
# ── 트랙 A: 기존 e1000 풀 에뮬레이션 (WARN · 패킷마다 ×N 반복) ──
# A1: 시작 요청 → e1000 드라이버 (길이 36px)
d.arrow([(130, 156), (130, 192)], WARN, "warn", 1.5)
d.t(140, 178, "A1 MMIO 쓰기", 13, WARN, KR, "start", 600)

# A2: e1000 드라이버 → kvm.ko (길이 128px)
d.arrow([(236, 212), (364, 212)], WARN, "warn", 1.5)
d.t(300, 200, "A2 VM Exit ×N", 11, WARN, MONO, "middle", 600)

# A3: kvm.ko → QEMU e1000 (길이 128px)
d.arrow([(584, 212), (712, 212)], WARN, "warn", 1.5)
d.t(648, 200, "A3 왕복·BQL", 13, WARN, KR, "middle", 600)

# A4: QEMU e1000 → 호스트 커널 전송 (길이 128px)
d.arrow([(712, 148), (584, 148)], WARN, "warn", 1.5)
d.t(648, 136, "A4 커널 전송", 13, WARN, KR, "middle", 600)

# A5a / A5b: 역순 완료 인터럽트 주입 (QEMU → kvm.ko → e1000 드라이버, 점선)
d.arrow([(712, 256), (584, 256)], INFO, "info", 1.4, dash="4 3")
d.t(648, 244, "A5a 완료 IRQ", 13, INFO, KR, "middle", 600)

d.arrow([(364, 256), (236, 256)], INFO, "info", 1.4, dash="4 3")
d.t(300, 244, "A5b IRQ 주입", 13, INFO, KR, "middle", 600)

# ── 트랙 B: 개선 virtio + Virtqueue 배치 (OK) ──
# 시작 요청 → virtio 프론트엔드 (길이 36px)
d.arrow([(130, 340), (130, 376)], OK, "ok", 1.5)

# B1: virtio 프론트엔드 → Descriptor Table & Available Ring 분기 적재 (Exit 0 · 기매핑 시)
d.arrow([(204, 476), (204, 602)], OK, "ok", 1.5)
d.path("M 204,586 H 504 Q 512,586 512,594 V 600", OK, 1.5, m="ok")
d.t(216, 514, "B1 N개 적재", 13, OK, KR, "start", 600)
d.t(216, 534, "Exit 0 (기매핑 시)", 13, OK, KR, "start")

# B2: virtio 프론트엔드 → kvm.ko ioeventfd (Doorbell 1회 kick · VM Exit 1회)
d.arrow([(236, 398), (364, 398)], OK, "ok", 1.5)
d.t(300, 386, "B2 kick 1회", 13, OK, KR, "middle", 600)
d.t(300, 416, "VM Exit 1회", 13, OK, KR, "middle")

# B3: kvm.ko ioeventfd → QEMU virtio 백엔드 (길이 128px, 존 여백 104px 중앙)
d.arrow([(584, 398), (712, 398)], OK, "ok", 1.5)
d.t(648, 386, "B3 ioeventfd", 11, OK, MONO, "middle", 600)

# B4: Available Ring → QEMU virtio 백엔드 (배치 읽기)
d.path(
    "M 640,622 H 780 Q 788,622 788,614 V 478",
    OK,
    1.5,
    m="ok",
)
d.t(778, 524, "B4 배치 읽기", 13, OK, KR, "end", 600)

# B5: QEMU virtio 백엔드 → 호스트 커널 전송 (길이 128px)
d.arrow([(712, 332), (584, 332)], OK, "ok", 1.5)
d.t(648, 320, "B5 커널 전송", 13, OK, KR, "middle", 600)

# B6: QEMU virtio 백엔드 → Used Ring (완료 기록)
d.path(
    "M 916,476 V 666 Q 916,674 908,674 H 642",
    INFO,
    1.5,
    m="info",
    dash="4 3",
)
d.t(906, 524, "B6 Used 기록", 13, INFO, KR, "end", 600)

# B7a / B7b: QEMU virtio 백엔드 → kvm.ko irqfd → virtio 프론트엔드 (완료 인터럽트 주입)
d.arrow([(712, 454), (584, 454)], INFO, "info", 1.4, dash="4 3")
d.t(648, 442, "B7a irqfd", 11, INFO, MONO, "middle", 600)

d.arrow([(364, 454), (236, 454)], INFO, "info", 1.4, dash="4 3")
d.t(300, 442, "B7b IRQ 주입", 13, INFO, KR, "middle", 600)

# B8: Used Ring → virtio 프론트엔드 (게스트 버퍼 회수)
d.path(
    "M 384,674 H 64 Q 56,674 56,666 V 478",
    INFO,
    1.5,
    m="info",
    dash="4 3",
)
d.t(66, 524, "B8 버퍼 회수", 13, INFO, KR, "start", 600)

# 3. 노드 상자
# ── 트랙 A 노드 (WARN) ──
trigger_card(24, 124, 212, 32, "A", "시작: 패킷 N개", WARN)

d.tone(24, 192, 212, 80, WARN, 6, "14", 1.2)
d.t(130, 226, "e1000 드라이버", 13, INK, KR, "middle", 600)
d.t(130, 248, "MMIO 레지스터", 13, MUTED, KR)

d.tone(364, 124, 220, 48, WARN, 6, "14", 1.2)
d.t(474, 146, "호스트 커널", 13, INK, KR, "middle", 600)
d.t(474, 164, "물리 NIC 전송", 13, MUTED, KR)

d.tone(364, 192, 220, 80, WARN, 6, "14", 1.2)
d.t(474, 226, "kvm.ko · /dev/kvm", 12, INK, MONO, "middle", 600)
d.t(474, 248, "Exit · IRQ", 12, MUTED, MONO)

d.tone(712, 124, 264, 148, WARN, 6, "14", 1.2)
d.t(844, 176, "QEMU e1000 모델", 13, INK, KR, "middle", 600)
d.t(844, 200, "BQL · 시스템 콜", 13, WARN, KR)
d.t(844, 226, "패킷당 ×N", 13, WARN, KR, "middle", 600)

# ── 트랙 B 노드 (OK / INFO) ──
trigger_card(24, 308, 212, 32, "B", "시작: 배치 N개", OK)

d.tone(24, 376, 212, 100, OK, 6, "14", 1.2)
d.t(130, 418, "virtio 프론트엔드", 13, INK, KR, "middle", 600)
d.t(130, 442, "적재 · 회수", 13, MUTED, KR)

d.tone(364, 308, 220, 48, OK, 6, "14", 1.2)
d.t(474, 330, "호스트 커널", 13, INK, KR, "middle", 600)
d.t(474, 348, "NIC · 디스크", 13, MUTED, KR)

d.tone(364, 376, 220, 44, OK, 6, "14", 1.2)
d.t(474, 396, "kvm.ko · ioeventfd", 12, INK, MONO, "middle", 600)
d.t(474, 412, "Doorbell 신호", 13, MUTED, KR)

d.tone(364, 432, 220, 44, INFO, 6, "14", 1.2)
d.t(474, 452, "kvm.ko · irqfd", 12, INK, MONO, "middle", 600)
d.t(474, 468, "완료 IRQ 주입", 13, MUTED, KR)

d.tone(712, 308, 264, 168, OK, 6, "14", 1.2)
d.t(844, 374, "QEMU virtio 백엔드", 13, INK, KR, "middle", 600)
d.t(844, 400, "배치 읽기 · 전송", 13, OK, KR)
d.t(844, 424, "Used · irqfd 통지", 13, INFO, KR)

# ── 공유 RAM 내부 3링 ──
d.box(108, 602, 208, 40, PAPER2, OK, 1.1, 6)
d.t(212, 620, "Descriptor Table", 12, INK, MONO, "middle", 600)
d.t(212, 636, "GPA · len · next", 11, MUTED, MONO)

d.box(384, 602, 256, 40, PAPER2, OK, 1.1, 6)
d.t(512, 620, "Available Ring", 12, INK, MONO, "middle", 600)
d.t(512, 636, "avail.idx++", 11, MUTED, MONO)

d.box(384, 654, 256, 40, PAPER2, INFO, 1.1, 6)
d.t(512, 672, "Used Ring", 12, INK, MONO, "middle", 600)
d.t(512, 688, "used.idx++", 11, MUTED, MONO)

# 4. 범례
LEG_Y = 716
d.legend(
    LEG_Y,
    [
        ("A e1000 (×N)", WARN),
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
