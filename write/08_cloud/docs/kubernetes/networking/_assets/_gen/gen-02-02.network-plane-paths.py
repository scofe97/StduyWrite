#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 서비스망(eth2·192.0.2.0/24)·관리망(eth0·10.0.1.0/24)·스토리지망(eth1·10.0.2.0/24) 3평면에서 외부 진입(443)→CNI가 고른 NIC의 워커 Pod, Octavia VIP(6443)→kube-apiserver(focal, eth0)→로컬 etcd(127.0.0.1:2379, 피어간 eth0 2380)·kubelet(10250), 워커 CSI→NFS(2049)·iSCSI(3260) 통신 경로와 NIC 바인딩을 3레인 × 4단계로 보인다.
"""클러스터 망 분리(서비스망·관리망·스토리지망)와 컴포넌트별 통신 경로 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

# 결정론적 격자 공식 (3레인 × 4단계, W=960)
W = 960
LABEL_W = 132
STEP_W = 202
RIGHT_PAD = 20
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

HEADER_Y = 92
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 144
LANE_H = 144
NODE_W = 166
NODE_H = 96
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 16  # 592
H = LEGEND_Y + 48  # 640
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "요청 발신", False),
    ("02", "진입 · 경유", False),
    ("03", "노드 처리 · 바인딩", True),
    ("04", "대상 · 포트", False),
]

LANES = [
    ("서비스망", "eth2", "192.0.2.0/24"),
    ("관리망", "eth0", "10.0.1.0/24"),
    ("스토리지망", "eth1", "10.0.2.0/24"),
]

# nodes: (lane, step, title, line1, line2, state)
NODES = [
    (0, 0, "외부 클라이언트", "HTTPS 443", "서비스 요청", "info"),
    (0, 1, "Ingress · 외부 LB", "192.0.2.50:443", "eth2 수신", "info"),
    (0, 2, "워커 Pod", "CNI 가 고른 NIC", "서비스 트래픽", "ok"),
    # (0, 3) 빈 셀 — 서비스 트래픽은 etcd·스토리지 백엔드에 직접 닿지 않음
    (1, 0, "kubectl · 워커", "k8s-api FQDN", "TCP 6443", "info"),
    (1, 1, "Octavia VIP", "10.0.1.10:6443", "eth0 관리망 LB", "info"),
    (1, 2, "kube-apiserver", "eth0 10.0.1.11:6443", "--advertise · --bind", "focal"),
    # (1, 3) etcd + kubelet 2단 상자로 별도 배치
    # (2, 0) 빈 셀 — 외부 클라이언트가 스토리지망에 직접 진입하지 않음
    (2, 1, "워커 Pod I/O", "PVC 읽기·쓰기", "대용량 전송", "warn"),
    (2, 2, "CSI 마운트 · 커널", "eth1 10.0.2.21", "스토리지 라우팅", "warn"),
    (2, 3, "NFS · iSCSI 서버", "10.0.2.50:2049", "iSCSI 3260", "warn"),
]


def has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def node_rect(lane, step):
    x = step_cx(step) - NODE_W // 2
    y = LANE_Y0 + lane * LANE_H + (LANE_H - NODE_H) // 2
    return x, y, NODE_W, NODE_H


d = D(
    W,
    H,
    "KUBERNETES · NETWORK PLANE SEPARATION",
    "서비스망·관리망·스토리지망 분리와 컴포넌트별 통신 경로",
    "서비스망(eth2·192.0.2.0/24), 관리망(eth0·10.0.1.0/24), 스토리지망(eth1·10.0.2.0/24)을 NIC와 라우팅으로 분리했을 때 외부 443 트래픽이 CNI가 고른 NIC의 Pod로 가는 경로, Octavia VIP 6443을 거쳐 kube-apiserver(eth0)에서 로컬 etcd(127.0.0.1:2379, 피어간 eth0 2380)와 kubelet(10250)으로 가는 제어 경로, 워커 CSI에서 NFS(2049)·iSCSI(3260)로 가는 스토리지 경로를 대조한다.",
    lead=None,
)
d.t(
    12,
    74,
    "컨트롤 플레인(6443·2379/2380·10250)을 관리망 eth0에 고정하고 스토리지 I/O(2049·3260)를 eth1로 분리합니다",
    13,
    MUTED,
    KR,
    "start",
)

# 레인 배경·구분선 (x1=16으로 시작해 legend 구분선 x1=12 패턴과 분리)
for k in range(N_LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{ly}" width="{W - 32}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, ly, W - 16, ly, RULE, 0.8)

d.line(16, LANE_Y0 + N_LANES * LANE_H, W - 16, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# 시작 트리거
fit("시작: 망별 요청", 13, LABEL_W - 16)
d.t(16 + (LABEL_W - 16) // 2, HEADER_Y + 28, "시작: 망별 요청", 13, INFO, KR, "middle", 600)

# 단계 헤더 칩 (01~04)
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    col = ACC if is_focal else MUTED
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if is_focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, weight=600)
    fit(label, 13, STEP_W - 12)
    d.t(cx, HEADER_Y + 38, label, 13, col if is_focal else MUTED, KR, weight=600 if is_focal else 400)

# 레인 이름 (평면 · NIC · 대역)
for k, (l1, nic, l2) in enumerate(LANES):
    my = LANE_Y0 + k * LANE_H + LANE_H // 2
    cx = 16 + (LABEL_W - 16) // 2
    fit(l1, 13, LABEL_W - 20)
    fit(nic, 11, LABEL_W - 20)
    fit(l2, 11, LABEL_W - 20)
    d.t(cx, my - 14, l1, 13, INK, KR, weight=600)
    d.t(cx, my + 4, nic, 11, INFO if k == 1 else MUTED, MONO, weight=600 if k == 1 else 400)
    d.t(cx, my + 20, l2, 11, MUTED, MONO)


# 화살표 (노드보다 먼저 그림, 100% 직각 수평)
def h_arrow(lane, s_from, s_to, label, col, marker):
    x1, y1, w1, h1 = node_rect(lane, s_from)
    x2, y2, w2, h2 = node_rect(lane, s_to)
    my = y1 + h1 // 2
    sx = x1 + w1
    ex = x2 - 2
    d.arrow([(sx, my), (ex, my)], col, m=marker, sw=1.6 if col == ACC else 1.4)
    d.t((sx + ex) // 2, my - 10, label, 11, col, MONO, "middle", 600)


# Lane 0: 서비스망 (A1, A2)
h_arrow(0, 0, 1, "A1", INFO, "info")
h_arrow(0, 1, 2, "A2", OK, "ok")

# Lane 1: 관리망 (B1, B2 focal, B3a, B3b)
h_arrow(1, 0, 1, "B1", INFO, "info")
h_arrow(1, 1, 2, "B2", ACC, "acc")

x12, y12, w12, h12 = node_rect(1, 2)
x13, _, w13, _ = node_rect(1, 3)
S_TOP_Y = LANE_Y0 + 1 * LANE_H + 12  # 300
H_TOP = 68
STACK_GAP = 8
S_BOT_Y = S_TOP_Y + H_TOP + STACK_GAP  # 376
H_BOT = 48
s_top_my = S_TOP_Y + 36  # 336 (로컬 127.0.0.1:2379 높이)
s_bot_my = S_BOT_Y + H_BOT // 2  # 400

d.arrow([(x12 + w12, s_top_my), (x13 - 2, s_top_my)], OK, m="ok", sw=1.4)
d.t((x12 + w12 + x13) // 2, s_top_my - 9, "B3a", 11, OK, MONO, "middle", 600)

d.arrow([(x12 + w12, s_bot_my), (x13 - 2, s_bot_my)], OK, m="ok", sw=1.4)
d.t((x12 + w12 + x13) // 2, s_bot_my - 9, "B3b", 11, OK, MONO, "middle", 600)

# Lane 2: 스토리지망 (C1, C2)
h_arrow(2, 1, 2, "C1", WARN, "warn")
h_arrow(2, 2, 3, "C2", WARN, "warn")

# 노드 상자
STATE_STYLE = {
    "focal": (ACC, "1F", 1.6),
    "info": (INFO, "12", 1.1),
    "ok": (OK, "12", 1.1),
    "warn": (WARN, "12", 1.1),
}

for lane, step, title, l1, l2, st in NODES:
    nx, ny, nw, nh = node_rect(lane, step)
    cx = nx + nw // 2
    col, op, sw = STATE_STYLE[st]
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)

    ft = KR if has_kr(title) else MONO
    f1 = KR if has_kr(l1) else MONO
    f2 = KR if has_kr(l2) else MONO
    ts = 13 if ft == KR else 12
    s1 = 13 if f1 == KR else 12
    s2 = 13 if f2 == KR else 11.5
    fit(title, ts, nw - 10)
    fit(l1, s1, nw - 10)
    fit(l2, s2, nw - 10)
    d.t(cx, ny + 28, title, ts, col if st == "focal" else INK, ft, weight=600)
    d.t(cx, ny + 54, l1, s1, INK if st == "focal" else MUTED, f1)
    d.t(cx, ny + 78, l2, s2, col if st == "focal" else MUTED, f2, weight=600 if st == "focal" else 400)

# Lane 1 Step 3: etcd (로컬 2379 · 피어간 2380 분리) + kubelet 2단 상자
cx13 = x13 + w13 // 2
col_ok, op_ok, sw_ok = STATE_STYLE["ok"]

d.o.append(f'<rect x="{x13}" y="{S_TOP_Y}" width="{w13}" height="{H_TOP}" rx="6" fill="{PAPER}"/>')
d.tone(x13, S_TOP_Y, w13, H_TOP, col_ok, r=6, op=op_ok, sw=sw_ok)
fit("etcd (stacked)", 13, w13 - 10)
fit("로컬 127.0.0.1:2379", 13, w13 - 10)
fit("피어간 eth0 :2380", 13, w13 - 10)
d.t(cx13, S_TOP_Y + 19, "etcd (stacked)", 13, INK, KR, weight=600)
d.t(cx13, S_TOP_Y + 40, "로컬 127.0.0.1:2379", 13, INK, KR)
d.t(cx13, S_TOP_Y + 59, "피어간 eth0 :2380", 13, MUTED, KR)

d.o.append(f'<rect x="{x13}" y="{S_BOT_Y}" width="{w13}" height="{H_BOT}" rx="6" fill="{PAPER}"/>')
d.tone(x13, S_BOT_Y, w13, H_BOT, col_ok, r=6, op=op_ok, sw=sw_ok)
fit("워커 kubelet", 13, w13 - 10)
fit("eth0 10.0.1.21:10250", 11.5, w13 - 10)
d.t(cx13, S_BOT_Y + 20, "워커 kubelet", 13, INK, KR, weight=600)
d.t(cx13, S_BOT_Y + 39, "eth0 10.0.1.21:10250", 11.5, MUTED, MONO)

# 범례 (13px, 하단 여유 640 - (592 + 22) = 26px >= 16px)
d.line(12, LEGEND_Y, W - 24, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 96
for lab, c in [
    ("컨트롤 플레인 핵심", ACC),
    ("진입 · 중계", INFO),
    ("정상 도달 (분리)", OK),
    ("스토리지 I/O 격리", WARN),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 40 + int(text_w(lab, 13))

out = ASSETS / "02-02.network-plane-paths.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
