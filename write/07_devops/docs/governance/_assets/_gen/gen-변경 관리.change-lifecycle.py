#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""운영 변경 관리 — 요청·유형 판별·승인·실행·PIR/롤백 5단계 수명주기 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 변경 관리.md §3, ITIL 4 Change Enablement, DORA Streamlining Change Approval, Google SRE Release Engineering.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 812
LEG_Y = 768
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "GOVERNANCE · CHANGE LIFECYCLE FLOW",
    "운영 변경 5단계 수명주기와 유형별 분기 흐름",
    "변경 요청(PR·RFC)이 유형 판별을 거쳐 Standard(자동 게이트 통과 즉시 실행), Normal(영향 분석·SoD 승인·롤백 계획 후 작업 창 실행), Emergency(긴급 승인·선조치 후 사후 티켓) 세 경로로 나뉜 뒤, 실행·모니터링과 지표 판정을 거쳐 정상 종료 시 PIR·증적 저장, 이상 시 롤백 실행과 포스트모템 회고로 이어지는 흐름도.",
    lead="유형 판별이 승인 강도와 실행 시점을 가르고, 실행 뒤 지표 판정이 PIR 종결과 롤백·회고를 가릅니다.",
)


def pick_font(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


def oval(x, y, w, h, line1, line2, c=None):
    r = h // 2
    if c is None:
        d.box(x, y, w, h, PAPER2, RULE, 1.2, r)
        tc = INK
    else:
        d.tone(x, y, w, h, c, r=r, op="14", sw=1.3)
        tc = c
    d.t(x + w // 2, y + 24, line1, 14, tc, pick_font(line1), "middle", 600)
    d.t(x + w // 2, y + 44, line2, 12, MUTED, pick_font(line2), "middle")


def step2(x, y, w, h, line1, line2, c=INFO):
    d.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
    d.t(x + w // 2, y + 24, line1, 14, c, pick_font(line1), "middle", 600)
    d.t(x + w // 2, y + 44, line2, 12, MUTED, pick_font(line2), "middle")


def step3(x, y, w, h, line1, line2, line3, c):
    d.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
    d.t(x + w // 2, y + 22, line1, 14, c, pick_font(line1), "middle", 600)
    d.t(x + w // 2, y + 42, line2, 12, INK, pick_font(line2), "middle")
    d.t(x + w // 2, y + 60, line3, 12, MUTED, pick_font(line3), "middle")


def diamond(cx, cy, hw, hh, line1, line2, c=INFO, focal=False):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    if focal:
        d.o.append(f'<polygon points="{pts}" fill="{c}18" stroke="{c}" stroke-width="1.6"/>')
        tc = c
    else:
        d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.3"/>')
        tc = INK
    d.t(cx, cy - 4, line1, 14, tc, pick_font(line1), "middle", 600)
    d.t(cx, cy + 16, line2, 12, MUTED, pick_font(line2), "middle")


# 기준 좌표 (전부 4의 배수)
LX, CX, RX = 160, 460, 760
BW = 224

# ── 1. 연결선 (노드보다 먼저 그려 z-order 확보 · 전부 직각) ──────────────────
# Start Oval -> 유형 판별 Diamond
d.arrow([(CX, 148), (CX, 184)], MUTED, "ar", 1.4)

# 유형 판별 Diamond -> 3갈래
# Standard (Left)
d.arrow([(CX - 116, 232), (LX, 232), (LX, 320)], OK, "ok", 1.4)
d.t(252, 220, "Standard", 12, OK, MONO, "middle", 600)

# Normal (Down)
d.arrow([(CX, 280), (CX, 320)], WARN, "warn", 1.4)
d.t(CX + 16, 304, "Normal", 12, WARN, MONO, "start", 600)

# Emergency (Right)
d.arrow([(CX + 116, 232), (RX, 232), (RX, 320)], BAD, "bad", 1.4)
d.t(668, 220, "Emergency", 12, BAD, MONO, "middle", 600)

# 3갈래 -> Merge Bus (y=432) -> 실행·모니터링
d.line(LX, 392, LX, 432, OK, 1.4)
d.line(LX, 432, CX, 432, OK, 1.4)
d.line(CX, 392, CX, 432, WARN, 1.4)
d.line(RX, 392, RX, 432, BAD, 1.4)
d.line(RX, 432, CX, 432, BAD, 1.4)
d.arrow([(CX, 436), (CX, 468)], MUTED, "ar", 1.4)

# 실행·모니터링 -> 지표 판정 Diamond
d.arrow([(CX, 524), (CX, 560)], INFO, "info", 1.4)

# 지표 판정 Diamond -> 정상 (Left) / 이상 (Right)
EX_L, EX_R = 240, 680
d.arrow([(CX - 112, 604), (EX_L, 604), (EX_L, 680)], OK, "ok", 1.4)
d.t(292, 592, "정상", 12, OK, KR, "middle", 600)

d.arrow([(CX + 112, 604), (EX_R, 604), (EX_R, 680)], BAD, "bad", 1.4)
d.t(628, 592, "이상 · 임계 초과", 12, BAD, KR, "middle", 600)

# ── 2. 노드 ─────────────────────────────────────────────────────────────────
# Start
oval(CX - 120, 96, 240, 52, "변경 요청", "PR · RFC 티켓 연계")

# Decision 1 [Focal ACC]
diamond(CX, 232, 116, 48, "변경 유형 판별", "위험도 · 긴급성", ACC, focal=True)

# 3갈래 승인·준비 단계
step3(LX - BW // 2, 320, BW, 72, "사전 승인 경로", "CI · PR 자동 게이트", "상시 즉시 실행", OK)
step3(CX - BW // 2, 320, BW, 72, "영향 분석 · SoD 승인", "롤백 계획 · 동결 확인", "예약 작업 창 실행", WARN)
step3(RX - BW // 2, 320, BW, 72, "긴급 승인 · 선조치", "지휘자 · ECAB 승인", "복구 후 사후 티켓", BAD)

# Merge Point (flowchart convention: filled ink dot r=4)
d.o.append(f'<circle cx="{CX}" cy="432" r="4" fill="{INK}"/>')

# Execution & Monitoring
step2(CX - 132, 468, 264, 56, "실행 · 모니터링", "자동 배포 · 메트릭 · 롤백 트리거", INFO)

# Decision 2
diamond(CX, 604, 112, 44, "상태 · 지표 정상", "5xx · 지연 · SLO", INFO)

# End Ovals
oval(EX_L - 124, 680, 248, 56, "PIR · 증적 자동 저장", "목표 확인 · 티켓 종결", OK)
oval(EX_R - 124, 680, 248, 56, "롤백 실행 · 회고", "복구 · 포스트모템 연계", BAD)

# ── 3. 범례 ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("유형 판별", ACC),
        ("Standard · 정상", OK),
        ("Normal · 검토", WARN),
        ("긴급 · 롤백", BAD),
        ("실행 · 관측", INFO),
    ],
)

out_path = ASSETS / "변경 관리.change-lifecycle.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
