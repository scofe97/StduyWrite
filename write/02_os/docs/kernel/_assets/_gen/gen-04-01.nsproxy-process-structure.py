#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
# 사실 출처: Linux v6.12 include/linux/nsproxy.h, include/linux/cred.h, include/linux/pid.h, OrbStack VM 실측(PID 9108)
"""task_struct에서 nsproxy·struct pid·cred 세 경로로 8종 네임스페이스를 참조하는 커널 구조."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 504
LEG_Y = 460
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
    "LINUX V6.12 · TASK_STRUCT TO NAMESPACES",
    "task_struct의 3경로 네임스페이스 참조",
    "유저공간의 /proc/9108/ns 조회에서 시작해 커널 task_struct가 nsproxy(7종 8포인터), "
    "struct pid(task_active_pid_ns), cred->user_ns 세 경로로 8종 네임스페이스를 가리키는 구조.",
    lead="PID 9108(NSpid 9108 1) 기준: 7종은 nsproxy, 활성 PID NS는 struct pid, User NS는 cred에 위치합니다",
)

# 1. Zones
draw_zone(d, 16, 104, 180, 336, "USER", 12, MUTED)
draw_zone(d, 220, 104, 328, 336, "KERNEL · TASK", 12, MUTED)
draw_zone(d, 572, 104, 332, 336, "KERNEL · NS", 12, MUTED)

# Coordinates (all multiples of 4)
UX, UY, UW, UH = 32, 220, 148, 80
TX, TY, TW, TH = 236, 208, 124, 104
NX, NY, NW, NH = 412, 132, 120, 88   # nsproxy (Focal)
PX, PY, PW, PH = 412, 240, 120, 72   # struct pid
CX, CY, CW, CH = 412, 336, 120, 72   # struct cred

R1X, R1Y, R1W, R1H = 592, 124, 296, 72   # mnt·uts·ipc·net·cgroup
R2X, R2Y, R2W, R2H = 592, 208, 296, 60   # pid_ns_for_children · time_ns
R3X, R3Y, R3W, R3H = 592, 280, 296, 64   # active PID NS
R4X, R4Y, R4W, R4H = 592, 356, 296, 64   # user_ns

# 2. Orthogonal arrows BEFORE boxes
d.arrow([(UX + UW, UY + UH // 2), (TX, UY + UH // 2)], INFO, "info", 1.5)
d.arrow([(TX + TW, TY + 24), (384, TY + 24), (384, NY + NH // 2), (NX, NY + NH // 2)], ACC, "acc", 1.8)
d.arrow([(TX + TW, PY + PH // 2), (PX, PY + PH // 2)], OK, "ok", 1.5)
d.arrow([(TX + TW, TY + 84), (384, TY + 84), (384, CY + CH // 2), (CX, CY + CH // 2)], WARN, "warn", 1.5)

d.arrow([(NX + NW, NY + 28), (R1X, NY + 28)], ACC, "acc", 1.5)
d.arrow([(NX + NW, NY + 64), (560, NY + 64), (560, R2Y + R2H // 2), (R2X, R2Y + R2H // 2)], INFO, "info", 1.4)
d.arrow([(PX + PW, PY + PH // 2), (560, PY + PH // 2), (560, R3Y + R3H // 2), (R3X, R3Y + R3H // 2)], OK, "ok", 1.5)
d.arrow([(CX + CW, CY + CH // 2), (560, CY + CH // 2), (560, R4Y + R4H // 2), (R4X, R4Y + R4H // 2)], WARN, "warn", 1.5)

# 3. Boxes
d.box(UX, UY, UW, UH, PAPER2, INFO, 1.1, 6)
d.t(UX + UW // 2, UY + 28, "시작: ns 조회", 12, INFO, KR, "middle", 600)
d.t(UX + UW // 2, UY + 54, "/proc/9108/ns", 12, INK, MONO, "middle", 600)

d.box(TX, TY, TW, TH, PAPER2, RULE, 1.2, 6)
d.t(TX + TW // 2, TY + 28, "task_struct", 12, INK, MONO, "middle", 600)
d.t(TX + TW // 2, TY + 56, "PID 9108", 12, INFO, MONO, "middle", 600)
d.t(TX + TW // 2, TY + 82, "NSpid: 9108 1", 11, MUTED, MONO, "middle")

# nsproxy (Focal)
d.tone(NX, NY, NW, NH, ACC, 6, "18", 1.5)
d.t(NX + NW // 2, NY + 28, "nsproxy", 13, ACC, MONO, "middle", 700)
d.t(NX + NW // 2, NY + 50, "count", 11, INK, MONO, "middle")
d.t(NX + NW // 2, NY + 72, "포인터 8개", 12, MUTED, KR, "middle")

# struct pid
d.tone(PX, PY, PW, PH, OK, 6, "14", 1.2)
d.t(PX + PW // 2, PY + 28, "struct pid", 12, OK, MONO, "middle", 600)
d.t(PX + PW // 2, PY + 52, "level=1 · nr=1", 11, MUTED, MONO, "middle")

# struct cred
d.tone(CX, CY, CW, CH, WARN, 6, "14", 1.2)
d.t(CX + CW // 2, CY + 28, "struct cred", 12, WARN, MONO, "middle", 600)
d.t(CX + CW // 2, CY + 52, "->user_ns", 11, MUTED, MONO, "middle")

# Right namespace boxes (concise <= 300 total body budget)
d.box(R1X, R1Y, R1W, R1H, PAPER2, INFO, 1.1, 6)
d.t(R1X + 14, R1Y + 26, "mnt · uts · ipc", 12, INK, MONO, "start", 600)
d.t(R1X + 14, R1Y + 50, "net · cgroup (5종)", 12, MUTED, KR, "start")

d.box(R2X, R2Y, R2W, R2H, PAPER2, INFO, 1.0, 6)
d.t(R2X + 14, R2Y + 24, "pid_ns_for_children", 11, INK, MONO, "start", 600)
d.t(R2X + 14, R2Y + 46, "time_ns · _for_children", 11, MUTED, MONO, "start")

d.tone(R3X, R3Y, R3W, R3H, OK, 6, "12", 1.2)
d.t(R3X + 14, R3Y + 26, "pid:[4026532740]", 12, OK, MONO, "start", 600)
d.t(R3X + 14, R3Y + 48, "task_active_pid_ns()", 11, MUTED, MONO, "start")

d.tone(R4X, R4Y, R4W, R4H, WARN, 6, "12", 1.2)
d.t(R4X + 14, R4Y + 26, "user:[4026531837]", 12, WARN, MONO, "start", 600)
d.t(R4X + 14, R4Y + 48, "nsproxy 밖 분리", 12, MUTED, KR, "start")

# Step badges
badge(d, 208, UY + UH // 2 - 20, 1, INFO)
badge(d, 384, NY + 16, 2, ACC)
badge(d, 384, PY + PH // 2 - 20, 3, OK)
badge(d, 384, CY + CH - 12, 4, WARN)

# 4. Legend
d.legend(
    LEG_Y,
    [
        ("nsproxy (Focal)", ACC),
        ("nsproxy 대상 7종", INFO),
        ("활성 PID NS", OK),
        ("cred->user_ns", WARN),
    ],
)

out = ASSETS / "04-01.nsproxy-process-structure.svg"
d.save(str(out))
print(f"wrote {out.name}")
