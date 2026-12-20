#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
# 사실 출처: OrbStack Ubuntu 26.04.1 LTS (Linux 7.2.12, Docker 29.1.3, alpine:3.20) 실측 (2026-12-21)
"""일반계정(UID 1001) docker run과 unshare -U --map-root-user의 상하 트랙 1:1 실행·관측 경로 비교."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 520
LEG_Y = 472
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def draw_zone(d_obj, x, y, w, h, label, size=13, c=MUTED):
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
    "EXPERIMENT · DOCKER RUN VS UNSHARE -U",
    "일반계정 docker run 대 unshare -U 대조",
    "상단 트랙 A는 UID 1001 일반계정이 docker.sock을 거쳐 root dockerd로 컨테이너를 띄워 "
    "호스트 ps UID 0과 호스트 동일 user:[4026531837]이 되는 경로다. "
    "하단 트랙 B는 같은 계정이 unshare -U --map-root-user로 uid_map 0 1001 1을 기록해 "
    "내부 UID 0을 호스트 ps UID 1001과 별도 user:[4026532842]로 격리하는 경로다.",
    lead="같은 일반계정(UID 1001)이지만 dockerd 경유는 호스트 root로, unshare -U는 호스트 UID 1001로 격리됩니다",
)

# 1. 상하 비교 트랙 존 (z-order 1)
ZA_Y, Z_H = 104, 156
ZB_Y = 288
draw_zone(d, 16, ZA_Y, 928, Z_H, "TRACK A · docker run", 12, BAD)
draw_zone(d, 16, ZB_Y, 928, Z_H, "TRACK B · unshare -U", 12, OK)

# 4열 박스 균등 배치 (stride = 228, 박스 폭 172, 화살표 간격 56)
XS = [36, 264, 492, 720]
BW, BH = 172, 92
YA = ZA_Y + 40
YB = ZB_Y + 40
YA_CY = YA + BH // 2
YB_CY = YB + BH // 2

# 2. 화살표 먼저 그림 (z-order 2)
a_edges = [("A1", "sock", WARN), ("A2", "init", BAD), ("A3", "ps", BAD)]
for i, (num, sub, col) in enumerate(a_edges):
    x1, x2 = XS[i] + BW, XS[i + 1]
    mx = (x1 + x2) // 2
    mk = "warn" if col == WARN else "bad"
    d.arrow([(x1, YA_CY), (x2, YA_CY)], col, mk, 1.5)
    d.t(mx, YA_CY - 14, num, 11, col, MONO, "middle", 600)
    d.t(mx, YA_CY + 20, sub, 11, MUTED, MONO, "middle")

b_edges = [("B1", "NEWUSER", OK), ("B2", "매핑", OK), ("B3", "ps", OK)]
for i, (num, sub, col) in enumerate(b_edges):
    x1, x2 = XS[i] + BW, XS[i + 1]
    mx = (x1 + x2) // 2
    d.arrow([(x1, YB_CY), (x2, YB_CY)], col, "ok", 1.5)
    d.t(mx, YB_CY - 14, num, 11, col, MONO, "middle", 600)
    is_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(mx, YB_CY + 20, sub, 13 if is_kr else 11, MUTED, KR if is_kr else MONO, "middle")

# 3. 트랙 A 노드 4개
a_nodes = [
    (0, "시작: docker", "UID 1001", "docker 그룹", INFO, False),
    (1, "dockerd", "호스트 UID 0", "NEWUSER 없음", WARN, False),
    (2, "컨테이너", "내부 UID 0", "0 0 4294967295", BAD, False),
    (3, "호스트 관측", "ps: root (0)", "user:[4026531837]", BAD, False),
]
for idx, t1, t2, t3, col, focal in a_nodes:
    x = XS[idx]
    cx = x + BW // 2
    if col == INFO:
        d.box(x, YA, BW, BH, fill=PAPER2, stroke=INFO, sw=1.0, r=6)
    else:
        d.tone(x, YA, BW, BH, col, r=6, op="12", sw=1.1)
    k1 = any("가" <= ch <= "힣" for ch in t1)
    d.t(cx, YA + 26, t1, 13 if k1 else 12, col, KR if k1 else MONO, "middle", 600)
    k2 = any("가" <= ch <= "힣" for ch in t2)
    d.t(cx, YA + 52, t2, 13 if k2 else 11, INK, KR if k2 else MONO, "middle", 600)
    k3 = any("가" <= ch <= "힣" for ch in t3)
    d.t(cx, YA + 76, t3, 13 if k3 else 11, MUTED, KR if k3 else MONO, "middle")

# 4. 트랙 B 노드 4개 (B1 uid_map 이 유일한 Focal)
b_nodes = [
    (0, "시작: unshare", "UID 1001", "일반 계정", INFO, False),
    (1, "uid_map", "0 1001 1", "setgroups deny", ACC, True),
    (2, "격리 셸", "내부 UID 0", "CapEff 41개", OK, False),
    (3, "호스트 관측", "ps: 1001", "user:[4026532842]", OK, False),
]
for idx, t1, t2, t3, col, focal in b_nodes:
    x = XS[idx]
    cx = x + BW // 2
    if focal:
        d.tone(x, YB, BW, BH, ACC, r=6, op="18", sw=1.5)
    elif col == INFO:
        d.box(x, YB, BW, BH, fill=PAPER2, stroke=INFO, sw=1.0, r=6)
    else:
        d.tone(x, YB, BW, BH, col, r=6, op="12", sw=1.1)
    k1 = any("가" <= ch <= "힣" for ch in t1)
    d.t(cx, YB + 26, t1, 13 if k1 else 12, col, KR if k1 else MONO, "middle", 600)
    k2 = any("가" <= ch <= "힣" for ch in t2)
    d.t(cx, YB + 52, t2, 13 if k2 else 11, INK, KR if k2 else MONO, "middle", 600)
    k3 = any("가" <= ch <= "힣" for ch in t3)
    d.t(cx, YB + 76, t3, 13 if k3 else 11, MUTED, KR if k3 else MONO, "middle")

# 5. 범례
d.legend(
    LEG_Y,
    [
        ("시작 계정", INFO),
        ("root 데몬 경유", WARN),
        ("호스트 root 동일", BAD),
        ("uid_map(핵심)", ACC),
        ("비특권 격리", OK),
    ],
)

out = ASSETS / "04-02.docker-root-vs-unshare-userns.svg"
d.save(str(out))
print(f"wrote {out.name}")
