#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""같은 노드 내부 Pod 통신(하이퍼바이저 미경유)과 타 노드 비캡슐화 통신(Pod netns -> veth -> eth0 VM 포트 -> 하이퍼바이저 anti-spoofing DROP -> Pod B 미도달)의 실행 계층 경계."""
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
    "KUBERNETES · VM NODE INTERNAL VS HYPERVISOR BOUNDARY",
    "같은 노드 내부 통신과 타 노드 포트 보안 경계",
    "같은 노드 안의 Pod C 통신은 VM 커널 내부에서 끝나 하이퍼바이저를 거치지 않지만, 다른 노드 Pod B 로 나가는 비캡슐화 패킷은 veth 와 eth0(VM 포트)를 지나 하이퍼바이저 포트 보안의 anti-spoofing 검사에서 10.244.1.10 미등록으로 버려져 Pod B 에 도달하지 못하는 경계를 보인다.",
    lead=None,
)
d.t(
    12,
    74,
    "같은 노드 Pod 통신은 VM 커널 안에서 끝나지만 타 노드 패킷은 VM 포트 뒤 포트 보안에서 차단된다",
    13,
    MUTED,
    KR,
    "start",
)


def draw_zone(x, y, w, h, label, size=13, c=MUTED):
    """dd.py 를 수정하지 않고 영역 테두리 안쪽 상단 헤더에 13px muted 이름을 둔다."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(x + 12, y + 24, label, size, c, KR, "start", 600)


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


# 3 flat execution zones (drawn BEFORE arrows and nodes)
# Inter-zone gaps = 72px so arrow labels sit strictly inside gaps without touching borders
Z1X, Z1Y, Z1W, Z1H = 20, 108, 404, 376
Z2X, Z2Y, Z2W, Z2H = 492, 108, 212, 376
Z3X, Z3Y, Z3W, Z3H = 772, 108, 168, 376

draw_zone(Z1X, Z1Y, Z1W, Z1H, "Node 1 (VM · 10.0.0.11)", 13, MUTED)
draw_zone(Z2X, Z2Y, Z2W, Z2H, "하이퍼바이저 · Neutron", 13, MUTED)
draw_zone(Z3X, Z3Y, Z3W, Z3H, "Node 2 · 10.0.0.12", 13, MUTED)

# Coordinates inside Zone 1 (Node 1: x=20..424)
PA_X, PA_Y, PA_W, PA_H = 36, 260, 136, 84
VE_X, VE_Y, VE_W, VE_H = 232, 260, 176, 84
PC_X, PC_Y, PC_W, PC_H = 232, 148, 176, 68
VX_X, VX_Y, VX_W, VX_H = 232, 388, 176, 76

# Coordinates inside Zone 2 (Hypervisor: x=492..704)
PS_X, PS_Y, PS_W, PS_H = 508, 378, 180, 96

# Coordinates inside Zone 3 (Node 2: x=772..940)
PB_X, PB_Y, PB_W, PB_H = 788, 380, 136, 92

# Draw arrows BEFORE nodes (z-order)
# Shared entry: Pod A -> veth/kernel (56px)
d.arrow([(PA_X + PA_W, PA_Y + PA_H // 2), (VE_X - 4, VE_Y + VE_H // 2)], INFO, "info", 1.5)
d.t((PA_X + PA_W + VE_X) / 2, PA_Y + PA_H // 2 - 12, "A1 / B1", 11, INFO, MONO, weight=600)

# Same-node path UP: veth/kernel -> Pod C (40px)
ve_cx = VE_X + VE_W // 2  # 320
d.arrow([(ve_cx, VE_Y), (ve_cx, PC_Y + PC_H + 4)], OK, "ok", 1.5)
d.t(ve_cx - 12, (VE_Y + PC_Y + PC_H) / 2 + 4, "A2 내부 전달", 13, OK, KR, "end", 600)

# Cross-node path DOWN: veth/kernel -> eth0 / VM port (40px)
d.arrow([(ve_cx, VE_Y + VE_H), (ve_cx, VX_Y - 4)], INFO, "info", 1.5)
d.t(ve_cx - 12, (VE_Y + VE_H + VX_Y) / 2 + 4, "B2 타 노드 송출", 13, INFO, KR, "end", 600)

# Cross-node VIF boundary: eth0 / VM port -> Hypervisor Port Security (100px)
cross_y = VX_Y + VX_H // 2  # 426
d.arrow([(VX_X + VX_W, cross_y), (PS_X - 4, cross_y)], ACC, "acc", 1.5)
d.t((Z1X + Z1W + Z2X) / 2, cross_y - 12, "B3 VIF", 11, ACC, MONO, weight=600)

# Hypervisor DROP -> Node 2 Pod B unreachable (100px, dashed + X)
d.arrow([(PS_X + PS_W, cross_y), (PB_X - 4, cross_y)], BAD, "bad", 1.5, dash="5,4")
xc = (Z2X + Z2W + Z3X) / 2  # 738
d.t(xc, cross_y - 16, "B4 DROP", 11, BAD, MONO, weight=600)
d.o.append(f'<rect x="{xc - 7}" y="{cross_y - 7}" width="14" height="14" rx="2" fill="{PAPER}"/>')
d.line(xc - 5, cross_y - 5, xc + 5, cross_y + 5, BAD, 2.0)
d.line(xc - 5, cross_y + 5, xc + 5, cross_y - 5, BAD, 2.0)

# Start trigger above Pod A
d.t(PA_X + PA_W / 2, PA_Y - 14, "시작: Pod A 송신", 13, INFO, KR, weight=600)

# Nodes inside Zone 1
d.tone(PA_X, PA_Y, PA_W, PA_H, INFO, r=8, op="14", sw=1.2)
d.t(PA_X + PA_W / 2, PA_Y + 28, "Pod A (netns)", 13, INFO, KR, weight=600)
d.t(PA_X + PA_W / 2, PA_Y + 56, "10.244.1.10", 12, INK, MONO)

d.box(VE_X, VE_Y, VE_W, VE_H, PAPER2, RULE, sw=1.1, r=8)
d.t(VE_X + VE_W / 2, VE_Y + 28, "veth · 노드 커널", 13, INK, KR, weight=600)
d.t(VE_X + VE_W / 2, VE_Y + 56, "라우팅 테이블 분기", 13, MUTED, KR)

d.tone(PC_X, PC_Y, PC_W, PC_H, OK, r=8, op="14", sw=1.2)
d.t(PC_X + PC_W / 2, PC_Y + 26, "Pod C (같은 노드)", 13, OK, KR, weight=600)
d.t(PC_X + PC_W / 2, PC_Y + 50, "10.244.1.11 · 미경유", 13, INK, KR)

d.tone(VX_X, VX_Y, VX_W, VX_H, INFO, r=8, op="12", sw=1.2)
d.t(VX_X + VX_W / 2, VX_Y + 26, "eth0 · VM 포트", 13, INFO, KR, weight=600)
d.t(VX_X + VX_W / 2, VX_Y + 52, "10.0.0.11 · VIF", 12, INK, MONO)

# Notice badge in Zone 2 upper space
d.o.append(
    f'<rect x="{PS_X}" y="{PC_Y + 12}" width="{PS_W}" height="44" rx="6" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="4 3"/>'
)
d.t(PS_X + PS_W / 2, PC_Y + 39, "같은 노드 통신 미경유", 13, MUTED, KR)

# Focal blocking node inside Zone 2: Port Security DROP
d.tone(PS_X, PS_Y, PS_W, PS_H, BAD, r=8, op="16", sw=1.4)
d.t(PS_X + PS_W / 2, PS_Y + 26, "포트 보안 검사", 13, BAD, KR, weight=600)
d.t(PS_X + PS_W / 2, PS_Y + 52, "10.244.1.10 미등록", 13, INK, KR)
d.t(PS_X + PS_W / 2, PS_Y + 76, "anti-spoofing DROP", 12, BAD, MONO, weight=600)

# Node inside Zone 3 (unreachable neutral gray)
d.box(PB_X, PB_Y, PB_W, PB_H, PAPER2, RULE, sw=1.1, r=8)
d.t(PB_X + PB_W / 2, PB_Y + 26, "Pod B (타 노드)", 13, MUTED, KR, weight=600)
d.t(PB_X + PB_W / 2, PB_Y + 51, "10.244.2.20", 12, MUTED, MONO)
d.t(PB_X + PB_W / 2, PB_Y + 76, "미도달", 13, BAD, KR, weight=600)

# Legend
draw_legend(
    508,
    [
        ("송신 · VM 포트", INFO),
        ("같은 노드 통과", OK),
        ("VIF 경계", ACC),
        ("포트 보안 차단 (DROP)", BAD),
    ],
)

out = os.path.join(ASSETS, "02-01.vif-port-security-boundary.svg")
d.save(out)
print("wrote", out)
