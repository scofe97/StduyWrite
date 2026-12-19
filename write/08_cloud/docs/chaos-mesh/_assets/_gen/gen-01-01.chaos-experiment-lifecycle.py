#!/usr/bin/env python3
# 사실 출처: Principles of Chaos Engineering, Chaos Mesh v2.8.10 공식 문서(define-chaos-experiment-scope, configure-enabled-namespace, status-check-in-workflow, define-scheduling-rules)
# 타입 스펙: type-flowchart
"""정상 상태 가설 정의부터 안전 가드레일 확인, 소규모 장애 주입, StatusCheck 기반 자동 중단·원복 및 재실험까지의 카오스 실험 수명주기."""
import importlib.util
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
if not os.path.exists(os.path.join(ASSETS, "dd.py")):
    _p = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    if _p.exists():
        _spec = importlib.util.spec_from_file_location("dd", _p)
        _mod = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        sys.modules["dd"] = _mod

from dd import D, INK, MUTED, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 624
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "CHAOS EXPERIMENT · GUARDRAIL & AUTO-ABORT FLOW",
    "안전 가드레일과 StatusCheck 자동 중단 흐름",
    "실험은 SLO p99 와 에러율로 정상 상태 가설을 정의하며 시작한다. 이어서 selector, mode: one, duration, 보호 네임스페이스 가드레일을 확인한 뒤 소규모 장애를 주입한다. 실행 중 StatusCheck 가 연속 감시하며 임계치를 위반하면 abortWithStatusCheck 로 즉시 중단·원복하고, 타임아웃·재시도·PDB 약점을 수정해 재실험한다. 정상 상태를 유지하면 가설이 통과해 Schedule 정기화로 이어진다.",
    lead="가설과 폭발 반경 가드레일을 먼저 고정하고, 장애 주입 중 StatusCheck 위반 시 즉시 원복 후 개선합니다",
)

# ── 1. Orthogonal Connectors (drawn before shapes) ──────────────────────────
d.arrow([(244, 156), (244, 190)], INFO, "info")
d.arrow([(244, 256), (244, 290)], WARN, "warn")
d.arrow([(244, 348), (244, 382)], INFO, "info")
d.arrow([(244, 480), (244, 514)], OK, "ok")
d.arrow([(368, 432), (478, 432)], BAD, "bad")
d.arrow([(652, 400), (652, 302)], WARN, "warn")
d.arrow([(652, 236), (652, 132), (390, 132)], WARN, "warn", dash="4 3")

# ── 2. Main Spine Shapes (cx = 244) ─────────────────────────────────────────
# Start Oval (rx=24)
d.tone(100, 108, 288, 48, INFO, r=24, op="12", sw=1.1)
d.t(244, 128, "정상 상태 가설 정의", 13, INK, KR, weight=600)
d.t(244, 146, "SLO p99 · 에러율", 13, INFO, KR)

# Step 1: Guardrail Check Rect
d.tone(60, 192, 368, 64, WARN, r=6, op="12", sw=1.1)
d.t(244, 218, "안전 가드레일 확인", 13, WARN, KR, weight=600)
d.t(244, 242, "selector · mode: one · duration · 보호 NS", 13, INK, KR)

# Step 2: Fault Injection Rect
d.tone(100, 292, 288, 56, INFO, r=6, op="12", sw=1.1)
d.t(244, 316, "소규모 장애 주입 실행", 13, INK, KR, weight=600)
d.t(244, 338, "Workflow · CRD 적용", 13, INFO, KR)

# Decision Diamond (Focal 1 — ACC): cx=244, cy=432, hw=124, hh=48
pts = "244,384 368,432 244,480 120,432"
d.o.append(f'<polygon points="{pts}" fill="{ACC}14" stroke="{ACC}" stroke-width="1.4"/>')
d.t(244, 428, "StatusCheck · SLO", 12, ACC, MONO, weight=600)
d.t(244, 448, "정상 유지 여부", 13, INK, KR)

# End Oval (YES — rx=24)
d.tone(100, 516, 288, 48, OK, r=24, op="12", sw=1.1)
d.t(244, 536, "가설 통과 · 실험 종료", 13, OK, KR, weight=600)
d.t(244, 554, "Schedule 정기화", 13, MUTED, KR)

# ── 3. Right Branch Shapes (cx = 652) ───────────────────────────────────────
d.tone(480, 400, 344, 64, BAD, r=6, op="12", sw=1.2)
d.t(652, 424, "즉시 중단 · 자동 원복", 13, BAD, KR, weight=600)
d.t(652, 448, "abortWithStatusCheck: true", 12, INK, MONO)

d.tone(480, 236, 344, 64, WARN, r=6, op="12", sw=1.1)
d.t(652, 260, "약점 수정 · 설정 보완", 13, WARN, KR, weight=600)
d.t(652, 284, "타임아웃 · 재시도 · PDB", 13, INK, KR)

# ── 4. Branch Labels ────────────────────────────────────────────────────────
d.t(260, 502, "정상 유지", 13, OK, KR, anchor="start", weight=600)
d.t(424, 418, "임계치 위반", 13, BAD, KR, weight=600)
d.t(668, 356, "원인 분석", 13, WARN, KR, anchor="start", weight=600)
d.t(524, 118, "수정 후 재실험", 13, WARN, KR, weight=600)

# ── 5. Legend ───────────────────────────────────────────────────────────────
d.legend(
    580,
    [
        ("가설·주입", INFO),
        ("가드레일·개선", WARN),
        ("SLO 판정", ACC),
        ("중단·원복", BAD),
        ("가설 통과", OK),
    ],
)

out = os.path.join(ASSETS, "01-01.chaos-experiment-lifecycle.svg")
d.save(out)
print("wrote", out)
