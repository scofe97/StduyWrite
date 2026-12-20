# 타입 스펙: type-architecture
"""02-01. KVM 커널 모듈과 QEMU 유저공간 책임 경계."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 548
d = D(
    W,
    H,
    "KVM · QEMU ARCHITECTURE",
    "KVM 커널 모듈과 QEMU 유저공간 책임 경계",
    "Guest(VMX Non-Root)의 3가지 시작 요청(A1 HLT·EPT 폴트, B1 가상 디스크 PIO·MMIO, C1 고빈도 virtio I/O)이 호스트 커널 KVM(/dev/kvm, kvm.ko, in-kernel irqchip)과 유저공간 QEMU(vCPU, 디바이스 모델, BQL, IOThread)를 거치는 경로.",
    "A 커널 fast-path, B heavy exit·BQL, C ioeventfd·IOThread 우회 경로로 책임을 분리",
)


def trigger_card(x, y, w, h, badge, label, color):
    """GUEST 구역 시작 요청 카드 (뱃지와 텍스트·테두리 여백 >8px)."""
    d.tone(x, y, w, h, color, 6, "14", 1.1)
    d.o.append(
        f'<rect x="{x + 10}" y="{y + 8}" width="24" height="20" rx="10" '
        f'fill="{color}28" stroke="{color}" stroke-width="1.1"/>'
    )
    d.t(x + 22, y + 22, badge, 11, color, MONO, "middle", 700)
    d.t(x + 44, y + 23, label, 13, INK, KR, "start", 600)


# 1. 3개 신뢰·권한 영역 (좌 → 우, 사이 간격을 넉넉히 두어 번호·라벨 겹침 제거)
d.zone(16, 108, 224, 360, "GUEST", 12, MUTED)
d.zone(356, 108, 200, 360, "KERNEL · KVM", 12, MUTED)
d.zone(664, 108, 320, 360, "QEMU", 12, MUTED)

# 2. 연결선 (노드 뒤에 그려 z-order 유지, 전부 직각 경로)
# 경로 A: A3 fast-path (kvm.ko → Guest OS, 상단)
d.arrow([(368, 152), (228, 152)], OK, "ok", 1.5)
d.t(298, 142, "A3 fast-path", 11, OK, MONO, "middle", 600)

# 경로 A·B 공통 진입: A2·B2 VM Exit (Guest OS → kvm.ko, 하단)
d.arrow([(228, 184), (368, 184)], WARN, "warn", 1.5)
d.t(308, 174, "A2·B2 VM Exit", 11, WARN, MONO, "middle", 600)

# 시작 요청 A1·B1 → VM Exit 진입 합류선 (교차 없음)
d.path("M 228 230 L 248 230 L 248 184", OK, 1.3)
d.path("M 228 274 L 256 274 L 256 184", WARN, 1.3)

# 경로 C: C1 virtio kick (고빈도 virtio I/O → /dev/kvm)
d.arrow([(228, 318), (368, 318)], OK, "ok", 1.5)
d.t(298, 308, "C1 virtio kick", 11, OK, MONO, "middle", 600)

# 경로 A·C 완료: A4 IRQ 주입 (in-kernel irqchip → Guest)
d.arrow([(368, 422), (228, 422)], OK, "ok", 1.4, dash="4 3")
d.t(298, 412, "A4 IRQ 주입", 13, OK, KR, "middle", 600)

# 경로 B: kvm.ko → /dev/kvm (B2 heavy exit 전달)
d.arrow([(456, 196), (456, 252)], WARN, "warn", 1.5)
d.t(468, 228, "B2", 11, WARN, MONO, "start", 700)

# 경로 B: /dev/kvm → vCPU 스레드 (B3 heavy exit 복귀)
d.arrow([(544, 264), (576, 264), (576, 152), (676, 152)], WARN, "warn", 1.5)
d.t(612, 142, "B3 heavy exit", 11, WARN, MONO, "middle", 600)

# 경로 B: vCPU 스레드 → /dev/kvm (B5 KVM_RUN 재진입)
d.arrow([(676, 184), (644, 184), (644, 280), (544, 280)], WARN, "warn", 1.4, dash="4 3")
d.t(610, 218, "B5", 11, WARN, MONO, "middle", 700)
d.t(610, 234, "KVM_RUN", 11, WARN, MONO, "middle", 600)

# 경로 C: /dev/kvm → IOThread (C2 ioeventfd 우회)
d.arrow([(544, 318), (676, 318)], OK, "ok", 1.5)
d.t(610, 308, "C2 ioeventfd", 11, OK, MONO, "middle", 600)

# 경로 C: IOThread → in-kernel irqchip (C4 irqfd 완료 통지)
d.arrow([(676, 336), (610, 336), (610, 422), (544, 422)], OK, "ok", 1.4, dash="4 3")
d.t(610, 442, "C4 irqfd", 11, OK, MONO, "middle", 600)

# 경로 B: vCPU 스레드 → 디바이스 모델 (B4), 디바이스 모델 — 메인 루프 · BQL (BQL 공유)
d.arrow([(804, 166), (844, 166)], WARN, "warn", 1.4)
d.t(824, 156, "B4", 11, WARN, MONO, "middle", 700)
d.line(908, 196, 908, 288, WARN, 1.4, "4 3")
d.t(896, 246, "B4 BQL 공유", 13, WARN, KR, "end", 600)

# 3. 노드 상자
# Zone 1: Guest (기존 핵심 노드 2종 유지 + 시작 요청 3갈래)
d.tone(28, 136, 200, 60, INFO, 6, "14", 1.2)
d.t(128, 162, "Guest OS", 13, INK, MONO, "middle", 600)
d.t(128, 182, "Non-Root", 11, MUTED, MONO)

trigger_card(28, 212, 200, 36, "A1", "HLT · EPT 폴트", OK)
trigger_card(28, 256, 200, 36, "B1", "가상 디스크 PIO·MMIO", WARN)
trigger_card(28, 300, 200, 36, "C1", "고빈도 virtio I/O", OK)

d.box(28, 392, 200, 60, PAPER2, RULE, 1.0, 6)
d.t(128, 418, "PIO · MMIO", 12, INK, MONO, "middle", 600)
d.t(128, 438, "HLT · IRQ", 11, MUTED, MONO)

# Zone 2: Host Kernel KVM
d.tone(368, 136, 176, 60, OK, 6, "14", 1.2)
d.t(456, 162, "kvm.ko · intel/amd", 12, INK, MONO, "middle", 600)
d.t(456, 182, "VT-x · EPT/NPT", 11, MUTED, MONO)

# Focal 1곳: /dev/kvm
d.tone(368, 252, 176, 80, ACC, 6, "14", 1.4)
d.t(456, 286, "/dev/kvm", 13, INK, MONO, "middle", 600)
d.t(456, 308, "ioctl · kvm_run", 11, ACC, MONO)

d.tone(368, 392, 176, 60, OK, 6, "14", 1.2)
d.t(456, 418, "in-kernel irqchip", 12, INK, MONO, "middle", 600)
d.t(456, 438, "LAPIC · IOAPIC", 11, MUTED, MONO)

# Zone 3: Userspace QEMU
d.tone(676, 136, 128, 60, INFO, 6, "14", 1.2)
d.t(740, 162, "vCPU 스레드", 13, INK, KR, "middle", 600)
d.t(740, 182, "KVM_RUN", 11, MUTED, MONO)

d.tone(844, 136, 128, 60, WARN, 6, "14", 1.2)
d.t(908, 162, "디바이스 모델", 13, INK, KR, "middle", 600)
d.t(908, 182, "PIO · MMIO", 11, MUTED, MONO)

# C3 병렬 처리 표지 (IOThread 상단 여백)
d.t(740, 276, "C3 병렬 처리", 13, OK, KR, "middle", 600)
d.tone(676, 288, 128, 60, OK, 6, "14", 1.2)
d.t(740, 314, "IOThread", 13, INK, MONO, "middle", 600)
d.t(740, 334, "AioContext", 11, MUTED, MONO)

d.tone(844, 288, 128, 60, WARN, 6, "14", 1.2)
d.t(908, 314, "메인 루프 · BQL", 13, INK, KR, "middle", 600)
d.t(908, 334, "bql_lock · QMP", 11, MUTED, MONO)

d.box(676, 392, 296, 60, PAPER2, RULE, 1.0, 6)
d.t(824, 418, "QOM · 프로세스 격리", 13, INK, KR, "middle", 600)
d.t(824, 438, "VM당 1 프로세스", 13, MUTED, KR)

# 4. 범례
d.legend(
    492,
    [
        ("A·C 커널 처리 · 우회", OK),
        ("B 유저공간 복귀 · BQL", WARN),
        ("경계 인터페이스", ACC),
        ("게스트 · vCPU", INFO),
    ],
)

d.save("02-01.kvm-qemu-split.svg")
