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
    from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D, esc = _dd.D, _dd.esc
    PAPER, PAPER2, INK, MUTED, SOFT, RULE = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.SOFT, _dd.RULE
    ACC, OK, BAD, INFO = _dd.ACC, _dd.OK, _dd.BAD, _dd.INFO
    KR, MONO = _dd.KR, _dd.MONO


def _fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


class IsolationD(D):
    """D 서브클래스: 폭 920 본문 가독성 목표(1.3% = 12px)에 맞춰 lead·범례를 12px로 출력한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 48 + len(lab) * 14


# Layout constants (4px grid, W=920 aligns legend line x=12..872)
W = 920
STACK_X = 88
STACK_W = 784  # 88 + 784 = 872 (= W - 48)
Y0 = 104
LAYER_H = 72
BARRIER_H = 56
EGRESS_Y = 200  # L2->L3 HTTPS egress boundary between L3 (104..176) and L2 (224..296)

# (tag, name, sub_l, comp_r, note_r, col, is_barrier, y, h)
rows = [
    (
        "L3",
        "외부 메타 감시 계층",
        "타 리전 · 외부 SaaS",
        "Healthchecks.io · Dead Man's Snitch",
        "PagerDuty 연동 · 내부 인프라 비의존",
        OK,
        False,
        104,
        LAYER_H,
    ),
    (
        "L2",
        "독립 관측 스택 계층",
        "별도 관리 클러스터 (최소: 전용 노드풀)",
        "Prometheus · Alertmanager",
        "분리 저장소 · DNS · 인증 · 채널",
        INFO,
        False,
        224,
        LAYER_H,
    ),
    (
        "분리선",
        "5대 의존 분리선 · Shared Fate(동반 장애) 차단",
        "계층 부품 아님 · L1 장애 전파 차단 경계",
        "자원 · 저장소 · DNS · 인증 · 채널",
        "공유 시 동반 장애 · 알림 전달 차단",
        ACC,
        True,
        312,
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
        384,
        LAYER_H,
    ),
]

STACK_BOT = 384 + LAYER_H  # 456
LEGEND_Y = STACK_BOT + 24  # 480
H = LEGEND_Y + 48  # 528
assert W % 4 == 0 and H % 4 == 0

d = IsolationD(
    W,
    H,
    "OBSERVABILITY ISOLATION · FAILURE DOMAIN LAYERS",
    "감시 대상과 관측·외부 메타 감시 의존 분리 경계",
    "감시 대상 워크로드(L1)와 독립 관측 스택(L2) 사이에 5대 의존 분리선(Shared Fate 차단)을 두고, 독립 관측 스택(L2)과 외부 메타 감시(L3) 사이는 HTTPS 송신망만 경계로 연결해 장애 전파와 알림 차단을 막는다.",
    lead="위로 올라갈수록 감시 대상과의 의존을 끊어, 워크로드 장애가 관측 스택을 마비시키거나 알림 전달을 막지 않게 분리합니다",
)

# Left-margin vertical isolation direction arrow (no rotate transform -> dd-overflow-check clean)
AX = 44
d.arrow([(AX, STACK_BOT - 12), (AX, Y0 + 44)], MUTED, "ar", sw=1.4)
d.t(AX, Y0 + 20, "독립성", 12, MUTED, KR, "middle", 600)
d.t(AX, Y0 + 36, "상승", 12, MUTED, KR, "middle", 400)

# L2 -> L3 HTTPS egress boundary divider (split line around centered label to avoid text-line touch)
d.line(STACK_X, EGRESS_Y, 296, EGRESS_Y, OK, 1.0, "4 4")
d.line(664, EGRESS_Y, STACK_X + STACK_W, EGRESS_Y, OK, 1.0, "4 4")
d.t(
    STACK_X + STACK_W // 2,
    EGRESS_Y + 4,
    "L2→L3 HTTPS 송신 경계 · 외부 송신망만 공유",
    12,
    MUTED,
    KR,
    "middle",
    600,
)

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
        ("외부 메타 감시", OK),
        ("독립 관측", INFO),
        ("의존 분리선", ACC),
        ("장애 원점", BAD),
    ],
)

out = d.save("02-01.observability-isolation-boundary.svg")
print("wrote", out)
