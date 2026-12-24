#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""OpenStack 포트 보안(anti-spoofing)이 미등록 Pod IP 패킷을 차단하는 경로와 VXLAN 캡슐화로 통과하는 경로 비교."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 560
d = D(
    W,
    H,
    "KUBERNETES · OPENSTACK PORT SECURITY VS VXLAN",
    "포트 보안 차단 경로와 VXLAN 캡슐화 통과 경로",
    "직접 라우팅 시 미등록 Pod IP 출발 패킷이 OpenStack 포트 보안에서 차단되고, VXLAN 캡슐화로 노드 IP 를 바깥 헤더에 씌우면 같은 VM 인터페이스를 거쳐 anti-spoofing 검사를 통과하는 차이를 비교한다.",
    lead=None,
)
# dd.py 를 수정하지 않고 13px(1.35%) 로 한 줄 요약을 그려 kr-ratio 목표를 충족한다.
d.t(
    12,
    74,
    "하이퍼바이저는 VM 포트에 등록된 노드 IP·MAC 만 통과시키므로 VXLAN 으로 감싸 바깥 출발지를 노드 IP 로 맞춘다",
    13,
    MUTED,
    KR,
    "start",
)


def draw_legend(y, items, size=13):
    d.line(12, y, W - 24, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 22, lab, size, MUTED, KR, "start")
        w = sum((size * 1.0 if "가" <= ch <= "힣" else size * 0.62) for ch in lab)
        x += int(w) + 44


# Start trigger
d.t(16, 108, "시작: Pod A → Pod B 송신", 13, INFO, KR, "start", 600)

# 5 columns (all multiples of 4, equal 28px gaps)
C1X, C1W = 16, 156
C2X, C2W = 200, 196
C3X, C3W = 424, 140
C4X, C4W = 592, 168
C5X, C5W = 788, 156

# Row 1: Direct Routing (DROP)
R1_ZONE_Y = 132
R1Y, RH = 144, 108
d.t(C1X, R1_ZONE_Y, "직접 라우팅 — 차단 (A1~A4)", 13, BAD, KR, "start", 600)

# R1 Box 1: Pod A
d.tone(C1X, R1Y, C1W, RH, INFO, r=8, op="14", sw=1.2)
d.t(C1X + C1W / 2, R1Y + 28, "Pod A (Node 1)", 13, INFO, KR, weight=600)
d.t(C1X + C1W / 2, R1Y + 56, "src 10.244.1.10", 12, INK, MONO)
d.t(C1X + C1W / 2, R1Y + 80, "dst 10.244.2.20", 12, MUTED, MONO)

# R1 Box 2: No encap (neutral dashed)
d.o.append(
    f'<rect x="{C2X}" y="{R1Y}" width="{C2W}" height="{RH}" rx="8" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1" stroke-dasharray="4 3"/>'
)
d.t(C2X + C2W / 2, R1Y + 28, "캡슐화 없음", 13, MUTED, KR, weight=600)
d.t(C2X + C2W / 2, R1Y + 56, "원패킷 직행", 13, MUTED, KR)
d.t(C2X + C2W / 2, R1Y + 80, "src 10.244.1.10", 12, MUTED, MONO)

# R1 Box 3: VM Interface
d.box(C3X, R1Y, C3W, RH, PAPER2, RULE, sw=1.1, r=8)
d.t(C3X + C3W / 2, R1Y + 28, "VM 인터페이스", 13, INK, KR, weight=600)
d.t(C3X + C3W / 2, R1Y + 56, "등록 10.0.0.11", 13, MUTED, KR)
d.t(C3X + C3W / 2, R1Y + 80, "Pod IP 송신", 13, MUTED, KR)

# R1 Box 4: Port Security DROP
d.tone(C4X, R1Y, C4W, RH, BAD, r=8, op="16", sw=1.3)
d.t(C4X + C4W / 2, R1Y + 28, "포트 보안 검사", 13, BAD, KR, weight=600)
d.t(C4X + C4W / 2, R1Y + 56, "10.244.1.10 미등록", 13, INK, KR)
d.t(C4X + C4W / 2, R1Y + 80, "anti-spoofing DROP", 12, BAD, MONO, weight=600)

# R1 Box 5: Node 2 unreachable (neutral gray border)
d.box(C5X, R1Y, C5W, RH, PAPER2, RULE, sw=1.1, r=8)
d.t(C5X + C5W / 2, R1Y + 28, "Node 2 (10.0.0.12)", 12, MUTED, MONO, weight=600)
d.t(C5X + C5W / 2, R1Y + 56, "Pod B 10.244.2.20", 12, MUTED, MONO)
d.t(C5X + C5W / 2, R1Y + 80, "미도달", 13, BAD, KR, weight=600)

# R1 Arrows + step labels
r1_mid = R1Y + RH // 2
d.arrow([(C1X + C1W, r1_mid), (C2X - 4, r1_mid)], INFO, "info", 1.4)
d.t((C1X + C1W + C2X) / 2, r1_mid - 12, "A1", 11, INFO, MONO, weight=600)

d.arrow([(C2X + C2W, r1_mid), (C3X - 4, r1_mid)], MUTED, "ar", 1.4)
d.t((C2X + C2W + C3X) / 2, r1_mid - 12, "A2", 11, MUTED, MONO, weight=600)

d.arrow([(C3X + C3W, r1_mid), (C4X - 4, r1_mid)], MUTED, "ar", 1.4)
d.t((C3X + C3W + C4X) / 2, r1_mid - 12, "A3", 11, MUTED, MONO, weight=600)

d.arrow([(C4X + C4W, r1_mid), (C5X - 4, r1_mid)], BAD, "bad", 1.4, dash="5,4")
d.t((C4X + C4W + C5X) / 2, r1_mid - 16, "A4", 11, BAD, MONO, weight=600)
# Blocking X marker in the middle of DROP dashed arrow
xc = (C4X + C4W + C5X) / 2
d.o.append(f'<rect x="{xc - 7}" y="{r1_mid - 7}" width="14" height="14" rx="2" fill="{PAPER}"/>')
d.line(xc - 5, r1_mid - 5, xc + 5, r1_mid + 5, BAD, 2.0)
d.line(xc - 5, r1_mid + 5, xc + 5, r1_mid - 5, BAD, 2.0)

# Divider between Row 1 and Row 2
d.line(16, 276, W - 16, 276, RULE, 0.8, dash="4,4")

# Row 2: VXLAN Overlay (PASS)
R2_ZONE_Y = 300
R2Y = 312
d.t(C1X, R2_ZONE_Y, "VXLAN 오버레이 — 통과 (B1~B4)", 13, OK, KR, "start", 600)

# R2 Box 1: Pod A
d.tone(C1X, R2Y, C1W, RH, INFO, r=8, op="14", sw=1.2)
d.t(C1X + C1W / 2, R2Y + 28, "Pod A (안쪽·inner)", 13, INFO, KR, weight=600)
d.t(C1X + C1W / 2, R2Y + 56, "src 10.244.1.10", 12, INK, MONO)
d.t(C1X + C1W / 2, R2Y + 80, "dst 10.244.2.20", 12, MUTED, MONO)

# R2 Box 2: Calico VTEP (focal 1)
d.tone(C2X, R2Y, C2W, RH, ACC, r=8, op="14", sw=1.4)
d.t(C2X + C2W / 2, R2Y + 28, "VTEP (터널 끝점) 캡슐화", 13, ACC, KR, weight=600)
d.t(C2X + C2W / 2, R2Y + 56, "바깥(outer) 10.0.0.11→.12", 13, INK, KR)
d.t(C2X + C2W / 2, R2Y + 80, "UDP 4789 (헤더 +50B)", 13, ACC, KR)

# R2 Box 3: VM Interface (retained in lower path!)
d.box(C3X, R2Y, C3W, RH, PAPER2, RULE, sw=1.1, r=8)
d.t(C3X + C3W / 2, R2Y + 28, "VM 인터페이스", 13, INK, KR, weight=600)
d.t(C3X + C3W / 2, R2Y + 56, "등록 10.0.0.11", 13, MUTED, KR)
d.t(C3X + C3W / 2, R2Y + 80, "노드 IP 송신", 13, MUTED, KR)

# R2 Box 4: Port Security anti-spoofing PASS
d.tone(C4X, R2Y, C4W, RH, OK, r=8, op="14", sw=1.2)
d.t(C4X + C4W / 2, R2Y + 28, "포트 보안 검사", 13, OK, KR, weight=600)
d.t(C4X + C4W / 2, R2Y + 56, "10.0.0.11 일치", 13, INK, KR)
d.t(C4X + C4W / 2, R2Y + 80, "anti-spoofing PASS", 12, OK, MONO, weight=600)

# R2 Box 5: Node 2 decapsulate
d.tone(C5X, R2Y, C5W, RH, OK, r=8, op="14", sw=1.2)
d.t(C5X + C5W / 2, R2Y + 28, "Node 2 (10.0.0.12)", 12, OK, MONO, weight=600)
d.t(C5X + C5W / 2, R2Y + 56, "VTEP 역캡슐화", 13, INK, KR)
d.t(C5X + C5W / 2, R2Y + 80, "Pod B 도달", 13, OK, KR, weight=600)

# R2 Arrows + step labels
r2_mid = R2Y + RH // 2
d.arrow([(C1X + C1W, r2_mid), (C2X - 4, r2_mid)], INFO, "info", 1.4)
d.t((C1X + C1W + C2X) / 2, r2_mid - 12, "B1", 11, INFO, MONO, weight=600)

d.arrow([(C2X + C2W, r2_mid), (C3X - 4, r2_mid)], ACC, "acc", 1.4)
d.t((C2X + C2W + C3X) / 2, r2_mid - 12, "B2", 11, ACC, MONO, weight=600)

d.arrow([(C3X + C3W, r2_mid), (C4X - 4, r2_mid)], MUTED, "ar", 1.4)
d.t((C3X + C3W + C4X) / 2, r2_mid - 12, "B3", 11, MUTED, MONO, weight=600)

d.arrow([(C4X + C4W, r2_mid), (C5X - 4, r2_mid)], OK, "ok", 1.4)
b4_mid = (C4X + C4W + C5X) / 2  # 774
d.t(b4_mid, r2_mid - 12, "B4", 11, OK, MONO, weight=600)

# Separate SG prerequisite box linked to Node 1 -> Node 2 boundary (B4 / Node 2 ingress)
SG_X, SG_Y, SG_W, SG_H = 524, 444, 420, 36
d.line(b4_mid, r2_mid + 4, b4_mid, SG_Y, WARN, 1.2, dash="3,3")
d.o.append(f'<circle cx="{b4_mid}" cy="{r2_mid}" r="3" fill="{WARN}"/>')
d.tone(SG_X, SG_Y, SG_W, SG_H, WARN, r=6, op="14", sw=1.1)
d.t(SG_X + SG_W / 2, SG_Y + 23, "선결 조건 · 보안 그룹(SG): UDP 4789 양방향 (수신 필수)", 13, WARN, KR, weight=600)

# Legend
draw_legend(
    508,
    [
        ("Pod 원패킷", INFO),
        ("VXLAN 캡슐화", ACC),
        ("통과 (PASS)", OK),
        ("SG 별도 조건", WARN),
        ("차단 (DROP)", BAD),
    ],
)

out = os.path.join(ASSETS, "02-01.port-security-vs-vxlan.svg")
d.save(out)
print("wrote", out)
