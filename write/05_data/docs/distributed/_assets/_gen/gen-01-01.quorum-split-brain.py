#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""5노드 클러스터 네트워크 단절 시 과반수 쿼럼(3/5)과 소수 파티션(2/5)의 쓰기 대비.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 536
LEG_Y = 488
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


d = D(
    W,
    H,
    "ARCHITECTURE · 5-NODE QUORUM PARTITION",
    "5노드 네트워크 단절과 과반수 쿼럼(3/5)",
    "5노드 클러스터(쿼럼 3)가 2대 대 3대로 단절되면 소수 파티션의 옛 리더 N1(Term 4)은 "
    "응답 2/5로 커밋하지 못하고 쓰기가 차단된다. 과반수 파티션은 새 리더 N3(Term 5)을 "
    "선출해 응답 3/5로 쓰기 커밋을 계속한다.",
    lead="과반수(3노드)만 Term 5 새 리더를 선출해 커밋하고, 소수(2노드)의 옛 리더는 커밋과 쓰기를 멈춥니다",
)

# 1. Zones (z-order: zones -> arrows -> nodes)
LZ_X, LZ_Y, LZ_W, LZ_H = 20, 184, 344, 284
RZ_X, RZ_Y, RZ_W, RZ_H = 436, 184, 464, 284
d.zone(LZ_X, LZ_Y, LZ_W, LZ_H, "소수 파티션 · 2/5", size=12, c=BAD)
d.zone(RZ_X, RZ_Y, RZ_W, RZ_H, "과반수 파티션 · 3/5", size=12, c=OK)

# Partition barrier between zones (split around center chip so line never crosses text)
SPLIT_X = 400
d.line(SPLIT_X, 184, SPLIT_X, 304, BAD, 1.6, "6 4")
d.line(SPLIT_X, 344, SPLIT_X, 468, BAD, 1.6, "6 4")
d.chip(SPLIT_X, 324, "단절", c=BAD, size=12, pad=8)

# Coordinates (all 4px grid)
# Left side (cx=192)
L_CX = 192
CA_X, CA_Y, CA_W, CA_H = L_CX - 84, 96, 168, 44
N1_X, N1_Y, N1_W, N1_H = L_CX - 104, 212, 208, 76
N2_X, N2_Y, N2_W, N2_H = L_CX - 104, 348, 208, 64

# Right side (cx=668; followers at 552 and 784)
R_CX = 668
F4_CX, F5_CX = 552, 784
CB_X, CB_Y, CB_W, CB_H = R_CX - 84, 96, 168, 44
N3_X, N3_Y, N3_W, N3_H = R_CX - 104, 212, 208, 76
N4_X, N4_Y, N4_W, N4_H = F4_CX - 96, 348, 192, 64
N5_X, N5_Y, N5_W, N5_H = F5_CX - 96, 348, 192, 64

# 2. Orthogonal arrows (drawn before nodes)
# Client A -> N1 (blocked/timeout)
d.arrow([(L_CX, CA_Y + CA_H), (L_CX, N1_Y)], BAD, "bad", 1.5, "4 4")
d.t(L_CX + 12, 164, "쓰기 거부·타임아웃", 12, BAD, KR, "start", 600)

# N1 -> N2 (AppendEntries, only 2/5 ack)
d.arrow([(L_CX, N1_Y + N1_H), (L_CX, N2_Y)], BAD, "bad", 1.4, "4 4")
d.t(L_CX + 12, 322, "Append (2/5)", 11, BAD, MONO, "start", 600)

# Client B -> N3 (commit OK)
d.arrow([(R_CX, CB_Y + CB_H), (R_CX, N3_Y)], OK, "ok", 1.6)
d.t(R_CX + 12, 164, "커밋 응답 OK", 12, OK, KR, "start", 600)

# N3 -> N4 & N5 orthogonal bus
BUS_Y = 320
d.arrow([(R_CX, N3_Y + N3_H), (R_CX, BUS_Y), (F4_CX, BUS_Y), (F4_CX, N4_Y)], OK, "ok", 1.5)
d.arrow([(R_CX, N3_Y + N3_H), (R_CX, BUS_Y), (F5_CX, BUS_Y), (F5_CX, N5_Y)], OK, "ok", 1.5)
d.t((F4_CX + R_CX) // 2, BUS_Y - 12, "AppendEntries", 11, OK, MONO, "middle", 600)
d.t((R_CX + F5_CX) // 2, BUS_Y - 12, "ACK (3/5)", 11, OK, MONO, "middle", 600)

# 3. Nodes
# Client A & Client B
for cx, x, y, w, h, title, cmd in (
    (L_CX, CA_X, CA_Y, CA_W, CA_H, "Client A", "SET x=1"),
    (R_CX, CB_X, CB_Y, CB_W, CB_H, "Client B", "SET x=2"),
):
    d.box(x, y, w, h, PAPER2, INFO, 1.1, 6)
    d.t(cx, y + 18, title, 12, INK, MONO, "middle", 600)
    d.t(cx, y + 36, cmd, 11, INFO, MONO, "middle")

# N1 (Old Leader — blocked)
d.tone(N1_X, N1_Y, N1_W, N1_H, BAD, r=6, op="14", sw=1.2)
d.t(L_CX, N1_Y + 22, "N1 · 옛 리더", 13, BAD, KR, "middle", 600)
d.t(L_CX, N1_Y + 44, "Term 4 · idx 7", 11, INK, MONO, "middle")
d.t(L_CX, N1_Y + 64, "미커밋 (2/5)", 12, BAD, KR, "middle", 600)

# N2 (Minority Follower)
d.box(N2_X, N2_Y, N2_W, N2_H, PAPER2, BAD, 1.0, 6)
d.t(L_CX, N2_Y + 24, "N2 · 팔로워", 13, INK, KR, "middle", 600)
d.t(L_CX, N2_Y + 48, "Term 4 · idx 7", 11, MUTED, MONO, "middle")

# Left status bar
d.tone(44, 428, 296, 28, BAD, r=4, op="16", sw=1.0)
d.t(L_CX, 446, "쿼럼 미달 · 커밋 불가", 12, BAD, KR, "middle", 600)

# N3 (New Leader — single FOCAL node)
d.tone(N3_X, N3_Y, N3_W, N3_H, ACC, r=6, op="18", sw=1.5)
d.t(R_CX, N3_Y + 22, "N3 · 새 리더", 13, ACC, KR, "middle", 600)
d.t(R_CX, N3_Y + 44, "Term 5 · idx 7", 11, INK, MONO, "middle")
d.t(R_CX, N3_Y + 64, "커밋 완료 (3/5)", 12, ACC, KR, "middle", 600)

# N4 & N5 (Majority Followers)
for cx, x, y, w, h, name in (
    (F4_CX, N4_X, N4_Y, N4_W, N4_H, "N4 · 팔로워"),
    (F5_CX, N5_X, N5_Y, N5_W, N5_H, "N5 · 팔로워"),
):
    d.box(x, y, w, h, PAPER2, OK, 1.0, 6)
    d.t(cx, y + 24, name, 13, OK, KR, "middle", 600)
    d.t(cx, y + 48, "Term 5 · idx 7", 11, MUTED, MONO, "middle")

# Right status bar
d.tone(460, 428, 416, 28, OK, r=4, op="16", sw=1.0)
d.t(R_CX, 446, "과반수 3/5 달성 · 쓰기 계속", 12, OK, KR, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("클라이언트", INFO),
        ("새 리더 (Focal)", ACC),
        ("과반수 커밋 (3/5)", OK),
        ("소수 차단·단절", BAD),
    ],
)

out = ASSETS / "01-01.quorum-split-brain.svg"
d.save(str(out))
print(f"wrote {out.name}")
