#!/usr/bin/env python3
# 타입 스펙: type-sequence
# 같은 open() 시스템 콜이 (a) 컨테이너 프로세스에서는 호스트 커널로 바로 가고,
# (b) VM 안 프로세스에서는 게스트 커널이 처리하다 가상 장치 레지스터 접근(virtio kick 의 MMIO 쓰기)에서만 VM exit 으로 KVM 에 닿는 경로.
# 축약: 두 시나리오를 한 시간축 위에 나란히 둔다(레인 5개). 조건 분기는 opt 프레임 하나로 표시한다.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 496
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · SEQUENCE",
    "같은 open() 이 컨테이너와 VM 에서 닿는 곳",
    "컨테이너 프로세스의 open() 은 호스트 커널이 바로 처리하고, VM 안 프로세스의 open() 은 게스트 커널이 처리하다 가상 장치 레지스터 접근에서만 VM exit 으로 KVM 에 닿는 호출 경로를 시간순으로 보여 준다.",
    "화살표는 호출·반환의 방향입니다. 컨테이너 쪽에는 하이퍼바이저 레인이 없습니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


LANE_W, LANE_H, LANE_Y = 148, 44, 124
# 레인 중심 x: (a) 컨테이너 2개, (b) VM 3개
LX = {
    "cp": 96,
    "hk": 262,
    "vp": 470,
    "gk": 668,
    "kvm": 866,
}
d.zone(12, 104, 360, 340, "(a) 컨테이너", 13, INK)
d.zone(388, 104, 560, 340, "(b) VM · KVM", 13, INK)

lanes = [
    ("cp", "컨테이너 프로세스", "container"),
    ("hk", "호스트 커널", "Linux"),
    ("vp", "VM 안 프로세스", "guest app"),
    ("gk", "게스트 커널", "guest Linux"),
    ("kvm", "KVM · 호스트 커널", "kvm.ko"),
]
for key, name, sub in lanes:
    x = LX[key]
    d.box(x - LANE_W // 2, LANE_Y, LANE_W, LANE_H, PAPER2, RULE, 1.0)
    d.t(x, LANE_Y + 20, name, 12, INK, KR, "middle", 600)
    d.t(x, LANE_Y + 37, sub, 11, MUTED, MONO)
RAIL_TOP, RAIL_BOT = LANE_Y + LANE_H + 6, 432
for x in LX.values():
    d.line(x, RAIL_TOP, x, RAIL_BOT, RULE, 1.0, "3 6")


def msg(a, b, label, y, c, mk, dash=None, sub=None, sub_c=MUTED):
    x1, x2 = LX[a], LX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 10 * s} {y} L {x2 - 12 * s} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) / 2
    d.t(mx, y - 9, label, 12, c, fam_of(label), "middle", 600)
    if sub:
        d.t(mx, y + 17, sub, 11, sub_c, fam_of(sub), "middle", 400)


def selfmsg(a, label, y, c, sub=None):
    x = LX[a]
    d.path(f"M {x + 10} {y - 10} L {x + 40} {y - 10} L {x + 40} {y + 10} L {x + 13} {y + 10}", c, 1.4, m="ar")
    d.t(x + 50, y + 4, label, 11, c, fam_of(label), "start", 400)


# ---------- (a) 컨테이너 ----------
msg("cp", "hk", "open()", 208, INFO, "info", sub="SYSCALL · 같은 커널", sub_c=MUTED)
selfmsg("hk", "경로 조회", 256, MUTED)
msg("hk", "cp", "fd", 304, MUTED, "ar", dash="4 3")
d.chip(LX["cp"] + 82, 372, "하이퍼바이저 없음", OK, 11)
d.t(LX["cp"] + 82, 400, "VM exit 없음", 12, OK, KR, "middle", 600)

# ---------- (b) VM ----------
msg("vp", "gk", "open()", 208, INFO, "info", sub="SYSCALL · VM exit 없음")
selfmsg("gk", "경로 조회", 256, MUTED)
# opt 프레임: 디스크 접근이 필요할 때만
FX, FY, FW, FH = 640, 280, 280, 128
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="{INK}05" stroke="{INK}33" stroke-width="1"/>'
)
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" fill="{PAPER}" stroke="{INK}33" stroke-width="1"/>')
d.t(FX + 22, FY + 13, "OPT", 11, MUTED, MONO, "middle", 600)
d.t(FX + 54, FY + 13, "[캐시에 없어 디스크를 읽을 때]", 11, MUTED, KR, "start", 400)
msg("gk", "kvm", "VM exit", 328, ACC, "acc", sub="virtio kick · MMIO 쓰기", sub_c=ACC)
msg("kvm", "gk", "VM entry", 380, OK, "ok", dash="4 3")
msg("gk", "vp", "fd", 424, MUTED, "ar", dash="4 3")

d.legend(
    452,
    [
        ("시스템 콜", INFO),
        ("VM exit", ACC),
        ("VM entry", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.open-syscall-container-vs-vm.svg"))
print("wrote:", out)
