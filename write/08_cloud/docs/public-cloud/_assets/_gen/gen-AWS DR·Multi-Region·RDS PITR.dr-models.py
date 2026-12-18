#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""AWS 4대 DR 전략(Backup & Restore, Pilot Light, Warm Standby, Multi-Site Active-Active) 비교 격자.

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
    _p = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _p)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    sys.modules["dd"] = _mod
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (W=996, 13px/996=1.305% >= 1.3%)
left_pad = 12
right_pad = 48
comp_col_w = 176
comp_role_gap = 12
role_col_w = 140
role_col_gap = 12
header_h = 52
row_h = 56
row_stride = 64

roles = [
    ("평시 데이터", "백업 · 복제"),
    ("평시 컴퓨트", "DR 리전 가동"),
    ("대표 RPO", "손실 허용"),
    ("대표 RTO", "복구 소요"),
    ("비용 · 난이도", "평시 운영"),
]

components = [
    ("Backup & Restore", "스냅샷 · IaC 배포"),
    ("Pilot Light", "핵심 DB 상시"),
    ("Warm Standby", "축소 환경 상시"),
    ("Multi-Site", "Active-Active"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad" | "info"
grid = [
    [
        ("정기 백업", "S3 교차 리전", "info"),
        ("미배포 (0%)", "장애 시 IaC", "ok"),
        ("수 시간", "백업 주기 의존", "bad"),
        ("수 시간", "인프라 재구축", "bad"),
        ("최저 · 낮음", "저장비 중심", "ok"),
    ],
    [
        ("지속 복제", "DB 상시 동기", "info"),
        ("미기동 · 꺼짐", "기동 후 확장", "ok"),
        ("초 ~ 수 분", "비동기 지연", "warn"),
        ("수십 분", "서버 기동 필요", "warn"),
        ("낮음 · 중간", "핵심 DB 유지", "info"),
    ],
    [
        ("지속 복제", "DB 상시 동기", "info"),
        ("축소 상시 가동", "즉시 수신·확장", "warn"),
        ("초 ~ 수 분", "비동기 지연", "ok"),
        ("수 분", "트래픽 전환", "ok"),
        ("중~높음", "이중 배포 유지", "warn"),
    ],
    [
        ("양방향 복제", "Write Forwarding", "warn"),
        ("100% 상시", "양쪽 트래픽", "bad"),
        ("0 근접", "논리 손상 별도", "ok"),
        ("0 근접", "실시간 우회", "ok"),
        ("최고 · 극난이도", "충돌 · 분산 락", "focal"),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 48
assert W == 996 and W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "AWS DR STRATEGIES · BACKUP TO MULTI-SITE ACTIVE-ACTIVE",
    "AWS 4대 DR 전략의 평시 구성과 RPO·RTO·비용 비교",
    "Backup & Restore, Pilot Light, Warm Standby, Multi-Site Active-Active 네 전략을 평시 데이터, 평시 컴퓨트, 대표 RPO, 대표 RTO, 비용·난이도 다섯 축으로 비교하는 격자다.",
    lead="RPO·RTO 를 줄일수록 DR 리전의 평시 가동 범위와 데이터 충돌 제어 난이도가 급격히 올라갑니다",
)

# Component header cell
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w // 2, header_y + 22, "DR 전략", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w // 2, header_y + 40, "평시 상태 축", 13, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def pick_font(txt):
    return KR if has_kr(txt) else MONO


def pick_size(txt, kr_sz=13, mono_sz=12):
    return kr_sz if has_kr(txt) else mono_sz


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w // 2, header_y + 22, rname, 13, INK, KR, weight=600)
    d.t(rx + role_col_w // 2, header_y + 40, rsub, 13, MUTED, KR)

STATE_COLOR = {
    "focal": ACC,
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
    "info": INFO,
}

for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    d.t(left_pad + 12, ry + 23, cname, pick_size(cname, 13, 12), INK, pick_font(cname), anchor="start", weight=600)
    d.t(left_pad + 12, ry + 43, hint, pick_size(hint, 13, 12), MUTED, pick_font(hint), anchor="start")

    for j, (line1, line2, st) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w // 2
        c = STATE_COLOR[st]
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="14", sw=1.4)
            d.t(cx_mid, ry + 23, line1, pick_size(line1, 13, 12), ACC, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, pick_size(line2, 13, 11), INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.0 if st == "bad" else 0.9
            d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 23, line1, pick_size(line1, 13, 12), c, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, pick_size(line2, 13, 11), MUTED, pick_font(line2))

d.legend(
    legend_y,
    [
        ("핵심 난이도(충돌)", ACC),
        ("유리 · 저부담", OK),
        ("중간 · 조건부", WARN),
        ("고지연 · 고비용", BAD),
        ("복제 · 백업 기준", INFO),
    ],
)

out = ASSETS / "AWS DR·Multi-Region·RDS PITR.dr-models.svg"
d.save(str(out))
print("wrote", out)
