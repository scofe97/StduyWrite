#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""운영 변경 관리 — Standard·Normal·Emergency 세 변경 유형의 통제 기준 5축 비교 격자.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 변경 관리.md §2, ITIL 4 Change Enablement, DORA Streamlining Change Approval.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (W=920, right_pad=48 legend선 일치, 12px/920=1.304%)
left_pad = 12
right_pad = 48
comp_col_w = 136
comp_role_gap = 12
role_col_w = 136
role_col_gap = 8
header_h = 52
row_h = 64
row_stride = 72

roles = [
    ("위험도 · 예시", "대상 범위"),
    ("승인 방식", "Change Authority"),
    ("작업 창", "일정 통제"),
    ("롤백 · 검증", "안전 장치"),
    ("사후 기록", "감사 증적"),
]

components = [
    ("Standard", "저위험 · 반복"),
    ("Normal", "중고위험 · 비정형"),
    ("Emergency", "장애 · 긴급 패치"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad" | "info"
grid = [
    [
        ("낮음 · CI/CD", "검증된 IaC 배포", "ok"),
        ("사전 승인 완료", "CI · PR 자동 통과", "focal"),
        ("상시 배포", "대기 창 없음", "ok"),
        ("자동 테스트", "자동 검증 · 롤백", "ok"),
        ("자동 귀속", "커밋 · Sync 로그", "info"),
    ],
    [
        ("중 · 고위험", "DB · IAM · 망", "warn"),
        ("영향 분석 · SoD", "도메인 리뷰 승인", "warn"),
        ("예약 작업 창", "동결 기간 제외", "warn"),
        ("롤백 계획 필수", "복구 절차 검증", "info"),
        ("PIR · 증적 링크", "티켓 · diff 연계", "info"),
    ],
    [
        ("긴급 · 고영향", "장애 · KEV 패치", "bad"),
        ("최소 긴급 승인", "지휘자 · ECAB", "bad"),
        ("즉시 실행", "리드 타임 면제", "bad"),
        ("즉각 완화 우선", "안전 복구 검증", "warn"),
        ("사후 티켓 필수", "PIR · 포스트모템", "bad"),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 24
H = legend_y + 44
assert W == 920 and W % 4 == 0 and H % 4 == 0 and H - (legend_y + 24) >= 16

d = D(
    W,
    H,
    "GOVERNANCE · CHANGE TYPES MATRIX",
    "변경 유형별 통제 기준 비교 격자",
    "Standard Change, Normal Change, Emergency Change 세 변경 유형의 위험도·예시, 승인 방식, 작업 창, 롤백·검증, 사후 기록 다섯 통제 기준을 비교하는 격자. Standard Change 의 사전 승인과 자동 게이트 통과를 핵심 강조점으로 표시한다.",
    lead="위험도에 따라 승인·작업 창·검증 강도를 달리하며, 반복 변경을 Standard Change 로 옮겨 승인 병목을 줄입니다.",
)


def pick_font(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 22, "변경 유형", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 40, "ITIL 4", 12, MUTED, MONO)

for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 22, rname, 13, INK, pick_font(rname), weight=600)
    d.t(rx + role_col_w / 2, header_y + 40, rsub, 12, MUTED, pick_font(rsub))

STATE_COLOR = {
    "focal": ACC,
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
    "info": INFO,
}

# Data rows
for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    d.t(left_pad + 12, ry + 26, cname, 14, INK, pick_font(cname), anchor="start", weight=600)
    d.t(left_pad + 12, ry + 48, hint, 12, MUTED, pick_font(hint), anchor="start")

    for j, (line1, line2, st) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        c = STATE_COLOR[st]
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="16", sw=1.5)
            d.t(cx_mid, ry + 26, line1, 13, ACC, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 48, line2, 12, INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.1 if st == "bad" else 0.9
            d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 26, line1, 13, c, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 48, line2, 12, MUTED, pick_font(line2))

d.legend(
    legend_y,
    [
        ("핵심 자동화", ACC),
        ("저위험 · 상시", OK),
        ("사전 검토", WARN),
        ("긴급 · 고위험", BAD),
        ("증적 · 검증", INFO),
    ],
)

out_path = ASSETS / "변경 관리.change-types-matrix.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
