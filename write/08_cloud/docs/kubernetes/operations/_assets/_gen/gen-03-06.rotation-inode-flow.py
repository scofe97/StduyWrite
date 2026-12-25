#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — containerd 가 기록하는 0.log(inode #101)가 containerLogMaxSize(10Mi)에 도달했을 때, kubelet 이 초과분 삭제·이전본 gzip 압축 뒤 0.log.<ts> 리네임과 CRI ReopenContainerLog 로 새 0.log(inode #102)를 열고, DaemonSet 수집기가 #101 EOF 까지 읽고 #102 로 전환하거나 지연 시 로그 유실·(deleted) FD 점유로 분기하는 흐름을 4레인 × 5단계로 보인다.
"""kubelet 로그 회전과 inode 전환 흐름 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 결정론적 격자 공식 (4레인 × 5단계, W=960)
W = 960
LABEL_W = 104
STEP_W = 168
RIGHT_PAD = 16
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

HEADER_Y = 92
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 144
LANE_H = 100
NODE_W = 148
NODE_H = 56
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 20  # 564
H = LEGEND_Y + 48  # 612
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "크기 도달", False),
    ("02", "정리·압축", False),
    ("03", "리네임·재오픈", True),
    ("04", "inode 전환", False),
    ("05", "결과", False),
]

LANES = [
    ("kubelet", "회전 관리"),
    ("런타임", "로그 파일"),
    ("수집기", "정상 전환"),
    ("수집기", "지연·누수"),
]

# nodes: (lane_idx, step_idx, title, sub, state)
NODES = [
    (0, 0, "10s 감지", "0.log >= 10Mi", "info"),
    (0, 1, "삭제·gzip", "MaxFiles-2", "info"),
    (0, 2, "rename·CRI", "ReopenLog", "focal"),
    (1, 0, "0.log 기록", "inode #101", "info"),
    (1, 2, "0.log.<ts>", "#101 비압축", "ok"),
    (1, 3, "새 0.log", "inode #102", "ok"),
    (1, 4, "#102 쓰기", "최대 5파일", "ok"),
    (2, 3, "#101 EOF", "offset 저장", "ok"),
    (2, 4, "#102 전환", "유실 없음", "ok"),
    (3, 3, "읽기 지연", "재회전·삭제", "warn"),
    (3, 4, "유실·FD 점유", "(deleted)", "bad"),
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
    "KUBERNETES · KUBELET LOG ROTATION · INODE FLOW",
    "kubelet 로그 회전과 inode 전환 흐름",
    "0.log(inode #101)가 10Mi에 도달하면 kubelet이 초과분 삭제와 이전본 gzip 압축 뒤 0.log.<ts>로 리네임하고 ReopenContainerLog로 새 0.log(inode #102)를 연다. 정상 수집기는 #101 EOF까지 읽고 #102로 전환하지만, 지연되면 회전 추월 유실이나 삭제된 파일 FD 점유((deleted))가 발생한다.",
    lead=None,
)
d.t(12, 74, "rename 과 ReopenContainerLog 로 inode 를 바꾸고, 직전 파일은 비압축으로 남겨 수집기 전환을 돕습니다", 13, MUTED, KR, "start")

# 레인 배경·구분선 (x1=16 으로 띄워 하단 범례선 x1=12 와 겹치지 않게 함)
for k in range(N_LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{ly}" width="{W - 32}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, ly, W - 16, ly, RULE, 0.8)

d.line(16, LANE_Y0 + N_LANES * LANE_H, W - 16, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# 시작 트리거 (좌측 상단 헤더 칸)
d.t(58, HEADER_Y + 28, "시작: 10Mi", 13, INFO, KR, "middle", 600)

# 단계 헤더 칩 (01~05)
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    col = ACC if is_focal else MUTED
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if is_focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, weight=600)
    fam = KR if has_kr(label) else MONO
    sz = 13 if fam == KR else 12
    fit(label, sz, STEP_W - 10)
    d.t(cx, HEADER_Y + 38, label, sz, col if is_focal else MUTED, fam, weight=600 if is_focal else 400)

# 레인 라벨
for k, (l1, l2) in enumerate(LANES):
    my = LANE_Y0 + k * LANE_H + LANE_H // 2
    f1 = KR if has_kr(l1) else MONO
    f2 = KR if has_kr(l2) else MONO
    d.t(58, my - 4, l1, 13 if f1 == KR else 12, INK, f1, weight=600)
    d.t(58, my + 16, l2, 13 if f2 == KR else 12, MUTED, f2)

# 화살표 (노드보다 먼저 그림, 100% 직각, 교차 0건)
# 1: Lane 1 Step 0 (0.log 10Mi) -> Lane 0 Step 0 (kubelet 10s 감지)
x10, y10, w10, h10 = node_rect(1, 0)
x00, y00, w00, h00 = node_rect(0, 0)
cx0 = step_cx(0)
d.arrow([(cx0, y10), (cx0, y00 + h00 + 2)], INFO, m="info", sw=1.4)
# y=244 레인 경계 아래(y=260, y10=266)에 두어 선·배경 상자 경계와 분리
d.t(cx0 + 10, y10 - 6, "1", 11, INFO, MONO, "start", 600)

# 2: Lane 0 Step 0 -> Lane 0 Step 1, 3: Lane 0 Step 1 -> Lane 0 Step 2
x01, y01, w01, h01 = node_rect(0, 1)
x02, y02, w02, h02 = node_rect(0, 2)
d.arrow([(x00 + w00, y00 + h00 // 2), (x01 - 2, y01 + h01 // 2)], INFO, m="info", sw=1.4)
d.t((x00 + w00 + x01) // 2, y00 + h00 // 2 - 9, "2", 11, INFO, MONO, "middle", 600)

d.arrow([(x01 + w01, y01 + h01 // 2), (x02 - 2, y02 + h02 // 2)], ACC, m="acc", sw=1.6)
d.t((x01 + w01 + x02) // 2, y01 + h01 // 2 - 9, "3", 11, ACC, MONO, "middle", 600)

# 4a: Lane 0 Step 2 (focal) -> Lane 1 Step 2 (0.log.<ts> 리네임)
x12, y12, w12, h12 = node_rect(1, 2)
cx2 = step_cx(2)
d.arrow([(cx2, y02 + h02), (cx2, y12 - 2)], ACC, m="acc", sw=1.6)
d.t(cx2 + 10, y12 - 6, "4a rename", 11, ACC, MONO, "start", 600)

# 4b: Lane 0 Step 2 (focal) -> 빈 셀 (0,3) 경유 -> Lane 1 Step 3 (CRI ReopenContainerLog -> 새 0.log #102)
x13, y13, w13, h13 = node_rect(1, 3)
x14, y14, w14, h14 = node_rect(1, 4)
cx3 = step_cx(3)
d.arrow([(x02 + w02, y02 + h02 // 2), (cx3, y02 + h02 // 2), (cx3, y13 - 2)], OK, m="ok", sw=1.5)
d.t((x02 + w02 + cx3) // 2, y02 + h02 // 2 - 9, "4b Reopen", 11, OK, MONO, "middle", 600)

# Lane 1 Step 3 -> Lane 1 Step 4 (#102 쓰기 지속)
d.arrow([(x13 + w13, y13 + h13 // 2), (x14 - 2, y14 + h14 // 2)], OK, m="ok", sw=1.4)

# 5a: Lane 1 Step 2 -> Lane 2 Step 3 -> Lane 2 Step 4 (정상 EOF 후 #102 전환)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)
d.arrow([(cx2, y12 + h12), (cx2, y23 + h23 // 2), (x23 - 2, y23 + h23 // 2)], OK, m="ok", sw=1.5)
d.t(cx2 + 10, y23 + h23 // 2 - 10, "5a 정상", 13, OK, KR, "start", 600)
d.arrow([(x23 + w23, y23 + h23 // 2), (x24 - 2, y24 + h24 // 2)], OK, m="ok", sw=1.4)

# 5b: Lane 1 Step 2 -> Lane 3 Step 3 -> Lane 3 Step 4 (지연 -> 유실·FD 점유)
x33, y33, w33, h33 = node_rect(3, 3)
x34, y34, w34, h34 = node_rect(3, 4)
d.arrow([(cx2, y23 + h23 // 2), (cx2, y33 + h33 // 2), (x33 - 2, y33 + h33 // 2)], WARN, m="warn", sw=1.5, dash="4 3")
d.t(cx2 + 10, y33 + h33 // 2 - 10, "5b 지연", 13, WARN, KR, "start", 600)
d.arrow([(x33 + w33, y33 + h33 // 2), (x34 - 2, y34 + h34 // 2)], BAD, m="bad", sw=1.5)

# 노드 카드
STATE_STYLE = {
    "focal": (ACC, "1F", 1.6),
    "info": (INFO, "12", 1.1),
    "ok": (OK, "12", 1.1),
    "warn": (WARN, "12", 1.1),
    "bad": (BAD, "14", 1.2),
}

for lane, step, title, sub, st in NODES:
    nx, ny, nw, nh = node_rect(lane, step)
    cx = nx + nw // 2
    col, op, sw = STATE_STYLE[st]
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)

    ft = KR if has_kr(title) else MONO
    fs = KR if has_kr(sub) else MONO
    t_sz = 13 if ft == KR else 12
    s_sz = 13 if fs == KR else 11.5
    fit(title, t_sz, nw - 10)
    fit(sub, s_sz, nw - 10)
    d.t(cx, ny + 23, title, t_sz, col if st in ("focal", "bad") else INK, ft, weight=600)
    d.t(cx, ny + 44, sub, s_sz, MUTED, fs)

# 커스텀 범례 (13px, 하단 여유 >= 24px)
d.line(12, LEGEND_Y, W - 48, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 92
for lab, c in [
    ("회전 핵심", ACC),
    ("감지·정리", INFO),
    ("정상 전환", OK),
    ("수집 지연", WARN),
    ("유실·FD 점유", BAD),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 36 + int(text_w(lab, 13))

out = ASSETS / "03-06.rotation-inode-flow.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
