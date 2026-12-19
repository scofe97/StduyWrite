#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-gantt
# 사실 출처: Linux v6.12 Documentation/accounting/psi.rst, kernel/sched/psi.c
"""10초 시간창에서 Task A·B의 실행·대기 구간이 PSI some(60%)과 full(20%)로 집계되는 과정."""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, KR, MONO

W, H = 920, 444
X_START = 200
X_END = 880
TIMELINE_W = X_END - X_START  # 680px -> 1s = 68px (4의 배수)
TOTAL_SEC = 10
LEG_Y = 400

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def x_at(sec):
    return X_START + sec * (TIMELINE_W // TOTAL_SEC)


d = D(
    W,
    H,
    "PSI · SOME VS FULL TIMELINE",
    "10초 창에서 PSI some과 full 집계",
    "0초에서 10초 사이 Task A는 2초~6초(4초), Task B는 4초~8초(4초) 동안 자원 대기에 머문다. "
    "최소 한 태스크가 대기한 2초~8초 구간이 some(6초/10초 = 60%)으로, 두 태스크가 동시에 대기한 "
    "4초~6초 구간이 full(2초/10초 = 20%)로 수직 정렬되어 집계된다.",
    lead="Task A·B 대기 구간의 합집합이 some(60%), 전원 동시 대기 교집합이 full(20%)로 누적됩니다",
)

# 1. 시간축 눈금 (0s..10s)
Y_AXIS = 104
d.line(X_START, Y_AXIS + 8, X_END, Y_AXIS + 8, RULE, 0.9)
for sec in (0, 2, 4, 6, 8, 10):
    xs = x_at(sec)
    d.line(xs, Y_AXIS + 4, xs, Y_AXIS + 8, RULE, 0.9)
    d.t(xs, Y_AXIS - 2, f"{sec}s", 11, MUTED, MONO, "middle", 600)

def draw_zone(d_obj, x, y, w, h, label, size=12, c=MUTED):
    """dd-primitives.py의 D.zone과 동일한 영역 테두리·마스크 라벨을 그린다."""
    d_obj.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
    d_obj.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d_obj.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


# 2. 페이즈 영역 (D.zone 규약 준수: 12px muted)
P1_Y, P1_H = 128, 112  # 128..240
P2_Y, P2_H = 260, 120  # 260..380
draw_zone(d, 16, P1_Y, W - 32, P1_H, "TASKS", size=12, c=MUTED)
draw_zone(d, 16, P2_Y, W - 32, P2_H, "PSI AGGREGATION", size=12, c=MUTED)

# 3. 세로 정렬 기준선 (2s, 4s, 6s, 8s — 막대 경계 정렬, 텍스트와 교차 없음)
for sec in (2, 4, 6, 8):
    xs = x_at(sec)
    col = ACC if sec in (4, 6) else RULE
    sw = 1.0 if sec in (4, 6) else 0.6
    d.line(xs, Y_AXIS + 8, xs, P2_Y + P2_H - 8, col, sw, "3 4")

# 4. Task A / Task B 행
BAR_H = 32
task_rows = [
    ("Task A", 152, [(0, 2, "Run (2s)", OK), (2, 6, "Stall (4s)", WARN), (6, 10, "Run (4s)", OK)]),
    ("Task B", 196, [(0, 4, "Run (4s)", OK), (4, 8, "Stall (4s)", WARN), (8, 10, "Run (2s)", OK)]),
]

for name, ry, segs in task_rows:
    d.t(28, ry + 20, name, 13, INK, MONO, "start", 600)
    for s0, s1, lab, col in segs:
        bx = x_at(s0) + 2
        bw = (x_at(s1) - x_at(s0)) - 4
        d.tone(bx, ry, bw, BAR_H, col, r=4, op="18", sw=1.1)
        d.t(bx + 10, ry + 20, lab, 12, col, MONO, "start", 600)

# 5. PSI 집계 레인 (some / full)
# some: 2s..8s (6s/10s = 60%)
Y_SOME = 284
d.t(28, Y_SOME + 20, "some · 부분 대기", 13, WARN, KR, "start", 600)
sx = x_at(2) + 2
sw_some = (x_at(8) - x_at(2)) - 4
d.tone(sx, Y_SOME, sw_some, BAR_H, WARN, r=4, op="18", sw=1.2)
d.t(sx + 10, Y_SOME + 20, "6s/10s = 60%", 12, WARN, MONO, "start", 600)

# full (Focal 1곳): 4s..6s (2s/10s = 20%)
Y_FULL = 332
d.t(28, Y_FULL + 20, "full · 전원 대기", 13, ACC, KR, "start", 600)
fx = x_at(4) + 2
fw_full = (x_at(6) - x_at(4)) - 4
d.tone(fx, Y_FULL, fw_full, BAR_H, ACC, r=4, op="1C", sw=1.5)
d.t(fx + 10, Y_FULL + 20, "2s/10s = 20%", 12, ACC, MONO, "start", 600)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("실행 (Run)", OK),
        ("자원 대기 · some", WARN),
        ("전원 동시 대기 · full (Focal)", ACC),
    ],
)

out = ASSETS / "05-01.psi-some-vs-full-timeline.svg"
d.save(str(out))
print(f"wrote {out.name}")
