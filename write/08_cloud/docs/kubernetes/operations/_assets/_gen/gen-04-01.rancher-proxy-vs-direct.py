#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 사용자 단말·관리 VPC(Rancher Server)·다운스트림 클러스터 VPC 3개 실행 경계를 zone 으로 구획하고, 상단 경로(A1~A4: Rancher 인증 프록시 + cattle-cluster-agent 아웃바운드 443 역방향 터널)와 하단 경로(B1~B2: 직접 kubeconfig + VPN·IAM/OIDC 또는 ACE 우회)의 실제 연결 방향과 토큰 흐름을 대조한다. focal 은 중앙 인증·임퍼소네이션이자 SPOF 지점인 Rancher Auth Proxy.
"""Rancher 인증 프록시·역방향 터널 경로(A1~A4)와 직접 kubeconfig·ACE 경로(B1~B2) 대조.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 560
assert W % 4 == 0 and H % 4 == 0


def zone(d, x, y, w, h, label, size=12, c=MUTED):
    """dd-primitives D.zone 동일 구현(12px muted, 점선 경계 위 paper 마스크)."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(label)) + 16
    d.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.75}" width="{tw}" height="{size * 1.5}" fill="{PAPER}"/>'
    )
    d.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


def fit(txt, size, limit):
    w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in txt)
    assert w <= limit, (txt, round(w, 1), limit)


d = D(
    W,
    H,
    "ARCHITECTURE · 04-01 §2",
    "Rancher 인증 프록시(A1~A4)와 직접 kubeconfig·ACE(B1~B2)",
    "사용자 단말, 관리 VPC(Rancher Server), 다운스트림 클러스터 VPC 세 구획에서 Rancher 발급 kubeconfig 가 인증 프록시와 cattle-cluster-agent 아웃바운드 443 역방향 터널을 거쳐 kube-apiserver API 서버 포트(RKE2·K3s·kubeadm 6443, EKS 443)에 닿는 A 경로와, VPN·IAM/OIDC 또는 ACE 로 Rancher 를 우회해 직접 닿는 B 경로를 대조한다.",
    lead="A 경로는 사내망 밖에서도 443 하나로 닿지만 Rancher 가 SPOF 가 되고, B 경로는 Rancher 장애 시에도 생존합니다",
)

# ── 3개 실행·네트워크 경계 구획 (존 사이 간격 116px·128px 로 라벨 여유 확보) ─
Z1_X, Z1_Y, Z1_W, Z1_H = 16, 108, 176, 384   # x=16..192
Z2_X, Z2_Y, Z2_W, Z2_H = 308, 108, 232, 260  # x=308..540 (gap 116)
Z3_X, Z3_Y, Z3_W, Z3_H = 668, 108, 236, 384  # x=668..904 (gap 128)

zone(d, Z1_X, Z1_Y, Z1_W, Z1_H, "사용자 단말")
zone(d, Z2_X, Z2_Y, Z2_W, Z2_H, "관리 VPC · Rancher")
zone(d, Z3_X, Z3_Y, Z3_W, Z3_H, "다운스트림 클러스터 VPC")

# ── 노드 좌표 (모든 좌표 4의 배수) ─────────────────────────────────────────
# Zone 1 (내부 폭 152, x=28..180)
N_CLI = (28, 156, 152, 72)       # Rancher kubeconfig
N_DIR = (28, 392, 152, 72)       # 직접 kubeconfig

# Zone 2 (내부 폭 208, x=320..528)
N_PROXY = (320, 152, 208, 76)    # Auth Proxy (focal)
N_CTRL = (320, 272, 208, 72)     # Cluster Controller

# Zone 3 (내부 폭 212, x=680..892)
N_AGENT = (680, 272, 212, 72)    # cattle-cluster-agent
N_API = (680, 392, 212, 76)      # kube-apiserver :6443 / EKS :443

# ── 화살표 (nodes 보다 먼저 그림, 직각만 사용) ─────────────────────────────
# A1: 사용자 단말 -> Auth Proxy (수평 y=192)
y_a1 = 192
d.arrow([(N_CLI[0] + N_CLI[2], y_a1), (N_PROXY[0] - 2, y_a1)], WARN, m="warn", sw=1.6)

# A2: Auth Proxy -> Cluster Controller (수직 x=424)
x_a2 = 424
d.arrow([(x_a2, N_PROXY[1] + N_PROXY[3]), (x_a2, N_CTRL[1] - 2)], WARN, m="warn", sw=1.6)

# 사전 수립 역방향 터널: cattle-cluster-agent -> Cluster Controller (오른쪽 -> 왼쪽, y=292)
y_tun = 292
d.arrow(
    [(N_AGENT[0], y_tun), (N_CTRL[0] + N_CTRL[2] + 2, y_tun)],
    INFO,
    m="info",
    sw=1.5,
    dash="5 4",
)

# A3: Cluster Controller -> cattle-cluster-agent (터널 경유 API 전달, 왼쪽 -> 오른쪽, y=324)
y_a3 = 324
d.arrow([(N_CTRL[0] + N_CTRL[2], y_a3), (N_AGENT[0] - 2, y_a3)], WARN, m="warn", sw=1.6)

# A4: cattle-cluster-agent -> kube-apiserver (수직 x=788)
x_a4 = 788
d.arrow([(x_a4, N_AGENT[1] + N_AGENT[3]), (x_a4, N_API[1] - 2)], WARN, m="warn", sw=1.6)

# B1: 직접 kubeconfig -> kube-apiserver (관리 VPC 하단 우회 수평 직선, y=428)
y_b1 = 428
d.arrow([(N_DIR[0] + N_DIR[2], y_b1), (N_API[0] - 2, y_b1)], OK, m="ok", sw=1.6)

# ── 노드 상자 ──────────────────────────────────────────────────────────────
def draw_node(rect, title, sub1, sub2, col, focal=False):
    x, y, w, h = rect
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{col}1F" stroke="{col}" stroke-width="1.6"/>'
        )
    else:
        d.tone(x, y, w, h, col, r=6, op="14", sw=1.2)
    ft = KR if any("가" <= c <= "힣" for c in title) else MONO
    f1 = KR if any("가" <= c <= "힣" for c in sub1) else MONO
    f2 = KR if any("가" <= c <= "힣" for c in sub2) else MONO
    ts = 13 if ft == KR else 12
    fit(title, ts, w - 12)
    fit(sub1, 12, w - 12)
    if sub2:
        fit(sub2, 12, w - 12)
    d.t(cx, y + 24, title, ts, col if focal else INK, ft, weight=600)
    d.t(cx, y + 44, sub1, 12, MUTED, f1)
    if sub2:
        d.t(cx, y + 62, sub2, 12, col if focal else MUTED, f2, weight=600 if focal else 400)


# 진입 트리거 라벨
d.t(N_CLI[0], N_CLI[1] - 12, "시작: kubectl get pods", 12, WARN, KR, "start", 600)
draw_node(N_CLI, "Rancher kubeconfig", "kubectl · K9s", "Bearer Token", WARN)

d.t(N_DIR[0], N_DIR[1] - 12, "우회: 직접 접속", 12, OK, KR, "start", 600)
draw_node(N_DIR, "직접 kubeconfig", "VPN·Bastion·ACE", "IAM·OIDC 토큰", OK)

draw_node(N_PROXY, "Auth Proxy (SPOF)", "IdP 인증 · 권한 매핑", "Impersonate-User 추가", ACC, focal=True)
draw_node(N_CTRL, "Cluster Controller", "remotedialer 서버", "TCP :443 수신", INFO)

draw_node(N_AGENT, "cattle-cluster-agent", "cattle-system Pod", "SA 임퍼소네이션 전달", INFO)
draw_node(N_API, "kube-apiserver", "TCP :6443 (EKS :443)", "B2: IAM·OIDC / ACE", OK)

# ── 경로 단계 라벨 (존 사이 공백 한가운데에 정확히 배치, 테두리 비접촉) ────
# Gap 1: x=192..308 (폭 116, 중심 250)
fit("A1 HTTPS :443", 11, 108)
fit("Bearer Token", 11, 108)
d.t(250, y_a1 - 10, "A1 HTTPS :443", 11, WARN, MONO, "middle", 600)
d.t(250, y_a1 + 20, "Bearer Token", 11, MUTED, MONO, "middle")

# A2 (x_a2=424 오른쪽, y=228..272 사이)
d.t(x_a2 + 10, 254, "A2 헤더 추가", 12, WARN, KR, "start", 600)

# Gap 2: x=540..668 (폭 128, 중심 604)
fit("역방향 터널 :443", 12, 120)
fit("A3 터널 전달", 12, 120)
d.t(604, y_tun - 10, "역방향 터널 :443", 12, INFO, KR, "middle", 600)
d.t(604, y_a3 + 20, "A3 터널 전달", 12, WARN, KR, "middle", 600)

# A4 (x_a4=788 오른쪽, y=344..392 사이)
fit("A4 :6443·443", 12, 100)
d.t(x_a4 + 10, 372, "A4 :6443·443", 12, WARN, KR, "start", 600)

# B1 (x=192..668 사이, 중심 430)
fit("B1 직접 API: RKE2·K3s·kubeadm 6443 / EKS 443", 12, 460)
d.t(430, y_b1 - 12, "B1 직접 API: RKE2·K3s·kubeadm 6443 / EKS 443", 12, OK, KR, "middle", 600)
d.t(430, y_b1 + 22, "Rancher 미경유 · VPN·Bastion 또는 ACE(:6443)", 12, MUTED, KR, "middle")

# ── 범례 (LEGEND_Y=516, H=560 -> 하단 여유 20px) ──────────────────────────
d.legend(
    516,
    [
        ("인증 프록시 (SPOF)", ACC),
        ("A 프록시 경로", WARN),
        ("아웃바운드 터널", INFO),
        ("B 직접·ACE 우회", OK),
    ],
)

out = ASSETS / "04-01.rancher-proxy-vs-direct.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
