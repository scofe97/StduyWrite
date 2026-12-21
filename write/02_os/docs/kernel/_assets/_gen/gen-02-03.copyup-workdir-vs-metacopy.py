#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
# 사실 출처: Linux v6.12 fs/overlayfs/copy_up.c ovl_copy_up_tmpfile(), OrbStack ubuntu VM ext4 loop 실측(8MiB big.bin, chmod 600 -> append 1B; upper inotify IN_CREATE)
"""metacopy=off(즉시 전체 복사)와 metacopy=on(메타데이터 지연 복사)의 O_TMPFILE·upper 처리 흐름 비교."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, KR, MONO

W, H = 960, 464
LABEL_W = 128
STEP_W = 204
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 2
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 132
NODE_W = 176
NODE_H = 92
NODE_PAD = (LANE_H - NODE_H) // 2  # 20
Y_END = Y_LANES + N_LANES * LANE_H  # 400
LEG_Y = 420
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "OVERLAYFS COPY-UP · METACOPY=OFF VS ON",
    "copy-up 원자적 연결과 metacopy 지연 복사",
    "8MiB 파일 chmod 600 뒤 첫 쓰기(+1B)까지의 상하 2트랙 데이터 흐름. "
    "상단 metacopy=off는 chmod에서 16,384블록 전체를 복사하고, 하단 metacopy=on은 0 extent·trusted.overlay.metacopy만 만든 뒤 첫 쓰기 때 데이터를 복사한다.",
    lead="ext4 8MiB 파일 실측: metacopy=off는 chmod에서 16,384블록 즉시 복사, on은 첫 쓰기까지 데이터 복사를 미룹니다",
)

# 1. Step header strip (step 3 UPPER is focal)
steps = [
    ("01", "TRIGGER", False),
    ("02", "TMPFILE", False),
    ("03", "UPPER (CHMOD)", True),
    ("04", "WRITE (+1B)", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 16}" y="{Y_START + 2}" width="32" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 700)
    d.t(cx, Y_START + 32, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. Lane strips & role labels
lanes = [
    ("metacopy=off", "즉시 복사", WARN),
    ("metacopy=on", "지연 복사", OK),
]
for k, (code, name, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 56, code, 12, col, MONO, "middle", 700)
    d.t(LABEL_W // 2, ly + 82, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. Horizontal arrows BEFORE nodes
for k, (col, mk, pfx) in enumerate([(WARN, "warn", "A"), (OK, "ok", "B")]):
    cy = lane_cy(k)
    for j in range(N_STEPS - 1):
        x1, _, w1, _ = node_rect(k, j)
        x2, _, _, _ = node_rect(k, j + 1)
        is_focal_arrow = (k == 1 and j == 1)
        ac = ACC if is_focal_arrow else col
        am = "acc" if is_focal_arrow else mk
        sw = 1.8 if is_focal_arrow else 1.4
        d.arrow([(x1 + w1, cy), (x2, cy)], ac, am, sw)
        mx = (x1 + w1 + x2) // 2
        d.t(mx, cy - 12, f"{pfx}{j + 1}", 11, ac, MONO, "middle", 700)

# 4. Nodes (Korean >= 13px for kr-ratio >= 1.3%)
nodes = [
    # Lane 0: metacopy=off
    (0, 0, "시작: chmod 600", "lower/big.bin", "8 MiB · 16,384 blk", False, WARN),
    (0, 1, "O_TMPFILE", "데이터·속성 복사", "workdir · clone/copy", False, WARN),
    (0, 2, "link → upper", "16,384 blk (8 MiB)", "즉시 복사 완료", False, WARN),
    (0, 3, "append +1B", "upper 직접 갱신", "16,392 blk", False, WARN),
    # Lane 1: metacopy=on (Focal on step 2)
    (1, 0, "시작: chmod 600", "lower/big.bin", "8 MiB · 16,384 blk", False, OK),
    (1, 1, "O_TMPFILE", "데이터 복사 생략", "속성·xattr만 복사", False, OK),
    (1, 2, "link → upper", "0 extent · 8 blk", "overlay.metacopy", True, ACC),
    (1, 3, "append +1B", "지연 데이터 복사", "16,392 blk · xattr 제거", False, OK),
]

for k, j, title, sub, val, focal, col in nodes:
    nx, ny, nw, nh = node_rect(k, j)
    if focal:
        d.tone(nx, ny, nw, nh, ACC, 6, "18", 1.5)
    else:
        d.box(nx, ny, nw, nh, PAPER2, col, 1.1, 6)
    t_kr = any("가" <= ch <= "힣" for ch in title)
    s_kr = any("가" <= ch <= "힣" for ch in sub)
    v_kr = any("가" <= ch <= "힣" for ch in val)
    d.t(nx + nw // 2, ny + 26, title, 13 if t_kr else 12, ACC if focal else INK, KR if t_kr else MONO, "middle", 700 if focal else 600)
    d.t(nx + nw // 2, ny + 52, sub, 13 if s_kr else 12, INK if focal else MUTED, KR if s_kr else MONO, "middle", 600 if focal else 400)
    d.t(nx + nw // 2, ny + 76, val, 13 if v_kr else 11, col, KR if v_kr else MONO, "middle", 600)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("metacopy=off (즉시 복사)", WARN),
        ("metacopy=on (지연 복사)", OK),
        ("메타데이터 전용 upper (Focal)", ACC),
    ],
)

out = ASSETS / "02-03.copyup-workdir-vs-metacopy.svg"
d.save(str(out))
print(f"wrote {out.name}")
