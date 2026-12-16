#!/usr/bin/env python3
# 타입 스펙: type-data-flow
# 외부 클라이언트 패킷이 물리 NIC → 가상 스위치(Linux Bridge) → VM vNIC 로 가는 경로.
# 레인 = 네트워크 모드(Bridge / NAT 포트 포워딩), 단계 = 5칸. 칩 = 그 지점의 패킷 목적지(dst IP:포트).
# 축약: 스펙의 역할 레인·입출력 칩 대신 모드 레인·dst 칩으로 변형했다(값이 단계마다 움직이는 흐름이 논지라서).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 464
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · DATA FLOW",
    "Bridge 모드와 NAT 모드의 패킷 경로",
    "외부 클라이언트의 요청 패킷이 물리 NIC, 가상 스위치, VM vNIC 로 가는 동안 목적지 주소가 어디서 바뀌는지 Bridge 모드와 NAT 포트 포워딩 모드를 나란히 보여 준다.",
    "칩은 그 지점의 패킷 목적지(dst IP:포트)입니다. Bridge 는 끝까지 같고 NAT 는 DNAT 지점에서 바뀝니다.",
)

NODE_W, NODE_H = 144, 56
COL_X0, COL_STRIDE = 24, 192  # 24, 216, 408, 600, 792 -> 끝 936
ZONE_X, ZONE_W = 12, 936
ROW_Y = [140, 296]  # 노드 상단
ZONE_Y = [112, 268]
ZONE_H = 132
CHIP_DY = 82  # 노드 상단 기준 칩 중심 (노드 바닥 56 + 간격 16 + 반높이 10)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 행 정의: (제목, [(title, sub, tone, dst, dst_color, dashed)])
BR_DST = "192.168.0.50:80"
rows = [
    (
        "Bridge 모드",
        [
            ("외부 클라이언트", "192.168.0.77", INFO, BR_DST, MUTED, False),
            ("물리 NIC", "eth0 · 브리지 포트", INFO, BR_DST, MUTED, False),
            ("주소 변환 없음", "L3 변환 생략", None, BR_DST, MUTED, True),
            ("가상 스위치", "br0 · MAC 학습·전달", OK, BR_DST, MUTED, False),
            ("VM vNIC", "192.168.0.50", INFO, BR_DST, MUTED, False),
        ],
    ),
    (
        "NAT 모드 · 포트 포워딩",
        [
            ("외부 클라이언트", "192.168.0.77", INFO, "192.168.0.10:8080", MUTED, False),
            ("물리 NIC", "eth0 · 192.168.0.10", INFO, "192.168.0.10:8080", MUTED, False),
            ("DNAT", "호스트 netfilter", ACC, "192.168.122.50:80", ACC, False),
            ("가상 스위치", "virbr0 · 내부 브리지", OK, "192.168.122.50:80", MUTED, False),
            ("VM vNIC", "192.168.122.50", INFO, "192.168.122.50:80", MUTED, False),
        ],
    ),
]

for ri, (rtitle, nodes) in enumerate(rows):
    d.zone(ZONE_X, ZONE_Y[ri], ZONE_W, ZONE_H, rtitle, 13, INK)
    y = ROW_Y[ri]
    # 화살표 먼저
    for ci in range(4):
        x_from = COL_X0 + ci * COL_STRIDE + NODE_W
        x_to = COL_X0 + (ci + 1) * COL_STRIDE - 2
        d.arrow([(x_from, y + NODE_H // 2), (x_to, y + NODE_H // 2)], c=INFO, m="info", sw=1.5)
    for ci, (title, sub, tone, dst, dst_c, dashed) in enumerate(nodes):
        x = COL_X0 + ci * COL_STRIDE
        cx = x + NODE_W // 2
        if dashed:
            d.o.append(
                f'<rect x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="6" fill="none" '
                f'stroke="{MUTED}" stroke-width="1" stroke-dasharray="4 4"/>'
            )
            tc, sc = MUTED, MUTED
        elif tone == ACC:
            d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="12", sw=1.4)
            tc, sc = INK, ACC
        else:
            d.tone(x, y, NODE_W, NODE_H, tone, r=6, op="10", sw=1.0)
            tc, sc = INK, MUTED
        d.t(cx, y + 24, title, 13, tc, fam_of(title), "middle", 600)
        d.t(cx, y + 44, sub, 11, sc, fam_of(sub), "middle", 400)
        d.chip(cx, y + CHIP_DY, dst, dst_c, 11)

d.legend(
    424,
    [
        ("요청 패킷 진행", INFO),
        ("주소 변환 지점", ACC),
        ("가상 스위치", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.vnet-bridge-vs-nat.svg"))
print("wrote:", out)
