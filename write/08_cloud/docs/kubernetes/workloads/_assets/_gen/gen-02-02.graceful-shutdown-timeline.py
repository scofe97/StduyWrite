#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-gantt — Pod 삭제 t=0 이후 네트워크 전파 트랙(EndpointSlice 갱신 → kube-proxy/Ingress 규칙 반영)과 파드 종료 트랙(preStop sleep 5s → SIGTERM 전달 → 앱 요청 드레인 → terminationGracePeriodSeconds 30s 만료 시 SIGKILL 137)을 동일 시간축에 병렬 대조한다. focal 은 전파 지연 창을 흡수하는 preStop sleep 5s 막대 1곳.
"""Pod 삭제 t=0 이후 네트워크 전파와 파드 종료 병렬 시간축 Gantt 차트.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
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

W, H = 960, 528
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "GANTT · 02-02 §3",
    "Pod 삭제 t=0 이후 네트워크와 파드 병렬 종료 시간축",
    "Pod 삭제 시점 t=0s부터 terminationGracePeriodSeconds 30s 만료까지 상단 네트워크 전파 트랙(EndpointSlice 갱신, kube-proxy 및 Ingress 규칙 반영)과 하단 파드 종료 트랙(preStop sleep 5s, SIGTERM 전달, 앱 요청 드레인, 유예 만료 시 SIGKILL 137)을 병렬 시간축으로 대조한다.",
    lead="네트워크 제거와 컨테이너 종료가 병렬로 시작되므로 preStop 대기가 없으면 전파 중 502가 발생합니다",
)

# ── 시간축 좌표 공식 (t=0s..30s → x=240..840, 20px/s, 우측 30s 이후 840..936) ──
X0 = 240
PX_PER_SEC = 20
T_MAX = 30
X_RIGHT = 936
AXIS_Y = 104
RULE_Y = 116
GRID_BOT = 456


def tx(sec):
    return X0 + int(sec * PX_PER_SEC)


# 시간축 헤더·눈금·격자선 (한글 13px → 13/960 = 1.35% >= 1.3%)
d.t(20, AXIS_Y, "시작: Pod 삭제(t=0s)", 13, INFO, KR, "start", 600)
d.line(16, RULE_Y, X_RIGHT, RULE_Y, RULE, 1.0)

for sec in (0, 5, 10, 15, 20, 25, 30):
    gx = tx(sec)
    is_limit = sec == 30
    lbl = "30s 한도" if is_limit else f"{sec}s"
    col = BAD if is_limit else MUTED
    d.t(gx, AXIS_Y, lbl, 13 if is_limit else 12, col, KR if is_limit else MONO, "middle", 700 if is_limit else 500)
    d.line(
        gx,
        RULE_Y + 2,
        gx,
        GRID_BOT,
        BAD if is_limit else RULE,
        1.2 if is_limit else 0.8,
        "4 4" if is_limit else "2 6",
    )

# ── 트랙 존 구획 (네트워크 전파 / 파드 종료) ────────────────────────────────
Z1_Y, Z1_H = 132, 104
d.zone(16, Z1_Y, X_RIGHT - 16, Z1_H, "네트워크 트랙 · EndpointSlice 전파", 13, MUTED)

Z2_Y, Z2_H = 256, 196
d.zone(16, Z2_Y, X_RIGHT - 16, Z2_H, "파드 트랙 · preStop → SIGTERM → SIGKILL", 13, MUTED)

BAR_H = 28

# (row_y, left_label, t_start, t_end, bar_color, inside_txt, right_txt, is_focal)
ROWS = [
    # 네트워크 트랙
    (152, "1 EndpointSlice 갱신", 0, 2, INFO, None, "ready=false · terminating 갱신", False),
    (196, "2 kube-proxy·Ingress", 1, 6, WARN, "규칙 전파", "노드 동기화 · 트래픽 유입 창", False),
    # 파드 트랙
    (276, "3 preStop Hook", 0, 5, ACC, "sleep 5s", "전파 완료 대기 완충", True),
    (320, "4 SIGTERM 전달", 5, 7, INFO, None, "kubelet → PID 1", False),
    (364, "5 앱 요청 드레인", 7, 25, OK, "정상 종료(0 또는 143)", None, False),
]

for ry, label, s0, s1, col, itxt, rtxt, focal in ROWS:
    d.t(224, ry + 19, label, 13, ACC if focal else INK, KR, "end", 600)
    bx = tx(s0)
    bw = tx(s1) - bx
    op = "24" if focal else "18"
    sw = 1.6 if focal else 1.2
    d.o.append(
        f'<rect x="{bx}" y="{ry}" width="{bw}" height="{BAR_H}" rx="4" '
        f'fill="{PAPER}" stroke="none"/>'
    )
    d.o.append(
        f'<rect x="{bx}" y="{ry}" width="{bw}" height="{BAR_H}" rx="4" '
        f'fill="{col}{op}" stroke="{col}" stroke-width="{sw}"/>'
    )
    if itxt:
        is_kr = any("가" <= ch <= "힣" for ch in itxt)
        d.t(bx + bw // 2, ry + 19, itxt, 13 if is_kr else 12, INK, KR if is_kr else MONO, "middle", 600)
    if rtxt:
        d.t(bx + bw + 12, ry + 19, rtxt, 13, col if focal else MUTED, KR, "start", 600 if focal else 500)

# 6행: 유예 만료 SIGKILL 137 (SIGTERM 무응답·지연 시 점선 화살표 + t=30s 강제 종료 막대)
R6_Y = 408
d.t(224, R6_Y + 19, "6 유예 만료 SIGKILL", 13, BAD, KR, "end", 600)
d.arrow([(tx(5), R6_Y + 14), (tx(30) - 2, R6_Y + 14)], BAD, "bad", 1.4, dash="5 4")
d.t((tx(5) + tx(30)) // 2, R6_Y + 6, "PID 1 무응답 · 드레인 초과 시 30s 대기", 13, BAD, KR, "middle", 500)

# t=30s 강제 종료 막대 (배경 PAPER 로 수직 점선 마스킹)
d.o.append(f'<rect x="{tx(30)}" y="{R6_Y}" width="92" height="{BAR_H}" rx="4" fill="{PAPER}"/>')
d.o.append(
    f'<rect x="{tx(30)}" y="{R6_Y}" width="92" height="{BAR_H}" rx="4" '
    f'fill="{BAD}22" stroke="{BAD}" stroke-width="1.3"/>'
)
d.t(tx(30) + 46, R6_Y + 19, "SIGKILL 137", 12, BAD, MONO, "middle", 700)

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 476
d.legend(
    LEGEND_Y,
    [
        ("제어·전달", INFO),
        ("전파 지연", WARN),
        ("preStop 완충", ACC),
        ("정상 드레인", OK),
        ("만료 137", BAD),
    ],
)

out = d.save("02-02.graceful-shutdown-timeline.svg")
print("saved:", out)
