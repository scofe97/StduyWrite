#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""02-01 Ansible Agentless 푸시 아키텍처 — Control Node 에서 Managed Node 까지.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 02-01.Ansible 아키텍처·Inventory·멱등성.md §2.
공식 근거: Ansible Documentation (Basic Concepts · Overview Architecture · remote_tmp · WinRM).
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


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def rounded_elbow(pts, r=8):
    """직각(orthogonal) 점 목록을 r=8 둥근 꺾임 SVG path 로 변환한다."""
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


# ── 1. 좌표 상수 (모든 값 4의 배수, W=960) ────────────────────────────────────
W = 960
ZONE_Y = 104
ZONE_H = 344
CZ_X, CZ_W = 20, 348   # Control Node zone: 20..368
MZ_X, MZ_W = 592, 348  # Managed Nodes zone: 592..940

LEG_Y = ZONE_Y + ZONE_H + 24  # 472
H = LEG_Y + 52                # 524 (여유 52 - 24 = 28 >= 16)

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    eyebrow="ANSIBLE · AGENTLESS PUSH ARCHITECTURE",
    title="Control Node 에서 Managed Node 까지의 푸시 실행",
    desc=(
        "Control Node가 Playbook, Inventory, group_vars·host_vars, Modules를 읽어 "
        "SSH 또는 WinRM으로 임시 Python 모듈을 Managed Nodes의 web·db 그룹에 푸시·실행·삭제하고 "
        "setup Facts와 ok·changed·failed JSON 결과를 반환하는 구조도."
    ),
    lead="상주 에이전트 없이 SSH·WinRM 으로 임시 Python 모듈을 전송·실행·삭제하고 JSON 상태와 Facts 를 반환합니다.",
)

# ── 2. Zones (z-order 1: 배경 위, 화살표 아래) ────────────────────────────────
d.zone(CZ_X, ZONE_Y, CZ_W, ZONE_H, "CONTROL NODE", size=12, c=MUTED)
d.zone(MZ_X, ZONE_Y, MZ_W, ZONE_H, "MANAGED NODES", size=12, c=MUTED)

# Control Node 입력 묶음 점선 프레임
d.o.append(
    f'<rect x="32" y="128" width="324" height="124" rx="6" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="3 3"/>'
)

# ── 3. 화살표 (z-order 2: 노드 아래) ──────────────────────────────────────────
# Control Node 입력 묶음 -> ansible-playbook
d.arrow([(194, 252), (194, 284)], c=INFO, m="info", sw=1.5)

# 1. Push Arrow: ansible-playbook -> Managed Nodes 임시 실행
push_path = rounded_elbow([(352, 316), (404, 316), (404, 164), (608, 164)], r=8)
d.path(push_path, c=ACC, sw=1.6, m="acc")

# Managed Nodes: 임시 실행 -> [web], [db] (직선 수직 포트로 겹침 방지)
d.arrow([(684, 196), (684, 232)], c=INFO, m="info", sw=1.4)
d.arrow([(848, 196), (848, 232)], c=INFO, m="info", sw=1.4)

# Managed Nodes: [web], [db] -> setup Facts · JSON
d.arrow([(684, 340), (684, 376)], c=OK, m="ok", sw=1.4)
d.arrow([(848, 340), (848, 376)], c=OK, m="ok", sw=1.4)

# 3. Return Arrow (dashed): setup Facts · JSON -> 결과 집계 · Facts
d.arrow([(608, 404), (352, 404)], c=OK, m="ok", sw=1.5, dash="5 4")

# ── 4. Control Node 내부 노드 (z-order 3) ─────────────────────────────────────
inputs = [
    (40, 136, 148, 48, "Playbook", "Tasks"),
    (200, 136, 148, 48, "Inventory", "정적 · 동적"),
    (40, 196, 148, 48, "Vars", "group·host_vars"),
    (200, 196, 148, 48, "Modules", "builtin"),
]
for x, y, w, h, title, sub in inputs:
    d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
    cx = x + w // 2
    d.t(cx, y + 20, title, 12, INK, MONO, "middle", 600)
    s_kr = has_kr(sub)
    d.t(cx, y + 38, sub, 13 if s_kr else 12, MUTED, KR if s_kr else MONO, "middle", 400)

# Focal 1곳: ansible-playbook
d.tone(36, 284, 316, 64, ACC, r=6, op="18", sw=1.5)
d.t(194, 310, "ansible-playbook", 14, ACC, MONO, "middle", 700)
d.t(194, 332, "병합 · 패키징", 13, INK, KR, "middle", 500)

# 결과 집계 · Facts
d.tone(36, 376, 316, 56, OK, r=6, op="12", sw=1.2)
d.t(194, 398, "결과 집계 · Facts", 13, OK, KR, "middle", 600)
d.t(194, 418, "ok · changed · failed", 12, MUTED, MONO, "middle", 400)

# ── 5. 중앙 전송 구간 라벨 (선과 16px 이상 이격) ──────────────────────────────
d.t(504, 144, "1. SSH·WinRM 푸시", 13, ACC, KR, "middle", 700)
d.tone(432, 184, 144, 28, WARN, r=14, op="14", sw=1.0)
d.t(504, 203, "상주 에이전트 없음", 13, WARN, KR, "middle", 600)

d.t(480, 384, "3. JSON·Facts 반환", 13, OK, KR, "middle", 700)

# ── 6. Managed Nodes 내부 노드 ────────────────────────────────────────────────
# 2. 임시 실행 · 삭제
d.tone(608, 132, 316, 64, INFO, r=6, op="14", sw=1.2)
d.t(766, 158, "2. 임시 실행·삭제", 13, INFO, KR, "middle", 700)
d.t(766, 180, "~/.ansible/tmp → Python", 12, INK, MONO, "middle", 400)

# [web] 그룹 카드
d.box(608, 232, 152, 108, PAPER2, INFO, 1.1, 6)
d.t(684, 256, "[web]", 13, INFO, MONO, "middle", 700)
d.t(684, 286, "web-01, 02", 12, INK, MONO, "middle", 500)
d.t(684, 318, "SSH · POSIX", 12, MUTED, MONO, "middle", 400)

# [db] 그룹 카드
d.box(772, 232, 152, 108, PAPER2, INFO, 1.1, 6)
d.t(848, 256, "[db]", 13, INFO, MONO, "middle", 700)
d.t(848, 286, "db-01, 02", 12, INK, MONO, "middle", 500)
d.t(848, 318, "WinRM · Windows", 12, MUTED, MONO, "middle", 400)

# setup Facts · JSON
d.tone(608, 376, 316, 56, OK, r=6, op="12", sw=1.2)
d.t(766, 398, "setup Facts · JSON", 12, OK, MONO, "middle", 700)
d.t(766, 418, "OS·IP·상태", 13, MUTED, KR, "middle", 400)

# ── 7. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("핵심 실행(Focal)", ACC),
        ("임시 실행·대상", INFO),
        ("에이전트 없음", WARN),
        ("상태·Facts 반환", OK),
    ],
)

out = ASSETS / "02-01.ansible-push-architecture.svg"
d.save(str(out))
print(f"wrote {out.name}")
