#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""접근 방식 3종(공유 admin·임퍼소네이션 프록시·개인 IAM/OIDC)별 감사 로그 필드와 개인 귀속 비교 격자.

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

# 스펙 §2 결정론적 좌표 공식 (다크 스킨, 3행 × 4열, W=920)
LEFT_PAD = 12
RIGHT_PAD = 12
COMP_COL_W = 176
COMP_ROLE_GAP = 12
ROLE_COL_W = 168
ROLE_COL_GAP = 12
HEADER_Y = 92
HEADER_H = 52
ROW_Y0 = 156
ROW_H = 56
ROW_STRIDE = 64

COLUMNS = [
    ("user.username", "인증 주체"),
    ("impersonatedUser", "위장 대상"),
    ("sourceIPs", "발신·경유 IP"),
    ("개인 귀속", "사고 추적성"),
]

ROWS = [
    ("공유 admin", "정적 kubeconfig"),
    ("인증 프록시", "Rancher · 임퍼소네이션"),
    ("개인 IAM·OIDC", "직접 API 접근"),
]

# cells[row][col] = (line1, line2, state)
# state: "focal" | "ok" | "warn" | "bad" | "info"
GRID = [
    [
        ("kubernetes-admin", "단일 공유 CN", "bad"),
        ("비어 있음 (null)", "위장 미사용", "info"),
        ("NAT · Bastion IP", "공유 출구 주소", "warn"),
        ("개인 귀속 불가", "실제 작업자 불명", "bad"),
    ],
    [
        ("cattle-impersonation-", "<user ID> · 사용자별 SA", "warn"),
        ("u-xxxxx · groups", "Impersonate 헤더", "ok"),
        ("에이전트·프록시 IP", "XFF 전달 의존", "warn"),
        ("프록시 대조 필요", "ID·사람 매핑 필수", "warn"),
    ],
    [
        ("IAM ARN · OIDC ID", "개인 신원 기록", "ok"),
        ("비어 있음 (null)", "직접 토큰 인증", "info"),
        ("단말 · VPN IP", "직접 발신 주소", "ok"),
        ("직접 귀속 가능", "단일 로그로 특정", "focal"),
    ],
]

N_COLS = len(COLUMNS)
N_ROWS = len(ROWS)
W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + N_COLS * ROLE_COL_W + (N_COLS - 1) * ROLE_COL_GAP + RIGHT_PAD
ROWS_BOTTOM = ROW_Y0 + (N_ROWS - 1) * ROW_STRIDE + ROW_H
LEGEND_Y = ROWS_BOTTOM + 24
H = LEGEND_Y + 48
assert W == 920 and W % 4 == 0 and H % 4 == 0


def is_ascii(text):
    return all(ord(ch) < 128 or ch in "·/<>-" for ch in text)


def col_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


d = D(
    W,
    H,
    "KUBERNETES · AUDIT IDENTITY TRACEABILITY MATRIX",
    "접근 방식별 감사 로그 필드와 개인 귀속 비교",
    "공유 admin kubeconfig, Rancher·임퍼소네이션 프록시, 개인별 IAM·OIDC 직접 접근이 "
    "감사 이벤트의 user.username, impersonatedUser, sourceIPs 필드와 사고 시 개인 귀속 가능성에 미치는 차이를 비교한다.",
    lead="개인별 IAM·OIDC 직접 접근만 프록시 로그 대조 없이 단일 감사 이벤트로 실제 작업자를 귀속할 수 있습니다",
)

# Header row
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, sw=0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 22, "접근 방식", 13, INK, KR, weight=600)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 40, "vs. 감사 필드", 12, MUTED, KR)

for j, (cname, csub) in enumerate(COLUMNS):
    cx = col_x(j)
    d.box(cx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, sw=0.9, r=6)
    cfam = MONO if is_ascii(cname) else KR
    csz = 12 if cfam == MONO else 13
    d.t(cx + ROLE_COL_W / 2, HEADER_Y + 22, cname, csz, INK, cfam, weight=600)
    d.t(cx + ROLE_COL_W / 2, HEADER_Y + 40, csub, 12, MUTED, KR)

STATE_STYLE = {
    "focal": (ACC, "18", 1.4),
    "ok": (OK, "12", 0.9),
    "warn": (WARN, "12", 0.9),
    "bad": (BAD, "14", 1.0),
    "info": (INFO, "12", 0.9),
}

# Data rows
for i, (rname, rsub) in enumerate(ROWS):
    ry = ROW_Y0 + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, sw=0.9, r=4)
    d.t(LEFT_PAD + 12, ry + 24, rname, 13, INK, KR, anchor="start", weight=600)
    sfam = MONO if is_ascii(rsub) else KR
    d.t(LEFT_PAD + 12, ry + 44, rsub, 11 if sfam == MONO else 12, MUTED, sfam, anchor="start")

    for j, (l1, l2, st) in enumerate(GRID[i]):
        bx = col_x(j)
        cx_mid = bx + ROLE_COL_W / 2
        col, op, sw = STATE_STYLE[st]
        d.tone(bx, ry, ROLE_COL_W, ROW_H, col, r=4, op=op, sw=sw)

        f1 = MONO if is_ascii(l1) else KR
        f2 = MONO if is_ascii(l2) else KR
        s1 = 13 if f1 == KR else 11
        s2 = 12 if f2 == KR else 11
        c2 = col if st == "focal" else MUTED

        d.t(cx_mid, ry + 24, l1, s1, col, f1, weight=600)
        d.t(cx_mid, ry + 44, l2, s2, c2, f2, weight=400)

d.legend(
    LEGEND_Y,
    [
        ("직접 귀속 핵심", ACC),
        ("신원 보존", OK),
        ("미사용 필드", INFO),
        ("간접·추가 대조", WARN),
        ("귀속 불가", BAD),
    ],
)

out = ASSETS / "05-01.audit-identity-comparison.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
