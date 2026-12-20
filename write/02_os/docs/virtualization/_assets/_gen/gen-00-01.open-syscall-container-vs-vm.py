#!/usr/bin/env python3
# 타입 스펙: type-sequence
# 같은 open() 시스템 콜이 (a) 컨테이너 프로세스에서는 호스트 커널로 바로 가고(캐시 미스 시에도 직접 디스크 I/O),
# (b) VM 안 프로세스에서는 게스트 커널이 처리하다 캐시 미스 시 가상 장치 알림(virtio 알림)에서만 VM exit 으로 KVM 에 닿는 경로.
# 축약: 두 시나리오를 한 시간축 위에 나란히 둔다(레인 5개). 대칭 조건 분기(선택 프레임)와 A1~A4 / B1~B5 번호를 표시한다.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 580
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · SEQUENCE",
    "같은 open() 이 컨테이너와 VM 에서 닿는 곳",
    "컨테이너 프로세스의 open() 은 캐시 미스 디스크 읽기까지 호스트 커널이 VM exit 없이 직접 처리하고, VM 안 프로세스의 open() 은 게스트 커널이 처리하다 캐시 미스 시 virtio 알림에서만 VM exit 으로 KVM 에 닿는 호출 경로를 시간순으로 대비한다.",
    "화살표는 호출·반환 방향입니다. 컨테이너(A1~A4)는 하이퍼바이저가 없고, VM(B1~B5)은 캐시 미스 알림에서만 KVM 에 닿습니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


LANE_W, LANE_H, LANE_Y = 144, 48, 124
# 레인 중심 x: (a) 컨테이너 2개(12..392), (b) VM 3개(404..948)
LX = {
    "cp": 88,
    "hk": 244,
    "vp": 484,
    "gk": 674,
    "kvm": 864,
}
d.zone(12, 104, 380, 376, "(a) 컨테이너 · 경로 A1~A4", 13, INK)
d.zone(404, 104, 544, 376, "(b) VM (KVM) · 경로 B1~B5", 13, INK)

lanes = [
    ("cp", "컨테이너 프로세스", "container"),
    ("hk", "호스트 커널", "Linux"),
    ("vp", "VM 안 프로세스", "guest app"),
    ("gk", "게스트 커널", "guest Linux"),
    ("kvm", "KVM · 호스트", "kvm.ko · Linux"),
]
for key, name, sub in lanes:
    x = LX[key]
    d.box(x - LANE_W // 2, LANE_Y, LANE_W, LANE_H, PAPER2, RULE, 1.0)
    d.t(x, LANE_Y + 21, name, 13, INK, KR, "middle", 600)
    d.t(x, LANE_Y + 40, sub, 11, MUTED, MONO)

RAIL_TOP, RAIL_BOT = LANE_Y + LANE_H + 6, 468
for x in LX.values():
    d.line(x, RAIL_TOP, x, RAIL_BOT, RULE, 1.0, "3 6")


def msg(a, b, label, y, c, mk, dash=None, sub=None, sub_c=MUTED):
    x1, x2 = LX[a], LX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 10 * s} {y} L {x2 - 12 * s} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) / 2
    d.t(mx, y - 9, label, 13, c, fam_of(label), "middle", 600)
    if sub:
        d.t(mx, y + 18, sub, 13, sub_c, fam_of(sub), "middle", 400)


def selfmsg(a, label, y, c, mk="ar", sub=None, sub_c=MUTED, loop_w=24):
    x = LX[a]
    d.path(
        f"M {x + 8} {y - 10} L {x + 8 + loop_w} {y - 10} L {x + 8 + loop_w} {y + 10} L {x + 11} {y + 10}",
        c,
        1.4,
        m=mk,
    )
    tx = x + 16 + loop_w
    if sub:
        d.t(tx, y - 2, label, 13, c, fam_of(label), "start", 600)
        d.t(tx, y + 16, sub, 13, sub_c, fam_of(sub), "start", 400)
    else:
        d.t(tx, y + 4, label, 13, c, fam_of(label), "start", 400)


# ---------- 대칭 선택 프레임: 캐시에 없어 디스크를 읽을 때 ----------
FY, FH = 284, 132
for fx, fw in [(216, 168), (640, 296)]:
    d.o.append(
        f'<rect x="{fx}" y="{FY}" width="{fw}" height="{FH}" rx="4" fill="{INK}05" stroke="{INK}33" stroke-width="1"/>'
    )
    d.o.append(
        f'<rect x="{fx}" y="{FY}" width="40" height="22" rx="2" fill="{PAPER}" stroke="{INK}33" stroke-width="1"/>'
    )
    d.t(fx + 20, FY + 16, "선택", 13, MUTED, KR, "middle", 600)
    d.t(fx + 48, FY + 16, "[캐시에 없을 때]", 13, MUTED, KR, "start", 400)

# ---------- (a) 컨테이너 (A1~A4) ----------
msg("cp", "hk", "A1 open()", 204, INFO, "info", sub="시스템 콜 · 같은 커널", sub_c=MUTED)
selfmsg("hk", "A2 경로 조회", 256, MUTED, loop_w=20)
selfmsg("hk", "A3 디스크 읽기", 352, OK, mk="ok", sub="VM exit 없음", sub_c=OK, loop_w=20)
msg("hk", "cp", "A4 fd 반환", 444, MUTED, "ar", dash="4 3")

# ---------- (b) VM · KVM (B1~B5) ----------
msg("vp", "gk", "B1 open()", 204, INFO, "info", sub="시스템 콜 · 게스트 내부", sub_c=MUTED)
selfmsg("gk", "B2 경로 조회", 256, MUTED, loop_w=24)
msg("gk", "kvm", "B3 VM exit", 332, ACC, "acc", sub="virtio 알림 · MMIO", sub_c=ACC)
msg("kvm", "gk", "B4 VM entry", 388, OK, "ok", dash="4 3", sub="알림 처리 후 복귀", sub_c=OK)
msg("gk", "vp", "B5 fd 반환", 444, MUTED, "ar", dash="4 3", sub="완료 IRQ 후 반환", sub_c=MUTED)

# 생략 경계 주석 (y=504)
d.t(
    480,
    504,
    "※ 알림 경로는 MMIO/PIO · 실제 I/O 백엔드(QEMU·vhost)와 완료 IRQ는 생략 (상세: 02-02)",
    13,
    MUTED,
    KR,
    "middle",
    400,
)

# 범례 (y=532, 바닥 여백 24px >= 16px)
d.legend(
    532,
    [
        ("시스템 콜", INFO),
        ("VM exit (커널 경계)", ACC),
        ("직접 I/O · VM entry", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.open-syscall-container-vs-vm.svg"))
print("wrote:", out)
