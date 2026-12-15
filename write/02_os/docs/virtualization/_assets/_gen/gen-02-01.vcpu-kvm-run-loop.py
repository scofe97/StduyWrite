# 타입 스펙: type-flowchart
"""02-01. vCPU KVM_RUN 루프와 커널 fast-path · 유저공간 복귀 분기."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, INK, MUTED, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 504
d = D(
    W,
    H,
    "VCPU KVM_RUN LOOP",
    "KVM_RUN 실행 루프와 VM Exit 처리 분기",
    "vCPU 스레드가 ioctl(vcpu_fd, KVM_RUN)으로 VM Entry해 게스트를 실행하고, VM Exit 시 커널 fast-path 재진입과 struct kvm_run 유저공간 복귀로 갈라지는 순서도.",
    "커널 fast-path는 KVM_RUN 반환 없이 재진입하고, heavy exit만 struct kvm_run으로 QEMU에 복귀",
)

# 1. 연결선 먼저 그리기 (전부 직각 경로)
# QEMU 루프 복귀 → ioctl(KVM_RUN)
d.arrow([(268, 392), (40, 392), (40, 152), (68, 152)], INFO, "info", 1.5)
d.t(52, 276, "재호출", 12, INFO, KR, "start", 600)

# ioctl(KVM_RUN) → Merge Dot (268, 152) → VM Entry
d.arrow([(232, 152), (264, 152)], INFO, "info", 1.5)
d.arrow([(272, 152), (304, 152)], OK, "ok", 1.5)

# VM Entry → Guest 실행 → VM Exit
d.arrow([(476, 152), (516, 152)], OK, "ok", 1.5)
d.arrow([(668, 152), (708, 152)], WARN, "warn", 1.5)

# VM Exit → Decision Diamond
d.arrow([(788, 180), (788, 224)], WARN, "warn", 1.5)

# Diamond (예: 왼쪽) → 커널 내부 처리 → Merge Dot (268, 152)
d.arrow([(696, 268), (588, 268)], OK, "ok", 1.5)
d.t(642, 258, "예 (fast)", 12, OK, KR, "middle", 600)
d.arrow([(356, 268), (268, 268), (268, 156)], OK, "ok", 1.5)
d.t(256, 220, "커널 안 재진입", 12, OK, KR, "end", 600)

# Diamond (아니오: 아래) → struct kvm_run 기록 → QEMU 장치 처리
d.arrow([(788, 312), (788, 364)], WARN, "warn", 1.5)
d.t(776, 344, "아니오 (heavy)", 12, WARN, KR, "end", 600)
d.arrow([(636, 392), (528, 392)], WARN, "warn", 1.5)
d.t(582, 382, "KVM_RUN 반환", 11, WARN, KR, "middle", 600)

# 2. 노드 도형 (Flowchart 규약: Oval 시작/진입, Rect 단계, Diamond 분기, Dot 합류)
# Merge Dot (fast-path 합류)
d.o.append(f'<circle cx="268" cy="152" r="4" fill="{INK}"/>')

# Start/Loop Entry Oval: ioctl(KVM_RUN)
d.tone(68, 128, 164, 48, INFO, 24, "14", 1.2)
d.t(150, 148, "ioctl(KVM_RUN)", 12, INK, MONO, "middle", 600)
d.t(150, 166, "vcpu_fd 진입", 12, MUTED, KR)

# Step: VM Entry
d.tone(304, 124, 172, 56, OK, 6, "14", 1.2)
d.t(390, 148, "VM Entry", 13, INK, MONO, "middle", 600)
d.t(390, 168, "VMLAUNCH · RESUME", 11, MUTED, MONO)

# Step: Guest 실행
d.tone(516, 124, 152, 56, INFO, 6, "14", 1.2)
d.t(592, 148, "Guest 실행", 13, INK, KR, "middle", 600)
d.t(592, 168, "VMX Non-Root", 11, MUTED, MONO)

# Step: VM Exit
d.tone(708, 124, 160, 56, WARN, 6, "14", 1.2)
d.t(788, 148, "VM Exit", 13, INK, MONO, "middle", 600)
d.t(788, 168, "KVM 핸들러", 12, MUTED, KR)

# Decision Diamond (Focal 1곳: ACC)
cx, cy, hw, hh = 788, 268, 92, 44
d.o.append(
    f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
    f'fill="{ACC}14" stroke="{ACC}" stroke-width="1.4"/>'
)
d.t(cx, cy - 2, "커널 fast-path?", 12, INK, KR, "middle", 600)
d.t(cx, cy + 16, "커널 단독 처리", 12, ACC, KR)

# Step: 커널 내부 처리 (fast-path)
d.tone(356, 240, 232, 56, OK, 6, "14", 1.2)
d.t(472, 264, "커널 내부 처리", 13, INK, KR, "middle", 600)
d.t(472, 284, "EPT · irqchip · HLT", 11, MUTED, MONO)

# Step: struct kvm_run 기록 (heavy exit)
d.tone(636, 364, 252, 56, WARN, 6, "14", 1.2)
d.t(762, 388, "kvm_run->exit_reason", 12, INK, MONO, "middle", 600)
d.t(762, 408, "KVM_EXIT_IO · MMIO · SHUTDOWN", 11, MUTED, MONO)

# Step: QEMU 디바이스 처리
d.tone(268, 364, 260, 56, WARN, 6, "14", 1.2)
d.t(398, 388, "QEMU 디바이스 처리", 13, INK, KR, "middle", 600)
d.t(398, 408, "장치 에뮬 · 결과 기록", 12, MUTED, KR)

# 3. 범례
d.legend(
    444,
    [
        ("커널 fast-path", OK),
        ("유저공간 복귀", WARN),
        ("분기 판단", ACC),
        ("vCPU · 게스트", INFO),
    ],
)

d.save("02-01.vcpu-kvm-run-loop.svg")
