#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""02-02 vhost 제어 평면(QEMU)과 데이터 평면(vhost-net 커널 vs vhost-user 유저공간) 경로 분리."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 548
d = D(
    W,
    H,
    "VIRTUALIZATION · 02-02 · ARCHITECTURE",
    "vhost 제어 평면과 데이터 평면 분리",
    "QEMU는 제어 평면에서 ioctl과 AF_UNIX SCM_RIGHTS로 링·메모리 테이블만 넘기고, 데이터 평면은 공유 Virtqueue에서 vhost-net 커널 스레드(TAP) 또는 vhost-user(DPDK·SPDK PMD)로 직접 흐르며, KVM ioeventfd·irqfd가 게스트와 백엔드 알림을 잇는 구조를 보인다.",
    "QEMU는 초기화와 마이그레이션만 맡고, vhost-net은 커널 TAP으로, vhost-user는 유저공간 데몬(DPDK·SPDK)으로 데이터 평면을 분리합니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# Coordinates (all multiples of 4)
# Left column (Guest + Shared Mem + KVM notify), leaving x=20 channel for Guest <-> KVM notify
LX, LW = 48, 176
LCX = LX + LW // 2  # 136
LEFT_BUS_X = 20

G_Y, G_H = 132, 64         # Guest Driver (mid = 164)
S_Y, S_H = 260, 72         # Shared Virtqueue (focal ACC, mid = 296)
K_Y, K_H = 396, 64         # KVM notify (ioeventfd / irqfd, mid = 428)

# Right side zones (vhost-net top, QEMU control middle, vhost-user bottom)
ZX, ZW = 296, 640
Z1_Y, Z1_H = 104, 116      # vhost-net zone (y=104..220)
Z2_Y, Z2_H = 368, 116      # vhost-user zone (y=368..484)

# 3 nodes in each horizontal data track
BW, BH = 172, 64
BX = [320, 532, 744]       # gap = 40, right edge = 916
BCX = [x + BW // 2 for x in BX]  # [406, 618, 830]

T1_Y = 136                 # vhost-net row (mid = 168)
T2_Y = 400                 # vhost-user row (mid = 432)

# Control plane (QEMU) in middle corridor between Z1 and Z2
Q_X, Q_Y, Q_W, Q_H = 320, 268, 256, 56  # mid y = 296

# Vertical buses in corridor between Left col (224) and Right zones (296)
BUS_X = 252                # Shared Virtqueue -> backends (data)
BUS_K = 276                # KVM notify <-> backends (kick / irq)

# 1) Zones first (z-order: zones -> arrows -> nodes)
d.zone(ZX, Z1_Y, ZW, Z1_H, "vhost-net (커널 · 네트워크)", 12, INFO)
d.zone(ZX, Z2_Y, ZW, Z2_H, "vhost-user (유저공간)", 12, OK)

# 2) Connectors (z-order: before nodes)
G_MID = G_Y + G_H // 2     # 164
S_MID = S_Y + S_H // 2     # 296
K_MID = K_Y + K_H // 2     # 428
T1_MID = T1_Y + BH // 2    # 168
T2_MID = T2_Y + BH // 2    # 432

# Left col: Guest Driver -> Shared Virtqueue (down)
d.arrow([(LCX, G_Y + G_H), (LCX, S_Y - 2)], INFO, "info", 1.3)

# Left channel: Guest Driver <-> KVM notify (kick · irq bidirectional, solid MUTED)
d.path(
    f"M {LX},{G_MID} H {LEFT_BUS_X + 8} Q {LEFT_BUS_X},{G_MID} {LEFT_BUS_X},{G_MID + 8} V {K_MID - 8} Q {LEFT_BUS_X},{K_MID} {LEFT_BUS_X + 8},{K_MID} H {LX - 2}",
    MUTED,
    1.3,
    m="ar",
)
d.path(
    f"M {LX},{K_MID} H {LEFT_BUS_X + 8} Q {LEFT_BUS_X},{K_MID} {LEFT_BUS_X},{K_MID - 8} V {G_MID + 8} Q {LEFT_BUS_X},{G_MID} {LEFT_BUS_X + 8},{G_MID} H {LX - 2}",
    MUTED,
    1.3,
    m="ar",
)

# Data Plane split from Shared Virtqueue (focal ACC) to top (vhost-net) and bottom (vhost-user)
# Shared Virtqueue -> vhost-<pid> (top track, INFO solid, enters upper half at T1_MID - 12 = 156)
d.path(
    f"M {LX + LW},{S_MID - 8} H {BUS_X - 8} Q {BUS_X},{S_MID - 8} {BUS_X},{S_MID - 16} V {T1_MID - 4} Q {BUS_X},{T1_MID - 12} {BUS_X + 8},{T1_MID - 12} H {BX[0] - 2}",
    INFO,
    1.5,
    m="info",
)
# Shared Virtqueue -> DPDK·SPDK (bottom track, OK solid, enters upper half at T2_MID - 12 = 420)
d.path(
    f"M {LX + LW},{S_MID + 8} H {BUS_X - 8} Q {BUS_X},{S_MID + 8} {BUS_X},{S_MID + 16} V {T2_MID - 20} Q {BUS_X},{T2_MID - 12} {BUS_X + 8},{T2_MID - 12} H {BX[0] - 2}",
    OK,
    1.5,
    m="ok",
)
d.t(BUS_X - 8, 368, "memfd · hugetlbfs", 11, OK, MONO, "end", 600)

# KVM notify <-> backends (kick · irq bidirectional, solid MUTED)
# KVM notify <-> DPDK·SPDK (straight horizontal at T2_MID + 12 = 444)
d.arrow([(LX + LW, T2_MID + 12), (BX[0] - 2, T2_MID + 12)], MUTED, "ar", 1.3)
d.arrow([(BX[0], T2_MID + 12), (LX + LW + 2, T2_MID + 12)], MUTED, "ar", 1.3)
# KVM notify <-> vhost-<pid> (up at BUS_K to T1_MID + 12 = 180)
d.path(
    f"M {LX + LW},{T2_MID + 12} H {BUS_K - 8} Q {BUS_K},{T2_MID + 12} {BUS_K},{T2_MID + 4} V {T1_MID + 20} Q {BUS_K},{T1_MID + 12} {BUS_K + 8},{T1_MID + 12} H {BX[0] - 2}",
    MUTED,
    1.3,
    m="ar",
)
d.path(
    f"M {BX[0]},{T1_MID + 12} H {BUS_K + 8} Q {BUS_K},{T1_MID + 12} {BUS_K},{T1_MID + 20} V {T2_MID + 4} Q {BUS_K},{T2_MID + 12} {BUS_K - 8},{T2_MID + 12} H {LX + LW + 2}",
    MUTED,
    1.3,
    m="ar",
)

# Horizontal data flow inside vhost-net (top)
d.arrow([(BX[0] + BW, T1_MID), (BX[1] - 2, T1_MID)], INFO, "info", 1.4)
d.arrow([(BX[1] + BW, T1_MID), (BX[2] - 2, T1_MID)], INFO, "info", 1.4)

# Horizontal data flow inside vhost-user (bottom)
d.arrow([(BX[0] + BW, T2_MID), (BX[1] - 2, T2_MID)], OK, "ok", 1.4)
d.arrow([(BX[1] + BW, T2_MID), (BX[2] - 2, T2_MID)], OK, "ok", 1.4)

# Control Plane dashed arrows from QEMU (WARN)
# Placed at x = 472 so downward arrow clears the vhost-user zone title cleanly
CTRL_X = 472
d.arrow([(CTRL_X, Q_Y), (CTRL_X, T1_Y + BH + 2)], WARN, "warn", 1.3, dash="4 3")
d.t(CTRL_X + 16, 248, "/dev/vhost-net ioctl", 12, WARN, MONO, "start", 600)

d.arrow([(CTRL_X, Q_Y + Q_H), (CTRL_X, T2_Y - 2)], WARN, "warn", 1.3, dash="4 3")
d.t(CTRL_X + 16, 352, "AF_UNIX · SCM_RIGHTS", 12, WARN, MONO, "start", 600)

# 3) Node boxes
# Left column nodes
d.tone(LX, G_Y, LW, G_H, INFO, r=6, op="0E", sw=1.1)
d.t(LCX, G_Y + 26, "Guest Driver", 12, INK, MONO, "middle", 600)
d.t(LCX, G_Y + 48, "virtio 프론트엔드", 13, MUTED, KR, "middle")

# Focal node: Shared Virtqueue
d.tone(LX, S_Y, LW, S_H, ACC, r=6, op="14", sw=1.4)
d.t(LCX, S_Y + 30, "공유 Virtqueue", 13, INK, KR, "middle", 600)
d.t(LCX, S_Y + 52, "Available · Used 링", 13, ACC, KR, "middle", 600)

# KVM notify
d.tone(LX, K_Y, LW, K_H, MUTED, r=6, op="10", sw=1.1)
d.t(LCX, K_Y + 26, "KVM 알림 채널", 13, INK, KR, "middle", 600)
d.t(LCX, K_Y + 48, "ioeventfd · irqfd", 12, MUTED, MONO, "middle")

# QEMU Control Plane box (middle)
d.tone(Q_X, Q_Y, Q_W, Q_H, WARN, r=6, op="10", sw=1.1)
d.t(Q_X + Q_W // 2, Q_Y + 24, "QEMU 제어 평면", 13, WARN, KR, "middle", 600)
d.t(Q_X + Q_W // 2, Q_Y + 44, "초기화 · 마이그레이션", 13, MUTED, KR, "middle")

# vhost-net nodes (top track)
VNET_NODES = [
    ("vhost-<pid>", "장치별 워커 스레드"),
    ("TAP · 커널 스택", "Linux Bridge"),
    ("물리 NIC", "커널 드라이버"),
]
for j, (title, sub) in enumerate(VNET_NODES):
    x, cx = BX[j], BCX[j]
    d.tone(x, T1_Y, BW, BH, INFO, r=6, op="0E", sw=1.1)
    d.t(cx, T1_Y + 26, title, 12 if fam_of(title) == MONO else 13, INK, fam_of(title), "middle", 600)
    d.t(cx, T1_Y + 48, sub, 12 if fam_of(sub) == MONO else 13, MUTED, fam_of(sub), "middle")

# vhost-user nodes (bottom track)
VUSER_NODES = [
    ("DPDK · SPDK", "전용 코어 PMD"),
    ("장치 큐", "PMD 폴링"),
    ("물리 NIC · NVMe", "PMD 직결"),
]
for j, (title, sub) in enumerate(VUSER_NODES):
    x, cx = BX[j], BCX[j]
    d.tone(x, T2_Y, BW, BH, OK, r=6, op="0E", sw=1.1)
    d.t(cx, T2_Y + 26, title, 12 if fam_of(title) == MONO else 13, INK, fam_of(title), "middle", 600)
    d.t(cx, T2_Y + 48, sub, 12 if fam_of(sub) == MONO else 13, MUTED, fam_of(sub), "middle")

# 4) Legend (5개 항목을 원래 라벨 그대로 1행에 배치)
LEGEND_Y = 500
d.line(12, LEGEND_Y, W - 48, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
LEGEND_ITEMS = [
    (88, "게스트 · vhost-net", INFO),
    (244, "공유 Virtqueue (핵심)", ACC),
    (424, "QEMU 제어 (점선)", WARN),
    (580, "vhost-user 우회", OK),
    (724, "KVM 알림", MUTED),
]
for lx, lab, c in LEGEND_ITEMS:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 11, MUTED, KR, "start")

out = d.save(os.path.join(os.path.dirname(__file__), "..", "02-02.vhost-offload-paths.svg"))
print("wrote:", out)
