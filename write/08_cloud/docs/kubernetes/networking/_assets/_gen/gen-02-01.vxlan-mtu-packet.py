#!/usr/bin/env python3
# 타입 스펙: type-packet-structure
"""VXLAN IPv4 50바이트 캡슐화 헤더 구성(바깥 이더넷 제외)과 1500B·1450B 언더레이 MTU 예산 대조."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 560
d = D(
    W,
    H,
    "KUBERNETES · VXLAN IPV4 HEADER & MTU BUDGET",
    "VXLAN IPv4 50바이트 헤더와 MTU 예산 비교",
    "바깥 이더넷 14B 는 L3 언더레이 MTU 에 포함되지 않으며, 바깥 IPv4 20B·UDP 8B·VXLAN 8B·안쪽 이더넷 14B 합계 50B 가 빠져 표준 1500B 는 1450B 로, OpenStack 1450B 는 1400B 로 줄어드는 구조를 보인다.",
    lead=None,
)
d.t(
    12,
    74,
    "바깥 L2(이더넷) 14B 는 L3(IP) MTU 밖이며 VXLAN 50B 가 빠지면 표준 1500→1450 · OpenStack 1450→1400 이 된다",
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


# ── Panel 1: Packet Header Anatomy (y=104..264) ──
d.t(24, 112, "1. 프레임 필드 구성 (확대 · 바이트 단위)", 13, INK, KR, "start", 600)

# Bracket annotations above fields
# Excluded outer Ethernet: x=24..120 (w=96)
d.t(72, 140, "MTU 제외", 13, MUTED, KR, "middle", 600)
# VXLAN 50B tax: x=128..452 (w=324)
d.line(128, 148, 452, 148, ACC, 1.4)
d.line(128, 144, 128, 152, ACC, 1.4)
d.line(452, 144, 452, 152, ACC, 1.4)
d.t(290, 140, "VXLAN 캡슐화 세금 50B (20+8+8+14)", 13, ACC, KR, "middle", 600)
# Inner Pod IP packet: x=456..936 (w=480)
d.line(456, 148, 936, 148, OK, 1.4)
d.line(456, 144, 456, 152, OK, 1.4)
d.line(936, 144, 936, 152, OK, 1.4)
d.t(696, 140, "Pod MTU (veth) = 언더레이 MTU - 50B", 13, OK, KR, "middle", 600)

FY, FH = 156, 80
# Outer Ethernet (excluded, neutral dashed)
d.o.append(
    f'<rect x="24" y="{FY}" width="96" height="{FH}" rx="4" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1" stroke-dasharray="4 3"/>'
)
d.t(72, FY + 32, "바깥 Eth", 13, MUTED, KR, weight=600)
d.t(72, FY + 56, "14B (L2)", 12, MUTED, MONO)

# Contiguous 50B VXLAN tax fields (ACC focal)
tax_fields = [
    (128, 96, "바깥 IPv4", "20B"),
    (224, 68, "UDP", "8B"),
    (292, 76, "VXLAN", "8B"),
    (368, 84, "안쪽 Eth", "14B"),
]
for fx, fw, name, sz in tax_fields:
    d.tone(fx, FY, fw, FH, ACC, r=2, op="16", sw=1.3)
    d.t(fx + fw / 2, FY + 32, name, 13, ACC, KR, weight=600)
    d.t(fx + fw / 2, FY + 56, sz, 12, INK, MONO)

# Contiguous Inner Pod packet fields (INFO headers + OK payload)
d.tone(456, FY, 92, FH, INFO, r=2, op="14", sw=1.2)
d.t(456 + 46, FY + 32, "안쪽 IPv4", 13, INFO, KR, weight=600)
d.t(456 + 46, FY + 56, "20B", 12, INK, MONO)

d.tone(548, FY, 72, FH, INFO, r=2, op="14", sw=1.2)
d.t(548 + 36, FY + 32, "TCP", 13, INFO, MONO, weight=600)
d.t(548 + 36, FY + 56, "20B", 12, INK, MONO)

d.tone(620, FY, 316, FH, OK, r=2, op="14", sw=1.2)
d.t(620 + 158, FY + 24, "TCP 페이로드 · 최대 조각(MSS)", 13, OK, KR, weight=600)
d.t(620 + 158, FY + 48, "1410B (표준) · 1360B (OpenStack)", 13, INK, KR)
d.t(620 + 158, FY + 68, "TCP 옵션 제외 이론 상한", 13, MUTED, KR)

# Underlay L3 MTU span label beneath Panel 1
d.line(128, FY + FH + 12, 936, FY + FH + 12, MUTED, 1.0)
d.line(128, FY + FH + 8, 128, FY + FH + 16, MUTED, 1.0)
d.line(936, FY + FH + 8, 936, FY + FH + 16, MUTED, 1.0)
d.t(532, FY + FH + 28, "언더레이 L3(IP) MTU 한도 (표준 1500B · OpenStack VXLAN 망 1450B)", 13, MUTED, KR)

# Divider
d.line(24, 284, W - 24, 284, RULE, 0.8, dash="4,4")

# ── Panel 2: Proportional Byte Budget Ruler (y=296..480) ──
d.t(24, 304, "2. 언더레이 1500B vs 1450B 바이트 예산 (비례)", 13, INK, KR, "start", 600)

# Ruler scale: 0..1500B mapped to x=224..916 (width=692 -> wait: make it exact 0.46? Better: 1500B -> 600px = 0.40 px/B!)
# x0 = 248, 0..1500B = 600px -> x_1500 = 848! Leaves 88px on right for end annotations, 224px on left for row labels!
RX0 = 248
SCALE = 0.40  # 0.40 px per byte: 50B = 20px, 1400B = 560px, 1450B = 580px, 1500B = 600px
RULER_Y = 336

d.line(RX0, RULER_Y, RX0 + 1500 * SCALE, RULER_Y, MUTED, 1.0)
for bval in (0, 50, 750, 1450, 1500):
    tx = RX0 + bval * SCALE
    d.line(tx, RULER_Y - 5, tx, RULER_Y + 5, MUTED, 1.0)
d.t(RX0, RULER_Y - 10, "0", 11, MUTED, MONO)
d.t(RX0 + 50 * SCALE + 8, RULER_Y - 10, "50B", 11, ACC, MONO, "start")
d.t(RX0 + 750 * SCALE, RULER_Y - 10, "750B", 11, MUTED, MONO)
d.t(RX0 + 1450 * SCALE - 2, RULER_Y - 10, "1450B", 11, WARN, MONO, "end")
d.t(RX0 + 1500 * SCALE + 2, RULER_Y - 10, "1500B", 11, MUTED, MONO, "start")

# Vertical guide line at 1450B limit (OpenStack tenant MTU)
X1450 = RX0 + 1450 * SCALE  # 828
X1500 = RX0 + 1500 * SCALE  # 848
d.line(X1450, RULER_Y + 5, X1450, 480, WARN, 1.1, dash="4,3")
d.line(X1500, RULER_Y + 5, X1500, 480, RULE, 1.0, dash="3,4")

BAR_H = 34
# Row 1: Standard Ethernet 1500B -> Pod 1450B (PASS)
Y1 = 352
d.t(24, Y1 + 22, "표준 이더넷 (1500B)", 13, INK, KR, "start", 600)
d.tone(RX0, Y1, 50 * SCALE, BAR_H, ACC, r=2, op="30", sw=1.2)
d.tone(RX0 + 50 * SCALE, Y1, 1450 * SCALE, BAR_H, OK, r=2, op="16", sw=1.2)
d.t(RX0 + 50 * SCALE + 1450 * SCALE / 2, Y1 + 22, "Pod MTU 1450B (MSS 1410B) + 50B = 1500B", 13, INK, KR)
d.t(X1500 + 16, Y1 + 22, "정상", 13, OK, KR, "start", 600)

# Row 2: OpenStack VXLAN 1450B -> Pod 1400B (PASS)
Y2 = 400
d.t(24, Y2 + 22, "OpenStack 망 (1450B)", 13, INK, KR, "start", 600)
d.tone(RX0, Y2, 50 * SCALE, BAR_H, ACC, r=2, op="30", sw=1.2)
d.tone(RX0 + 50 * SCALE, Y2, 1400 * SCALE, BAR_H, OK, r=2, op="16", sw=1.2)
d.t(RX0 + 50 * SCALE + 1400 * SCALE / 2, Y2 + 22, "Pod MTU 1400B (MSS 1360B) + 50B = 1450B", 13, INK, KR)
d.t(X1500 + 16, Y2 + 22, "정상", 13, OK, KR, "start", 600)

# Row 3: OpenStack VXLAN 1450B with unadjusted Pod 1450B (OVERFLOW!)
Y3 = 448
d.t(24, Y3 + 22, "OpenStack 미조정 (1450B)", 13, BAD, KR, "start", 600)
d.tone(RX0, Y3, 50 * SCALE, BAR_H, ACC, r=2, op="30", sw=1.2)
d.tone(RX0 + 50 * SCALE, Y3, 1400 * SCALE, BAR_H, WARN, r=2, op="16", sw=1.2)
d.tone(X1450, Y3, 50 * SCALE, BAR_H, BAD, r=2, op="35", sw=1.4)
d.t(RX0 + 50 * SCALE + 1400 * SCALE / 2, Y3 + 22, "Pod 1450B + 50B = 1500B (50B 초과)", 13, INK, KR)
d.t(X1500 + 16, Y3 + 22, "폐기·블랙홀", 13, BAD, KR, "start", 600)

# Legend
draw_legend(
    508,
    [
        ("VXLAN 세금 50B", ACC),
        ("안쪽 헤더 (IP·TCP)", INFO),
        ("정상 Pod MTU", OK),
        ("1450B 한계선", WARN),
        ("MTU 초과 폐기", BAD),
    ],
)

out = os.path.join(ASSETS, "02-01.vxlan-mtu-packet.svg")
d.save(out)
print("wrote", out)
