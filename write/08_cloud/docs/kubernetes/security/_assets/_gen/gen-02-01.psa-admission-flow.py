#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""PSA 어드미션 평가 갈림길 — Deployment 허용 후 Pod 생성 시 enforce: restricted 거부(A1~A3) vs baseline NS·등록 예외 갈래(B1~B3)."""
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


W, H = 920, 656
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "KUBERNETES · POD SECURITY ADMISSION FLOW",
    "PSA 어드미션 평가 갈림길과 Deployment 함정",
    "runAsNonRoot 가 빠진 Deployment 가 enforce: restricted 네임스페이스(A1~A3)에서는 Deployment 생성 시 경고만 받고 ReplicaSet 의 Pod 생성 단계에서 차단되며, baseline NS(B1~B3)와 exemptions 에 직접 등록한 NS(기본 예외 없음) 갈래에서는 통과하는 흐름을 비교한다.",
    lead="enforce 는 워크로드 리소스가 아닌 Pod 에만 걸립니다 — A(restricted NS)와 B(baseline NS·등록 예외 갈래)를 비교합니다",
)


def diamond(cx, cy, hw, hh, fill, stroke, sw=1.2):
    pts = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def inner_zone(x, y, w, h, label, align="start"):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    lx = x + 16 if align == "start" else x + w - 16
    d.t(lx, y + 24, label, 12, MUTED, KR, align, 600)


# Start oval (centered top)
d.box(160, 92, 600, 40, PAPER2, INFO, sw=1.2, r=20)
d.t(460, 116, "시작: kubectl apply · Deployment (runAsNonRoot 미지정)", 13, INK, KR, "middle", 600)

# Two trace zones with 84px center corridor (x=412..496, center=454)
inner_zone(16, 168, 396, 416, "A · restricted NS", align="start")
inner_zone(496, 168, 408, 416, "B · baseline · 등록 예외", align="end")

CXL = 212  # Left trace center (zone 16..412)
CXR = 636  # Right trace main trunk center (zone 496..904, boxes 508..764, bypass rail x=880)

# Top split orthogonal arrows from start oval into both traces
d.line(460, 132, 460, 148, MUTED, 1.4)
d.arrow([(460, 148), (CXL, 148), (CXL, 208)], MUTED, "ar", 1.4)
d.arrow([(460, 148), (CXR, 148), (CXR, 208)], MUTED, "ar", 1.4)
d.t(CXL + 12, 196, "A1", 12, INFO, MONO, "start", 700)
d.t(CXR + 12, 196, "B1", 12, INFO, MONO, "start", 700)

# Center first-divergence marker moved up to top exemptions/NS split (corridor x=412..496, center=454)
d.chip(454, 236, "첫 분기", INFO, 12, pad=8)

# ---- LEFT TRACE (A1~A3): enforce: restricted ----
# Step A1: exemptions
d.box(44, 212, 336, 48, PAPER2, RULE, sw=1.0, r=6)
d.t(CXL, 232, "A1. exemptions 미해당", 12, INK, KR, "middle", 600)
d.t(CXL, 252, "예외 목록에 없는 일반 앱 NS", 12, MUTED, KR)

d.arrow([(CXL, 260), (CXL, 296)], MUTED, "ar", 1.4)
d.t(CXL + 12, 282, "A2 Deployment 요청", 12, WARN, KR, "start", 600)

# Step A2: Deployment admission
d.tone(44, 300, 336, 52, WARN, r=6, op="12", sw=1.1)
d.t(CXL, 322, "A2. Deployment 생성 · WARN 허용", 12, WARN, KR, "middle", 600)
d.t(CXL, 342, "enforce 미적용 · 자동 경고 후 생성", 12, MUTED, KR)

d.arrow([(CXL, 352), (CXL, 388)], MUTED, "ar", 1.4)
d.t(CXL + 12, 374, "A3 ReplicaSet → Pod 생성", 12, MUTED, KR, "start")

# Step A3: Decision diamond (FOCAL ACC)
diamond(CXL, 432, 148, 40, f"{ACC}14", ACC, sw=1.4)
d.t(CXL, 428, "A3. enforce: restricted", 12, ACC, MONO, "middle", 600)
d.t(CXL, 446, "runAsNonRoot=true ?", 11, INK, MONO)

d.arrow([(CXL, 472), (CXL, 508)], BAD, "bad", 1.4)
d.t(CXL + 12, 494, "FAIL · 누락", 12, BAD, KR, "start", 600)

# End oval (BAD)
d.tone(44, 512, 336, 52, BAD, r=20, op="14", sw=1.2)
d.t(CXL, 534, "Pod 생성 거부 (Forbidden)", 12, BAD, KR, "middle", 600)
d.t(CXL, 553, "FailedCreate · UP-TO-DATE 0", 11, MUTED, MONO)

# ---- RIGHT TRACE (B1~B3): baseline NS + separate exemptions branch ----
# Step B1: exemptions check (x=508..764, w=256)
d.box(508, 212, 256, 48, PAPER2, INFO, sw=1.0, r=6)
d.t(CXR, 232, "B1. exemptions 조회", 12, INFO, KR, "middle", 600)
d.t(CXR, 252, "직접 등록한 NS만 (기본 없음)", 12, MUTED, KR)

# Bypass rail on right (x=880; 116px clear right of box edge x=764)
d.arrow([(764, 236), (880, 236), (880, 538), (768, 538)], OK, "ok", 1.4, dash="5 4")
d.t(774, 224, "등록 예외 NS", 12, OK, KR, "start", 600)
d.t(774, 256, "전 모드 SKIP", 12, MUTED, KR, "start")

# Main trunk down for non-exempt baseline NS
d.arrow([(CXR, 260), (CXR, 296)], MUTED, "ar", 1.4)
d.t(CXR + 12, 282, "예외 미해당 · baseline NS", 12, MUTED, KR, "start")

# Step B2: Deployment admission
d.tone(508, 300, 256, 52, OK, r=6, op="12", sw=1.0)
d.t(CXR, 322, "B2. Deployment 생성 · PASS", 12, OK, KR, "middle", 600)
d.t(CXR, 342, "baseline 위반 항목 없음", 12, MUTED, KR)

d.arrow([(CXR, 352), (CXR, 388)], MUTED, "ar", 1.4)
d.t(CXR + 12, 374, "B3 ReplicaSet → Pod 생성", 12, MUTED, KR, "start")

# Step B3: Decision diamond (baseline)
diamond(CXR, 432, 128, 40, PAPER2, OK, sw=1.2)
d.t(CXR, 428, "B3. enforce: baseline", 12, OK, MONO, "middle", 600)
d.t(CXR, 446, "runAsNonRoot 미검사", 12, MUTED, KR)

d.arrow([(CXR, 472), (CXR, 508)], OK, "ok", 1.4)
d.t(CXR + 12, 494, "PASS · 통과", 12, OK, KR, "start", 600)

# End oval (OK)
d.tone(508, 512, 256, 52, OK, r=20, op="14", sw=1.2)
d.t(CXR, 534, "Pod 생성 허용 · 스케줄링", 12, OK, KR, "middle", 600)
d.t(CXR, 553, "etcd 저장 완료", 12, MUTED, KR)

LEG_Y = 608
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("Pod 거부 분기(핵심)", ACC),
    ("입력·첫 분기", INFO),
    ("경고 후 허용", WARN),
    ("enforce 거부", BAD),
    ("통과·등록 예외", OK),
])

out = os.path.join(ASSETS, "02-01.psa-admission-flow.svg")
d.save(out)
print("wrote", out)
