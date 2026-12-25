#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — kubelet 이 10s 주기 Stat 폴링(1 Stat)으로 0.log(inode #101)의 10Mi 도달을 감지하고, 초과분 삭제(MaxFiles-2 유지)·이전본 gzip 압축(2) 뒤 rotateLatestLog(3)에서 먼저 0.log.<ts> 로 리네임(4a 먼저)하고 직후 CRI ReopenContainerLog(4b)로 새 0.log(inode #102)를 열어 쓰기를 이어가며(5), 정상 수집기가 #101 EOF 까지 읽고(5a 정상) #102 로 전환(6a)하거나 지연 수집기가 재회전·삭제에 추월당해(5b 지연) 유실 및 #101 (deleted) 공간 미회수(6b)로 갈리는 흐름을 4레인 × 5단계로 보인다.
"""kubelet 로그 회전과 inode 전환 흐름 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 결정론적 격자 공식 (4레인 × 5단계, W=988)
W = 988
LABEL_W = 96
STEP_W = 176
RIGHT_PAD = 12
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

HEADER_Y = 92
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 144
LANE_H = 112
NODE_W = 144
NODE_H = 60
NODE_H_TALL = 76
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 20  # 612
H = LEGEND_Y + 48  # 660
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "크기 감지", False),
    ("02", "정리·압축", False),
    ("03", "이름 변경", False),
    ("04", "재오픈·수집", True),
    ("05", "전환·결과", False),
]

LANES = [
    ("kubelet", "회전 관리"),
    ("런타임", "로그 파일"),
    ("수집기", "정상 전환"),
    ("수집기", "지연·누수"),
]

# nodes: (lane_idx, step_idx, title, subs, state)
NODES = [
    (0, 0, "10s 주기 감시", ["Stat 크기 확인"], "info"),
    (1, 0, "0.log >= 10Mi", ["inode #101"], "info"),
    (0, 1, "초과 삭제·gzip", ["MaxFiles-2 유지"], "info"),
    (0, 2, "rotateLatestLog", ["rename 먼저"], "info"),
    (1, 2, "0.log.<ts>", ["#101 비압축"], "info"),
    (0, 3, "CRI 호출", ["ReopenContainerLog"], "focal"),
    (1, 3, "새 0.log", ["inode #102"], "ok"),
    (1, 4, "#102 쓰기", ["최대 5파일"], "ok"),
    (2, 3, "#101 EOF 읽기", ["offset 저장"], "ok"),
    (2, 4, "#102 전환", ["유실 없음"], "ok"),
    (3, 3, "읽기 지연", ["재회전·삭제 추월"], "warn"),
    (3, 4, "유실 · 공간 미회수", ["#101 (deleted)", "FD 점유 지속"], "bad"),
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


def node_rect(lane, step, tall=False):
    nh = NODE_H_TALL if tall else NODE_H
    x = step_cx(step) - NODE_W // 2
    y = LANE_Y0 + lane * LANE_H + (LANE_H - nh) // 2
    return x, y, NODE_W, nh


d = D(
    W,
    H,
    "KUBERNETES · KUBELET LOG ROTATION · INODE FLOW",
    "kubelet 로그 회전과 inode 전환 흐름",
    "kubelet이 10s 주기 Stat 폴링(1 Stat)으로 0.log(inode #101)의 10Mi 도달을 감지하면 초과 삭제(MaxFiles-2 유지)와 이전본 gzip 압축(2) 뒤 rotateLatestLog(3)에서 먼저 0.log.<ts>(#101 비압축)로 리네임(4a 먼저)하고 직후 ReopenContainerLog(4b)로 새 0.log(inode #102)를 열어 쓰기를 이어간다(5). 정상 수집기는 #101 EOF까지 읽고(5a 정상) #102로 전환하지만(6a), 지연되면 재회전·삭제 추월(5b 지연)로 로그 유실이나 #101 (deleted) FD 점유·공간 미회수(6b)가 발생한다.",
    lead=None,
)
d.t(12, 74, "rename(먼저)과 ReopenContainerLog(직후)로 inode 를 바꾸고, 직전 파일은 비압축으로 남겨 수집기 전환을 돕습니다", 13, MUTED, KR, "start")

# 레인 배경·구분선 (x1=16 으로 띄워 하단 범례선 x1=12 와 겹치지 않게 함)
for k in range(N_LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{ly}" width="{W - 32}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, ly, W - 16, ly, RULE, 0.8)

d.line(16, LANE_Y0 + N_LANES * LANE_H, W - 16, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# 시작 트리거 (좌측 상단 헤더 칸)
d.t(56, HEADER_Y + 28, "시작: 10s", 13, INFO, KR, "middle", 600)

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
    d.t(56, my - 4, l1, 13 if f1 == KR else 12, INK, f1, weight=600)
    d.t(56, my + 16, l2, 13 if f2 == KR else 12, MUTED, f2)

# 화살표 (노드보다 먼저 그림, 100% 직각, 교차 0건)
x00, y00, w00, h00 = node_rect(0, 0)
x10, y10, w10, h10 = node_rect(1, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x02, y02, w02, h02 = node_rect(0, 2)
x12, y12, w12, h12 = node_rect(1, 2)
x03, y03, w03, h03 = node_rect(0, 3)
x13, y13, w13, h13 = node_rect(1, 3)
x14, y14, w14, h14 = node_rect(1, 4)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)
x33, y33, w33, h33 = node_rect(3, 3)
x34, y34, w34, h34 = node_rect(3, 4, tall=True)

cx0 = step_cx(0)
cx2 = step_cx(2)
cx3 = step_cx(3)

# 1 Stat: Lane 0 Step 0 (kubelet 10s 폴링) -> Lane 1 Step 0 (0.log >= 10Mi) 하향 폴링 방향
d.arrow([(cx0, y00 + h00), (cx0, y10 - 2)], INFO, m="info", sw=1.4)
d.t(cx0 + 10, y10 - 7, "1 Stat", 11.5, INFO, MONO, "start", 600)

# 2: Lane 0 Step 0 -> Lane 0 Step 1
d.arrow([(x00 + w00, y00 + h00 // 2), (x01 - 2, y01 + h01 // 2)], INFO, m="info", sw=1.4)
d.t((x00 + w00 + x01) // 2, y00 + h00 // 2 - 10, "2", 11, INFO, MONO, "middle", 600)

# 3: Lane 0 Step 1 -> Lane 0 Step 2
d.arrow([(x01 + w01, y01 + h01 // 2), (x02 - 2, y02 + h02 // 2)], INFO, m="info", sw=1.4)
d.t((x01 + w01 + x02) // 2, y01 + h01 // 2 - 10, "3", 11, INFO, MONO, "middle", 600)

# 4a 먼저: Lane 0 Step 2 (rotateLatestLog) -> Lane 1 Step 2 (0.log.<ts> 중립색)
d.arrow([(cx2, y02 + h02), (cx2, y12 - 2)], INFO, m="info", sw=1.5)
d.t(cx2 + 10, y12 - 7, "4a 먼저", 13, INFO, KR, "start", 600)

# 4b 직후: Lane 0 Step 2 -> Lane 0 Step 3 (CRI ReopenContainerLog focal) -> Lane 1 Step 3 (새 0.log #102)
d.arrow([(x02 + w02, y02 + h02 // 2), (x03 - 2, y03 + h03 // 2)], ACC, m="acc", sw=1.6)
d.t((x02 + w02 + x03) // 2, y02 + h02 // 2 - 10, "4b", 11, ACC, MONO, "middle", 600)

d.arrow([(cx3, y03 + h03), (cx3, y13 - 2)], ACC, m="acc", sw=1.6)
d.t(cx3 + 10, y13 - 7, "직후 생성", 13, ACC, KR, "start", 600)

# 5: Lane 1 Step 3 -> Lane 1 Step 4 (#102 쓰기 지속)
d.arrow([(x13 + w13, y13 + h13 // 2), (x14 - 2, y14 + h14 // 2)], OK, m="ok", sw=1.4)
d.t((x13 + w13 + x14) // 2, y13 + h13 // 2 - 10, "5", 11, OK, MONO, "middle", 600)

# 5a 정상 -> 6a: Lane 1 Step 2 -> Lane 2 Step 3 -> Lane 2 Step 4
d.arrow([(cx2, y12 + h12), (cx2, y23 + h23 // 2), (x23 - 2, y23 + h23 // 2)], OK, m="ok", sw=1.5)
d.t(cx2 + 10, y23 + h23 // 2 - 10, "5a 정상", 13, OK, KR, "start", 600)
d.arrow([(x23 + w23, y23 + h23 // 2), (x24 - 2, y24 + h24 // 2)], OK, m="ok", sw=1.4)
d.t((x23 + w23 + x24) // 2, y23 + h23 // 2 - 10, "6a", 11, OK, MONO, "middle", 600)

# 5b 지연 -> 6b: Lane 1 Step 2 -> Lane 3 Step 3 -> Lane 3 Step 4
d.arrow([(cx2, y23 + h23 // 2), (cx2, y33 + h33 // 2), (x33 - 2, y33 + h33 // 2)], WARN, m="warn", sw=1.5, dash="4 3")
d.t(cx2 + 10, y33 + h33 // 2 - 10, "5b 지연", 13, WARN, KR, "start", 600)
d.arrow([(x33 + w33, y33 + h33 // 2), (x34 - 2, y34 + h34 // 2)], BAD, m="bad", sw=1.5)
d.t((x33 + w33 + x34) // 2, y33 + h33 // 2 - 10, "6b", 11, BAD, MONO, "middle", 600)

# 노드 카드
STATE_STYLE = {
    "focal": (ACC, "1F", 1.6),
    "info": (INFO, "12", 1.1),
    "ok": (OK, "12", 1.1),
    "warn": (WARN, "12", 1.1),
    "bad": (BAD, "14", 1.2),
}

for lane, step, title, subs, st in NODES:
    tall = len(subs) >= 2
    nx, ny, nw, nh = node_rect(lane, step, tall=tall)
    cx = nx + nw // 2
    col, op, sw = STATE_STYLE[st]
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)

    ft = KR if has_kr(title) else MONO
    t_sz = 13 if ft == KR else 12
    fit(title, t_sz, nw - 10)

    if len(subs) == 1:
        d.t(cx, ny + 25, title, t_sz, col if st in ("focal", "bad") else INK, ft, weight=600)
        sub = subs[0]
        fs = KR if has_kr(sub) else MONO
        s_sz = 13 if fs == KR else (11 if len(sub) >= 16 else 11.5)
        fit(sub, s_sz, nw - 10)
        d.t(cx, ny + 47, sub, s_sz, MUTED, fs)
    else:
        d.t(cx, ny + 22, title, t_sz, col if st in ("focal", "bad") else INK, ft, weight=600)
        for idx, sub in enumerate(subs):
            fs = KR if has_kr(sub) else MONO
            s_sz = 13 if fs == KR else 11.5
            fit(sub, s_sz, nw - 10)
            d.t(cx, ny + 44 + idx * 20, sub, s_sz, MUTED, fs)

# 커스텀 범례 (13px, 하단 여유 >= 24px)
d.line(12, LEGEND_Y, W - 48, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 92
for lab, c in [
    ("재오픈 핵심", ACC),
    ("감지·정리·리네임", INFO),
    ("새 파일·정상 전환", OK),
    ("수집 지연", WARN),
    ("유실·공간 미회수", BAD),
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
