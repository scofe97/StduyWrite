#!/usr/bin/env python3
# 타입 스펙: type-layers
"""다층 정책 강제 계층 — 로컬(conftest)·Git/CI·Admission Controller 3층 보상 통제와 런타임 탐지."""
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
ACC, OK, WARN, INFO = _dd.ACC, _dd.OK, _dd.WARN, _dd.INFO
KR, MONO = _dd.KR, _dd.MONO

W, H = 920, 512
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "GOVERNANCE · MULTI-LAYER POLICY ENFORCEMENT",
    "다층 정책 강제와 보상 통제 계층",
    "로컬 conftest 검사, Git·CI 게이트, 클러스터 Admission Controller 3개 사전 통제 층과 런타임 사후 탐지 층이 앞 층의 우회 경로를 차례로 보완하는 구조를 보여 준다.",
    lead="runAsNonRoot 누락 · 0.0.0.0/0 개방이 앞 층을 우회해도 뒤 층이 차단하고, 잔여 위험은 런타임이 탐지합니다",
)

# Left margin direction indicator (two horizontal lines, no rotation)
AX = 44
d.t(AX, 108, "빠른", 12, MUTED, KR, "middle", 600)
d.t(AX, 124, "피드백", 12, MUTED, KR, "middle", 600)
d.arrow([(AX, 136), (AX, 396)], MUTED, "ar", 1.4)
d.t(AX, 416, "강제력", 12, MUTED, KR, "middle", 600)
d.t(AX, 432, "심화", 12, MUTED, KR, "middle", 600)

# Uniform layer stack (4 bands: h=64, gap=28, stride=92)
LX = 96
LW = 780
LH = 64
Y0 = 96
STRIDE = 92

layers = [
    (
        "L1 · 로컬",
        "로컬 · PR 사전 검사",
        "conftest test · Rego deny/warn",
        "훅 우회 가능",
        INFO,
        False,
        "미설치 · --no-verify 우회",
    ),
    (
        "L2 · CI",
        "Git · CI 정책 게이트",
        "Required Checks · opa test · CODEOWNERS",
        "직접 배포 우회",
        INFO,
        False,
        "kubectl apply · 콘솔 우회",
    ),
    (
        "L3 · 입구",
        "Admission Controller",
        "Gatekeeper · Kyverno · VAP (Deny)",
        "기동 후 변조 불가",
        ACC,
        True,
        "예외 승인 · 런타임 변조 잔여",
    ),
    (
        "L4 · 런타임",
        "런타임 탐지 · 감사",
        "Falco · K8s Audit Log",
        "사후 탐지·격리",
        OK,
        False,
        None,
    ),
]

# Compensating / escaped-risk arrows between layers
CX = LX + LW // 2  # 486 -> snap to multiple of 4
CX = 484
for i in range(len(layers) - 1):
    y1 = Y0 + i * STRIDE + LH
    y2 = Y0 + (i + 1) * STRIDE
    d.arrow([(CX, y1), (CX, y2 - 2)], WARN, "warn", 1.3)
    gap_note = layers[i][6]
    if gap_note:
        d.t(CX + 12, (y1 + y2) // 2 + 4, gap_note, 12, WARN, KR, "start")

# Layer bands
for i, (tag, name, vals, limit, col, focal, _) in enumerate(layers):
    y = Y0 + i * STRIDE
    if focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(LX, y, LW, LH, PAPER2, col, sw=1.0, r=6)

    # Index tag pill
    d.o.append(f'<rect x="{LX + 12}" y="{y + 20}" width="88" height="24" rx="4" fill="{col}22" stroke="{col}" stroke-width="0.9"/>')
    d.t(LX + 56, y + 36, tag, 12, col, KR, "middle", 700)

    # Layer title + concrete tools/values
    d.t(LX + 116, y + 26, name, 14, ACC if focal else INK, KR, "start", 600)
    val_ascii = not any("가" <= c <= "힣" for c in vals)
    d.t(LX + 116, y + 48, vals, 11 if val_ascii else 12, INK if focal else MUTED, MONO if val_ascii else KR, "start")

    # Right-side boundary / residual note
    badge_col = OK if col == OK else WARN
    d.t(LX + LW - 16, y + 36, limit, 12, badge_col, KR, "end", 600)

LEG_Y = Y0 + (len(layers) - 1) * STRIDE + LH + 28  # 464
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("Admission 관문", ACC),
    ("로컬·CI 통제", INFO),
    ("런타임 탐지", OK),
    ("우회·잔여 위험", WARN),
])

out = ASSETS / "OPA·conftest·PR 위험 등급 게이트.policy-enforcement-layers.svg"
d.save(str(out))
print("wrote", out)
