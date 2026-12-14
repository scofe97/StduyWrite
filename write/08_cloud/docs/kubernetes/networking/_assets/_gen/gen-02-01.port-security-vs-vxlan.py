#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""OpenStack 포트 보안(anti-spoofing)이 미등록 Pod IP 패킷을 차단하는 경로와 VXLAN 캡슐화로 통과하는 경로 비교."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 480
d = D(
    W, H,
    "KUBERNETES · OPENSTACK PORT SECURITY VS VXLAN",
    "포트 보안 차단 경로와 VXLAN 캡슐화 통과 경로",
    "직접 라우팅 시 미등록 Pod IP 출발 패킷이 OpenStack 포트 보안에서 차단되고, VXLAN 캡슐화로 노드 IP 를 바깥 헤더에 씌우면 통과하는 차이를 비교한다.",
    "하이퍼바이저는 VM 포트에 등록된 노드 IP·MAC 만 통과시키므로, VXLAN 으로 감싸 바깥 출발지를 노드 IP 로 맞춘다",
)

# 4 columns (all multiples of 4)
C1X, C1W = 24, 180
C2X, C2W = 248, 200
C3X, C3W = 492, 204
C4X, C4W = 740, 156

# Row 1: Direct Routing (DROP)
R1_ZONE_Y = 96
R1Y, RH = 120, 108
d.t(C1X, R1_ZONE_Y + 12, "직접 라우팅 — 차단", 13, BAD, KR, "start", 600)

# R1 Box 1: Pod A
d.tone(C1X, R1Y, C1W, RH, INFO, r=8, op="14", sw=1.2)
d.t(C1X + C1W / 2, R1Y + 28, "Pod A (Node 1)", 13, INFO, KR, weight=600)
d.t(C1X + C1W / 2, R1Y + 56, "src 10.244.1.10", 12, INK, MONO)
d.t(C1X + C1W / 2, R1Y + 80, "dst 10.244.2.20", 12, MUTED, MONO)

# R1 Box 2: VM NIC (neutral)
d.box(C2X, R1Y, C2W, RH, PAPER2, RULE, sw=1.1, r=8)
d.t(C2X + C2W / 2, R1Y + 28, "VM 인터페이스", 13, INK, KR, weight=600)
d.t(C2X + C2W / 2, R1Y + 56, "등록 10.0.0.11", 13, MUTED, MONO)
d.t(C2X + C2W / 2, R1Y + 80, "Pod IP 송신", 13, MUTED, KR)

# R1 Box 3: Port Security DROP
d.tone(C3X, R1Y, C3W, RH, BAD, r=8, op="16", sw=1.3)
d.t(C3X + C3W / 2, R1Y + 28, "포트 보안 검사", 13, BAD, KR, weight=600)
d.t(C3X + C3W / 2, R1Y + 56, "10.244.1.10 미등록", 13, INK, MONO)
d.t(C3X + C3W / 2, R1Y + 80, "anti-spoofing DROP", 12, BAD, MONO, weight=600)

# R1 Box 4: Node 2 unreachable
d.tone(C4X, R1Y, C4W, RH, BAD, r=8, op="08", sw=1.0)
d.t(C4X + C4W / 2, R1Y + 28, "Node 2 · Pod B", 13, MUTED, KR, weight=600)
d.t(C4X + C4W / 2, R1Y + 56, "10.244.2.20", 12, MUTED, MONO)
d.t(C4X + C4W / 2, R1Y + 80, "미도달", 13, BAD, KR)

# R1 Arrows
r1_mid = R1Y + RH // 2
d.arrow([(C1X + C1W, r1_mid), (C2X - 4, r1_mid)], INFO, "info")
d.arrow([(C2X + C2W, r1_mid), (C3X - 4, r1_mid)], MUTED, "ar")
d.arrow([(C3X + C3W, r1_mid), (C4X - 4, r1_mid)], BAD, "bad", dash="5,4")

# Divider between Row 1 and Row 2
d.line(24, 248, W - 24, 248, RULE, 0.8, dash="4,4")

# Row 2: VXLAN Overlay (ALLOW)
R2_ZONE_Y = 264
R2Y = 288
d.t(C1X, R2_ZONE_Y + 12, "VXLAN 오버레이 — 통과", 13, OK, KR, "start", 600)

# R2 Box 1: Pod A
d.tone(C1X, R2Y, C1W, RH, INFO, r=8, op="14", sw=1.2)
d.t(C1X + C1W / 2, R2Y + 28, "Pod A (Node 1)", 13, INFO, KR, weight=600)
d.t(C1X + C1W / 2, R2Y + 56, "inner 10.244.1.10", 12, INK, MONO)
d.t(C1X + C1W / 2, R2Y + 80, "dst 10.244.2.20", 12, MUTED, MONO)

# R2 Box 2: Calico VTEP (focal)
d.tone(C2X, R2Y, C2W, RH, ACC, r=8, op="14", sw=1.4)
d.t(C2X + C2W / 2, R2Y + 28, "Calico VTEP 캡슐화", 13, ACC, KR, weight=600)
d.t(C2X + C2W / 2, R2Y + 56, "outer 10.0.0.11→.12", 12, INK, MONO)
d.t(C2X + C2W / 2, R2Y + 80, "UDP 4789 (+50B)", 12, ACC, MONO)

# R2 Box 3: Port Security ALLOW
d.tone(C3X, R2Y, C3W, RH, OK, r=8, op="14", sw=1.2)
d.t(C3X + C3W / 2, R2Y + 28, "포트 보안 검사", 13, OK, KR, weight=600)
d.t(C3X + C3W / 2, R2Y + 56, "10.0.0.11 일치", 13, INK, MONO)
d.t(C3X + C3W / 2, R2Y + 80, "UDP 4789 ALLOW", 12, OK, MONO, weight=600)

# R2 Box 4: Node 2 decapsulate
d.tone(C4X, R2Y, C4W, RH, OK, r=8, op="14", sw=1.2)
d.t(C4X + C4W / 2, R2Y + 28, "Node 2 · Pod B", 13, OK, KR, weight=600)
d.t(C4X + C4W / 2, R2Y + 56, "VTEP 역캡슐화", 13, INK, KR)
d.t(C4X + C4W / 2, R2Y + 80, "정상 도달", 13, OK, KR)

# R2 Arrows
r2_mid = R2Y + RH // 2
d.arrow([(C1X + C1W, r2_mid), (C2X - 4, r2_mid)], INFO, "info")
d.arrow([(C2X + C2W, r2_mid), (C3X - 4, r2_mid)], ACC, "acc")
d.arrow([(C3X + C3W, r2_mid), (C4X - 4, r2_mid)], OK, "ok")

# Legend
d.legend(428, [
    ("Pod 원패킷", INFO),
    ("VXLAN 캡슐화", ACC),
    ("통과 (ALLOW)", OK),
    ("차단 (DROP)", BAD),
])

out = os.path.join(ASSETS, "02-01.port-security-vs-vxlan.svg")
d.save(out)
print("wrote", out)
