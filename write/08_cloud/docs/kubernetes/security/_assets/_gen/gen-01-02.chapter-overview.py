#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process
"""ServiceAccount·워크로드 신원·RBAC 5단계 전체 지도 (Stage framework with semantic slots).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 972, 464
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


def text_w(s, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in str(s))


def fit(s, size, limit):
    w = text_w(s, size)
    assert w <= limit, f"overflow: {s!r} ({w:.1f} > {limit})"


class LegibleD(D):
    """공용 dd.py 를 건드리지 않고 lead·legend 한글을 13px 로 올려 1.3% 비율을 확보한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 22 + int(text_w(lab, 13)) + 28


d = LegibleD(
    W,
    H,
    "PROCESS · K8S WORKLOAD IDENTITY & RBAC",
    "ServiceAccount(SA) 신원 부여에서 RBAC·하드닝까지 5단계 지도",
    "1절 파드 신원 부여, 2절 Bound Projected 토큰 투사, 3절 API 및 외부 신원 검증(IRSA·Pod Identity·GKE), "
    "4절 RBAC 최소 권한 판정, 5절 자동 마운트 차단과 단기 토큰 하드닝의 학습 순서를 입력·처리·산출 슬롯으로 정리한다.",
    lead="다섯 절의 학습 순서를 입력 · 처리 · 산출 슬롯으로 정리합니다 (3→4·4→5 점선은 읽기 순서)",
)

# 결정론적 격자 좌표 (모두 4의 배수)
LX, LW, LGAP = 12, 72, 12
X0 = LX + LW + LGAP  # 96
CW, GAP = 156, 20
HY, HH = 104, 56
SLOT_Y0, SLOT_H, SLOT_STRIDE = 180, 64, 76

SLOTS = ["핵심 입력", "처리·통제", "산출·결과"]

STAGES = [
    (
        "01", "신원 부여", "§1", INFO, False,
        [
            ("serviceAccountName", "미지정 시 default"),
            ("어드미션 · SA 주입", "imagePullSecrets"),
            ("NS 단위 SA 계정", "app:api 신원"),
        ],
    ),
    (
        "02", "토큰 투사", "§2", ACC, True,
        [
            ("TokenRequest API", "대상 aud · 3600s"),
            ("kubelet 투사", "80%·24h 중 먼저"),
            ("projected 토큰", "API 검증 기준 폐기"),
        ],
    ),
    (
        "03", "신원 검증", "§3", INFO, False,
        [
            ("Bearer JWT", "대상(aud) · 서명"),
            ("TokenReview · JWKS", "IRSA · Pod ID · GKE"),
            ("API 인증 · 임시 자격", "클라우드 키 교환"),
        ],
    ),
    (
        "04", "권한 판정", "§4", WARN, False,
        [
            ("Subject + Verb", "Role · ClusterRole"),
            ("Binding 범위 조합", "위험 권한 감사"),
            ("200 허용 · 403 거부", "can-i 사전 검증"),
        ],
    ),
    (
        "05", "운영 하드닝", "§5", OK, False,
        [
            ("automount: false", "--duration 15m"),
            ("Pod 설정 우선", "--bound-object"),
            ("토큰 볼륨 미생성", "객체 삭제(API 폐기)"),
        ],
    ),
]

assert X0 + len(STAGES) * CW + (len(STAGES) - 1) * GAP + 16 == W

# 1) Connectors first (z-order: 1~3절은 실선 토큰 흐름, 3→4·4→5는 점선 읽기 순서)
ym_head = HY + HH // 2
for j in range(len(STAGES) - 1):
    x1 = X0 + j * (CW + GAP) + CW
    x2 = X0 + (j + 1) * (CW + GAP)
    is_focal_edge = STAGES[j][4] or STAGES[j + 1][4]
    col = ACC if is_focal_edge else MUTED
    mk = "acc" if is_focal_edge else "ar"
    dash = "4 3" if j >= 2 else None
    d.arrow([(x1 + 2, ym_head), (x2 - 2, ym_head)], col, mk, 1.4, dash=dash)

# 2) Left semantic-slot labels
for r, sname in enumerate(SLOTS):
    ry = SLOT_Y0 + r * SLOT_STRIDE
    d.box(LX, ry, LW, SLOT_H, PAPER2, RULE, sw=0.8, r=6)
    fit(sname, 13, LW - 8)
    d.t(LX + LW // 2, ry + 36, sname, 13, MUTED, KR, "middle", 600)

# 3) Stage headers + slot cells
for j, (num, title, sec, col, is_focal, cells) in enumerate(STAGES):
    x = X0 + j * (CW + GAP)
    cx = x + CW // 2
    if is_focal:
        d.tone(x, HY, CW, HH, ACC, r=6, op="18", sw=1.4)
    else:
        d.tone(x, HY, CW, HH, col, r=6, op="12", sw=1.1)

    # Number pill + section label
    d.o.append(
        f'<rect x="{x + 8}" y="{HY + 8}" width="24" height="18" rx="4" '
        f'fill="{col}24" stroke="{col}" stroke-width="0.9"/>'
    )
    d.t(x + 20, HY + 20, num, 11, col, MONO, "middle", 700)
    d.t(x + CW - 10, HY + 20, sec, 11, MUTED, MONO, "end", 600)
    fit(title, 13, CW - 16)
    d.t(cx, HY + 44, title, 13, ACC if is_focal else INK, KR, "middle", 600)

    # 3 semantic slots per stage
    for r, (l1, l2) in enumerate(cells):
        ry = SLOT_Y0 + r * SLOT_STRIDE
        if is_focal:
            d.tone(x, ry, CW, SLOT_H, ACC, r=6, op="10", sw=1.1)
        else:
            d.box(x, ry, CW, SLOT_H, PAPER2, RULE, sw=0.9, r=6)

        sz1 = 13 if has_kr(l1) else 11
        sz2 = 13 if has_kr(l2) else 11
        fit(l1, sz1, CW - 12)
        fit(l2, sz2, CW - 12)
        d.t(cx, ry + 26, l1, sz1, ACC if is_focal else INK, KR if has_kr(l1) else MONO, "middle", 600)
        d.t(cx, ry + 48, l2, sz2, MUTED, KR if has_kr(l2) else MONO, "middle", 400)

LEG_Y = SLOT_Y0 + len(SLOTS) * SLOT_STRIDE + 8  # 416
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("신원·검증 흐름", INFO),
        ("핵심 투사 토큰", ACC),
        ("RBAC 인가·감사", WARN),
        ("하드닝 통제", OK),
    ],
)

out = ASSETS / "01-02.chapter-overview.svg"
d.save(str(out))
print("wrote", out)
