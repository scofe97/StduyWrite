# 타입 스펙: type-flowchart
"""02-01. vCPU KVM_RUN 루프와 커널 fast-path · 유저공간 복귀 분기."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 608
d = D(
    W,
    H,
    "VCPU KVM_RUN LOOP",
    "KVM_RUN 실행 루프와 VM Exit 처리 분기",
    "Ring 3(유저공간) vCPU 스레드가 1 ioctl(KVM_RUN)으로 VMX Root Ring 0(커널 KVM)에 진입해 2 VM Entry(x86 VMLAUNCH·VMRESUME) → 3 Guest 실행(VMX Non-Root) → 4 VM Exit을 거쳐 커널 fast-path(4a EPT·irqchip·HLT 수면* 후 재진입)와 heavy exit(4b KVM_EXIT_IO·MMIO → 5 QEMU 장치 에뮬 → 1 재호출 또는 SHUTDOWN 종료)로 갈라지는 순서도.",
    "커널 fast-path(4a)는 VMX Root 안에서 재진입하고, heavy exit(4b→5)만 Ring 3 QEMU 복귀 후 재호출 또는 종료",
)


def step_badge(x, y, txt, color):
    """단계 번호 뱃지 (상자 테두리에서 10px 위, 주변 글자·선과 >8px 여백)."""
    w = 24 if len(txt) == 1 else 28
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="9" '
        f'fill="{color}24" stroke="{color}" stroke-width="1.1"/>'
    )
    d.t(x + w / 2, y + 13, txt, 11, color, MONO, "middle", 700)


# 0. Ring 3 (유저공간) / VMX Root Ring 0 · Guest Non-Root 얇은 수직 경계선
d.line(264, 96, 264, 548, RULE, 1.0, "4 4")
d.t(252, 108, "Ring 3 유저", 12, MUTED, KR, "end", 600)
d.t(276, 108, "VMX Root Ring 0 / Guest Non-Root", 12, MUTED, MONO, "start", 600)

# 1. 연결선 먼저 그리기 (전부 직각 경로)
# 시작 요청 → 1 ioctl(KVM_RUN)
d.arrow([(140, 160), (140, 196)], INFO, "info", 1.5)

# 5 QEMU 장치 에뮬 → 1 ioctl(KVM_RUN) 재호출
d.arrow([(48, 462), (20, 462), (20, 226), (48, 226)], INFO, "info", 1.5)
d.t(30, 348, "1 재호출", 12, INFO, KR, "start", 600)

# 5 QEMU 장치 에뮬 → SHUTDOWN 종료 (짧은 점선 출구)
d.arrow([(140, 492), (140, 524)], MUTED, "ar", 1.4, dash="4 3")

# 1 ioctl(KVM_RUN) → Merge Dot (292, 226) → 2 VM Entry
d.arrow([(228, 226), (288, 226)], INFO, "info", 1.5)
d.arrow([(296, 226), (324, 226)], OK, "ok", 1.5)

# 2 VM Entry → 3 Guest 실행 → 4 VM Exit
d.arrow([(528, 226), (564, 226)], OK, "ok", 1.5)
d.arrow([(712, 226), (748, 226)], MUTED, "ar", 1.5)

# 4 VM Exit → Decision Diamond
d.arrow([(836, 256), (836, 296)], MUTED, "ar", 1.5)

# Diamond (예: 왼쪽) → 4a 커널 처리 → Merge Dot (292, 226)
d.arrow([(740, 340), (664, 340)], OK, "ok", 1.5)
d.t(702, 330, "예(fast)", 12, OK, KR, "middle", 600)
d.arrow([(420, 340), (292, 340), (292, 230)], OK, "ok", 1.5)
d.t(302, 296, "재진입", 12, OK, KR, "start", 600)

# Diamond (아니오: 아래) → 4b struct kvm_run 기록 → 5 QEMU 장치 에뮬
d.arrow([(836, 384), (836, 432)], WARN, "warn", 1.5)
d.t(848, 412, "아니오(heavy)", 12, WARN, KR, "start", 600)
d.arrow([(648, 462), (236, 462)], WARN, "warn", 1.5)
d.t(448, 452, "KVM_RUN 반환", 12, WARN, KR, "middle", 600)

# 2. 노드 도형 (Flowchart 규약: Oval 시작/종료, Rect 단계, Diamond 분기, Dot 합류)
# Start Oval (시작 요청 트리거)
d.tone(48, 120, 184, 40, INFO, 20, "14", 1.3)
d.t(140, 145, "vCPU 실행 시작", 13, INK, KR, "middle", 600)

# Merge Dot (fast-path 합류)
d.o.append(f'<circle cx="292" cy="226" r="4" fill="{INK}"/>')

# Step 1: ioctl(KVM_RUN)
step_badge(52, 168, "1", INFO)
d.tone(48, 196, 180, 60, INFO, 6, "14", 1.2)
d.t(138, 222, "ioctl(KVM_RUN)", 12, INK, MONO, "middle", 600)
d.t(138, 242, "vcpu_fd", 11, MUTED, MONO)

# Step 2: VM Entry (x86 VMLAUNCH · VMRESUME 동기화)
step_badge(328, 168, "2", OK)
d.tone(324, 196, 204, 60, OK, 6, "14", 1.2)
d.t(426, 222, "VM Entry", 13, INK, MONO, "middle", 600)
d.t(426, 242, "VMLAUNCH · VMRESUME (x86)", 11, MUTED, MONO)

# Step 3: Guest 실행
step_badge(568, 168, "3", INFO)
d.tone(564, 196, 148, 60, INFO, 6, "14", 1.2)
d.t(638, 222, "Guest 실행", 13, INK, KR, "middle", 600)
d.t(638, 242, "VMX Non-Root", 11, MUTED, MONO)

# Step 4: VM Exit (중립 색: 분기 전 공통 전환 지점)
step_badge(752, 168, "4", MUTED)
d.box(748, 196, 176, 60, PAPER2, MUTED, 1.2, 6)
d.t(836, 222, "VM Exit", 13, INK, MONO, "middle", 600)
d.t(836, 242, "KVM 핸들러", 12, MUTED, KR)

# Decision Diamond (Focal 1곳: ACC)
cx, cy, hw, hh = 836, 340, 96, 44
d.o.append(
    f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
    f'fill="{ACC}14" stroke="{ACC}" stroke-width="1.4"/>'
)
d.t(cx, cy - 2, "커널 fast-path?", 12, INK, KR, "middle", 600)
d.t(cx, cy + 16, "단독 처리", 12, ACC, KR)

# Step 4a: 커널 처리 (fast-path, HLT 수면* 조건 명시)
step_badge(424, 282, "4a", OK)
d.tone(420, 310, 244, 60, OK, 6, "14", 1.2)
d.t(542, 336, "커널 처리", 13, INK, KR, "middle", 600)
d.t(542, 356, "EPT·irqchip·HLT(수면*)", 11, MUTED, KR)
d.t(542, 388, "*인커널 irqchip", 12, MUTED, KR)

# Step 4b: struct kvm_run 기록 (heavy exit)
step_badge(652, 404, "4b", WARN)
d.tone(648, 432, 276, 60, WARN, 6, "14", 1.2)
d.t(786, 458, "kvm_run->exit_reason", 12, INK, MONO, "middle", 600)
d.t(786, 478, "KVM_EXIT_IO·MMIO", 11, MUTED, MONO)

# Step 5: QEMU 장치 에뮬
step_badge(52, 404, "5", WARN)
d.tone(48, 432, 188, 60, WARN, 6, "14", 1.2)
d.t(142, 466, "QEMU 장치 에뮬", 13, INK, KR, "middle", 600)

# Terminal Pill: SHUTDOWN 종료
d.box(48, 524, 188, 32, PAPER2, MUTED, 1.1, 16)
d.t(142, 544, "SHUTDOWN 종료", 12, MUTED, KR, "middle", 600)

# 3. 범례
d.legend(
    564,
    [
        ("커널 fast-path", OK),
        ("유저공간 복귀", WARN),
        ("분기 판단", ACC),
        ("vCPU · 게스트", INFO),
    ],
)

d.save("02-01.vcpu-kvm-run-loop.svg")
