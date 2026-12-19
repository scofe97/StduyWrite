#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""02-02 Play 실행 계층과 Role 디렉토리 대응 및 Vault·block 횡단 경계.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

# ── 레이아웃 좌표 (type-layers conventions, 모든 좌표 4의 배수) ──────────────
W = 920
LEG_Y = 500
H = 544  # LEG_Y + 44 -> 아래 여백 20px >= 16px

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "LAYERS · 02-02 · PLAY EXECUTION & ROLE",
    "Play 실행 계층과 Role 디렉토리·횡단 경계",
    "Ansible Play 는 pre_tasks, roles, tasks, handlers, post_tasks 5개 계층을 위에서 아래로 실행한다. "
    "roles 계층은 defaults·vars 로드, tasks·templates 적용, notify 등록을 거치며 "
    "우측 횡단에서 Ansible Vault 복호화와 block·rescue·always 오류 복구 경계가 전 계층에 걸쳐 동작한다.",
    lead="roles 와 tasks 의 notify 는 post_tasks 앞 handlers 계층에서 1회 병합 실행되고 Vault·block 이 우측에서 횡단합니다",
)

# ── 1. 좌측 실행 방향 지시자 (회전 텍스트 없이 수평 라벨) ────────────────────
d.t(44, 116, "시작", 12, SOFT, KR, "middle", 600)
d.arrow([(44, 128), (44, 456)], SOFT, "soft", 1.2)
d.t(44, 476, "순서", 12, SOFT, KR, "middle", 600)

# ── 2. 중앙 5계층 스택 (LX=88, LW=596, 우측 끝 684) ─────────────────────────
LX = 88
LW = 596
GAP = 12

# L1: pre_tasks (y=104..160, h=56)
Y1 = 104
d.box(LX, Y1, LW, 56, PAPER2, RULE, 1.0, 6)
d.box(LX + 12, Y1 + 12, 32, 32, PAPER, RULE, 0.8, 4)
d.t(LX + 28, Y1 + 32, "L1", 11, MUTED, MONO, "middle", 600)
d.t(LX + 56, Y1 + 33, "pre_tasks", 14, INK, MONO, "start", 600)
d.t(LX + LW - 16, Y1 + 33, "LB 드레인 · 자체 flush", 12, MUTED, KR, "end", 400)

# L2: roles/ (FOCAL, y=172..276, h=104 — 내부 디렉토리 3단계 흐름 포함)
Y2 = Y1 + 56 + GAP
d.tone(LX, Y2, LW, 104, ACC, 6, "14", 1.4)
d.box(LX + 12, Y2 + 12, 32, 28, PAPER, ACC, 0.9, 4)
d.t(LX + 28, Y2 + 30, "L2", 11, ACC, MONO, "middle", 600)
d.t(LX + 56, Y2 + 30, "roles/", 15, ACC, MONO, "start", 600)
d.t(LX + LW - 16, Y2 + 30, "meta/ 의존 선행", 12, INK, KR, "end", 400)

# L2 내부 3단계 박스 (모두 L2 안에 완전 포함)
SUB_Y = Y2 + 48
SUB_H = 44
INNER_BOXES = [
    (LX + 16, 168, "defaults/·vars/", "우선순위 2 vs 15", INK),
    (LX + 216, 184, "tasks/·templates/", "files/ 적용", INK),
    (LX + 432, 148, "handlers/ notify", "changed 등록", ACC),
]
for bx, bw, t1, t2, c1 in INNER_BOXES:
    d.box(bx, SUB_Y, bw, SUB_H, PAPER, ACC, 0.9, 4)
    d.t(bx + bw // 2, SUB_Y + 18, t1, 11, c1, MONO, "middle", 600)
    d.t(bx + bw // 2, SUB_Y + 35, t2, 12, MUTED, KR, "middle", 400)

d.arrow([(LX + 184, SUB_Y + 22), (LX + 212, SUB_Y + 22)], ACC, "acc", 1.3)
d.arrow([(LX + 400, SUB_Y + 22), (LX + 428, SUB_Y + 22)], ACC, "acc", 1.3)

# L3: tasks (y=288..344, h=56)
Y3 = Y2 + 104 + GAP
d.box(LX, Y3, LW, 56, PAPER2, RULE, 1.0, 6)
d.box(LX + 12, Y3 + 12, 32, 32, PAPER, RULE, 0.8, 4)
d.t(LX + 28, Y3 + 32, "L3", 11, MUTED, MONO, "middle", 600)
d.t(LX + 56, Y3 + 33, "tasks", 14, INK, MONO, "start", 600)
d.t(LX + LW - 16, Y3 + 33, "Play 태스크 · notify", 12, MUTED, KR, "end", 400)

# L4: handlers (y=356..412, h=56)
Y4 = Y3 + 56 + GAP
d.tone(LX, Y4, LW, 56, OK, 6, "14", 1.2)
d.box(LX + 12, Y4 + 12, 32, 32, PAPER, OK, 0.9, 4)
d.t(LX + 28, Y4 + 32, "L4", 11, OK, MONO, "middle", 600)
d.t(LX + 56, Y4 + 33, "handlers", 14, OK, MONO, "start", 600)
d.t(LX + LW - 16, Y4 + 33, "flush · 1회 재기동", 12, INK, KR, "end", 400)

# L5: post_tasks (y=424..480, h=56)
Y5 = Y4 + 56 + GAP
d.box(LX, Y5, LW, 56, PAPER2, RULE, 1.0, 6)
d.box(LX + 12, Y5 + 12, 32, 32, PAPER, RULE, 0.8, 4)
d.t(LX + 28, Y5 + 32, "L5", 11, MUTED, MONO, "middle", 600)
d.t(LX + 56, Y5 + 33, "post_tasks", 14, INK, MONO, "start", 600)
d.t(LX + LW - 16, Y5 + 33, "헬스체크 · LB 복귀", 12, MUTED, KR, "end", 400)

# ── 3. 우측 횡단 경계 (RX=708, RW=192, 간격 24px >= 16px) ───────────────────
RX = 708
RW = 192
RCX = RX + RW // 2

# 횡단 1: Ansible Vault (y=104..276, L1~L2 높이 정렬)
d.tone(RX, Y1, RW, 172, INFO, 6, "12", 1.2)
d.t(RCX, Y1 + 28, "Ansible Vault", 13, INFO, MONO, "middle", 600)
d.line(RX + 16, Y1 + 42, RX + RW - 16, Y1 + 42, RULE, 0.8)
d.t(RCX, Y1 + 72, "AES256", 12, INK, MONO, "middle", 600)
d.t(RCX, Y1 + 100, "--vault-id", 11, MUTED, MONO, "middle", 400)
d.t(RCX, Y1 + 128, "encrypt_string", 11, MUTED, MONO, "middle", 400)
d.t(RCX, Y1 + 154, "no_log: true", 11, INFO, MONO, "middle", 600)

# 점선 연결 (Vault <-> roles)
d.line(LX + LW, Y2 + 52, RX, Y2 + 52, INFO, 1.2, dash="3 3")

# 횡단 2: block / rescue / always (y=288..480, L3~L5 높이 정렬)
d.tone(RX, Y3, RW, 192, WARN, 6, "12", 1.2)
d.t(RCX, Y3 + 28, "오류 경계", 13, WARN, KR, "middle", 600)
d.line(RX + 16, Y3 + 42, RX + RW - 16, Y3 + 42, RULE, 0.8)

ERR_ROWS = [
    (Y3 + 56, RULE, INK, "block · 작업"),
    (Y3 + 100, WARN, WARN, "rescue · 롤백"),
    (Y3 + 144, RULE, MUTED, "always · 정리"),
]
for ry, sc, tc, label in ERR_ROWS:
    d.box(RX + 16, ry, RW - 32, 36, PAPER, sc, 0.9, 4)
    d.t(RCX, ry + 23, label, 12, tc, KR, "middle", 600 if tc == WARN else 400)

# 점선 연결 (오류 경계 <-> tasks)
d.line(LX + LW, Y3 + 28, RX, Y3 + 28, WARN, 1.2, dash="3 3")

# ── 4. 범례 ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("Role 실행 (Focal)", ACC),
        ("Handler 병합", OK),
        ("Vault 횡단", INFO),
        ("오류 복구", WARN),
    ],
)

out = ASSETS / "02-02.ansible-role-execution.svg"
d.save(str(out))
print(f"saved: {out}")
