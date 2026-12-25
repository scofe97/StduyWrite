#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 온프레미스·폐쇄망 필수 여부, API 플래그·etcd 직접 제어 필요 여부, 워커 노드·특권 제어 여부, 전담 플랫폼·SRE 인력 보유 및 OS 불변성 요구에 따라 완전 관리형, 표준 관리형, K3s·RKE2, Talos Linux, kubeadm·Kubespray 5개 호스팅 모델로 분기하는 의사결정 흐름도.
"""쿠버네티스 호스팅 모델 의사결정 흐름도.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 984
H = 744
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "KUBERNETES · HOSTING DECISION FLOW",
    "조건 분기별 K8s 호스팅 모델 선택 흐름",
    "온프레미스·폐쇄망 필수 여부, API 플래그·etcd 직접 제어 필요 여부, 노드 OS·특권 제어 여부, 전담 SRE 인력 보유, SSH 없는 불변 OS 요구 순서로 질문해 완전 관리형, 표준 관리형, K3s·RKE2, Talos Linux, kubeadm·Kubespray 중 하나를 고르는 의사결정 흐름도.",
    lead=None,
)
d.t(12, 74, "망·규제 제약 → 제어면 플래그 요구 → 노드 특권·SRE 인력·OS 불변성 순으로 호스팅 모델을 좁힙니다", 13, MUTED, KR, "start")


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
        s2 = 13 if f2 == KR else (11.5 if len(line2) >= 18 else 12)
        d.t(x + w / 2, y + 25, line1, s1, INK, f1, "middle", 600)
        d.t(x + w / 2, y + 45, line2, s2, c, f2, "middle", 600)
    else:
        f1 = KR if has_kr(line1) else MONO
        d.t(x + w / 2, y + h / 2 + 5, line1, 13 if f1 == KR else 12, INK, f1, "middle", 600)


def diamond(cx, cy, rx, ry, txt, c=MUTED):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    f = KR if has_kr(txt) else MONO
    d.t(cx, cy + 5, txt, 13 if f == KR else 12, INK, f, "middle", 600)


def merge_dot(cx, cy):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{MUTED}"/>')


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
        x += 38 + int(text_w(lab, 13))


# ── 좌표 (4의 배수, 100% 직각 화살표, 교차·역주행 0) ─────────────────────────
END_Y = 616
END_W = 176
END_H = 60
E1X, E2X, E3X, E4X, E5X = 20, 212, 404, 596, 788
E1CX = E1X + END_W // 2  # 108
E2CX = E2X + END_W // 2  # 300
E3CX = E3X + END_W // 2  # 492
E4CX = E4X + END_W // 2  # 684
E5CX = E5X + END_W // 2  # 876

# 결정 다이아몬드 5개
D1X, D1Y, D1RX, D1RY = 492, 200, 104, 32  # x: 388..596
D2X, D2Y, D2RX, D2RY = 264, 300, 104, 32  # x: 160..368
D3X, D3Y, D3RX, D3RY = 264, 456, 96, 32   # x: 168..360
D4X, D4Y, D4RX, D4RY = 720, 388, 104, 32  # x: 616..824
D5X, D5Y, D5RX, D5RY = 608, 504, 88, 32   # x: 520..696

# 자체 호스팅 분기 합류점
MX, MY = 720, 300

# 시작 타원
SW, SH = 264, 40
SX, SY = D1X - SW // 2, 92

# ── 1. 화살표 (노드보다 먼저 그림) ──────────────────────────────────────────
# 시작 -> D1
d.arrow([(D1X, SY + SH), (D1X, D1Y - D1RY - 2)], ACC, "acc", 1.5)

# D1 좌 (아니오 · 클라우드) -> D2
d.arrow([(D1X - D1RX, D1Y), (D2X, D1Y), (D2X, D2Y - D2RY - 2)], INFO, "info", 1.5)

# D1 우 (예 · 온프렘) -> 합류점 M
d.path(f"M {D1X + D1RX} {D1Y} L {MX} {D1Y} L {MX} {MY}", WARN, 1.5)

# D2 우 (예 · 제어 필요) -> 합류점 M
d.path(f"M {D2X + D2RX} {D2Y} L {MX} {MY}", WARN, 1.5)

# 합류점 M -> D4
d.arrow([(MX, MY + 4), (D4X, D4Y - D4RY - 2)], WARN, "warn", 1.5)

# D2 하 (아니오 · 표준 관리) -> D3
d.arrow([(D2X, D2Y + D2RY), (D3X, D3Y - D3RY - 2)], INFO, "info", 1.5)

# D3 좌 (1 아니오 · 노드 위임) -> E1
d.arrow([(D3X - D3RX, D3Y), (E1CX, D3Y), (E1CX, END_Y - 2)], OK, "ok", 1.5)

# D3 하 (2 예 · 노드 제어) -> E2
d.arrow([(D3X, D3Y + D3RY), (D3X, 556), (E2CX, 556), (E2CX, END_Y - 2)], INFO, "info", 1.5)

# D4 우 (5 예 · 전면 제어) -> E5
d.arrow([(D4X + D4RX, D4Y), (E5CX, D4Y), (E5CX, END_Y - 2)], BAD, "bad", 1.5)

# D4 하 (아니오 · 간소 운영) -> D5
d.arrow([(D4X, D4Y + D4RY), (D4X, 448), (D5X, 448), (D5X, D5Y - D5RY - 2)], WARN, "warn", 1.5)

# D5 좌 (3 아니오 · 기존 OS) -> E3
d.arrow([(D5X - D5RX, D5Y), (E3CX, D5Y), (E3CX, END_Y - 2)], WARN, "warn", 1.5)

# D5 하 (4 예 · 불변 OS) -> E4
d.arrow([(D5X, D5Y + D5RY), (D5X, 564), (E4CX, 564), (E4CX, END_Y - 2)], WARN, "warn", 1.5)

# ── 2. 도형 ─────────────────────────────────────────────────────────────────
oval(SX, SY, SW, SH, "시작: K8s 호스팅 모델 결정", None, ACC, "16", 1.5)

diamond(D1X, D1Y, D1RX, D1RY, "온프렘·폐쇄망 필수?", MUTED)
diamond(D2X, D2Y, D2RX, D2RY, "API·etcd 직접 제어?", MUTED)
diamond(D3X, D3Y, D3RX, D3RY, "노드·특권 제어?", MUTED)
diamond(D4X, D4Y, D4RX, D4RY, "전담 SRE·전면 제어?", MUTED)
diamond(D5X, D5Y, D5RX, D5RY, "SSH 없는 불변 OS?", MUTED)
merge_dot(MX, MY)

oval(E1X, END_Y, END_W, END_H, "1 완전 관리형", "Autopilot · Auto", OK)
oval(E2X, END_Y, END_W, END_H, "2 표준 관리형", "EKS · GKE · AKS", INFO)
oval(E3X, END_Y, END_W, END_H, "3 경량·규제 배포판", "K3s · RKE2", WARN)
oval(E4X, END_Y, END_W, END_H, "4 불변 API OS", "Talos Linux", WARN)
oval(E5X, END_Y, END_W, END_H, "5 순수 자체 운영", "kubeadm · Kubespray", BAD)

# ── 3. 분기 라벨 (선에서 충분히 띄움) ───────────────────────────────────────
alabel(326, D1Y - 12, "아니오 · 클라우드", INFO, "middle")
alabel(660, D1Y - 12, "예 · 자체 인프라", WARN, "middle")
alabel(540, MY - 12, "예 · 제어 필요", WARN, "middle")
alabel(252, 384, "아니오", INFO, "end")
alabel(136, D3Y - 12, "1 아니오", OK, "middle")
alabel(276, 524, "2 예", INFO, "start")
alabel(852, D4Y - 12, "5 예", BAD, "middle")
alabel(732, 440, "아니오", WARN, "start")
alabel(480, 552, "3 아니오", WARN, "end")
alabel(620, 552, "4 예", WARN, "start")

# ── 4. 범례 (y=696, 하단 여유 744 - 718 = 26px >= 16px) ─────────────────────
legend13(
    696,
    [
        ("결정 진입", ACC),
        ("완전 관리형", OK),
        ("표준 관리형", INFO),
        ("중간 배포판", WARN),
        ("순수 자체 운영", BAD),
    ],
)

out = ASSETS / "05-01.k8s-hosting-decision.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
