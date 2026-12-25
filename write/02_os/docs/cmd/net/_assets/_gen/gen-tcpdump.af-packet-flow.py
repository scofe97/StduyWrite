# 사실 출처: Linux v6.8 net/core/dev.c (__netif_receive_skb_core, ptype_all, __dev_queue_xmit, dev_queue_xmit_nit), net/ipv4/ip_input.c (NF_INET_PRE_ROUTING, NF_INET_LOCAL_IN), net/ipv4/ip_output.c (NF_INET_LOCAL_OUT, NF_INET_POST_ROUTING)
# 타입 스펙: type-data-flow
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, ".")
if "dd" not in sys.modules:
    _local = Path(__file__).resolve().parent.parent / "dd.py"
    _fallback = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _src = _local if _local.is_file() else _fallback
    _spec = importlib.util.spec_from_file_location("dd", _src)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    sys.modules["dd"] = _mod

from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 1000, 544
LABEL_W = 100
N_STEPS = 6
N_LANES = 3
STEP_W = 148
NODE_W = 124
NODE_H = 68
Y_STEP = 96
HEADER_H = 40
Y_LANES = Y_STEP + HEADER_H  # 136
LANE_H = 116
Y_END = Y_LANES + N_LANES * LANE_H  # 484


def cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_y(k):
    return Y_LANES + k * LANE_H


def node_xy(k, j):
    return cx(j) - NODE_W // 2, lane_y(k) + (LANE_H - NODE_H) // 2


d = D(
    W,
    H,
    "LINUX AF_PACKET · DATA FLOW",
    "수신·송신 경로에서 tcpdump 캡처 시점 비대칭",
    "Linux 커널 수신 경로에서는 ptype_all(AF_PACKET) 탭이 Netfilter PREROUTING과 INPUT보다 먼저 동작해 iptables INPUT DROP 패킷도 tcpdump에 캡처되고, 송신 경로에서는 Netfilter OUTPUT과 POSTROUTING을 통과한 패킷만 dev_queue_xmit과 ptype_all 탭을 거쳐 캡처된다.",
    lead="수신은 방화벽(INPUT)보다 먼저, 송신은 방화벽(OUTPUT) 통과 뒤에 ptype_all 탭을 지납니다",
)

# 1. 단계 헤더 (01~06)
steps = [
    ("01", "START", False),
    ("02", "SKB / OUTPUT", False),
    ("03", "RX TAP / POST", True),
    ("04", "PRE / XMIT", False),
    ("05", "INPUT / TX TAP", False),
    ("06", "NIC OUT", False),
]
for j, (num, lab, focal) in enumerate(steps):
    x = cx(j)
    col = ACC if focal else MUTED
    d.o.append(
        f'<rect x="{x - 20}" y="{Y_STEP + 2}" width="40" height="16" rx="8" '
        f'fill="{col}22" stroke="{col}" stroke-width="1.0"/>'
    )
    d.t(x, Y_STEP + 14, num, 10, col, MONO, "middle", 600)
    d.t(x, Y_STEP + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 구분선
lanes = [
    ("수신 (RX)", "NIC → 방화벽", INFO),
    ("tcpdump", "유저공간 캡처", OK),
    ("송신 (TX)", "소켓 → NIC", INFO),
]
for k, (name, sub, col) in enumerate(lanes):
    ly = lane_y(k)
    if k == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" '
            f'height="{LANE_H}" fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 12, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + LANE_H // 2 - 4, name, 13, col, KR, "middle", 600)
    d.t(LABEL_W // 2, ly + LANE_H // 2 + 16, sub, 12, MUTED, KR, "middle")

d.line(16, Y_END, W - 12, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_STEP, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 배치 (z-order)
rx_my = lane_y(0) + LANE_H // 2
tx_my = lane_y(2) + LANE_H // 2

# 수신 경로 (R1, R2, R4, R5)
for j, lbl, col, mk in [
    (0, "R1", INFO, "info"),
    (1, "R2", INFO, "info"),
    (2, "R4", INFO, "info"),
    (3, "R5", BAD, "bad"),
]:
    x1 = cx(j) + NODE_W // 2
    x2 = cx(j + 1) - NODE_W // 2
    d.arrow([(x1, rx_my), (x2, rx_my)], col, mk, sw=1.4)
    d.t((x1 + x2) // 2, rx_my - 8, lbl, 11, col, MONO, "middle", 600)

# 수신 AF_PACKET 탭 -> tcpdump (R3, Focal)
rx_tap_x = cx(2)
rx_tap_y1 = lane_y(0) + (LANE_H + NODE_H) // 2
rx_tap_y2 = lane_y(1) + (LANE_H - NODE_H) // 2
d.arrow([(rx_tap_x, rx_tap_y1), (rx_tap_x, rx_tap_y2)], ACC, "acc", sw=1.6)
d.t(rx_tap_x + 16, rx_tap_y1 + 16, "R3 먼저 복사", 13, ACC, KR, "start", 600)

# 송신 경로 (T1, T2, T3, T4, T6)
for j, lbl, col, mk in [
    (0, "T1", INFO, "info"),
    (1, "T2", OK, "ok"),
    (2, "T3", OK, "ok"),
    (3, "T4", INFO, "info"),
    (4, "T6", INFO, "info"),
]:
    x1 = cx(j) + NODE_W // 2
    x2 = cx(j + 1) - NODE_W // 2
    d.arrow([(x1, tx_my), (x2, tx_my)], col, mk, sw=1.4)
    d.t((x1 + x2) // 2, tx_my - 8, lbl, 11, col, MONO, "middle", 600)

# 송신 AF_PACKET 탭 -> tcpdump (T5)
tx_tap_x = cx(4)
tx_tap_y1 = lane_y(2) + (LANE_H - NODE_H) // 2
tx_tap_y2 = lane_y(1) + (LANE_H + NODE_H) // 2
d.arrow([(tx_tap_x, tx_tap_y1), (tx_tap_x, tx_tap_y2)], OK, "ok", sw=1.4)
d.t(tx_tap_x + 16, tx_tap_y1 - 8, "T5 통과분만", 13, OK, KR, "start", 600)

# 4. 노드 배치
def draw_node(k, j, lines, kind="info"):
    x, y = node_xy(k, j)
    mx = cx(j)
    if kind == "focal":
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.4)
    elif kind == "bad":
        d.tone(x, y, NODE_W, NODE_H, BAD, r=6, op="14", sw=1.2)
    elif kind == "ok":
        d.tone(x, y, NODE_W, NODE_H, OK, r=6, op="14", sw=1.1)
    else:
        d.box(x, y, NODE_W, NODE_H, fill=PAPER2, stroke=RULE, sw=0.9, r=6)

    if len(lines) == 2:
        ys = [y + 28, y + 50]
    else:
        ys = [y + 21, y + 39, y + 57]
    for (txt, sz, col, fam, wt), ly in zip(lines, ys):
        d.t(mx, ly, txt, sz, col, fam, "middle", wt)


# Lane 0: RX
draw_node(0, 0, [
    ("eth0 · 드라이버", 13, INK, KR, 600),
    ("시작: SYN 수신", 13, MUTED, KR, 400),
], "info")

draw_node(0, 1, [
    ("netif_receive_skb", 10.5, INK, MONO, 600),
    ("커널 수신 진입", 13, MUTED, KR, 400),
], "info")

draw_node(0, 2, [
    ("ptype_all 탭", 13, ACC, KR, 600),
    ("AF_PACKET", 11, INK, MONO, 600),
    ("방화벽 전 복사", 13, MUTED, KR, 400),
], "focal")

draw_node(0, 3, [
    ("Netfilter", 11, INFO, MONO, 600),
    ("PREROUTING", 10.5, INK, MONO, 600),
    ("라우팅 판정 전", 13, MUTED, KR, 400),
], "info")

draw_node(0, 4, [
    ("Netfilter", 11, BAD, MONO, 600),
    ("INPUT", 11, INK, MONO, 600),
    ("iptables DROP", 10.5, MUTED, MONO, 400),
], "bad")

# Lane 1: tcpdump 관측
draw_node(1, 2, [
    ("tcpdump 관측", 13, OK, KR, 600),
    ("DROP 전 [S] 캡처", 12, INK, KR, 400),
], "ok")

draw_node(1, 4, [
    ("tcpdump 관측", 13, OK, KR, 600),
    ("통과 패킷만 캡처", 13, INK, KR, 400),
], "ok")

# Lane 2: TX
draw_node(2, 0, [
    ("로컬 소켓", 13, INK, KR, 600),
    ("시작: 응답 송신", 13, MUTED, KR, 400),
], "info")

draw_node(2, 1, [
    ("Netfilter", 11, BAD, MONO, 600),
    ("OUTPUT", 11, INK, MONO, 600),
    ("iptables DROP", 10.5, MUTED, MONO, 400),
], "bad")

draw_node(2, 2, [
    ("Netfilter", 11, INFO, MONO, 600),
    ("POSTROUTING", 10.5, INK, MONO, 600),
    ("송신 후처리", 13, MUTED, KR, 400),
], "info")

draw_node(2, 3, [
    ("dev_queue_xmit", 10.5, INK, MONO, 600),
    ("통과 시만 진입", 13, MUTED, KR, 400),
], "info")

draw_node(2, 4, [
    ("ptype_all 탭", 13, OK, KR, 600),
    ("AF_PACKET", 11, INK, MONO, 600),
    ("dev_queue_xmit_nit", 10, MUTED, MONO, 400),
], "ok")

draw_node(2, 5, [
    ("드라이버 · eth0", 13, INK, KR, 600),
    ("NIC 송신 링", 13, MUTED, KR, 400),
], "info")

# 5. 범례
d.legend(500, [
    ("기본 패킷 경로", INFO),
    ("수신 탭 (Focal)", ACC),
    ("방화벽 DROP", BAD),
    ("tcpdump · 통과 탭", OK),
])

out = Path(__file__).resolve().parent.parent / "tcpdump.af-packet-flow.svg"
d.save(str(out))
print(f"saved: {out}")
