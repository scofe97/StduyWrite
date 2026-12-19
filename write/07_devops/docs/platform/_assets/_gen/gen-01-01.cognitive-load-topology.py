#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""01-01 §3 — 티켓 큐 병목(안티패턴) vs Team Topologies X-as-a-Service 상호작용 구조 대비.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 01-01 §3 「플랫폼 팀과 상호작용 모드」.
공식 근거: Team Topologies Key Concepts(4 team types, 3 interaction modes), CNCF Platforms White Paper.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 960, 524
ZONE_Y, ZONE_H, ZONE_W = 96, 360, 452
LZ_X, RZ_X = 16, 492
TEAM_Y, TEAM_W, TEAM_H = 136, 132, 52
MID_Y, MID_H = 236, 64
BOT_Y, BOT_H = 344, 96
LEG_Y = 476

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def zone_box(d, x, y, w, h, label, stroke_c):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PAPER2}" '
        f'stroke="{stroke_c}" stroke-width="0.9" stroke-dasharray="5 4"/>'
    )
    d.t(x + 12, y + 20, label, 12, MUTED, MONO, "start", 600)


def funnel_path(x1, y1, x2, y2, mid_y, r=8):
    """수직 → 수평 → 수직 직각 둥근 경로."""
    dx = 1 if x2 > x1 else -1
    return (
        f"M {x1} {y1} "
        f"V {mid_y - r} "
        f"Q {x1} {mid_y} {x1 + dx * r} {mid_y} "
        f"H {x2 - dx * r} "
        f"Q {x2} {mid_y} {x2} {mid_y + r} "
        f"V {y2}"
    )


d = D(
    W,
    H,
    "PLATFORM · 01-01 · ARCHITECTURE",
    "티켓 병목 안티패턴 vs X-as-a-Service 플랫폼 토폴로지",
    "좌측은 세 Stream-aligned 팀이 인프라 요청을 티켓 큐에 몰아 넣어 Ops 팀 수동 처리에서 병목이 생기는 안티패턴을 보이고, "
    "우측은 세 Stream-aligned 팀이 X-as-a-Service 셀프서비스 API와 Golden Path를 통해 Platform 팀이 추상화한 CI/CD, K8s, 관측성, 보안 기반을 대기 없이 소비하는 구조를 대비한다.",
    "티켓 기반 수동 인계는 팀이 늘수록 대기가 누적되고, X-as-a-Service 는 셀프서비스 경계로 병목을 제거합니다",
)

# ── 1. 구역 2개 (flat zone ≤ 3, 노드 위 여백 40px ≥ 16px) ────────────────
zone_box(d, LZ_X, ZONE_Y, ZONE_W, ZONE_H, "ANTI-PATTERN: TICKET QUEUE", f"{BAD}88")
zone_box(d, RZ_X, ZONE_Y, ZONE_W, ZONE_H, "TEAM TOPOLOGIES: X-AS-A-SERVICE", f"{OK}88")

# 팀 중심 x 좌표
L_TEAMS = [LZ_X + 16, LZ_X + 160, LZ_X + 304]  # 32, 176, 320
R_TEAMS = [RZ_X + 16, RZ_X + 160, RZ_X + 304]  # 508, 652, 796
L_CX = [x + TEAM_W // 2 for x in L_TEAMS]       # 98, 242, 386
R_CX = [x + TEAM_W // 2 for x in R_TEAMS]       # 574, 718, 862

# ── 2. 연결선 (z-order 상 박스보다 먼저 그림, 100% 직각 경로) ───────────
# 좌측: 3개 팀 → 티켓 큐 병목으로 fan-in 수렴
d.path(funnel_path(L_CX[0], TEAM_Y + TEAM_H, 184, MID_Y, 212), c=BAD, sw=1.5, m="bad")
d.path(f"M {L_CX[1]} {TEAM_Y + TEAM_H} V {MID_Y}", c=BAD, sw=1.5, m="bad")
d.path(funnel_path(L_CX[2], TEAM_Y + TEAM_H, 300, MID_Y, 212), c=BAD, sw=1.5, m="bad")

# 좌측: 티켓 큐 → Ops 팀 수동 처리
d.path(f"M {L_CX[1]} {MID_Y + MID_H} V {BOT_Y}", c=BAD, sw=1.5, m="bad")
d.t(L_CX[1] + 18, MID_Y + MID_H + 26, "수동 인계 · 대기", 13, BAD, KR, "start", 600)

# 우측: 3개 팀 → X-as-a-Service 병렬 수직 호출 (대기 없는 독립 소비)
for cx in R_CX:
    d.path(f"M {cx} {TEAM_Y + TEAM_H} V {MID_Y}", c=OK, sw=1.5, m="ok")

# 우측: X-as-a-Service → Platform 팀 추상화 기반
d.path(f"M {R_CX[1]} {MID_Y + MID_H} V {BOT_Y}", c=OK, sw=1.5, m="ok")
d.t(R_CX[1] + 18, MID_Y + MID_H + 26, "자동 프로비저닝", 13, OK, KR, "start", 600)

# ── 3. 좌측 노드 (안티패턴: 티켓 병목) ───────────────────────────────────
for i, x in enumerate(L_TEAMS):
    cx = x + TEAM_W // 2
    d.tone(x, TEAM_Y, TEAM_W, TEAM_H, INFO, 6, "12", 1.1)
    d.t(cx, TEAM_Y + 22, f"제품 팀 {chr(65 + i)}", 13, INK, KR, "middle", 600)
    d.t(cx, TEAM_Y + 41, "Stream-aligned", 11, MUTED, MONO, "middle")

# 티켓 큐 병목 박스
d.tone(88, MID_Y, 308, MID_H, BAD, 6, "16", 1.4)
d.t(242, MID_Y + 26, "티켓 큐 병목", 14, BAD, KR, "middle", 600)
d.t(242, MID_Y + 48, "Collaboration 남용 · 대기 누적", 13, MUTED, KR, "middle")

# Ops 팀 수동 처리 박스
d.tone(LZ_X + 16, BOT_Y, 420, BOT_H, BAD, 6, "0C", 1.1)
d.t(242, BOT_Y + 28, "Ops 팀 (수동 티켓 처리)", 14, INK, KR, "middle", 600)
d.t(242, BOT_Y + 54, "배포 · K8s · DB · 보안 개별 작업", 13, MUTED, KR, "middle")
d.t(242, BOT_Y + 78, "팀 수 증가 → 대기 선형 폭증", 13, BAD, KR, "middle", 600)

# ── 4. 우측 노드 (Team Topologies: X-as-a-Service) ──────────────────────
for i, x in enumerate(R_TEAMS):
    cx = x + TEAM_W // 2
    d.tone(x, TEAM_Y, TEAM_W, TEAM_H, INFO, 6, "12", 1.1)
    d.t(cx, TEAM_Y + 22, f"제품 팀 {chr(65 + i)}", 13, INK, KR, "middle", 600)
    d.t(cx, TEAM_Y + 41, "Stream-aligned", 11, MUTED, MONO, "middle")

# Focal 1곳: X-as-a-Service 셀프서비스 API / Golden Path
d.tone(RZ_X + 16, MID_Y, 420, MID_H, ACC, 6, "18", 1.6)
d.t(718, MID_Y + 26, "X-as-a-Service · 셀프서비스 API", 14, ACC, KR, "middle", 600)
d.t(718, MID_Y + 48, "Golden Path · 표준 템플릿 · 가드레일", 13, INK, KR, "middle")

# Platform 팀 기반 박스 + 4개 추상화 역량
d.tone(RZ_X + 16, BOT_Y, 420, BOT_H, OK, 6, "0E", 1.2)
d.t(718, BOT_Y + 26, "Platform 팀 (내부 제품 추상화)", 14, OK, KR, "middle", 600)

CAPS = ["CI/CD", "K8s", "관측성", "보안 정책"]
CAP_W, CAP_GAP = 88, 12
CAP_X0 = RZ_X + 32  # 524
CAP_Y, CAP_H = BOT_Y + 44, 36  # 388, 36 (bottom 424, inner pad 16px)
for idx, label in enumerate(CAPS):
    cx0 = CAP_X0 + idx * (CAP_W + CAP_GAP)
    d.box(cx0, CAP_Y, CAP_W, CAP_H, PAPER, OK, 1.0, 4)
    fam_c = KR if any("가" <= ch <= "힣" for ch in label) else MONO
    d.t(cx0 + CAP_W // 2, CAP_Y + 23, label, 13, INK, fam_c, "middle", 600)

# ── 5. 범례 ─────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("제품 팀", INFO),
        ("티켓 병목", BAD),
        ("X-as-a-Service", ACC),
        ("플랫폼 기반", OK),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(ASSETS / "01-01.cognitive-load-topology.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)
