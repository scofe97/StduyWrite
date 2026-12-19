#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""PR 위험 등급 게이트 분기 — diff 경로·리소스·conftest 결과에 따라 Low·Medium·High 승인과 Checks API 결과를 가른다."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent
DD_LOCAL = ASSETS / "dd.py"
DD_FALLBACK = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
DD_PATH = DD_LOCAL if DD_LOCAL.exists() else DD_FALLBACK
_spec = importlib.util.spec_from_file_location("dd", DD_PATH)
_dd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_dd)
D = _dd.D
PAPER, PAPER2, INK, MUTED, SOFT, RULE = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.SOFT, _dd.RULE
ACC, OK, WARN, BAD, INFO = _dd.ACC, _dd.OK, _dd.WARN, _dd.BAD, _dd.INFO
KR, MONO = _dd.KR, _dd.MONO

W, H = 920, 624
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "GOVERNANCE · PR RISK TIER GATE & CHECKS API",
    "PR 위험 등급 분류와 동적 게이트 분기",
    "PR diff 경로, 변경 리소스, conftest 결과를 분석해 Low, Medium, High 세 위험 등급으로 나누고 각 등급별 리뷰 승인 요건과 GitHub Checks API 판정 결과를 보여 준다.",
    lead="모든 PR 에 같은 승인 절차를 걸지 않고 변경 영향 범위(blast radius)에 따라 게이트 강도를 동적으로 가릅니다",
)

def diamond(cx, cy, hw, hh, fill, stroke, sw=1.2):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

CX = 460
COL_W = 272
C1X, C2X, C3X = 20, 324, 628
C1C, C2C, C3C = C1X + COL_W // 2, C2X + COL_W // 2, C3X + COL_W // 2  # 156, 460, 764

# Start oval (INFO)
d.box(220, 92, 480, 40, PAPER2, INFO, sw=1.2, r=20)
d.t(CX, 116, "PR 이벤트 · diff 경로 · conftest 결과 입력", 13, INK, KR, "middle", 600)

d.arrow([(CX, 132), (CX, 160)], MUTED, "ar", 1.4)

# Step 1: Blast-radius / path analysis rect (INFO)
d.box(176, 164, 568, 48, PAPER2, INFO, sw=1.0, r=6)
d.t(CX, 184, "변경 영향 분석 (경로 · 리소스 · 정책 결과)", 13, INFO, KR, "middle", 600)
d.t(CX, 204, "docs/** · app/** · prod/iam·db·net · conftest", 11, MUTED, MONO)

d.arrow([(CX, 212), (CX, 240)], MUTED, "ar", 1.4)

# Decision diamond (FOCAL ACC)
diamond(CX, 288, 164, 44, f"{ACC}14", ACC, sw=1.4)
d.t(CX, 284, "위험 등급 판정", 13, ACC, KR, "middle", 600)
d.t(CX, 304, "경로 · blast radius", 12, INK, KR)

# 3 orthogonal exits from focal diamond
# Left -> Low
d.arrow([(CX - 164, 288), (C1C, 288), (C1C, 368)], OK, "ok", 1.4)
d.t(224, 276, "Low · docs/test", 12, OK, KR, "middle", 600)

# Center -> Medium
d.arrow([(CX, 332), (CX, 368)], WARN, "warn", 1.4)
d.t(CX + 12, 354, "Medium · app/", 12, WARN, KR, "start", 600)

# Right -> High
d.arrow([(CX + 164, 288), (C3C, 288), (C3C, 368)], BAD, "bad", 1.4)
d.t(696, 276, "High · prod IAM·DB", 12, BAD, KR, "middle", 600)

# Step 2: Gate requirement action boxes (rx=6)
# Low
d.tone(C1X, 372, COL_W, 76, OK, r=6, op="12", sw=1.1)
d.t(C1C, 396, "Low 게이트", 13, OK, KR, "middle", 600)
d.t(C1C, 416, "CI 린트 · conftest 통과", 12, INK, KR)
d.t(C1C, 436, "자동 승인 또는 1인 리뷰", 12, MUTED, KR)

# Medium
d.tone(C2X, 372, COL_W, 76, WARN, r=6, op="12", sw=1.1)
d.t(C2C, 396, "Medium 게이트", 13, WARN, KR, "middle", 600)
d.t(C2C, 416, "CI 빌드 · conftest 통과", 12, INK, KR)
d.t(C2C, 436, "팀원 1인 승인 필수", 12, MUTED, KR)

# High
d.tone(C3X, 372, COL_W, 76, BAD, r=6, op="12", sw=1.1)
d.t(C3C, 396, "High 게이트", 13, BAD, KR, "middle", 600)
d.t(C3C, 416, "CI · conftest · 변경 티켓", 12, INK, KR)
d.t(C3C, 436, "CODEOWNERS 보안·SRE 2인", 12, MUTED, KR)

# Arrows to terminal Checks API outcome ovals
d.arrow([(C1C, 448), (C1C, 488)], OK, "ok", 1.4)
d.t(C1C + 12, 472, "conclusion: success", 11, OK, MONO, "start")

d.arrow([(C2C, 448), (C2C, 488)], WARN, "warn", 1.4)
d.t(C2C + 12, 472, "conclusion: success", 11, WARN, MONO, "start")

d.arrow([(C3C, 448), (C3C, 488)], BAD, "bad", 1.4)
d.t(C3C + 12, 472, "action_required", 11, BAD, MONO, "start")

# Terminal outcome ovals (rx=20)
d.tone(C1X, 492, COL_W, 52, OK, r=20, op="14", sw=1.2)
d.t(C1C, 514, "머지 허용 (Auto-merge)", 13, OK, KR, "middle", 600)
d.t(C1C, 534, "Required Check 통과", 12, MUTED, KR)

d.tone(C2X, 492, COL_W, 52, WARN, r=20, op="14", sw=1.2)
d.t(C2C, 514, "팀 리뷰 후 머지", 13, WARN, KR, "middle", 600)
d.t(C2C, 534, "Required Check + 1인 승인", 12, MUTED, KR)

d.tone(C3X, 492, COL_W, 52, BAD, r=20, op="14", sw=1.2)
d.t(C3C, 514, "승인 대기 · 미충족 차단", 13, BAD, KR, "middle", 600)
d.t(C3C, 534, "보안·SRE 2인 + 티켓 확인", 12, MUTED, KR)

LEG_Y = 576
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("핵심 분기", ACC),
    ("입력·분석", INFO),
    ("Low 경로", OK),
    ("Medium 경로", WARN),
    ("High 통제", BAD),
])

out = ASSETS / "OPA·conftest·PR 위험 등급 게이트.pr-risk-gate.svg"
d.save(str(out))
print("wrote", out)
