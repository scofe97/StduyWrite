#!/usr/bin/env python3
# 타입 스펙: type-data-flow
"""03-02 gVisor Sentry·Gofer 파일 I/O 처리 흐름 (Systrap + Directfs / LISAFS)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 576
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-02 · DATA-FLOW",
    "gVisor 파일 I/O 경로 — Systrap·Sentry·Gofer",
    "컨테이너 앱의 open(\"/app/a.txt\")·read()가 Systrap(SIGSYS)으로 트랩돼 Sentry 유저공간 커널로 넘어가고, 내부 처리는 호스트를 거치지 않으며 호스트 파일 접근은 기본 Directfs(Gofer FD 위임 후 Sentry 직독) 또는 --directfs=false(Gofer LISAFS RPC 대행)로 처리되는 흐름.",
    "앱 syscall은 Sentry가 가로채고, 기본 Directfs는 Gofer가 위임한 FD로 Sentry가 직독하며 --directfs=false는 Gofer가 대행합니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# Parametric grid (all multiples of 4)
DIV_X = 124
LABEL_CX = 62
N_STEPS = 5
NODE_W = 144
NODE_H = 60
GAP = 20
STRIDE = NODE_W + GAP  # 164
X0 = 136
NX = [X0 + j * STRIDE for j in range(N_STEPS)]          # [136, 300, 464, 628, 792]
CX = [x + NODE_W // 2 for x in NX]                      # [208, 372, 536, 700, 864]

CHIP_Y = 92
LANE_H = 96
LANE_TOP = [128, 224, 320, 416]                         # ends at 512
NODE_Y = [t + 18 for t in LANE_TOP]                     # [146, 242, 338, 434]
NODE_MID = [y + NODE_H // 2 for y in NODE_Y]            # [176, 272, 368, 464]

# 1) Background lane dividers & label column separator
d.line(DIV_X, LANE_TOP[0], DIV_X, LANE_TOP[-1] + LANE_H, RULE, 0.9)
for y_div in (*LANE_TOP, LANE_TOP[-1] + LANE_H):
    d.line(16, y_div, W - 20, y_div, RULE, 0.8)

LANES = [
    ("APP", "컨테이너", INFO),
    ("SENTRY", "유저공간 커널", ACC),
    ("GOFER", "파일 프록시", WARN),
    ("HOST", "호스트 커널", OK),
]
for k, (code, name, c) in enumerate(LANES):
    mid = LANE_TOP[k] + LANE_H // 2
    d.t(LABEL_CX, mid - 6, code, 12, c, MONO, "middle", 600)
    d.t(LABEL_CX, mid + 15, name, 13, MUTED, KR, "middle")

# Step header chips (uniform neutral style; focal is Sentry VFS box only)
STEPS = [
    "1 요청",
    "2 트랩·VFS",
    "3 프록시",
    "4 호스트 I/O",
    "5 반환",
]
for j, label in enumerate(STEPS):
    d.tone(CX[j] - 54, CHIP_Y, 108, 24, MUTED, r=12, op="12", sw=0.8)
    d.t(CX[j], CHIP_Y + 17, label, 13, INK, KR, "middle", 600)

# 2) Connectors (z-order: drawn before all node rects, single-bend orthogonal)
# Focal arrow: (APP, 0) -> (SENTRY, 1) via Systrap
d.path(
    f"M {NX[0] + NODE_W},{NODE_MID[0]} H {CX[1] - 8} Q {CX[1]},{NODE_MID[0]} {CX[1]},{NODE_MID[0] + 8} V {NODE_Y[1] - 2}",
    ACC,
    1.6,
    m="acc",
)
# Paper-masked label on focal arrow in empty (APP, 1) cell above bend
d.box(CX[1] - 66, NODE_MID[0] - 28, 132, 20, PAPER, PAPER, 0.5, r=4)
d.t(CX[1], NODE_MID[0] - 14, "Systrap, SIGSYS", 11, ACC, MONO, "middle", 600)

# In-sandbox fast path (dashed across empty Sentry cols 2..3): label cleanly above line
d.arrow([(NX[1] + NODE_W, NODE_MID[1]), (NX[4] - 2, NODE_MID[1])], INFO, "info", 1.3, dash="4 3")
FAST_MX = (NX[1] + NODE_W + NX[4]) // 2  # 618
d.t(FAST_MX, NODE_MID[1] - 14, "내부 syscall (getpid 등)", 13, INFO, KR, "middle", 600)

# Host file path: (SENTRY, 1) bottom -> (GOFER, 2) left
d.path(
    f"M {CX[1]},{NODE_Y[1] + NODE_H} V {NODE_MID[2] - 8} Q {CX[1]},{NODE_MID[2]} {CX[1] + 8},{NODE_MID[2]} H {NX[2] - 2}",
    WARN,
    1.5,
    m="warn",
)
d.t(CX[1] - 10, NODE_MID[2] - 10, "LISAFS", 11, WARN, MONO, "end", 600)

# (GOFER, 2) right -> (HOST, 3) top
d.path(
    f"M {NX[2] + NODE_W},{NODE_MID[2]} H {CX[3] - 8} Q {CX[3]},{NODE_MID[2]} {CX[3]},{NODE_MID[2] + 8} V {NODE_Y[3] - 2}",
    OK,
    1.5,
    m="ok",
)
d.box(CX[3] - 72, NODE_MID[2] - 30, 144, 22, PAPER, PAPER, 0.5, r=4)
d.t(CX[3], NODE_MID[2] - 14, "FD 위임 / RPC 대행", 13, OK, KR, "middle", 600)

# (HOST, 3) right -> (SENTRY, 4) bottom
d.path(
    f"M {NX[3] + NODE_W},{NODE_MID[3]} H {CX[4] - 8} Q {CX[4]},{NODE_MID[3]} {CX[4]},{NODE_MID[3] - 8} V {NODE_Y[1] + NODE_H + 2}",
    OK,
    1.4,
    m="ok",
)
# Paper-masked two-mode label in empty (GOFER, 4) cell on return path
d.box(CX[4] - 72, NODE_MID[2] - 22, 144, 44, PAPER, OK, 0.8, r=4)
d.t(CX[4], NODE_MID[2] - 3, "Directfs: 직독", 13, OK, KR, "middle", 600)
d.t(CX[4], NODE_MID[2] + 15, "false: Gofer 경유", 13, MUTED, KR, "middle")

# (SENTRY, 4) top -> (APP, 4) bottom
d.arrow([(CX[4], NODE_Y[1]), (CX[4], NODE_Y[0] + NODE_H + 2)], INFO, "info", 1.4)

# 3) Node boxes (active cells only; empty cells remain empty)
NODES = [
    # (lane, step, title, sub, color, focal)
    (0, 0, "시작: open·read", '"/app/a.txt"', INFO, False),
    (1, 1, "Sentry VFS", "Go syscall 재구현", ACC, True),
    (2, 2, "Gofer 프록시", "LISAFS · FD 위임", WARN, False),
    (3, 3, "호스트 커널", "openat, read", OK, False),
    (1, 4, "Sentry 응답", "결과·버퍼 반환", INFO, False),
    (0, 4, "앱 read() 완료", "바이트 수신", INFO, False),
]

for lane, step, title, sub, c, is_focal in NODES:
    x, y, cx = NX[step], NODE_Y[lane], CX[step]
    if is_focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="14", sw=1.4)
    else:
        d.tone(x, y, NODE_W, NODE_H, c, r=6, op="0E", sw=1.1)
    d.t(cx, y + 25, title, 12 if fam_of(title) == MONO else 13, INK, fam_of(title), "middle", 600)
    sub_sz = 11 if fam_of(sub) == MONO else 13
    d.t(cx, y + 47, sub, sub_sz, c if is_focal else MUTED, fam_of(sub), "middle")

# 4) Legend (y=528, H=576 -> 48px margin)
d.legend(
    528,
    [
        ("앱·내부(점선)", INFO),
        ("Systrap·Sentry", ACC),
        ("Gofer·LISAFS", WARN),
        ("호스트 I/O", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03-02.gvisor-sentry-gofer-flow.svg"))
print("wrote:", out)
