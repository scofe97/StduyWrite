# 타입 스펙: type-sequence
# Non-Root 게스트 → CPU·VMCS → Root VMM/KVM 의 VM Exit 및 VMRESUME 왕복 시퀀스
import sys
sys.path.insert(0, ".")
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """Seq 의 한글 라벨/서브라벨에 KR 폰트를 적용하고 activation bar 를 지원한다."""

    def lanes(self, names, y0=104, lane_w=192):
        self.LX = {}
        n = len(names)
        span = (self.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 13, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 37, sub, 11, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 44
        return self.LX

    def act(self, a, y1, y2, c=MUTED):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" fill="{INK}12" stroke="{c}" stroke-width="0.9"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 10 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        self.t(mx, y - 9, label, 13, c, KR if has_kr(label) else MONO, "middle", 600)
        if sub:
            self.t(mx, y + 17, sub, 12, MUTED, KR if has_kr(sub) else MONO)

    def state(self, a, txt, y, c):
        x = self.LX[a]
        kr = has_kr(txt)
        w = len(txt) * (12.0 if kr else 7.8) + 24
        self.o.append(
            f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(x, y + 4, txt, 13, c, KR if kr else MONO, "middle", 600)


W, H = 960, 568
s = KrSeq(
    W,
    H,
    "VMX SEQUENCE · 01-01",
    "VM Exit·Entry 왕복 흐름",
    "게스트가 CPUID(10) 또는 HLT(12)를 실행할 때 CPU 와 VMCS 를 거쳐 VMM(Root Ring 0)이 처리하고 VMRESUME 로 복귀하는 시퀀스",
    "게스트의 CPUID(10)·HLT(12) 실행부터 VMCS 저장, VMM 에뮬레이션, VMRESUME 복귀까지 5단계입니다.",
)

s.lanes(
    [
        ("게스트 앱", "Non-Root Ring 3"),
        ("게스트 OS", "Non-Root Ring 0"),
        ("CPU · VMCS", "6개 영역"),
        ("VMM / KVM", "Root Ring 0"),
    ],
    y0=104,
    lane_w=192,
)
s.rails(504)

# Activation bars (레인 위 제어권 구간, state 칩 y=252..276 과 겹치지 않게 분할)
s.act("게스트 OS", 176, 232, OK)
s.act("CPU · VMCS", 220, 244, WARN)
s.act("CPU · VMCS", 284, 488, WARN)
s.act("VMM / KVM", 296, 444, INFO)
s.act("게스트 OS", 472, 496, OK)

# 1. 게스트 실행
s.msg("게스트 앱", "게스트 OS", "직접 실행", 184, c=OK, mk="ok", sub="일반 연산 · syscall")

# 2. VM Exit 발생
s.msg("게스트 OS", "CPU · VMCS", "CPUID(10) · HLT(12)", 224, c=WARN, mk="warn", sub="VM Exit 발생")

# 3. CPU → VMCS 상태 저장 (칩) → VMM 전환
s.state("CPU · VMCS", "Guest-state 저장", 264, INFO)
s.msg("CPU · VMCS", "VMM / KVM", "Host-state 적재", 304, c=WARN, mk="warn", sub="Exit Reason 기록")

# 4. VMM 판독·에뮬레이션·RIP 전진
s.msg("VMM / KVM", "CPU · VMCS", "VMREAD · 에뮬레이션", 348, c=INFO, mk="info", sub="I/O(30) 시 유저 VMM")
s.msg("VMM / KVM", "CPU · VMCS", "VMWRITE RIP", 392, c=INFO, mk="info", sub="다음 명령 전진")

# 5. VMRESUME (focal) → VM Entry (dashed return)
s.msg("VMM / KVM", "CPU · VMCS", "VMRESUME", 436, c=ACC, mk="acc", sub="VM Entry 요청")
s.msg("CPU · VMCS", "게스트 OS", "Guest-state 복원", 480, c=OK, mk="ok", dash="5 3", sub="Non-Root 재개")

s.legend(
    516,
    [
        ("직접 실행·재개", OK),
        ("VM Exit 전환", WARN),
        ("VMCS 읽기·쓰기", INFO),
        ("VMRESUME (핵심)", ACC),
    ],
)

s.save("01-01.vmx-exit-entry.svg")
