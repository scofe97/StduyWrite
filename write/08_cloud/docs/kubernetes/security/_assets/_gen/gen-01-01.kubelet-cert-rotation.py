#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""kubelet 인증서 로테이션 두 갈래 — 클라이언트 자동 CSR 승인(A1~A3) vs 서빙 수동 검토·승인 및 매 갱신 재승인(B1~B4).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 696
assert W % 4 == 0 and H % 4 == 0


class FlowDoc(D):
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


d = FlowDoc(
    W,
    H,
    "FLOWCHART · KUBELET CERTIFICATE ROTATION",
    "kubelet 클라이언트 자동 로테이션 vs 서빙 수동 승인",
    "kubelet 인증서 갱신에서 클라이언트 인증서(rotateCertificates)는 컨트롤러 매니저 내장 승인기가 CSR 을 자동 승인하지만, "
    "10250 포트 서빙 인증서(serverTLSBootstrap)는 Pending 대기 후 describe csr 검토와 수동 승인을 매 갱신마다 반복해야 함을 비교한다.",
    lead="클라이언트 CSR(인증서 서명 요청)은 자동 승인되지만, 서빙 CSR 은 매 갱신마다 검토·승인이 필요합니다",
)


def diamond(cx, cy, hw, hh, fill, stroke, sw=1.2):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


# 시작 타원 (rx=20, 상단 중앙)
d.box(204, 92, 512, 40, PAPER2, INFO, sw=1.2, r=20)
d.t(460, 117, "시작: kubelet 인증서 갱신 (kubeadm 목록 제외)", 13, INK, KR, "middle", 600)

# 좌·우 두 갈래 존 (우측 존은 재승인 순환 고리 여유 확보)
d.zone(16, 168, 388, 456, "클라이언트 인증서", 13, MUTED)
d.zone(436, 168, 468, 456, "서빙 인증서", 13, MUTED)

CXL = 210
CXR = 622

# 상단 직교 분기 화살표
d.line(460, 132, 460, 148, MUTED, 1.4)
d.arrow([(460, 148), (CXL, 148), (CXL, 196)], INFO, "info", 1.4)
d.arrow([(460, 148), (CXR, 148), (CXR, 196)], WARN, "warn", 1.4)

# ── 좌측 경로 (A1~A3): 클라이언트 자동 로테이션 ─────────────────────────────
d.box(44, 200, 332, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(CXL, 223, "A1  rotateCertificates: true", 12, INFO, MONO, "middle", 600)
d.t(CXL, 244, "유효기간 10%~30% 잔여 시 CSR 발행", 13, MUTED, KR)

d.arrow([(CXL, 256), (CXL, 292)], INFO, "info", 1.4)

diamond(CXL, 340, 144, 44, PAPER2, OK, sw=1.2)
d.t(CXL, 336, "A2 내장 승인기", 13, OK, KR, "middle", 600)
d.t(CXL, 356, "자동 승인·서명", 13, INK, KR)

d.arrow([(CXL, 384), (CXL, 440)], OK, "ok", 1.4)
d.t(CXL + 12, 416, "자동 승인", 13, OK, KR, "start", 600)

d.tone(44, 444, 332, 60, OK, r=20, op="14", sw=1.2)
d.t(CXL, 468, "A3  /var/lib/kubelet/pki/ 교체", 12, OK, MONO, "middle", 600)
d.t(CXL, 490, "무중단 자동 순환 완료", 13, MUTED, KR)

# ── 우측 경로 (B1~B4): 서빙 인증서 검토·수동 승인 + 매 갱신 재승인 고리 ────
d.box(456, 200, 332, 56, PAPER2, WARN, sw=1.1, r=6)
d.t(CXR, 223, "B1  serverTLSBootstrap: true", 12, WARN, MONO, "middle", 600)
d.t(CXR, 244, "10250 포트 kubelet-serving CSR", 13, MUTED, KR)

d.arrow([(CXR, 256), (CXR, 292)], WARN, "warn", 1.4)

# Focal 1곳 (ACC): 승인 대기 판단 마름모
diamond(CXR, 340, 144, 44, f"{ACC}14", ACC, sw=1.5)
d.t(CXR, 336, "B2 내장 승인기 미승인", 13, ACC, KR, "middle", 600)
d.t(CXR, 356, "CSR Pending 대기", 12, INK, MONO)

d.arrow([(CXR, 384), (CXR, 428)], ACC, "acc", 1.4)
d.t(CXR + 12, 410, "수동 개입", 13, ACC, KR, "start", 600)

# B3: 승인 전 검토 단계
d.box(456, 432, 332, 56, PAPER2, WARN, sw=1.1, r=6)
d.t(CXR, 455, "B3  kubectl describe csr", 12, WARN, MONO, "middle", 600)
d.t(CXR, 476, "요청자 · Usages · SAN 검토", 13, INK, KR)

d.arrow([(CXR, 488), (CXR, 528)], WARN, "warn", 1.4)
d.t(CXR + 12, 512, "일치 확인", 13, WARN, KR, "start", 600)

# B4: 승인 및 인증서 생성
d.tone(456, 532, 332, 60, WARN, r=20, op="14", sw=1.2)
d.t(CXR, 556, "B4  kubectl certificate approve", 12, WARN, MONO, "middle", 600)
d.t(CXR, 578, "kubelet-server-current.pem 생성", 12, MUTED, KR)

# 매 갱신 주기 재승인 순환 고리 (B4 -> B1, 우측 통로 x=816)
d.arrow([(788, 562), (816, 562), (816, 228), (792, 228)], WARN, "warn", 1.3, dash="4 3")
d.t(828, 384, "만료 임박", 13, WARN, KR, "start", 600)
d.t(828, 404, "매 갱신", 13, WARN, KR, "start", 600)
d.t(828, 424, "재승인", 13, WARN, KR, "start", 600)

LEG_Y = 648
assert LEG_Y + 48 == H
d.legend(
    LEG_Y,
    [
        ("클라이언트 CSR", INFO),
        ("자동 승인 완료", OK),
        ("수동 승인 대기(핵심)", ACC),
        ("검토·승인·재승인", WARN),
    ],
)

out = ASSETS / "01-01.kubelet-cert-rotation.svg"
d.save(str(out))
print("wrote", out)
