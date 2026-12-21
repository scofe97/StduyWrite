#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""Kubernetes Admission Control 파이프라인과 Deny 거부·Audit 기록 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# §2 결정론적 좌표 공식 (다크 스킨 · 한글 13px · viewBox 폭 976)
label_col_w = 108
step_slot_w = 142
right_pad = 16
n_steps = 6
n_lanes = 3

W = label_col_w + n_steps * step_slot_w + right_pad  # 976
top_y = 92          # dd 헤더 아래 시작
trigger_h = 36      # 시작 요청 배지 대역
header_y = top_y + trigger_h  # 128
header_h = 52       # 스텝 번호 칩 + 영문 라벨 + 하단 여백
lane_h = 112        # 3줄 노드 + 상하 여백 수용
legend_y = header_y + header_h + n_lanes * lane_h + 16  # 532
H = legend_y + 44   # 576
assert W == 976 and W % 4 == 0 and H % 4 == 0

steps = [
    ("01", "AUTHN·AUTHZ", False),
    ("02", "MUTATING",    False),
    ("03", "SCHEMA",      False),
    ("04", "VALIDATING",  True),   # focal step (1곳)
    ("05", "DECISION",    False),
    ("06", "PERSIST·LOG", False),
]

lanes = [
    ("API", ["API SERVER", "내장 파이프라인"]),
    ("ENG", ["POLICY ENGINE", "외부 웹훅"]),
    ("AUD", ["AUDIT·REPORT", "비차단 감사"]),
]
lane_idx = {k: i for i, (k, _) in enumerate(lanes)}


def step_cx(j):
    return label_col_w + j * step_slot_w + step_slot_w // 2


def lane_y_top(k):
    return header_y + header_h + k * lane_h


def lane_y_mid(k):
    return lane_y_top(k) + lane_h // 2


node_w = 110
node_h = 74


def node_rect(lane_key, j):
    k = lane_idx[lane_key]
    x = step_cx(j) - node_w // 2
    y = lane_y_mid(k) - node_h // 2
    return x, y, node_w, node_h


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


d = D(
    W,
    H,
    "KUBERNETES · ADMISSION CONTROL DATA FLOW",
    "Admission Control 파이프라인과 정책 평가 흐름",
    "API 요청이 AuthN·AuthZ 를 거쳐 Mutating 웹훅, OpenAPI 스키마 검증, 내장·외부 Validating 관문을 통과해 "
    "Deny 403 거부 또는 Audit 통과(타 검증 통과 시 etcd 저장)·PolicyReport 기록으로 갈리는 데이터 흐름이다.",
    lead="인증·인가 뒤 Mutating → Schema → Validating 순서로 평가하며 Deny 는 403 거부, Audit 은 타 검증 통과 시 etcd 저장·PolicyReport 로 이어집니다",
)

# 1. 배경 레인 구분선 및 홀수 레인 틴트 (범례 구분선 패턴과 겹치지 않게 x1=16, sw=0.7 사용)
for k in range(n_lanes):
    yt = lane_y_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{lane_h}" fill="{INK}05"/>')
    d.line(16, yt, W - 16, yt, RULE, 0.7)
d.line(16, header_y + header_h + n_lanes * lane_h, W - 16, header_y + header_h + n_lanes * lane_h, RULE, 0.7)
d.line(label_col_w, header_y, label_col_w, header_y + header_h + n_lanes * lane_h, RULE, 0.7)

# 2. 시작 요청 배지 (Step 0 상단, 12px 이상 여유)
tx = step_cx(0)
d.box(tx - 64, top_y + 2, 128, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(tx, top_y + 19, "시작: Pod CREATE", 13, INFO, KR, "middle", 600)

# 3. 스텝 헤더 칩 (01~06)
for j, (num, lab, is_focal) in enumerate(steps):
    cx = step_cx(j)
    if is_focal:
        d.o.append(f'<rect x="{cx - 18}" y="{header_y + 4}" width="36" height="18" rx="9" fill="{ACC}28" stroke="{ACC}" stroke-width="1.0"/>')
        d.t(cx, header_y + 17, num, 11, ACC, MONO, "middle", 700)
        d.t(cx, header_y + 38, lab, 10, ACC, MONO, "middle", 600)
    else:
        d.o.append(f'<rect x="{cx - 18}" y="{header_y + 4}" width="36" height="18" rx="9" fill="{INK}18"/>')
        d.t(cx, header_y + 17, num, 11, INK, MONO, "middle", 600)
        d.t(cx, header_y + 38, lab, 10, MUTED, MONO, "middle", 500)

# 4. 좌측 레인 라벨
for k, (key, (l1, l2)) in enumerate(lanes):
    ym = lane_y_mid(k)
    lx = 12 + (label_col_w - 12) // 2
    d.t(lx, ym - 4, l1, 10, INK, MONO, "middle", 600)
    d.t(lx, ym + 16, l2, 13, MUTED, KR, "middle", 400)

# 5. 화살표 먼저 그림 (§3.1 z-order 규칙: 노드 사각형보다 먼저 출력, 직각 꺾임만)
def r_edge(lk, j):
    x, y, w, h = node_rect(lk, j)
    return x + w, y + h // 2

def l_edge(lk, j):
    x, y, w, h = node_rect(lk, j)
    return x, y + h // 2

def t_edge(lk, j, dx=0):
    x, y, w, h = node_rect(lk, j)
    return x + w // 2 + dx, y

def b_edge(lk, j, dx=0):
    x, y, w, h = node_rect(lk, j)
    return x + w // 2 + dx, y + h

def num_badge(cx, cy, txt, c):
    """화살표 옆 숫자 배지(선과 8px 이상 띄운 좌표에 배치)."""
    w = 22 if len(txt) >= 2 else 18
    d.o.append(f'<rect x="{cx - w // 2}" y="{cy - 9}" width="{w}" height="18" rx="9" fill="{PAPER}" stroke="{c}" stroke-width="1.0"/>')
    d.t(cx, cy + 4, txt, 10, c, MONO, "middle", 700)

# 1: API(0) -> ENG(1) (Mutating 호출)
p0x, p0y = r_edge("API", 0)
t1x, t1y = t_edge("ENG", 1)
d.arrow([(p0x, p0y), (t1x, p0y), (t1x, t1y - 2)], INFO, "info", sw=1.4)
num_badge(t1x, p0y - 16, "1", INFO)

# 2: ENG(1) -> API(2) (변이 패치 반환)
p1x, p1y = r_edge("ENG", 1)
b2x, b2y = b_edge("API", 2, dx=-20)
d.arrow([(p1x, p1y), (b2x, p1y), (b2x, b2y + 2)], INFO, "info", sw=1.4)
num_badge(b2x - 24, p1y - 16, "2", INFO)

# 3a: API(2) -> API(3) (내장 Validating: PSA·CEL VAP)
p2x, p2y = r_edge("API", 2)
l3x, l3y = l_edge("API", 3)
d.arrow([(p2x, p2y), (l3x - 2, l3y)], INFO, "info", sw=1.4)
num_badge((p2x + l3x) // 2, p2y - 18, "3a", INFO)

# 3b (FOCAL ACC): API(2) -> ENG(3) (외부 Validating 웹훅 호출)
b2rx, b2ry = b_edge("API", 2, dx=20)
l3ex, l3ey = l_edge("ENG", 3)
d.arrow([(b2rx, b2ry), (b2rx, l3ey), (l3ex - 2, l3ey)], ACC, "acc", sw=1.6)
num_badge(b2rx + 24, l3ey - 18, "3b", ACC)

# ENG(3) -> API(3) (외부 웹훅 allowed: true 허용 반환)
t3ex, t3ey = t_edge("ENG", 3)
b3x, b3y = b_edge("API", 3)
d.arrow([(t3ex, t3ey), (b3x, b3y + 2)], OK, "ok", sw=1.3, dash="4 3")

# 4a: ENG(3) -> ENG(4) (Enforce 거부 403)
p3ex, p3ey = r_edge("ENG", 3)
l4ex, l4ey = l_edge("ENG", 4)
d.arrow([(p3ex, p3ey), (l4ex - 2, l4ey)], BAD, "bad", sw=1.5)
num_badge((p3ex + l4ex) // 2, p3ey - 18, "4a", BAD)

# 4b: ENG(3) -> AUD(4) (Audit 위반 허용·기록)
b3ex, b3ey = b_edge("ENG", 3)
l4ax, l4ay = l_edge("AUD", 4)
d.arrow([(b3ex, b3ey), (b3ex, l4ay), (l4ax - 2, l4ay)], WARN, "warn", sw=1.4)
num_badge(b3ex + 28, l4ay - 18, "4b", WARN)

# 5a: API(3) -> API(5) (검증 통과 → etcd 저장)
p3x, p3y = r_edge("API", 3)
l5x, l5y = l_edge("API", 5)
d.arrow([(p3x, p3y - 12), (l5x - 2, l5y - 12)], OK, "ok", sw=1.5)
num_badge(step_cx(4), p3y - 28, "5a", OK)

# API(3) -> ENG(4) (내장 PSA·VAP Enforce 거부 점선)
t4ex, t4ey = t_edge("ENG", 4)
d.arrow([(p3x, p3y + 14), (t4ex, p3y + 14), (t4ex, t4ey - 2)], BAD, "bad", sw=1.2, dash="4 3")

# 5b: AUD(4) -> API(5) (Audit 통과 요청도 etcd 저장, 빈 Step 5 ENG 공간 경유)
p4ax, p4ay = r_edge("AUD", 4)
b5x, b5y = b_edge("API", 5)
corr_x = (p4ax + l_edge("AUD", 5)[0]) // 2
mid_eng_y = lane_y_mid(1)
d.arrow([(p4ax, p4ay - 12), (corr_x, p4ay - 12), (corr_x, mid_eng_y), (b5x, mid_eng_y), (b5x, b5y + 2)], WARN, "warn", sw=1.3, dash="4 3")
num_badge(b5x + 24, mid_eng_y, "5b", WARN)

# 6: AUD(4) -> AUD(5) (PolicyReport 저장)
l5ax, l5ay = l_edge("AUD", 5)
d.arrow([(p4ax, p4ay + 12), (l5ax - 2, l5ay + 12)], INFO, "info", sw=1.4)
num_badge(corr_x, p4ay + 30, "6", INFO)

# 6. 노드 사각형 (active 셀만 렌더링, 빈 셀은 비움)
nodes = [
    ("API", 0, "AuthN · AuthZ",  "인증·RBAC 인가", "401 / 403 차단", "info"),
    ("ENG", 1, "Mutating 웹훅",   "MutatingPolicy", "IfNeeded 재호출", "info"),
    ("API", 2, "Schema 검증",    "OpenAPI v3",     "변이 결과 검증",  "info"),
    ("API", 3, "내장 검증",       "PSA · CEL VAP",  "웹훅 의존 없음",  "info"),
    ("ENG", 3, "Validating 웹훅", "Kyverno · GK",   "timeout · Fail", "focal"),
    ("ENG", 4, "Deny 거부",      "403 Forbidden",  "allowed: false", "bad"),
    ("AUD", 4, "Audit 통과",     "위반 기록·허용",  "Audit · Warn",   "warn"),
    ("API", 5, "etcd 저장",      "201 Created",    "객체 영속화",     "ok"),
    ("AUD", 5, "PolicyReport",   "wgpolicyk8s.io", "백그라운드 스캔",  "info"),
]

color_map = {
    "focal": (ACC, "18", 1.5),
    "info":  (INFO, "12", 1.0),
    "ok":    (OK, "14", 1.1),
    "warn":  (WARN, "14", 1.1),
    "bad":   (BAD, "14", 1.1),
}

for lk, j, title, sub1, sub2, st in nodes:
    x, y, w, h = node_rect(lk, j)
    cx = x + w // 2
    c, op, sw = color_map[st]
    d.tone(x, y, w, h, c, r=6, op=op, sw=sw)
    tfam = KR if has_kr(title) else MONO
    tsize = 13 if has_kr(title) else 11
    d.t(cx, y + 23, title, tsize, ACC if st == "focal" else INK, tfam, "middle", 600)
    s1fam = KR if has_kr(sub1) else MONO
    s1size = 13 if has_kr(sub1) else 10.5
    d.t(cx, y + 44, sub1, s1size, c if st in ("ok", "warn", "bad") else MUTED, s1fam, "middle", 500)
    s2fam = KR if has_kr(sub2) else MONO
    s2size = 13 if has_kr(sub2) else 10.5
    d.t(cx, y + 64, sub2, s2size, SOFT if st != "focal" else MUTED, s2fam, "middle", 400)

d.legend(
    legend_y,
    [
        ("핵심 검증 관문", ACC),
        ("정상 저장(etcd)", OK),
        ("Audit 통과·기록", WARN),
        ("Deny 403 거부", BAD),
        ("파이프라인 단계", INFO),
    ],
)

out = os.path.join(ASSETS, "03-01.admission-pipeline.svg")
d.save(out)
print("wrote", out)
