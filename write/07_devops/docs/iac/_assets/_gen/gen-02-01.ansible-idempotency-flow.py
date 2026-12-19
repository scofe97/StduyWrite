#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""02-01 Ansible 멱등성(Idempotency) 판정 흐름도 — 선언형 모듈 vs command·shell.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 02-01.Ansible 아키텍처·Inventory·멱등성.md §4.
공식 근거: Ansible Documentation (Intro to Playbooks · command/shell modules · Error Handling · Handlers).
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


def rounded_elbow(pts, r=8):
    out = [f"M {pts[0][0]} {pts[0][1]}"]
    for i in range(1, len(pts) - 1):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        dx1 = 0 if x1 == x0 else (1 if x1 > x0 else -1)
        dy1 = 0 if y1 == y0 else (1 if y1 > y0 else -1)
        dx2 = 0 if x2 == x1 else (1 if x2 > x1 else -1)
        dy2 = 0 if y2 == y1 else (1 if y2 > y1 else -1)
        ax, ay = x1 - dx1 * r, y1 - dy1 * r
        bx, by = x1 + dx2 * r, y1 + dy2 * r
        out.append(f"L {ax} {ay} Q {x1} {y1} {bx} {by}")
    out.append(f"L {pts[-1][0]} {pts[-1][1]}")
    return " ".join(out)


def diamond(d, cx, cy, rx, ry, stroke, fill_op="12", sw=1.2):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{stroke}{fill_op}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def oval(d, cx, y, w, h, stroke, fill_op="14", sw=1.2):
    r = h // 2
    d.o.append(
        f'<rect x="{cx - w // 2}" y="{y}" width="{w}" height="{h}" rx="{r}" '
        f'fill="{stroke}{fill_op}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def merge_dot(d, cx, cy, r=4):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/>')


# ── 1. 좌표 상수 (모든 좌표 4의 배수, W=960) ──────────────────────────────────
W = 960
CX_ROOT = 460
CX_L1 = 144    # 선언형 조회 · ok 경로
CX_L2 = 356    # 선언형 변경 · changed 경로
CX_R1 = 564    # command·shell 스킵·false -> ok 합류 경로
CX_R2 = 780    # command·shell 실행 · changed 경로

LEG_Y = 668
H = LEG_Y + 52  # 720 (여유 28 >= 16)

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    eyebrow="ANSIBLE · IDEMPOTENCY DECISION FLOW",
    title="선언형 모듈과 command·shell 의 멱등성 판정 분기",
    desc=(
        "Task 실행 시 선언형 모듈은 현재 상태를 조회해 목표와 같으면 ok로 건너뛰고 다르면 변경 후 changed와 Handler notify를 발생시키며, "
        "command·shell은 creates·removes 조건으로 스킵하거나 실행 후 changed_when 평가로 ok와 changed를 구분하는 흐름도."
    ),
    lead="선언형 모듈은 목표 상태를 먼저 대조해 스킵하지만, command·shell 은 방어 조건이 없으면 매번 changed 를 반환합니다.",
)

# ── 2. 연결선 (z-order 1: 도형 아래) ──────────────────────────────────────────
# Start -> Root Diamond
d.arrow([(CX_ROOT, 136), (CX_ROOT, 164)], c=MUTED, m="ar", sw=1.4)

# Root Diamond -> Left (예: 선언형 모듈)
d.path(rounded_elbow([(340, 204), (CX_L1, 204), (CX_L1, 276)], r=8), c=INFO, sw=1.5, m="info")

# Root Diamond -> Right (아니오: command·shell)
d.path(rounded_elbow([(580, 204), (CX_R2, 204), (CX_R2, 276)], r=8), c=WARN, sw=1.5, m="warn")

# Left: 현재 상태 조회 -> 목표 상태 일치?
d.arrow([(CX_L1, 328), (CX_L1, 364)], c=INFO, m="info", sw=1.4)

# Left: 목표 상태 일치? -> 예 (직진 아래 -> ok · 스킵)
d.arrow([(CX_L1, 436), (CX_L1, 596)], c=OK, m="ok", sw=1.5)

# Left: 목표 상태 일치? -> 아니오 (오른쪽 -> 변경 적용)
d.path(rounded_elbow([(240, 400), (CX_L2, 400), (CX_L2, 480)], r=8), c=WARN, sw=1.5, m="warn")

# Left: 변경 적용 -> changed · notify
d.arrow([(CX_L2, 532), (CX_L2, 596)], c=WARN, m="warn", sw=1.5)

# Right: creates·removes? -> 예 (왼쪽 -> 합류점 (CX_R1, 512) 거쳐 ok · 스킵)
d.path(rounded_elbow([(676, 312), (CX_R1, 312), (CX_R1, 508)], r=8), c=OK, sw=1.5)
d.arrow([(CX_R1, 516), (CX_R1, 596)], c=OK, m="ok", sw=1.5)

# Right: creates·removes? -> 아니오 (아래 -> 명령 실행)
d.arrow([(CX_R2, 348), (CX_R2, 396)], c=WARN, m="warn", sw=1.4)

# Right: 명령 실행 -> changed_when 참?
d.arrow([(CX_R2, 444), (CX_R2, 476)], c=WARN, m="warn", sw=1.4)

# Right: changed_when 참? -> false (왼쪽 -> 합류점 (CX_R1, 512))
d.arrow([(676, 512), (CX_R1 + 6, 512)], c=OK, m="ok", sw=1.5)

# Right: changed_when 참? -> true (아래 -> changed · notify)
d.arrow([(CX_R2, 548), (CX_R2, 596)], c=BAD, m="bad", sw=1.5)

# ── 3. 도형 (z-order 2: 타원=시작/종료, 사각형=단계, 마름모=분기, 점=합류) ────
# Start Oval
oval(d, CX_ROOT, 100, 168, 36, MUTED, fill_op="16", sw=1.1)
d.t(CX_ROOT, 123, "Task 실행", 13, INK, KR, "middle", 700)

# Root Decision Diamond (Focal 1곳: ACC)
diamond(d, CX_ROOT, 204, 120, 40, ACC, fill_op="1A", sw=1.6)
d.t(CX_ROOT, 198, "선언형 모듈?", 13, ACC, KR, "middle", 700)
d.t(CX_ROOT, 216, "apt·copy·systemd", 12, INK, MONO, "middle", 400)

# Left Step 1: 현재 상태 조회 (Rectangle)
d.tone(CX_L1 - 96, 276, 192, 52, INFO, r=6, op="12", sw=1.2)
d.t(CX_L1, 298, "현재 상태 조회", 13, INK, KR, "middle", 600)
d.t(CX_L1, 318, "패키지·파일·유닛", 13, MUTED, KR, "middle", 400)

# Left Decision 2: 목표 상태 일치? (Diamond)
diamond(d, CX_L1, 400, 96, 36, INFO, fill_op="12", sw=1.2)
d.t(CX_L1, 404, "목표 상태 일치?", 13, INK, KR, "middle", 600)

# Left Step 2: 변경 적용 (Rectangle)
d.tone(CX_L2 - 84, 480, 168, 52, INFO, r=6, op="12", sw=1.2)
d.t(CX_L2, 502, "변경 적용", 13, INK, KR, "middle", 600)
d.t(CX_L2, 522, "선언 상태 반영", 13, MUTED, KR, "middle", 400)

# Right Decision 1: creates·removes? (Diamond)
diamond(d, CX_R2, 312, 104, 36, WARN, fill_op="12", sw=1.2)
d.t(CX_R2, 308, "creates·removes?", 12, WARN, MONO, "middle", 700)
d.t(CX_R2, 326, "충족 시 스킵", 13, MUTED, KR, "middle", 400)

# Right Step 2: 명령 실행 (Rectangle)
d.tone(CX_R2 - 92, 396, 184, 48, WARN, r=6, op="12", sw=1.2)
d.t(CX_R2, 417, "명령 실행", 13, INK, KR, "middle", 600)
d.t(CX_R2, 435, "rc·stdout", 12, MUTED, MONO, "middle", 400)

# Right Decision 3: changed_when 참? (Diamond)
diamond(d, CX_R2, 512, 104, 36, WARN, fill_op="12", sw=1.2)
d.t(CX_R2, 508, "changed_when?", 12, WARN, MONO, "middle", 700)
d.t(CX_R2, 526, "기본: 항상 참", 13, MUTED, KR, "middle", 400)

# Merge Dot (small filled ink dot r=4)
merge_dot(d, CX_R1, 512, r=4)

# Terminal Ovals (y=596..640, h=44, rx=22)
oval(d, CX_L1, 596, 148, 44, OK, fill_op="18", sw=1.3)
d.t(CX_L1, 623, "ok · 스킵", 13, OK, KR, "middle", 700)

oval(d, CX_L2, 596, 184, 44, WARN, fill_op="18", sw=1.3)
d.t(CX_L2, 623, "changed · notify", 12, WARN, MONO, "middle", 700)

oval(d, CX_R1, 596, 168, 44, OK, fill_op="18", sw=1.3)
d.t(CX_R1, 623, "ok (스킵·미변경)", 13, OK, KR, "middle", 700)

oval(d, CX_R2, 596, 184, 44, BAD, fill_op="18", sw=1.3)
d.t(CX_R2, 623, "changed · notify", 12, BAD, MONO, "middle", 700)

# ── 4. 분기 라벨 (세로 선은 좌/우 정렬로 선과 이격) ─────────────────────────────
d.t(244, 192, "예", 13, INFO, KR, "middle", 700)
d.t(680, 192, "아니오 (command·shell)", 13, WARN, KR, "middle", 700)

d.t(CX_L1 - 12, 476, "예", 13, OK, KR, "end", 700)
d.t(300, 388, "아니오", 13, WARN, KR, "middle", 700)

d.t(620, 300, "예", 13, OK, KR, "middle", 700)
d.t(CX_R2 + 12, 376, "아니오", 13, WARN, KR, "start", 700)

d.t(620, 500, "false", 12, OK, MONO, "middle", 700)
d.t(CX_R2 + 12, 576, "true", 12, BAD, MONO, "start", 700)

# ── 5. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("핵심 분기(Focal)", ACC),
        ("선언형 검사", INFO),
        ("스킵·변경 없음", OK),
        ("변경·조건 평가", WARN),
        ("미방어 재변경", BAD),
    ],
)

out = ASSETS / "02-01.ansible-idempotency-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")
