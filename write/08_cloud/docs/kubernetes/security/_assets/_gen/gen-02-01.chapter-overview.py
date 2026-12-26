#!/usr/bin/env python3
# 타입 스펙: type-layers
"""파드 보안 4계층 지도 — 선언(§1) → 기준(§2) → 강제(§3·§4) → 정책 보완(§5)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 무수정으로 lead·legend 한글 12px(폭 920 기준 1.30%)을 보장한다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y+12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 40 + round(w_est)


W, H = 920, 536
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "KUBERNETES · POD SECURITY CONTROL LAYERS",
    "파드 보안 통제 4계층 지도",
    "securityContext 선언, Pod Security Standards 기준(집행 없음), Pod Security Admission 강제, VAP·Kyverno·Gatekeeper 정책 보완의 네 층과 앞 층 빈틈을 보여 준다.",
    lead="선언(§1) → 기준(§2) → 어드미션 강제(§3·§4) → 정책 보완(§5)으로 앞 층이 못 막는 빈틈을 메웁니다",
)

# Left margin direction indicator (short 104px arrow so inter-layer 32px arrows stay >= 1/4)
AX = 44
d.t(AX, 212, "빈틈", 12, MUTED, KR, "middle", 600)
d.arrow([(AX, 224), (AX, 328)], MUTED, "ar", 1.4)
d.t(AX, 348, "보완", 12, MUTED, KR, "middle", 600)

# Layer stack geometry (4 uniform bands, h=64, gap=36, stride=100)
LX = 92
LW = 780
LH = 64
Y0 = 96
STRIDE = 100

layers = [
    ("L1 · §1", "securityContext 선언", "runAsNonRoot: true · capabilities.drop: [ALL] · spec.hostUsers: false", "누락 시 우회", INFO, False, "누락·위험 필드 잔존"),
    ("L2 · §2", "Pod Security Standards (기준 · 집행 없음)", "Privileged · Baseline · Restricted (3단계 누적 기준표)", "기준만 정의", INFO, False, "자체 차단 기능 없음"),
    ("L3 · §3·4", "Pod Security Admission", "enforce: restricted · warn · audit · exemptions", "변이·이미지 불가", ACC, True, "비-Pod·변이 빈틈"),
    ("L4 · §5", "VAP(내장 검증) · Kyverno · Gatekeeper", "CEL 수식 검증 · 자동 변이 · 서명 검증 · OpenShift SCC", "남는 위험: 커널 취약점", OK, False, None),
]

# Residual-risk connectors between layers (32px vertical arrows)
CX = LX + LW // 2  # 482
for i in range(len(layers) - 1):
    y1 = Y0 + i * STRIDE + LH
    y2 = Y0 + (i + 1) * STRIDE
    d.arrow([(CX, y1 + 2), (CX, y2 - 2)], WARN, "warn", 1.3)
    gap_note = layers[i][6]
    if gap_note:
        d.t(CX + 12, (y1 + y2) // 2 + 4, gap_note, 12, WARN, KR, "start")

# Draw layers
for i, (tag, name, vals, gap, col, focal, _) in enumerate(layers):
    y = Y0 + i * STRIDE
    if focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(LX, y, LW, LH, PAPER2, col, sw=1.0, r=6)

    # Index tag pill on left
    d.o.append(f'<rect x="{LX+12}" y="{y+20}" width="72" height="24" rx="4" fill="{col}22" stroke="{col}" stroke-width="0.9"/>')
    d.t(LX + 48, y + 36, tag, 11, col, MONO, "middle", 700)

    # Layer title + concrete values
    d.t(LX + 100, y + 26, name, 14, ACC if focal else INK, KR, "start", 600)
    val_ascii = not any("가" <= c <= "힣" for c in vals)
    d.t(LX + 100, y + 48, vals, 11 if val_ascii else 12, INK if focal else MUTED, MONO if val_ascii else KR, "start")

    # Right limitation badge
    d.t(LX + LW - 16, y + 36, gap, 12, WARN, KR, "end", 600)

LEG_Y = Y0 + (len(layers) - 1) * STRIDE + LH + 28  # 488
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("핵심 강제 층(PSA)", ACC),
    ("선언·기준 층", INFO),
    ("확장 정책 보완", OK),
    ("앞 층 빈틈", WARN),
])

out = os.path.join(ASSETS, "02-01.chapter-overview.svg")
d.save(out)
print("wrote", out)
