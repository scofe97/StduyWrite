# 타입 스펙: type-architecture
"""02-01. KVM 커널 모듈과 QEMU 유저공간 책임 경계."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 488
d = D(
    W,
    H,
    "KVM · QEMU ARCHITECTURE",
    "KVM 커널 모듈과 QEMU 유저공간 책임 경계",
    "Guest(VMX Non-Root), 호스트 커널 KVM(/dev/kvm, kvm.ko, in-kernel irqchip), 유저공간 QEMU(vCPU, 디바이스 모델, BQL, IOThread)의 역할 경계와 fast-path·heavy exit·ioeventfd/irqfd 경로.",
    "CPU·메모리 가상화는 커널 KVM이 맡고, 장치 에뮬레이션과 제어는 유저공간 QEMU로 분리",
)

# 1. 3개 신뢰·권한 영역 (좌 → 우, 사이 간격을 넉넉히 두어 라벨 겹침 제거)
d.zone(24, 108, 152, 288, "GUEST", 12, MUTED)
d.zone(248, 108, 224, 288, "KERNEL · KVM", 12, MUTED)
d.zone(564, 108, 332, 288, "QEMU", 12, MUTED)

# 2. 연결선 (노드 뒤에 그려 z-order 유지, 전부 직각 경로)
# Guest ↔ kvm.ko (VM Exit / fast-path)
d.arrow([(164, 168), (264, 168)], WARN, "warn", 1.5)
d.t(214, 160, "VM Exit", 11, WARN, MONO, "middle", 600)

d.arrow([(264, 196), (164, 196)], OK, "ok", 1.5)
d.t(214, 212, "fast-path", 11, OK, MONO, "middle", 600)

# in-kernel irqchip → Guest (IRQ 주입)
d.arrow([(264, 340), (164, 340)], OK, "ok", 1.4, dash="4 3")
d.t(214, 332, "IRQ 주입", 12, OK, KR, "middle", 600)

# Guest OS ↔ PIO · MMIO
d.arrow([(100, 220), (100, 312)], MUTED, "ar", 1.2, dash="4 3")

# kvm.ko → /dev/kvm
d.arrow([(360, 208), (360, 232)], WARN, "warn", 1.5)

# /dev/kvm → vCPU 스레드 (heavy exit 복귀)
d.arrow([(456, 240), (518, 240), (518, 176), (580, 176)], WARN, "warn", 1.5)
d.t(518, 164, "heavy exit", 11, WARN, MONO, "middle", 600)

# /dev/kvm → IOThread (ioeventfd)
d.arrow([(456, 268), (580, 268)], OK, "ok", 1.5)
d.t(518, 260, "ioeventfd", 11, OK, MONO, "middle", 600)

# IOThread → in-kernel irqchip (irqfd)
d.arrow([(580, 284), (518, 284), (518, 340), (456, 340)], OK, "ok", 1.4, dash="4 3")
d.t(518, 356, "irqfd", 11, OK, MONO, "middle", 600)

# vCPU 스레드 → 디바이스 모델, 디바이스 모델 — 메인 루프 · BQL (BQL 공유)
d.arrow([(720, 176), (744, 176)], WARN, "warn", 1.4)
d.line(812, 204, 812, 232, WARN, 1.4, "4 3")
d.t(820, 222, "BQL 공유", 12, WARN, KR, "start", 600)

# 3. 노드 상자
# Zone 1: Guest
d.tone(36, 148, 128, 72, INFO, 6, "14", 1.2)
d.t(100, 176, "Guest OS", 13, INK, MONO, "middle", 600)
d.t(100, 198, "Non-Root", 11, MUTED, MONO)

d.box(36, 312, 128, 56, PAPER2, RULE, 1.0, 6)
d.t(100, 336, "PIO · MMIO", 12, INK, MONO, "middle", 600)
d.t(100, 354, "HLT · IRQ", 11, MUTED, MONO)

# Zone 2: Host Kernel KVM
d.tone(264, 148, 192, 60, OK, 6, "14", 1.2)
d.t(360, 172, "kvm.ko · intel/amd", 12, INK, MONO, "middle", 600)
d.t(360, 194, "VT-x · EPT/NPT", 11, MUTED, MONO)

# Focal 1곳: /dev/kvm
d.tone(264, 232, 192, 56, ACC, 6, "14", 1.4)
d.t(360, 256, "/dev/kvm", 13, INK, MONO, "middle", 600)
d.t(360, 276, "ioctl · kvm_run", 11, ACC, MONO)

d.tone(264, 312, 192, 56, OK, 6, "14", 1.2)
d.t(360, 336, "in-kernel irqchip", 12, INK, MONO, "middle", 600)
d.t(360, 354, "LAPIC · IOAPIC", 11, MUTED, MONO)

# Zone 3: Userspace QEMU
d.tone(580, 148, 140, 56, INFO, 6, "14", 1.2)
d.t(650, 172, "vCPU 스레드", 13, INK, KR, "middle", 600)
d.t(650, 192, "KVM_RUN", 11, MUTED, MONO)

d.tone(744, 148, 136, 56, WARN, 6, "14", 1.2)
d.t(812, 172, "디바이스 모델", 13, INK, KR, "middle", 600)
d.t(812, 192, "PIO · MMIO", 11, MUTED, MONO)

d.tone(580, 232, 140, 56, OK, 6, "14", 1.2)
d.t(650, 256, "IOThread", 13, INK, MONO, "middle", 600)
d.t(650, 276, "AioContext", 11, MUTED, MONO)

d.tone(744, 232, 136, 56, WARN, 6, "14", 1.2)
d.t(812, 256, "메인 루프 · BQL", 13, INK, KR, "middle", 600)
d.t(812, 276, "bql_lock · QMP", 11, MUTED, MONO)

d.box(580, 312, 300, 56, PAPER2, RULE, 1.0, 6)
d.t(730, 336, "QOM · 프로세스 격리", 13, INK, KR, "middle", 600)
d.t(730, 356, "VM당 1 프로세스", 12, MUTED, KR)

# 4. 범례
d.legend(
    424,
    [
        ("커널 처리 · 우회", OK),
        ("유저공간 복귀 · BQL", WARN),
        ("경계 인터페이스", ACC),
        ("게스트 · vCPU", INFO),
    ],
)

d.save("02-01.kvm-qemu-split.svg")
