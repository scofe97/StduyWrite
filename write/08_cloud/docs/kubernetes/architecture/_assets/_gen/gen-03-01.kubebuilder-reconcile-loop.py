#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Kubebuilder Manager · Controller(For/Owns/Predicate) · Workqueue · Reconcile 분기 아키텍처.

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


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def draw_zone(d, x, y, w, h, label, size=12, c=MUTED):
    """구역 사각형 + 내부 상단 여백 라벨 (테두리 겹침 방지)."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(x + 16, y + 20, label, size, c, KR if has_kr(label) else MONO, "start", 600)


def node_card(d, x, y, w, h, title, line2, line3=None, c=INFO, focal=False):
    sw = 1.4 if focal else 1.2
    op = "18" if focal else "12"
    d.tone(x, y, w, h, c, r=6, op=op, sw=sw)
    cx = x + w / 2
    if line3 is None:
        d.t(cx, y + h / 2 - 4, title, 13, c, KR if has_kr(title) else MONO, "middle", 600)
        d.t(cx, y + h / 2 + 15, line2, 12, MUTED, KR if has_kr(line2) else MONO, "middle", 400)
    else:
        d.t(cx, y + 22, title, 13, c, KR if has_kr(title) else MONO, "middle", 600)
        d.t(cx, y + 41, line2, 12, INK, KR if has_kr(line2) else MONO, "middle", 400)
        d.t(cx, y + 58, line3, 12, MUTED, KR if has_kr(line3) else MONO, "middle", 400)


W, H = 920, 588
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES · KUBEBUILDER OPERATOR",
    "Kubebuilder Manager 와 Reconcile 루프",
    "Manager 의 Shared Cache 와 Leader Election 아래 Controller 가 For·Owns·Predicate 로 Workqueue 에 적재하고 Reconcile 이 삭제 분기와 일반 조정을 처리하는 구조",
    lead="Watch 이벤트를 Predicate 로 거른 뒤 Workqueue 와 멱등 Reconcile 로 spec·status·Finalizer 를 분리 처리"
)

# ── 1. 구역 (z-order: zones → arrows → nodes) ─────────────────────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 100, 168, 344
Z2_X, Z2_Y, Z2_W, Z2_H = 272, 100, 624, 344
draw_zone(d, Z1_X, Z1_Y, Z1_W, Z1_H, "K8s API")
draw_zone(d, Z2_X, Z2_Y, Z2_W, Z2_H, "Manager")

# 노드 좌표 상수 (모두 4의 배수, 라벨 하단 y+20 에서 16px 이상 이격)
API_X, API_Y, API_W, API_H = 40, 136, 136, 64
STS_X, STS_Y, STS_W, STS_H = 40, 360, 136, 60
EXT_X, EXT_Y, EXT_W, EXT_H = 24, 464, 168, 56

CAC_X, CAC_Y, CAC_W, CAC_H = 292, 136, 212, 52
LDR_X, LDR_Y, LDR_W, LDR_H = 544, 136, 332, 52

CTL_X, CTL_Y, CTL_W, CTL_H = 292, 240, 172, 68
QUE_X, QUE_Y, QUE_W, QUE_H = 500, 240, 140, 68
REC_X, REC_Y, REC_W, REC_H = 676, 240, 200, 68

NRM_X, NRM_Y, NRM_W, NRM_H = 292, 360, 264, 64
DEL_X, DEL_Y, DEL_W, DEL_H = 604, 360, 272, 64

# ── 2. 직교 화살표 (노드보다 먼저 그려 z-order 확보) ──────────────────────
# 2-1. API Server -> Shared Cache (Watch)
d.path(f"M {API_X + API_W} 156 H {CAC_X - 2}", INFO, 1.4, m="info")
d.t((API_X + API_W + CAC_X) / 2, 148, "Watch", 12, INFO, MONO, "middle", 600)

# 2-2. Shared Cache -> Controller (수직 하강)
d.path(f"M {CTL_X + 88} {CAC_Y + CAC_H} V {CTL_Y - 2}", INFO, 1.4, m="info")

# 2-3. Leader Election -> Reconcile (리더 보유 시 활성, 점선)
d.path(f"M {REC_X + 100} {LDR_Y + LDR_H} V {REC_Y - 2}", WARN, 1.2, m="warn", dash="4 3")
d.t(REC_X + 112, 218, "리더 활성", 12, WARN, KR, "start", 600)

# 2-4. Controller -> Workqueue -> Reconcile (수평 직선)
d.path(f"M {CTL_X + CTL_W} 274 H {QUE_X - 2}", INFO, 1.4, m="info")
d.path(f"M {QUE_X + QUE_W} 274 H {REC_X - 2}", INFO, 1.4, m="info")

# 2-5. Reconcile -> Workqueue (에러 재큐잉 루프, 점선, r=8 꺾임 — 상단 여유 24px)
d.path(
    f"M {REC_X + 36} {REC_Y} V 224 Q {REC_X + 36} 216 {REC_X + 28} 216 "
    f"H {QUE_X + 80} Q {QUE_X + 72} 216 {QUE_X + 72} 224 V {QUE_Y - 2}",
    WARN, 1.2, m="warn", dash="4 3"
)
d.t((QUE_X + 72 + REC_X + 36) / 2, 208, "err 재큐잉", 12, WARN, KR, "middle", 600)

# 2-6. Reconcile -> 일반 조정 (미삭제 시, r=8 꺾임 — 위아래 여유 24px)
d.path(
    f"M {REC_X + 40} {REC_Y + REC_H} V 328 Q {REC_X + 40} 336 {REC_X + 32} 336 "
    f"H {NRM_X + 144} Q {NRM_X + 136} 336 {NRM_X + 136} 344 V {NRM_Y - 2}",
    OK, 1.4, m="ok"
)
d.t(564, 328, "미삭제", 12, OK, KR, "middle", 600)

# 2-7. Reconcile -> 삭제 분기 (수직 직선)
d.path(f"M {REC_X + 100} {REC_Y + REC_H} V {DEL_Y - 2}", BAD, 1.4, m="bad")
d.t(REC_X + 112, 336, "삭제 시", 12, BAD, KR, "start", 600)

# 2-8. 일반 조정 -> API Server (Child SSA, 좌측 채널로 직교 상승)
d.path(
    f"M {NRM_X} 376 H 232 Q 224 376 224 368 V 192 Q 224 184 216 184 H {API_X + API_W + 2}",
    OK, 1.4, m="ok"
)
d.t(234, 276, "SSA", 12, OK, MONO, "start", 600)

# 2-9. 일반 조정 -> /status (Status().Update(), 수평 직선)
d.path(f"M {NRM_X} 396 H {STS_X + STS_W + 2}", OK, 1.4, m="ok")
d.t((STS_X + STS_W + NRM_X) / 2, 414, "Status()", 12, OK, MONO, "middle", 600)

# 2-10. 삭제 분기 -> 외부 리소스 (하단 채널로 직교 좌향)
d.path(
    f"M {DEL_X + 136} {DEL_Y + DEL_H} V 484 Q {DEL_X + 136} 492 {DEL_X + 128} 492 H {EXT_X + EXT_W + 2}",
    BAD, 1.4, m="bad"
)
d.t(468, 484, "외부 정리", 12, BAD, KR, "middle", 600)

# ── 3. 노드 카드 ─────────────────────────────────────────────────────────
node_card(d, API_X, API_Y, API_W, API_H, "API Server", "CR · Child", c=INFO)
node_card(d, STS_X, STS_Y, STS_W, STS_H, "/status", "Subresource", c=OK)
node_card(d, EXT_X, EXT_Y, EXT_W, EXT_H, "외부 리소스", "Cloud · DB", c=BAD)

node_card(d, CAC_X, CAC_Y, CAC_W, CAC_H, "Shared Cache", "Informer", c=INFO)
node_card(d, LDR_X, LDR_Y, LDR_W, LDR_H, "Leader Election", "Lease 리더", c=WARN)

node_card(d, CTL_X, CTL_Y, CTL_W, CTL_H, "Controller", "For · Owns · Watches", "Predicate", c=INFO)
node_card(d, QUE_X, QUE_Y, QUE_W, QUE_H, "Workqueue", "Key · 지수 백오프", c=INFO)
node_card(d, REC_X, REC_Y, REC_W, REC_H, "Reconcile(req)", "deletionTimestamp", c=ACC, focal=True)

node_card(d, NRM_X, NRM_Y, NRM_W, NRM_H, "일반 조정", "Child SSA · Status()", c=OK)
node_card(d, DEL_X, DEL_Y, DEL_W, DEL_H, "삭제 분기", "Finalizer 정리·제거", c=BAD)

# ── 4. 범례 ──────────────────────────────────────────────────────────────
LEG_Y = 540
assert H - (LEG_Y + 24) >= 16
d.legend(LEG_Y, [
    ("감시·큐잉", INFO),
    ("일반 조정·상태", OK),
    ("리더·재큐잉", WARN),
    ("삭제·Finalizer", BAD),
    ("Reconcile 핵심", ACC),
])

d.save("03-01.kubebuilder-reconcile-loop.svg")
