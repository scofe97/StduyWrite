#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""IaC PR GitOps 실행 방식 3종(Atlantis · 일반 CI+OIDC · 관리형 TACOS)의 5축 비교 격자.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 01-02.Atlantis·IaC PR GitOps와 드리프트 제어.md §3.
공식 근거: Atlantis Docs, GitHub Actions OIDC/Concurrency Docs, HCP Terraform · Spacelift · env0 공식 문서.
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

# 스펙 §2 결정론적 좌표 공식 (W=960, right_pad=48 legend 선과 정렬, 13px/960=1.354%)
left_pad = 12
right_pad = 48
comp_col_w = 136
comp_role_gap = 12
role_col_w = 144
role_col_gap = 8
header_h = 52
row_h = 64
row_stride = 72

roles = [
    ("적용 시점", "Apply 타이밍"),
    ("PR 단위 Lock", "동시성 제어"),
    ("자격증명 분리", "IAM · 토큰"),
    ("드리프트 탐지", "Drift 감지"),
    ("운영 부담", "호스팅 · 비용"),
]

components = [
    ("Atlantis", "자체 호스팅"),
    ("일반 CI+OIDC", "Actions·GitLab"),
    ("관리형 TACOS", "HCP·Spacelift"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad" | "info"
grid = [
    [
        ("머지 전 적용", "PR 코멘트 apply", "ok"),
        ("dir·workspace 락", "선점 충돌 차단", "focal"),
        ("서버 IAM 집중", "역할 분리 필요", "bad"),
        ("별도 스케줄", "Cron · API 연동", "warn"),
        ("Webhook·HA", "서버 직접 운영", "warn"),
    ],
    [
        ("머지 후 적용", "실패 시 main 오염", "warn"),
        ("직접 설계 필요", "concurrency 그룹", "warn"),
        ("OIDC 단기 토큰", "환경별 IAM 격리", "ok"),
        ("Cron 워크플로", "exitcode 2 알림", "info"),
        ("별도 서버 없음", "CI 러너 재사용", "ok"),
    ],
    [
        ("유연 선택", "머지 전·후 지원", "ok"),
        ("실행 큐 내장", "원격 State 통합", "ok"),
        ("동적 자격증명", "워크스페이스 격리", "ok"),
        ("스케줄 내장", "대시보드 자동화", "ok"),
        ("벤더 종속 · 과금", "리소스·워커 비례", "bad"),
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
assert W == 960 and W % 4 == 0 and H % 4 == 0 and H - (legend_y + 24) >= 16

d = D(
    W,
    H,
    "IAC GITOPS · 01-02 · OPTIONS MATRIX",
    "Atlantis · 일반 CI+OIDC · 관리형 TACOS 비교 격자",
    "Atlantis 자체 호스팅, 일반 CI와 OIDC 조합, 관리형 TACOS 세 IaC 실행 방식의 적용 시점, PR 단위 Lock, "
    "자격증명 분리, 드리프트 탐지, 운영 부담 다섯 축을 비교하는 격자. Atlantis 의 디렉토리·워크스페이스 단위 "
    "PR Lock 선점 차단을 핵심 차별점으로 강조한다.",
    lead="Atlantis 는 PR 단위 Lock·머지 전 적용에, 일반 CI+OIDC 는 자격증명 격리에, TACOS 는 통합 자동화에 강점이 있습니다",
)


def pick_font(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


def pick_size(txt, primary=False):
    if primary:
        return 13
    return 13 if any("가" <= ch <= "힣" for ch in str(txt)) else 12


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 22, "실행 방식", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 41, "IaC GitOps", 12, MUTED, MONO)

for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 22, rname, 13, INK, pick_font(rname), weight=600)
    d.t(rx + role_col_w / 2, header_y + 41, rsub, pick_size(rsub), MUTED, pick_font(rsub))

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
    d.t(left_pad + 12, ry + 26, cname, 13, INK, pick_font(cname), anchor="start", weight=600)
    d.t(left_pad + 12, ry + 48, hint, pick_size(hint), MUTED, pick_font(hint), anchor="start")

    for j, (line1, line2, st) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        c = STATE_COLOR[st]
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="16", sw=1.5)
            d.t(cx_mid, ry + 26, line1, pick_size(line1, True), ACC, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 48, line2, pick_size(line2), INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.1 if st == "bad" else 0.9
            d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 26, line1, pick_size(line1, True), c, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 48, line2, pick_size(line2), MUTED, pick_font(line2))

d.legend(
    legend_y,
    [
        ("핵심 차별점", ACC),
        ("기본 강점", OK),
        ("직접 설계 · 부담", WARN),
        ("주요 위험 · 비용", BAD),
        ("스케줄 구성", INFO),
    ],
)

out_path = ASSETS / "01-02.iac-gitops-options-matrix.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
