#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""Karpenter Disruption 판단·회수 흐름도.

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

W, H = 920, 676
CX = 400
LX = 128
RX = 640
RW = 240
RCX = RX + RW // 2  # 760
DW, DH = 120, 40

Y0_TOP, Y0_H = 96, 56
Y1 = 228
Y2 = 348
Y3 = 468
Y4_TOP, Y4_H = 548, 56
LEG_Y = 632

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def diamond(d, cx, cy, dw, dh, fill=PAPER2, stroke=RULE, sw=1.1):
    pts = f"{cx},{cy - dh} {cx + dw},{cy} {cx},{cy + dh} {cx - dw},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


d = D(
    W,
    H,
    "FLOWCHART · KARPENTER DISRUPTION DECISION",
    "Karpenter Disruption 판단·회수 흐름",
    "Empty·Underutilized·Drifted 자발적 후보는 do-not-disrupt, NodePool disruption.budgets, "
    "PDB Eviction 검증을 차례로 거친 뒤 교체 필요 시 대체 NodeClaim 선제 기동과 Drain·EC2 종료로 이어집니다. "
    "Expired(expireAfter 초과) 강제 회수는 budgets 를 우회해 PDB Eviction 단계로 합류합니다.",
    lead="자발적 후보는 do-not-disrupt·budgets·PDB 3관문을 거치고, Expired 는 budgets 를 우회해 Drain 합니다",
)

# 1. 화살표 먼저 그림 (직각 배선만 사용, z-order 보장)
d.arrow([(CX, Y0_TOP + Y0_H), (CX, Y1 - DH)], INFO, "info", 1.5)
d.arrow([(CX, Y1 + DH), (CX, Y2 - DH)], MUTED, "ar", 1.5)
d.arrow([(CX, Y2 + DH), (CX, Y3 - DH)], MUTED, "ar", 1.5)
d.arrow([(CX, Y3 + DH), (CX, Y4_TOP)], OK, "ok", 1.5)
d.arrow([(548, Y4_TOP + Y4_H // 2), (RX, Y4_TOP + Y4_H // 2)], OK, "ok", 1.5)

# Forceful Expired -> D3 left (budgets 우회)
d.arrow([(LX, 376), (LX, Y3), (CX - DW, Y3)], INFO, "info", 1.4, dash="5 3")

# Right exit branches from D1, D2, D3
d.arrow([(CX + DW, Y1), (RX, Y1)], WARN, "warn", 1.5)
d.arrow([(CX + DW, Y2), (RX, Y2)], WARN, "warn", 1.5)
d.arrow([(CX + DW, Y3), (RX, Y3)], BAD, "bad", 1.5)

# Branch labels (세로선 옆은 start 정렬로 12px 이격, 가로선 위는 10px 이격)
d.t(CX + 12, 292, "아니오", 13, MUTED, KR, "start")
d.t(CX + 12, 412, "> 0", 12, MUTED, MONO, "start")
d.t(CX + 12, 532, "허용", 13, OK, KR, "start")

d.t(580, Y1 - 10, "예", 13, WARN, KR, "middle", 600)
d.t(580, Y2 - 10, "0 (상한)", 13, WARN, KR, "middle", 600)
d.t(580, Y3 - 10, "429 거부", 13, BAD, KR, "middle", 600)

d.t(204, Y3 - 12, "budgets 우회", 13, INFO, KR, "middle")
d.t(594, Y4_TOP + Y4_H // 2 - 10, "Ready", 11, OK, MONO, "middle", 600)

# 2. 시작 타원 (자발적 후보 + 강제 Expired)
d.box(CX - 172, Y0_TOP, 344, Y0_H, fill=PAPER2, stroke=INFO, sw=1.2, r=28)
d.t(CX, Y0_TOP + 22, "자발적 후보", 13, INK, KR, "middle", 600)
d.t(CX, Y0_TOP + 42, "Empty · Underutilized · Drifted", 11, INFO, MONO, "middle")

d.box(LX - 96, 320, 192, 56, fill=PAPER2, stroke=INFO, sw=1.2, r=28)
d.t(LX, 342, "Expired (강제)", 13, INK, KR, "middle", 600)
d.t(LX, 362, "expireAfter", 11, INFO, MONO, "middle")

# 3. 판단 마름모 3개 (색이 아니라 도형으로 판단 노드 구분)
diamond(d, CX, Y1, DW, DH, fill=PAPER2, stroke=MUTED, sw=1.1)
d.t(CX, Y1 - 2, "do-not-disrupt?", 12, INK, MONO, "middle", 600)
d.t(CX, Y1 + 16, "Pod · Node", 11, MUTED, MONO, "middle")

diamond(d, CX, Y2, DW, DH, fill=PAPER2, stroke=MUTED, sw=1.1)
d.t(CX, Y2 - 2, "budgets > 0?", 12, INK, MONO, "middle", 600)
d.t(CX, Y2 + 16, "NodePool 예산", 12, MUTED, KR, "middle")

diamond(d, CX, Y3, DW, DH, fill=PAPER2, stroke=MUTED, sw=1.1)
d.t(CX, Y3 - 2, "PDB 허용?", 13, INK, KR, "middle", 600)
d.t(CX, Y3 + 16, "Eviction API", 11, MUTED, MONO, "middle")

# 4. 우측 종료·보류 타원 3개
d.tone(RX, Y1 - 28, RW, 56, WARN, r=28, op="14", sw=1.2)
d.t(RCX, Y1 - 6, "후보 제외", 13, WARN, KR, "middle", 600)
d.t(RCX, Y1 + 14, "DisruptionBlocked", 11, MUTED, MONO, "middle")

d.tone(RX, Y2 - 28, RW, 56, WARN, r=28, op="14", sw=1.2)
d.t(RCX, Y2 - 6, "회수 대기", 13, WARN, KR, "middle", 600)
d.t(RCX, Y2 + 14, "다음 주기 대기", 12, MUTED, KR, "middle")

d.tone(RX, Y3 - 28, RW, 56, BAD, r=28, op="14", sw=1.2)
d.t(RCX, Y3 - 6, "차단 · 재시도", 13, BAD, KR, "middle", 600)
d.t(RCX, Y3 + 14, "Unconsolidatable", 11, MUTED, MONO, "middle")

# 5. Focal 실행 사각형 (유일한 ACC) + 정상 종료 타원 (OK)
d.tone(252, Y4_TOP, 296, Y4_H, ACC, r=6, op="18", sw=1.5)
d.t(CX, Y4_TOP + 22, "교체 시 NodeClaim 기동", 13, ACC, KR, "middle", 600)
d.t(CX, Y4_TOP + 42, "taint · Ready 대기", 12, INK, KR, "middle")

d.tone(RX, Y4_TOP, RW, Y4_H, OK, r=28, op="14", sw=1.2)
d.t(RCX, Y4_TOP + 22, "Cordon · Drain · 종료", 13, OK, KR, "middle", 600)
d.t(RCX, Y4_TOP + 42, "Eviction · EC2", 11, MUTED, MONO, "middle")

# 6. 범례 (본문에 쓰인 5색과 1:1 일치)
d.legend(
    LEG_Y,
    [
        ("후보 감지", INFO),
        ("제외·대기", WARN),
        ("PDB 차단", BAD),
        ("대체 기동", ACC),
        ("정상 종료", OK),
    ],
)

out = ASSETS / "01-02.disruption-decision-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")
