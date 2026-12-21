#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""감사 로그 이상 탐지 5대 시나리오별 소스·핵심 필드·심각도·정상 자동화 예외 매트릭스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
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

# 스펙 §2 결정론적 좌표 공식 (모든 상수 4의 배수, W=920, right_pad=48 legend선 일치, 12px/920=1.304%)
left_pad = 12
right_pad = 48
comp_col_w = 156
comp_role_gap = 12
role_col_w = 164
role_col_gap = 12
header_h = 52
row_h = 56
row_stride = 64

roles = [
    ("로그 소스", "수집원"),
    ("핵심 필드", "판별 조건"),
    ("심각도", "등급"),
    ("정상 자동화 예외", "오탐 통제"),
]

components = [
    ("ClusterRoleBinding", "권한 상승"),
    ("secrets 대량 읽기", "자격증명 탈취"),
    ("운영 pods/exec", "debug · attach"),
    ("감사 로깅 중단", "정책 변경 시도"),
    ("비업무 특권 승격", "sudo · AssumeRole"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad" | "info"
grid = [
    [
        ("K8s Audit", "audit.k8s.io", "info"),
        ("verb: create·patch", "cluster-admin 부여", "info"),
        ("Critical (P1)", "즉시 호출", "bad"),
        ("ArgoCD · Helm SA", "GitOps PR", "ok"),
    ],
    [
        ("K8s Audit", "Metadata 수준", "info"),
        ("verb: list·get", "단기 대량 조회", "info"),
        ("High (P2)", "임계 경보", "warn"),
        ("ESO · Cert-Manager", "전용 SA 허용", "ok"),
    ],
    [
        ("K8s Audit", "Request 수준", "info"),
        ("pods/exec", "ephemeralcontainers", "info"),
        ("High (P2)", "티켓 확인", "warn"),
        ("승인 긴급 티켓", "세션 프록시", "ok"),
    ],
    [
        ("CloudTrail · auditd", "K8s · DB Audit", "info"),
        ("StopLogging · -e 2", "Policy 변경", "info"),
        ("Critical (P0)", "증거 인멸", "focal"),
        ("예외 없음", "변경 창구만", "bad"),
    ],
    [
        ("auditd · CloudTrail", "DB Audit", "info"),
        ("uid=0 · AssumeRole", "비업무 시간", "info"),
        ("High (P2)", "온콜 검증", "warn"),
        ("배치 · 백업 SA", "지정 IP·시간", "ok"),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44
assert W == 920 and W % 4 == 0 and H % 4 == 0 and H - (legend_y + 24) >= 16

d = D(
    W,
    H,
    "SECURITY MATRIX · AUDIT ANOMALY ALERT RULES",
    "이상 탐지 경보 규칙과 자동화 예외 매트릭스",
    "ClusterRoleBinding 상승, secrets 대량 읽기, 운영 pods/exec·debug, 감사 로깅 중단 시도, 비업무 특권 승격 5대 시나리오를 "
    "로그 소스, 핵심 필드, 심각도, 정상 자동화 예외 4열로 정리한 보안 탐지 매트릭스.",
    lead="5대 고위험 감사 이벤트의 탐지 필드·심각도와 정상 CI·Operator 자동화 예외 경계를 한 표에 고정합니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 22, "탐지 시나리오", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 40, "고위험 5종", 12, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 22, rname, 13, INK, KR, weight=600)
    d.t(rx + role_col_w / 2, header_y + 40, rsub, 12, MUTED, KR)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in txt)


def pick_font(txt):
    return KR if has_kr(txt) else MONO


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
    d.t(left_pad + 10, ry + 23, cname, 12 if has_kr(cname) else 11, INK, pick_font(cname), anchor="start", weight=600)
    d.t(left_pad + 10, ry + 43, hint, 12 if has_kr(hint) else 11, MUTED, pick_font(hint), anchor="start")

    for j, (line1, line2, st) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        c = STATE_COLOR[st]
        s1 = 12 if has_kr(line1) else 11
        s2 = 12 if has_kr(line2) else 11
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="18", sw=1.4)
            d.t(cx_mid, ry + 23, line1, s1, ACC, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, s2, INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.0 if st == "bad" else 0.9
            d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 23, line1, s1, c, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, s2, MUTED, pick_font(line2))

d.legend(
    legend_y,
    [
        ("증거 인멸(Focal)", ACC),
        ("즉시 차단 · 예외 없음", BAD),
        ("고위험 경보", WARN),
        ("소스 · 판별 필드", INFO),
        ("자동화 예외", OK),
    ],
)

out = ASSETS / "01-01.audit-alert-rules-matrix.svg"
d.save(str(out))
print("wrote", out.name)
