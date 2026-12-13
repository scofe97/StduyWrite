#!/usr/bin/env python3
# 타입 스펙: type-process
"""01-06 세 프록시(Nginx·HAProxy·Envoy)의 초기 바이트 대기·기한 만료·기본 동작 비교."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 488
LABEL_W = 140
STEP_W = 252
NODE_W = 224
NODE_H = 72
LANE_H = 96
HEADER_Y = 136

STEPS = [
    ("01", "초기 바이트 대기", False),
    ("02", "기한 만료 (0 bytes)", True),
    ("03", "기본 동작 · 회피", False),
]

LANES = [
    {
        "name": "Nginx",
        "sub": "stream",
        "nodes": [
            ("ssl_preread on;", "preread_timeout 30s", INFO, False),
            ("30s 기한 만료", "첫 바이트 미수신", ACC, True),
            ("연결 종료", "회피: ssl_preread off;", BAD, False),
        ],
    },
    {
        "name": "HAProxy 2.8",
        "sub": "mode tcp",
        "nodes": [
            ("inspect-delay", "지정 필수 · 미지정 시 대기 없음", INFO, False),
            ("기한 만료 · 규칙 불일치", "reject 규칙 없음 기준", WARN, False),
            ("기본 통과 (매번 지연)", "reject 시 차단 · 규칙 제거", WARN, False),
        ],
    },
    {
        "name": "Envoy 1.40.0",
        "sub": "Istio 1.32",
        "nodes": [
            ("tls · http_inspector", "listener_filters_timeout 15s", INFO, False),
            ("15s 기한 만료", "continue_on_... : false", ACC, False),
            ("소켓 종료", "회피: tcp_proxy 전용", BAD, False),
        ],
    },
]

d = D(
    W,
    H,
    "PROXY · 01-06 · PROCESS",
    "프록시별 초기 바이트 대기와 기한 만료 동작",
    "Nginx, HAProxy 2.8, Envoy 1.40.0 이 초기 바이트를 기다리는 설정, 기한 만료 조건, 만료 뒤 기본 동작(종료 vs 통과)을 나란히 비교한다",
    "Nginx 와 Envoy 는 기한 만료 시 연결을 닫지만, HAProxy 는 reject 규칙이 없으면 지연 뒤 통과시킵니다.",
)

# ── 열 헤더 ─────────────────────────────────────────────────────────────────
for j, (num, lab, focal) in enumerate(STEPS):
    cx = LABEL_W + j * STEP_W + STEP_W // 2
    c = ACC if focal else INK
    d.o.append(
        f'<rect x="{cx - 16}" y="94" width="32" height="18" rx="9" '
        f'fill="{ACC if focal else PAPER2}" stroke="{ACC if focal else RULE}" stroke-width="1.0"/>'
    )
    d.t(cx, 107, num, 11, PAPER if focal else MUTED, MONO, "middle", 600)
    d.t(cx, 126, lab, 13, c, KR, "middle", 600)

d.line(12, HEADER_Y + 8, W - 28, HEADER_Y + 8, RULE, 0.8)
d.line(LABEL_W, HEADER_Y + 8, LABEL_W, HEADER_Y + 8 + len(LANES) * LANE_H, RULE, 1.0)

# ── 레인 + 노드 + 화살표 ────────────────────────────────────────────────────
for k, lane in enumerate(LANES):
    y_top = HEADER_Y + 8 + k * LANE_H
    y_mid = y_top + LANE_H // 2
    if k % 2 == 0:
        d.o.append(
            f'<rect x="{LABEL_W + 1}" y="{y_top + 1}" width="{W - 28 - LABEL_W - 1}" height="{LANE_H - 2}" '
            f'fill="{PAPER2}" opacity="0.35"/>'
        )
    if k < len(LANES) - 1:
        d.line(12, y_top + LANE_H, W - 28, y_top + LANE_H, RULE, 0.8)

    # 레인 라벨
    d.t(LABEL_W // 2, y_mid - 4, lane["name"], 13, INK, MONO, "middle", 600)
    d.t(LABEL_W // 2, y_mid + 16, lane["sub"], 12, MUTED, MONO, "middle")

    # 화살표 먼저
    for j in range(2):
        x1 = LABEL_W + j * STEP_W + (STEP_W + NODE_W) // 2
        x2 = LABEL_W + (j + 1) * STEP_W + (STEP_W - NODE_W) // 2
        c_next = lane["nodes"][j + 1][2]
        mk = {INFO: "info", ACC: "acc", WARN: "warn", BAD: "bad", OK: "ok"}.get(c_next, "ar")
        d.arrow([(x1 + 2, y_mid), (x2 - 2, y_mid)], c_next, mk, 1.5)

    # 노드
    for j, (t1, t2, c, focal_node) in enumerate(lane["nodes"]):
        nx = LABEL_W + j * STEP_W + (STEP_W - NODE_W) // 2
        ny = y_mid - NODE_H // 2
        if focal_node:
            d.tone(nx, ny, NODE_W, NODE_H, ACC, r=6, op="12", sw=1.4)
        else:
            d.tone(nx, ny, NODE_W, NODE_H, c, r=6, op="10", sw=1.1)
        fam1 = KR if any("가" <= ch <= "힣" for ch in t1) else MONO
        fam2 = KR if any("가" <= ch <= "힣" for ch in t2) else MONO
        d.t(nx + NODE_W // 2, ny + 28, t1, 13, c if j == 2 or focal_node else INK, fam1, "middle", 600)
        sz2 = 11 if fam2 == MONO and len(t2) >= 24 else 12
        d.t(nx + NODE_W // 2, ny + 52, t2, sz2, MUTED, fam2, "middle")

d.legend(
    440,
    [
        ("감지 설정", INFO),
        ("기한 만료 · 분기점", ACC),
        ("기본 통과 (지연)", WARN),
        ("연결 · 소켓 종료", BAD),
    ],
)

out = d.save("01-06.proxy-timeout-policies.svg")
print("wrote:", out)
