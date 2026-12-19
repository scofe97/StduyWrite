#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""kubectl debug 세 가지 실행 모드(Ephemeral·Copy·Node) 비교 격자.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (다크 스킨, 3행 × 5열, W=920)
LEFT_PAD = 12
RIGHT_PAD = 12
COMP_COL_W = 136
COMP_ROLE_GAP = 12
ROLE_COL_W = 140
ROLE_COL_GAP = 12
HEADER_Y = 92
HEADER_H = 40
ROW_Y0 = 144
ROW_H = 56
ROW_STRIDE = 64

COLUMNS = [
    "적용 상황",
    "공유 NS",
    "트래픽 영향",
    "RBAC · PSA",
    "사후 정리",
]

MODES = [
    ("Ephemeral", "--target"),
    ("파드 복제", "--copy-to"),
    ("노드 디버그", "node/<name>"),
]

# cells[row][col] = (line1, line2, state)
# state: "focal" | "ok" | "warn" | "bad" | "info"
GRID = [
    [
        ("distroless", "실행 중 파드", "info"),
        ("Net·IPC·PID", "/proc/pid/root", "ok"),
        ("원본 파드 공유", "limits 미적용", "warn"),
        ("ephemeral patch", "PSA 동일 적용", "warn"),
        ("개별 삭제 불가", "파드 교체 필요", "bad"),
    ],
    [
        ("CrashLoop", "격리 재현", "ok"),
        ("복제본 내부", "PID 기본 공유", "info"),
        ("트래픽 격리", "라벨 자동 제거", "focal"),
        ("pods create", "PSA 동일 적용", "ok"),
        ("복제본 삭제", "delete pod", "ok"),
    ],
    [
        ("노드·데몬", "SSH 대체", "info"),
        ("Host Net·PID·IPC", "루트 FS /host", "warn"),
        ("노드 자원 공유", "파드와 무관", "warn"),
        ("Host NS·경로", "PSA privileged", "bad"),
        ("자동 삭제 없음", "수동 delete", "bad"),
    ],
]

N_COLS = len(COLUMNS)
N_ROWS = len(MODES)
W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + N_COLS * ROLE_COL_W + (N_COLS - 1) * ROLE_COL_GAP + RIGHT_PAD
ROWS_BOTTOM = ROW_Y0 + (N_ROWS - 1) * ROW_STRIDE + ROW_H
LEGEND_Y = ROWS_BOTTOM + 24
H = LEGEND_Y + 44
assert W == 920 and W % 4 == 0 and H % 4 == 0


def is_ascii(text):
    return all(ord(ch) < 128 or ch in "·/<>" for ch in text)


def col_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


d = D(
    W,
    H,
    "KUBERNETES · KUBECTL DEBUG MODES",
    "kubectl debug 세 가지 모드 비교 격자",
    "Ephemeral Container, 파드 복제, 노드 디버그 세 모드의 적용 상황, 네임스페이스 공유, 운영 트래픽 영향, RBAC·PSA 요구, 사후 정리를 비교한다.",
    lead="파드 복제(--copy-to)는 기본적으로 라벨을 제거해 운영 Service 트래픽에서 디버그 복제본을 격리합니다",
)

# Header row
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, sw=0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 25, "실행 모드", 13, INK, KR, weight=600)

for j, col_name in enumerate(COLUMNS):
    cx = col_x(j)
    d.box(cx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, sw=0.9, r=6)
    d.t(cx + ROLE_COL_W / 2, HEADER_Y + 25, col_name, 13, INK, KR, weight=600)

STATE_STYLE = {
    "focal": (ACC, "18", 1.4),
    "ok": (OK, "12", 0.9),
    "warn": (WARN, "12", 0.9),
    "bad": (BAD, "14", 1.0),
    "info": (INFO, "12", 0.9),
}

# Data rows
for i, (mname, mflag) in enumerate(MODES):
    ry = ROW_Y0 + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, sw=0.9, r=4)
    mfam = MONO if is_ascii(mname) else KR
    d.t(LEFT_PAD + 12, ry + 24, mname, 13, INK, mfam, anchor="start", weight=600)
    d.t(LEFT_PAD + 12, ry + 44, mflag, 11, MUTED, MONO, anchor="start")

    for j, (l1, l2, st) in enumerate(GRID[i]):
        bx = col_x(j)
        cx_mid = bx + ROLE_COL_W / 2
        col, op, sw = STATE_STYLE[st]
        d.tone(bx, ry, ROLE_COL_W, ROW_H, col, r=4, op=op, sw=sw)

        f1 = MONO if is_ascii(l1) else KR
        f2 = MONO if is_ascii(l2) else KR
        s1 = 13 if f1 == KR else 11
        s2 = 12 if f2 == KR else 11
        c2 = col if st == "focal" else MUTED

        d.t(cx_mid, ry + 24, l1, s1, col, f1, weight=600)
        d.t(cx_mid, ry + 44, l2, s2, c2, f2, weight=400)

d.legend(
    LEGEND_Y,
    [
        ("격리 핵심", ACC),
        ("독립 정리", OK),
        ("적용 대상", INFO),
        ("제약·주의", WARN),
        ("고권한·잔존", BAD),
    ],
)

out = ASSETS / "03-03.kubectl-debug-modes.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
