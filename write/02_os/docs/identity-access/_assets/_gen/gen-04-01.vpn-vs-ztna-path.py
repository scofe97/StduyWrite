#!/usr/bin/env python3
# 사실 출처: NIST SP 800-207(Zero Trust Architecture §2.1·§3.1), RFC 4301(IPsec), RFC 8446(TLS 1.3), Cloudflare Tunnel/Access Docs, Twingate Connectors Docs, Teleport Proxy Docs
# 타입 스펙: type-architecture
"""Client VPN 의 경계 신뢰·L3 서브넷 과노출 경로와 ZTNA·Access Proxy 의 아웃바운드 역방향 커넥터·단일 앱 L7 접근 경로 대조."""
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

from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 992, 556
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "REMOTE ACCESS PATH · VPN VS ZTNA",
    "Client VPN L3 과노출과 ZTNA 단일 앱 경로",
    "위 트랙은 원격 단말 198.51.100.25가 IKEv2(UDP 500·4500) 협상과 ESP(IP 프로토콜 50, NAT 통과 시 UDP 4500 캡슐) 터널로 인바운드가 열린 VPN 게이트웨이 203.0.113.10에 접속해 내부망 192.0.2.0/24 전체(웹 앱과 내부 DB·SSH)에 L3로 노출되는 흐름을 보인다. 아래 트랙은 내부 커넥터가 Access Proxy로 아웃바운드 TLS 7844/443 역방향 터널을 먼저 열고, 원격 단말의 HTTPS 443 요청을 Access Proxy와 IdP·PDP가 신원·MFA·JWT로 검증한 뒤 허용된 단일 앱 192.0.2.10:8443에만 L7로 전달하는 흐름을 대조한다.",
    lead="VPN 은 경계 통과 뒤 내부 CIDR 전체를 L3 로 열지만, ZTNA 는 아웃바운드 역연결과 요청별 신원 검증으로 단일 앱만 노출합니다",
)

# ── 1. Zones (drawn first) ──────────────────────────────────────────────────
d.zone(16, 108, 152, 384, "원격 단말", size=13, c=MUTED)
d.zone(188, 108, 128, 384, "공용 인터넷", size=13, c=MUTED)
d.zone(336, 108, 192, 384, "경계 · IdP-PDP", size=13, c=MUTED)
d.zone(544, 108, 400, 384, "내부망 192.0.2.0/24", size=13, c=MUTED)

# Track separator
d.line(16, 296, 944, 296, RULE, 1.0, "6 4")

# ── 2. Orthogonal Connectors (drawn before boxes for clean z-order) ─────────
# Track A: Client VPN (y = 208)
d.arrow([(156, 208), (194, 208)], WARN, "warn")
d.t(176, 196, "A1", 11, WARN, MONO, weight=600)

d.arrow([(308, 208), (346, 208)], WARN, "warn")
d.t(328, 196, "A2", 11, WARN, MONO, weight=600)

# VPN GW (516) -> internal split (644) -> App (676, 176) & DB/SSH (676, 244)
d.arrow([(516, 208), (644, 208), (644, 176), (674, 176)], BAD, "bad")
d.arrow([(516, 208), (644, 208), (644, 244), (674, 244)], BAD, "bad")
d.t(594, 196, "A3 L3 전체", 13, BAD, KR, weight=600)

# Track B: ZTNA / Access Proxy
# B2: Client (156, 404) -> Internet TLS (196, 404)
d.arrow([(156, 404), (194, 404)], OK, "ok")
d.t(176, 392, "B2", 11, OK, MONO, weight=600)

# B3: Internet TLS (308, 404) -> Access Proxy (348, 404)
d.arrow([(308, 404), (346, 404)], OK, "ok")
d.t(328, 392, "B3", 11, OK, MONO, weight=600)

# B1: Connector (636, 384) -> Access Proxy (516, 384) [OUTBOUND REVERSE TUNNEL, right -> left]
d.arrow([(636, 384), (518, 384)], INFO, "info", dash="5 3")
d.t(590, 372, "B1 역연결", 13, INFO, KR, weight=600)

# B4: Access Proxy (516, 424) -> Connector (636, 424) [VERIFIED L7 FORWARD, left -> right]
d.arrow([(516, 424), (634, 424)], OK, "ok")
d.t(590, 444, "B4 L7 전달", 13, OK, KR, weight=600)

# Connector (760, 388) -> Allowed App (796, 368) [single app only]
d.arrow([(760, 388), (776, 388), (776, 368), (794, 368)], OK, "ok")

# ── 3. Track A Nodes: Client VPN ────────────────────────────────────────────
d.t(24, 144, "A · Client VPN", 12, WARN, MONO, anchor="start", weight=600)

# Remote Client (VPN)
d.tone(24, 164, 132, 88, WARN, r=6, op="12", sw=1.1)
d.t(90, 188, "VPN 클라이언트", 13, INK, KR, weight=600)
d.t(90, 212, "198.51.100.25", 11, WARN, MONO, weight=600)
d.t(90, 236, "시작: 사내망 접속", 13, MUTED, KR)

# Public Internet (IKEv2 / ESP)
d.tone(196, 164, 112, 88, WARN, r=6, op="10", sw=1.0)
d.t(252, 184, "IKEv2 · ESP", 12, WARN, MONO, weight=600)
d.t(252, 204, "UDP 500·4500", 11, INK, MONO)
d.t(252, 224, "ESP IP 50", 11, INK, MONO)
d.t(252, 244, "협상 · L3 캡슐", 13, MUTED, KR)

# VPN Gateway
d.tone(348, 164, 168, 88, WARN, r=6, op="12", sw=1.1)
d.t(432, 188, "VPN 게이트웨이", 13, WARN, KR, weight=600)
d.t(432, 212, "203.0.113.10:4500", 11, INK, MONO)
d.t(432, 236, "인바운드 · 1회 인증", 13, BAD, KR)

# Internal Target 1 (App)
d.tone(676, 148, 256, 56, BAD, r=6, op="10", sw=1.0)
d.t(692, 172, "사내 웹 앱", 13, INK, KR, anchor="start", weight=600)
d.t(920, 172, "192.0.2.10:8443", 11, BAD, MONO, anchor="end")
d.t(692, 194, "L3 직접 도달 (허용 대상)", 13, MUTED, KR, anchor="start")

# Internal Target 2 (DB/SSH overexposed)
d.tone(676, 216, 256, 56, BAD, r=6, op="14", sw=1.2)
d.t(692, 240, "내부 DB · SSH", 13, INK, KR, anchor="start", weight=600)
d.t(920, 240, "192.0.2.20:5432", 11, BAD, MONO, anchor="end")
d.t(692, 262, "미허용 자산 노출 · 스캔", 13, BAD, KR, anchor="start")

# ── 4. Track B Nodes: ZTNA / Access Proxy ───────────────────────────────────
d.t(24, 324, "B · ZTNA Proxy", 12, OK, MONO, anchor="start", weight=600)

# Remote Client (Browser/CLI)
d.tone(24, 360, 132, 88, OK, r=6, op="12", sw=1.1)
d.t(90, 384, "브라우저 · CLI", 13, INK, KR, weight=600)
d.t(90, 408, "198.51.100.25", 11, OK, MONO, weight=600)
d.t(90, 432, "시작: 앱 HTTPS", 13, MUTED, KR)

# Public Internet (TLS 1.3)
d.tone(196, 368, 112, 72, OK, r=6, op="10", sw=1.0)
d.t(252, 392, "TLS 1.3", 12, OK, MONO, weight=600)
d.t(252, 412, "TCP 443", 11, INK, MONO)
d.t(252, 432, "IdP 토큰 · MFA", 13, MUTED, KR)

# Access Proxy (PEP) + IdP/PDP — FOCAL (ACC, single focal point)
d.tone(348, 348, 168, 112, ACC, r=8, op="12", sw=1.4)
d.t(432, 372, "Access Proxy (PEP)", 12, ACC, MONO, weight=600)
d.t(432, 394, "IdP · PDP 정책 검증", 13, INK, KR, weight=600)
d.t(432, 418, "JWT · 단말 확인", 13, ACC, KR)
d.t(432, 442, "요청별 최소 권한", 13, MUTED, KR)

# Outbound Connector inside internal network
d.tone(636, 360, 124, 88, INFO, r=6, op="12", sw=1.1)
d.t(698, 384, "역방향 커넥터", 13, INFO, KR, weight=600)
d.t(698, 408, "인바운드 0포트", 13, OK, KR, weight=600)
d.t(698, 432, "TLS 7844·443", 11, MUTED, MONO)

# Internal Target 1 (Allowed App only)
d.tone(796, 340, 136, 56, OK, r=6, op="12", sw=1.1)
d.t(864, 364, "허용 앱 (L7)", 13, OK, KR, weight=600)
d.t(864, 384, "192.0.2.10:8443", 11, INK, MONO)

# Internal Target 2 (Unreachable DB/SSH)
d.box(796, 412, 136, 56, PAPER2, RULE, sw=0.9, r=6)
d.t(864, 436, "내부 DB · SSH", 13, MUTED, KR, weight=600)
d.t(864, 456, "경로 없음 · 차단", 13, BAD, KR)

# ── 5. Legend ───────────────────────────────────────────────────────────────
d.legend(
    512,
    [
        ("핵심 통제(PEP·PDP)", ACC),
        ("최소 권한 L7 허용", OK),
        ("아웃바운드 역연결", INFO),
        ("경계 VPN 터널", WARN),
        ("L3 과노출 · 차단", BAD),
    ],
)

out = os.path.join(ASSETS, "04-01.vpn-vs-ztna-path.svg")
d.save(out)
print("wrote", out)
