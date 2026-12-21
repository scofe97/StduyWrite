#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
# 사실 출처: Linux v6.12 fs/overlayfs/ovl_entry.h, fs/overlayfs/file.c, OrbStack ubuntu VM mincore/stat 실측(ext4 loop)
"""두 컨테이너가 OverlayFS VFS 스태킹을 거쳐 하부 address_space 페이지 캐시를 공유하다 copy-up 시 분기하는 구조."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 520
LEG_Y = 476
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def draw_zone(d_obj, x, y, w, h, label, size=12, c=MUTED):
    d_obj.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
    d_obj.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d_obj.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


def badge(d_obj, cx, cy, num, c):
    d_obj.o.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>')
    d_obj.t(cx, cy + 4, str(num), 11, c, MONO, "middle", 700)


d = D(
    W,
    H,
    "LINUX V6.12 · VFS STACKING & PAGE CACHE",
    "OverlayFS VFS 스태킹과 페이지 캐시 공유·분기",
    "컨테이너 A와 B가 VFS ovl_inode·realfile을 거쳐 하부 lower2(ino 24)의 address_space 64/64 페이지를 공유하고, "
    "A가 1바이트 쓰기로 copy-up하면 upperA(ino 27) 65/65 페이지로 분기하는 커널 구조.",
    lead="읽기 시 lower2(ino 24) 페이지 캐시(64/64)를 공유하고, A 쓰기 copy-up 뒤 upperA(ino 27)로 분기합니다",
)

# 1. Three flat execution-layer zones
draw_zone(d, 16, 104, 184, 352, "USER SPACE", 12, MUTED)
draw_zone(d, 224, 104, 272, 352, "KERNEL · VFS OVERLAY", 12, MUTED)
draw_zone(d, 520, 104, 424, 352, "KERNEL · UNDERLYING FS", 12, MUTED)

# Coordinates (all multiples of 4)
AX, AY, AW, AH = 32, 144, 152, 112
BX, BY, BW, BH = 32, 308, 152, 112

VA_X, VA_Y, VA_W, VA_H = 244, 144, 232, 112
VB_X, VB_Y, VB_W, VB_H = 244, 308, 232, 112

UP_X, UP_Y, UP_W, UP_H = 544, 140, 380, 120   # upperA (Focal)
LO_X, LO_Y, LO_W, LO_H = 544, 300, 380, 132   # lower2 (shared)

# 2. Orthogonal arrows BEFORE boxes
d.arrow([(AX + AW, AY + 56), (VA_X, AY + 56)], INFO, "info", 1.5)
d.arrow([(VA_X + VA_W, VA_Y + 84), (508, VA_Y + 84), (508, LO_Y + 36), (LO_X, LO_Y + 36)], OK, "ok", 1.4, "4 3")
d.arrow([(VA_X + VA_W, VA_Y + 44), (UP_X, VA_Y + 44)], ACC, "acc", 1.8)
d.arrow([(BX + BW, BY + 56), (VB_X, BY + 56)], OK, "ok", 1.5)
d.arrow([(VB_X + VB_W, VB_Y + 56), (LO_X, VB_Y + 56)], OK, "ok", 1.5)

# 3. Boxes (Korean >= 13px for >= 1.3% kr-ratio on W=960)
d.box(AX, AY, AW, AH, PAPER2, INFO, 1.1, 6)
d.t(AX + AW // 2, AY + 28, "시작: 읽기·쓰기", 13, INFO, KR, "middle", 600)
d.t(AX + AW // 2, AY + 56, "컨테이너 A", 14, INK, KR, "middle", 600)
d.t(AX + AW // 2, AY + 86, "mA/shared.bin", 12, MUTED, MONO, "middle")

d.box(BX, BY, BW, BH, PAPER2, OK, 1.1, 6)
d.t(BX + BW // 2, BY + 28, "시작: 읽기 전용", 13, OK, KR, "middle", 600)
d.t(BX + BW // 2, BY + 56, "컨테이너 B", 14, INK, KR, "middle", 600)
d.t(BX + BW // 2, BY + 86, "mB/shared.bin", 12, MUTED, MONO, "middle")

d.box(VA_X, VA_Y, VA_W, VA_H, PAPER2, INFO, 1.1, 6)
d.t(VA_X + VA_W // 2, VA_Y + 28, "ovl_inode (A)", 13, INK, MONO, "middle", 600)
d.t(VA_X + VA_W // 2, VA_Y + 56, "open → realfile", 12, INFO, MONO, "middle")
d.t(VA_X + VA_W // 2, VA_Y + 86, "__upperdentry · oe", 12, MUTED, MONO, "middle")

d.box(VB_X, VB_Y, VB_W, VB_H, PAPER2, OK, 1.1, 6)
d.t(VB_X + VB_W // 2, VB_Y + 28, "ovl_inode (B)", 13, INK, MONO, "middle", 600)
d.t(VB_X + VB_W // 2, VB_Y + 56, "open → realfile", 12, OK, MONO, "middle")
d.t(VB_X + VB_W // 2, VB_Y + 86, "__upperdentry = NULL", 12, MUTED, MONO, "middle")

# upperA (Focal)
d.tone(UP_X, UP_Y, UP_W, UP_H, ACC, 6, "18", 1.5)
d.t(UP_X + 16, UP_Y + 32, "upperA · ext4 (ino 27)", 14, ACC, MONO, "start", 700)
d.t(UP_X + 16, UP_Y + 64, "address_space: 65/65 pages", 13, INK, MONO, "start", 600)
d.t(UP_X + 16, UP_Y + 96, "copy-up 분기 · 262,145 B", 13, MUTED, KR, "start")

# lower2 (shared)
d.tone(LO_X, LO_Y, LO_W, LO_H, OK, 6, "12", 1.2)
d.t(LO_X + 16, LO_Y + 34, "lower2 · ext4 (ino 24)", 14, OK, MONO, "start", 700)
d.t(LO_X + 16, LO_Y + 68, "address_space: 64/64 pages", 13, INK, MONO, "start", 600)
d.t(LO_X + 16, LO_Y + 102, "mA·mB 캐시 공유 · 262,144 B", 13, MUTED, KR, "start")

# 4. Step badges (clear of all arrows and box edges)
badge(d, 214, AY + 32, 1, INFO)
badge(d, 488, 280, 2, OK)
badge(d, 512, VA_Y + 20, 3, ACC)
badge(d, 214, BY + 32, 4, OK)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("VFS 위임", INFO),
        ("lower 캐시 공유", OK),
        ("copy-up 캐시 분기 (Focal)", ACC),
    ],
)

out = ASSETS / "02-03.vfs-stacking-pagecache.svg"
d.save(str(out))
print(f"wrote {out.name}")
