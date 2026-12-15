#!/usr/bin/env python3
# 타입 스펙: type-data-flow
"""02-02 Split Virtqueue 요청·완료 링 흐름 및 VIRTIO_F_EVENT_IDX 알림 억제."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 548
d = D(
    W,
    H,
    "VIRTUALIZATION · 02-02 · DATA-FLOW",
    "Split Virtqueue 요청·완료 흐름과 EVENT_IDX",
    "Guest Driver가 Descriptor Table 체이닝과 Available Ring avail.idx 갱신 후 ioeventfd kick으로 Host Backend를 깨우고, Used Ring used.idx 갱신과 irqfd 인터럽트로 완료 회수하며 VIRTIO_F_EVENT_IDX로 알림을 억제하는 흐름.",
    "게스트와 호스트가 공유 링 3영역을 단방향으로 쓰고, ioeventfd·irqfd 알림은 EVENT_IDX 임계값으로 억제합니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# Deterministic parametric grid (all multiples of 4)
DIV_X = 128
LABEL_CX = 64
N_STEPS = 5
NODE_W = 144
NODE_H = 68
GAP = 20
STRIDE = NODE_W + GAP  # 164
X0 = 140
NX = [X0 + j * STRIDE for j in range(N_STEPS)]          # [140, 304, 468, 632, 796]
CX = [x + NODE_W // 2 for x in NX]                      # [212, 376, 540, 704, 868]

CHIP_Y = 92
LANE_H = 104
LANE_TOP = [128, 232, 336]
NODE_Y = [t + 20 for t in LANE_TOP]                     # [148, 252, 356]
NODE_MID = [y + NODE_H // 2 for y in NODE_Y]            # [182, 286, 390]

EV_Y = 448
EV_H = 36

# 1) Background lane dividers & label column separator
d.line(DIV_X, LANE_TOP[0], DIV_X, LANE_TOP[2] + LANE_H, RULE, 0.9)
for y_div in (LANE_TOP[0], LANE_TOP[1], LANE_TOP[2], LANE_TOP[2] + LANE_H):
    d.line(16, y_div, W - 20, y_div, RULE, 0.8)

# Lane labels
LANES = [
    ("GUEST", "게스트", INFO),
    ("SHARED MEM", "공유 링", WARN),
    ("HOST", "호스트", OK),
]
for k, (code, name, c) in enumerate(LANES):
    mid = LANE_TOP[k] + LANE_H // 2
    d.t(LABEL_CX, mid - 6, code, 12, c, MONO, "middle", 600)
    d.t(LABEL_CX, mid + 14, name, 13, MUTED, KR, "middle")

# Step header chips
STEPS = [
    ("01 버퍼", False),
    ("02 가용 링", False),
    ("03 kick·소비", True),
    ("04 완료 링", False),
    ("05 회수", False),
]
for j, (label, is_focal) in enumerate(STEPS):
    c = ACC if is_focal else MUTED
    d.tone(CX[j] - 52, CHIP_Y, 104, 24, c, r=12, op="22" if is_focal else "12", sw=1.2 if is_focal else 0.8)
    d.t(CX[j], CHIP_Y + 17, label, 13, ACC if is_focal else INK, KR, "middle", 600 if is_focal else 400)

# 2) Connectors (z-order: drawn before all node rects)
# (Guest, 0) -> (Shared, 0): vertical down
d.arrow([(CX[0], NODE_Y[0] + NODE_H), (CX[0], NODE_Y[1] - 2)], INFO, "info", 1.3)

# (Shared, 0) -> (Shared, 1): horizontal right
d.arrow([(NX[0] + NODE_W, NODE_MID[1]), (NX[1] - 2, NODE_MID[1])], WARN, "warn", 1.3)

# (Shared, 1) -> (Host, 2): focal single-bend right-angle (ACC)
# Exit right of (Shared, 1), go to CX[2], drop to top of (Host, 2)
d.path(
    f"M {NX[1] + NODE_W},{NODE_MID[1]} H {CX[2] - 8} Q {CX[2]},{NODE_MID[1]} {CX[2]},{NODE_MID[1] + 8} V {NODE_Y[2] - 2}",
    ACC,
    1.6,
    m="acc",
)
# Paper-masked label on focal arrow (placed cleanly in empty Shared-col-2 space above bend)
d.box(CX[2] - 64, NODE_MID[1] - 28, 128, 20, PAPER, PAPER, 0.5, r=4)
d.t(CX[2], NODE_MID[1] - 14, "kick · ioeventfd", 12, ACC, MONO, "middle", 600)

# (Host, 2) -> (Shared, 3): single-bend right-angle up (OK)
d.path(
    f"M {NX[2] + NODE_W},{NODE_MID[2]} H {CX[3] - 8} Q {CX[3]},{NODE_MID[2]} {CX[3]},{NODE_MID[2] - 8} V {NODE_Y[1] + NODE_H + 2}",
    OK,
    1.4,
    m="ok",
)

# (Shared, 3) -> (Guest, 4): single-bend right-angle up (OK)
d.path(
    f"M {NX[3] + NODE_W},{NODE_MID[1]} H {CX[4] - 8} Q {CX[4]},{NODE_MID[1]} {CX[4]},{NODE_MID[1] - 8} V {NODE_Y[0] + NODE_H + 2}",
    OK,
    1.4,
    m="ok",
)

# 3) Node boxes
NODES = [
    # (lane, step, title, sub, color, focal)
    (0, 0, "Guest Driver", "GPA 버퍼 준비", INFO, False),
    (1, 0, "Descriptor Table", "addr·len·flags·next", WARN, False),
    (1, 1, "Available Ring", "avail.idx++", WARN, False),
    (2, 2, "Host Backend", "링 소비·I/O 처리", ACC, True),
    (1, 3, "Used Ring", "used.idx++ · len", OK, False),
    (0, 4, "완료 인터럽트", "irqfd · 버퍼 반환", OK, False),
]

for lane, step, title, sub, c, is_focal in NODES:
    x, y, cx = NX[step], NODE_Y[lane], CX[step]
    if is_focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="14", sw=1.4)
    else:
        d.tone(x, y, NODE_W, NODE_H, c, r=6, op="0E", sw=1.1)
    d.t(cx, y + 28, title, 12 if fam_of(title) == MONO else 13, INK, fam_of(title), "middle", 600)
    sub_sz = 11 if (fam_of(sub) == MONO and len(sub) >= 16) else (12 if fam_of(sub) == MONO else 13)
    d.t(cx, y + 50, sub, sub_sz, c if is_focal else MUTED, fam_of(sub), "middle")

# 4) Bottom strip: VIRTIO_F_EVENT_IDX suppression
d.tone(140, EV_Y, 800, EV_H, WARN, r=6, op="0A", sw=0.9)
d.t(232, EV_Y + 23, "VIRTIO_F_EVENT_IDX", 12, WARN, MONO, "middle", 600)
d.line(332, EV_Y + 8, 332, EV_Y + EV_H - 8, RULE, 0.8)
d.t(488, EV_Y + 23, "avail_event → kick 억제", 13, INK, KR, "middle")
d.line(640, EV_Y + 8, 640, EV_Y + EV_H - 8, RULE, 0.8)
d.t(788, EV_Y + 23, "used_event → irqfd 억제", 13, INK, KR, "middle")

# 5) Legend
d.legend(
    500,
    [
        ("게스트 요청", INFO),
        ("공유 링·억제", WARN),
        ("kick·소비 (핵심)", ACC),
        ("완료·irqfd", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "02-02.virtqueue-ring-flow.svg"))
print("wrote:", out)
