#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""운영 자동화 5대 안전장치(Kill Switch·Cooldown·Blast Radius·Dry-Run·RBAC 감사) 통과 분기 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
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

# ── 레이아웃 좌표 (type-flowchart conventions, 모든 좌표 4의 배수) ────────────
# 폭 920 -> 1.3% 기준 = 11.96px (12~13px 한글 전부 목표치 충족)
W, H = 920, 780
CX = 264          # 주 결정 축 중심 x
DW = 160          # 마름모 반폭 (x: 104..424)
DH = 40           # 마름모 반높이 (높이 80)
RX = 560          # 우측 분기 상자 시작 x (화살표 길이 560-424 = 136px)
RW = 324          # 우측 상자 폭 (x: 560..884, 우측 여백 36px)
GAP = 36          # 세로 화살표 길이 (36*4 = 144 > 136 -> short 경고 없음)
LEG_Y = 732
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "FLOWCHART · 03-01 · AUTOMATION SAFETY GUARDRAILS",
    "장애 증폭을 막는 운영 자동화 5대 안전장치 분기",
    "운영 자동화 트리거가 들어오면 Kill Switch, 15분 Cooldown 창, 1노드·10% Blast Radius 상한, "
    "Dry-Run 모드를 차례로 통과한 요청만 최소 권한 RBAC 으로 실행하고 감사 로그를 남긴다. "
    "조건에 걸린 요청은 즉시 중단, 스킵, 사람 승인 에스컬레이션, 또는 변경 계획 기록으로 갈라진다.",
    lead="도형은 역할을 구분하고(타원=시작·종료, 마름모=판단, 사각형=실행), 5단계 관문을 모두 통과해야 실제 변경을 실행합니다",
)


def oval(cx, y, w, h, line1, line2, stroke, col1=INK):
    d.box(cx - w // 2, y, w, h, PAPER2, stroke, 1.3, r=h // 2)
    d.t(cx, y + 20, line1, 13, col1, KR, "middle", 600)
    fam2 = KR if any("가" <= ch <= "힣" for ch in line2) else MONO
    sz2 = 12 if fam2 == KR else 11
    d.t(cx, y + 38, line2, sz2, MUTED, fam2, "middle", 400)


def action_rect(x, y, w, h, line1, line2, stroke, col1=INK):
    d.box(x, y, w, h, PAPER2, stroke, 1.3, r=6)
    cx = x + w // 2
    d.t(cx, y + 20, line1, 13, col1, KR, "middle", 600)
    fam2 = KR if any("가" <= ch <= "힣" for ch in line2) else MONO
    sz2 = 12 if fam2 == KR else 11
    d.t(cx, y + 38, line2, sz2, MUTED, fam2, "middle", 400)


def diamond(cx, cy, line1, line2, focal=False):
    pts = f"{cx},{cy - DH} {cx + DW},{cy} {cx},{cy + DH} {cx - DW},{cy}"
    if focal:
        d.o.append(
            f'<polygon points="{pts}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.6"/>'
        )
        c1, c2 = ACC, INK
    else:
        d.o.append(
            f'<polygon points="{pts}" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.1"/>'
        )
        c1, c2 = INK, MUTED
    d.t(cx, cy - 4, line1, 13, c1, KR, "middle", 600)
    d.t(cx, cy + 16, line2, 11, c2, MONO, "middle", 600 if focal else 400)


# ── 1. 시작 타원 (y=96..144) ─────────────────────────────────────────────────
Y_START = 96
H_NODE = 48
oval(CX, Y_START, 296, H_NODE, "자동화 트리거 수신", "alert=NodeDiskFull", MUTED, INK)
d.arrow([(CX, Y_START + H_NODE), (CX, Y_START + H_NODE + GAP)], MUTED, "ar", 1.4)

# ── 2. 4개 판단 마름모 + 우측 분기 (stride = 2*DH + GAP = 116) ───────────────
# (line1, line2, focal, r_label, r_col, r_mk, r_kind, r_t1, r_t2, d_label, d_col, d_mk)
DECISIONS = [
    (
        "Kill Switch 활성?",
        "global_pause=true",
        False,
        "예 · 중단",
        BAD,
        "bad",
        "oval",
        "즉시 중단 · 상태 유지",
        "ABORT · 운영 알림",
        "아니오 (off)",
        MUTED,
        "ar",
    ),
    (
        "Cooldown 창 내 재실행?",
        "last_run < 15m",
        False,
        "예 · 억제",
        WARN,
        "warn",
        "oval",
        "실행 스킵 · 폭풍 차단",
        "cooldown=15m 유지",
        "아니오 (경과)",
        MUTED,
        "ar",
    ),
    (
        "Blast Radius ≤ 한도?",
        "targets <= 1 (10%)",
        True,
        "아니오 · 초과",
        WARN,
        "warn",
        "rect",
        "사람 승인 에스컬레이션",
        "ChatOps 승인 대기",
        "예 (≤10%)",
        ACC,
        "acc",
    ),
    (
        "Dry-Run 모드 활성?",
        "dry_run=true",
        False,
        "예 · 모의",
        INFO,
        "info",
        "oval",
        "변경 계획(diff)만 기록",
        "실변경 0건 · 로그 저장",
        "아니오 (실행)",
        OK,
        "ok",
    ),
]

STRIDE = 2 * DH + GAP  # 116
Y_D0_TOP = Y_START + H_NODE + GAP  # 180

for i, (l1, l2, focal, rl, rc, rmk, rkind, rt1, rt2, dl, dc, dmk) in enumerate(DECISIONS):
    top = Y_D0_TOP + i * STRIDE
    cy = top + DH
    diamond(CX, cy, l1, l2, focal=focal)

    # 우측 갈래 화살표 + 라벨
    d.arrow([(CX + DW, cy), (RX, cy)], rc, rmk, 1.5)
    d.t((CX + DW + RX) // 2, cy - 10, rl, 12, rc, KR, "middle", 600)

    # 우측 결과 도형 (타원=종료, 사각형=에스컬레이션 액션)
    if rkind == "oval":
        oval(RX + RW // 2, cy - H_NODE // 2, RW, H_NODE, rt1, rt2, rc, rc)
    else:
        action_rect(RX, cy - H_NODE // 2, RW, H_NODE, rt1, rt2, rc, rc)

    # 아래쪽 통과 화살표 + 라벨 (세로선 오른쪽 12px 띄워 start 정렬)
    bot = top + 2 * DH
    d.arrow([(CX, bot), (CX, bot + GAP)], dc, dmk, 1.5 if focal else 1.4)
    d.t(CX + 12, bot + GAP // 2 + 4, dl, 12, dc, KR, "start", 600 if focal else 400)

# ── 3. 최종 최소 권한 실행(사각형) → 완료(타원) ──────────────────────────────
Y_EXEC = Y_D0_TOP + len(DECISIONS) * STRIDE  # 180 + 464 = 644
EXEC_W = 320
action_rect(
    CX - EXEC_W // 2,
    Y_EXEC,
    EXEC_W,
    H_NODE,
    "최소 권한 RBAC 실행",
    "scoped_role=node-drain",
    OK,
    OK,
)
# 실행 → 완료 화살표 (길이 560 - 424 = 136px)
d.arrow([(CX + EXEC_W // 2, Y_EXEC + H_NODE // 2), (RX, Y_EXEC + H_NODE // 2)], OK, "ok", 1.5)
d.t((CX + EXEC_W // 2 + RX) // 2, Y_EXEC + H_NODE // 2 - 10, "감사 기록", 12, OK, KR, "middle", 600)

oval(
    RX + RW // 2,
    Y_EXEC,
    RW,
    H_NODE,
    "실행 완료 · 감사 로그",
    "audit_id=aud-319",
    OK,
    OK,
)

# ── 4. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("즉시 중단", BAD),
        ("억제·승인 전환", WARN),
        ("핵심 한도(Focal)", ACC),
        ("모의 검증", INFO),
        ("최소 권한 실행", OK),
    ],
)

out = ASSETS / "03-01.automation-safety-guards.svg"
d.save(str(out))
print(f"wrote {out.name}")
