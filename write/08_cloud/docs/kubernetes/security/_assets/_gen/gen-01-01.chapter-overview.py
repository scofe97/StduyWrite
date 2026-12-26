#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""컨트롤 플레인 TLS·API 접근 보안 4계층 지도 — PKI(§1) → kubeconfig(§2) → 만료·로테이션(§3) → 외부 재등록(§4).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 540
assert W % 4 == 0 and H % 4 == 0


class LayerDoc(D):
    """폭 920 기준 한글 13px(1.41%) 이상을 유지하도록 lead 와 legend 를 오버라이드한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 44 + tw


d = LayerDoc(
    W,
    H,
    "LAYERS · KUBERNETES PKI & API SECURITY",
    "컨트롤 플레인 TLS·API 보안 4계층 지도",
    "PKI 신뢰 경계(§1), kubeconfig 신뢰 경계(§2), 인증서 점검·갱신·kubelet 로테이션(§3), "
    "외부 소비자·Argo CD 재등록(§4)의 네 계층과 층별로 남는 문제를 보여 준다.",
    lead="각 층에서 남는 문제를 다음 층이 메우며 PKI(§1)에서 외부 재등록(§4)까지 빈틈을 좁힙니다",
)

# 열 제목 행 (왼쪽 계층 내용 vs 오른쪽 남는 문제)
LX, LW, LH = 92, 796, 64
Y0, STRIDE = 124, 92
d.t(LX + 100, 106, "보안 계층 · 다루는 내용", 13, MUTED, KR, "start", 600)
d.t(LX + LW - 16, 106, "이 층에서 남는 문제", 13, WARN, KR, "end", 600)
d.line(LX, 114, LX + LW, 114, RULE, 0.8)

# 좌측 방향 축 (transform 회전 금지)
AX = 44
d.t(AX, 136, "신뢰", 13, MUTED, KR, "middle", 600)
d.arrow([(AX, 144), (AX, 440)], MUTED, "ar", 1.4)
d.t(AX, 460, "운영", 13, MUTED, KR, "middle", 600)

# 4개 균일 계층 (h=64, gap=28, stride=92, 모두 4의 배수)
layers = [
    (
        "L1 · §1",
        "PKI 신뢰 경계",
        "ca.crt · etcd/ca.crt · apiserver.crt · SAN",
        "접속 설정 분리 필요",
        INFO,
        False,
    ),
    (
        "L2 · §2",
        "kubeconfig 신뢰 경계",
        "cluster CA · user cert · context · exec 위험",
        "인증서 1년 만료",
        INFO,
        False,
    ),
    (
        "L3 · §3",
        "만료 점검·갱신·로테이션",
        "certs renew · 정적 파드 재시작 · kubelet CSR",
        "외부 사본 미교체",
        ACC,
        True,
    ),
    (
        "L4 · §4",
        "외부 소비자·Argo CD 재등록",
        "admin.conf 사본 · --upsert · cluster Secret",
        "ServiceAccount 토큰 별도",
        OK,
        False,
    ),
]

# 층간 전달 화살표 (중복 라벨 제거, z-order: 박스 뒤)
CX = LX + LW // 2  # 490
for i in range(len(layers) - 1):
    y1 = Y0 + i * STRIDE + LH
    y2 = Y0 + (i + 1) * STRIDE
    d.arrow([(CX, y1), (CX, y2 - 2)], WARN, "warn", 1.3)

# 층 카드 그리기
for i, (tag, name, vals, badge, col, focal) in enumerate(layers):
    y = Y0 + i * STRIDE
    if focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(LX, y, LW, LH, PAPER2, col, sw=1.0, r=6)

    # 좌측 인덱스 태그
    d.o.append(
        f'<rect x="{LX + 12}" y="{y + 20}" width="72" height="24" rx="4" '
        f'fill="{col}22" stroke="{col}" stroke-width="0.9"/>'
    )
    d.t(LX + 48, y + 36, tag, 11, col, MONO, "middle", 700)

    # 계층명 + 실제 설정값
    d.t(LX + 100, y + 26, name, 14, ACC if focal else INK, KR, "start", 600)
    has_kr = any("가" <= c <= "힣" for c in vals)
    d.t(
        LX + 100,
        y + 49,
        vals,
        13 if has_kr else 12,
        INK if focal else MUTED,
        KR if has_kr else MONO,
        "start",
    )

    # 우측 "이 층에서 남는 문제" 배지
    d.t(LX + LW - 16, y + 37, badge, 13, WARN, KR, "end", 600)

LEG_Y = Y0 + (len(layers) - 1) * STRIDE + LH + 28  # 492
assert LEG_Y + 48 == H
d.legend(
    LEG_Y,
    [
        ("신뢰·경계 층", INFO),
        ("갱신·로테이션(핵심)", ACC),
        ("외부 재등록", OK),
        ("남는 문제", WARN),
    ],
)

out = ASSETS / "01-01.chapter-overview.svg"
d.save(str(out))
print("wrote", out)
