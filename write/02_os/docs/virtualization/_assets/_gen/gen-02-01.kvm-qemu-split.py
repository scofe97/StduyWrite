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
    "Guest(VMX Non-Root)의 세 시작 요청(A1 HLT*·EPT 폴트, B1 디스크 PIO·MMIO, C1 virtio kick)이 커널 KVM(kvm.ko·io_bus, /dev/kvm, in-kernel irqchip)과 유저공간 QEMU(vCPU, 디바이스 모델, BQL, IOThread)로 갈라지는 경로.",
    "A 커널 fast-path(*인커널 irqchip 시), B heavy exit·BQL, C kvm.ko io_bus·ioeventfd·IOThread 우회 경로",
)


def trigger_card(x, y, w, h, badge, label, color):
    """GUEST 구역 시작 요청 카드 (뱃지와 텍스트·테두리 여백 >8px)."""
    d.tone(x, y, w, h, color, 6, "14", 1.1)
    d.o.append(
        f'<rect x="{x + 10}" y="{y + 10}" width="24" height="20" rx="10" '
        f'fill="{color}28" stroke="{color}" stroke-width="1.1"/>'
    )
    d.t(x + 22, y + 24, badge, 11, color, MONO, "middle", 700)
    d.t(x + 44, y + 25, label, 12, INK, KR, "start", 600)


# 1. 3개 신뢰·권한 영역 (좌 → 우, 4의 배수 좌표)
d.zone(12, 104, 188, 364, "GUEST", 12, MUTED)
d.zone(308, 104, 264, 364, "KERNEL·KVM", 12, MUTED)
d.zone(668, 104, 320, 364, "QEMU", 12, MUTED)

# 2. 연결선 (노드 뒤에 그려 z-order 유지, 전부 직각 · 무교차 · 범례 1:1 일치)
# 경로 A (녹색 OK): A2 VM Exit (A1 → kvm.ko), A3 fast-path 재진입 (kvm.ko → Guest OS)
d.arrow([(320, 152), (192, 152)], OK, "ok", 1.5)
d.t(256, 140, "A3 fast", 11, OK, MONO, "middle", 600)

d.arrow([(192, 208), (320, 208)], OK, "ok", 1.5)
d.t(256, 196, "A2 Exit", 11, OK, MONO, "middle", 600)

# 경로 B (노랑 WARN): B2 VM Exit (B1 → kvm.ko)
d.arrow([(192, 256), (320, 256)], WARN, "warn", 1.5)
d.t(256, 244, "B2 Exit", 11, WARN, MONO, "middle", 600)

# 경로 C (녹색 OK): C1 virtio kick → kvm.ko(VM Exit · io_bus)
d.arrow([(192, 304), (320, 304)], OK, "ok", 1.5)
d.t(256, 292, "Exit", 11, OK, MONO, "middle", 600)

# 경로 A·C 완료: A4 IRQ 주입 (in-kernel irqchip → Guest IRQ 수신·처리, 비동기 알림 점선)
d.arrow([(320, 420), (192, 420)], OK, "ok", 1.4, dash="4 3")
d.t(256, 408, "A4 IRQ 주입", 12, OK, KR, "middle", 600)

# 경로 B 복귀 (점선): kvm.ko → /dev/kvm (B3) → vCPU 스레드 (B3 heavy)
d.arrow([(428, 160), (476, 160)], WARN, "warn", 1.4, dash="4 3")
d.t(452, 148, "B3", 11, WARN, MONO, "middle", 600)
d.arrow([(560, 160), (680, 160)], WARN, "warn", 1.4, dash="4 3")
d.t(620, 148, "B3 heavy", 11, WARN, MONO, "middle", 600)

# 경로 B 재진입 (실선): vCPU 스레드 → /dev/kvm (B6 KVM_RUN) → kvm.ko (B6)
d.arrow([(680, 196), (560, 196)], WARN, "warn", 1.5)
d.t(620, 212, "B6 KVM_RUN", 11, WARN, MONO, "middle", 600)
d.arrow([(476, 196), (428, 196)], WARN, "warn", 1.5)
d.t(452, 212, "B6", 11, WARN, MONO, "middle", 600)

# 경로 C 우회 (실선): kvm.ko(io_bus) → IOThread (C2 ioeventfd, /dev/kvm 우회)
d.arrow([(428, 304), (680, 304)], OK, "ok", 1.5)
d.t(620, 292, "C2 ioeventfd", 11, OK, MONO, "middle", 600)

# 경로 C 완료 알림 (점선): IOThread → in-kernel irqchip (C4 irqfd)
d.arrow([(680, 328), (620, 328), (620, 420), (560, 420)], OK, "ok", 1.4, dash="4 3")
d.t(620, 436, "C4 irqfd", 11, OK, MONO, "middle", 600)

# 경로 B 유저 처리 (실선): vCPU 스레드 → 디바이스 모델 (B4 장치 에뮬) → 메인 루프 (B5 BQL 잠금)
d.arrow([(780, 176), (876, 176)], WARN, "warn", 1.5)
d.t(828, 164, "B4 장치 에뮬", 12, WARN, KR, "middle", 600)
d.arrow([(928, 204), (928, 276)], WARN, "warn", 1.5)
d.t(916, 244, "B5 BQL 잠금", 12, WARN, KR, "end", 600)

# 3. 노드 상자
# Zone 1: Guest
d.tone(20, 128, 172, 48, INFO, 6, "14", 1.2)
d.t(106, 156, "Guest OS", 13, INK, MONO, "middle", 600)

trigger_card(20, 188, 172, 40, "A1", "HLT*·EPT", OK)
trigger_card(20, 236, 172, 40, "B1", "PIO·MMIO", WARN)
trigger_card(20, 284, 172, 40, "C1", "virtio kick", OK)

d.box(20, 392, 172, 60, PAPER2, RULE, 1.0, 6)
d.t(106, 416, "IRQ 수신·처리", 12, INK, KR, "middle", 600)
d.t(106, 436, "vCPU 핸들러", 12, MUTED, KR)

# Zone 2: Host Kernel KVM
d.tone(320, 128, 108, 204, OK, 6, "14", 1.2)
d.t(374, 160, "kvm.ko", 13, INK, MONO, "middle", 600)
d.t(374, 184, "VT-x·AMD-V", 11, MUTED, MONO)
d.t(374, 204, "EPT·NPT", 11, MUTED, MONO)
d.line(332, 276, 416, 276, RULE, 0.8, "3 3")
d.t(374, 308, "io_bus", 11, OK, MONO, "middle", 600)

# Focal 1곳: /dev/kvm
d.tone(476, 144, 84, 104, ACC, 6, "14", 1.4)
d.t(518, 188, "/dev/kvm", 12, INK, MONO, "middle", 600)
d.t(518, 212, "kvm_run", 11, ACC, MONO)

d.tone(320, 392, 240, 60, OK, 6, "14", 1.2)
d.t(440, 416, "in-kernel irqchip", 12, INK, MONO, "middle", 600)
d.t(440, 436, "APIC·타이머", 12, MUTED, KR)

# Zone 3: Userspace QEMU
d.tone(680, 144, 100, 60, INFO, 6, "14", 1.2)
d.t(730, 178, "vCPU 스레드", 12, INK, KR, "middle", 600)

d.tone(876, 144, 100, 60, WARN, 6, "14", 1.2)
d.t(926, 178, "디바이스 모델", 12, INK, KR, "middle", 600)

d.tone(680, 276, 100, 68, OK, 6, "14", 1.2)
d.t(730, 296, "IOThread", 12, INK, MONO, "middle", 600)
d.t(730, 316, "AioContext", 11, MUTED, MONO)
d.t(730, 336, "C3 병렬", 12, OK, KR, "middle", 600)

d.tone(876, 276, 100, 68, WARN, 6, "14", 1.2)
d.t(926, 304, "메인 루프", 12, INK, KR, "middle", 600)
d.t(926, 326, "bql_lock", 11, MUTED, MONO)

d.box(680, 392, 296, 60, PAPER2, RULE, 1.0, 6)
d.t(828, 426, "QOM · 격리", 13, INK, KR, "middle", 600)

# 4. 범례 (색상 + 실선/점선 구분 1:1 일치)
d.legend(
    496,
    [
        ("A·C 커널·우회", OK),
        ("B 유저·BQL", WARN),
        ("경계", ACC),
        ("게스트·vCPU", INFO),
    ],
)
d.line(628, 514, 652, 514, MUTED, 1.5)
d.t(660, 518, "실선 요청·진입", 11, MUTED, KR, "start")
d.line(756, 514, 780, 514, MUTED, 1.5, "4 3")
d.t(788, 518, "점선 복귀·알림", 11, MUTED, KR, "start")

d.save("02-01.kvm-qemu-split.svg")
