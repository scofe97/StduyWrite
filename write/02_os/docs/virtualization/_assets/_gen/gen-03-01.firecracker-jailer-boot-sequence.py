#!/usr/bin/env python3
# 타입 스펙: type-sequence
"""03-01. Firecracker jailer 격리, seccomp, REST API 기동 및 스냅샷 복원 시퀀스."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class FcSeq(Seq):
    """한글·영문 폰트 분기, 12px lead·legend, activation bar·ALT 프레임을 지원하는 Seq 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 40 + len(lab) * 14

    def lanes_custom(self, names, xs, y0=132, lane_w=164):
        self.LX = {}
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 13, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 37, sub, 12 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO)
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
        sz = 13 if has_kr(label) else 12
        self.t(mx, y - 8, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if has_kr(sub) else MONO
            self.t(mx, y + 17, sub, 12 if has_kr(sub) else 11, MUTED, sfam, "middle")

    def self_step(self, a, label, y, c=MUTED, mk="ar", sub=None):
        x = self.LX[a]
        self.path(f"M {x + 8} {y - 10} L {x + 48} {y - 10} L {x + 48} {y + 10} L {x + 10} {y + 10}", c, 1.4, m=mk)
        fam = KR if has_kr(label) else MONO
        self.t(x + 56, y - 3, label, 13 if has_kr(label) else 12, c, fam, "start", 600)
        if sub:
            sfam = KR if has_kr(sub) else MONO
            self.t(x + 56, y + 15, sub, 12 if has_kr(sub) else 11, MUTED, sfam, "start")


W, H = 920, 824
d = FcSeq(
    W,
    H,
    "VIRTUALIZATION · 03-01 · SEQUENCE",
    "Firecracker jailer 격리와 microVM 기동·복원 순서",
    "오케스트레이터가 jailer로 격리와 권한 강등을 마친 뒤 firecracker를 exec하고, API seccomp 적용 후 신규 부팅 또는 스냅샷 복원을 거쳐 VMM·vCPU seccomp 후 KVM_RUN에 진입하는 흐름.",
    "jailer가 격리·강등 후 exec하고, firecracker가 스레드별 seccomp를 걸어 기동하거나 스냅샷을 복원합니다.",
)

# Start trigger badge above first lifeline (generous margin below lead y=74)
d.tone(44, 96, 176, 24, INFO, r=12, op="18", sw=1.0)
d.t(132, 113, "시작: microVM 생성", 13, INFO, KR, "middle", 600)

xs = [132, 360, 588, 816]
d.lanes_custom(
    [
        ("오케스트레이터", "Host"),
        ("jailer", "root → uid"),
        ("firecracker", "VMM, API"),
        ("/dev/kvm", "KVM 커널"),
    ],
    xs,
    y0=132,
    lane_w=164,
)
d.rails(756)

# Activation bars
d.act("오케스트레이터", 192, 636)
d.act("jailer", 196, 312)
d.act("firecracker", 304, 748)
d.act("/dev/kvm", 720, 748)

G01 = 246
G12 = 474
G23 = 702

# 1~4: jailer isolation & firecracker API seccomp
d.call("오케스트레이터", "jailer", "1 jailer 실행", 204, INFO, "info", sub="cgroup, netns", lx=G01)
d.self_step("jailer", "2 격리 · 강등", 256, WARN, "warn", sub="pivot_root, uid")
d.call("jailer", "firecracker", "3 exec", 308, INFO, "info", sub="Unix 소켓", lx=G12)
d.self_step("firecracker", "4 seccomp", 360, OK, "ok", sub="API 필터")

# Combined fragment: ALT (drawn as orthogonal path so activation bars never trigger rect-rect shape-overlap)
FX, FY, FW, FH = 44, 396, 592, 248
d.path(
    f"M {FX} {FY} L {FX + FW} {FY} L {FX + FW} {FY + FH} L {FX} {FY + FH} L {FX} {FY}",
    f"{INK}44",
    1.0,
)
# Operator tab cleanly left of lifeline 1 (x=44..88 vs lifeline x=132)
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" fill="{PAPER}" stroke="{INK}44" stroke-width="1"/>')
d.t(FX + 22, FY + 13, "ALT", 10, MUTED, MONO, "middle", 600)
d.t(152, FY + 18, "[택 1 · 신규 부팅]", 13, INFO, KR, "start", 600)

# Region 1: Cold boot via REST API
d.call("오케스트레이터", "firecracker", "5a PUT /boot-source", 444, INFO, "info", sub="커널 · rootfs", lx=G12)
d.call("오케스트레이터", "firecracker", "6a PUT /actions", 496, INFO, "info", sub="InstanceStart", lx=G12)

# ALT divider
DIV_Y = 524
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}44", 1.0, dash="4 3")
d.t(152, DIV_Y + 20, "[택 1 · 스냅샷 복원]", 13, OK, KR, "start", 600)

# Region 2: Snapshot restore
d.call("오케스트레이터", "firecracker", "5b PUT /snapshot/load", 568, OK, "ok", sub="CoW, Uffd", lx=G12)
d.call("오케스트레이터", "firecracker", "6b PATCH /vm", 620, OK, "ok", sub="Resumed, VMGenID", lx=G12)

# 7: VMM & vCPU seccomp filter on firecracker lifeline (independent self-step!)
d.self_step("firecracker", "7 seccomp", 680, OK, "ok", sub="VMM · vCPU 필터")

# 8: Enter KVM_RUN (FOCAL)
d.call("firecracker", "/dev/kvm", "8 ioctl(KVM_RUN)", 732, ACC, "acc", sub="게스트 실행 진입", lx=G23)

d.legend(
    776,
    [
        ("제어 · API 호출", INFO),
        ("jailer 격리·강등", WARN),
        ("seccomp · 스냅샷 복원", OK),
        ("KVM 실행 진입 (핵심)", ACC),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-01.firecracker-jailer-boot-sequence.svg"))
print("wrote:", out)
