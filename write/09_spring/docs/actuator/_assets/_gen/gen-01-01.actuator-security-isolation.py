#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Spring Boot 3.5 Reference — Endpoints(Exposing, Security), Monitoring over HTTP(Port, Address)
# 타입 스펙: type-architecture
"""Actuator 프로덕션 3단 보안 격리 구조.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 960, 532

d = D(
    W,
    H,
    "ACTUATOR · 3-LAYER ISOLATION",
    "Actuator 프로덕션 3단 보안 격리",
    "외부 트래픽은 Ingress에서 /actuator 경로를 차단하고 8080 비즈니스 포트만 라우팅하며, 클러스터 내부 호출자만 8081 관리 포트와 @Order(1) SecurityFilterChain을 거쳐 허용 목록 엔드포인트에 접근하는 구조",
    "외부 포트(:8080)와 내부 관리 포트(:8081)를 분리하고 필터 체인과 최소 허용 목록으로 겹쳐 방어한다",
)

# 1. 신뢰 경계 존 (z-order: bg -> zones -> arrows -> nodes)
d.zone(204, 104, 180, 176, "INGRESS", size=12, c=MUTED)
d.zone(16, 308, 376, 152, "내부 망", size=13, c=MUTED)
d.zone(452, 104, 492, 356, "APP POD", size=12, c=MUTED)

# Pod 내부 비즈니스/관리 포트 구분선
d.line(468, 224, 928, 224, RULE, 1.0, "4 4")

# 2. 연결선 (직각 경로만 사용, z-order: 노드 뒤)
# 외부 사용자 -> Ingress
d.arrow([(156, 160), (216, 160)], INFO, "info", 1.5)

# Ingress -> /actuator/** 차단
d.arrow([(294, 188), (294, 224)], BAD, "bad", 1.5)

# Ingress -> 앱 :8080 (존 경계 x=384..452 사이 빈 공간 중앙 x=418)
d.arrow([(372, 160), (468, 160)], OK, "ok", 1.5)
d.t(418, 148, "/api/**", 12, OK, MONO, "middle", 600)

# 앱 :8080 -> App API
d.arrow([(672, 160), (752, 160)], OK, "ok", 1.5)

# 내부 호출자 -> 내부 NIC
d.arrow([(148, 372), (188, 372)], INFO, "info", 1.5)

# 내부 NIC -> 관리 :8081
d.arrow([(380, 372), (468, 372)], INFO, "info", 1.5)
d.t(422, 360, ":8081", 12, INFO, MONO, "middle", 600)

# 관리 :8081 -> 허용 노출 (직각 2절곡)
d.arrow([(700, 352), (728, 352), (728, 296), (752, 296)], OK, "ok", 1.5)

# 관리 :8081 -> 비노출 차단 (직각 2절곡)
d.arrow([(700, 392), (728, 392), (728, 404), (752, 404)], BAD, "bad", 1.5, dash="4 3")

# 3. 노드 상자
# 외부 사용자
d.box(20, 132, 136, 56, PAPER2, RULE, 1.1, 6)
d.t(88, 156, "외부 사용자", 13, INK, KR, "middle", 600)
d.t(88, 176, "HTTPS :443", 11.5, MUTED, MONO)

# Ingress
d.box(216, 132, 156, 56, PAPER2, INFO, 1.1, 6)
d.t(294, 156, "Ingress", 13, INK, MONO, "middle", 600)
d.t(294, 176, ":8080 라우팅", 13, MUTED, KR)

# Ingress 차단 결과
d.tone(216, 224, 156, 44, BAD, r=6, op="14", sw=1.2)
d.t(294, 242, "/actuator/**", 12, BAD, MONO, "middle", 600)
d.t(294, 260, "403/404 차단", 13, INK, KR)

# 클러스터 내부 호출자
d.box(28, 340, 120, 64, PAPER2, INFO, 1.1, 6)
d.t(88, 366, "kubelet", 13, INK, MONO, "middle", 600)
d.t(88, 388, "Prometheus", 12, MUTED, MONO)

# 내부 NIC 바인딩 (management.server.address = 25자 * 11 * 0.62 = 170.5px, w=192)
d.box(188, 340, 192, 64, PAPER2, INFO, 1.1, 6)
d.t(284, 366, "내부 NIC", 13, INK, KR, "middle", 600)
d.t(284, 388, "management.server.address", 11, MUTED, MONO)

# 앱 :8080
d.box(468, 132, 204, 56, PAPER2, OK, 1.1, 6)
d.t(570, 156, "앱 :8080", 13, INK, KR, "middle", 600)
d.t(570, 176, "server.port", 12, MUTED, MONO)

# App API
d.tone(752, 132, 172, 56, OK, r=6, op="14", sw=1.2)
d.t(838, 156, "App API", 13, OK, MONO, "middle", 600)
d.t(838, 176, "200", 12, INK, MONO)

# FOCAL 1곳: 관리 :8081 + @Order(1) SecurityFilterChain
d.o.append(
    f'<rect x="468" y="324" width="232" height="96" rx="6" '
    f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
)
d.t(584, 350, "관리 :8081", 13.5, ACC, KR, "middle", 600)
d.t(584, 372, "management.server.port", 11.5, MUTED, MONO)
d.t(584, 394, "@Order(1) SecurityFilterChain", 11.5, INK, MONO, "middle", 600)
d.t(584, 412, "EndpointRequest.to(...)", 11, MUTED, MONO)

# 허용 노출
d.tone(752, 256, 172, 80, OK, r=6, op="14", sw=1.2)
d.t(838, 280, "허용 노출", 13, OK, KR, "middle", 600)
d.t(838, 302, "health · info", 12, INK, MONO)
d.t(838, 322, "prometheus", 12, INK, MONO)

# 비노출 차단
d.tone(752, 364, 172, 80, BAD, r=6, op="14", sw=1.2)
d.t(838, 388, "비노출 차단", 13, BAD, KR, "middle", 600)
d.t(838, 410, "heapdump · env", 12, INK, MONO)
d.t(838, 430, "shutdown", 12, MUTED, MONO)

# 4. 범례 (LEGEND_Y = 484, bottom margin = 24px >= 16px)
LEGEND_Y = 484
d.legend(
    LEGEND_Y,
    [
        ("관리 포트 · 보안 체인", ACC),
        ("진입 · 내부 경로", INFO),
        ("허용 · 정상 응답", OK),
        ("차단 · 비노출", BAD),
    ],
)

out = ASSETS / "01-01.actuator-security-isolation.svg"
d.save(str(out))
print(f"생성 완료: {out} ({W}x{H})")
