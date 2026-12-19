#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
# 사실 출처: Linux v6.12 Documentation/filesystems/proc.rst, net/ipv4/tcp_ipv4.c, include/net/tcp_states.h, man 5 proc_pid_net
"""전역 /proc 관측 경로와 /proc/net/tcp 소켓 inode(48291)의 PID(1420) 역추적 데이터 흐름."""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 576
LABEL_W = 104
STEP_W = 220
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 100
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 124
NODE_W = 196
NODE_H = 92
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 512
LEG_Y = 532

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
    "PROCFS · GLOBAL VS SOCKET REVERSE TRACE",
    "/proc 전역 지표와 소켓 inode 역추적 흐름",
    "상단 전역 레인은 /proc/pressure/*에서 병목 축을 감지해 /proc/stat, /proc/meminfo, /proc/diskstats를 확인한다. "
    "중단 소켓 레인의 /proc/net/tcp(00000000:1F90 -> :8080, st=0A, inode=48291)는 "
    "하단 역추적 레인의 /proc/1420/fd/7(socket:[48291])로 매칭되어 /proc/1420/status의 java 프로세스 지표로 이어진다.",
    lead="상단 전역 /proc 파일로 병목 축을 좁히고, 하단 소켓 inode 48291을 fd 링크로 추적해 PID 1420을 특정합니다",
)

# 1. 단계 헤더 (01..04, 03 FD MATCH 가 유일한 Focal 단계)
steps = [
    ("01", "PRESSURE", False),
    ("02", "SNAPSHOT", False),
    ("03", "FD MATCH", True),
    ("04", "PROCESS", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 라벨
lanes = [
    ("전역 /proc", "GLOBAL", INFO),
    ("소켓 테이블", "SOCKET", WARN),
    ("PID 역추적", "PROCESS", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 48, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 72, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙)
# 3-1. Lane 0 (전역 /proc): (0,0) -> (0,1)
x00, _, w00, _ = node_rect(0, 0)
x01, y01, _, h01 = node_rect(0, 1)
d.arrow([(x00 + w00, lane_cy(0)), (x01, lane_cy(0))], INFO, "info", 1.4)

# 3-2. 같은 단계 교차 레인 트리거 (0,1) -> (1,1) (dashed, 무라벨)
_, y11, _, _ = node_rect(1, 1)
d.arrow([(step_cx(1), y01 + h01), (step_cx(1), y11)], MUTED, "ar", 1.2, "4 3")

# 3-3. Focal 교차 레인 화살표: (1,1) /proc/net/tcp -> (2,2) /proc/1420/fd/7 (유일한 라벨 화살표)
x11, _, w11, _ = node_rect(1, 1)
x22, y22, w22, _ = node_rect(2, 2)
d.arrow([(x11 + w11, lane_cy(1)), (step_cx(2), lane_cy(1)), (step_cx(2), y22)], ACC, "acc", 1.8)
d.o.append(f'<rect x="{step_cx(2) - 52}" y="{lane_cy(1) - 34}" width="104" height="20" rx="4" fill="{PAPER2}"/>')
d.t(step_cx(2), lane_cy(1) - 20, "inode=48291", 11, ACC, MONO, "middle", 600)

# 3-4. Lane 2 (PID 역추적): (2,2) -> (2,3)
x23, _, _, _ = node_rect(2, 3)
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], OK, "ok", 1.5)

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Lane 0: 전역 /proc 지표
    (0, 0, "/proc/pressure/*", "some · full avg10", "cpu · memory · io", False, INFO),
    (0, 1, "/proc/stat·meminfo", "steal · MemAvailable", "/proc/diskstats", False, INFO),
    # Lane 1: 소켓 테이블
    (1, 1, "/proc/net/tcp", "00000000:1F90 (:8080)", "st=0A · inode=48291", False, WARN),
    # Lane 2: PID 역추적 (Focal: /proc/1420/fd/7)
    (2, 2, "/proc/1420/fd/7", "socket:[48291]", "PID 1420 매칭", True, ACC),
    (2, 3, "/proc/1420/status", "Name: java · VmRSS", "nonvoluntary_ctxt_switches", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == WARN:
        d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.1)
        t_col = WARN
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else INK

    d.t(cx, y + 26, title, 12, t_col, MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 11
    d.t(cx, y + 50, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")

    s2_sz = 13 if has_kr(l2) else 10.5
    d.t(cx, y + 74, l2, s2_sz, MUTED, KR if has_kr(l2) else MONO, "middle")

# 5. 범례
d.legend(
    LEG_Y,
    [
        ("전역 관측 경로", INFO),
        ("소켓 테이블 조회", WARN),
        ("inode 매칭 (Focal)", ACC),
        ("프로세스 상태 확인", OK),
    ],
)

out = ASSETS / "05-01.procfs-socket-trace-map.svg"
d.save(str(out))
print(f"wrote {out.name}")
