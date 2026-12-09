#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""OpenShift Ingress TLS Secret 갱신 전파 경로와 미도달 경계."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 486
d = D(
    W, H,
    "OPENSHIFT · INGRESS-TO-ROUTE TLS PROPAGATION",
    "OpenShift TLS Secret 갱신 전파와 미도달 경계",
    "OpenShift 에서 kubernetes.io/tls Secret 을 갱신할 때 route-controller-manager 가 파생 Route 에 인라인 복사해 HAProxy 로 전파하는 경로와, 자동 전파되지 않는 세 영역을 구분한다.",
    "위쪽은 Ingress 참조 Secret 의 자동 전파 경로, 아래쪽은 같은 명령으로 바뀌지 않는 세 영역이다",
)

# Zone 1: Auto propagation (top band)
z1x, z1y, z1w, z1h = 18, 94, 924, 152
d.box(z1x, z1y, z1w, z1h, PAPER2, OK, sw=1.0, r=8)
d.t(z1x + 14, z1y + 20, "자동 전파 경로 (secretName 일치)", 11, OK, KR, anchor="start", weight=600)

steps = [
    (36,  "1. TLS Secret", "kubectl apply", "tls.crt · tls.key", ACC),
    (266, "2. route-controller", "Secret Informer", "Ingress 재조정 실행", INFO),
    (496, "3. 파생 Route", "spec.tls 인라인 복사", "어노테이션도 덮어씀", WARN),
    (726, "4. openshift-router", "HAProxy 무중단 리로드", "앱 파드 재기동 불필요", OK),
]
bw, bh, by = 198, 94, z1y + 38
for idx, (bx, h1, h2, h3, col) in enumerate(steps):
    d.tone(bx, by, bw, bh, col, r=6, op="16", sw=1.2)
    d.t(bx + bw / 2, by + 24, h1, 12, col, KR, weight=600)
    d.t(bx + bw / 2, by + 50, h2, 11, INK, MONO if all(ord(c) < 128 for c in h2) else KR)
    d.t(bx + bw / 2, by + 74, h3, 11, MUTED, KR)
    if idx < len(steps) - 1:
        nx = steps[idx + 1][0]
        d.arrow([(bx + bw + 2, by + bh / 2), (nx - 4, by + bh / 2)], col, "ar")

# Divider
d.line(18, 264, 942, 264, RULE, 1.0, dash="6,4")

# Zone 2: Unreached boundaries (bottom band)
z2x, z2y, z2w, z2h = 18, 280, 924, 134
d.box(z2x, z2y, z2w, z2h, PAPER2, BAD, sw=1.0, r=8)
d.t(z2x + 14, z2y + 20, "자동 전파 미도달 영역 (별도 확인·갱신 필요)", 11, BAD, KR, anchor="start", weight=600)

unreached = [
    (36,  "미참조 Secret", "secretName 이름 불일치", "apply 성공 · Route 반영 0건"),
    (338, "기본 라우터 인증서", "openshift-ingress / defaultCertificate", "*.apps · 웹 콘솔 · OAuth 별도 갱신"),
    (640, "클러스터 · 앱 신뢰 CA", "proxy/cluster · 앱 truststore", "CA 변경 시 신뢰 저장소 따로 갱신"),
]
uw, uh, uy = 282, 82, z2y + 36
for ux, t1, t2, t3 in unreached:
    d.tone(ux, uy, uw, uh, BAD, r=6, op="12", sw=1.1)
    d.t(ux + uw / 2, uy + 24, t1, 12, BAD, KR, weight=600)
    d.t(ux + uw / 2, uy + 46, t2, 11, INK, MONO if all(ord(c) < 128 for c in t2) else KR)
    d.t(ux + uw / 2, uy + 68, t3, 11, MUTED, KR)

d.legend(432, [
    ("Secret 갱신", ACC),
    ("컨트롤러 재조정", INFO),
    ("Route 복사·어노테이션", WARN),
    ("무중단 반영", OK),
    ("미도달 영역", BAD),
])

out = os.path.join(ASSETS, "01-01.propagation.svg")
d.save(out)
print("wrote", out)
