#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
# 사실 출처: Linux v6.12 include/linux/user_namespace.h, kernel/user_namespace.c, man 7 user_namespaces, man 5 subuid, man 1 newuidmap
"""User Namespace 경계에서 /proc/PID/uid_map, /etc/subuid, newuidmap, setgroups deny를 거치는 UID 변환 흐름."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 464
LEG_Y = 416
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def draw_zone(d_obj, x, y, w, h, label, size=12, c=MUTED):
    """dd.py와 호환되는 영역 테두리 및 마스크 라벨."""
    d_obj.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
    d_obj.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" '
        f'height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d_obj.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


d = D(
    W,
    H,
    "USER NAMESPACE · UID/GID REMAP BOUNDARY",
    "User Namespace UID 매핑과 경계 변환",
    "자식 User Namespace 내부의 UID 0과 UID 1은 커널 /proc/PID/uid_map 변환표를 거쳐 "
    "호스트 init_user_ns의 비특권 UID 1001과 /etc/subuid 위임 대역 165536~231070으로 매핑된다. "
    "비특권 단일 GID 매핑은 /proc/PID/setgroups에 deny 기록이 선행되어야 하며, "
    "매핑 없는 ID는 overflowuid 65534로 변환된다.",
    lead="자식 네임스페이스 내부 UID 0·1이 uid_map을 거쳐 호스트 비특권 UID 1001·165536으로 변환되는 경로입니다",
)

# 1. 실행 계층·권한 경계 존 (3개 평면 존, 존 사이 간격 84px로 화살표 라벨 비접촉 확보)
Z_Y, Z_H = 104, 292
draw_zone(d, 16, Z_Y, 224, Z_H, "CHILD USER NS", 12, MUTED)
draw_zone(d, 324, Z_Y, 312, Z_H, "KERNEL MAP", 12, MUTED)
draw_zone(d, 720, Z_Y, 224, Z_H, "INIT_USER_NS", 12, MUTED)

# 노드 좌표 정의 (모두 4의 배수)
L_X, L_W = 32, 192
L1_Y, L1_H = 148, 84   # UID 0 (root)
L2_Y, L2_H = 276, 88   # UID 1 / 미매핑

C_X, C_W = 368, 224
C_TOP_Y, C_TOP_H = 128, 56   # /etc/subuid
C_MID_Y, C_MID_H = 220, 76   # /proc/PID/uid_map (Focal)
C_BOT_Y, C_BOT_H = 328, 52   # setgroups = deny

R_X, R_W = 736, 192
R1_Y, R1_H = 148, 84   # UID 1001
R2_Y, R2_H = 276, 88   # UID 165536..231070

# 2. 직각 화살표 (z-order 2 — 박스보다 먼저 그림)
CX = C_X + C_W // 2  # 480

# 1: /etc/subuid -> uid_map
d.arrow([(CX, C_TOP_Y + C_TOP_H), (CX, C_MID_Y)], INFO, "info", 1.4)
d.t(CX + 12, C_TOP_Y + C_TOP_H + 22, "1 newuidmap", 11, INFO, MONO, "start", 600)

# 2: setgroups deny -> uid_map
d.arrow([(CX, C_BOT_Y), (CX, C_MID_Y + C_MID_H)], WARN, "warn", 1.3, "4 3")
d.t(CX + 12, C_MID_Y + C_MID_H + 20, "2 선행", 13, WARN, KR, "start", 600)

# 3: Child UID 0 -> uid_map -> Host UID 1001
Y3_IN = L1_Y + 42      # 190
Y3_MID = C_MID_Y + 24  # 244
d.arrow([(L_X + L_W, Y3_IN), (344, Y3_IN), (344, Y3_MID), (C_X, Y3_MID)], OK, "ok", 1.5)
d.t(280, Y3_IN - 12, "3a UID 0", 11, OK, MONO, "middle", 600)

d.arrow([(C_X + C_W, Y3_MID), (616, Y3_MID), (616, Y3_IN), (R_X, Y3_IN)], OK, "ok", 1.5)
d.t(680, Y3_IN - 12, "3b 1001", 11, OK, MONO, "middle", 600)

# 4: Child UID 1 -> uid_map -> Host 165536
Y4_IN = L2_Y + 40      # 316
Y4_MID = C_MID_Y + 56  # 276
d.arrow([(L_X + L_W, Y4_IN), (344, Y4_IN), (344, Y4_MID), (C_X, Y4_MID)], ACC, "acc", 1.5)
d.t(280, Y4_IN + 20, "4a UID 1", 11, ACC, MONO, "middle", 600)

d.arrow([(C_X + C_W, Y4_MID), (616, Y4_MID), (616, Y4_IN), (R_X, Y4_IN)], ACC, "acc", 1.5)
d.t(680, Y4_IN + 20, "4b 165536", 11, ACC, MONO, "middle", 600)

# 3. 노드 박스 (z-order 3)
d.t(L_X, L1_Y - 12, "시작: unshare -U", 13, INFO, KR, "start", 600)

# Left 1: Child UID 0
d.tone(L_X, L1_Y, L_W, L1_H, OK, r=6, op="12", sw=1.1)
d.t(L_X + L_W // 2, L1_Y + 28, "내부 root", 13, OK, KR, "middle", 600)
d.t(L_X + L_W // 2, L1_Y + 52, "UID 0 · GID 0", 12, INK, MONO, "middle", 600)
d.t(L_X + L_W // 2, L1_Y + 72, "level 1", 11, MUTED, MONO, "middle")

# Left 2: Child UID 1 + overflowuid
d.box(L_X, L2_Y, L_W, L2_H, fill=PAPER2, stroke=INFO, sw=1.0, r=6)
d.t(L_X + L_W // 2, L2_Y + 28, "일반 UID", 13, INK, KR, "middle", 600)
d.t(L_X + L_W // 2, L2_Y + 50, "UID 1..65535", 11, INFO, MONO, "middle", 600)
d.t(L_X + L_W // 2, L2_Y + 72, "범위 밖→65534", 13, MUTED, KR, "middle")

# Center Top: /etc/subuid
d.box(C_X, C_TOP_Y, C_W, C_TOP_H, fill=PAPER2, stroke=INFO, sw=1.0, r=6)
d.t(CX, C_TOP_Y + 24, "/etc/subuid", 12, INFO, MONO, "middle", 600)
d.t(CX, C_TOP_Y + 44, "1001:165536:65536", 11, INK, MONO, "middle")

# Center Mid: uid_map (Focal 1곳)
d.tone(C_X, C_MID_Y, C_W, C_MID_H, ACC, r=6, op="18", sw=1.5)
d.t(CX, C_MID_Y + 24, "uid_map", 12, ACC, MONO, "middle", 600)
d.t(CX, C_MID_Y + 46, "0  1001  1", 12, INK, MONO, "middle", 600)
d.t(CX, C_MID_Y + 66, "1  165536  65535", 11, MUTED, MONO, "middle")

# Center Bot: setgroups = deny
d.tone(C_X, C_BOT_Y, C_W, C_BOT_H, WARN, r=6, op="12", sw=1.1)
d.t(CX, C_BOT_Y + 22, "setgroups", 12, WARN, MONO, "middle", 600)
d.t(CX, C_BOT_Y + 42, "deny (단일)", 13, INK, KR, "middle")

# Right 1: Host UID 1001
d.tone(R_X, R1_Y, R_W, R1_H, OK, r=6, op="12", sw=1.1)
d.t(R_X + R_W // 2, R1_Y + 28, "호스트 계정", 13, OK, KR, "middle", 600)
d.t(R_X + R_W // 2, R1_Y + 52, "UID 1001", 12, INK, MONO, "middle", 600)
d.t(R_X + R_W // 2, R1_Y + 72, "level 0 비특권", 13, MUTED, KR, "middle")

# Right 2: Host Subuid range
d.box(R_X, R2_Y, R_W, R2_H, fill=PAPER2, stroke=INFO, sw=1.0, r=6)
d.t(R_X + R_W // 2, R2_Y + 28, "하위 UID 대역", 13, INK, KR, "middle", 600)
d.t(R_X + R_W // 2, R2_Y + 50, "165536..231070", 11, INFO, MONO, "middle", 600)
d.t(R_X + R_W // 2, R2_Y + 72, "격리 대역", 13, MUTED, KR, "middle")

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("단일 매핑", OK),
        ("위임·대역", INFO),
        ("uid_map(핵심)", ACC),
        ("setgroups 제약", WARN),
    ],
)

out = ASSETS / "04-02.uid-gid-remap-boundary.svg"
d.save(str(out))
print(f"wrote {out.name}")
