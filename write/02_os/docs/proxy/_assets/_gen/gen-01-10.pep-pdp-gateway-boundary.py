#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""PEP·PDP 신뢰 경계와 API Gateway 인증 위임 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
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

W, H = 960, 488
LEG_Y = 440
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-10 · PEP / PDP BOUNDARY",
    "PEP·PDP 신뢰 경계와 API Gateway 인증 위임",
    "외부 Browser(Cookie)와 API Client(Authorization: Bearer)가 API Gateway(PEP)에 진입해 "
    "TLS 종료·외부 헤더 제거·JWKS 검증·Rate Limit 을 거치고, Auth/IdP(PDP)의 OIDC·Introspection "
    "판단과 failure_mode_allow=false 차단(403/503)을 지나 신뢰 경계 내부 Backend 도메인 인가로 전달되는 구조.",
    lead="게이트웨이(PEP)가 인증·헤더 정리를 맡고 IdP(PDP)가 정책을 판단하며, 백엔드는 도메인 인가에 집중합니다.",
)


def zone(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="5 4"/>'
    )
    sz = 12
    lw = round(text_w(label, sz) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 6}" width="{lw}" height="20" rx="3" fill="{PAPER}"/>')
    d.t(x + 20, y + 20, label, sz, c, KR if is_kr(label) else MONO, "start", 600)


def node(x, y, w, h, title, sub1, stroke=RULE, fill=PAPER2, sw=1.0, title_c=INK):
    d.box(x, y, w, h, fill, stroke, sw)
    t_kr = is_kr(title)
    s1_kr = is_kr(sub1)
    d.t(x + w / 2, y + 24, title, 13, title_c, KR if t_kr else MONO, "middle", 600)
    d.t(x + w / 2, y + 45, sub1, 13 if s1_kr else 11, MUTED, KR if s1_kr else MONO, "middle")


def alabel(x, y, txt, c=MUTED, anchor="middle"):
    sz = 13 if is_kr(txt) else 11
    lw = round(text_w(txt, sz) + 8)
    if anchor == "middle":
        rx = x - lw / 2
    elif anchor == "start":
        rx = x - 4
    else:
        rx = x - lw + 4
    d.o.append(f'<rect x="{rx}" y="{y - 12}" width="{lw}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, anchor, 600)


# 1. Zones (z-order: bg -> zones -> arrows -> nodes)
zone(20, 100, 224, 320, "UNTRUSTED", MUTED)
zone(324, 100, 284, 320, "PEP / PDP", MUTED)
zone(700, 100, 240, 320, "TRUSTED ZONE", MUTED)

# 2. Orthogonal connectors (all strictly axis-aligned, behind boxes)
# Browser -> Gateway (straight horizontal)
d.arrow([(228, 176), (344, 176)], INFO, "info", 1.5)
# API Client -> Gateway (straight horizontal)
d.arrow([(228, 240), (344, 240)], INFO, "info", 1.5)

# Gateway <-> PDP (vertical pair on right side of Gateway)
d.arrow([(448, 264), (448, 336)], WARN, "warn", 1.5)
d.arrow([(528, 336), (528, 264)], WARN, "warn", 1.5, dash="4 3")

# Fail-closed path: Gateway bottom-left -> L-bend left into Blocked Reply box
d.arrow([(372, 264), (372, 368), (228, 368)], BAD, "bad", 1.5, dash="5 3")

# Gateway -> Backend Services (trusted internal forwarding)
d.arrow([(588, 184), (720, 184)], OK, "ok", 1.6)
d.arrow([(588, 232), (656, 232), (656, 312), (720, 312)], OK, "ok", 1.6)

# 3. Nodes
# Zone 1: Untrusted clients + fail-closed error reply
node(36, 148, 192, 56, "Browser", "Cookie (BFF)", stroke=INFO, sw=1.0)
node(36, 212, 192, 56, "API Client", "Authorization: Bearer", stroke=INFO, sw=1.0)
d.tone(36, 336, 192, 64, BAD, r=6, op="14", sw=1.1)
d.t(132, 360, "403 / 503 차단", 13, BAD, KR, "middle", 600)
d.t(132, 383, "failure_mode_allow=false", 11, MUTED, MONO, "middle")

# Zone 2: Focal Gateway (PEP) + Auth/IdP (PDP)
d.tone(344, 148, 244, 116, ACC, r=6, op="14", sw=1.4)
d.t(466, 176, "API Gateway (PEP)", 13, INK, MONO, "middle", 600)
d.t(466, 204, "TLS · 외부 X-Auth-* 제거", 13, MUTED, KR, "middle")
d.t(466, 230, "JWKS 검증 · Rate Limit", 13, MUTED, KR, "middle")

node(408, 336, 180, 64, "Auth · IdP (PDP)", "OIDC · Introspection", stroke=WARN, sw=1.1)

# Zone 3: Trusted Backend Services
node(720, 152, 200, 64, "Order API", "도메인 RBAC", stroke=OK, sw=1.1)
node(720, 280, 200, 64, "Billing API", "도메인 ABAC", stroke=OK, sw=1.1)

# 4. Connector labels (placed clear of zone borders and boxes)
alabel(284, 164, "Cookie", INFO)
alabel(284, 228, "Bearer", INFO)
alabel(436, 304, "Check", WARN, anchor="end")
alabel(540, 304, "200 / 5xx", WARN, anchor="start")
alabel(284, 356, "PDP 장애", BAD)
alabel(656, 172, "X-Auth-User", OK)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("외부 요청", INFO),
        ("PEP (focal)", ACC),
        ("PDP 질의", WARN),
        ("신뢰 전달", OK),
        ("장애 차단", BAD),
    ],
)

out_path = ASSETS / "01-10.pep-pdp-gateway-boundary.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
