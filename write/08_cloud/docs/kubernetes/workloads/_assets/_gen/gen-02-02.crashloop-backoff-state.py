#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state — CrashLoopBackOff 지수 백오프 상태 머신. Running에서 비정상 종료 후 Waiting(CrashLoopBackOff)의 지수 대기(10s→20s→40s→80s→160s→300s 기본 상한) 루프, 10분 안정 실행 시 백오프 0 리셋, 매니페스트 수정 롤아웃으로 새 파드 즉시 기동 전이를 보인다. focal 은 CrashLoopBackOff 대기 상태 1곳.
"""CrashLoopBackOff 지수 백오프와 리셋·롤아웃 전이 상태도.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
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


class D2(D):
    """공용 dd.py 수정 없이 본문·요약·범례 한글을 13px 이상으로 유지한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W, H = 920, 516
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "STATE MACHINE · 02-02 §3",
    "CrashLoopBackOff 지수 백오프 상태 전이",
    "컨테이너가 Running에서 비정상 종료하면 첫 실패는 즉시 재시작하고, 반복 실패 시 Waiting(CrashLoopBackOff)에서 10초부터 기본 상한 300초(v1.35 beta 노드별 하향 가능)까지 두 배씩 대기한다. 10분 안정 실행 시 타이머가 0으로 초기화되며, 매니페스트 수정 롤아웃 시 새 파드가 즉시 기동한다.",
    lead="반복 실패마다 대기가 2배씩 커지며(최대 기본 300s), 10분 안정 실행 시 0으로 초기화됩니다",
)

# ── 시작 원점 (Start filled dot r=6) ───────────────────────────────────────
START_X, START_Y = 36, 240
d.o.append(f'<circle cx="{START_X}" cy="{START_Y}" r="6" fill="{INK}"/>')
d.arrow([(START_X + 6, START_Y), (126, START_Y)], OK, "ok", 1.4)
d.t(80, START_Y - 12, "파드 시작", 13, MUTED, KR, "middle", 500)

# ── 상태 1: Running (정상 실행) ────────────────────────────────────────────
S1_X, S1_Y, S1_W, S1_H = 128, 196, 184, 88
d.tone(S1_X, S1_Y, S1_W, S1_H, OK, r=8, op="14", sw=1.3)
d.t(S1_X + S1_W // 2, S1_Y + 28, "Running", 14, OK, MONO, "middle", 700)
d.t(S1_X + S1_W // 2, S1_Y + 52, "컨테이너 실행 중", 13, INK, KR, "middle", 600)
d.t(S1_X + S1_W // 2, S1_Y + 74, "10분 미만 시 타이머 유지", 13, MUTED, KR, "middle", 400)

# ── 상태 2: Terminated (비정상 종료) ───────────────────────────────────────
S2_X, S2_Y, S2_W, S2_H = 408, 196, 168, 88
d.tone(S2_X, S2_Y, S2_W, S2_H, BAD, r=8, op="14", sw=1.3)
d.t(S2_X + S2_W // 2, S2_Y + 28, "Terminated", 14, BAD, MONO, "middle", 700)
d.t(S2_X + S2_W // 2, S2_Y + 52, "비정상 종료", 13, INK, KR, "middle", 600)
d.t(S2_X + S2_W // 2, S2_Y + 74, "첫 실패 즉시 재시작", 13, MUTED, KR, "middle", 400)

# ── 상태 3: Waiting(CrashLoopBackOff) (Focal 1곳: ACC) ────────────────────
S3_X, S3_Y, S3_W, S3_H = 656, 176, 244, 128
d.tone(S3_X, S3_Y, S3_W, S3_H, ACC, r=8, op="16", sw=1.6)
d.t(S3_X + S3_W // 2, S3_Y + 26, "Waiting", 12, MUTED, MONO, "middle", 600)
d.t(S3_X + S3_W // 2, S3_Y + 48, "CrashLoopBackOff", 14, ACC, MONO, "middle", 700)
d.t(S3_X + S3_W // 2, S3_Y + 72, "10s→20s→40s→80s→160s", 12, INK, MONO, "middle", 600)
d.t(S3_X + S3_W // 2, S3_Y + 94, "기본 상한 300s", 13, ACC, KR, "middle", 500)
d.t(S3_X + S3_W // 2, S3_Y + 116, "v1.35 beta: 노드별 하향", 13, ACC, KR, "middle", 500)

# ── 전이 1: Running → Terminated ───────────────────────────────────────────
d.arrow([(S1_X + S1_W, 240), (S2_X - 2, 240)], BAD, "bad", 1.5)
d.t((S1_X + S1_W + S2_X) // 2, 226, "1 비정상 종료", 13, BAD, KR, "middle", 600)

# ── 첫 실패 즉시 재시작: Terminated → Running ──────────────────────────────
FIRST_Y = 156
d.arrow(
    [(S2_X + S2_W // 2, S2_Y), (S2_X + S2_W // 2, FIRST_Y), (S1_X + 152, FIRST_Y), (S1_X + 152, S1_Y - 2)],
    WARN,
    "warn",
    1.4,
    dash="5 4",
)
d.t((S2_X + S2_W // 2 + S1_X + 152) // 2, FIRST_Y - 10, "첫 실패 즉시 재시작", 13, WARN, KR, "middle", 600)

# ── 전이 2: Terminated → CrashLoopBackOff ─────────────────────────────────
d.arrow([(S2_X + S2_W, 240), (S3_X - 2, 240)], ACC, "acc", 1.5)
d.t((S2_X + S2_W + S3_X) // 2, 226, "2 반복 실패", 13, ACC, KR, "middle", 600)

# ── 전이 3: CrashLoopBackOff → Running (지수 대기 만료 후 재시작 루프) ─────
LOOP_Y = 120
d.arrow(
    [(S3_X + S3_W // 2, S3_Y), (S3_X + S3_W // 2, LOOP_Y), (S1_X + 64, LOOP_Y), (S1_X + 64, S1_Y - 2)],
    WARN,
    "warn",
    1.5,
)
d.t(500, LOOP_Y - 10, "3 대기 만료 → 재시작 · 대기 2배 누적", 13, WARN, KR, "middle", 600)

# ── 전이 4: Running 자기 고리 (10분 안정 실행 → 백오프 0 리셋) ─────────────
SELF_Y = 332
d.arrow(
    [(S1_X + 48, S1_Y + S1_H), (S1_X + 48, SELF_Y), (S1_X + 136, SELF_Y), (S1_X + 136, S1_Y + S1_H + 2)],
    OK,
    "ok",
    1.5,
)
d.t(S1_X + 92, SELF_Y + 24, "4 10분 안정 실행 → 0 리셋", 13, OK, KR, "middle", 600)

# ── 전이 5: CrashLoopBackOff → 새 파드 즉시 기동 (롤아웃 우회) ─────────────
S4_X, S4_Y, S4_W, S4_H = 384, 372, 212, 64
d.tone(S4_X, S4_Y, S4_W, S4_H, INFO, r=8, op="14", sw=1.3)
d.t(S4_X + S4_W // 2, S4_Y + 26, "새 파드 Running", 14, INFO, KR, "middle", 700)
d.t(S4_X + S4_W // 2, S4_Y + 50, "타이머 0s · 즉시 기동", 13, INK, KR, "middle", 500)

# 종료 링 마커 (End ringed dot: outer r=8, inner r=5)
END_X, END_Y = 348, S4_Y + S4_H // 2
d.arrow([(S4_X, END_Y), (END_X + 10, END_Y)], INFO, "info", 1.4)
d.o.append(f'<circle cx="{END_X}" cy="{END_Y}" r="8" fill="none" stroke="{INFO}" stroke-width="1.5"/>')
d.o.append(f'<circle cx="{END_X}" cy="{END_Y}" r="5" fill="{INFO}"/>')

d.arrow(
    [(S3_X + S3_W // 2, S3_Y + S3_H), (S3_X + S3_W // 2, END_Y), (S4_X + S4_W + 2, END_Y)],
    INFO,
    "info",
    1.5,
)
d.t(688, END_Y - 12, "5 매니페스트 수정 · 롤아웃", 13, INFO, KR, "middle", 600)

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 464
d.legend(
    LEGEND_Y,
    [
        ("정상 · 10분 리셋", OK),
        ("비정상 종료", BAD),
        ("백오프 대기", ACC),
        ("재시작 누적", WARN),
        ("롤아웃 즉시 기동", INFO),
    ],
)

out = d.save("02-02.crashloop-backoff-state.svg")
print("saved:", out)
