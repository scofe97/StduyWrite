#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — Pod의 축약 질의(app-api.app.svc., A·AAAA)가 kubernetes cluster.local 미매칭으로 forward . /etc/resolv.conf로 누수되어 다중 상류 재시도 대기(상류 2대 기준 최대 ~6s)와 유입률×지연이 forward 동시 한도 1000을 넘을 때 REFUSED 연쇄를 일으키는 기존 경로(A1~A3)와, rewrite name suffix .svc .svc.cluster.local answer auto 적용(focal) 후 내부 kubernetes 플러그인 즉시 응답·answer auto 이름 복구로 단축되는 완화 경로(B1~B3)를 2레인 × 4단계로 대조한다.
"""축약 질의 누수·forward 동시 한도 초과 연쇄 vs rewrite 완화 경로 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 결정론적 격자 공식 (2레인 × 4단계, W=960)
W = 960
LABEL_W = 132
STEP_W = 202
RIGHT_PAD = 20
N_STEPS = 4
N_LANES = 2
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

HEADER_Y = 92
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 144
LANE_H = 148
NODE_W = 168
NODE_H = 100
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 16  # 456
H = LEGEND_Y + 48  # 504
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "Pod 질의", False),
    ("02", "CoreDNS 분기", True),
    ("03", "상류 · 내부 처리", False),
    ("04", "응답 · 결과", False),
]

LANES = [
    ("누수 경로", "rewrite 없음"),
    ("완화 경로", "rewrite 적용"),
]

# nodes: (lane, step, title, line1, line2, state)
NODES = [
    (0, 0, "Pod (A+AAAA)", "app-api.app.svc.", "축약 이름 질의", "info"),
    (0, 1, "kubernetes 미매칭", "cluster.local 불일치", "forward 로 통과", "warn"),
    (0, 2, "forward 상류 지연", "재시도 대기 (상류 2대)", "최대 ~6s · 슬롯 점유", "bad"),
    (0, 3, "한도 초과 REFUSED", "forward 한도 1000", "정상 외부 질의 차단", "bad"),
    (1, 0, "Pod (A+AAAA)", "app-api.app.svc.", "동일 축약 질의", "info"),
    (1, 1, "rewrite suffix", ".svc.cluster.local.", "내부 존으로 변환", "focal"),
    (1, 2, "kubernetes 일치", "인메모리 객체 조회", "forward 미경유", "ok"),
    (1, 3, "즉시 응답 NOERROR", "answer auto 복구", "192.0.2.20 반환", "ok"),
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
    "COREDNS · SVC LEAK VS REWRITE MITIGATION",
    ".svc. 축약 질의 누수와 rewrite 완화 경로 비교",
    "Pod가 app-api.app.svc.(A·AAAA)를 질의할 때 rewrite가 없으면 kubernetes cluster.local에 걸리지 않고 forward로 넘어가 상류 2대 기준 재시도 대기(최대 약 6초)가 누적되며 유입률×지연이 forward 동시 한도 1000을 넘을 때 REFUSED가 연쇄 발생하는 기존 경로(A1~A3)와, rewrite name suffix .svc .svc.cluster.local answer auto 적용 시 내부 kubernetes 플러그인에서 즉시 응답하고 answer auto로 응답 이름을 복구하는 완화 경로(B1~B3)를 상하 2트랙으로 대조한다.",
    lead=None,
)
d.t(
    12,
    74,
    ".svc. 누수로 유입률×지연이 forward 한도 1000을 넘으면 REFUSED가 번지며, rewrite suffix로 내부 응답합니다",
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
fit("시작: .svc.", 13, LABEL_W - 16)
d.t(16 + (LABEL_W - 16) // 2, HEADER_Y + 28, "시작: .svc.", 13, INFO, KR, "middle", 600)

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

# 레인 이름
for k, (l1, l2) in enumerate(LANES):
    my = LANE_Y0 + k * LANE_H + LANE_H // 2
    cx = 16 + (LABEL_W - 16) // 2
    fit(l1, 13, LABEL_W - 16)
    fit(l2, 13, LABEL_W - 16)
    d.t(cx, my - 7, l1, 13, WARN if k == 0 else OK, KR, weight=600)
    d.t(cx, my + 16, l2, 13, MUTED, KR)


# 화살표 (노드보다 먼저 그림, 100% 직각 수평)
def h_arrow(lane, s_from, s_to, label, col, marker):
    x1, y1, w1, h1 = node_rect(lane, s_from)
    x2, y2, w2, h2 = node_rect(lane, s_to)
    my = y1 + h1 // 2
    sx = x1 + w1
    ex = x2 - 2
    d.arrow([(sx, my), (ex, my)], col, m=marker, sw=1.6 if col == ACC else 1.4)
    d.t((sx + ex) // 2, my - 10, label, 11, col, MONO, "middle", 600)


# Lane 0: 누수 경로 (A1~A3)
h_arrow(0, 0, 1, "A1", WARN, "warn")
h_arrow(0, 1, 2, "A2", WARN, "warn")
h_arrow(0, 2, 3, "A3", BAD, "bad")

# Lane 1: 완화 경로 (B1 focal, B2~B3)
h_arrow(1, 0, 1, "B1", ACC, "acc")
h_arrow(1, 1, 2, "B2", OK, "ok")
h_arrow(1, 2, 3, "B3", OK, "ok")

# 노드 상자
STATE_STYLE = {
    "focal": (ACC, "1F", 1.6),
    "info": (INFO, "12", 1.1),
    "warn": (WARN, "12", 1.1),
    "bad": (BAD, "12", 1.1),
    "ok": (OK, "12", 1.1),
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
    d.t(cx, ny + 55, l1, s1, INK if st == "focal" else MUTED, f1)
    d.t(cx, ny + 80, l2, s2, col if st == "focal" else MUTED, f2, weight=600 if st == "focal" else 400)

# 범례 (13px, 하단 여유 504 - (456 + 22) = 26px >= 16px)
d.line(12, LEGEND_Y, W - 24, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 88
for lab, c in [
    ("핵심 완화 (rewrite)", ACC),
    ("Pod 질의", INFO),
    ("미매칭 누수", WARN),
    ("지연 · REFUSED", BAD),
    ("내부 즉시 응답", OK),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 36 + int(text_w(lab, 13))

out = ASSETS / "05-01.svc-leak-forward-overflow.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
