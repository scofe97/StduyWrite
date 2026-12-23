#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix — 설치 전 9개 점검 항목 × 4개 축(실행 시점 · init preflight · 워커 join · 사람 확인) 매트릭스. kubeadm v1.34~v1.38 checks.go 기준으로 자동 오류 차단, 경고·일부 검사, 미검사(전수 수동)를 구분하고 swap 경고-kubelet 실패 함정을 focal 1곳으로 강조한다.
"""설치 전 서버 점검 9개 항목 × kubeadm 검사 경계 매트릭스.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc

W = 960
assert W % 4 == 0


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


class Canvas(D):
    """dd.py 를 수정하지 않고 lead·legend 한글 가독성(>=13px)을 맞춘 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 22 + int(text_w(lab, 13)) + 26


# ── 파라미터 계약 (매트릭스 §1~§2, 4px 격자) ────────────────────────────────
LEFT_PAD = 16
RIGHT_PAD = 16
COMP_COL_W = 204
COMP_GAP = 12
ROLE_COL_W = 172
ROLE_GAP = 8
HEADER_Y = 92
HEADER_H = 52
ROW_Y0 = 156
ROW_H = 36
ROW_STRIDE = 40

ROLES = [
    ("실행 시점", "pkg 전 · 후"),
    ("init preflight", "컨트롤 플레인"),
    ("워커 join", "부분집합 검사"),
    ("사람 확인", "설치 전 필수"),
]

COMPONENTS = [
    "1. 사양 · OS · cgroup",
    "2. 커널 모듈 · sysctl",
    "3. swap 비활성화",
    "4. 시간 동기화",
    "5. 이름 · MAC · UUID",
    "6. 포트 · HA LB",
    "7. 디스크 · overlay",
    "8. 컨테이너 런타임",
    "9. 폐쇄망 · CA 신뢰",
]

# (텍스트, 색 토큰, focal 여부)
# OK=자동 오류 차단, WARN=경고·일부·수동 보완, BAD=미검사(전수 수동), INFO=실행 시점, ACC=focal(swap 함정)
GRID = [
    [("패키지 전", INFO, False), ("오류 · 사양·v1(1.35+)", OK, False), ("오류 · 커널·v1(1.35+)", OK, False), ("권고 2GB · nft", WARN, False)],
    [("패키지 전", INFO, False), ("오류 (ip_forward)", OK, False), ("오류 (ip_forward)", OK, False), ("모듈 · bridge 키", WARN, False)],
    [("패키지 전", INFO, False), ("경고 (kubelet 실패)", ACC, True), ("경고만", WARN, False), ("영구 해제 · zram", WARN, False)],
    [("패키지 전", INFO, False), ("미검사", BAD, False), ("미검사", BAD, False), ("전수 필수", BAD, False)],
    [("패키지 전", INFO, False), ("설정 오류 · 이름 경고", WARN, False), ("설정 오류 · 이름 경고", WARN, False), ("MAC · UUID 중복", WARN, False)],
    [("패키지 전", INFO, False), ("포트 오류·방화벽 경고", WARN, False), ("오류 (10250 점유)", OK, False), ("HA LB · nc 도달", WARN, False)],
    [("패키지 전", INFO, False), ("미검사", BAD, False), ("미검사", BAD, False), ("용량 · ftype=1", BAD, False)],
    [("패키지 후", INFO, False), ("오류(소켓)·경고(1.35+)", WARN, False), ("오류(소켓)·경고(1.35+)", WARN, False), ("SystemdCgroup", WARN, False)],
    [("전(저장소) · 후(pull)", INFO, False), ("오류 (ImagePull)", OK, False), ("미검사", BAD, False), ("워커 pull · CA", BAD, False)],
]

N_ROLES = len(ROLES)
N_COMP = len(COMPONENTS)
assert LEFT_PAD + COMP_COL_W + COMP_GAP + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_GAP + RIGHT_PAD == W

ROWS_BOTTOM = ROW_Y0 + (N_COMP - 1) * ROW_STRIDE + ROW_H
LEGEND_Y = ROWS_BOTTOM + 20
H = LEGEND_Y + 48
assert H % 4 == 0

d = Canvas(
    W,
    H,
    "KUBERNETES · PREFLIGHT MATRIX",
    "설치 전 9개 항목과 kubeadm preflight 검사 경계",
    "설치 전 서버 점검 9개 항목에 대해 패키지 설치 전후 시점, 컨트롤 플레인 init preflight, 워커 join preflight, 사람 수동 확인 몫을 비교하는 매트릭스. swap 항목의 preflight 경고 후 kubelet 기동 실패 함정을 강조한다.",
    lead="kubeadm v1.34~v1.38 checks.go 기준 · 워커 join 은 컨트롤 플레인 검사의 부분집합입니다",
)

# ── 헤더 행 ─────────────────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 23, "점검 항목", 13.5, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 42, "1~9번 순서", 13, MUTED, KR, "middle")

def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_GAP + j * (ROLE_COL_W + ROLE_GAP)

for j, (rname, rsub) in enumerate(ROLES):
    rx = role_x(j)
    cx = rx + ROLE_COL_W // 2
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, f"{INK}33", 1.0, r=6)
    ft = KR if any("가" <= ch <= "힣" for ch in rname) else MONO
    fit(rname, 13.5, ROLE_COL_W - 12)
    fit(rsub, 13, ROLE_COL_W - 12)
    d.t(cx, HEADER_Y + 23, rname, 13.5, INK, ft, "middle", 600)
    d.t(cx, HEADER_Y + 42, rsub, 13, MUTED, KR, "middle")

# ── 데이터 9행 ──────────────────────────────────────────────────────────────
for i, cname in enumerate(COMPONENTS):
    ry = ROW_Y0 + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, 0.8, r=4)
    fit(cname, 13, COMP_COL_W - 20)
    d.t(LEFT_PAD + 12, ry + 23, cname, 13, INK, KR, "start", 600)

    for j, (val, col, focal) in enumerate(GRID[i]):
        rx = role_x(j)
        cx = rx + ROLE_COL_W // 2
        if focal:
            d.tone(rx, ry, ROLE_COL_W, ROW_H, col, r=4, op="1F", sw=1.5)
        else:
            d.tone(rx, ry, ROLE_COL_W, ROW_H, col, r=4, op="14", sw=0.9)
        fam = KR if any("가" <= ch <= "힣" for ch in val) else MONO
        sz = 13 if fam == KR else 12
        fit(val, sz, ROLE_COL_W - 10)
        d.t(cx, ry + 23, val, sz, col if (focal or col in (OK, BAD)) else INK, fam, "middle", 600 if focal else 400)

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("실행 시점", INFO),
        ("자동 오류 차단", OK),
        ("경고 · 일부 · 수동 보완", WARN),
        ("미검사 (전수 수동)", BAD),
        ("핵심 함정 (경고→기동 실패)", ACC),
    ],
)

out = ASSETS / "01-01.preflight-scope-matrix.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
