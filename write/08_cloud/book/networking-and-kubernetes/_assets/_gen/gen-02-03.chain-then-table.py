# 02-03.chain-then-table — 훅 5개마다 등록된 테이블과 실제 커널 우선순위 순서를 보인다
# 본문 요구: 실행은 훅에 등록된 처리가 우선순위 정수 순(-300→-150→-100→0→50→100)으로 돈다.
#           INPUT 은 Mangle(-150)→Filter(0)·Security(50)→NAT SNAT(+100) 순서다.
#           PREROUTING 뒤 라우팅 결정에서 INPUT(로컬행)과 FORWARD(전달행)로 갈리고,
#           로컬 발신은 OUTPUT 에서 시작해 POSTROUTING 으로 합류한다.
# 타입 스펙: type-swimlane — 레인 = 훅 5개, 열 = 커널 우선순위 순 테이블 슬롯 5개.
#           라우팅 결정 분기 띠에 focal 1곳을 건다.
import sys; sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, PAPER2, INFO, KR, MONO

W, H = 1000, 888
CW, CH, GAP, STRIDE = 132, 52, 20, 152
CX = [256 + i * STRIDE for i in range(5)]          # 256 408 560 712 864 (모두 4의 배수)
LANE_X, LANE_W, LANE_H = 20, 924, 100              # 우측 끝 944, 우측 전달행 통로 x=972 여유

d = D(W, H, "IPTABLES · HOOKS AND KERNEL PRIORITY ORDER",
      "훅 5개마다 등록된 테이블과 커널 우선순위 순서가 다르다",
      "레인 하나가 훅 하나이고 열은 커널 우선순위(-300~+100) 오름차순이다. "
      "INPUT 은 Mangle→Filter·Security→NAT(SNAT +100) 순으로 돌고, "
      "라우팅 결정에서 INPUT 과 FORWARD 로 갈리며 로컬 발신은 OUTPUT 에서 POSTROUTING 으로 이어진다.",
      lead="열 = 커널 우선순위 오름차순 (-300 → +100) · 점선 = 미등록 · 칸마다 별개 체인")

# 열 머리 — 우선순위 오름차순 5슬롯
COLS = [
    ("Raw", "-300"),
    ("Mangle", "-150"),
    ("NAT (DNAT)", "-100"),
    ("Filter · Sec", "0 · +50"),
    ("NAT (SNAT)", "+100"),
]
for cx, (nm, prio) in zip(CX, COLS):
    d.t(cx, 112, nm, 13, INK, MONO, "middle", 600)
    d.t(cx, 130, prio, 12, SOFT, MONO)


def lane(y, name, sub, hook):
    d.box(LANE_X, y, LANE_W, LANE_H, PAPER2, RULE, 1.0, 8)
    d.t(36, y + 32, name, 13, INK, MONO, "start", 600)
    d.t(36, y + 54, ddx.fit(sub, 13, 144, sub), 13, MUTED, KR, "start")
    d.t(36, y + 76, hook, 11, INFO, MONO, "start")


def cell(cx, cy, title, sub, kind="has"):
    x, y = cx - CW // 2, cy - CH // 2
    if kind == "ghost":
        d.o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="6" fill="none" '
                   f'stroke="{SOFT}" stroke-width="0.9" stroke-dasharray="5 5"/>')
        d.t(cx, cy + 4, "미등록", 13, SOFT, KR)
        return
    if kind == "act":
        d.o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="6" '
                   f'fill="{INFO}14" stroke="{INFO}" stroke-width="1.4"/>')
        tc, sc = INFO, INFO
    else:
        d.box(x, y, CW, CH, PAPER2, INFO, 1.0, 6)
        tc, sc = INFO, MUTED
    d.t(cx, cy - 4, title, 12, tc, MONO, "middle", 600)
    d.t(cx, cy + 15, ddx.fit(sub, 13, CW - 12, sub), 13, sc, KR)


def link_cols(lane_y, cy, present):
    """등록된 열만 왼쪽→오른쪽 우선순위 순으로 잇는다. 인접하면 수평선, 건너뛰면 상단 통로로 우회."""
    top_y = lane_y + 14
    box_top = cy - CH // 2
    for a, b in zip(present, present[1:]):
        if b == a + 1:
            d.path(f"M {CX[a] + CW // 2 + 4} {cy} L {CX[b] - CW // 2 - 6} {cy}", MUTED, 1.3, m="ar")
        else:
            d.path(f"M {CX[a]} {box_top} L {CX[a]} {top_y} L {CX[b]} {top_y} L {CX[b]} {box_top - 4}",
                   MUTED, 1.3, m="ar")


# 레인 y 좌표 (모두 4의 배수)
Y_PRE = 144
Y_RTD = 264          # 라우팅 결정 focal 띠 (높이 64 → 328)
Y_IN  = 356
Y_FWD = 472
Y_OUT = 588
Y_POS = 704

# 레인 배경 먼저 깔기
lane(Y_PRE, "PREROUTING", "수신 · 라우팅 전", "NF_IP_PRE_ROUTING")
lane(Y_IN,  "INPUT", "목적지 = 이 호스트", "NF_IP_LOCAL_IN")
lane(Y_FWD, "FORWARD", "목적지 = 다른 호스트", "NF_IP_FORWARD")
lane(Y_OUT, "OUTPUT", "로컬 프로세스 발신", "NF_IP_LOCAL_OUT")
lane(Y_POS, "POSTROUTING", "송신 · 나가기 직전", "NF_IP_POST_ROUTING")

# 1. PREROUTING
cy = Y_PRE + 60
cell(CX[0], cy, "Raw", "추적 제외")
cell(CX[1], cy, "Mangle", "헤더·표식")
cell(CX[2], cy, "NAT DNAT", "목적지 교체", "act")
cell(CX[3], cy, "", "", "ghost")
cell(CX[4], cy, "", "", "ghost")
link_cols(Y_PRE, cy, [0, 1, 2])

# 라우팅 결정 focal 띠
d.path(f"M {CX[2]} {Y_PRE + LANE_H} L {CX[2]} {Y_RTD - 4}", ACC, 1.6, m="acc")
d.o.append(f'<rect x="{LANE_X}" y="{Y_RTD}" width="{LANE_W}" height="64" rx="8" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(36, Y_RTD + 26, "라우팅 결정 (분기)", 13, ACC, KR, "start", 600)
d.t(36, Y_RTD + 48, "DNAT 후 바뀐 목적지로 경로 조회", 13, MUTED, KR, "start")
d.t(CX[1], Y_RTD + 48, "로컬행 ↓", 13, ACC, KR, "middle", 600)
d.t(LANE_X + LANE_W - 16, Y_RTD + 36, "전달행 →", 13, ACC, KR, "end", 600)

# 분기 화살표 1: 로컬행 → INPUT
d.path(f"M {CX[1]} {Y_RTD + 64} L {CX[1]} {Y_IN - 4}", ACC, 1.6, m="acc")
# 분기 화살표 2: 전달행 → 우측 통로(x=972) → FORWARD
d.path(f"M {LANE_X + LANE_W} {Y_RTD + 32} L 972 {Y_RTD + 32} L 972 {Y_FWD + 50} L {LANE_X + LANE_W + 4} {Y_FWD + 50}",
       ACC, 1.6, m="acc")

# 2. INPUT — Mangle(-150) → Filter(0)·Sec(50) → NAT SNAT(+100)
cy = Y_IN + 60
cell(CX[0], cy, "", "", "ghost")
cell(CX[1], cy, "Mangle", "헤더·표식")
cell(CX[2], cy, "", "", "ghost")
cell(CX[3], cy, "Filter·Sec", "수락·거부", "act")
cell(CX[4], cy, "NAT SNAT", "출발지 (+100)", "act")
link_cols(Y_IN, cy, [1, 3, 4])

# 3. FORWARD — Mangle → Filter·Sec
cy = Y_FWD + 60
cell(CX[0], cy, "", "", "ghost")
cell(CX[1], cy, "Mangle", "헤더·표식")
cell(CX[2], cy, "", "", "ghost")
cell(CX[3], cy, "Filter·Sec", "수락·거부", "act")
cell(CX[4], cy, "", "", "ghost")
link_cols(Y_FWD, cy, [1, 3])
# FORWARD → 우측 통로(x=972) → POSTROUTING
d.path(f"M {LANE_X + LANE_W} {Y_FWD + 72} L 972 {Y_FWD + 72} L 972 {Y_POS + 50} L {LANE_X + LANE_W + 4} {Y_POS + 50}",
       MUTED, 1.5, m="ar")

# 4. OUTPUT — 로컬 프로세스 발신: Raw → Mangle → NAT DNAT(재라우팅) → Filter·Sec
cy = Y_OUT + 60
cell(CX[0], cy, "Raw", "추적 제외")
cell(CX[1], cy, "Mangle", "헤더·표식")
cell(CX[2], cy, "NAT DNAT", "교체·재라우팅", "act")
cell(CX[3], cy, "Filter·Sec", "수락·거부", "act")
cell(CX[4], cy, "", "", "ghost")
link_cols(Y_OUT, cy, [0, 1, 2, 3])
# OUTPUT → POSTROUTING
d.path(f"M {CX[3]} {Y_OUT + LANE_H} L {CX[3]} {Y_POS - 4}", MUTED, 1.5, m="ar")

# 5. POSTROUTING — Mangle → NAT SNAT
cy = Y_POS + 60
cell(CX[0], cy, "", "", "ghost")
cell(CX[1], cy, "Mangle", "헤더·표식")
cell(CX[2], cy, "", "", "ghost")
cell(CX[3], cy, "", "", "ghost")
cell(CX[4], cy, "NAT SNAT", "MASQUERADE", "act")
link_cols(Y_POS, cy, [1, 4])

d.legend(832, [("이 훅에 등록된 테이블", INFO), ("미등록 테이블", SOFT), ("라우팅 분기", ACC)])
d.save("02-03.chain-then-table.svg")
print("ok chain-then-table")
