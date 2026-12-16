#!/usr/bin/env python3
# 타입 스펙: type-architecture-delta
# 전용 하드웨어 미들박스(Before) → 범용 서버 위 NFV + 호스트 내부 가상 스위치(After) 의 층위 차이.
# 축약: 스펙의 data-* 메타데이터 계약은 쓰지 않고 3패널(Before · 변경 목록 · After)과 변경 어휘(REMOVED·ADDED·CHANGED·REWIRED)만 따른다.
# 안정 ID: client · fw-box→vnf-fw · lb-box→vnf-lb · server · vswitch. 컴포넌트 7개, 관계 5개, 변경 7개(상한 8·10·8 이내).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 540
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · ARCHITECTURE DELTA",
    "전용 박스에서 NFV 와 가상 스위치로",
    "전용 하드웨어 방화벽·L4 로드밸런서 박스가 범용 서버 위 VNF 가상 머신으로 바뀌고, 서버 안에서는 가상 스위치가 VM 사이를 잇는 변화를 이전·변경 목록·이후 세 패널로 보여 준다.",
    "NFV 는 박스의 기능을 소프트웨어로 옮긴 것이고, 가상 스위치는 서버 안의 배선입니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


PANEL_Y = 112
PANEL_H = 344
BEF_X, BEF_W = 12, 312
LED_X, LED_W = 336, 276
AFT_X, AFT_W = 624, 324

# 패널 틀
d.zone(BEF_X, PANEL_Y, BEF_W, PANEL_H, "이전 · 전용 장비", 13, INK)
d.zone(AFT_X, PANEL_Y, AFT_W, PANEL_H, "이후 · 범용 서버 한 대", 13, INK)
d.zone(LED_X, PANEL_Y, LED_W, PANEL_H, "변경 목록", 13, INK)

# ---------- 이전 패널 ----------
BX, BW, BH = 72, 168, 52  # 박스 x, 폭, 높이
b_ys = [136, 220, 304, 388]  # client, fw-box, lb-box, server (stride 84)
# 박스 높이 52 → 마지막 바닥 388+52=440 < PANEL 112+344=456

for i in range(3):
    y_from = b_ys[i] + BH
    y_to = b_ys[i + 1] - 2
    d.arrow([(BX + BW // 2, y_from), (BX + BW // 2, y_to)], c=INFO, m="info", sw=1.5)
d.t(BX + BW // 2 + 12, b_ys[1] - 14, "케이블", 12, MUTED, KR, "start", 400)
d.t(BX + BW // 2 + 12, b_ys[2] - 14, "케이블", 12, MUTED, KR, "start", 400)
d.t(BX + BW // 2 + 12, b_ys[3] - 14, "케이블", 12, MUTED, KR, "start", 400)

d.box(BX, b_ys[0], BW, BH, PAPER2, RULE, 0.9, r=6)
d.t(BX + BW // 2, b_ys[0] + 22, "외부 클라이언트", 13, INK, KR, "middle", 600)
d.t(BX + BW // 2, b_ys[0] + 42, "client", 11, MUTED, MONO)

for y, title, sub in [
    (b_ys[1], "방화벽 박스", "fw-box · 전용 하드웨어"),
    (b_ys[2], "L4 로드밸런서 박스", "lb-box · 전용 하드웨어"),
]:
    d.o.append(
        f'<rect x="{BX}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{BAD}10" stroke="{BAD}" stroke-width="1" stroke-dasharray="4 3"/>'
    )
    d.t(BX + BW // 2, y + 22, title, 13, INK, KR, "middle", 600)
    d.t(BX + BW // 2, y + 42, sub, 11, BAD, fam_of(sub), "middle", 400)

d.tone(BX, b_ys[3], BW, BH, INFO, r=6, op="10", sw=1.0)
d.t(BX + BW // 2, b_ys[3] + 22, "서버", 13, INK, KR, "middle", 600)
d.t(BX + BW // 2, b_ys[3] + 42, "server · 앱 전용", 11, MUTED, fam_of("server · 앱 전용"), "middle", 400)

# ---------- 이후 패널 ----------
AX = AFT_X + 16
# 클라이언트 → 가상 스위치(패킷은 vswitch 로 들어간다)
CLX, CLW = AFT_X + AFT_W - 12 - 132, 132
CLC = CLX + CLW // 2
d.box(CLX, 136, CLW, 40, PAPER2, RULE, 0.9, r=6)
d.t(CLC, 136 + 18, "외부 클라이언트", 13, INK, KR, "middle", 600)
d.t(CLC, 136 + 34, "client", 11, MUTED, MONO)

# 서버(호스트) 영역
HOST_X, HOST_Y, HOST_W, HOST_H = AFT_X + 12, 208, AFT_W - 24, 240
d.o.append(
    f'<rect x="{HOST_X}" y="{HOST_Y}" width="{HOST_W}" height="{HOST_H}" rx="8" fill="{INFO}0A" stroke="{INFO}" stroke-width="1.2"/>'
)
d.t(HOST_X + 12, HOST_Y + 20, "범용 서버(호스트)", 12, INFO, KR, "start", 600)

VX, VW = HOST_X + 16, 148  # VM 열
v_ys = [HOST_Y + 32, HOST_Y + 100, HOST_Y + 168]  # stride 68, 높이 52
vm_defs = [
    ("VNF 방화벽 VM", "vnf-fw · 소프트웨어", OK),
    ("VNF L4 LB VM", "vnf-lb · 소프트웨어", OK),
    ("앱 VM", "server · 게스트 OS", INFO),
]
for y, (title, sub, c) in zip(v_ys, vm_defs):
    d.tone(VX, y, VW, BH, c, r=6, op="10", sw=1.0)
    d.t(VX + VW // 2, y + 22, title, 13, INK, KR, "middle", 600)
    d.t(VX + VW // 2, y + 42, sub, 11, MUTED, fam_of(sub), "middle", 400)

# 가상 스위치 (focal)
SX, SW = HOST_X + HOST_W - 16 - 84, 84
SY, SH = v_ys[0], v_ys[2] + BH - v_ys[0]
d.tone(SX, SY, SW, SH, ACC, r=6, op="12", sw=1.4)
d.t(SX + SW // 2, SY + SH // 2 - 14, "가상", 13, INK, KR, "middle", 600)
d.t(SX + SW // 2, SY + SH // 2 + 4, "스위치", 13, INK, KR, "middle", 600)
d.t(SX + SW // 2, SY + SH // 2 + 24, "vswitch", 11, ACC, MONO)
# 클라이언트 → vswitch 진입 화살표
d.arrow([(CLC, 136 + 40), (CLC, SY - 2)], c=INFO, m="info", sw=1.5)
# vNIC 배선 (VM ↔ 스위치): 모든 VM 간 패킷은 이 배선을 통해 vswitch 를 거친다
for y in v_ys:
    d.line(VX + VW, y + BH // 2, SX, y + BH // 2, c=WARN, sw=1.5)
d.t((VX + VW + SX) / 2, v_ys[0] + BH // 2 - 8, "vNIC", 11, WARN, MONO)

# ---------- 변경 목록 (가운데) ----------
ledger = [
    ("REMOVED", BAD, "방화벽 박스 · 로드밸런서 박스"),
    ("ADDED", OK, "VNF 방화벽 VM · VNF L4 LB VM"),
    ("CHANGED", INFO, "서버: 전용 장비 → 범용 호스트"),
    ("ADDED", ACC, "가상 스위치(vswitch)"),
    ("REWIRED", WARN, "케이블 → vNIC · 스위치 포트"),
]
LY0, LSTRIDE = 148, 64
for i, (word, c, txt) in enumerate(ledger):
    y = LY0 + i * LSTRIDE
    d.o.append(f'<rect x="{LED_X + 16}" y="{y}" width="4" height="44" rx="2" fill="{c}"/>')
    d.t(LED_X + 32, y + 16, word, 12, c, MONO, "start", 600)
    d.t(LED_X + 32, y + 38, txt, 12, INK, KR, "start", 400)

d.legend(
    500,
    [
        ("제거된 전용 박스", BAD),
        ("추가된 소프트웨어", OK),
        ("가상 스위치", ACC),
        ("트래픽 진행", INFO),
        ("재배선", WARN),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.middlebox-vs-nfv-vswitch.svg"))
print("wrote:", out)
