# 타입 스펙: type-flowchart
"""02-01. vCPU KVM_RUN 루프와 커널 fast-path · 유저공간 복귀 분기."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, INK, MUTED, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 552
d = D(
    W,
    H,
    "VCPU KVM_RUN LOOP",
    "KVM_RUN 실행 루프와 VM Exit 처리 분기",
    "vCPU 스레드 실행 시작 후 1 ioctl(KVM_RUN) → 2 VM Entry → 3 Guest 실행 → 4 VM Exit을 거쳐 커널 fast-path(4a 커널 내부 처리 후 재진입)와 heavy exit(4b kvm_run->exit_reason → 5 QEMU 디바이스 처리 → 1 재호출)로 갈라지는 순서도.",
    "커널 fast-path(4a)는 KVM_RUN 반환 없이 재진입하고, heavy exit(4b→5)만 QEMU 복귀 후 1 재호출",
)


def step_badge(x, y, txt, color):
    """단계 번호 뱃지 (상자 테두리에서 10px 위, 주변 글자·선과 >8px 여백)."""
    w = 24 if len(txt) == 1 else 28
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="9" '
        f'fill="{color}24" stroke="{color}" stroke-width="1.1"/>'
    )
    d.t(x + w / 2, y + 13, txt, 11, color, MONO, "middle", 700)


# 1. 연결선 먼저 그리기 (전부 직각 경로)
# 시작 요청 → 1 ioctl(KVM_RUN)
d.arrow([(156, 136), (156, 176)], INFO, "info", 1.5)

# 5 QEMU 디바이스 처리 → 1 ioctl(KVM_RUN) 재호출
d.arrow([(268, 442), (36, 442), (36, 206), (76, 206)], INFO, "info", 1.5)
d.t(48, 330, "1 재호출", 12, INFO, KR, "start", 600)

# 1 ioctl(KVM_RUN) → Merge Dot (272, 206) → 2 VM Entry
d.arrow([(236, 206), (268, 206)], INFO, "info", 1.5)
d.arrow([(276, 206), (308, 206)], OK, "ok", 1.5)

# 2 VM Entry → 3 Guest 실행 → 4 VM Exit
d.arrow([(472, 206), (512, 206)], OK, "ok", 1.5)
d.arrow([(664, 206), (704, 206)], WARN, "warn", 1.5)

# 4 VM Exit → Decision Diamond
d.arrow([(788, 236), (788, 276)], WARN, "warn", 1.5)

# Diamond (예: 왼쪽) → 4a 커널 내부 처리 → Merge Dot (272, 206)
d.arrow([(696, 320), (588, 320)], OK, "ok", 1.5)
d.t(642, 310, "예 (fast)", 12, OK, KR, "middle", 600)
d.arrow([(356, 320), (272, 320), (272, 210)], OK, "ok", 1.5)
d.t(260, 276, "커널 안 재진입", 12, OK, KR, "end", 600)

# Diamond (아니오: 아래) → 4b struct kvm_run 기록 → 5 QEMU 디바이스 처리
d.arrow([(788, 364), (788, 412)], WARN, "warn", 1.5)
d.t(800, 392, "아니오 (heavy)", 12, WARN, KR, "start", 600)
d.arrow([(636, 442), (528, 442)], WARN, "warn", 1.5)
d.t(582, 432, "KVM_RUN 반환", 12, WARN, KR, "middle", 600)

# 2. 노드 도형 (Flowchart 규약: Oval 시작, Rect 단계, Diamond 분기, Dot 합류)
# Start Oval (시작 요청 트리거)
d.tone(60, 96, 192, 40, INFO, 20, "14", 1.3)
d.t(156, 121, "vCPU 스레드 실행 시작", 13, INK, KR, "middle", 600)

# Merge Dot (fast-path 합류)
d.o.append(f'<circle cx="272" cy="206" r="4" fill="{INK}"/>')

# Step 1: ioctl(KVM_RUN)
step_badge(80, 148, "1", INFO)
d.tone(76, 176, 160, 60, INFO, 6, "14", 1.2)
d.t(156, 202, "ioctl(KVM_RUN)", 12, INK, MONO, "middle", 600)
d.t(156, 222, "vcpu_fd 진입", 12, MUTED, KR)

# Step 2: VM Entry
step_badge(312, 148, "2", OK)
d.tone(308, 176, 164, 60, OK, 6, "14", 1.2)
d.t(390, 202, "VM Entry", 13, INK, MONO, "middle", 600)
d.t(390, 222, "VMLAUNCH · RESUME", 11, MUTED, MONO)

# Step 3: Guest 실행
step_badge(516, 148, "3", INFO)
d.tone(512, 176, 152, 60, INFO, 6, "14", 1.2)
d.t(588, 202, "Guest 실행", 13, INK, KR, "middle", 600)
d.t(588, 222, "VMX Non-Root", 11, MUTED, MONO)

# Step 4: VM Exit
step_badge(708, 148, "4", WARN)
d.tone(704, 176, 168, 60, WARN, 6, "14", 1.2)
d.t(788, 202, "VM Exit", 13, INK, MONO, "middle", 600)
d.t(788, 222, "KVM 핸들러", 12, MUTED, KR)

# Decision Diamond (Focal 1곳: ACC)
cx, cy, hw, hh = 788, 320, 92, 44
d.o.append(
    f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
    f'fill="{ACC}14" stroke="{ACC}" stroke-width="1.4"/>'
)
d.t(cx, cy - 2, "커널 fast-path?", 12, INK, KR, "middle", 600)
d.t(cx, cy + 16, "커널 단독 처리", 12, ACC, KR)

# Step 4a: 커널 내부 처리 (fast-path)
step_badge(360, 262, "4a", OK)
d.tone(356, 290, 232, 60, OK, 6, "14", 1.2)
d.t(472, 316, "커널 내부 처리", 13, INK, KR, "middle", 600)
d.t(472, 336, "EPT · irqchip · HLT", 11, MUTED, MONO)

# Step 4b: struct kvm_run 기록 (heavy exit)
step_badge(640, 384, "4b", WARN)
d.tone(636, 412, 252, 60, WARN, 6, "14", 1.2)
d.t(762, 438, "kvm_run->exit_reason", 12, INK, MONO, "middle", 600)
d.t(762, 458, "KVM_EXIT_IO · MMIO · SHUTDOWN", 11, MUTED, MONO)

# Step 5: QEMU 디바이스 처리
step_badge(272, 384, "5", WARN)
d.tone(268, 412, 260, 60, WARN, 6, "14", 1.2)
d.t(398, 438, "QEMU 디바이스 처리", 13, INK, KR, "middle", 600)
d.t(398, 458, "장치 에뮬 · 결과 기록", 12, MUTED, KR)

# 3. 범례
d.legend(
    500,
    [
        ("커널 fast-path", OK),
        ("유저공간 복귀", WARN),
        ("분기 판단", ACC),
        ("vCPU · 게스트", INFO),
    ],
)

d.save("02-01.vcpu-kvm-run-loop.svg")
