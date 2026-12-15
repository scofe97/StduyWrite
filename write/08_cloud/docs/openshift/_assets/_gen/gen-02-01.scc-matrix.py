#!/usr/bin/env python3
# 타입 스펙: type-dp-security-matrix
"""OpenShift 내장 SCC 4종과 6개 보안 제약 축 비교 행렬."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# type-dp-security-matrix §2 결정론적 좌표 공식 (한글 12px 수용을 위해 row_h=44, stride=48)
left_pad = 12
right_pad = 48
comp_col_w = 208
comp_role_gap = 12
role_col_w = 148
role_col_gap = 16
header_h = 52
row_h = 44
row_stride = 48

roles = [
    ("restricted-v2", "기본 인증 사용자"),
    ("nonroot-v2",    "비루트 고정 UID"),
    ("anyuid",        "임의 UID·GID"),
    ("privileged",    "호스트 전체 개방"),
]

components = [
    ("runAsUser",        "UID 전략"),
    ("fsGroup",          "볼륨 GID"),
    ("seLinuxContext",   "MCS 라벨"),
    ("volumes",          "허용 볼륨"),
    ("allowHost*",       "호스트 공유"),
    ("privileged 컨테이너", "특권 실행"),
]

# cells[row][col] = (value, state_color_key, focal_sub)
# state: "focal" | "ok" | "warn" | "bad"
grid = [
    [("MustRunAsRange", "focal", "네임스페이스 대역"), ("MustRunAsNonRoot", "ok", None), ("RunAsAny", "warn", None), ("RunAsAny", "bad", None)],
    [("MustRunAs", "ok", None),      ("RunAsAny", "warn", None),     ("RunAsAny", "warn", None),  ("RunAsAny", "bad", None)],
    [("MustRunAs", "ok", None),      ("MustRunAs", "ok", None),      ("MustRunAs", "ok", None),   ("RunAsAny", "bad", None)],
    [("제한 목록", "ok", None),       ("제한 목록", "ok", None),       ("제한 목록", "ok", None),    ("* (hostPath 포함)", "bad", None)],
    [("차단", "ok", None),            ("차단", "ok", None),            ("차단", "ok", None),         ("허용", "bad", None)],
    [("차단", "ok", None),            ("차단", "ok", None),            ("차단", "ok", None),         ("허용", "bad", None)],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44

d = D(
    W, H,
    "OPENSHIFT · BUILT-IN SCC SECURITY MATRIX",
    "OpenShift 내장 SCC 4종의 제약 수준 비교",
    "restricted-v2, nonroot-v2, anyuid, privileged 네 내장 SCC 가 runAsUser, fsGroup, seLinuxContext, volumes, 호스트 공유, 특권 실행을 어떻게 제한하거나 여는지 비교한다.",
    "restricted-v2 가 기본 임의 UID 를 강제하며, 고정 비루트 UID 는 nonroot-v2·anyuid 로, hostPath·특권은 privileged 로만 열린다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 22, "제약 항목", 12, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 40, "vs. 내장 SCC", 11, MUTED, KR)

def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)

for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 22, rname, 12, INK, MONO, weight=600)
    d.t(rx + role_col_w / 2, header_y + 40, rsub, 11, MUTED, KR)

# Data rows
for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    is_ascii = all(ord(c) < 128 for c in cname)
    d.t(left_pad + 12, ry + 26, cname, 12, INK, MONO if is_ascii else KR, anchor="start", weight=600)
    d.t(left_pad + comp_col_w - 12, ry + 26, hint, 11, MUTED, KR, anchor="end")

    for j, (val, st, sub) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        val_ascii = all(ord(c) < 128 for c in val)
        fam = MONO if val_ascii else KR
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="14", sw=1.4)
            d.t(cx_mid, ry + 18, val, 11, ACC, fam, weight=600)
            d.t(cx_mid, ry + 35, sub, 11, ACC, KR)
        elif st == "ok":
            d.tone(cx_box, ry, role_col_w, row_h, OK, r=4, op="12", sw=0.9)
            d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, OK, fam, weight=600)
        elif st == "warn":
            d.tone(cx_box, ry, role_col_w, row_h, WARN, r=4, op="12", sw=0.9)
            d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, WARN, fam, weight=600)
        else:
            d.tone(cx_box, ry, role_col_w, row_h, BAD, r=4, op="14", sw=1.0)
            d.t(cx_mid, ry + 26, val, 12 if not val_ascii else 11, BAD, fam, weight=600)

d.legend(legend_y, [
    ("기본 임의 UID(핵심)", ACC),
    ("제한·차단", OK),
    ("조건 완화", WARN),
    ("호스트·특권 개방", BAD),
])

out = os.path.join(ASSETS, "02-01.scc-matrix.svg")
d.save(out)
print("wrote", out)
