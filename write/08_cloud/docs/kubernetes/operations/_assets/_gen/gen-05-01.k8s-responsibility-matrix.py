#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix — 호스팅 모델 4종(완전 관리형 · 표준 관리형 · 중간 배포판 · 순수 자체 운영) × 운영 책임 6종(컨트롤 플레인 HA · etcd 백업·암호화 · PKI 인증서 갱신 · 마이너 업그레이드 · API 플래그 제어 · 워커 OS 패치) 소유 주체 매트릭스. 표준 관리형에서 워커 OS 패치가 클라우드별로 갈리는 경계(EKS 사용자 AMI · GKE·AKS 기본 자동)를 focal 1곳으로 강조한다.
"""관리형 대 자체 운영 호스팅 모델 4종 × 운영 책임 6종 분담 매트릭스.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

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
            x += 22 + int(text_w(lab, 13)) + 24


# ── 파라미터 계약 (매트릭스 §1~§2, 4px 격자) ────────────────────────────────
LEFT_PAD = 16
RIGHT_PAD = 16
COMP_COL_W = 196
COMP_GAP = 12
ROLE_COL_W = 174
ROLE_GAP = 8
HEADER_Y = 92
HEADER_H = 52
ROW_Y0 = 156
ROW_H = 40
ROW_H_MULTI = 68
ROW_GAP = 4

ROLES = [
    ("완전 관리형", "Autopilot · Auto"),
    ("표준 관리형", "EKS · GKE · AKS"),
    ("중간 배포판", "K3s · RKE2 · Talos"),
    ("순수 자체 운영", "kubeadm · Kubespray"),
]

COMPONENTS = [
    "1. 컨트롤 플레인 HA",
    "2. etcd 백업·암호화",
    "3. PKI 인증서 갱신",
    "4. 마이너 업그레이드",
    "5. API 플래그 제어",
    "6. 워커 OS 패치",
]

# (표시 값, 색 토큰, focal 여부) — 줄바꿈(\n)으로 멀티라인 셀 지원
# OK=공급자 전담, INFO=도구 자동화·공동, WARN=사용자 직접, BAD=공급자 잠금, ACC=focal(표준형 워커 패치 경계)
GRID = [
    [("공급자 전담", OK, False), ("공급자 전담", OK, False), ("내장 HA 구성", INFO, False), ("사용자 설계", WARN, False)],
    [("공급자 · KMS", OK, False), ("공급자 · KMS", OK, False), ("도구 보조", INFO, False), ("사용자 직접", WARN, False)],
    [("공급자 자동", OK, False), ("공급자 자동", OK, False), ("배포판 자동", INFO, False), ("사용자 1년 주기", WARN, False)],
    [("GKE Autopilot 자동\nAKS Automatic 자동\nEKS Auto 사용자 시작", INFO, False), ("공동 (트리거)", INFO, False), ("CLI · A-B", INFO, False), ("단계별 수동", WARN, False)],
    [("불가 (웹훅)", BAD, False), ("불가 (웹훅)", BAD, False), ("전체 제어", WARN, False), ("전체 제어", WARN, False)],
    [("공급자 자동", OK, False), ("EKS 사용자 (AMI)\nGKE·AKS 기본 자동\n(설정·검증은 사용자)", ACC, True), ("호스트 · A-B", INFO, False), ("사용자 직접", WARN, False)],
]

N_ROLES = len(ROLES)
N_COMP = len(COMPONENTS)
assert LEFT_PAD + COMP_COL_W + COMP_GAP + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_GAP + RIGHT_PAD == W

ROW_HEIGHTS = [ROW_H_MULTI if any("\n" in val for val, _, _ in row) else ROW_H for row in GRID]
ROW_YS = []
_cur_y = ROW_Y0
for _rh in ROW_HEIGHTS:
    ROW_YS.append(_cur_y)
    _cur_y += _rh + ROW_GAP

ROWS_BOTTOM = ROW_YS[-1] + ROW_HEIGHTS[-1]
LEGEND_Y = ROWS_BOTTOM + 20
H = LEGEND_Y + 48
assert H % 4 == 0

d = Canvas(
    W,
    H,
    "KUBERNETES · HOSTING RESPONSIBILITY MATRIX",
    "호스팅 모델 4종과 운영 책임 6축 분담 행렬",
    "완전 관리형, 표준 관리형, 중간 배포판(K3s·RKE2·Talos), 순수 자체 운영(kubeadm·Kubespray) 4개 모델에서 컨트롤 플레인 HA, etcd 백업·암호화, PKI 인증서 갱신, 마이너 업그레이드, API 플래그 제어, 워커 OS 패치의 소유 주체를 비교하는 행렬. 완전 관리형의 마이너 업그레이드(GKE Autopilot·AKS Automatic 자동, EKS Auto 제어면 사용자 시작)와 표준 관리형의 워커 OS 패치(EKS 사용자 AMI, GKE·AKS 기본 자동·설정 검증 사용자) 차이를 표시한다.",
    lead="왼쪽일수록 클라우드 공급자 전담 비중이 크고, 오른쪽일수록 제어권과 운영 책임이 함께 커집니다",
)

# ── 헤더 행 ─────────────────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 23, "운영 책임 항목", 13.5, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 42, "제어·유지 6축", 13, MUTED, KR, "middle")


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_GAP + j * (ROLE_COL_W + ROLE_GAP)


for j, (rname, rsub) in enumerate(ROLES):
    rx = role_x(j)
    cx = rx + ROLE_COL_W // 2
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, f"{INK}33", 1.0, r=6)
    fit(rname, 13.5, ROLE_COL_W - 12)
    fit(rsub, 12, ROLE_COL_W - 10)
    d.t(cx, HEADER_Y + 23, rname, 13.5, INK, KR, "middle", 600)
    d.t(cx, HEADER_Y + 42, rsub, 12, MUTED, MONO, "middle")

# ── 데이터 6행 ──────────────────────────────────────────────────────────────
for i, cname in enumerate(COMPONENTS):
    ry = ROW_YS[i]
    rh = ROW_HEIGHTS[i]
    d.box(LEFT_PAD, ry, COMP_COL_W, rh, PAPER2, RULE, 0.8, r=4)
    fit(cname, 13, COMP_COL_W - 20)
    d.t(LEFT_PAD + 12, ry + rh // 2 + 5, cname, 13, INK, KR, "start", 600)

    for j, (val, col, focal) in enumerate(GRID[i]):
        rx = role_x(j)
        cx = rx + ROLE_COL_W // 2
        if focal:
            d.tone(rx, ry, ROLE_COL_W, rh, col, r=4, op="1F", sw=1.5)
        else:
            d.tone(rx, ry, ROLE_COL_W, rh, col, r=4, op="14", sw=0.9)
        lines = val.split("\n")
        txt_col = col if (focal or col in (OK, BAD)) else INK
        if len(lines) == 1:
            fam = KR if any("가" <= ch <= "힣" for ch in val) else MONO
            sz = 13 if fam == KR else 12
            fit(val, sz, ROLE_COL_W - 12)
            d.t(cx, ry + rh // 2 + 5, val, sz, txt_col, fam, "middle", 600 if focal else 400)
        else:
            line_h = 18
            base_y = ry + (rh - (len(lines) - 1) * line_h) // 2 + 5
            for k, ln in enumerate(lines):
                fam = KR if any("가" <= ch <= "힣" for ch in ln) else MONO
                sz = 13 if fam == KR else 12
                fit(ln, sz, ROLE_COL_W - 12)
                d.t(cx, base_y + k * line_h, ln, sz, txt_col, fam, "middle", 600 if focal else 400)

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("공급자 전담", OK),
        ("도구 자동·공동", INFO),
        ("사용자 직접", WARN),
        ("공급자 잠금", BAD),
        ("핵심 경계 (표준형 워커 패치)", ACC),
    ],
)

out = ASSETS / "05-01.k8s-responsibility-matrix.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
