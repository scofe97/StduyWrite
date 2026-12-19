#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""client-go Informer 내부 파이프라인: Reflector·DeltaFIFO·Indexer/Lister·EventHandler·Workqueue·Worker 데이터 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 676
LABEL_W = 88
STEP_W = 172
RIGHT_PAD = 12
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 44
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 116
NODE_W = 148
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 604
LEG_Y = 628
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · CLIENT-GO INFORMER PIPELINE",
    "client-go Informer 내부 데이터 파이프라인",
    "API Server 에서 Reflector 가 List-Watch 로 변경을 수집해 DeltaFIFO 에 적재합니다. "
    "Informer 가 DeltaFIFO 에서 꺼낸 델타로 로컬 Indexer/Lister 캐시를 갱신한 뒤 ResourceEventHandler 를 호출하고, "
    "핸들러는 객체 키(ns/pod-a)만 Workqueue 에 넣어 중복을 병합합니다. "
    "Controller Worker 는 큐에서 키를 꺼내 로컬 Lister 캐시에서 DeepCopy 로 객체를 읽어 Reconcile 을 수행합니다.",
    lead="Reflector·DeltaFIFO 가 로컬 캐시를 갱신하고, 핸들러는 키(ns/pod-a)만 Workqueue 에 넘겨 Worker 가 Lister 로 조정합니다",
)

# 1. 단계 헤더 (01..05, 04 QUEUE 단일 Focal)
steps = [
    ("01", "WATCH", False),
    ("02", "DELTA", False),
    ("03", "CACHE", False),
    ("04", "QUEUE", True),
    ("05", "SYNC", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 33, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경과 라벨 (4개 역할 레인)
lanes = [
    ("API 서버", "API", INFO),
    ("로컬 캐시", "CACHE", OK),
    ("Informer", "INF", INFO),
    ("컨트롤러", "CTRL", ACC),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 12, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 48, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 72, name, 13 if has_kr(name) else 12, INK, KR if has_kr(name) else MONO, "middle", 600)

d.line(16, Y_END, W - 12, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 직각 연결선 (노드보다 먼저 그려 z-order 유지, 교차 0건)
x00, y00, w00, h00 = node_rect(0, 0)  # API Server
x12, y12, w12, h12 = node_rect(1, 2)  # Indexer / Lister
x20, y20, w20, h20 = node_rect(2, 0)  # Reflector
x21, y21, w21, h21 = node_rect(2, 1)  # DeltaFIFO
x22, y22, w22, h22 = node_rect(2, 2)  # EventHandler
x33, y33, w33, h33 = node_rect(3, 3)  # Workqueue (Focal)
x34, y34, w34, h34 = node_rect(3, 4)  # Worker

# (0,0) API Server -> (2,0) Reflector (List-Watch)
d.arrow([(step_cx(0), y00 + h00), (step_cx(0), y20)], INFO, "info", 1.5)

# (2,0) Reflector -> (2,1) DeltaFIFO
d.arrow([(x20 + w20, lane_cy(2)), (x21, lane_cy(2))], INFO, "info", 1.5)

# (2,1) DeltaFIFO -> (1,2) Indexer/Lister (Pop 후 캐시 먼저 갱신)
d.arrow([(step_cx(1), y21), (step_cx(1), lane_cy(1)), (x12, lane_cy(1))], OK, "ok", 1.5)

# (1,2) Indexer/Lister -> (2,2) EventHandler (갱신 직후 핸들러 알림)
d.arrow([(step_cx(2), y12 + h12), (step_cx(2), y22)], INFO, "info", 1.5)

# (2,2) EventHandler -> (3,3) Workqueue (단일 Focal 화살표, 빈 셀 (2,3)에 키 라벨 배치)
d.arrow([(x22 + w22, lane_cy(2)), (step_cx(3), lane_cy(2)), (step_cx(3), y33)], ACC, "acc", 1.8)
lbl_cx = step_cx(3) - 16
lbl_y = lane_cy(2) - 18
d.o.append(f'<rect x="{lbl_cx - 48}" y="{lbl_y - 14}" width="96" height="22" rx="4" fill="{PAPER}"/>')
d.t(lbl_cx, lbl_y + 1, "키: ns/pod-a", 13, ACC, KR, "middle", 600)

# (3,3) Workqueue -> (3,4) Worker
d.arrow([(x33 + w33, lane_cy(3)), (x34, lane_cy(3))], OK, "ok", 1.5)

# (1,2) Indexer/Lister -> (3,4) Worker (점선: 로컬 캐시 DeepCopy 조회)
d.arrow([(x12 + w12, lane_cy(1)), (step_cx(4), lane_cy(1)), (step_cx(4), y34)], OK, "ok", 1.5, dash="5 3")

# 4. 노드 상자 (유일한 Focal = Workqueue)
nodes = [
    (0, 0, "API Server", ["Watch Cache", "Pod · rv=1050"], False, INFO),
    (2, 0, "Reflector", ["ListAndWatch", "410 Relist"], False, INFO),
    (2, 1, "DeltaFIFO", ["Add·Upd·Del", "Sync (resync)"], False, INFO),
    (1, 2, "Indexer · Lister", ["로컬 캐시", "DeepCopy"], False, OK),
    (2, 2, "EventHandler", ["OnAdd·Update", "동기 콜백"], False, INFO),
    (3, 3, "Workqueue", ["중복 키 병합", "백오프 재시도"], True, ACC),
    (3, 4, "Worker", ["Lister 읽기", "Reconcile"], False, OK),
]

for k, j, title, lines, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="12", sw=1.2)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    d.t(cx, y + 25, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    ys = [y + 49, y + 71]
    for idx, line in enumerate(lines):
        kr = has_kr(line)
        lc = INK if (focal and idx == 0) else MUTED
        d.t(cx, ys[idx], line, 13 if kr else 11, lc, KR if kr else MONO, "middle")

# 5. 범례 (본문에 사용된 3색만 선언)
d.legend(
    LEG_Y,
    [
        ("수집·전달", INFO),
        ("캐시·조정", OK),
        ("키 큐 병합 (핵심)", ACC),
    ],
)

out = ASSETS / "04-01.informer-pipeline.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
