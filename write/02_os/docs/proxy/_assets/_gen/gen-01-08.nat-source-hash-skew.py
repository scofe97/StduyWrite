#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""단일 NAT 뒤 클라이언트의 L4 출발지 해시 쏠림 데이터 흐름(Fan-in bottleneck).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, WARN, BAD, INFO, KR, MONO

W, H = 920, 440
LEG_Y = 392
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "PROXY · 01-08 · NAT SOURCE HASH",
    "단일 NAT 뒤 클라이언트의 출발지 해시 쏠림",
    "서로 다른 사설 IP 클라이언트 A(192.168.0.11)·B(192.168.0.12)·C(192.168.0.13)가 "
    "단일 NAT(203.0.113.10)를 지나며 출발지 IP 가 통일되고, L4 출발지 해시가 모든 연결을 "
    "백엔드 B1 한 대(3/3)로 집중시켜 B2·B3 이 유휴(0)로 남는 흐름을 보인다.",
    lead="시작: 서로 다른 클라이언트 셋이 단일 NAT 를 거쳐 L4 출발지 해시로 들어올 때",
)

# 4-column data-flow layout (all coordinates multiples of 4)
COLS = [
    (20, 180, "1 · 클라이언트"),
    (256, 180, "2 · NAT 게이트웨이"),
    (492, 180, "3 · L4 출발지 해시"),
    (728, 172, "4 · 백엔드 배정"),
]

# 1. Step headers & divider
d.line(12, 132, 908, 132, RULE, 0.9)
for idx, (x, w, title) in enumerate(COLS):
    cx = x + w // 2
    if idx == 2:
        d.tone(cx - 72, 96, 144, 28, ACC, r=6, op="14", sw=1.1)
        d.t(cx, 115, title, 12, ACC, KR, "middle", 600)
    else:
        d.t(cx, 115, title, 12, INK, KR, "middle", 600)

# 2. Connectors (drawn before nodes; strictly orthogonal)
# Fan-in: Clients A/B/C -> NAT (x=200 -> 256)
d.arrow([(200, 178), (228, 178), (228, 224), (256, 224)], INFO, "info", 1.5)
d.arrow([(200, 258), (256, 258)], INFO, "info", 1.5)
d.arrow([(200, 338), (228, 338), (228, 292), (256, 292)], INFO, "info", 1.5)

# NAT -> L4 Source Hash (x=436 -> 492)
d.arrow([(436, 258), (492, 258)], ACC, "acc", 1.6)

# L4 Source Hash -> Backend B1 only (x=672 -> 728)
d.arrow([(672, 224), (700, 224), (700, 178), (728, 178)], BAD, "bad", 1.6)

# 3. Col 1: 3 distinct clients (RFC 1918 private addresses)
clients = [
    (148, "클라이언트 A", "192.168.0.11"),
    (228, "클라이언트 B", "192.168.0.12"),
    (308, "클라이언트 C", "192.168.0.13"),
]
for y, name, ip in clients:
    d.box(20, y, 180, 60, PAPER2, INFO, 1.1)
    d.t(110, y + 24, name, 13, INK, KR, "middle", 600)
    d.t(110, y + 46, ip, 12, INFO, MONO, "middle", 600)

# 4. Col 2: Single NAT Gateway (RFC 5737 TEST-NET-3 egress IP)
d.tone(256, 188, 180, 140, WARN, r=6, op="14", sw=1.3)
d.t(346, 216, "SNAT 주소 변환", 13, INK, KR, "middle", 600)
d.t(346, 244, "203.0.113.10", 13, WARN, MONO, "middle", 600)
d.t(346, 272, "출발지 IP 통일", 12, MUTED, KR, "middle")
d.t(346, 296, "포트 :41001~41003", 12, MUTED, MONO, "middle")

# 5. Col 3: L4 Source Hash (FOCAL 1)
d.tone(492, 188, 180, 140, ACC, r=6, op="14", sw=1.6)
d.t(582, 216, "출발지 IP 해시", 13, INK, KR, "middle", 600)
d.t(582, 244, "키: 203.0.113.10", 12, ACC, MONO, "middle", 600)
d.t(582, 272, "포트 제외 · IP 계산", 12, MUTED, KR, "middle")
d.t(582, 296, "hash(IP) → B1", 13, ACC, MONO, "middle", 600)

# 6. Col 4: 3 Backends (B1 overloaded 3/3, B2/B3 idle 0)
d.tone(728, 148, 172, 60, BAD, r=6, op="14", sw=1.4)
d.t(814, 172, "백엔드 B1", 13, INK, KR, "middle", 600)
d.t(814, 194, "연결 3 / 3 (100%)", 12, BAD, MONO, "middle", 600)

for y, name in ((228, "백엔드 B2"), (308, "백엔드 B3")):
    d.box(728, y, 172, 60, PAPER2, RULE, 1.0)
    d.t(814, y + 24, name, 13, MUTED, KR, "middle", 600)
    d.t(814, y + 46, "연결 0 (유휴)", 12, MUTED, KR, "middle")

# 7. Legend
d.legend(
    LEG_Y,
    [
        ("개별 클라이언트", INFO),
        ("NAT IP 통일", WARN),
        ("동일 해시 (focal)", ACC),
        ("단일 백엔드 편중", BAD),
    ],
)

out_path = ASSETS / "01-08.nat-source-hash-skew.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
