#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture-delta — 이전(Rancher 단일 허브가 배포·Helm·RBAC·프록시 접속 겸임)에서 이후(Git+Argo CD 가 배포·드리프트 전담 + 개인별 IAM/OIDC kubeconfig·K9s 가 조회·긴급 대응 담당 + 중앙 감사 로그 분리)로 역할이 나뉘는 구조 증감을 Before · Changes · After 3패널로 동기화 대조한다. focal 은 배포 단일 진실 원천인 Git+Argo CD. (dd-overflow-check 준수를 위해 SVG transform 대신 전역 좌표 직접 산출)
"""Rancher 단일 허브에서 GitOps(Argo CD) + 직접 kubeconfig 역할 분리로의 구조 증감.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 620
assert W % 4 == 0 and H % 4 == 0

# 3패널 좌표 (좌 304 · 중 248 · 우 304 · 간격 16 · 좌우 여백 16)
LX, PW = 16, 304
MX, MW = 336, 248
RX = 600
assert RX + PW + 16 == W

# 동기화된 수직 대역 (Before · Changes · After 동일 Y)
HDR_Y, HDR_H = 96, 36
BODY_Y, BODY_H = 140, 412
Y1, H1 = 156, 60   # Tier 1: 사용자·운영자 진입
Y2, H2 = 256, 120  # Tier 2: 중앙 관리 계층
Y3, H3 = 416, 68   # Tier 3: 운영 클러스터
Y4, H4 = 496, 44   # Tier 4: 감사 로그


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, round(w, 1), limit)


d = D(
    W,
    H,
    "ARCHITECTURE DELTA · 04-01 §3",
    "Rancher 단일 허브에서 GitOps·직접 kubeconfig 역할 분리",
    "이전 상태에서는 Rancher 단일 허브가 배포, Helm 카탈로그, 중앙 RBAC, 인증 프록시를 모두 겸임해 SPOF 와 감사 로그 간접화 문제를 낳았다. 이후 상태에서는 Git 과 Argo CD 가 배포와 드리프트 감지를 전담하고(자동 복구는 selfHeal 설정 시), 개인별 IAM/OIDC 직접 kubeconfig 와 K9s 가 조회 및 긴급 대응을 맡아 권한·장애·감사 경계가 분리된다.",
    lead="배포 변경은 Git+Argo CD 로 단일화하고, 조회·긴급 대응은 개인별 IAM kubeconfig·K9s 로 분리합니다",
)

# ── 상단 3패널 헤더 ────────────────────────────────────────────────────────
for px, pw, title, col in (
    (LX, PW, "BEFORE · Rancher 허브", BAD),
    (MX, MW, "CHANGES · 변화 원장", INK),
    (RX, PW, "AFTER · 역할 분리", OK),
):
    d.box(px, HDR_Y, pw, HDR_H, PAPER2)
    fit(title, 13, pw - 16)
    d.t(px + pw // 2, HDR_Y + 23, title, 13, col, kr(title), "middle", 600)

# 3패널 외곽 프레임
for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, BODY_Y, pw, BODY_H, "#ffffff04", RULE, 1.0, 8)

# ── 화살표 (nodes 보다 먼저 그림, 직각만 사용) ─────────────────────────────
bx_mid = LX + PW // 2  # 168
d.arrow([(bx_mid, Y1 + H1), (bx_mid, Y2 - 2)], BAD, m="bad", sw=1.5, dash="5 4")
d.arrow([(bx_mid, Y2 + H2), (bx_mid, Y3 - 2)], BAD, m="bad", sw=1.5, dash="5 4")

HALF_W = 132
AX_L = RX + 12              # 612
AX_R = RX + 160             # 760
ACX_L = AX_L + HALF_W // 2  # 678
ACX_R = AX_R + HALF_W // 2  # 826

d.arrow([(ACX_L, Y1 + H1), (ACX_L, Y2 - 2)], ACC, m="acc", sw=1.6)
d.arrow([(ACX_L, Y2 + H2), (ACX_L, Y3 - 2)], OK, m="ok", sw=1.6)
d.arrow([(ACX_R, Y1 + H1), (ACX_R, Y2 - 2)], INFO, m="info", sw=1.5)
d.arrow([(ACX_R, Y2 + H2), (ACX_R, Y3 - 2)], INFO, m="info", sw=1.5)

d.t(bx_mid + 10, Y1 + H1 + 24, "UI·프록시 통합", 12, BAD, KR, "start")
d.t(bx_mid + 10, Y2 + H2 + 24, "역방향 터널", 12, BAD, KR, "start")

d.t(ACX_L - 8, Y1 + H1 + 24, "Git PR", 11, ACC, MONO, "end", 600)
d.t(ACX_L - 8, Y2 + H2 + 24, "Sync", 11, OK, MONO, "end", 600)
d.t(ACX_R + 8, Y1 + H1 + 24, "조회·대응", 12, INFO, KR, "start")
fit("직접 6443·EKS 443", 11, 136)
d.t(ACX_R - 8, Y2 + H2 + 24, "직접 6443·EKS 443", 11, INFO, KR, "end")

# ── BEFORE 패널 노드 ──────────────────────────────────────────────────────
FULL_W = PW - 24  # 280

d.box(LX + 12, Y1, FULL_W, H1, PAPER2)
d.t(bx_mid, Y1 + 25, "개발자 · 운영자", 14, INK, KR, "middle", 600)
d.t(bx_mid, Y1 + 47, "UI · 프록시 kubeconfig", 12, MUTED, KR, "middle")

d.o.append(
    f'<rect x="{LX + 12}" y="{Y2}" width="{FULL_W}" height="{H2}" rx="6" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.3" stroke-dasharray="5 4"/>'
)
d.t(bx_mid, Y2 + 28, "− Rancher 단일 허브", 14, BAD, KR, "middle", 600)
d.t(bx_mid, Y2 + 54, "Helm 카탈로그 · UI 배포", 12, MUTED, KR, "middle")
d.t(bx_mid, Y2 + 76, "중앙 RBAC · 인증 프록시", 12, MUTED, KR, "middle")
d.t(bx_mid, Y2 + 100, "장애 시 전 클러스터 마비", 12, BAD, KR, "middle", 600)

d.box(LX + 12, Y3, FULL_W, H3, PAPER2)
d.t(bx_mid, Y3 + 26, "운영 클러스터", 14, INK, KR, "middle", 600)
fit("cattle-cluster-agent · 6443·443", 11, FULL_W - 16)
d.t(bx_mid, Y3 + 48, "cattle-cluster-agent · 6443·443", 11, MUTED, MONO, "middle")

d.tone(LX + 12, Y4, FULL_W, H4, BAD, r=6, op="10", sw=1.0)
d.t(bx_mid, Y4 + 27, "감사: SA · impersonatedUser", 12, BAD, KR, "middle", 600)

# ── AFTER 패널 노드 ───────────────────────────────────────────────────────
d.box(AX_L, Y1, HALF_W, H1, PAPER2)
d.t(ACX_L, Y1 + 25, "개발자", 14, INK, KR, "middle", 600)
d.t(ACX_L, Y1 + 47, "Git PR", 12, MUTED, MONO, "middle")

d.box(AX_R, Y1, HALF_W, H1, PAPER2)
d.t(ACX_R, Y1 + 25, "운영자", 14, INK, KR, "middle", 600)
d.t(ACX_R, Y1 + 47, "K9s · kubectl", 12, MUTED, MONO, "middle")

# Tier 2 좌: + Git + Argo CD (focal)
d.o.append(
    f'<rect x="{AX_L}" y="{Y2}" width="{HALF_W}" height="{H2}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
d.t(ACX_L, Y2 + 26, "+ Git·Argo CD", 13, ACC, MONO, "middle", 600)
d.t(ACX_L, Y2 + 52, "배포·Helm 전담", 12, INK, KR, "middle")
d.t(ACX_L, Y2 + 74, "드리프트 감지", 12, MUTED, KR, "middle")
d.t(ACX_L, Y2 + 100, "변경 단일 원천", 12, ACC, KR, "middle", 600)

# Tier 2 우: + IAM · OIDC
d.tone(AX_R, Y2, HALF_W, H2, INFO, r=6, op="14", sw=1.2)
d.t(ACX_R, Y2 + 26, "+ IAM · OIDC", 13, INFO, MONO, "middle", 600)
d.t(ACX_R, Y2 + 52, "직접 kubeconfig", 12, INK, KR, "middle")
d.t(ACX_R, Y2 + 74, "최소 RBAC 조회", 12, MUTED, KR, "middle")
d.t(ACX_R, Y2 + 100, "VPN · Bastion", 12, INFO, MONO, "middle")

d.tone(RX + 12, Y3, FULL_W, H3, OK, r=6, op="12", sw=1.1)
d.t(RX + PW // 2, Y3 + 26, "운영 클러스터", 14, INK, KR, "middle", 600)
d.t(RX + PW // 2, Y3 + 48, "kube-apiserver (agent 제거)", 12, OK, KR, "middle")

d.tone(RX + 12, Y4, FULL_W, H4, OK, r=6, op="12", sw=1.1)
d.t(RX + PW // 2, Y4 + 27, "Δ 감사: Git + 개인 user", 12, OK, KR, "middle", 600)

# ── 중앙 패널: 변화 원장 ───────────────────────────────────────────────────
CX = MX + 12
CW = MW - 24   # 224
CM = CX + CW // 2

ENTRIES = [
    ("REMOVED", "Rancher 허브", "프록시 SPOF·UI 배포 제거", BAD, 156, 68),
    ("ADDED", "Git·Argo CD", "선언형 배포·드리프트 감지", ACC, 236, 68),
    ("ADDED", "개인 kubeconfig", "K9s·kubectl 조회·대응", INFO, 316, 68),
    ("REWIRED", "변경 경로", "UI 클릭 → Git PR·Sync", OK, 396, 68),
    ("CHANGED", "감사·권한", "임퍼소네이션 → 개인 user", OK, 476, 64),
]

for tag, head, sub, col, ey, eh in ENTRIES:
    d.tone(CX, ey, CW, eh, col, r=6, op="12", sw=1.1)
    fit(f"{tag} · {head}", 12, CW - 12)
    fit(sub, 12, CW - 12)
    d.t(CM, ey + 24, f"{tag} · {head}", 12, col, kr(head), "middle", 600)
    d.t(CM, ey + 46, sub, 12, MUTED, kr(sub), "middle")

# ── 범례 (LEGEND_Y=576, H=620 -> 하단 여유 20px) ──────────────────────────
d.legend(
    576,
    [
        ("제거 (REMOVED)", BAD),
        ("GitOps 배포 (focal)", ACC),
        ("직접 조회·대응", INFO),
        ("전환 후 경계", OK),
    ],
)

out = ASSETS / "04-01.rancher-to-gitops-delta.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
