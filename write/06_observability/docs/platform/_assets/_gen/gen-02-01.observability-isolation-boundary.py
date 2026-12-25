#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""감시 대상·독립 관측 스택·외부 메타 감시의 3단 분리와 Shared Fate 차단 경계 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D = _dd.D
    PAPER, PAPER2, INK, MUTED, SOFT, RULE = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.SOFT, _dd.RULE
    ACC, OK, BAD, INFO = _dd.ACC, _dd.OK, _dd.BAD, _dd.INFO
    KR, MONO = _dd.KR, _dd.MONO


def _fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


# Layout constants (4px grid, W=920 aligns legend line x=12..872)
W = 920
STACK_X = 88
STACK_W = 784  # 88 + 784 = 872 (= W - 48)
Y0 = 104
LAYER_H = 72
BARRIER_H = 56

# (tag, name, sub_l, comp_r, note_r, col, is_barrier, y, h)
rows = [
    (
        "L3",
        "외부 메타 감시 계층",
        "타 리전 · 외부 SaaS",
        "Healthchecks.io · Dead Man's Snitch",
        "PagerDuty 연동 · 감시 대상 비의존",
        OK,
        False,
        104,
        LAYER_H,
    ),
    (
        "L2",
        "독립 관측 스택 계층",
        "전용 관리 클러스터",
        "Prometheus · Alertmanager",
        "별도 노드풀 · TSDB · DNS",
        INFO,
        False,
        188,
        LAYER_H,
    ),
    (
        "분리선",
        "의존 분리 경계 (Shared Fate 차단)",
        "구성요소가 아닌 5대 의존 분리선",
        "자원 · 저장소 · DNS · 인증 · 채널",
        "공유 시 동반 장애 · 알림 차단",
        ACC,
        True,
        276,
        BARRIER_H,
    ),
    (
        "L1",
        "감시 대상 워크로드 계층",
        "장애 발생 원점 영역",
        "앱 · CoreDNS · DB · LB",
        "관측 의존 차단 영역",
        BAD,
        False,
        348,
        LAYER_H,
    ),
]

STACK_BOT = 348 + LAYER_H  # 420
LEGEND_Y = STACK_BOT + 24  # 444
H = LEGEND_Y + 48  # 492
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "OBSERVABILITY ISOLATION · FAILURE DOMAIN LAYERS",
    "감시 대상과 관측·외부 메타 감시 의존 분리 경계",
    "감시 대상 워크로드(L1)와 독립 관측 스택(L2), 외부 메타 감시(L3) 사이에 점선 의존 분리선을 두어 감시 대상 장애가 관측 시스템을 마비시키거나 알림 전달을 막는 동반 장애를 차단한다.",
    lead="위로 올라갈수록 감시 대상과의 의존을 끊어, 워크로드 장애가 관측 스택을 마비시키거나 알림 전달을 막지 않게 분리합니다",
)

# Left-margin vertical isolation direction arrow (no rotate transform -> dd-overflow-check clean)
AX = 44
d.arrow([(AX, STACK_BOT - 12), (AX, Y0 + 44)], MUTED, "ar", sw=1.4)
d.t(AX, Y0 + 20, "독립성", 12, MUTED, KR, "middle", 600)
d.t(AX, Y0 + 36, "상승", 12, MUTED, KR, "middle", 400)

# Draw stacked horizontal bands (L3 -> L2 -> dashed boundary -> L1)
for tag, name, sub_l, comp_r, note_r, col, is_barrier, y, h in rows:
    if is_barrier:
        # Dashed barrier strip (focal 1곳, ACC): clearly not a component layer
        d.o.append(
            f'<rect x="{STACK_X}" y="{y}" width="{STACK_W}" height="{h}" rx="6" '
            f'fill="{col}14" stroke="{col}" stroke-width="1.4" stroke-dasharray="6 4"/>'
        )
        d.t(STACK_X + 28, y + 33, tag, 12, col, KR, "middle", 600)
        d.line(STACK_X + 56, y + 10, STACK_X + 56, y + h - 10, col, 0.8, "3 3")
        d.t(STACK_X + 72, y + 24, name, 14, col, _fam(name), "start", 600)
        d.t(STACK_X + 72, y + 44, sub_l, 12, INK, _fam(sub_l), "start")
        d.t(STACK_X + STACK_W - 20, y + 24, comp_r, 12, col, _fam(comp_r), "end", 600)
        d.t(STACK_X + STACK_W - 20, y + 44, note_r, 12, MUTED, _fam(note_r), "end")
    else:
        d.tone(STACK_X, y, STACK_W, h, col, r=6, op="12", sw=1.0)
        d.t(STACK_X + 28, y + 41, tag, 13, col, MONO, "middle", 600)
        d.line(STACK_X + 56, y + 12, STACK_X + 56, y + h - 12, RULE, 0.8)
        d.t(STACK_X + 72, y + 30, name, 14, INK, _fam(name), "start", 600)
        d.t(STACK_X + 72, y + 52, sub_l, 12, MUTED, _fam(sub_l), "start")
        d.t(STACK_X + STACK_W - 20, y + 30, comp_r, 12, col, _fam(comp_r), "end", 600)
        d.t(STACK_X + STACK_W - 20, y + 52, note_r, 12, MUTED, _fam(note_r), "end")

d.legend(
    LEGEND_Y,
    [
        ("감시 대상 비의존", OK),
        ("독립 관측", INFO),
        ("의존 분리선", ACC),
        ("장애 원점", BAD),
    ],
)

out = d.save("02-01.observability-isolation-boundary.svg")
print("wrote", out)
