#!/usr/bin/env python3
# 사실 출처: AWS VPC Security Best Practices, AWS Systems Manager Session Manager, NIST SP 800-53 Rev.5 (AC-6, SC-7)
# 타입 스펙: type-architecture
"""개발 VPC Bastion 겸용 구조의 횡적 이동 경로(A1~A4)와 전용 Management·데모 VPC 분리 방어 구조(B1~B3) 대조."""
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

W, H = 984, 684
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "VPC SEGMENTATION · LATERAL MOVEMENT VS ISOLATION",
    "개발망 Bastion 겸용 횡적 이동과 망 분리 방어",
    "상단 기존 경로(A1~A4)에서는 외부 공격자가 개발 VPC(10.10.0.0/16)의 외부 시연 데모를 침해한 뒤 공존하는 CI·관리 호스트의 자격증명을 탈취하고 Peering과 열린 SG로 운영 VPC(10.20.0.0/16)의 API와 DB로 횡적 이동한다. 하단 개선 경로(B1~B3)에서는 별도 VPC로 분리된 외부 데모(10.40)와 개발망(10.10)의 운영 경로를 차단하고, 운영자만 전용 Management VPC(10.30.0.0/16)의 PAM·Bastion과 DB 프록시를 거쳐 단방향 SG로 진입하며 AWS SSM Session Manager는 IAM으로 통제하는 별도 관리형 경로로 동작한다.",
    lead="개발 VPC 를 경유지로 겸용하면 외부 데모 침해가 운영 DB 로 번지고, 전용 관리·데모 VPC 분리가 경로를 끊습니다",
)

# ── Track 1: 기존 구조 (개발 VPC 겸용 · 횡적 이동 경로 A1~A4) ────────────────
d.t(16, 104, "기존: 개발 VPC 겸용 (A1~A4)", 13, BAD, KR, "start", 600)

# Zones (drawn before arrows and boxes; keep mask width < zone width - 24)
d.zone(196, 120, 380, 128, "개발 VPC · 10.10.0.0/16", size=13, c=WARN)
d.zone(652, 120, 316, 128, "운영 VPC · 10.20.0.0/16", size=13, c=BAD)

# Track 1 Orthogonal Arrows (y = 188)
d.arrow([(132, 188), (210, 188)], BAD, "bad")
d.t(172, 174, "A1", 12, BAD, MONO, weight=600)
d.t(172, 208, ":443", 11, MUTED, MONO)

d.arrow([(352, 188), (422, 188)], BAD, "bad")
d.t(388, 174, "A2", 12, BAD, MONO, weight=600)
d.t(388, 208, "키 탈취", 13, BAD, KR)

d.arrow([(560, 188), (666, 188)], BAD, "bad")
d.t(614, 174, "A3 Peering", 11, BAD, MONO, weight=600)
d.t(614, 208, "TCP :22", 11, MUTED, MONO)

d.arrow([(784, 188), (842, 188)], BAD, "bad")
d.t(814, 174, "A4", 12, BAD, MONO, weight=600)
d.t(814, 208, ":5432", 11, MUTED, MONO)

# Track 1 Nodes
d.tone(16, 156, 116, 64, BAD)
d.t(74, 180, "외부 공격자", 13, INK, KR, weight=600)
d.t(74, 204, "시작: 침투", 13, BAD, KR)

d.tone(212, 156, 140, 64, WARN)
d.t(282, 180, "외부 시연 데모", 13, INK, KR, weight=600)
d.t(282, 204, "Public :443", 11, MUTED, MONO)

d.tone(424, 156, 136, 64, WARN)
d.t(492, 180, "CI·관리 호스트", 13, INK, KR, weight=600)
d.t(492, 204, "Argo CD · 키", 13, MUTED, KR)

d.tone(668, 156, 116, 64, BAD)
d.t(726, 180, "운영 API", 13, INK, KR, weight=600)
d.t(726, 204, "Private :22", 11, MUTED, MONO)

d.tone(844, 156, 112, 64, BAD)
d.t(900, 180, "운영 DB", 13, INK, KR, weight=600)
d.t(900, 204, "TCP :5432", 11, MUTED, MONO)

# ── Track Divider ──────────────────────────────────────────────────────────
d.line(16, 272, W - 16, 272, RULE, 1.0, "6 4")

# ── Track 2: 개선 구조 (전용 Management VPC · 외부 데모 VPC 격리 B1~B3) ──────
d.t(16, 300, "개선: 관리·데모 VPC 분리 (B1~B3)", 13, OK, KR, "start", 600)

# Zones (drawn before arrows and boxes)
d.zone(196, 320, 380, 96, "격리 데모·개발 (별도 VPC)", size=13, c=INFO)
d.zone(196, 440, 380, 140, "Management VPC · 10.30", size=13, c=ACC)
d.zone(652, 320, 316, 260, "운영 VPC · 10.20.0.0/16", size=13, c=OK)

# Subtle separator between Demo VPC (10.40) and Dev VPC (10.10)
d.line(386, 344, 386, 408, RULE, 0.9, "3 3")

# Track 2 Orthogonal Arrows
# B1: External -> Isolated Demo
d.arrow([(132, 376), (210, 376)], INFO, "info")
d.t(172, 362, "B1", 12, INFO, MONO, weight=600)
d.t(172, 396, ":443", 11, MUTED, MONO)

# Blocked path: Isolated Demo/Dev -> Prod VPC boundary (no peering/route)
d.line(560, 376, 628, 376, BAD, 1.4, "4 3")
d.line(628, 364, 628, 388, BAD, 2.0)
d.t(608, 356, "차단", 13, BAD, KR, weight=600)
d.t(608, 404, "경로 없음", 13, BAD, KR)

# Operator -> PAM·Bastion (B2) and DB Proxy via orthogonal split at x=164
d.arrow([(132, 512), (164, 512), (164, 488), (210, 488)], OK, "ok")
d.arrow([(164, 512), (164, 548), (210, 548)], OK, "ok")
d.t(164, 468, "B2", 12, OK, MONO, weight=600)

# PAM·Bastion -> Prod API (B3a)
d.arrow([(560, 488), (666, 488)], OK, "ok")
d.t(614, 474, "B3a", 12, OK, MONO, weight=600)
d.t(614, 506, "단명 SSH", 13, OK, KR)

# DB Proxy -> Prod DB (B3b)
d.arrow([(560, 548), (666, 548)], OK, "ok")
d.t(614, 534, "B3b", 12, OK, MONO, weight=600)
d.t(614, 566, "SG :5432", 11, OK, MONO)

# Track 2 Nodes — Top isolated row
d.tone(16, 348, 116, 56, INFO)
d.t(74, 370, "외부 사용자", 13, INK, KR, weight=600)
d.t(74, 392, "인터넷 요청", 13, MUTED, KR)

d.tone(212, 348, 152, 56, INFO)
d.t(288, 370, "외부 데모 VPC", 13, INK, KR, weight=600)
d.t(288, 392, "10.40 · DMZ", 11, MUTED, MONO)

d.box(408, 348, 152, 56, PAPER2, RULE, 1.0)
d.t(484, 370, "개발·CI VPC", 13, INK, KR, weight=600)
d.t(484, 392, "10.10 · 격리", 11, MUTED, MONO)

# Track 2 Nodes — Bottom Management row
d.tone(16, 480, 116, 64, OK)
d.t(74, 504, "운영자", 13, INK, KR, weight=600)
d.t(74, 528, "시작: JIT", 13, OK, KR)

# FOCAL 1곳: PAM · Bastion (ACC 1.4px stroke, ACC1F fill)
d.tone(212, 464, 348, 48, ACC, r=6, op="1F", sw=1.4)
d.t(386, 484, "PAM · Bastion (관리망 진입)", 13, INK, KR, weight=600)
d.t(386, 503, "MFA · TTL 30m · 세션 녹화", 13, ACC, KR)

d.tone(212, 524, 348, 48, OK)
d.t(386, 544, "DB 접근 제어 프록시", 13, INK, KR, weight=600)
d.t(386, 563, "쿼리 감사 · 마스킹 · DML 차단", 13, MUTED, KR)

# Track 2 Nodes — Prod VPC
d.box(668, 348, 284, 56, PAPER2, RULE, 1.0)
d.t(810, 370, "운영망 무경로 경계", 13, INK, KR, weight=600)
d.t(810, 392, "Peering · TGW 비허용", 13, MUTED, KR)

d.tone(668, 464, 284, 48, OK)
d.t(810, 484, "운영 API (Private)", 13, INK, KR, weight=600)
d.t(810, 503, "SG: Management 만 허용", 13, MUTED, KR)

d.tone(668, 524, 284, 48, OK)
d.t(810, 544, "운영 DB (Isolated)", 13, INK, KR, weight=600)
d.t(810, 563, "SG: DB 프록시만 허용", 13, MUTED, KR)

# SSM boundary note outside Management VPC
d.o.append(
    f'<rect x="196" y="596" width="772" height="28" rx="4" '
    f'fill="{PAPER2}" stroke="{INFO}" stroke-width="1.0" stroke-dasharray="4 3"/>'
)
d.t(582, 615, "별도 경로: AWS SSM Session Manager — IAM 통제 관리형 경로 (VPC SG 출발지 제한과 별개)", 13, INFO, KR, "middle", 500)

# ── Legend ──────────────────────────────────────────────────────────────────
d.legend(
    644,
    [
        ("이동·차단", BAD),
        ("겸용 위험", WARN),
        ("진입점 (Focal)", ACC),
        ("허용 경로", OK),
        ("격리 데모", INFO),
    ],
)

out = d.save("05-01.lateral-movement-path.svg")
print("wrote", out)
