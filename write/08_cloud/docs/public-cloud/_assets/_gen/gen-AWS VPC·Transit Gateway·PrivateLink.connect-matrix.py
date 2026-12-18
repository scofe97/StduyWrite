#!/usr/bin/env python3
# 사실 출처: AWS VPC Peering(vpc-peering-basics, invalid-peering-configurations), AWS Transit Gateway(how-transit-gateways-work, pricing), AWS PrivateLink(what-is-privatelink, gateway-endpoints, pricing), AWS Direct Connect(WorkingWithVirtualInterfaces)
# 타입 스펙: type-dp-security-matrix
"""AWS 멀티 VPC·하이브리드 연결 방식 5종과 전이성·CIDR 겹침·방향·과금·규모 비교 격자."""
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

# 스펙 §2 결정론적 좌표 공식 (5열·한글 13px 수용: W=992 <= 1000, right_pad=48 로 범례선 정렬)
left_pad = 12
right_pad = 48
comp_col_w = 188
comp_role_gap = 12
role_col_w = 140
role_col_gap = 8
header_h = 56
row_h = 48
row_stride = 56

roles = [
    ("전이적 라우팅", "Transitive"),
    ("CIDR 겹침", "Overlap"),
    ("트래픽 방향", "Direction"),
    ("주 과금 축", "Billing"),
    ("적합 규모", "Scale"),
]

components = [
    ("VPC Peering",      "1:1 VPC 직결"),
    ("Transit Gateway",  "L3 허브 라우터"),
    ("PrivateLink",      "Interface ENI"),
    ("Gateway Endpoint", "S3·DynamoDB"),
    ("Direct Connect",   "전용 물리 회선"),
]

# cells[row][col] = (value, state, focal_sub)
# state: "focal" | "ok" | "warn" | "bad" | "info"
grid = [
    [
        ("불가", "bad", None),
        ("불가", "bad", None),
        ("양방향", "info", None),
        ("교차 AZ 전송", "ok", None),
        ("소수 VPC", "info", None),
    ],
    [
        ("지원 (허브)", "ok", None),
        ("불가 (L3)", "bad", None),
        ("양방향 (격리)", "info", None),
        ("연결·처리 GB", "warn", None),
        ("다수 VPC", "ok", None),
    ],
    [
        ("비전이 (L4)", "info", None),
        ("허용", "focal", "ENI 사설 매핑"),
        ("단방향 (L4)", "ok", None),
        ("AZ 시간·GB", "warn", None),
        ("SaaS·타 계정", "ok", None),
    ],
    [
        ("VPC 내부만", "bad", None),
        ("해당 없음", "info", None),
        ("단방향 (AWS)", "ok", None),
        ("무료", "ok", None),
        ("S3·DDB 대량", "ok", None),
    ],
    [
        ("VIF·TGW 연계", "ok", None),
        ("불가 (BGP)", "bad", None),
        ("양방향 (BGP)", "info", None),
        ("포트·아웃 GB", "warn", None),
        ("대용량 온프렘", "info", None),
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
    "AWS CONNECTIVITY COMPARISON MATRIX",
    "AWS 사설 연결 방식 5종 비교 격자",
    "VPC Peering, Transit Gateway, PrivateLink, Gateway Endpoint, Direct Connect 다섯 연결 방식을 전이적 라우팅, CIDR 겹침 허용, 트래픽 방향, 주 과금 축, 적합 규모 다섯 축으로 비교한다.",
    lead="PrivateLink 는 ENI 사설 매핑으로 CIDR 중복 VPC 간 L4 단방향 노출을 허용하며, 허브 전이성은 Transit Gateway 가 맡습니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 24, "연결 방식", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 44, "vs. 선택 축", 13, MUTED, KR)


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
    d.t(left_pad + 12, ry + 20, cname, 12, INK, MONO, anchor="start", weight=600)
    hint_ascii = all(ord(c) < 128 or c == "·" for c in hint)
    d.t(left_pad + 12, ry + 39, hint, 11 if hint_ascii else 13, MUTED, MONO if hint_ascii else KR, anchor="start")

    for j, (val, st, sub) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        val_ascii = all(ord(c) < 128 or c == "·" for c in val)
        fam = MONO if val_ascii else KR
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="14", sw=1.4)
            d.t(cx_mid, ry + 20, val, 13, ACC, fam, weight=600)
            d.t(cx_mid, ry + 39, sub, 13, ACC, KR)
        else:
            col, op, sw = STYLE[st]
            d.tone(cx_box, ry, role_col_w, row_h, col, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 29, val, 13 if not val_ascii else 11, col, fam, weight=600)

d.legend(
    legend_y,
    [
        ("핵심(CIDR 겹침 허용)", ACC),
        ("지원·저비용", OK),
        ("시간·GB 과금", WARN),
        ("제약·불가", BAD),
        ("특성·규모", INFO),
    ],
)

out = os.path.join(ASSETS, "AWS VPC·Transit Gateway·PrivateLink.connect-matrix.svg")
d.save(out)
print("wrote", out)
