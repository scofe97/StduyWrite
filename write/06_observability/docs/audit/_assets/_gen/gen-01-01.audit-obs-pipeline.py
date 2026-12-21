#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""4대 감사 로그 소스에서 수집·정규화를 거쳐 핫 검색·경보와 S3 Object Lock WORM 으로 이중 적재되는 파이프라인.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 560
LABEL_W = 104
STEP_W = 212
RIGHT_PAD = 48
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 52
Y_LANES = Y_START + HEADER_H  # 148
LANE_H = 116
NODE_W = 160
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 496
LEG_Y = 516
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
    "DATA FLOW · AUDIT OBSERVABILITY PIPELINE",
    "감사 로그 수집·정규화·이중 적재 파이프라인",
    "4대 감사 로그 소스(K8s Audit, CloudTrail, Linux auditd, DB Audit)에서 발생한 이벤트가 "
    "Alloy·OTel 수집기에서 공통 스키마 정규화와 민감값 마스킹을 거친 뒤, "
    "핫 경로(Loki·OpenSearch -> Ruler·Alertmanager)와 불변 보존 경로(S3 Object Lock Compliance WORM -> CloudTrail 다이제스트·해시 매니페스트 검증)로 분기되는 흐름.",
    lead="4대 소스를 수집기에서 정규화·마스킹한 뒤 검색·경보용 핫 저장소와 WORM 불변 저장소로 이중 적재합니다",
)

# 1. 단계 헤더 (01..04, 02 NORMALIZE 가 유일한 Focal)
steps = [
    ("01", "SOURCE", False),
    ("02", "NORMALIZE", True),
    ("03", "DUAL STORE", False),
    ("04", "ALERT · VERIFY", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 12, num, 11, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 32, lab, 11, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경·구분선·라벨
lanes = [
    ("수집 · 정규화", "INGEST", ACC),
    ("핫 검색 · 경보", "HOT", WARN),
    ("불변 보존", "WORM", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(12, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2 + 6, ly + 46, code, 11, col, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 6, ly + 68, name, 12, INK, KR, "middle", 600)

d.line(12, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order: 노드 사각형보다 먼저, 직각 경로만 사용)
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x13, y13, w13, h13 = node_rect(1, 3)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)

# 1 (Focal arrow): (0,0) 4대 소스 -> (0,1) Alloy·OTel
d.arrow([(x00 + w00, lane_cy(0)), (x01, lane_cy(0))], ACC, "acc", 1.6)
mx1 = (x00 + w00 + x01) // 2
d.t(mx1, lane_cy(0) - 16, "1 수집", 12, ACC, KR, "middle", 600)

# 2a (핫 경로): (0,1) 오른쪽 -> 빈 셀 (0,2) 통과 -> (1,2) 상단 진입
d.arrow([(x01 + w01, lane_cy(0)), (step_cx(2), lane_cy(0)), (step_cx(2), y12)], WARN, "warn", 1.5)
d.o.append(f'<rect x="{step_cx(2) - 92}" y="{lane_cy(0) - 34}" width="108" height="22" rx="4" fill="{PAPER}"/>')
d.t(step_cx(2) - 38, lane_cy(0) - 18, "2a 핫 적재", 12, WARN, KR, "middle", 600)

# 2b (불변 보존 경로): (0,1) 하단 -> 빈 셀 (1,1) 직하 -> (2,2) 좌측 진입
d.arrow([(step_cx(1), y01 + h01), (step_cx(1), lane_cy(2)), (x22, lane_cy(2))], OK, "ok", 1.5)
mx2b = (step_cx(1) + x22) // 2
d.o.append(f'<rect x="{mx2b - 48}" y="{lane_cy(2) - 34}" width="96" height="22" rx="4" fill="{PAPER}"/>')
d.t(mx2b, lane_cy(2) - 18, "2b WORM 적재", 12, OK, KR, "middle", 600)

# 3a: (1,2) Loki·OpenSearch -> (1,3) Ruler·Alertmanager
d.arrow([(x12 + w12, lane_cy(1)), (x13, lane_cy(1))], WARN, "warn", 1.5)
mx3 = (x12 + w12 + x13) // 2
d.t(mx3, lane_cy(1) - 16, "3a 경보", 12, WARN, KR, "middle", 600)

# 3b: (2,2) S3 Object Lock -> (2,3) 무결성 검증·보존
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], OK, "ok", 1.5)
d.t(mx3, lane_cy(2) - 16, "3b 검증", 12, OK, KR, "middle", 600)

# 4. 노드 정의 (빈 셀은 그리지 않음)
nodes = [
    (0, 0, "시작: 4대 감사 소스", "K8s · CloudTrail", "auditd · DB Audit", False, INFO),
    (0, 1, "Alloy · OTel", "actor·action·source_ip", "마스킹 · 노이즈 드롭", True, ACC),
    (1, 2, "Loki · OpenSearch", "핫 색인 · 상관 분석", "30~90일 실시간 조회", False, WARN),
    (1, 3, "Ruler · Alertmgr", "권한상승 · exec 탐지", "중복 억제 · 즉시 전파", False, WARN),
    (2, 2, "S3 Object Lock", "Compliance WORM", "루트 포함 삭제 차단", False, OK),
    (2, 3, "무결성 · 장기 증빙", "CloudTrail 다이제스트", "해시 매니페스트 · 1~7년", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = col if col in (WARN, OK) else INK

    t_sz = 12 if has_kr(title) else 11
    d.t(cx, y + 24, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 48, l1, 12 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 70, l2, 12 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("4대 감사 소스", INFO),
        ("정규화 · 마스킹(Focal)", ACC),
        ("핫 검색 · 경보 경로", WARN),
        ("불변 WORM · 검증 경로", OK),
    ],
)

out = ASSETS / "01-01.audit-obs-pipeline.svg"
d.save(str(out))
print("wrote", out.name)
