#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Cluster Autoscaler(ASG 경유) 와 Karpenter(EC2 Fleet 직접 호출) 노드 확장 경로 대조.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 504
LEG_Y = 452
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "ARCHITECTURE · CLUSTER AUTOSCALER VS KARPENTER",
    "Cluster Autoscaler 와 Karpenter 노드 확장 경로",
    "상단 Cluster Autoscaler 경로는 EBS PVC(az-a)가 붙은 Pending Pod를 감지해 ASG Desired 용량만 1 늘리므로 "
    "멀티 AZ·고정 타입 ASG에서 az-b 인스턴스가 기동되어 볼륨 부착이 실패할 수 있다. "
    "하단 Karpenter 경로는 Pending Pod 제약을 분석해 NodeClaim을 만들고 EC2 Fleet API를 직접 호출해 "
    "az-a에 적합한 인스턴스를 즉시 기동하고 바인딩한다.",
    lead="CA 는 고정 사양 ASG 용량만 조정하고, Karpenter 는 Pending Pod 제약으로 EC2 Fleet API 를 직접 호출합니다",
)

# ── 1. Zones (drawn first) ──────────────────────────────────────────────────
d.zone(16, 108, 928, 144, "CA · ASG 경유", size=13, c=MUTED)
d.zone(16, 280, 928, 144, "Karpenter · EC2 Fleet", size=13, c=ACC)

# 4-column horizontal alignment (all multiples of 4; wide arrow gaps >= 80px)
COLS = [
    (32, 152),   # col 0: 32..184   (gap 1: 80px, cx=224)
    (264, 164),  # col 1: 264..428  (gap 2: 96px, cx=476)
    (524, 176),  # col 2: 524..700  (gap 3: 80px, cx=740)
    (780, 148),  # col 3: 780..928
]
TOP_Y, BOT_Y, BOX_H = 136, 308, 96
TOP_CY = TOP_Y + BOX_H // 2  # 184
BOT_CY = BOT_Y + BOX_H // 2  # 356

# ── 2. Orthogonal Horizontal Connectors (drawn before boxes) ────────────────
# Top row (CA)
d.arrow([(184, TOP_CY), (262, TOP_CY)], WARN, "warn", 1.5)
d.t(224, TOP_CY - 12, "감지", 13, WARN, KR, "middle", 600)

d.arrow([(428, TOP_CY), (522, TOP_CY)], WARN, "warn", 1.5)
d.t(476, TOP_CY - 12, "ASG +1", 11, WARN, MONO, "middle", 600)

d.arrow([(700, TOP_CY), (778, TOP_CY)], BAD, "bad", 1.5)
d.t(740, TOP_CY - 12, "기동", 13, BAD, KR, "middle", 600)

# Bottom row (Karpenter)
d.arrow([(184, BOT_CY), (262, BOT_CY)], ACC, "acc", 1.6)
d.t(224, BOT_CY - 12, "분석", 13, ACC, KR, "middle", 600)

d.arrow([(428, BOT_CY), (522, BOT_CY)], ACC, "acc", 1.6)
d.t(476, BOT_CY - 12, "직접 호출", 13, ACC, KR, "middle", 600)

d.arrow([(700, BOT_CY), (778, BOT_CY)], OK, "ok", 1.6)
d.t(740, BOT_CY - 12, "기동", 13, OK, KR, "middle", 600)

# ── 3. Node Drawing Helper ──────────────────────────────────────────────────
def draw_node(col_idx, y, title, lines, col, focal=False, boxed=False):
    x, w = COLS[col_idx]
    cx = x + w // 2
    if focal:
        d.tone(x, y, w, BOX_H, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif boxed:
        d.box(x, y, w, BOX_H, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = INK
    else:
        d.tone(x, y, w, BOX_H, col, r=6, op="12", sw=1.2)
        t_col = col

    d.t(cx, y + 26, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    ys = [y + 52, y + 76]
    for idx, line in enumerate(lines):
        kr = has_kr(line)
        lc = INK if (focal and idx == 0) else MUTED
        d.t(cx, ys[idx], line, 13 if kr else 11, lc, KR if kr else MONO, "middle")


# Top row boxes (CA)
draw_node(0, TOP_Y, "Pending Pod", ["EBS PVC (az-a)", "4C · 16Gi"], INFO, boxed=True)
draw_node(1, TOP_Y, "CA 컨트롤러", ["시뮬레이션", "ASG API"], WARN)
draw_node(2, TOP_Y, "AWS ASG", ["고정 타입·멀티AZ", "AZ 미보장"], BAD)
draw_node(3, TOP_Y, "EC2 · Node", ["az-b 기동", "PVC 실패"], WARN, boxed=True)

# Bottom row boxes (Karpenter)
draw_node(0, BOT_Y, "Pending Pod", ["EBS PVC (az-a)", "4C · 16Gi"], INFO, boxed=True)
draw_node(1, BOT_Y, "Karpenter", ["NodeClaim", "후보 60종"], ACC, focal=True)
draw_node(2, BOT_Y, "EC2 Fleet API", ["az-a · 최적", "Spot · OD"], OK)
draw_node(3, BOT_Y, "EC2 · Node", ["az-a 등록", "Pod 바인딩"], OK)

# ── 4. Legend ───────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("입력 Pod", INFO),
        ("Karpenter 핵심", ACC),
        ("직접 배치", OK),
        ("ASG 경유", WARN),
        ("AZ 제약", BAD),
    ],
)

out = ASSETS / "01-01.karpenter-vs-ca-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")
