#!/usr/bin/env python3
# 타입 스펙: type-data-flow
# 외부 클라이언트 패킷이 물리 NIC → 가상 스위치(Linux Bridge) → VM vNIC 로 가는 경로.
# 레인 = 네트워크 모드(Bridge / NAT 포트 포워딩), 단계 = 5칸(홉 1~4). 칩 = 그 지점의 패킷 목적지(dst IP:포트).
# 호스트 서버 내부 점선 경계(물리 NIC~VM vNIC)와 DNAT 수동 규칙·라우팅 조건을 명시한다.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 540
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · DATA FLOW",
    "Bridge 모드와 NAT 모드의 패킷 경로",
    "외부 클라이언트의 요청 패킷이 호스트 서버 내부의 물리 NIC, 주소 변환 지점, 가상 스위치, VM vNIC 로 가는 동안 목적지 주소가 어디서 바뀌는지 Bridge 모드와 NAT 포트 포워딩 모드를 1~4 단계로 대비한다.",
    "칩은 그 지점의 패킷 목적지(dst IP:포트)입니다. Bridge 는 끝까지 같고 NAT 는 호스트 안 DNAT 지점에서 바뀝니다.",
)

NODE_W, NODE_H = 148, 56
COL_XS = [24, 216, 404, 592, 780]  # 끝 780 + 148 = 928
ZONE_X, ZONE_W, ZONE_H = 12, 936, 160
ZONE_Y = [108, 284]
HOST_X, HOST_W, HOST_H = 200, 740, 132  # 물리 NIC ~ VM vNIC 포함
HOST_DY = 20  # ZONE_Y 기준 호스트 내부 구획 상단 오프셋
NODE_DY = 52  # ZONE_Y 기준 노드 상단 오프셋
CHIP_DY = 130  # ZONE_Y 기준 칩 중심 (노드 바닥 108 + 간격 12 + 반높이 10)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


BR_DST = "192.168.0.50:80"
rows = [
    (
        "Bridge 모드 · 시작: 외부 HTTP 요청",
        [
            ("외부 클라이언트", "192.168.0.77", INFO, BR_DST, MUTED, False),
            ("물리 NIC", "eth0 · 브리지 포트", INFO, BR_DST, MUTED, False),
            ("주소 변환 없음", "L3 변환 생략", None, BR_DST, MUTED, True),
            ("가상 스위치", "br0 · MAC 전달", OK, BR_DST, MUTED, False),
            ("VM vNIC", "192.168.0.50", INFO, BR_DST, MUTED, False),
        ],
    ),
    (
        "NAT 모드 (포트 포워딩) · 시작: 외부 HTTP 요청",
        [
            ("외부 클라이언트", "192.168.0.77", INFO, "192.168.0.10:8080", MUTED, False),
            ("물리 NIC", "eth0 · 192.168.0.10", INFO, "192.168.0.10:8080", MUTED, False),
            ("DNAT (수동 규칙)", "netfilter · 라우팅", ACC, "192.168.122.50:80", ACC, False),
            ("가상 스위치", "virbr0 · 내부망", OK, "192.168.122.50:80", MUTED, False),
            ("VM vNIC", "192.168.122.50", INFO, "192.168.122.50:80", MUTED, False),
        ],
    ),
]

for ri, (rtitle, nodes) in enumerate(rows):
    zy = ZONE_Y[ri]
    hy = zy + HOST_DY
    y = zy + NODE_DY
    d.zone(ZONE_X, zy, ZONE_W, ZONE_H, rtitle, 13, INK)
    # 호스트 서버 내부 점선 경계 (물리 NIC ~ VM vNIC)
    d.o.append(
        f'<rect x="{HOST_X}" y="{hy}" width="{HOST_W}" height="{HOST_H}" rx="6" fill="{INK}04" '
        f'stroke="{MUTED}" stroke-width="1" stroke-dasharray="5 3"/>'
    )
    d.t(HOST_X + 12, hy + 18, "호스트 서버 내부", 13, MUTED, KR, "start", 600)

    # 화살표 및 단계 번호 (1~4)
    ay = y + NODE_H // 2
    for ci in range(4):
        x_from = COL_XS[ci] + NODE_W
        x_to = COL_XS[ci + 1] - 2
        d.arrow([(x_from, ay), (x_to, ay)], c=INFO, m="info", sw=1.5)
        mx = (x_from + x_to) / 2
        d.t(mx, ay - 9, str(ci + 1), 12, INFO, MONO, "middle", 600)

    for ci, (title, sub, tone, dst, dst_c, dashed) in enumerate(nodes):
        x = COL_XS[ci]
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
        d.t(cx, y + 23, title, 13, tc, fam_of(title), "middle", 600)
        sub_sz = 13 if fam_of(sub) == KR else 11
        d.t(cx, y + 44, sub, sub_sz, sc, fam_of(sub), "middle", 400)
        d.chip(cx, zy + CHIP_DY, dst, dst_c, 11)

# 운영 조건 주석 (y=468)
d.t(
    480,
    468,
    "※ NAT 외부→VM 진입 조건: 수동 DNAT 규칙 · L3 라우팅(ip_forward) · FORWARD 허용",
    13,
    MUTED,
    KR,
    "middle",
    400,
)

# 범례 (y=492, 바닥 여백 24px >= 16px)
d.legend(
    492,
    [
        ("요청 패킷 진행", INFO),
        ("주소 변환 지점", ACC),
        ("가상 스위치", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.vnet-bridge-vs-nat.svg"))
print("wrote:", out)
