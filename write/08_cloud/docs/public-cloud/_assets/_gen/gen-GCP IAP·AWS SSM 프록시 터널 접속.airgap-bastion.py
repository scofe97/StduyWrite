#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: GCP IAP TCP forwarding(using-tcp-forwarding), OpenSSH ssh(1) -W/-L, GCP VPC Firewalls & Private Google Access
# 타입 스펙: type-architecture
"""GCP IAP 위 Bastion ProxyCommand(-W %h:%p)·로컬 포트포워딩(-L)·Air-gap Egress 격리(1000 DENY / 900 ALLOW) 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 564
LEG_Y = 516
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "GCP IAP · BASTION PROXYCOMMAND & AIR-GAP EGRESS ISOLATION",
    "IAP 위 Bastion -W 중계와 Air-gap Egress 격리",
    "로컬 브라우저(localhost:8080)가 로컬 PC의 SSH -L 8080:localhost:80과 ProxyCommand -W %h:%p를 통해 "
    "GCP IAP(35.235.240.0/20)를 거쳐 Bastion(10.200.0.10)으로 진입한다. Bastion은 Air-gap 노드(10.200.0.20/.30)로 "
    "TCP 22 터널(안에 -L :80 포워딩)을 중계하고 내부 DNS(:53)와 Registry(:443/:5000)를 제공한다. Air-gap 노드는 외부 IP와 PGA를 끄고 "
    "Egress 900 내부 허용과 1000 0.0.0.0/0 차단으로 외부 인터넷 직통을 막는다.",
    lead="Bastion(10.200.0.10)만 IAP·외부 반입 경계에 두고, Air-gap 노드(10.200.0.20/.30)는 Egress 900 내부 허용·1000 외부 차단으로 격리합니다",
)

# ── 1. Zones (drawn first, max 2 flat zones) ───────────────────────────────
d.zone(424, 112, 208, 284, "BASTION · 10.200.0.10", size=12, c=MUTED)
d.zone(728, 112, 256, 284, "AIR-GAP · PGA OFF", size=12, c=MUTED)

# ── 2. Orthogonal Connectors (drawn before boxes for clean z-order) ────────
# 1: 로컬 브라우저 (y=300) -> 로컬 PC (y=252), x=96 (vertical 48px)
d.arrow([(96, 300), (96, 252)], INFO, "info", 1.5)
d.t(108, 280, "1 :8080", 10, INFO, MONO, "start", 700)

# 2: 로컬 PC (x=176) -> GCP IAP (x=228), y=200 (horizontal 52px)
d.arrow([(176, 200), (228, 200)], INFO, "info", 1.5)
d.t(202, 186, "2 :443", 10, INFO, MONO, "middle", 700)

# 3: GCP IAP (x=364) -> Bastion (x=436), y=200 (horizontal 72px; clear gap 364..424)
d.arrow([(364, 200), (436, 200)], OK, "ok", 1.6)
d.t(394, 186, "3 :22", 10, OK, MONO, "middle", 700)

# 4: Bastion (x=620) -> Air-gap 노드 1 (x=740), y=200 (horizontal 120px; zone gap 632..728 = 96px)
d.arrow([(620, 200), (740, 200)], ACC, "acc", 1.8)
d.t(680, 184, "4 -W %h:%p", 10, ACC, MONO, "middle", 700)
d.t(680, 216, ":22", 10, ACC, MONO, "middle", 600)
d.t(680, 234, "(안에 -L :80)", 13, ACC, KR, "middle", 600)

# 5: Air-gap 노드 2 (x=740) -> 내부 DNS·Registry (x=620), y=332 (horizontal 120px, right->left)
d.arrow([(740, 332), (620, 332)], OK, "ok", 1.6)
d.t(680, 316, "5 900 ALLOW", 10, OK, MONO, "middle", 700)
d.t(680, 350, ":53", 10, OK, MONO, "middle", 600)
d.t(680, 366, ":443 · :5000", 10, OK, MONO, "middle", 600)

# 6: 내부 DNS·Registry (y=380) -> 외부 인터넷 (y=432), x=528 (vertical 52px, dashed)
d.arrow([(528, 380), (528, 432)], WARN, "warn", 1.5, dash="4 3")
d.t(540, 416, "6 반입", 13, WARN, KR, "start", 600)

# 7: Air-gap 노드 2 (y=380) -> 외부 Egress 차단 (y=432), x=856 (vertical 52px, dashed)
d.arrow([(856, 380), (856, 432)], BAD, "bad", 1.5, dash="4 3")
d.t(868, 416, "7 1000 DENY", 10, BAD, MONO, "start", 700)

# ── 3. Nodes ───────────────────────────────────────────────────────────────
# Node 1: 로컬 PC
d.box(16, 148, 160, 104, PAPER2, INFO, sw=1.1, r=6)
d.t(96, 172, "로컬 PC (SSH)", 13, INK, KR, "middle", 600)
d.t(96, 196, "-L 8080:localhost:80", 10, INFO, MONO, "middle", 600)
d.t(96, 218, "ProxyCommand -W %h:%p", 10, MUTED, MONO, "middle")
d.t(96, 238, "google_compute_engine", 10, MUTED, MONO, "middle")

# Node 2: 로컬 브라우저 (시작 트리거)
d.tone(16, 300, 160, 68, INFO, r=6, op="10", sw=1.1)
d.t(96, 326, "시작: 웹 UI 요청", 13, INK, KR, "middle", 600)
d.t(96, 350, "localhost:8080", 11, INFO, MONO, "middle", 600)

# Node 3: GCP IAP
d.box(228, 148, 136, 104, PAPER2, INFO, sw=1.1, r=6)
d.t(296, 176, "GCP IAP", 13, INK, MONO, "middle", 600)
d.t(296, 204, "35.235.240.0/20", 10, INFO, MONO, "middle", 600)
d.t(296, 228, "IAM 검증 · 중계", 13, MUTED, KR, "middle")

# Node 4: Bastion (Focal)
d.tone(436, 148, 184, 104, ACC, r=6, op="18", sw=1.5)
d.t(528, 176, "Bastion (점프·미러)", 13, ACC, KR, "middle", 600)
d.t(528, 202, "10.200.0.10 · 외부 IP", 13, INK, KR, "middle", 600)
d.t(528, 228, "sshd → %h:%p 전달", 13, MUTED, KR, "middle")

# Node 5: 내부 DNS · Registry (Bastion 제공)
d.tone(436, 288, 184, 92, OK, r=6, op="10", sw=1.1)
d.t(528, 314, "내부 DNS · Registry", 13, OK, KR, "middle", 600)
d.t(528, 340, "DNS :53", 11, INK, MONO, "middle")
d.t(528, 362, "Registry :443 · :5000", 10, MUTED, MONO, "middle")

# Node 6: Air-gap 노드 1
d.box(740, 148, 232, 104, PAPER2, INFO, sw=1.1, r=6)
d.t(856, 176, "Air-gap 노드 1", 13, INK, KR, "middle", 600)
d.t(856, 202, "10.200.0.20 · 외부 IP 0", 13, INFO, KR, "middle", 600)
d.t(856, 228, ":22 SSH · :80 웹 UI", 13, MUTED, KR, "middle")

# Node 7: Air-gap 노드 2
d.box(740, 288, 232, 92, PAPER2, INFO, sw=1.1, r=6)
d.t(856, 314, "Air-gap 노드 2", 13, INK, KR, "middle", 600)
d.t(856, 340, "10.200.0.30 · 외부 IP 0", 13, INFO, KR, "middle", 600)
d.t(856, 364, "900 내부 · 1000 차단", 13, MUTED, KR, "middle")

# Node 8: 외부 인터넷 (Bastion 반입 전용)
d.tone(436, 432, 184, 68, WARN, r=6, op="12", sw=1.1)
d.t(528, 458, "외부 인터넷", 13, WARN, KR, "middle", 600)
d.t(528, 482, "Bastion 반입 전용", 13, MUTED, KR, "middle")

# Node 9: 외부 Egress 차단 (Air-gap)
d.tone(740, 432, 232, 68, BAD, r=6, op="12", sw=1.1)
d.t(856, 458, "외부 직통 차단", 13, BAD, KR, "middle", 600)
d.t(856, 482, "1000 DENY 0.0.0.0/0", 11, BAD, MONO, "middle", 600)

# ── 4. Legend ──────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("클라이언트·노드", INFO),
        ("Bastion(Focal)", ACC),
        ("IAP·내부 허용", OK),
        ("외부 반입", WARN),
        ("Egress 차단", BAD),
    ],
)

out = ASSETS / "GCP IAP·AWS SSM 프록시 터널 접속.airgap-bastion.svg"
d.save(str(out))
print(f"wrote {out.name}")
