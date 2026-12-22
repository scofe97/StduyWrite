#!/usr/bin/env python3
# 타입 스펙: type-data-flow
"""03-02 gVisor Sentry·Gofer 파일 I/O 처리 흐름 (Systrap + Directfs 직독 vs --directfs=false LISAFS RPC)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 640
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-02 · DATA-FLOW",
    "gVisor 파일 I/O 경로 — Systrap·Sentry·Gofer",
    "컨테이너 앱의 open(\"/app/a.txt\")·read()가 Systrap(SIGSYS)으로 트랩돼 Sentry VFS로 넘어가고, 기본 Directfs(실선)는 초기 마운트 시 Gofer가 Sentry에 위임한 FD로 Gofer를 거치지 않고 호스트 커널을 직독하며, --directfs=false(점선)는 Gofer의 LISAFS RPC를 거쳐 호스트 I/O를 대행·반환하는 흐름.",
    "초기 마운트 시 Gofer가 FD를 위임하면 기본 Directfs는 Sentry가 호스트를 직독하고, --directfs=false만 Gofer LISAFS RPC를 거칩니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# Parametric grid (all multiples of 4)
DIV_X = 124
LABEL_CX = 62
N_STEPS = 5
NODE_W = 144
NODE_H = 56
GAP = 20
STRIDE = NODE_W + GAP  # 164
X0 = 136
NX = [X0 + j * STRIDE for j in range(N_STEPS)]          # [136, 300, 464, 628, 792]
CX = [x + NODE_W // 2 for x in NX]                      # [208, 372, 536, 700, 864]

CHIP_Y = 92
LANE_H = 112
LANE_TOP = [128, 240, 352, 464]                         # ends at 576
NODE_Y = [t + 28 for t in LANE_TOP]                     # [156, 268, 380, 492]
NODE_BOT = [y + NODE_H for y in NODE_Y]                 # [212, 324, 436, 548]
NODE_MID = [y + NODE_H // 2 for y in NODE_Y]            # [184, 296, 408, 520]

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
    "3 파일 경계",
    "4 호스트 I/O",
    "5 반환",
]
for j, label in enumerate(STEPS):
    d.tone(CX[j] - 56, CHIP_Y, 112, 24, MUTED, r=12, op="12", sw=0.8)
    d.t(CX[j], CHIP_Y + 17, label, 13, INK, KR, "middle", 600)

# 2) Connectors (z-order: drawn before all node rects, zero crossings)
# Step 1 -> 2: (APP, 0) -> (SENTRY, 1) via Systrap
d.path(
    f"M {NX[0] + NODE_W},{NODE_MID[0]} H {CX[1] - 8} Q {CX[1]},{NODE_MID[0]} {CX[1]},{NODE_MID[0] + 8} V {NODE_Y[1] - 2}",
    ACC,
    1.6,
    m="acc",
)
d.t(CX[1], NODE_MID[0] - 14, "Systrap, SIGSYS", 11, ACC, MONO, "middle", 600)

# Separate example — in-sandbox syscall (dashed arch along top of SENTRY lane, no host file)
d.path(
    f"M 416,{NODE_Y[1]} V 256 Q 416,252 420,252 H 812 Q 816,252 816,256 V {NODE_Y[1] - 2}",
    INFO,
    1.2,
    m="info",
    dash="4 3",
)
d.t(616, 276, "내부 처리 (getpid 등 · 파일 불필요 시 별도 예시)", 13, INFO, KR, "middle", 600)

# Initial mount delegation (dashed, GOFER -> SENTRY: arrow explicitly points UP into SENTRY)
d.path(
    f"M 500,{NODE_Y[2]} V 344 Q 500,340 496,340 H 420 Q 416,340 416,336 V {NODE_BOT[1] + 2}",
    OK,
    1.3,
    m="ok",
    dash="4 3",
)
d.t(456, 328, "초기 FD 위임 (1회)", 13, OK, KR, "start", 600)

# Path 3a — Default Directfs: SENTRY -> HOST directly (SOLID OK, bypasses GOFER completely!)
d.path(
    f"M 332,{NODE_BOT[1]} V {NODE_MID[3] - 8} Q 332,{NODE_MID[3]} 340,{NODE_MID[3]} H {NX[3] - 2}",
    OK,
    1.7,
    m="ok",
)
d.t(486, NODE_MID[3] - 14, "3a 기본 Directfs · 위임 FD 직독", 13, OK, KR, "middle", 600)
d.t(486, NODE_MID[3] + 20, "Gofer 미경유", 13, MUTED, KR, "middle")

# Path 3a return — Default Directfs: HOST -> SENTRY directly (SOLID OK, bypasses GOFER!)
d.path(
    f"M {NX[3] + NODE_W},{NODE_MID[3]} H 872 Q 880,{NODE_MID[3]} 880,{NODE_MID[3] - 8} V {NODE_BOT[1] + 2}",
    OK,
    1.6,
    m="ok",
)
d.t(868, NODE_MID[2] + 4, "Directfs 반환", 13, OK, KR, "end", 600)

# Path 3b — --directfs=false: SENTRY -> GOFER (DASHED WARN, LISAFS RPC)
d.path(
    f"M 376,{NODE_BOT[1]} V {NODE_MID[2] - 8} Q 376,{NODE_MID[2]} 384,{NODE_MID[2]} H {NX[2] - 2}",
    WARN,
    1.4,
    m="warn",
    dash="4 3",
)
d.t(384, NODE_MID[2] - 14, "3b LISAFS", 11, WARN, MONO, "start", 600)
d.t(384, NODE_MID[2] + 20, "RPC 요청", 13, WARN, KR, "start")

# Path 3b host I/O: GOFER -> HOST (DASHED WARN, lower leg so zero crossing with return)
d.path(
    f"M {NX[2] + NODE_W},{NODE_MID[2] + 14} H 668 Q 676,{NODE_MID[2] + 14} 676,{NODE_MID[2] + 22} V {NODE_Y[3] - 2}",
    WARN,
    1.4,
    m="warn",
    dash="4 3",
)
d.t(666, 456, "대행 I/O", 13, WARN, KR, "end", 600)

# Path 3b host return: HOST -> GOFER (DASHED WARN, upper leg so zero crossing)
d.path(
    f"M 724,{NODE_Y[3]} V {NODE_MID[2] - 6} Q 724,{NODE_MID[2] - 14} 716,{NODE_MID[2] - 14} H {NX[2] + NODE_W + 2}",
    WARN,
    1.4,
    m="warn",
    dash="4 3",
)
d.t(696, NODE_MID[2] - 30, "--directfs=false 대행", 13, WARN, KR, "middle", 600)

# Path 3b final return: GOFER -> SENTRY (DASHED WARN)
d.path(
    f"M 572,{NODE_Y[2]} V 344 Q 572,340 576,340 H 836 Q 840,340 840,336 V {NODE_BOT[1] + 2}",
    WARN,
    1.4,
    m="warn",
    dash="4 3",
)
d.t(692, 328, "LISAFS 응답 (Gofer)", 13, WARN, KR, "middle", 600)

# Step 5: (SENTRY, 4) -> (APP, 4)
d.arrow([(CX[4], NODE_Y[1]), (CX[4], NODE_BOT[0] + 2)], INFO, "info", 1.5)
d.t(CX[4] - 12, 230, "5 결과 반환", 13, INFO, KR, "end", 600)

# 3) Node boxes (active cells only; empty cells remain empty)
NODES = [
    # (lane, step, title, sub, color, focal)
    (0, 0, "시작: open·read", '"/app/a.txt"', INFO, False),
    (1, 1, "Sentry VFS", "Go syscall 재구현", ACC, True),
    (2, 2, "Gofer 프록시", "마운트·LISAFS", WARN, False),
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
    d.t(cx, y + 23, title, 12 if fam_of(title) == MONO else 13, INK, fam_of(title), "middle", 600)
    sub_sz = 11 if fam_of(sub) == MONO else 13
    d.t(cx, y + 45, sub, sub_sz, c if is_focal else MUTED, fam_of(sub), "middle")

# 4) Legend (y=592, H=640 -> 24px margin >= 16px)
d.legend(
    592,
    [
        ("앱·내부(점선)", INFO),
        ("Systrap·Sentry", ACC),
        ("Directfs(기본)", OK),
        ("Gofer·false(점선)", WARN),
    ],
)

out = d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03-02.gvisor-sentry-gofer-flow.svg"))
print("wrote:", out)
