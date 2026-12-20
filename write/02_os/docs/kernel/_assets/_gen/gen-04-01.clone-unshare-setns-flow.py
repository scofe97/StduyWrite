#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process
# 사실 출처: Linux v6.12 kernel/fork.c, kernel/nsproxy.c, fs/namespace.c, man 2 clone, man 2 unshare, man 2 setns
"""clone/clone3, unshare, setns 세 시스템 콜이 네임스페이스를 생성·분리·합류하는 4단계 처리 흐름."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 504
LABEL_W = 128
STEP_W = 204
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 100
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 104
NODE_W = 180
NODE_H = 72
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 452
LEG_Y = 464
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "SYSCALL PROCESS · CLONE / UNSHARE / SETNS",
    "clone·unshare·setns 네임스페이스 처리 흐름",
    "clone/clone3(새 자식 생성), unshare(호출 프로세스 분리), setns(기존 nsfd/pidfd 합류) 세 시스템 콜의 "
    "진입·커널 처리·nsproxy 반영·제약 4단계 비교. unshare의 PID·Time은 자식용 포인터만 바뀌어 fork가 필요하다.",
    lead="세 시스템 콜 모두 nsproxy를 복제·교체하며, unshare의 PID·Time은 자식용만 바꿔 fork가 필요합니다",
)

# 1. Step header strip (1..4, 3 APPLY is focal step)
steps = [
    ("1", "CALL", False),
    ("2", "KERNEL", False),
    ("3", "APPLY", True),
    ("4", "RESULT", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 14}" y="{Y_START + 2}" width="28" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 700)
    d.t(cx, Y_START + 32, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. Lane strips & labels
lanes = [
    ("clone3", "새 자식", INFO),
    ("unshare", "자신 분리", ACC),
    ("setns", "기존 합류", OK),
]
for k, (code, name, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 42, code, 12, col, MONO, "middle", 700)
    d.t(LABEL_W // 2, ly + 64, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. Arrows BEFORE nodes
lane_cols = [(INFO, "info"), (ACC, "acc"), (OK, "ok")]
for k, (col, mk) in enumerate(lane_cols):
    cy = lane_cy(k)
    for j in range(N_STEPS - 1):
        x1, _, w1, _ = node_rect(k, j)
        x2, _, _, _ = node_rect(k, j + 1)
        sw = 1.7 if (k == 1 and j in (1, 2)) else 1.4
        c = ACC if (k == 1 and j in (1, 2)) else (MUTED if k == 1 else col)
        m = "acc" if (k == 1 and j in (1, 2)) else ("ar" if k == 1 else mk)
        d.arrow([(x1 + w1, cy), (x2, cy)], c, m, sw)

# 4. Nodes (<= 16 chars per label, <= 300 total body chars)
nodes = [
    # Lane 0: clone / clone3
    (0, 0, "시작: CLONE_NEW*", "64bit flags", False, INFO),
    (0, 1, "copy_namespaces", "새 구조 할당", False, INFO),
    (0, 2, "자식 nsproxy", "부모 불변", False, INFO),
    (0, 3, "새 NS 실행", "THREAD 불가", False, INFO),
    # Lane 1: unshare (Focal on step 2)
    (1, 0, "시작: unshare()", "CLONE_NEWPID", False, WARN),
    (1, 1, "ksys_unshare", "스레드 검사", False, WARN),
    (1, 2, "nsproxy 교체", "PID·Time 자식용", True, ACC),
    (1, 3, "fork→PID 1", "누락→ENOMEM", False, WARN),
    # Lane 2: setns
    (2, 0, "시작: nsfd·pidfd", "ns fd 열기", False, OK),
    (2, 1, "validate_nsset", "권한 검증", False, OK),
    (2, 2, "대상 NS 연결", "참조 +1", False, OK),
    (2, 3, "nsenter 진입", "CLONE_FS→EINVAL", False, OK),
]

for k, j, title, sub, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1A", 1.6)
        t_col = ACC
    elif col == WARN:
        d.tone(x, y, w, h, WARN, 6, "12", 1.1)
        t_col = WARN
    else:
        d.box(x, y, w, h, PAPER2, col, 1.0, 6)
        t_col = OK if col == OK else INK

    d.t(cx, y + 28, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 52, sub, 13 if has_kr(sub) else 11, INK if focal else MUTED, KR if has_kr(sub) else MONO, "middle")

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("clone / clone3", INFO),
        ("unshare 제약·경고", WARN),
        ("핵심 분기 (Focal)", ACC),
        ("setns 합류", OK),
    ],
)

out = ASSETS / "04-01.clone-unshare-setns-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")
