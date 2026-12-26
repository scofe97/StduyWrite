#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Kubernetes 컨트롤 플레인 PKI 신뢰 경계와 TLS 검증 흐름 (서버 검증 선행 · etcd CA 서명선 · kubelet 미검증 표시).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 656
assert W % 4 == 0 and H % 4 == 0


class ArchDoc(D):
    """폭 960 기준 한글 13px(1.35%) 이상을 유지하도록 lead 와 legend 를 오버라이드한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c, dashed in items:
            dash_attr = ' stroke-dasharray="3 2"' if dashed else ""
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.2"{dash_attr}/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 38 + tw


d = ArchDoc(
    W,
    H,
    "ARCHITECTURE · KUBERNETES PKI TRUST BOUNDARIES",
    "PKI 신뢰 경계와 컴포넌트 간 TLS 검증 흐름",
    "클라이언트, 컨트롤 플레인(/etc/kubernetes/pki), 워커 노드 세 신뢰 경계에서 "
    "서버 인증서 검증이 클라이언트 인증서 제시보다 먼저 일어나며, etcd/ca.crt 는 etcd 서버와 API 서버 etcd 클라이언트를 함께 서명하고, "
    "API 서버는 기본 설정에서 kubelet 서빙 인증서를 검증하지 않음을 보여 준다.",
    lead="실선은 TLS 검증·호출(서버 확인 선행), 점선은 CA 서명입니다 (kubelet 서빙은 기본 미검증)",
)

# 시작 요청 트리거 배지 (존 위 16px 여유)
d.box(16, 88, 192, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(112, 105, "시작: kubectl 요청", 13, INFO, KR, "middle", 600)

# ── 1. 신뢰 경계 존 3개 (z-order: zones 먼저) ────────────────────────────────
d.zone(16, 132, 172, 220, "클라이언트", 13, MUTED)
d.zone(284, 132, 376, 452, "컨트롤 플레인 (PKI)", 13, MUTED)
d.zone(768, 132, 176, 220, "워커 노드", 13, MUTED)

# ── 2. 직교 화살표 (z-order: arrows 는 박스 뒤) ───────────────────────────────
# [실선] TLS 통신 · 인증서 검증 (RFC 8446 순서: 서버 검증 선행 -> 클라 인증)
# 1: kube-apiserver -> kubectl (apiserver.crt 서버 검증, 길이 124px)
d.arrow([(300, 204), (180, 204)], INFO, "info", 1.5)
# 2: kubectl -> kube-apiserver (admin.conf 클라이언트 인증, 길이 120px)
d.arrow([(176, 256), (296, 256)], INFO, "info", 1.5)

# 3: etcd -> kube-apiserver (etcd/server.crt 서버 검증, 길이 72px)
d.arrow([(544, 356), (544, 284)], OK, "ok", 1.5)
# 4: kube-apiserver -> etcd (apiserver-etcd-client.crt 인증, 길이 72px)
d.arrow([(512, 280), (512, 352)], OK, "ok", 1.5)

# 5: kube-apiserver -> kubelet (apiserver-kubelet-client.crt, 길이 220px)
d.arrow([(556, 228), (776, 228)], INFO, "info", 1.5)

# [점선] CA 서명(발급) 관계 — 실선(TLS 호출)과 시각적으로 분리
# ca.crt -> kube-apiserver (apiserver.crt·kubelet 클라 서명, 길이 212px)
d.arrow([(316, 496), (316, 284)], WARN, "warn", 1.3, dash="4 3")
# ca.crt -> kubectl (admin.conf 서명, ㄷ자 직교 우회)
d.arrow([(300, 532), (102, 532), (102, 284)], WARN, "warn", 1.3, dash="4 3")
# etcd/ca.crt -> kube-apiserver (apiserver-etcd-client 서명, 직교 우회)
d.arrow([(516, 496), (516, 464), (408, 464), (408, 284)], OK, "ok", 1.3, dash="4 3")
# etcd/ca.crt -> etcd (etcd/server.crt 서명, 길이 68px)
d.arrow([(624, 496), (624, 428)], OK, "ok", 1.3, dash="4 3")

# ── 3. 노드 박스 ────────────────────────────────────────────────────────────
# Zone 1: 관리자 kubectl
d.box(28, 180, 148, 100, PAPER2, INFO, sw=1.1, r=6)
d.t(102, 208, "관리자 kubectl", 13, INK, KR, "middle", 600)
d.t(102, 232, "admin.conf", 12, INFO, MONO, "middle", 600)
d.t(102, 256, "클라이언트 인증서", 13, MUTED, KR)

# Zone 2: kube-apiserver (FOCAL 1곳: ACC)
d.tone(300, 180, 256, 100, ACC, r=6, op="14", sw=1.5)
d.t(428, 206, "kube-apiserver (6443)", 13, ACC, MONO, "middle", 700)
d.t(428, 232, "서버: apiserver.crt", 13, INK, KR)
d.t(428, 256, "클라이언트: etcd · kubelet", 13, MUTED, KR)

# Zone 2: etcd
d.tone(500, 356, 148, 68, OK, r=6, op="12", sw=1.1)
d.t(574, 384, "etcd (2379)", 13, OK, MONO, "middle", 600)
d.t(574, 408, "etcd/server.crt", 11, MUTED, MONO)

# Zone 2 하단: ca.crt (클러스터 루트 CA)
d.tone(300, 496, 164, 72, WARN, r=6, op="12", sw=1.1)
d.t(382, 524, "ca.crt (루트 CA)", 13, WARN, KR, "middle", 600)
d.t(382, 548, "10년 · API·클라 서명", 13, MUTED, KR)

# Zone 2 하단: etcd/ca.crt (etcd 전용 CA)
d.tone(500, 496, 148, 72, OK, r=6, op="12", sw=1.1)
d.t(574, 524, "etcd/ca.crt", 12, OK, MONO, "middle", 600)
d.t(574, 548, "10년 · etcd 전용", 13, MUTED, KR)

# Zone 3: kubelet
d.box(780, 180, 152, 100, PAPER2, BAD, sw=1.2, r=6)
d.t(856, 206, "kubelet (10250)", 12, INK, MONO, "middle", 600)
d.t(856, 232, "서빙 기본 미검증", 13, BAD, KR, "middle", 600)
d.t(856, 256, "CA 플래그 지정 필요", 13, MUTED, KR)

# ── 4. 번호·경로 라벨 (선·박스 변에서 충분히 이격) ────────────────────────────
# 1·2: Zone1↔Zone2 통로 (x=188..284, center=236)
d.t(236, 192, "1 서버 검증", 13, INFO, KR, "middle", 600)
d.t(236, 276, "2 클라 인증", 13, INFO, KR, "middle", 600)

# 3·4: kube-apiserver ↔ etcd (x=512 좌측, x=544 우측)
d.t(500, 320, "4 etcd 클라", 13, OK, KR, "end", 600)
d.t(556, 320, "3 서버 검증", 13, OK, KR, "start", 600)

# 5: Zone2↔Zone3 통로 (x=660..768, center=714, 폭 108px)
d.t(714, 212, "5 kubelet 호출", 13, INFO, KR, "middle", 600)
d.t(714, 248, "서빙 미검증", 13, BAD, KR, "middle", 600)

# CA 서명 라벨 (점선 전용, 여유 공간 배치)
d.t(328, 392, "ca.crt 서명", 13, WARN, KR, "start", 600)
d.t(200, 520, "admin.conf 서명", 13, WARN, KR, "middle", 600)
d.t(418, 452, "etcd 클라 서명", 13, OK, KR, "start", 600)
d.t(614, 468, "서버 서명", 13, OK, KR, "end", 600)

LEG_Y = 608
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("TLS 통신(실선)", INFO, False),
        ("API 서버(양쪽)", ACC, False),
        ("etcd 영역·서명", OK, True),
        ("CA 서명(점선)", WARN, True),
        ("서빙 미검증", BAD, False),
    ],
)

out = ASSETS / "01-01.pki-trust-chain.svg"
d.save(str(out))
print("wrote", out)
