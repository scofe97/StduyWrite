#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process
# 사실 출처: OrbStack Ubuntu 26.04.1(Linux 7.2.12 aarch64) 2026-12-21 실측 · Linux v6.12 kernel/cgroup/cgroup.c
"""호스트 준비부터 NS 진입, cgroup.procs PID 1 변환 등록, 다중 lowerdir pivot_root, 통신·CPU·OOM 검증까지 5단계 조립 파이프라인."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 488
LEG_Y = 444
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# Deterministic parametric layout (all multiples of 4)
LABEL_X, LABEL_W = 16, 88
X0, SLOT, CARD_W, CARD_H = 120, 156, 148, 68
HEAD_Y = 96
LANE_Y0, LANE_H = 148, 92


def card_x(step_idx):
    return X0 + SLOT * step_idx


def card_cx(step_idx):
    return card_x(step_idx) + CARD_W // 2


def lane_top(lane_idx):
    return LANE_Y0 + LANE_H * lane_idx


def card_y(lane_idx):
    return lane_top(lane_idx) + (LANE_H - CARD_H) // 2


def card_cy(lane_idx):
    return card_y(lane_idx) + CARD_H // 2


def badge(d_obj, cx, cy, num, c):
    d_obj.o.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>')
    d_obj.t(cx, cy + 4, str(num), 11, c, MONO, "middle", 700)


d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 04-03",
    "컨테이너 두 대 E2E 5단계 조립 흐름",
    "호스트에서 netns·veth와 cgroup v2를 준비하고, unshare·nsenter로 NS에 진입한 뒤, "
    "pivot_root 전에 cgroup.procs에 PID 1을 써 호스트 PID로 변환 등록하고, 다중 lowerdir OverlayFS와 pivot_root를 거쳐 통신·CPU·OOM을 검증하는 5단계 흐름.",
    lead="2026-12-21 실측 · 핵심 전환(3단계): pivot_root 전에 echo 1 > cgroup.procs 실행으로 PID 1 → 호스트 PID 변환",
)

STEPS = [
    ("1", "사전 준비", False),
    ("2", "NS 진입", False),
    ("3", "PID 등록", True),
    ("4", "루트 전환", False),
    ("5", "통합 검증", False),
]

LANES = [
    ("호스트", "HOST"),
    ("NS 셸", "SHELL"),
    ("커널", "KERNEL"),
]

# 1. Lane background bands & dividers (§2.1)
for k, (kr_name, en_key) in enumerate(LANES):
    yt = lane_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="{LABEL_X + LABEL_W}" y="{yt}" width="{W - LABEL_X - LABEL_W - 16}" height="{LANE_H}" fill="{INK}06"/>')
    d.line(LABEL_X, yt, W - 16, yt, RULE, 0.8)
    d.box(LABEL_X, yt + 8, LABEL_W, LANE_H - 16, PAPER2, RULE, 0.9, 6)
    d.t(LABEL_X + LABEL_W // 2, yt + 40, kr_name, 13, INK, KR, "middle", 600)
    d.t(LABEL_X + LABEL_W // 2, yt + 60, en_key, 11, MUTED, MONO, "middle")
d.line(LABEL_X, lane_top(len(LANES)), W - 16, lane_top(len(LANES)), RULE, 0.8)
d.line(LABEL_X + LABEL_W, LANE_Y0, LABEL_X + LABEL_W, lane_top(len(LANES)), RULE, 1.0)

# 2. Step column headers (§2.2, 1 focal step)
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = card_cx(j)
    stroke = ACC if is_focal else RULE
    fill = f"{ACC}22" if is_focal else PAPER2
    d.box(cx - 56, HEAD_Y, 112, 28, fill, stroke, 1.3 if is_focal else 0.9, 14)
    d.t(cx, HEAD_Y + 19, f"{num} · {label}", 12, ACC if is_focal else INK, KR, "middle", 600)

# Trigger label above lane column
d.t(LABEL_X + LABEL_W // 2, HEAD_Y + 19, "시작: 조립", 12, INFO, KR, "middle", 600)

# 3. Single-bend orthogonal connectors BEFORE nodes (§3.1)
# Node positions: (step, lane) -> (0,0), (1,1), (2,2)[focal], (3,1), (4,2)
d.arrow([(card_x(0) + CARD_W, card_cy(0)), (card_cx(1), card_cy(0)), (card_cx(1), card_y(1))], INFO, "info", 1.5)
d.arrow([(card_x(1) + CARD_W, card_cy(1)), (card_cx(2), card_cy(1)), (card_cx(2), card_y(2))], ACC, "acc", 1.7)
d.arrow([(card_x(2) + CARD_W, card_cy(2)), (card_cx(3), card_cy(2)), (card_cx(3), card_y(1) + CARD_H)], ACC, "acc", 1.7)
d.arrow([(card_x(3) + CARD_W, card_cy(1)), (card_cx(4), card_cy(1)), (card_cx(4), card_y(2))], OK, "ok", 1.5)

# 4. Nodes (exact 1 focal node at step 2, lane 2)
NODES = [
    (0, 0, "netns · cgroup", "veth · 40% · 200M", INFO, False),
    (1, 1, "unshare · nsenter", "4종 새 NS · --net=", INFO, False),
    (2, 2, "cgroup.procs", "PID 1 → 10981", ACC, True),
    (3, 1, "OverlayFS · pivot", "extra:base · /proc", WARN, False),
    (4, 2, "통신 · 자원 검증", "ping · 40% · 137", OK, False),
]

for step_idx, lane_idx, title, sub, tone, is_focal in NODES:
    x = card_x(step_idx)
    y = card_y(lane_idx)
    d.tone(x, y, CARD_W, CARD_H, tone, 6, "18" if is_focal else "14", 1.6 if is_focal else 1.2)
    t_kr = any("가" <= ch <= "힣" for ch in title)
    s_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(x + CARD_W // 2, y + 26, title, 12, tone if is_focal else INK, KR if t_kr else MONO, "middle", 700 if is_focal else 600)
    d.t(x + CARD_W // 2, y + 50, sub, 11.5 if not s_kr else 12, INK if is_focal else MUTED, KR if s_kr else MONO, "middle")

# 5. Transition badges (clear of lines and box borders)
badge(d, card_cx(1) + 20, card_cy(0), 2, INFO)
badge(d, card_cx(2) + 20, card_cy(1), 3, ACC)
badge(d, card_cx(3) + 20, card_cy(2), 4, ACC)
badge(d, card_cx(4) + 20, card_cy(1), 5, OK)

# 6. Legend
d.legend(
    LEG_Y,
    [
        ("PID 변환", ACC),
        ("사전·진입", INFO),
        ("루트 전환", WARN),
        ("통합 검증", OK),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "04-03.e2e-assembly-flow.svg")
d.save(out_path)
print(f"ok {pathlib.Path(out_path).name}")
