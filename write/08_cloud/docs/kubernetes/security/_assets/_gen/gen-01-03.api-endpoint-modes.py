#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""관리형 K8s API 엔드포인트 3모드(Public-only·Mixed·Private-only) 접근 경로와 Split-horizon DNS 분기.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 984, 656
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "ARCHITECTURE · MANAGED K8S API ENDPOINT MODES",
    "API 엔드포인트 노출 모드별 접근 경로와 Split-horizon DNS",
    "외부 인터넷, 관리 VPC, 고객 클러스터 VPC, 공급자 제어 플레인 네 구획에서 "
    "Public-only(A), Mixed(B), Private-only(C) 세 모드의 kubectl·워커 노드 API 경로와 "
    "Split-horizon DNS 분기를 대조한다.",
    lead="모드에 따라 같은 API 도메인이 공인 IP 또는 VPC 사설 ENI 로 분기하며 운영 도구 배치도 달라집니다",
)

# 시작 요청 트리거 배지 (상단 좌측, 존 위 20px 여유)
d.box(16, 84, 240, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(136, 101, "시작: kubectl · kubelet 호출", 13, INFO, KR, "middle", 600)

# ── 1. 존 구획 (z-order: zones 먼저) ────────────────────────────────────────
d.zone(16, 128, 212, 116, "외부 인터넷", 13, MUTED)
d.zone(16, 296, 212, 292, "관리 VPC (사설망)", 13, MUTED)
d.zone(264, 296, 416, 292, "고객 클러스터 VPC", 13, MUTED)
d.zone(716, 128, 252, 460, "공급자 제어 플레인", 13, MUTED)

# ── 2. 화살표 (z-order: arrows는 박스 뒤) ────────────────────────────────────
# A1·B1: 외부 kubectl -> CIDR Allowlist -> Public API LB -> kube-apiserver
d.arrow([(208, 188), (336, 188)], WARN, "warn", 1.5)
d.arrow([(552, 188), (740, 188)], WARN, "warn", 1.5)
d.arrow([(844, 224), (844, 324)], WARN, "warn", 1.5)

# A2: Public-only 시 워커 노드 우측 상단(x=428, 존 라벨 회피) -> 상단 통로(y=268) -> Public API LB 하단
d.arrow([(428, 328), (428, 268), (784, 268), (784, 228)], WARN, "warn", 1.4, dash="5 4")

# B2·C2: Mixed·Private 시 워커 노드 -> Cross-Account ENI -> kube-apiserver
d.arrow([(444, 360), (496, 360)], INFO, "info", 1.5)
d.arrow([(664, 360), (740, 360)], INFO, "info", 1.5)

# C1: Private-only 시 관리 VPC(VPN·Bastion, Argo CD) -> y=432 통로 -> ENI 하단 좌측(x=548)
d.line(208, 368, 240, 368, OK, 1.5)
d.line(240, 368, 240, 488, OK, 1.5)
d.line(208, 488, 240, 488, OK, 1.5)
d.arrow([(240, 432), (548, 432), (548, 396)], OK, "ok", 1.5)

# DNS 조회 점선 (Split-horizon DNS -> ENI 하단 우측 x=616, C1과 교차 없음)
d.arrow([(616, 472), (616, 396)], INFO, "info", 1.2, dash="3 3")

# ── 3. 노드 박스 ────────────────────────────────────────────────────────────
# 외부 인터넷
d.box(32, 156, 176, 64, PAPER2, WARN, sw=1.1, r=6)
d.t(120, 182, "운영자 kubectl", 13, INK, KR, "middle", 600)
d.t(120, 204, "외부 CLI · 공용 CI", 13, MUTED, KR)

# 상단 공용 경유 필터 (Public-only / Mixed / Private-only 차단)
d.tone(340, 156, 212, 64, WARN, r=6, op="12", sw=1.1)
d.t(446, 180, "publicAccessCidrs", 12, WARN, MONO, "middle", 600)
d.t(446, 204, "Public 전체 · Mixed 제한", 13, MUTED, KR)

# Private-only 차단 배지 (상단 필터 위 20px 여유)
d.tone(364, 112, 164, 24, BAD, r=12, op="16", sw=1.1)
d.t(446, 129, "Private-only: 차단", 13, BAD, KR, "middle", 600)

# 관리 VPC (사설망)
d.box(32, 336, 176, 64, PAPER2, OK, sw=1.1, r=6)
d.t(120, 362, "VPN · Bastion", 13, INK, KR, "middle", 600)
d.t(120, 384, "운영자 사설 경유", 13, MUTED, KR)

d.box(32, 456, 176, 64, PAPER2, OK, sw=1.1, r=6)
d.t(120, 482, "Argo CD · CI", 13, INK, KR, "middle", 600)
d.t(120, 504, "사설 배포 Runner", 13, MUTED, KR)

# 고객 클러스터 VPC
d.box(280, 328, 164, 64, PAPER2, INFO, sw=1.1, r=6)
d.t(362, 354, "워커 노드", 13, INK, KR, "middle", 600)
d.t(362, 376, "kubelet · Pod", 11, MUTED, MONO)

# Focal 1곳: Cross-Account ENI (ACC)
d.tone(500, 328, 164, 64, ACC, r=6, op="14", sw=1.5)
d.t(582, 354, "Cross-Account ENI", 12, ACC, MONO, "middle", 600)
d.t(582, 376, "10.0.1.50 (사설)", 13, INK, KR)

# Split-horizon · Public DNS 응답 박스
d.tone(280, 472, 384, 100, INFO, r=6, op="10", sw=1.0)
d.t(472, 496, "API DNS 응답 (Private Zone · 공용 DNS)", 13, INFO, KR, "middle", 600)
d.t(472, 516, "Public·Mixed 외부 → 203.0.113.10", 13, WARN, KR)
d.t(472, 536, "Private-only 공용 → 10.0.1.50 (사설)", 13, INFO, KR)
d.t(472, 556, "VPC 내부(B·C) → 10.0.1.50 (사설 ENI)", 13, OK, KR)

# 공급자 제어 플레인 VPC
d.tone(744, 156, 200, 68, WARN, r=6, op="12", sw=1.1)
d.t(844, 184, "Public API LB", 12, WARN, MONO, "middle", 600)
d.t(844, 206, "203.0.113.10", 11, MUTED, MONO)

d.tone(744, 328, 200, 72, OK, r=6, op="12", sw=1.2)
d.t(844, 358, "kube-apiserver", 13, OK, MONO, "middle", 600)
d.t(844, 380, "TCP 443 · 관리형", 13, INK, KR)

d.box(744, 488, 200, 68, PAPER2, RULE, sw=1.0, r=6)
d.t(844, 516, "etcd · Controller", 12, INK, MONO, "middle", 600)
d.t(844, 538, "공급자 격리 영역", 13, MUTED, KR)

# API 서버 -> etcd 내부 연결
d.arrow([(844, 400), (844, 484)], MUTED, "ar", 1.2, dash="4 3")

# ── 4. 경로 라벨 (선과 겹치지 않게 오프셋) ──────────────────────────────────
d.t(272, 176, "A1·B1 외부", 13, WARN, KR, "middle", 600)
d.t(646, 176, "203.0.113.10", 11, WARN, MONO, "middle", 600)
d.t(856, 276, "443", 11, WARN, MONO, "start", 600)

d.t(604, 258, "A2 Public-only: NAT·외부 경유", 13, WARN, KR, "middle", 600)
d.t(702, 348, "B2·C2", 11, INFO, MONO, "middle", 600)
d.t(404, 420, "C1 Private-only: Peering·VPN", 13, OK, KR, "middle", 600)
d.t(624, 444, "DNS", 11, INFO, MONO, "start", 600)

LEG_Y = 608
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("Public(A·B)", WARN),
        ("사설(B·C)", INFO),
        ("운영망(C)", OK),
        ("ENI(핵심)", ACC),
        ("차단", BAD),
    ],
)

out = ASSETS / "01-03.api-endpoint-modes.svg"
d.save(str(out))
print("wrote", out)
