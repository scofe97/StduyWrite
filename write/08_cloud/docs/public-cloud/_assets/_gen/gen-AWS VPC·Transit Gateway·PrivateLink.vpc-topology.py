#!/usr/bin/env python3
# 사실 출처: AWS Transit Gateway(how-transit-gateways-work, tgw-route-tables), AWS Direct Connect(WorkingWithVirtualInterfaces), AWS PrivateLink(what-is-privatelink, create-endpoint-service)
# 타입 스펙: type-architecture
"""온프레미스·Direct Connect·Transit Gateway 격리 구조와 중복 CIDR 간 PrivateLink 단방향 경로."""
import importlib.util
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
if not os.path.exists(os.path.join(ASSETS, "dd.py")):
    _p = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    if _p.exists():
        _spec = importlib.util.spec_from_file_location("dd", _p)
        _mod = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        sys.modules["dd"] = _mod

from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 992, 532
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "AWS MULTI-VPC · HYBRID & PRIVATELINK TOPOLOGY",
    "Transit Gateway 격리와 PrivateLink 단방향 경로",
    "온프레미스 192.168.0.0/16이 Direct Connect Transit VIF와 VPN 백업을 통해 Transit Gateway에 연결되고, RT-Prod와 RT-Dev 라우트 테이블이 VPC-A 10.10.0.0/16과 VPC-B 10.20.0.0/16을 격리한다. 하단에서는 동일 CIDR 10.10.0.0/16을 쓰는 Consumer VPC가 Interface Endpoint ENI와 Provider NLB를 거쳐 단방향 L4 사설 경로로 연결된다.",
    lead="허브 라우트 테이블은 비중복 Spoke 를 격리하고, PrivateLink 는 중복 CIDR 간 L4 단방향 연결을 엽니다",
)

# ── 1. Zones (drawn first) ──────────────────────────────────────────────────
d.zone(16, 112, 156, 204, "ON-PREMISES", size=12, c=MUTED)
d.zone(400, 112, 544, 204, "AWS REGION · TRANSIT GATEWAY", size=12, c=MUTED)
d.zone(16, 344, 928, 124, "AWS PRIVATELINK · CIDR 중복 허용 단방향", size=13, c=MUTED)

# ── 2. Orthogonal Connectors (drawn before boxes for clean z-order) ─────────
# On-Prem (x=160) <-> Direct Connect (x=208), top row y=184/192
d.arrow([(160, 204), (180, 204), (180, 184), (206, 184)], OK, "ok")
d.arrow([(208, 192), (188, 192), (188, 212), (162, 212)], OK, "ok")

# On-Prem (x=160) <-> Site-to-Site VPN (x=208), bot row y=268/276 (dashed backup)
d.arrow([(160, 248), (188, 248), (188, 268), (206, 268)], WARN, "warn", dash="4 3")
d.arrow([(208, 276), (180, 276), (180, 256), (162, 256)], WARN, "warn", dash="4 3")

# Direct Connect (352) <-> TGW (416)
d.arrow([(352, 184), (414, 184)], OK, "ok")
d.arrow([(416, 192), (354, 192)], OK, "ok")
d.t(384, 172, "BGP", 11, OK, MONO, weight=600)

# VPN (352) <-> TGW (416)
d.arrow([(352, 268), (414, 268)], WARN, "warn", dash="4 3")
d.arrow([(416, 276), (354, 276)], WARN, "warn", dash="4 3")
d.t(384, 256, "백업", 13, WARN, KR, weight=600)

# TGW (624) <-> VPC-A Prod (704)
d.arrow([(624, 184), (702, 184)], OK, "ok")
d.arrow([(704, 192), (626, 192)], OK, "ok")
d.t(664, 172, "RT-Prod", 11, OK, MONO, weight=600)

# TGW (624) <-> VPC-B Dev (704)
d.arrow([(624, 268), (702, 268)], INFO, "info")
d.arrow([(704, 276), (626, 276)], INFO, "info")
d.t(664, 256, "RT-Dev", 11, INFO, MONO, weight=600)

# Lower Band: PrivateLink unidirectional arrows (y=412)
d.arrow([(208, 412), (266, 412)], OK, "ok")
d.t(236, 400, "호출", 13, OK, KR, weight=600)

d.arrow([(456, 412), (554, 412)], OK, "ok")
d.t(504, 400, "L4 단방향", 13, OK, KR, weight=600)
d.t(504, 436, "역방향 차단", 13, BAD, KR, weight=600)

d.arrow([(712, 412), (766, 412)], OK, "ok")
d.t(740, 400, "전달", 13, OK, KR, weight=600)

# ── 3. Upper Band Nodes ─────────────────────────────────────────────────────
# On-Premises
d.tone(28, 184, 132, 92, INFO, r=6, op="10", sw=1.0)
d.t(94, 210, "데이터센터", 13, INK, KR, weight=600)
d.t(94, 232, "192.168.0.0/16", 11, INFO, MONO, weight=600)
d.t(94, 256, "BGP 피어", 13, MUTED, KR)

# Direct Connect (Primary)
d.tone(208, 160, 144, 56, OK, r=6, op="12", sw=1.1)
d.t(280, 182, "Direct Connect", 12, OK, MONO, weight=600)
d.t(280, 202, "Transit VIF (주)", 13, MUTED, KR)

# Site-to-Site VPN (Backup)
d.tone(208, 244, 144, 56, WARN, r=6, op="12", sw=1.0)
d.t(280, 266, "Site-to-Site VPN", 11, WARN, MONO, weight=600)
d.t(280, 286, "IPsec (백업)", 13, MUTED, KR)

# Transit Gateway (Focal 1)
d.tone(416, 132, 208, 172, ACC, r=8, op="12", sw=1.4)
d.t(520, 152, "Transit Gateway", 13, ACC, MONO, weight=600)

# Inner Route Tables inside TGW
d.tone(432, 164, 176, 48, OK, r=4, op="14", sw=1.0)
d.t(520, 184, "RT-Prod", 12, OK, MONO, weight=600)
d.t(520, 202, "10.10 · 192.168", 11, MUTED, MONO)

d.tone(432, 248, 176, 48, INFO, r=4, op="14", sw=1.0)
d.t(520, 268, "RT-Dev", 12, INFO, MONO, weight=600)
d.t(520, 286, "10.20 · 192.168", 11, MUTED, MONO)

# Isolation marker between RT-Prod and RT-Dev inside TGW (gap y=212..248)
d.t(520, 234, "교차 비전파", 13, BAD, KR, weight=600)

# Spoke VPC-A (Prod)
d.box(704, 160, 224, 56, PAPER2, OK, sw=1.1, r=6)
d.t(816, 182, "VPC-A (Prod)", 13, INK, MONO, weight=600)
d.t(816, 202, "10.10.0.0/16", 12, OK, MONO)

# Spoke VPC-B (Dev)
d.box(704, 244, 224, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(816, 266, "VPC-B (Dev)", 13, INK, MONO, weight=600)
d.t(816, 286, "10.20.0.0/16", 12, INFO, MONO)

# Isolation label between VPC-A (bottom 216) and VPC-B (top 244)
d.t(816, 234, "Prod ↔ Dev 차단", 13, BAD, KR, weight=600)

# ── 4. Lower Band Nodes (PrivateLink) ───────────────────────────────────────
# Consumer VPC (overlapping CIDR)
d.tone(32, 376, 176, 72, WARN, r=6, op="10", sw=1.1)
d.t(120, 398, "Consumer VPC", 12, INK, MONO, weight=600)
d.t(120, 418, "10.10.0.0/16", 12, WARN, MONO, weight=600)
d.t(120, 438, "CIDR 중복", 13, WARN, KR)

# Interface Endpoint ENI
d.tone(268, 376, 188, 72, INFO, r=6, op="12", sw=1.1)
d.t(362, 398, "Interface Endpoint", 12, INFO, MONO, weight=600)
d.t(362, 418, "서브넷 ENI", 13, INK, KR)
d.t(362, 438, "Private DNS", 11, MUTED, MONO)

# Endpoint Service (Provider NLB)
d.tone(556, 376, 156, 72, OK, r=6, op="12", sw=1.1)
d.t(634, 398, "Endpoint Service", 12, OK, MONO, weight=600)
d.t(634, 418, "Provider NLB", 12, INK, MONO)
d.t(634, 438, "L4 TCP·UDP", 11, MUTED, MONO)

# Provider VPC (same CIDR)
d.tone(768, 376, 160, 72, WARN, r=6, op="10", sw=1.1)
d.t(848, 398, "Provider VPC", 12, INK, MONO, weight=600)
d.t(848, 418, "10.10.0.0/16", 12, WARN, MONO, weight=600)
d.t(848, 438, "백엔드 대상", 13, MUTED, KR)

# ── 5. Legend ───────────────────────────────────────────────────────────────
d.legend(
    488,
    [
        ("허브 핵심(TGW)", ACC),
        ("주 경로·허용", OK),
        ("백업·CIDR 중복", WARN),
        ("격리·역방향 차단", BAD),
        ("경계·인터페이스", INFO),
    ],
)

out = os.path.join(ASSETS, "AWS VPC·Transit Gateway·PrivateLink.vpc-topology.svg")
d.save(out)
print("wrote", out)
