#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""Harbor Push 자동 스캔과 Pull 시 Deployment Security 차단·허용 데이터 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# ── 레이아웃 공식 (§2 parametric grid, 모든 좌표 4의 배수) ──────────────────
W, H = 996, 676
LABEL_W = 92
SLOT_W = 148
RIGHT_PAD = 16
N_SLOTS = 6
N_LANES = 4
assert LABEL_W + N_SLOTS * SLOT_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 120
NODE_W = 128
NODE_H = 80
NODE_PAD_TOP = 12  # 상단 12px, 하단 28px -> 레인 구분선 위쪽에 배지 배치 가능
Y_END = Y_LANES + N_LANES * LANE_H  # 616
LEG_Y = 632
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def slot_cx(j):
    return LABEL_W + j * SLOT_W + SLOT_W // 2


def lane_top(k):
    return Y_LANES + k * LANE_H


def node_rect(k, j):
    return slot_cx(j) - NODE_W // 2, lane_top(k) + NODE_PAD_TOP, NODE_W, NODE_H


def node_cy(k):
    return lane_top(k) + NODE_PAD_TOP + NODE_H // 2


def badge(d, cx, cy, txt, col):
    """순서 번호 캡슐 배지 (8px 초과 여백, rx=9 회피 규약 준수)."""
    bw = 20 if len(txt) == 1 else 26
    d.o.append(
        f'<rect x="{cx - bw // 2}" y="{cy - 9}" width="{bw}" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{col}" stroke-width="1.1"/>'
    )
    d.t(cx, cy + 4, txt, 11, col, MONO, "middle", 700)


d = D(
    W,
    H,
    "DATA FLOW · HARBOR ROBOT AUTH · TRIVY SCAN · DEPLOYMENT SECURITY",
    "Harbor Push 자동 스캔과 Pull 배포 차단 흐름",
    "CI Robot Account 로 Push 된 이미지를 Harbor Core 가 저장하고 PUSH_ARTIFACT 이벤트를 발행한다. "
    "프로젝트의 auto_scan 설정이 켜져 있으면 Core 가 Job Service 에 스캔 작업을 맡기고, "
    "Job Service 가 Trivy Adapter 와 요청·결과를 주고받은 뒤 HIGH 취약점 리포트를 PostgreSQL 에 기록한다. "
    "이후 K8s Pull Robot 요청 시 Core 의 vulnerable.Middleware 가 DB 리포트와 CVE Allowlist 를 임계치와 대조해 "
    "임계치 이상·미스캔·스캔 미완료면 412 차단, 모두 예외이거나 임계치 미만이면 200 허용을 클라이언트에 반환한다.",
    lead="CI Push 뒤 Job Service 가 Trivy 스캔 결과를 DB 에 기록하고, K8s Pull 시 Core 가 임계치·스캔 상태·Allowlist 로 412 차단 또는 200 허용을 반환합니다",
)

# 1. 단계 헤더 (01..05, 04 POLICY GATE 가 유일한 Focal 단계, 05 RESULT 는 슬롯 4·5 중앙)
steps = [
    (slot_cx(0), "01", "PUSH", False),
    (slot_cx(1), "02", "SCAN", False),
    (slot_cx(2), "03", "REPORT · PULL", False),
    (slot_cx(3), "04", "POLICY GATE", True),
    ((slot_cx(4) + slot_cx(5)) // 2, "05", "RESULT", False),
]
for cx, num, lab, focal in steps:
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 라벨 (4레인: 클라이언트 / 정책·저장 / 비동기 워커 / 스캐너·DB)
lanes = [
    ("클라이언트", "CI · K8S", INFO),
    ("정책 · 저장", "CORE", ACC),
    ("작업 워커", "JOB SVC", WARN),
    ("스캐너 · DB", "TRIVY · DB", WARN),
]
for k, (name, code, col) in enumerate(lanes):
    ly = lane_top(k)
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 70, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 직각 경로만 사용)
x00, y00, w00, h00 = node_rect(0, 0)
x10, y10, w10, h10 = node_rect(1, 0)
x21, y21, w21, h21 = node_rect(2, 1)
x31, y31, w31, h31 = node_rect(3, 1)
x32, y32, w32, h32 = node_rect(3, 2)
x02, y02, w02, h02 = node_rect(0, 2)
x13, y13, w13, h13 = node_rect(1, 3)
x04, y04, w04, h04 = node_rect(0, 4)
x05, y05, w05, h05 = node_rect(0, 5)

# 1: (0,0) CI Push -> (1,0) Core · Registry (수직 하강)
d.arrow([(slot_cx(0), y00 + h00), (slot_cx(0), y10)], INFO, "info", 1.5)

# 2: (1,0) Core · Registry -> (2,1) Job Service (오른쪽 -> 아래)
d.arrow([(x10 + w10, node_cy(1)), (slot_cx(1), node_cy(1)), (slot_cx(1), y21)], WARN, "warn", 1.5)

# 3: (2,1) Job Service <-> (3,1) Trivy Adapter (양방향 수직 쌍)
d.arrow([(slot_cx(1) - 16, y21 + h21), (slot_cx(1) - 16, y31)], WARN, "warn", 1.5)
d.arrow([(slot_cx(1) + 16, y31), (slot_cx(1) + 16, y21 + h21)], WARN, "warn", 1.5)

# 4: (2,1) Job Service -> (3,2) PostgreSQL DB (오른쪽 -> 아래, DB 기록 주체 명시)
d.arrow([(x21 + w21, node_cy(2)), (slot_cx(2), node_cy(2)), (slot_cx(2), y32)], WARN, "warn", 1.5)

# 5: (0,2) K8s Pull 요청 -> (1,3) Deployment Gate (오른쪽 -> 아래)
d.arrow([(x02 + w02, node_cy(0)), (slot_cx(3), node_cy(0)), (slot_cx(3), y13)], INFO, "info", 1.5)

# Focal 교차 레인 화살표 (유일한 페이로드 라벨 화살표): (3,2) PostgreSQL DB -> (1,3) Deployment Gate
d.arrow([(x32 + w32, node_cy(3)), (slot_cx(3), node_cy(3)), (slot_cx(3), y13 + h13)], ACC, "acc", 1.8)
d.o.append(f'<rect x="{slot_cx(3) - 62}" y="{node_cy(3) + 12}" width="124" height="22" rx="4" fill="{PAPER}"/>')
d.t(slot_cx(3), node_cy(3) + 28, "HIGH 스캔 결과", 13, ACC, KR, "middle", 600)

# 6a: (1,3) Deployment Gate -> (0,4) 412 차단 (오른쪽 -> 위, 클라이언트 레인 반환)
d.arrow([(x13 + w13, node_cy(1) - 16), (slot_cx(4), node_cy(1) - 16), (slot_cx(4), y04 + h04)], BAD, "bad", 1.6)

# 6b: (1,3) Deployment Gate -> (0,5) 200 허용 (오른쪽 -> 위, 클라이언트 레인 반환)
d.arrow([(x13 + w13, node_cy(1) + 16), (slot_cx(5), node_cy(1) + 16), (slot_cx(5), y05 + h05)], OK, "ok", 1.6)

# 4. 노드 사각형 (빈 셀은 그리지 않음)
nodes = [
    # Lane 0: 클라이언트 (CI · K8s) — 두 결과(412·200)를 같은 클라이언트 레인에 배치
    (0, 0, "시작: CI Push", "robot$pay+ci", "Push+Pull 권한", False, INFO),
    (0, 2, "K8s Pull 요청", "robot$pay+pull", "GET manifests", False, INFO),
    (0, 4, "412 차단", "HIGH ≥ 임계치", "미스캔·미완료 포함", False, BAD),
    (0, 5, "200 허용", "예외·미달 통과", "Registry 반환", False, OK),
    # Lane 1: Harbor Core (정책 · 저장)
    (1, 0, "Core · Registry", "v2auth · 저장", "PUSH_ARTIFACT", False, INFO),
    (1, 3, "Deployment Gate", "임계치: High", "Allowlist 대조", True, ACC),
    # Lane 2: Job Service (비동기 작업 워커)
    (2, 1, "Job Service", "스캔 작업 실행", "리포트 DB 기록", False, WARN),
    # Lane 3: Trivy Adapter · PostgreSQL DB
    (3, 1, "Trivy Adapter", "scanner-pull", "CVE-2026-1001", False, WARN),
    (3, 2, "PostgreSQL DB", "스캔 리포트 저장", "최고 심각도 HIGH", False, WARN),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = slot_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.2)
        t_col = BAD
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="12", sw=1.2)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = WARN if col == WARN else INK

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 23, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if has_kr(l1) else 11
    d.t(cx, y + 46, l1, s1_sz, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle", 600 if focal else 400)

    s2_sz = 13 if has_kr(l2) else 11
    d.t(cx, y + 69, l2, s2_sz, BAD if col == BAD else (OK if col == OK else MUTED), KR if has_kr(l2) else MONO, "middle")

# 5. 순서 번호 배지 (레인 구분선·상자 변·화살표와 모두 비충돌 배치)
badge(d, slot_cx(0) + 24, y00 + h00 + 14, "1", INFO)
badge(d, slot_cx(1), node_cy(1) - 24, "2", WARN)
badge(d, slot_cx(1) - 42, y21 + h21 + 14, "3", WARN)
badge(d, slot_cx(2), node_cy(2) - 24, "4", WARN)
badge(d, slot_cx(3), node_cy(0) - 24, "5", INFO)
badge(d, slot_cx(4) - 26, node_cy(1) - 34, "6a", BAD)
badge(d, slot_cx(5) - 26, node_cy(1) - 4, "6b", OK)

d.legend(
    LEG_Y,
    [
        ("인증·요청", INFO),
        ("비동기 스캔·DB", WARN),
        ("배포 정책 판정(Focal)", ACC),
        ("412 차단", BAD),
        ("200 허용", OK),
    ],
)

out = ASSETS / "01-03.scan-and-pull-gate.svg"
d.save(str(out))
print(f"wrote {out.name}")
