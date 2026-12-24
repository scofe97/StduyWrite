#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""포트 수정 권한·L2 서브넷/라우터 경로·IP 프로토콜 4 허용 여부에 따른 Calico 오버레이·BGP 모드 선택 흐름."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 696
d = D(
    W,
    H,
    "KUBERNETES · CALICO OVERLAY & BGP DECISION",
    "환경 조건별 Calico 오버레이·BGP 선택 흐름",
    "포트 수정 권한, 같은 L2 서브넷 또는 라우터 Pod 경로 보유 여부, IP 프로토콜 4 허용 여부에 따라 VXLAN Always, BGP 직접 라우팅, IP-in-IP CrossSubnet, VXLAN CrossSubnet 중 알맞은 모드를 선택하는 의사결정 흐름.",
    lead=None,
)
d.t(
    12,
    74,
    "포트 수정 권한, 같은 L2 서브넷·라우터 경로, IP 프로토콜 4 허용 여부로 VXLAN·IP-in-IP·직접 라우팅을 가른다",
    13,
    MUTED,
    KR,
    "start",
)


def draw_legend(y, items, size=13):
    d.line(12, y, W - 24, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 22, lab, size, MUTED, KR, "start")
        w = sum((size * 1.0 if "가" <= ch <= "힣" else size * 0.62) for ch in lab)
        x += int(w) + 44


# Left decision column (x=48..424, w=376, cx=236)
LX, LW = 48, 376
LCX = LX + LW // 2  # 236
# Right outcome column (x=544..936, w=392, cx=740)
RX, RW = 544, 392
RCX = RX + RW // 2  # 740
# Horizontal gap = 544 - 424 = 120px (arrow length 116px)
# Vertical gap = 40px (arrow length 36px; 36*4 = 144 >= 116 -> zero short advice)

# Start node (Neutral Oval rx=18)
SY, SH = 100, 36
d.box(LCX - 132, SY, 264, SH, PAPER2, RULE, sw=1.2, r=18)
d.t(LCX, SY + 23, "시작: 워커 노드 인프라 환경 점검", 13, INK, KR, weight=600)

# Decision 1 (focal ACC)
D1Y, DH = 176, 84
d.tone(LX, D1Y, LW, DH, ACC, r=8, op="14", sw=1.4)
d.t(LCX, D1Y + 30, "1. VM 포트 예외·출발지 검사 해제 가능?", 13, ACC, KR, weight=600)
d.t(LCX, D1Y + 58, "OpenStack 허용 쌍(AAP) · AWS 출발지 검사", 13, INK, KR)

# Outcome 1 (Right of D1: No -> VXLAN Always)
d.tone(RX, D1Y, RW, DH, WARN, r=8, op="14", sw=1.2)
d.t(RCX, D1Y + 24, "VXLAN Always (권장 기본)", 13, WARN, KR, weight=600)
d.t(RCX, D1Y + 46, "vxlan: Always · ipip: Never", 12, INK, MONO)
d.t(RCX, D1Y + 68, "UDP 4789 · 보조 대안: 프로토콜 4 시 IP-in-IP", 13, MUTED, KR)

# Decision 2 (Below D1: Yes -> Same L2 or Router Pod Route?)
D2Y = 300
d.box(LX, D2Y, LW, DH, PAPER2, RULE, sw=1.1, r=8)
d.t(LCX, D2Y + 30, "2. 같은 L2 서브넷 또는 라우터 Pod 경로?", 13, INK, KR, weight=600)
d.t(LCX, D2Y + 58, "전 노드 단일 서브넷 · 정적 라우트 · ToR BGP", 13, MUTED, KR)

# Outcome 2 (Right of D2: Yes -> BGP Direct Routing)
d.tone(RX, D2Y, RW, DH, OK, r=8, op="14", sw=1.2)
d.t(RCX, D2Y + 24, "BGP 직접 라우팅 (비캡슐화)", 13, OK, KR, weight=600)
d.t(RCX, D2Y + 46, "vxlan: Never · ipip: Never", 12, INK, MONO)
d.t(RCX, D2Y + 68, "0B · TCP 179 · 수신 SG: Pod CIDR 허용", 13, MUTED, KR)

# Decision 3 (Below D2: No, multi-subnet / multi-AZ -> IP Protocol 4?)
D3Y = 424
d.box(LX, D3Y, LW, DH, PAPER2, RULE, sw=1.1, r=8)
d.t(LCX, D3Y + 30, "3. 언더레이 IP 프로토콜 4 허용?", 13, INK, KR, weight=600)
d.t(LCX, D3Y + 58, "Azure 차단 · IPv4 전용 · 20B 오버헤드", 13, MUTED, KR)

# Outcome 3 (Right of D3: Yes -> IP-in-IP CrossSubnet)
d.tone(RX, D3Y, RW, DH, INFO, r=8, op="14", sw=1.2)
d.t(RCX, D3Y + 24, "IP-in-IP CrossSubnet", 13, INFO, KR, weight=600)
d.t(RCX, D3Y + 46, "vxlan: Never · ipip: CrossSubnet", 12, INK, MONO)
d.t(RCX, D3Y + 68, "20B · 3.33+ Felix · OpenStack AAP / AWS 해제", 13, MUTED, KR)

# Outcome 4 (Below D3: No -> VXLAN CrossSubnet)
D4Y = 548
d.tone(LX, D4Y, LW, DH, INFO, r=8, op="14", sw=1.2)
d.t(LCX, D4Y + 24, "VXLAN CrossSubnet", 13, INFO, KR, weight=600)
d.t(LCX, D4Y + 46, "vxlan: CrossSubnet · ipip: Never", 12, INK, MONO)
d.t(LCX, D4Y + 68, "50B · UDP 4789 · OpenStack AAP / AWS 해제", 13, MUTED, KR)

# Vertical Arrows (all exact vertical lines on x=LCX)
d.arrow([(LCX, SY + SH), (LCX, D1Y - 4)], MUTED, "ar", 1.4)

d.arrow([(LCX, D1Y + DH), (LCX, D2Y - 4)], ACC, "acc", 1.4)
d.t(LCX + 12, D1Y + DH + 23, "예 (권한·해제 가능)", 13, OK, KR, "start", 600)

d.arrow([(LCX, D2Y + DH), (LCX, D3Y - 4)], MUTED, "ar", 1.4)
d.t(LCX + 12, D2Y + DH + 23, "아니오 (다중 서브넷·AZ)", 13, MUTED, KR, "start", 600)

d.arrow([(LCX, D3Y + DH), (LCX, D4Y - 4)], INFO, "info", 1.4)
d.t(LCX + 12, D3Y + DH + 23, "아니오 (UDP 4789 사용)", 13, INFO, KR, "start", 600)

# Horizontal Arrows (from x=LX+LW to x=RX-4)
mid_x = (LX + LW + RX) / 2
d.arrow([(LX + LW, D1Y + DH // 2), (RX - 4, D1Y + DH // 2)], WARN, "warn", 1.4)
d.t(mid_x, D1Y + DH // 2 - 12, "아니오", 13, WARN, KR, "middle", 600)

d.arrow([(LX + LW, D2Y + DH // 2), (RX - 4, D2Y + DH // 2)], OK, "ok", 1.4)
d.t(mid_x, D2Y + DH // 2 - 12, "예", 13, OK, KR, "middle", 600)

d.arrow([(LX + LW, D3Y + DH // 2), (RX - 4, D3Y + DH // 2)], INFO, "info", 1.4)
d.t(mid_x, D3Y + DH // 2 - 12, "예", 13, INFO, KR, "middle", 600)

# Legend
draw_legend(
    652,
    [
        ("핵심 분기 (권한)", ACC),
        ("전 구간 오버레이", WARN),
        ("부분 캡슐화 (CrossSubnet)", INFO),
        ("비캡슐화 (BGP 직접)", OK),
    ],
)

out = os.path.join(ASSETS, "02-01.overlay-mode-decision.svg")
d.save(out)
print("wrote", out)
