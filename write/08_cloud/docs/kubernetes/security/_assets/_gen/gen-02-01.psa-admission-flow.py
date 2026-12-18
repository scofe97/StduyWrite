#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""PSA 어드미션 평가 갈림길 — Deployment 허용 후 Pod 생성 시 enforce: restricted 거부 vs 예외·baseline 통과."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 628
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES · POD SECURITY ADMISSION FLOW",
    "PSA 어드미션 평가 갈림길과 Deployment 함정",
    "runAsNonRoot 가 빠진 Deployment 가 enforce: restricted 네임스페이스에서는 Deployment 생성 시 경고만 받고 ReplicaSet 의 Pod 생성 단계에서 차단되며, exemptions 또는 baseline 에서는 통과하는 흐름을 비교한다.",
    lead="enforce 는 워크로드 리소스가 아닌 Pod 에만 걸립니다 — 같은 매니페스트의 두 경로를 비교합니다",
)

def diamond(cx, cy, hw, hh, fill, stroke, sw=1.2):
    pts = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

# Start oval (centered top)
d.box(200, 92, 520, 40, PAPER2, INFO, sw=1.2, r=20)
d.t(460, 116, "kubectl apply · Deployment (runAsNonRoot 미지정)", 13, INK, KR, "middle", 600)

# Two trace zones with 84px center corridor (x=412..496, center=454)
d.zone(16, 168, 396, 384, "restricted NS", 12, MUTED)
d.zone(496, 168, 408, 384, "예외·baseline NS", 12, MUTED)

CXL = 212  # Left trace center (zone 16..412)
CXR = 648  # Right trace main trunk center (zone 496..904)

# Top split orthogonal arrows from start oval into both traces
d.line(460, 132, 460, 148, MUTED, 1.4)
d.arrow([(460, 148), (CXL, 148), (CXL, 192)], MUTED, "ar", 1.4)
d.arrow([(460, 148), (CXR, 148), (CXR, 192)], MUTED, "ar", 1.4)

# ---- LEFT TRACE: enforce: restricted ----
# Step 1: exemptions
d.box(44, 196, 336, 48, PAPER2, RULE, sw=1.0, r=6)
d.t(CXL, 216, "1. exemptions 확인 · 미해당", 12, INK, KR, "middle", 600)
d.t(CXL, 236, "예외 목록에 없는 일반 앱 NS", 12, MUTED, KR)

d.arrow([(CXL, 244), (CXL, 272)], MUTED, "ar", 1.4)

# Step 2: Deployment admission
d.tone(44, 276, 336, 52, WARN, r=6, op="12", sw=1.1)
d.t(CXL, 298, "2. Deployment 생성 · WARN 허용", 12, WARN, KR, "middle", 600)
d.t(CXL, 318, "enforce 미적용 · 자동 경고 후 생성", 12, MUTED, KR)

d.arrow([(CXL, 328), (CXL, 356)], MUTED, "ar", 1.4)
d.t(CXL + 12, 346, "ReplicaSet → Pod 생성", 12, MUTED, KR, "start")

# Step 3: Decision diamond (FOCAL ACC)
diamond(CXL, 400, 148, 40, f"{ACC}14", ACC, sw=1.4)
d.t(CXL, 396, "3. enforce: restricted", 12, ACC, MONO, "middle", 600)
d.t(CXL, 414, "runAsNonRoot=true ?", 11, INK, MONO)

d.arrow([(CXL, 440), (CXL, 476)], BAD, "bad", 1.4)
d.t(CXL + 12, 462, "FAIL · 누락", 12, BAD, KR, "start", 600)

# End oval (BAD)
d.tone(44, 480, 336, 52, BAD, r=20, op="14", sw=1.2)
d.t(CXL, 502, "Pod 생성 거부 (Forbidden)", 12, BAD, KR, "middle", 600)
d.t(CXL, 521, "FailedCreate · UP-TO-DATE 0", 11, MUTED, MONO)

# ---- RIGHT TRACE: exemptions or baseline ----
# Step 1: exemptions check (x=512..784, w=272)
d.box(512, 196, 272, 48, PAPER2, INFO, sw=1.0, r=6)
d.t(CXR, 216, "1. exemptions 확인", 12, INFO, KR, "middle", 600)
d.t(CXR, 236, "kube-system 또는 baseline", 12, MUTED, KR)

# Bypass rail on right (x=880; 96px clear right of box edge x=784)
d.arrow([(784, 224), (880, 224), (880, 506), (788, 506)], OK, "ok", 1.4, dash="5 4")
d.t(800, 212, "면제 · SKIP", 12, OK, KR, "start", 600)

# Main trunk down for baseline NS
d.arrow([(CXR, 244), (CXR, 272)], MUTED, "ar", 1.4)
d.t(CXR + 12, 262, "baseline NS", 11, MUTED, MONO, "start")

# Step 2: Deployment admission
d.tone(512, 276, 272, 52, OK, r=6, op="12", sw=1.0)
d.t(CXR, 298, "2. Deployment 생성 · PASS", 12, OK, KR, "middle", 600)
d.t(CXR, 318, "baseline 위반 항목 없음", 12, MUTED, KR)

d.arrow([(CXR, 328), (CXR, 356)], MUTED, "ar", 1.4)
d.t(CXR + 12, 346, "ReplicaSet → Pod 생성", 12, MUTED, KR, "start")

# Step 3: Decision diamond (baseline)
diamond(CXR, 400, 136, 40, PAPER2, OK, sw=1.2)
d.t(CXR, 396, "3. enforce: baseline", 12, OK, MONO, "middle", 600)
d.t(CXR, 414, "runAsNonRoot 미검사", 12, MUTED, KR)

d.arrow([(CXR, 440), (CXR, 476)], OK, "ok", 1.4)
d.t(CXR + 12, 462, "PASS · 통과", 12, OK, KR, "start", 600)

# End oval (OK)
d.tone(512, 480, 272, 52, OK, r=20, op="14", sw=1.2)
d.t(CXR, 502, "Pod 생성 허용 · 스케줄링", 12, OK, KR, "middle", 600)
d.t(CXR, 521, "etcd 저장 완료", 12, MUTED, KR)

# Center first-divergence marker between step 3 diamonds (corridor x=412..496, center=454)
d.chip(454, 400, "첫 분기", ACC, 12, pad=8)

LEG_Y = 580
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("첫 분기(핵심)", ACC),
    ("입력·조회", INFO),
    ("경고 후 허용", WARN),
    ("enforce 거부", BAD),
    ("통과·면제", OK),
])

out = os.path.join(ASSETS, "02-01.psa-admission-flow.svg")
d.save(out)
print("wrote", out)
