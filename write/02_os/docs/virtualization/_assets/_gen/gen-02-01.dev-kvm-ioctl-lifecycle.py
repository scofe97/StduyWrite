# 타입 스펙: type-sequence
"""02-01. /dev/kvm 3단계 fd 계층과 ioctl 생명주기."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import Seq, INK, MUTED, ACC, OK, WARN, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KvmSeq(Seq):
    """한글·영문 폰트 분기와 레인 간격 중앙 라벨 배치를 지원하는 Seq 서브클래스."""

    def lanes_custom(self, names, xs, y0=100, lane_w=168):
        self.LX = {}
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 44, "#161B22", "rgba(191,192,192,0.22)", 1.0)
            self.t(x, y0 + 20, nm, 13, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 36, sub, 12, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 44
        return self.LX

    def act(self, lane, y1, y2):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}10" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def call(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d_dir = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d_dir} {y} L {x2 - 10 * d_dir} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        fam = KR if has_kr(label) else MONO
        sz = 12 if has_kr(label) else 11
        self.t(mx, y - 8, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if has_kr(sub) else MONO
            self.t(mx, y + 16, sub, 12 if has_kr(sub) else 11, MUTED, sfam, "middle")


W, H = 940, 788
s = KvmSeq(
    W,
    H,
    "DEV-KVM IOCTL LIFECYCLE",
    "/dev/kvm 3단계 fd 생성과 ioctl 호출 순서",
    "QEMU가 /dev/kvm 시스템 fd, VM fd, vCPU fd를 순서대로 열고 KVM_GET_VCPU_MMAP_SIZE를 시스템 fd에 호출한 뒤 struct kvm_run mmap과 레지스터 초기화(x86 기준)·KVM_RUN으로 진입하는 흐름.",
    "시스템 fd → VM fd → vCPU fd 순으로 문맥을 열고, KVM_GET_VCPU_MMAP_SIZE는 시스템 fd에 호출",
)

xs = [116, 360, 604, 836]
s.lanes_custom(
    [
        ("QEMU", "VMM"),
        ("/dev/kvm", "시스템 fd"),
        ("VM fd", "vm_fd"),
        ("vCPU fd", "vcpu_fd"),
    ],
    xs,
    y0=100,
    lane_w=168,
)
s.rails(712)

# Activation bars
s.act("QEMU", 160, 700)
s.act("/dev/kvm", 164, 320)
s.act("VM fd", 348, 480)
s.act("/dev/kvm", 508, 568)
s.act("vCPU fd", 596, 700)

# 각 레인 사이 빈 공간 중앙 좌표 (다른 라이프라인과 겹치지 않게 고정)
G01 = 238
G12 = 482
G23 = 720

# 1~5: 시스템 fd 단계 (open 녹색 통일, kvm_fd 점선 반환 통일)
s.call("QEMU", "/dev/kvm", 'open("/dev/kvm")', 172, OK, "ok", lx=G01)
s.call("/dev/kvm", "QEMU", "kvm_fd", 200, OK, "ok", dash="4 3", lx=G01)
s.call("QEMU", "/dev/kvm", "KVM_GET_API_VERSION", 240, INFO, "info", sub="12", lx=G01)
s.call("QEMU", "/dev/kvm", "KVM_CREATE_VM", 284, OK, "ok", lx=G01)
s.call("/dev/kvm", "QEMU", "vm_fd", 312, OK, "ok", dash="4 3", lx=G01)

# 6~9: VM fd 단계 (KVM_CREATE_IRQCHIP vCPU 생성 전 (x86) 제약 표기)
s.call("QEMU", "VM fd", "KVM_SET_USER_MEMORY_REGION", 356, INFO, "info", sub="GPA ↔ HVA", lx=G12)
s.call("QEMU", "VM fd", "KVM_CREATE_IRQCHIP", 404, INFO, "info", sub="vCPU 생성 전 (x86)", lx=G12)
s.call("QEMU", "VM fd", "KVM_CREATE_VCPU", 448, OK, "ok", lx=G12)
s.call("VM fd", "QEMU", "vcpu_fd", 476, OK, "ok", dash="4 3", lx=G12)

# 10~11: 시스템 fd 호출 주의 (KVM_GET_VCPU_MMAP_SIZE + mmap_sz 점선 반환, 충분한 수직 간격)
s.call("QEMU", "/dev/kvm", "KVM_GET_VCPU_MMAP_SIZE", 516, WARN, "warn", sub="시스템 fd 호출", lx=G01)
s.call("/dev/kvm", "QEMU", "mmap_sz", 560, WARN, "warn", dash="4 3", lx=G01)

# 12~14: vCPU fd 단계 + focal KVM_RUN (x86 기준·ARM64 ONE_REG 부제 표기)
s.call("QEMU", "vCPU fd", "mmap(kvm_run)", 604, INFO, "info", sub="공유", lx=G23)
s.call("QEMU", "vCPU fd", "KVM_SET_SREGS·REGS", 652, INFO, "info", sub="x86 (ARM64: ONE_REG)", lx=G23)
s.call("QEMU", "vCPU fd", "KVM_RUN", 696, ACC, "acc", sub="진입", lx=G23)

s.legend(
    732,
    [
        ("fd 생성 · 반환", OK),
        ("설정 · 매핑", INFO),
        ("시스템 fd 주의", WARN),
        ("실행 루프 진입", ACC),
    ],
)

s.save("02-01.dev-kvm-ioctl-lifecycle.svg")
