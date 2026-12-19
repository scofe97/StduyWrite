#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""SSA(Server-Side Apply) fieldManager 공존 · 409 Conflict · force=true 인수 시퀀스.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_width(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class KrSeq(Seq):
    """한글 여부에 따라 KR/MONO 폰트를 갈라 쓰는 시퀀스 래퍼."""

    def actor(self, key, cx, y0, w, h, title, sub, focal=False):
        if not hasattr(self, "LX"):
            self.LX = {}
        self.LX[key] = cx
        if focal:
            self.tone(cx - w / 2, y0, w, h, ACC, r=6, op="14", sw=1.4)
            tcol = ACC
        else:
            self.box(cx - w / 2, y0, w, h, PAPER2, RULE, 1.0, r=6)
            tcol = INK
        self.t(cx, y0 + 20, title, 13, tcol, KR if has_kr(title) else MONO, "middle", 600)
        self.t(cx, y0 + 38, sub, 12, MUTED, KR if has_kr(sub) else MONO, "middle", 400)

    def act_bar(self, key, y1, y2):
        cx = self.LX[key]
        self.o.append(
            f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}0F" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def call_msg(self, a, b, label, y, c=INFO, mk="info", dash=None, lx=None, size=12, mask=False):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        pad_a = 8 if a == "api" else 6
        pad_b = 8 if b == "api" else 6
        self.path(f"M {x1 + pad_a * d} {y} L {x2 - (pad_b + 2) * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        fam = KR if has_kr(label) else MONO
        if mask:
            tw = text_width(label, size) + 12
            self.o.append(
                f'<rect x="{mx - tw / 2:.1f}" y="{y - 8 - size + 1:.1f}" width="{tw:.1f}" '
                f'height="{size + 4}" rx="2" fill="{PAPER}"/>'
            )
        self.t(mx, y - 8, label, size, c, fam, "middle", 600)

    def state_pill(self, key, txt, y, c=OK, size=12):
        cx = self.LX[key]
        fam = KR if has_kr(txt) else MONO
        w = text_width(txt, size) + 24
        self.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" '
            f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        self.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" '
            f'rx="4" fill="{c}18" stroke="none"/>'
        )
        self.t(cx, y + 4, txt, size, c, fam, "middle", 600)


W, H = 920, 604
assert W % 4 == 0 and H % 4 == 0

d = KrSeq(
    W, H,
    "KUBERNETES · SERVER-SIDE APPLY",
    "SSA 필드 소유권 공존과 충돌 해소",
    "argocd 와 hpa 가 Deployment 필드를 분리 소유해 공존하고 kubectl 경합 시 409 Conflict 뒤 force=true 로 소유권을 인수하는 시퀀스",
    lead="서로 다른 필드는 managedFields 에 분리 기록되어 공존하고, 동일 필드 수정은 409 Conflict 로 차단"
)

Y_ACT = 96
H_ACT = 48
Y_RAIL_TOP = Y_ACT + H_ACT + 4  # 148
Y_RAIL_BOT = 532

# 참여자 4개 — API Server 를 3번째 레인에 두어 hpa·kubectl 과 직접 인접시킨다
d.actor("argocd", 112, Y_ACT, 152, H_ACT, "argocd", "GitOps 배포")
d.actor("hpa", 308, Y_ACT, 152, H_ACT, "hpa", "오토스케일러")
d.actor("api", 548, Y_ACT, 184, H_ACT, "API Server", "managedFields", focal=True)
d.actor("kubectl", 804, Y_ACT, 160, H_ACT, "kubectl", "운영자 CLI")

# 1. 라이프라인 (z-order: 선 → 프레임 → 활성 막대 → 메시지)
for x in d.LX.values():
    d.line(x, Y_RAIL_TOP, x, Y_RAIL_BOT, RULE, 1.0, "3 5")

# 2. OPT Combined Fragment (API Server + kubectl 두 참여 레인만 감싼다)
FRAG_X, FRAG_Y, FRAG_W, FRAG_H = 516, 424, 324, 100
d.o.append(
    f'<rect x="{FRAG_X}" y="{FRAG_Y}" width="{FRAG_W}" height="{FRAG_H}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FRAG_X}" y="{FRAG_Y}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FRAG_X + 22, FRAG_Y + 13, "OPT", 11, MUTED, MONO, "middle", 600)
d.t(FRAG_X + 56, FRAG_Y + 13, "[force=true]", 11, MUTED, MONO, "start", 400)

# 3. API Server 활성 막대
d.act_bar("api", 172, 224)
d.act_bar("api", 248, 296)
d.act_bar("api", 360, 408)
d.act_bar("api", 460, 512)

# 4. 단계별 메시지 (4px 그리드, 행 간격 ≥ 36px)
# Phase 1: argocd -> API Server (spec.template.image)
d.call_msg("argocd", "api", "PATCH spec.template.image", 180, INFO, "info", lx=220, mask=True)
d.call_msg("api", "argocd", "200 OK · argocd 소유", 216, OK, "ok", dash="4 3", lx=220)

# Phase 2: hpa -> API Server (spec.replicas=5)
d.call_msg("hpa", "api", "PATCH spec.replicas=5", 256, INFO, "info")
d.call_msg("api", "hpa", "200 OK · 분리 공존", 292, OK, "ok", dash="4 3")

# managedFields 공존 상태 칩 (API Server 레인 위, 위아래 충분한 여유)
d.state_pill("api", "template→argocd | replicas→hpa", 328, OK, size=12)

# Phase 3: kubectl -> API Server (spec.replicas=3 충돌)
d.call_msg("kubectl", "api", "PATCH spec.replicas=3", 368, INFO, "info")
d.call_msg("api", "kubectl", "409 Conflict (hpa 소유)", 404, BAD, "bad", dash="4 3")

# Phase 4: OPT [force=true] 소유권 인수 (내부 레인 교차 없어 배경 마스크 생략)
d.call_msg("kubectl", "api", "PATCH replicas=3&force=true", 468, ACC, "acc", size=11)
d.call_msg("api", "kubectl", "200 OK · replicas→kubectl", 504, OK, "ok", dash="4 3", size=11)

# 5. 범례 (LEG_Y + 24 <= H - 16)
LEG_Y = 556
assert H - (LEG_Y + 24) >= 16
d.legend(LEG_Y, [
    ("SSA 요청", INFO),
    ("200 OK 공존", OK),
    ("409 충돌 거부", BAD),
    ("force=true 인수", ACC),
])

d.save("03-01.ssa-field-manager-conflict.svg")
