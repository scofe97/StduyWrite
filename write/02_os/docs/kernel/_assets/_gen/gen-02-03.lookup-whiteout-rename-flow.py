#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
# 사실 출처: Linux v6.12 fs/overlayfs/namei.c, fs/overlayfs/dir.c, fs/overlayfs/readdir.c, OrbStack ubuntu VM ext4 실측
"""OverlayFS 경로 탐색(whiteout c 0,0 · opaque="y" · lower 병합)과 하위 디렉터리 rename(EXDEV vs redirect_dir) 분기 흐름."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 608
LEG_Y = 564
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def diamond(d_obj, cx, cy, rx, ry, stroke, fill=PAPER2, sw=1.2):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d_obj.o.append(
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def oval(d_obj, cx, cy, w, h, stroke, fill=PAPER2, sw=1.2):
    d_obj.o.append(
        f'<rect x="{cx - w // 2}" y="{cy - h // 2}" width="{w}" height="{h}" '
        f'rx="20" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


d = D(
    W,
    H,
    "OVERLAYFS · LOOKUP / WHITEOUT / RENAME",
    "경로 탐색·whiteout 판정과 디렉터리 rename 분기",
    "좌측 A는 디렉터리를 ovl_lookup할 때 upper 존재·whiteout(c 0,0)·opaque(y)를 차례로 판정해 ENOENT 또는 lower 병합으로 갈리는 흐름. "
    "우측 B는 하위 디렉터리 rename 시 redirect_dir=off(EXDEV 18)와 on(trusted.overlay.redirect) 분기를 보인다.",
    lead="좌측: 디렉터리 sub 탐색의 whiteout·opaque 판정 / 우측: 디렉터리 rename의 EXDEV(18)·redirect 분기",
)

# Panel divider (both headers use INFO so ACC is exclusively on focal diamond)
d.line(520, 100, 520, 544, RULE, 1.0, "4 4")
d.t(24, 112, "A. 경로 탐색 (ovl_lookup)", 13, INFO, KR, "start", 700)
d.t(540, 112, "B. 디렉터리 rename (ovl_rename)", 13, INFO, KR, "start", 700)

# --- Left panel geometry (A: lookup) ---
LX = 148
RX = 396
RW = 196

A_S_Y = 152
A_D1_Y = 232
A_D2_Y = 328
A_D3_Y = 424
A_END_Y = 516  # 40px arrow gap from A_D3_Y+28 (452) to A_END_Y-20 (496)

# --- Right panel geometry (B: rename) ---
BX = 740
B_S_Y = 152
B_M_Y = 228
B_D_Y = 324
B_L_X = 632
B_R_X = 844
B_A_Y = 420
B_E_Y = 516  # 50px arrow gap from B_A_Y+26 (446) to B_E_Y-20 (496)

# 1. Orthogonal arrows BEFORE shapes
d.arrow([(LX, A_S_Y + 20), (LX, A_D1_Y - 28)], INFO, "info", 1.4)
d.arrow([(LX + 76, A_D1_Y), (RX - RW // 2, A_D1_Y)], OK, "ok", 1.4)
d.arrow([(LX, A_D1_Y + 28), (LX, A_D2_Y - 28)], INFO, "info", 1.4)
d.arrow([(LX + 76, A_D2_Y), (RX - RW // 2, A_D2_Y)], BAD, "bad", 1.5)
d.arrow([(LX, A_D2_Y + 28), (LX, A_D3_Y - 28)], INFO, "info", 1.4)
d.arrow([(LX + 76, A_D3_Y), (RX - RW // 2, A_D3_Y)], WARN, "warn", 1.5)
d.arrow([(LX, A_D3_Y + 28), (LX, A_END_Y - 20)], OK, "ok", 1.5)

d.arrow([(BX, B_S_Y + 20), (BX, B_M_Y - 22)], INFO, "info", 1.4)
d.arrow([(BX, B_M_Y + 22), (BX, B_D_Y - 32)], ACC, "acc", 1.6)
d.arrow([(BX - 84, B_D_Y), (B_L_X, B_D_Y), (B_L_X, B_A_Y - 26)], BAD, "bad", 1.5)
d.arrow([(BX + 84, B_D_Y), (B_R_X, B_D_Y), (B_R_X, B_A_Y - 26)], OK, "ok", 1.5)
d.arrow([(B_R_X, B_A_Y + 26), (B_R_X, B_E_Y - 20)], OK, "ok", 1.5)

# 2. Branch labels (13px KR for >=1.3% ratio, aligned cleanly away from arrows & boxes)
d.t(256, A_D1_Y - 10, "아니오", 13, OK, KR, "middle", 600)
d.t(LX - 12, A_D1_Y + 50, "예", 13, INFO, KR, "end", 600)
d.t(256, A_D2_Y - 10, "예", 13, BAD, KR, "middle", 600)
d.t(LX - 12, A_D2_Y + 50, "아니오", 13, INFO, KR, "end", 600)
d.t(256, A_D3_Y - 10, "예", 13, WARN, KR, "middle", 600)
d.t(LX - 12, A_D3_Y + 50, "아니오", 13, OK, KR, "end", 600)

d.t(B_L_X - 10, B_D_Y + 42, "off", 12, BAD, MONO, "end", 700)
d.t(B_R_X + 10, B_D_Y + 42, "on", 12, OK, MONO, "start", 700)

# 3. Shapes — Left Panel A (Korean >= 13px with KR stack)
oval(d, LX, A_S_Y, 240, 40, INFO, PAPER2, 1.2)
d.t(LX, A_S_Y + 5, "시작: A1 lookup(sub) 디렉터리", 13, INK, KR, "middle", 600)

diamond(d, LX, A_D1_Y, 76, 28, INFO)
d.t(LX, A_D1_Y + 4, "A2 upper?", 12, INK, MONO, "middle", 600)

oval(d, RX, A_D1_Y, RW, 40, OK, f"{OK}12", 1.2)
d.t(RX, A_D1_Y + 5, "lower 스택 탐색", 13, OK, KR, "middle", 600)

diamond(d, LX, A_D2_Y, 76, 28, BAD)
d.t(LX, A_D2_Y + 4, "A3 c 0,0?", 12, INK, MONO, "middle", 600)

oval(d, RX, A_D2_Y, RW, 40, BAD, f"{BAD}14", 1.2)
d.t(RX, A_D2_Y + 5, "가림 · ENOENT", 13, BAD, KR, "middle", 600)

diamond(d, LX, A_D3_Y, 76, 28, WARN)
d.t(LX, A_D3_Y + 4, "A4 opaque?", 12, INK, MONO, "middle", 600)

oval(d, RX, A_D3_Y, RW, 40, WARN, f"{WARN}14", 1.2)
d.t(RX, A_D3_Y + 5, "upper만 (lower 무시)", 13, WARN, KR, "middle", 600)

oval(d, LX, A_END_Y, 260, 40, OK, f"{OK}12", 1.2)
d.t(LX, A_END_Y + 5, "upper·lower 병합 (ovl_iterate)", 13, OK, KR, "middle", 600)

# 4. Shapes — Right Panel B
oval(d, BX, B_S_Y, 276, 40, INFO, PAPER2, 1.2)
d.t(BX, B_S_Y + 5, "시작: B1 rename(sub→sub_moved)", 13, INK, KR, "middle", 600)

d.box(BX - 112, B_M_Y - 22, 224, 44, PAPER2, INFO, 1.1, 6)
d.t(BX, B_M_Y + 5, "B2 ovl_can_move() 판정", 13, INK, KR, "middle", 600)

# Focal diamond (only ACC focal element)
diamond(d, BX, B_D_Y, 84, 32, ACC, f"{ACC}18", 1.6)
d.t(BX, B_D_Y + 4, "redirect_dir?", 12, ACC, MONO, "middle", 700)

# B off -> EXDEV
oval(d, B_L_X, B_A_Y, 180, 52, BAD, f"{BAD}14", 1.3)
d.t(B_L_X, B_A_Y - 4, "EXDEV (errno 18)", 12, BAD, MONO, "middle", 700)
d.t(B_L_X, B_A_Y + 17, "mv는 복사+삭제", 13, MUTED, KR, "middle")

# B on -> copy-up + redirect
d.box(B_R_X - 90, B_A_Y - 26, 180, 52, PAPER2, OK, 1.2, 6)
d.t(B_R_X, B_A_Y - 4, "B3 디렉터리 copy-up", 13, INK, KR, "middle", 600)
d.t(B_R_X, B_A_Y + 17, '+ redirect="sub"', 12, MUTED, MONO, "middle")

oval(d, B_R_X, B_E_Y, 192, 40, OK, f"{OK}14", 1.2)
d.t(B_R_X, B_E_Y + 5, "rename · 옛 자리 c 0,0", 13, OK, KR, "middle", 600)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("탐색·판정", INFO),
        ("병합·성공", OK),
        ("opaque 격리", WARN),
        ("whiteout·EXDEV", BAD),
        ("핵심 분기 (Focal)", ACC),
    ],
)

out = ASSETS / "02-03.lookup-whiteout-rename-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")
