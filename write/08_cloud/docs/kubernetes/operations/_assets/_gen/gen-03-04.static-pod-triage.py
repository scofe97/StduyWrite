#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — kube-controller-manager·kube-scheduler static pod 장애 시 API 서버 응답·서빙 인증서(03-05·TLS 01-01 §3), 노드 kubelet·CRI 활성 여부, crictl ps -a 컨테이너 존재 여부(YAML 문법 파싱 오류 대 이미지 pull 실패), Running·Lease 정지(루프백 헬스·로그 점검), kubeadm certs check-expiration 만료일 판정 대 플래그·.bak 설정 오류 순으로 원인을 가르고 외부 백업·복구 뒤 crictl Running 과 Lease renewTime 갱신으로 검증하는 진단·복구 분기.
"""static pod 컨트롤 플레인 장애 진단과 복구 분기 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 984
H = 920
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "KUBERNETES · STATIC POD · DIAGNOSIS & RECOVERY",
    "static pod 컨트롤 플레인 장애 진단과 복구 분기",
    "신규 파드 Pending이나 Deployment·EndpointSlice 조정 중단이 발생했을 때 kubectl API 응답과 서빙 인증서(무응답 시 03-05, 서빙 x509 시 TLS 01-01 §3 분기), 노드 kubelet·CRI 데몬 활성 여부, crictl ps -a 컨테이너 존재 여부(없으면 kubelet 로그·mirror pod로 YAML 파싱 오류와 이미지 pull 실패를 구분), Running·Lease 정지 시 루프백 헬스·crictl logs 점검, kubeadm certs check-expiration 만료일 판정(apiserver 로그 x509) 대 플래그·manifests 안 .bak 잔재 수정 순으로 원인을 가르고 외부 백업(/etc/kubernetes/backup) 후 복구 및 Lease renewTime 갱신으로 정상화를 검증한다.",
    lead=None,
)
d.t(12, 74, "API 응답 → kubelet·CRI → 컨테이너 상태 → 만료일·설정 순으로 좁혀 안전 복구합니다", 13, MUTED, KR, "start")


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def oval(x, y, w, h, line1, line2, c, op="14", sw=1.4):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if line2:
        f1 = KR if has_kr(line1) else MONO
        f2 = KR if has_kr(line2) else MONO
        s1 = 13 if f1 == KR else 12
        s2 = 13 if f2 == KR else (11 if len(line2) >= 20 else 12)
        d.t(x + w / 2, y + 23, line1, s1, INK, f1, "middle", 600)
        d.t(x + w / 2, y + 43, line2, s2, c, f2, "middle", 600)
    else:
        f1 = KR if has_kr(line1) else MONO
        d.t(x + w / 2, y + h / 2 + 5, line1, 13 if f1 == KR else 12, INK, f1, "middle", 600)


def action(x, y, w, h, line1, line2, c, op="14", sw=1.3):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
        f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
    )
    f1 = KR if has_kr(line1) else MONO
    f2 = KR if has_kr(line2) else MONO
    s1 = 13 if f1 == KR else 12
    s2 = 13 if f2 == KR else (11 if len(line2) >= 20 else 12)
    d.t(x + w / 2, y + 23, line1, s1, INK, f1, "middle", 600)
    d.t(x + w / 2, y + 43, line2, s2, c, f2, "middle", 600)


def diamond(cx, cy, rx, ry, txt, line2=None, c=MUTED):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    if line2:
        f1 = KR if has_kr(txt) else MONO
        f2 = KR if has_kr(line2) else MONO
        d.t(cx, cy - 3, txt, 13 if f1 == KR else 12, INK, f1, "middle", 600)
        d.t(cx, cy + 15, line2, 13 if f2 == KR else 11, MUTED, f2, "middle", 600)
    else:
        f = KR if has_kr(txt) else MONO
        d.t(cx, cy + 5, txt, 13 if f == KR else 12, INK, f, "middle", 600)


def alabel(x, y, txt, c=MUTED, anchor="middle"):
    sz = 13 if has_kr(txt) else 12
    f = KR if has_kr(txt) else MONO
    d.t(x, y, txt, sz, c, f, anchor, 600)


def legend13(y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 92
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
        x += 34 + int(text_w(lab, 13))


# 좌표 (4의 배수, 100% 직각 화살표, 교차 0건)
CX = 160       # 주 진단 결정 축
MC = 480       # 중간 분기·점검 축
AX = 692       # 우측 복구 조치 열
AW = 212
AH = 56
MRX = 944      # 우측 수직 OK 합류 레일

# 시작 타원
SW, SH = 248, 40
SX, SY = CX - SW // 2, 92  # 36..284, y=92..132

# 주 결정 다이아몬드 5개 + 하위 결정 1개
D1Y, D1RX, D1RY = 188, 112, 28
D2Y, D2RX, D2RY = 276, 112, 28
D3Y, D3RX, D3RY = 364, 112, 28
D3BY, D3BRX, D3BRY = 364, 104, 32
A3BY = 416     # A3b 상단 y (cy=444)
D4Y, D4RX, D4RY = 532, 116, 28
A4X, A4Y, A4W = 376, 504, 208  # cx=480, cy=532
M4Y = 592      # A4 -> 주 축 합류 y
D5Y, D5RX, D5RY = 660, 120, 36
A6Y = 716      # A6 상단 y (cy=744)

# 종료 타원
END_X, END_Y, END_W, END_H = 248, 804, 480, 40
END_CY = END_Y + END_H // 2  # 824

# 1. 화살표·연결선 (노드보다 먼저 그림 — z-order 규칙)
# 시작 -> D1
d.arrow([(CX, SY + SH), (CX, D1Y - D1RY - 2)], ACC, "acc", 1.5)

# D1 우 -> E1 (API·서빙 TLS 외부 분기)
d.arrow([(CX + D1RX, D1Y), (AX - 2, D1Y)], INFO, "info", 1.5)

# D1 하 -> D2
d.arrow([(CX, D1Y + D1RY), (CX, D2Y - D2RY - 2)], MUTED, "ar", 1.5)

# D2 우 -> A2 (데몬·런타임 기동)
d.arrow([(CX + D2RX, D2Y), (AX - 2, D2Y)], BAD, "bad", 1.5)

# D2 하 -> D3
d.arrow([(CX, D2Y + D2RY), (CX, D3Y - D3RY - 2)], MUTED, "ar", 1.5)

# D3 우 -> D3b (컨테이너 없음: 파싱 오류 대 pull 실패)
d.arrow([(CX + D3RX, D3Y), (MC - D3BRX - 2, D3Y)], BAD, "bad", 1.5)

# D3b 우 -> A3a (YAML 문법 수정)
d.arrow([(MC + D3BRX, D3BY), (AX - 2, D3BY)], BAD, "bad", 1.5)

# D3b 하 -> A3b (이미지 pull 수정)
d.arrow([(MC, D3BY + D3BRY), (MC, A3BY + AH // 2), (AX - 2, A3BY + AH // 2)], BAD, "bad", 1.5)

# D3 하 -> D4
d.arrow([(CX, D3Y + D3RY), (CX, D4Y - D4RY - 2)], MUTED, "ar", 1.5)

# D4 우 -> A4 (Running·Lease 정지 시 헬스·로그 점검)
d.arrow([(CX + D4RX, D4Y), (A4X - 2, D4Y)], WARN, "warn", 1.5)

# A4 하 -> 주 축 합류점 (원인 판별 후 D5 분기)
d.arrow([(MC, A4Y + AH), (MC, M4Y), (CX + 6, M4Y)], MUTED, "ar", 1.4)

# D4 하 -> D5
d.arrow([(CX, D4Y + D4RY), (CX, D5Y - D5RY - 2)], MUTED, "ar", 1.5)

# D5 우 -> A5 (인증서 갱신·이동)
d.arrow([(CX + D5RX, D5Y), (AX - 2, D5Y)], WARN, "warn", 1.5)

# D5 하 -> A6 (플래그·.bak 수정)
d.arrow([(CX, D5Y + D5RY), (CX, A6Y + AH // 2), (AX - 2, A6Y + AH // 2)], WARN, "warn", 1.5)

# A2, A3a, A3b, A5, A6 -> 우측 합류 레일 -> 복구 검증 종료 타원
merge_ys = (D2Y, D3Y, A3BY + AH // 2, D5Y, A6Y + AH // 2)
for my in merge_ys:
    d.line(AX + AW, my, MRX, my, OK, 1.3)
d.line(MRX, merge_ys[0], MRX, END_CY, OK, 1.3)
d.arrow([(MRX, END_CY), (END_X + END_W + 2, END_CY)], OK, "ok", 1.5)

# 2. 도형
oval(SX, SY, SW, SH, "시작: Pending·조정 중단", None, ACC, "16", 1.5)

diamond(CX, D1Y, D1RX, D1RY, "kubectl API 응답?")
diamond(CX, D2Y, D2RX, D2RY, "kubelet·CRI 활성?")
diamond(CX, D3Y, D3RX, D3RY, "crictl ps -a 존재?")
diamond(MC, D3BY, D3BRX, D3BRY, "kubelet 파싱 오류?")
diamond(CX, D4Y, D4RX, D4RY, "Running·Lease 정지?")
diamond(CX, D5Y, D5RX, D5RY, "인증서 만료?", "check-expiration")

oval(AX, D1Y - AH // 2, AW, AH, "1 API·서빙 TLS 분기", "03-05 · TLS 01-01 §3", INFO)
action(AX, D2Y - AH // 2, AW, AH, "2 데몬·런타임 기동", "systemctl · journalctl", BAD)
action(AX, D3Y - AH // 2, AW, AH, "3a YAML 문법 수정", "외부 백업 · 20s 대기", BAD)
action(AX, A3BY, AW, AH, "3b 이미지 pull 수정", "kubelet·mirror 확인", BAD)
action(A4X, A4Y, A4W, AH, "4 로컬 헬스·로그 점검", "10257·10259 · logs", WARN)
action(AX, D5Y - AH // 2, AW, AH, "5 인증서 갱신·이동", "certs renew · 20s 원복", WARN)
action(AX, A6Y, AW, AH, "6 플래그·.bak 수정", "외부 백업 · 저장", WARN)

# 합류 점 (merge dot r=4)
d.o.append(f'<circle cx="{CX}" cy="{M4Y}" r="4" fill="{MUTED}"/>')
for my in merge_ys[1:]:
    d.o.append(f'<circle cx="{MRX}" cy="{my}" r="4" fill="{OK}"/>')

oval(END_X, END_Y, END_W, END_H, "복구 검증: crictl Running · Lease renewTime 갱신", None, OK, "16", 1.5)

# 3. 분기 라벨 (선에서 충분히 띄우고 viewBox 안쪽 여백 확보)
alabel(480, D1Y - 12, "1 아니오 · 무응답·x509", INFO, "middle")
alabel(CX + 14, 236, "예 · pods·leases", MUTED, "start")
alabel(480, D2Y - 12, "2 아니오 · inactive", BAD, "middle")
alabel(CX + 14, 324, "예 · 소켓 정상", MUTED, "start")
alabel(324, D3Y - 12, "3 아니오 · 없음", BAD, "middle")
alabel(638, D3Y - 12, "3a 예 · 문법", BAD, "middle")
alabel(586, A3BY + AH // 2 - 12, "3b 아니오 · pull 실패", BAD, "middle")
alabel(CX + 14, 452, "예 · 컨테이너 존재", MUTED, "start")
alabel(326, D4Y - 12, "4 예 · 정지", WARN, "middle")
alabel(326, M4Y - 12, "원인 판별 뒤 분기", MUTED, "middle")
alabel(CX - 14, 580, "아니오 · Exited", MUTED, "end")
alabel(486, D5Y - 12, "5 예 · 만료일 경과", WARN, "middle")
alabel(426, A6Y + AH // 2 - 12, "6 아니오 · 설정·.bak", WARN, "middle")

# 4. 범례 (y=876, 하단 여유 920 - (876 + 22) = 22px >= 16px)
legend13(
    876,
    [
        ("증상 진입", ACC),
        ("API·TLS 분기", INFO),
        ("데몬·컨테이너 부재", BAD),
        ("헬스·인증서·설정", WARN),
        ("복구 검증", OK),
    ],
)

out = ASSETS / "03-04.static-pod-triage.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
