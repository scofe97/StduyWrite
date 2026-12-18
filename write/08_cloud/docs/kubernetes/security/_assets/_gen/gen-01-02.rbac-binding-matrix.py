#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""RBAC 스코프 조합(Role·ClusterRole × RoleBinding·ClusterRoleBinding)과 위험 권한별 영향 행렬.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


def text_w(s, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in str(s))


# §2 결정론적 공식 (한글 13px 가독성 확보: row_h=44, stride=48)
left_pad = 12
right_pad = 20
comp_col_w = 212
comp_role_gap = 12
role_col_w = 168
role_col_gap = 12
header_h = 56
row_h = 44
row_stride = 48

roles = [
    ("Role + RB", "단일 NS 한정"),
    ("ClusterRole + RB", "NS별 재사용(권장)"),
    ("ClusterRole + CRB", "클러스터 전역"),
    ("핵심 기준 · 파급", "제약 · 남용 영향"),
]

components = [
    ("유효 범위", "스코프"),
    ("Node · CRD", "전역 리소스"),
    ("secrets", "get·list·watch"),
    ("pods/exec", "서브리소스"),
    ("impersonate", "신원 가장"),
    ("escalate · bind", "가드 우회"),
    ("* 와일드카드", "전체 허용"),
]

# cells[row][col] = (value, state, sub)
# state: "focal" | "ok" | "warn" | "bad" | "info" | "none"
grid = [
    [
        ("지정 NS만", "ok", None),
        ("RB 위치 NS만", "focal", "재사용 · 격리 권장"),
        ("모든 NS · 신규 포함", "warn", None),
        ("Role+CRB 불가", "info", None),
    ],
    [
        ("지정 불가", "none", None),
        ("효력 없음", "none", None),
        ("허용", "info", None),
        ("관리자 전용 한정", "ok", None),
    ],
    [
        ("NS 시크릿 노출", "warn", None),
        ("NS 시크릿 노출", "warn", None),
        ("전 NS 자격 탈취", "bad", None),
        ("list·watch도 평문", "bad", None),
    ],
    [
        ("NS 파드 셸 진입", "warn", None),
        ("NS 파드 셸 진입", "warn", None),
        ("전 노드 파드 장악", "bad", None),
        ("마운트 토큰 탈취", "bad", None),
    ],
    [
        ("NS SA 가장", "warn", None),
        ("NS SA 가장", "warn", None),
        ("임의 사용자·그룹", "bad", None),
        ("관리자 권한 사칭", "bad", None),
    ],
    [
        ("NS 내 자가 승격", "warn", None),
        ("NS 내 자가 승격", "warn", None),
        ("전역 자가 승격", "bad", None),
        ("상승 가드 무력화", "bad", None),
    ],
    [
        ("NS 전 리소스", "warn", None),
        ("NS 전 리소스", "warn", None),
        ("cluster-admin급", "bad", None),
        ("신규 CRD 자동 허용", "bad", None),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 160
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 48
assert W == 964 and W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "MATRIX · RBAC SCOPE & PRIVILEGE ESCALATION",
    "RBAC 바인딩 스코프 조합과 위험 권한별 파급 행렬",
    "Role+RoleBinding, ClusterRole+RoleBinding, ClusterRole+ClusterRoleBinding 세 스코프 조합이 "
    "유효 범위·비네임스페이스 리소스·secrets·pods/exec·impersonate·escalate/bind·와일드카드 권한에서 어떤 파급을 만드는지 비교한다.",
    lead="공용 규칙은 ClusterRole + RoleBinding 으로 격리하고, 다섯 위험 권한의 전역 바인딩을 우선 차단합니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w // 2, header_y + 23, "스코프 · 위험 권한", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w // 2, header_y + 44, "vs. 바인딩 조합", 13, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    sz_n = 13 if has_kr(rname) else 12
    assert text_w(rname, sz_n) <= role_col_w - 12, rname
    d.t(rx + role_col_w // 2, header_y + 23, rname, sz_n, INK, KR if has_kr(rname) else MONO, weight=600)
    assert text_w(rsub, 13) <= role_col_w - 12, rsub
    d.t(rx + role_col_w // 2, header_y + 44, rsub, 13, MUTED, KR)

# Data rows (no connectors — pure matrix)
for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    sz_c = 13 if has_kr(cname) else 11
    sz_h = 13 if has_kr(hint) else 11
    assert text_w(cname, sz_c) + text_w(hint, sz_h) + 10 <= comp_col_w - 20, (cname, hint)
    d.t(left_pad + 10, ry + 26, cname, sz_c, INK, KR if has_kr(cname) else MONO, anchor="start", weight=600)
    d.t(left_pad + comp_col_w - 10, ry + 26, hint, sz_h, MUTED, KR if has_kr(hint) else MONO, anchor="end")

    for j, (val, st, sub) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w // 2
        fam = KR if has_kr(val) else MONO
        sz_v = 13 if has_kr(val) else 11
        assert text_w(val, sz_v) <= role_col_w - 12, val

        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="16", sw=1.4)
            d.t(cx_mid, ry + 18, val, 13, ACC, fam, weight=600)
            assert text_w(sub, 13) <= role_col_w - 12, sub
            d.t(cx_mid, ry + 36, sub, 13, ACC, KR)
        elif st == "ok":
            d.tone(cx_box, ry, role_col_w, row_h, OK, r=4, op="12", sw=0.9)
            d.t(cx_mid, ry + 26, val, sz_v, OK, fam, weight=600)
        elif st == "info":
            d.tone(cx_box, ry, role_col_w, row_h, INFO, r=4, op="12", sw=0.9)
            d.t(cx_mid, ry + 26, val, sz_v, INFO, fam, weight=600)
        elif st == "warn":
            d.tone(cx_box, ry, role_col_w, row_h, WARN, r=4, op="12", sw=0.9)
            d.t(cx_mid, ry + 26, val, sz_v, WARN, fam, weight=600)
        elif st == "bad":
            d.tone(cx_box, ry, role_col_w, row_h, BAD, r=4, op="14", sw=1.0)
            d.t(cx_mid, ry + 26, val, sz_v, BAD, fam, weight=600)
        else:
            d.box(cx_box, ry, role_col_w, row_h, PAPER, RULE, sw=0.7, r=4)
            d.t(cx_mid, ry + 26, val, sz_v, SOFT, fam, weight=400)

d.legend(
    legend_y,
    [
        ("권장 격리(핵심)", ACC),
        ("최소 범위·통제", OK),
        ("제약·전역 규칙", INFO),
        ("NS 단위 위험", WARN),
        ("전역 권한 상승", BAD),
    ],
)

out = ASSETS / "01-02.rbac-binding-matrix.svg"
d.save(str(out))
print("wrote", out)
