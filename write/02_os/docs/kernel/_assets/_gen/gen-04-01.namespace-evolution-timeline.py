#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-timeline
# 사실 출처: man 7 namespaces, man 2 clone, man 7 mount_namespaces, man 7 user_namespaces, kernel.org 릴리스 연표
"""2002년 Mount(2.4.19)부터 2020년 Time(5.6)까지 리눅스 네임스페이스 8종의 커널 도입 연표."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 424
LEG_Y = 380
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

Y_BASE = 220
X0 = 80       # 2002
PX_YR = 44    # 18 years * 44 = 792 -> 2020 at x=872


def x_yr(year):
    return X0 + (year - 2002) * PX_YR


d = D(
    W,
    H,
    "LINUX KERNEL · 8 NAMESPACES TIMELINE (2002-2020)",
    "리눅스 네임스페이스 8종 커널 도입 연표",
    "2002년 2.4.19 Mount(CLONE_NEWNS)를 시작으로 2006년 IPC·UTS(2.6.19), 2007년 User 초기(2.6.23), "
    "2008년 PID·Net 초기(2.6.24), 2009년 Network 완성(2.6.29), 2013년 User 완성(3.8, 비특권 컨테이너 분기점), "
    "2016년 Cgroup(4.6), 2020년 Time(5.6)까지 18년간 확장된 비균등 시간축 연표.",
    lead="시간 간격을 실제 연도에 비례해 배치했습니다. 2013년 커널 3.8 User 완성으로 비특권 격리가 열렸습니다",
)

# 1. Baseline & year ticks (place year label on the stem-free side to avoid stem crossing)
d.line(48, Y_BASE, W - 48, Y_BASE, MUTED, 1.2)
tick_specs = [
    (2002, +1),   # stem goes UP -> label BELOW
    (2006, -1),   # stem goes DOWN -> label ABOVE
    (2010, +1),   # no stem -> label BELOW
    (2014, +1),   # no stem -> label BELOW
    (2018, +1),   # no stem -> label BELOW
    (2020, -1),   # stem goes DOWN -> label ABOVE
]
for yr, lab_side in tick_specs:
    x = x_yr(yr)
    d.line(x, Y_BASE - 4, x, Y_BASE + 4, RULE, 1.0)
    ly = Y_BASE + 18 if lab_side > 0 else Y_BASE - 10
    d.t(x, ly, str(yr), 11, MUTED, MONO, "middle")

# 2. Milestones: (year, side: -1 above / +1 below, stem_h, title, ver, col, focal)
events = [
    (2002, -1, 56, "Mount", "2.4.19 · NEWNS", INFO, False),
    (2006,  1, 56, "IPC · UTS", "2.6.19", INFO, False),
    (2007, -1, 92, "User 초기", "2.6.23", WARN, False),
    (2008,  1, 100, "PID · Net 초기", "2.6.24", WARN, False),
    (2009, -1, 44, "Network 완성", "2.6.29", OK, False),
    (2013,  1, 60, "User 완성", "3.8 · 비특권", ACC, True),
    (2016, -1, 56, "Cgroup", "4.6", OK, False),
    (2020,  1, 56, "Time", "5.6", OK, False),
]

# Stems first (z-order)
for yr, side, stem, title, ver, col, focal in events:
    x = x_yr(yr)
    y_end = Y_BASE + side * stem
    d.line(x, Y_BASE, x, y_end, col, 1.2 if focal else 0.9)

# Dots and labels
for yr, side, stem, title, ver, col, focal in events:
    x = x_yr(yr)
    y_end = Y_BASE + side * stem
    r = 6 if focal else 4
    d.o.append(f'<circle cx="{x}" cy="{Y_BASE}" r="{r}" fill="{col}" stroke="{PAPER}" stroke-width="1.5"/>')
    if side < 0:
        ty = y_end - 22
        vy = y_end - 4
    else:
        ty = y_end + 16
        vy = y_end + 34
    d.t(x, ty, title, 13, col if focal else INK, KR, "middle", 700 if focal else 600)
    has_k = any("가" <= ch <= "힣" for ch in ver)
    d.t(x, vy, ver, 13 if has_k else 11, col if focal else MUTED, KR if has_k else MONO, "middle")

# 3. Legend
d.legend(
    LEG_Y,
    [
        ("초기 핵심 도입", INFO),
        ("단계적 착수", WARN),
        ("완성 · 최신 확장", OK),
        ("User 완성 (Focal)", ACC),
    ],
)

out = ASSETS / "04-01.namespace-evolution-timeline.svg"
d.save(str(out))
print(f"wrote {out.name}")
