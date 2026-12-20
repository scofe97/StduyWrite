#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
# 사실 출처: OrbStack Ubuntu 26.04.1(Linux 7.2.12 aarch64) 2026-12-21 실측 — RED(10.200.0.1/24, PID 10981) · BLUE(10.200.0.2/24, PID 10982)
"""RED·BLUE 두 컨테이너가 공통 읽기 전용 lowerdir(extra:base) 위에서 netns·veth 직결·cgroup v2·upperdir 를 분리한 토폴로지."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 536
LEG_Y = 492
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def draw_zone(d_obj, x, y, w, h, label, size=12, c=MUTED, label_dx=12):
    d_obj.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
    d_obj.o.append(
        f'<rect x="{x + label_dx}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d_obj.t(x + label_dx + 8, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


def badge(d_obj, cx, cy, num, c):
    d_obj.o.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>')
    d_obj.t(cx, cy + 4, str(num), 11, c, MONO, "middle", 700)


d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 04-03",
    "RED·BLUE 두 컨테이너 통합 토폴로지",
    "공통 읽기 전용 lowerdir(extra:base) 위에서 RED(10.200.0.1/24, 호스트 PID 10981)와 BLUE(10.200.0.2/24, 호스트 PID 10982)가 "
    "veth 직결로 통신하고 각자 cgroup v2(40000 100000, 200 MiB, swap 0)와 upperdir로 격리되는 구조.",
    lead="2026-12-21 실측 · 공통 lowerdir=extra:base 공유 · veth 1:1 직결 · 각 cgroup 40000 100000 · 200 MiB · swap 0",
)

# 1. Execution-layer zones (all multiples of 4)
# Note: HOST KERNEL label placed at label_dx=132 (x=148..244) so left cgroup vertical arrow at x=104 never crosses it.
draw_zone(d, 16, 116, 416, 188, "RED NS", 12, MUTED)
draw_zone(d, 488, 116, 416, 188, "BLUE NS", 12, MUTED)
draw_zone(d, 16, 352, 888, 120, "HOST KERNEL", 12, MUTED, label_dx=132)

# Coordinates (all multiples of 4)
# RED cards
R1X, R1Y, R1W, R1H = 32, 140, 144, 148   # PID 1 / host 10981
R2X, R2Y, R2W, R2H = 192, 140, 224, 64   # veth-red
R3X, R3Y, R3W, R3H = 192, 224, 224, 64   # OverlayFS / (red)

# BLUE cards
B1X, B1Y, B1W, B1H = 504, 140, 224, 64   # veth-blue
B2X, B2Y, B2W, B2H = 504, 224, 224, 64   # OverlayFS / (blue)
B3X, B3Y, B3W, B3H = 744, 140, 144, 148  # PID 1 / host 10982

# HOST KERNEL cards
H1X, H1Y, H1W, H1H = 32, 376, 216, 80    # cgroup red
H2X, H2Y, H2W, H2H = 276, 376, 368, 80   # shared lowerdir (Focal)
H3X, H3Y, H3W, H3H = 672, 376, 216, 80   # cgroup blue

# 2. Orthogonal arrows BEFORE boxes (z-order)
# Step 1: veth direct peer (bidirectional horizontal lines between R2 and B1)
d.arrow([(R2X + R2W, 164), (B1X, 164)], OK, "ok", 1.5)
d.arrow([(B1X, 184), (R2X + R2W, 184)], OK, "ok", 1.5)

# Step 2: shared lowerdir=extra:base -> RED & BLUE OverlayFS / (pure vertical)
d.arrow([(336, H2Y), (336, R3Y + R3H)], ACC, "acc", 1.6)
d.arrow([(584, H2Y), (584, B2Y + B2H)], ACC, "acc", 1.6)

# Step 3: cgroup v2 resource limits -> RED & BLUE PID 1 (pure vertical)
d.arrow([(104, H1Y), (104, R1Y + R1H)], WARN, "warn", 1.5)
d.arrow([(816, H3Y), (816, B3Y + B3H)], WARN, "warn", 1.5)

# 3. Boxes
# RED
d.box(R1X, R1Y, R1W, R1H, PAPER2, INFO, 1.1, 6)
d.t(R1X + R1W // 2, R1Y + 48, "PID 1", 14, INK, MONO, "middle", 600)
d.t(R1X + R1W // 2, R1Y + 76, "host 10981", 12, INFO, MONO, "middle", 600)
d.t(R1X + R1W // 2, R1Y + 108, "/bin/sh", 12, MUTED, MONO, "middle")

d.tone(R2X, R2Y, R2W, R2H, OK, 6, "14", 1.2)
d.t(R2X + R2W // 2, R2Y + 26, "veth-red", 13, OK, MONO, "middle", 600)
d.t(R2X + R2W // 2, R2Y + 48, "10.200.0.1/24", 12, INK, MONO, "middle")

d.box(R3X, R3Y, R3W, R3H, PAPER2, INFO, 1.1, 6)
d.t(R3X + R3W // 2, R3Y + 26, "OverlayFS /", 13, INK, MONO, "middle", 600)
d.t(R3X + R3W // 2, R3Y + 48, "red: c 0,0", 12, MUTED, MONO, "middle")

# BLUE
d.tone(B1X, B1Y, B1W, B1H, OK, 6, "14", 1.2)
d.t(B1X + B1W // 2, B1Y + 26, "veth-blue", 13, OK, MONO, "middle", 600)
d.t(B1X + B1W // 2, B1Y + 48, "10.200.0.2/24", 12, INK, MONO, "middle")

d.box(B2X, B2Y, B2W, B2H, PAPER2, INFO, 1.1, 6)
d.t(B2X + B2W // 2, B2Y + 26, "OverlayFS /", 13, INK, MONO, "middle", 600)
d.t(B2X + B2W // 2, B2Y + 48, "blue: 원본 유지", 12, MUTED, KR, "middle")

d.box(B3X, B3Y, B3W, B3H, PAPER2, INFO, 1.1, 6)
d.t(B3X + B3W // 2, B3Y + 48, "PID 1", 14, INK, MONO, "middle", 600)
d.t(B3X + B3W // 2, B3Y + 76, "host 10982", 12, INFO, MONO, "middle", 600)
d.t(B3X + B3W // 2, B3Y + 108, "/bin/sh", 12, MUTED, MONO, "middle")

# HOST KERNEL
d.tone(H1X, H1Y, H1W, H1H, WARN, 6, "14", 1.2)
d.t(H1X + H1W // 2, H1Y + 24, "cgroup red", 13, WARN, MONO, "middle", 600)
d.t(H1X + H1W // 2, H1Y + 46, "40000 100000", 11.5, INK, MONO, "middle")
d.t(H1X + H1W // 2, H1Y + 66, "200 MiB · swap 0", 11.5, MUTED, MONO, "middle")

# Focal node (1 only)
d.tone(H2X, H2Y, H2W, H2H, ACC, 6, "18", 1.6)
d.t(H2X + H2W // 2, H2Y + 32, "lowerdir=extra:base", 13, ACC, MONO, "middle", 700)
d.t(H2X + H2W // 2, H2Y + 58, "loadtest · Alpine 3.20", 12, INK, MONO, "middle")

d.tone(H3X, H3Y, H3W, H3H, WARN, 6, "14", 1.2)
d.t(H3X + H3W // 2, H3Y + 24, "cgroup blue", 13, WARN, MONO, "middle", 600)
d.t(H3X + H3W // 2, H3Y + 46, "40000 100000", 11.5, INK, MONO, "middle")
d.t(H3X + H3W // 2, H3Y + 66, "200 MiB · swap 0", 11.5, MUTED, MONO, "middle")

# 4. Trigger & step badges (16px+ clear of lines/boxes)
d.t(460, 100, "시작: ping", 12, OK, KR, "middle", 600)
badge(d, 460, 140, 1, OK)
badge(d, 460, 328, 2, ACC)
badge(d, 132, 328, 3, WARN)
badge(d, 788, 328, 3, WARN)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("공통 lowerdir", ACC),
        ("veth 직결", OK),
        ("cgroup 상한", WARN),
        ("컨테이너 격리", INFO),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "04-03.red-blue-topology.svg")
d.save(out_path)
print(f"ok {pathlib.Path(out_path).name}")
