#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-nested
# 사실 출처: Linux v6.12 security/commoncap.c (cap_capable), kernel/capability.c (capable/ns_capable), fs/mount.h, include/net/net_namespace.h, man 7 user_namespaces
"""부모-자식 User Namespace 중첩 계층에서 ns_capable() 허용 범위, capable() 전역 거부, 커널 공격 표면 트레이드오프."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 512
LEG_Y = 464
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def ring(d_obj, x, y, w, h, label, stroke, fill, sw=1.1, label_col=MUTED, size=13):
    """중첩 계층 테두리와 상단 좌측 마스크 라벨."""
    d_obj.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
    d_obj.o.append(
        f'<rect x="{x + 16}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" '
        f'height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d_obj.t(x + 24, y + size * 0.35, label, size, label_col, KR if kr else MONO, "start", 600)


d = D(
    W,
    H,
    "USER NAMESPACE · CAPABILITY SCOPING",
    "Capability 스코핑과 중첩 소유 계층",
    "init_user_ns(level 0) 안에 중첩된 자식 user_ns(level 1)의 프로세스는 전체 capability를 얻지만, "
    "cap_capable() 계층 검사에 따라 자신이 소유한 mnt·net·uts 네임스페이스(ns_capable)에만 허용된다. "
    "init_user_ns 전역 작업(capable)은 EPERM으로 거부되나, 자식 내부 CAP_SYS_ADMIN은 "
    "커널 코드 경로 공격 표면을 넓혀 AppArmor·sysctl 제한이 필요하다.",
    lead="자식 user_ns의 CAP_SYS_ADMIN은 소유한 하위 NS에만 통하고 호스트 전역 호출은 level 검사에서 거부됩니다",
)

# 1. 중첩 계층 3단 (Outermost -> Middle -> Innermost Focal)
R1_X, R1_Y, R1_W, R1_H = 20, 108, 880, 336
ring(d, R1_X, R1_Y, R1_W, R1_H, "INIT_USER_NS (L0)", f"{INK}44", f"{INK}04", sw=1.0, label_col=MUTED, size=12)

R2_X, R2_Y, R2_W, R2_H = 48, 148, 520, 268
ring(d, R2_X, R2_Y, R2_W, R2_H, "CHILD USER_NS (L1)", INFO, f"{INFO}0A", sw=1.2, label_col=INFO, size=12)

R3_X, R3_Y, R3_W, R3_H = 76, 276, 464, 116
ring(d, R3_X, R3_Y, R3_W, R3_H, "자식 소유 NS", ACC, f"{ACC}14", sw=1.5, label_col=ACC, size=13)

# 좌표 상수 (4의 배수)
PROC_X, PROC_Y, PROC_W, PROC_H = 148, 172, 320, 56
HOST_X, HOST_Y, HOST_W, HOST_H = 660, 148, 216, 112
SURF_X, SURF_Y, SURF_W, SURF_H = 660, 304, 216, 112

# 2. 직각 화살표 (z-order: 박스보다 먼저)
# 2-1. 프로세스 -> 자식 소유 NS (x=328, 마스크 x=92..196 밖으로 깨끗이 안착)
d.arrow([(328, PROC_Y + PROC_H), (328, R3_Y)], OK, "ok", 1.5)
d.t(340, PROC_Y + PROC_H + 28, "ns_capable() 허용", 13, OK, KR, "start", 600)

# 2-2. 프로세스 -> 호스트 전역 자원 (capable 거부, EPERM)
d.arrow([(PROC_X + PROC_W, PROC_Y + 28), (HOST_X, PROC_Y + 28)], BAD, "bad", 1.5, "5 3")
d.t(612, PROC_Y + 14, "capable()", 11, BAD, MONO, "middle", 600)
d.t(612, PROC_Y + 46, "EPERM", 11, BAD, MONO, "middle", 600)

# 2-3. 자식 소유 NS -> 커널 공격 표면 (트레이드오프)
d.arrow([(R3_X + R3_W, 352), (SURF_X, 352)], WARN, "warn", 1.4, "4 3")
d.t(612, 336, "표면 확대", 13, WARN, KR, "middle", 600)

# 3. 내부 노드 카드
d.box(PROC_X, PROC_Y, PROC_W, PROC_H, fill=PAPER2, stroke=INFO, sw=1.1, r=6)
d.t(PROC_X + PROC_W // 2, PROC_Y + 24, "자식 프로세스 (UID 0)", 13, INK, KR, "middle", 600)
d.t(PROC_X + PROC_W // 2, PROC_Y + 44, "CapEff: 0x1ffffffffff", 11, INFO, MONO, "middle", 600)

# Ring 3 내부 소유 NS 3종 (균등 배치 stride=148)
sub_ns = [
    ("mnt_ns", "overlayfs·tmpfs"),
    ("net_ns", "veth·nftables"),
    ("uts_ns", "sethostname"),
]
CARD_W, CARD_H = 132, 72
for i, (nm, desc_txt) in enumerate(sub_ns):
    cx = R3_X + 20 + i * 148
    cy = R3_Y + 24
    d.tone(cx, cy, CARD_W, CARD_H, OK, r=6, op="12", sw=1.1)
    d.t(cx + CARD_W // 2, cy + 28, nm, 12, OK, MONO, "middle", 600)
    d.t(cx + CARD_W // 2, cy + 52, desc_txt, 11, INK, MONO, "middle")

# 우측 상단: 호스트 전역 자원 (BAD)
d.tone(HOST_X, HOST_Y, HOST_W, HOST_H, BAD, r=6, op="12", sw=1.2)
d.t(HOST_X + HOST_W // 2, HOST_Y + 28, "호스트 전역 자원", 13, BAD, KR, "middle", 600)
d.t(HOST_X + HOST_W // 2, HOST_Y + 54, "CAP_SYS_MODULE", 11, INK, MONO, "middle")
d.t(HOST_X + HOST_W // 2, HOST_Y + 74, "CAP_MKNOD", 11, INK, MONO, "middle")
d.t(HOST_X + HOST_W // 2, HOST_Y + 96, "L0 <= L1 거부", 13, MUTED, KR, "middle")

# 우측 하단: 커널 공격 표면·완화 (WARN)
d.tone(SURF_X, SURF_Y, SURF_W, SURF_H, WARN, r=6, op="12", sw=1.2)
d.t(SURF_X + SURF_W // 2, SURF_Y + 28, "커널 공격 표면", 13, WARN, KR, "middle", 600)
d.t(SURF_X + SURF_W // 2, SURF_Y + 54, "netfilter·mount", 11, INK, MONO, "middle")
d.t(SURF_X + SURF_W // 2, SURF_Y + 76, "AppArmor 제한", 13, MUTED, KR, "middle")
d.t(SURF_X + SURF_W // 2, SURF_Y + 96, "max_user_ns", 11, MUTED, MONO, "middle")

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("자식 User NS", INFO),
        ("소유 NS(핵심)", ACC),
        ("내부 허용", OK),
        ("전역 거부", BAD),
        ("공격 표면", WARN),
    ],
)

out = ASSETS / "04-02.userns-capability-scoping.svg"
d.save(str(out))
print(f"wrote {out.name}")
