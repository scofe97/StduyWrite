#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""PSA · ValidatingAdmissionPolicy(CEL) · OPA Gatekeeper · Kyverno 4개 정책 엔진 × 5개 축 비교 행렬.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# §2 결정론적 좌표 공식 (5열 · 4행 · viewBox 폭 984 · 한글 13px)
left_pad = 12
right_pad = 24
comp_col_w = 208
comp_role_gap = 12
role_col_w = 136
role_col_gap = 12
header_h = 56
row_h = 60
row_stride = 68

cols = [
    ("웹훅 의존",      "실행 위치"),
    ("정책 언어",      "작성 방식"),
    ("Mutate·Generate", "변이·생성"),
    ("이미지 서명",     "공급망 검증"),
    ("교착 위험",      "장애 반경"),
]

engines = [
    ("PSA",            "네임스페이스 레이블"),
    ("CEL VAP",        "ValidatingAdmissionPolicy"),
    ("OPA Gatekeeper", "외부 웹훅 · Rego"),
    ("Kyverno",        "외부 웹훅 · CEL"),
]

# grid[row][col] = (primary, sub, state)
grid = [
    [
        ("없음 (내장)",     "apiserver",     "ok"),
        ("고정 3등급",      "PSS 레이블",     "info"),
        ("미지원",          "검증 전용",      "bad"),
        ("미지원",          "범위 밖",        "bad"),
        ("없음",            "웹훅 없음",      "ok"),
    ],
    [
        ("없음 (내장)",     "v1.30 GA",      "ok"),
        ("CEL 식",          "내장 + Binding", "info"),
        ("검증 전용",       "변이는 MAP",     "warn"),
        ("미지원",          "범위 밖",        "bad"),
        ("없음",            "웹훅 없음",      "ok"),
    ],
    [
        ("외부 웹훅",       "HA·TLS 필요",    "warn"),
        ("Rego (DSL)",      "Template 분리",  "info"),
        ("Mutate 지원",     "Generate 없음",  "warn"),
        ("미지원",          "외부 확장",      "bad"),
        ("중간 (Ignore)",   "Fail 시 주의",   "warn"),
    ],
    [
        ("외부 웹훅",       "4종 컨트롤러",   "warn"),
        ("CEL (v1.20+)",    "전용 정책 CRD",  "ok"),
        ("모두 지원",       "Mutate·Generate", "focal"),
        ("Cosign 내장",     "ImageValidating", "ok"),
        ("높음 (Fail)",     "NS 제외 필수",   "bad"),
    ],
]

n_cols = len(cols)
n_rows = len(engines)

W = left_pad + comp_col_w + comp_role_gap + n_cols * role_col_w + (n_cols - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 160
rows_bottom = row_y0 + (n_rows - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44
assert W == 984 and W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


def col_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


d = D(
    W,
    H,
    "KUBERNETES · POLICY ENGINE COMPARISON MATRIX",
    "쿠버네티스 정책 엔진 4종 비교 행렬",
    "PSA, ValidatingAdmissionPolicy(CEL), OPA Gatekeeper, Kyverno 네 정책 엔진을 웹훅 의존, 정책 언어, "
    "Mutate·Generate 지원, 이미지 서명 검증, 웹훅 교착 위험 다섯 축으로 비교한다.",
    lead="내장 엔진(PSA·CEL VAP)은 웹훅 장애 반경이 없고, 외부 엔진(Gatekeeper·Kyverno)은 변이·생성·서명 검증을 얻는 대신 HA 와 교착 방어가 필요합니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w // 2, header_y + 24, "정책 엔진", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w // 2, header_y + 44, "vs. 비교 축 5종", 13, MUTED, KR)

for j, (cname, csub) in enumerate(cols):
    cx_box = col_x(j)
    cx_mid = cx_box + role_col_w // 2
    d.box(cx_box, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    cfam = KR if has_kr(cname) else MONO
    csize = 13 if has_kr(cname) else 12
    d.t(cx_mid, header_y + 24, cname, csize, INK, cfam, weight=600)
    d.t(cx_mid, header_y + 44, csub, 13, MUTED, KR)

# Data rows (커넥터 없음 — §3 준수)
state_style = {
    "focal": (ACC,  "18", 1.5),
    "ok":    (OK,   "12", 1.0),
    "info":  (INFO, "12", 1.0),
    "warn":  (WARN, "12", 1.0),
    "bad":   (BAD,  "14", 1.0),
}

for i, (ename, ehint) in enumerate(engines):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    d.t(left_pad + 14, ry + 26, ename, 13, INK, MONO, anchor="start", weight=600)
    eh_fam = KR if has_kr(ehint) else MONO
    eh_sz = 13 if has_kr(ehint) else 10.5
    d.t(left_pad + 14, ry + 48, ehint, eh_sz, MUTED, eh_fam, anchor="start")

    for j, (val, sub, st) in enumerate(grid[i]):
        cx_box = col_x(j)
        cx_mid = cx_box + role_col_w // 2
        c, op, sw = state_style[st]
        d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
        vfam = KR if has_kr(val) else MONO
        vsize = 13 if has_kr(val) else 12
        d.t(cx_mid, ry + 26, val, vsize, c, vfam, weight=600)
        sfam = KR if has_kr(sub) else MONO
        ssize = 13 if has_kr(sub) else 11
        d.t(cx_mid, ry + 48, sub, ssize, MUTED if st != "focal" else ACC, sfam, weight=400)

d.legend(
    legend_y,
    [
        ("Kyverno 핵심", ACC),
        ("내장·강점", OK),
        ("정책 언어", INFO),
        ("제한·부담", WARN),
        ("미지원·교착", BAD),
    ],
)

out = os.path.join(ASSETS, "03-01.policy-engines-matrix.svg")
d.save(out)
print("wrote", out)
