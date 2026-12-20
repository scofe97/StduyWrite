#!/usr/bin/env python3
# 타입 스펙: type-architecture-delta
# 전용 하드웨어 미들박스(Before) → 범용 서버 위 NFV + 물리 NIC + 호스트 내부 가상 스위치(After) 의 층위 차이.
# 축약: 스펙의 data-* 메타데이터 계약은 쓰지 않고 3패널(Before · 변경 목록 · After)과 변경 어휘(REMOVED·ADDED·CHANGED·REWIRED)만 따른다.
# 안정 ID: client · fw-box→vnf-fw · lb-box→vnf-lb · server · pnic · vswitch. 컴포넌트 8개, 변경 5개.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 556
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · ARCHITECTURE DELTA",
    "전용 박스에서 NFV 와 가상 스위치로",
    "전용 하드웨어 방화벽·L4 로드밸런서 박스가 범용 서버 위 VNF 가상 머신으로 바뀌고, 물리 NIC(eth0)를 통해 들어온 트래픽이 가상 스위치를 거쳐 VNF 방화벽(2)·VNF LB(3)·앱 VM(4)으로 순차 경유하는 변화를 이전·변경 목록·이후 세 패널로 보여 준다.",
    "NFV 는 박스의 기능을 소프트웨어로 옮긴 것이고, 가상 스위치는 물리 NIC 와 VM 사이를 잇는 서버 내부 배선입니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


PANEL_Y = 108
PANEL_H = 384
BEF_X, BEF_W = 12, 248
LED_X, LED_W = 272, 264
AFT_X, AFT_W = 548, 400

# 패널 틀
d.zone(BEF_X, PANEL_Y, BEF_W, PANEL_H, "이전 · 전용 장비", 13, INK)
d.zone(LED_X, PANEL_Y, LED_W, PANEL_H, "변경 목록", 13, INK)
d.zone(AFT_X, PANEL_Y, AFT_W, PANEL_H, "이후 · 범용 서버 한 대", 13, INK)

# ---------- 이전 패널 ----------
BX, BW, BH = 40, 176, 56
b_cx = BX + BW // 2
b_ys = [132, 224, 316, 408]  # stride 92, 바닥 464 < 492

for i in range(3):
    y_from = b_ys[i] + BH
    y_to = b_ys[i + 1] - 2
    d.arrow([(b_cx, y_from), (b_cx, y_to)], c=INFO, m="info", sw=1.5)
    d.t(b_cx + 12, (y_from + y_to) // 2 + 4, "케이블", 13, MUTED, KR, "start", 400)

d.box(BX, b_ys[0], BW, BH, PAPER2, RULE, 0.9, r=6)
d.t(b_cx, b_ys[0] + 23, "외부 클라이언트", 13, INK, KR, "middle", 600)
d.t(b_cx, b_ys[0] + 44, "요청 시작 · client", 13, MUTED, KR, "middle", 400)

for y, title, sub in [
    (b_ys[1], "방화벽 박스", "fw-box · 전용 장비"),
    (b_ys[2], "L4 로드밸런서 박스", "lb-box · 전용 장비"),
]:
    d.o.append(
        f'<rect x="{BX}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{BAD}10" stroke="{BAD}" stroke-width="1" stroke-dasharray="4 3"/>'
    )
    d.t(b_cx, y + 23, title, 13, INK, KR, "middle", 600)
    d.t(b_cx, y + 44, sub, 13, BAD, KR, "middle", 400)

d.box(BX, b_ys[3], BW, BH, PAPER2, MUTED, 1.0, r=6)
d.t(b_cx, b_ys[3] + 23, "서버", 13, INK, KR, "middle", 600)
d.t(b_cx, b_ys[3] + 44, "server · 앱 전용", 13, MUTED, KR, "middle", 400)

# ---------- 변경 목록 (가운데) ----------
ledger = [
    ("REMOVED", BAD, "전용 방화벽·LB 박스"),
    ("ADDED", OK, "VNF 방화벽·L4 LB VM"),
    ("CHANGED", MUTED, "서버: 전용 → 범용 호스트"),
    ("ADDED", ACC, "물리 NIC · 가상 스위치"),
    ("REWIRED", WARN, "케이블 → vNIC 순차(2→3→4)"),
]
LY0, LSTRIDE = 144, 68
for i, (word, c, txt) in enumerate(ledger):
    y = LY0 + i * LSTRIDE
    d.o.append(f'<rect x="{LED_X + 16}" y="{y}" width="4" height="46" rx="2" fill="{c}"/>')
    d.t(LED_X + 28, y + 16, word, 12, c, MONO, "start", 600)
    d.t(LED_X + 28, y + 40, txt, 13, INK, KR, "start", 400)

# ---------- 이후 패널 ----------
HOST_X, HOST_Y, HOST_W, HOST_H = AFT_X + 12, 192, AFT_W - 24, 288  # 560..936, 192..480
SX, SW = 824, 96  # 가상 스위치 (중심 872)
SCX = SX + SW // 2  # 872

# 외부 클라이언트 (중심 872 정렬)
CLW, CLH = 148, 44
CLX, CLY = SCX - CLW // 2, 124
d.box(CLX, CLY, CLW, CLH, PAPER2, RULE, 0.9, r=6)
d.t(SCX, CLY + 20, "외부 클라이언트", 13, INK, KR, "middle", 600)
d.t(SCX, CLY + 37, "client", 11, MUTED, MONO, "middle", 400)

# 범용 서버(호스트) 영역 (파란색 범례 혼선 방지를 위해 중립 테두리)
d.o.append(
    f'<rect x="{HOST_X}" y="{HOST_Y}" width="{HOST_W}" height="{HOST_H}" rx="8" fill="{INK}04" stroke="{MUTED}" stroke-width="1.2"/>'
)
d.t(HOST_X + 12, HOST_Y + 22, "범용 서버 (호스트)", 13, INK, KR, "start", 600)

# 물리 NIC (eth0) — 도식 4와 경계 일치 (중심 872 정렬)
PNIC_W, PNIC_H = 112, 44
PNIC_X, PNIC_Y = SCX - PNIC_W // 2, 204  # 816..928, 204..248
d.box(PNIC_X, PNIC_Y, PNIC_W, PNIC_H, PAPER2, MUTED, 1.0, r=6)
d.t(SCX, PNIC_Y + 20, "물리 NIC", 13, INK, KR, "middle", 600)
d.t(SCX, PNIC_Y + 38, "pNIC (eth0)", 11, MUTED, MONO, "middle", 400)

# 1: 외부 클라이언트 → 물리 NIC → 가상 스위치
d.arrow([(SCX, CLY + CLH), (SCX, PNIC_Y - 2)], c=INFO, m="info", sw=1.5)
d.t(SCX - 16, CLY + CLH + 18, "1", 12, INFO, MONO, "end", 600)
d.arrow([(SCX, PNIC_Y + PNIC_H), (SCX, 276 - 2)], c=INFO, m="info", sw=1.5)

# VM 3개 (왼쪽 열)
VX, VW, VBH = HOST_X + 16, 156, 52  # 576..732
v_ys = [276, 344, 412]  # stride 68, 바닥 464 < 480
vm_defs = [
    ("VNF 방화벽 VM", "소프트웨어", OK),
    ("VNF L4 LB VM", "소프트웨어", OK),
    ("앱 VM", "게스트 OS", None),
]
for y, (title, sub, c) in zip(v_ys, vm_defs):
    if c:
        d.tone(VX, y, VW, VBH, c, r=6, op="10", sw=1.0)
    else:
        d.box(VX, y, VW, VBH, PAPER2, MUTED, 1.0, r=6)
    d.t(VX + VW // 2, y + 22, title, 13, INK, KR, "middle", 600)
    d.t(VX + VW // 2, y + 43, sub, 13, c if c else MUTED, KR, "middle", 400)

# 가상 스위치 (focal 1곳)
SY, SH = v_ys[0], v_ys[2] + VBH - v_ys[0]  # 276..464 (h=188)
d.tone(SX, SY, SW, SH, ACC, r=6, op="12", sw=1.4)
d.t(SCX, SY + SH // 2 - 14, "가상", 13, INK, KR, "middle", 600)
d.t(SCX, SY + SH // 2 + 4, "스위치", 13, INK, KR, "middle", 600)
d.t(SCX, SY + SH // 2 + 24, "vswitch", 11, ACC, MONO, "middle", 500)

# vNIC 순차 경유 화살표 (2: FW 왕복 → 3: LB 왕복 → 4: 앱 전달)
gx_l = VX + VW  # 732
gx_r = SX       # 824
g_mid = (gx_l + gx_r) // 2  # 778
d.t(g_mid, SY - 18, "vNIC (공통)", 13, WARN, KR, "middle", 600)

# 2: VNF 방화벽 경유 (진입 ← / 복귀 →)
cy0 = v_ys[0] + VBH // 2  # 302
d.arrow([(gx_r, cy0 - 10), (gx_l + 2, cy0 - 10)], c=WARN, m="warn", sw=1.5)
d.t(g_mid, cy0 - 16, "2", 12, WARN, MONO, "middle", 600)
d.arrow([(gx_l, cy0 + 12), (gx_r - 2, cy0 + 12)], c=WARN, m="warn", sw=1.4, dash="4 3")

# 3: VNF L4 LB 경유 (진입 ← / 복귀 →)
cy1 = v_ys[1] + VBH // 2  # 370
d.arrow([(gx_r, cy1 - 10), (gx_l + 2, cy1 - 10)], c=WARN, m="warn", sw=1.5)
d.t(g_mid, cy1 - 16, "3", 12, WARN, MONO, "middle", 600)
d.arrow([(gx_l, cy1 + 12), (gx_r - 2, cy1 + 12)], c=WARN, m="warn", sw=1.4, dash="4 3")

# 4: 앱 VM 최종 전달 (←)
cy2 = v_ys[2] + VBH // 2  # 438
d.arrow([(gx_r, cy2), (gx_l + 2, cy2)], c=WARN, m="warn", sw=1.5)
d.t(g_mid, cy2 - 9, "4", 12, WARN, MONO, "middle", 600)

# 범례 (y=508, 바닥 여백 24px >= 16px)
d.legend(
    508,
    [
        ("제거된 박스", BAD),
        ("VNF 추가", OK),
        ("가상 스위치", ACC),
        ("외부 트래픽", INFO),
        ("vNIC 순차 경유", WARN),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.middlebox-vs-nfv-vswitch.svg"))
print("wrote:", out)
