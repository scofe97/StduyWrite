#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence — Deployment RollingUpdate(maxSurge=1, maxUnavailable=0)에서 새 파드가 다른 노드(node-2)에 배정돼 RWO Multi-Attach 교착에 빠지는 과정과, ALT 결합 프래그먼트로 구 파드만 delete 시 구 RS 재생성 함정 대 kubectl scale rs --replicas=0 복구 순서를 대조한다. focal 은 구 RS 축소 전환 1곳.
"""RWO 볼륨 Deployment RollingUpdate Multi-Attach 교착·복구 시퀀스 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


class Seq13(Seq):
    """한글 KR 폰트·13px 가독성(kr-ratio >= 1.3%)을 지키는 Seq 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def lanes(self, names, y0=100, lane_w=196):
        self.LX = {}
        n = len(names)
        span = (self.w - 48) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 13, INK, KR if _has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 40, sub, 13 if _has_kr(sub) else 11, MUTED, KR if _has_kr(sub) else MONO, "middle", 400)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, actor, y1, y2):
        x = self.LX[actor]
        self.o.append(
            f'<rect x="{x - 4:.1f}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}12" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d:.1f} {y} L {x2 - 10 * d:.1f} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        fam = KR if _has_kr(label) else MONO
        sz = 13 if _has_kr(label) else 12
        self.t(mx, y - 10, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if _has_kr(sub) else MONO
            ssz = 13 if _has_kr(sub) else 12
            self.t(mx, y + 18, sub, ssz, MUTED, sfam, "middle", 400)

    def pill(self, actor, txt, y, c):
        x = self.LX[actor]
        sz = 13 if _has_kr(txt) else 12
        tw = sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in txt)
        w = tw + 20
        self.o.append(
            f'<rect x="{x - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" '
            f'rx="6" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        self.t(x, y + 5, txt, sz, c, KR if _has_kr(txt) else MONO, "middle", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W, H = 920, 648
assert W % 4 == 0 and H % 4 == 0

d = Seq13(
    W,
    H,
    "SEQUENCE · 01-02 §6",
    "Deployment RWO Multi-Attach 교착과 복구",
    "Deployment RollingUpdate(maxSurge=1, maxUnavailable=0)에서 새 파드가 다른 노드에 배정돼 Multi-Attach 교착에 빠지고, 구 파드 삭제만으로는 구 RS가 재생성해 실패하며, kubectl scale rs --replicas=0으로 구 RS를 내려 Detach 후 Attach에 성공하는 시퀀스 도식.",
    lead="구 파드만 지우면 구 RS가 재생성해 교착이 반복되고, 구 RS를 0으로 내려야 볼륨이 풀립니다",
)

# ── 4개 참여자 레인 (x = 122, 347.3, 572.7, 798) ──────────────────────────
L_DEP = "Deployment · 구 RS"
L_OLD = "구 파드 (node-1)"
L_ADC = "attachdetach 컨트롤러"
L_NEW = "새 파드 (node-2)"

d.lanes(
    [
        (L_DEP, "maxSurge=1, Unavail=0"),
        (L_OLD, "RWO 볼륨 보유"),
        (L_ADC, "VolumeAttachment"),
        (L_NEW, "RollingUpdate 생성"),
    ],
    y0=100,
    lane_w=196,
)
d.rails(572)

# 초기 상태 칩 (활성화 막대 위쪽에 분리 배치)
d.pill(L_OLD, "node-1 ATTACHED=true", 172, INFO)

# 활성화 막대 (상태 칩·가드 라벨과 겹치지 않게 구간 분할)
d.act(L_OLD, 196, 308)
d.act(L_ADC, 240, 276)
d.act(L_NEW, 212, 276)

# ── 1~2. RollingUpdate 교착 발생 ───────────────────────────────────────────
d.msg(L_DEP, L_NEW, "1 새 RS: 파드 생성 (node-2)", 220, INFO, "info")
d.msg(L_ADC, L_NEW, "2 FailedAttachVolume", 260, BAD, "bad", dash="4 3", sub="Multi-Attach (node-1 보유)")
d.pill(L_NEW, "ContainerCreating 교착", 300, BAD)

# ── ALT 결합 프래그먼트 (함정 vs 복구) ─────────────────────────────────────
FX, FY, FW, FH = 44, 328, 832, 240
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="{INK}05" stroke="{INK}38" stroke-width="1"/>')
# Operator tab (ALT, mono)
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>')
d.t(FX + 22, FY + 12, "ALT", 9, MUTED, MONO, "middle", 600)

# Region 1: 구 파드만 삭제 (함정)
d.t(FX + 56, FY + 15, "[함정: 구 파드만 delete]", 13, WARN, KR, "start", 600)
d.act(L_OLD, 372, 424)
d.act(L_ADC, 404, 424)
d.msg(L_DEP, L_OLD, "3a 구 RS 즉시 재생성", 380, WARN, "warn", sub="구 파드 삭제 직후 다시 생성")
d.msg(L_OLD, L_ADC, "node-1 RWO 재점유 · 교착 반복", 416, WARN, "warn", dash="4 3")

# ALT 구분선
DIV_Y = 440
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# Region 2: 구 RS scale=0 (복구)
d.t(FX + 16, DIV_Y + 20, "[복구: scale rs <구-RS> --replicas=0]", 13, OK, KR, "start", 600)
d.act(L_OLD, 480, 528)
d.act(L_ADC, 512, 556)
d.act(L_NEW, 536, 560)
d.msg(L_DEP, L_OLD, "3b 구 RS=0 · 구 파드 종료", 488, ACC, "acc", sub="새 파드 기동까지 순단")
d.msg(L_OLD, L_ADC, "node-1 Detach 완료", 524, OK, "ok", dash="4 3")
d.msg(L_ADC, L_NEW, "4 node-2 Attach · Running", 552, OK, "ok")

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 592
d.legend(
    LEGEND_Y,
    [
        ("정상 배치·보유", INFO),
        ("Multi-Attach 차단", BAD),
        ("재생성 교착 함정", WARN),
        ("구 RS=0 전환", ACC),
        ("Detach·Attach 복구", OK),
    ],
)

out = d.save("01-02.multi-attach-deadlock.svg")
print("saved:", out)
