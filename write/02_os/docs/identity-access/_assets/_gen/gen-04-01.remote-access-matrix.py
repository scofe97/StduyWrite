#!/usr/bin/env python3
# 사실 출처: NIST SP 800-207(Zero Trust Architecture), RFC 4301(IPsec), RFC 8446(TLS 1.3), Cloudflare Zero Trust / Twingate / Teleport Docs
# 타입 스펙: type-dp-security-matrix
"""원격 접근 방식 4종(사내 전용망·Site-to-Site/Client VPN·SSL VPN·ZTNA/Access Proxy)과 통제 축 5열 비교 격자."""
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

# 스펙 §2 결정론적 좌표 공식 (5열·한글 13px 수용: W=980 <= 1000, right_pad=48 로 범례선 정렬)
left_pad = 12
right_pad = 48
comp_col_w = 196
comp_role_gap = 12
role_col_w = 136
role_col_gap = 8
header_h = 56
row_h = 52
row_stride = 60

roles = [
    ("검증 단위", "Trust Unit"),
    ("네트워크 노출", "Exposure"),
    ("재택 접근성", "Remote"),
    ("세션 감사", "Audit"),
    ("인바운드 포트", "Inbound"),
]

components = [
    ("사내 전용망", "물리 LAN · 전용선"),
    ("Site-to-Site·Client", "IPsec · WireGuard VPN"),
    ("SSL VPN", "TLS 포털 · 에이전트"),
    ("ZTNA·Access Proxy", "PEP · 아웃바운드"),
]

# cells[row][col] = (value, state, focal_sub)
# state: "focal" | "ok" | "warn" | "bad" | "info"
grid = [
    [
        ("물리·802.1X", "info", None),
        ("사내 L2·L3 대역", "warn", None),
        ("불가 (현장 고정)", "bad", None),
        ("흐름 로그 중심", "warn", None),
        ("외부 미개방", "ok", None),
    ],
    [
        ("터널 수립 1회", "warn", None),
        ("허용 CIDR 전체", "bad", None),
        ("에이전트 설치", "info", None),
        ("IP·바이트 기록", "warn", None),
        ("UDP 500·4500", "bad", None),
    ],
    [
        ("포털 로그인 시", "warn", None),
        ("포털·서브넷 혼재", "warn", None),
        ("브라우저·경량 앱", "ok", None),
        ("포털 접속 기록", "info", None),
        ("TCP 443 개방", "bad", None),
    ],
    [
        ("요청·세션별 신원", "ok", None),
        ("단일 앱만 노출", "focal", "L3 경로 없음"),
        ("인터넷·MFA 즉시", "ok", None),
        ("L7 요청·명령", "ok", None),
        ("0포트 (역연결)", "ok", None),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 160
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "REMOTE ACCESS CONTROL MATRIX",
    "원격 접근 방식 4종 통제 축 비교",
    "사내 전용망, Site-to-Site 및 Client VPN, SSL VPN, ZTNA 및 Access Proxy 네 가지 접근 방식을 검증 단위, 네트워크 노출, 재택 접근성, 세션 감사, 인바운드 포트 다섯 통제 축으로 비교한다.",
    lead="ZTNA·Access Proxy 는 인바운드 포트 개방 없이 단일 앱만 L7 로 노출하며, 요청별 신원 검증과 세밀한 감사를 제공합니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 24, "접근 방식", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 44, "vs. 통제 축", 13, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 24, rname, 13, INK, KR, weight=600)
    d.t(rx + role_col_w / 2, header_y + 44, rsub, 11, MUTED, MONO)

# Data rows
STYLE = {
    "ok": (OK, "12", 0.9),
    "warn": (WARN, "12", 0.9),
    "bad": (BAD, "14", 1.0),
    "info": (INFO, "12", 0.9),
}

for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    cname_ascii = all(ord(c) < 128 or c == "·" for c in cname)
    d.t(left_pad + 12, ry + 22, cname, 12 if cname_ascii else 13, INK, MONO if cname_ascii else KR, anchor="start", weight=600)
    hint_ascii = all(ord(c) < 128 or c == "·" for c in hint)
    d.t(left_pad + 12, ry + 42, hint, 11 if hint_ascii else 13, MUTED, MONO if hint_ascii else KR, anchor="start")

    for j, (val, st, sub) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        val_ascii = all(ord(c) < 128 or c == "·" for c in val)
        fam = MONO if val_ascii else KR
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="14", sw=1.4)
            d.t(cx_mid, ry + 22, val, 13, ACC, fam, weight=600)
            d.t(cx_mid, ry + 42, sub, 13, ACC, KR)
        else:
            col, op, sw = STYLE[st]
            d.tone(cx_box, ry, role_col_w, row_h, col, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 31, val, 13 if not val_ascii else 11, col, fam, weight=600)

d.legend(
    legend_y,
    [
        ("핵심(단일 앱 격리)", ACC),
        ("최소 권한·유연", OK),
        ("경계 의존·제한", WARN),
        ("과노출·포트 개방", BAD),
        ("중립 특성", INFO),
    ],
)

out = os.path.join(ASSETS, "04-01.remote-access-matrix.svg")
d.save(out)
print("wrote", out)
