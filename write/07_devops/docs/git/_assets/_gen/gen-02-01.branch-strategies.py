# 타입 스펙: type-git-graph
"""GitHub Flow 와 Scaled TBD 커밋·병합·릴리스 체리픽 비교 도식."""
import importlib.util
import sys
from pathlib import Path

_src = Path("dd.py") if Path("dd.py").exists() else Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
_spec = importlib.util.spec_from_file_location("dd", _src)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
sys.modules["dd"] = _mod

from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 920, 656
d = D(
    W,
    H,
    "BRANCHING TOPOLOGY · GIT GRAPH",
    "GitHub Flow 와 Scaled TBD 커밋 흐름",
    "상단은 짧은 PR 브랜치를 main 에 병합해 즉시 배포하는 GitHub Flow, 하단은 1일 단기 통합과 release/1.2 체리픽 핫픽스를 쓰는 Scaled TBD 를 비교합니다.",
    lead="상단은 PR 병합 직후 배포하는 GitHub Flow, 하단은 단기 통합 뒤 필요할 때만 릴리스 분기를 여는 Scaled TBD 입니다.",
)

# 공통 시간축 그리드 (4의 배수)
COL_ORIGIN = 196
COL_PITCH = 72


def cx(col):
    return COL_ORIGIN + col * COL_PITCH


def panel(x, y, w, h, title):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(x + 16, y + 24, title, 13, INK, KR, "start", 600)


def commit_dot(cid, lane, col, y, fill, merge=False):
    x = cx(col)
    if merge:
        d.o.append(
            f'<circle cx="{x}" cy="{y}" r="12" fill="{PAPER}" '
            f'stroke="{fill}" stroke-width="1.4"/>'
        )
    kind_attr = ' data-kind="merge"' if merge else ""
    d.o.append(
        f'<circle data-commit="{cid}" data-lane="{lane}" data-column="{col}"'
        f'{kind_attr} cx="{x}" cy="{y}" r="7" fill="{fill}"/>'
    )


def tag_pill(txt, col, y, c, commit_id):
    x = cx(col)
    w = max(52, int(len(txt) * 7.8 + 16))
    d.o.append(
        f'<rect x="{x - w / 2:.0f}" y="{y - 14}" width="{w}" height="20" '
        f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="1.0"/>'
    )
    d.o.append(
        f'<text data-tag="{txt}" data-commit="{commit_id}" x="{x}" y="{y}" '
        f'text-anchor="middle" font-family="{MONO}" font-size="11" '
        f'font-weight="600" fill="{c}">{txt}</text>'
    )


# 시간축 표지
d.t(COL_ORIGIN, 102, "time →", 11, MUTED, MONO, "start", 600)

# ── 상단: GitHub Flow ───────────────────────────────────────────────────────
panel(20, 112, 880, 176, "GitHub Flow — main 상시 배포")

Y_GH_MAIN = 180
Y_GH_FEAT = 248

# 레인 이름
d.o.append(
    f'<text data-lane="gh-main" x="40" y="{Y_GH_MAIN + 4}" text-anchor="start" '
    f'font-family="{MONO}" font-size="12" font-weight="600" fill="{INK}">main</text>'
)
d.o.append(
    f'<text data-lane="gh-feat" x="40" y="{Y_GH_FEAT + 4}" text-anchor="start" '
    f'font-family="{MONO}" font-size="12" font-weight="600" fill="{MUTED}">feat/* PR</text>'
)

# 레일 (단일 muted 색)
d.o.append(
    f'<line data-lane="gh-main" data-y="{Y_GH_MAIN}" '
    f'x1="{cx(0)}" y1="{Y_GH_MAIN}" x2="{cx(8)}" y2="{Y_GH_MAIN}" '
    f'stroke="{SOFT}" stroke-width="2"/>'
)
d.o.append(
    f'<line data-lane="gh-feat" data-y="{Y_GH_FEAT}" '
    f'x1="{cx(1)}" y1="{Y_GH_FEAT}" x2="{cx(2)}" y2="{Y_GH_FEAT}" '
    f'stroke="{SOFT}" stroke-width="2"/>'
)
d.o.append(
    f'<line data-lane="gh-feat-2" data-y="{Y_GH_FEAT}" '
    f'x1="{cx(5)}" y1="{Y_GH_FEAT}" x2="{cx(6)}" y2="{Y_GH_FEAT}" '
    f'stroke="{SOFT}" stroke-width="2"/>'
)

# 직각 연결선 (커밋 점 아래 z-order)
gh_edges = [
    ("g0", "gm1", f"M {cx(0)},{Y_GH_MAIN} H {cx(3)}"),
    ("g0", "gf1", f"M {cx(0)},{Y_GH_MAIN} V {Y_GH_FEAT} H {cx(1)}"),
    ("gf1", "gf2", f"M {cx(1)},{Y_GH_FEAT} H {cx(2)}"),
    ("gf2", "gm1", f"M {cx(2)},{Y_GH_FEAT} H {cx(3)} V {Y_GH_MAIN}"),
    ("gm1", "g1", f"M {cx(3)},{Y_GH_MAIN} H {cx(4)}"),
    ("g1", "gm2", f"M {cx(4)},{Y_GH_MAIN} H {cx(7)}"),
    ("g1", "gf3", f"M {cx(4)},{Y_GH_MAIN} V {Y_GH_FEAT} H {cx(5)}"),
    ("gf3", "gf4", f"M {cx(5)},{Y_GH_FEAT} H {cx(6)}"),
    ("gf4", "gm2", f"M {cx(6)},{Y_GH_FEAT} H {cx(7)} V {Y_GH_MAIN}"),
    ("gm2", "g2", f"M {cx(7)},{Y_GH_MAIN} H {cx(8)}"),
]
for frm, to, path_d in gh_edges:
    d.o.append(
        f'<path data-from="{frm}" data-to="{to}" d="{path_d}" '
        f'fill="none" stroke="{MUTED}" stroke-width="1.6"/>'
    )

# 커밋 점
commit_dot("g0", "gh-main", 0, Y_GH_MAIN, INFO)
commit_dot("gf1", "gh-feat", 1, Y_GH_FEAT, INFO)
commit_dot("gf2", "gh-feat", 2, Y_GH_FEAT, INFO)
commit_dot("gm1", "gh-main", 3, Y_GH_MAIN, OK, merge=True)
commit_dot("g1", "gh-main", 4, Y_GH_MAIN, INFO)
commit_dot("gf3", "gh-feat", 5, Y_GH_FEAT, INFO)
commit_dot("gf4", "gh-feat", 6, Y_GH_FEAT, INFO)
commit_dot("gm2", "gh-main", 7, Y_GH_MAIN, OK, merge=True)
commit_dot("g2", "gh-main", 8, Y_GH_MAIN, INFO)

# 태그 및 브랜치 식별자
tag_pill("deploy v1.0", 3, Y_GH_MAIN - 22, OK, "gm1")
tag_pill("deploy v1.1", 7, Y_GH_MAIN - 22, OK, "gm2")
d.t((cx(1) + cx(2)) // 2, Y_GH_FEAT + 26, "feat/login", 11, MUTED, MONO)
d.t((cx(5) + cx(6)) // 2, Y_GH_FEAT + 26, "feat/cart", 11, MUTED, MONO)

# ── 하단: Scaled Trunk-Based Development ───────────────────────────────────
panel(20, 312, 880, 268, "Scaled TBD — 1일 단기 통합 + release 분기 체리픽")

Y_TBD_MAIN = 380
Y_TBD_SHORT = 448
Y_TBD_REL = 524

# 레인 이름
d.o.append(
    f'<text data-lane="tbd-main" x="40" y="{Y_TBD_MAIN + 4}" text-anchor="start" '
    f'font-family="{MONO}" font-size="12" font-weight="600" fill="{INK}">main</text>'
)
d.o.append(
    f'<text data-lane="tbd-short" x="40" y="{Y_TBD_SHORT + 4}" text-anchor="start" '
    f'font-family="{MONO}" font-size="12" font-weight="600" fill="{MUTED}">short/*</text>'
)
d.o.append(
    f'<text data-lane="tbd-rel" x="40" y="{Y_TBD_REL + 4}" text-anchor="start" '
    f'font-family="{MONO}" font-size="12" font-weight="600" fill="{MUTED}">release/1.2</text>'
)

# 레일 (단일 muted 색)
d.o.append(
    f'<line data-lane="tbd-main" data-y="{Y_TBD_MAIN}" '
    f'x1="{cx(0)}" y1="{Y_TBD_MAIN}" x2="{cx(8)}" y2="{Y_TBD_MAIN}" '
    f'stroke="{SOFT}" stroke-width="2"/>'
)
d.o.append(
    f'<line data-lane="tbd-rel" data-y="{Y_TBD_REL}" '
    f'x1="{cx(7)}" y1="{Y_TBD_REL}" x2="{cx(9)}" y2="{Y_TBD_REL}" '
    f'stroke="{SOFT}" stroke-width="2"/>'
)

# 직각 연결선
tbd_edges = [
    ("t0", "tm1", f"M {cx(0)},{Y_TBD_MAIN} H {cx(2)}"),
    ("t0", "s1", f"M {cx(0)},{Y_TBD_MAIN} V {Y_TBD_SHORT} H {cx(1)}"),
    ("s1", "tm1", f"M {cx(1)},{Y_TBD_SHORT} H {cx(2)} V {Y_TBD_MAIN}"),
    ("tm1", "t1", f"M {cx(2)},{Y_TBD_MAIN} H {cx(3)}"),
    ("t1", "tm2", f"M {cx(3)},{Y_TBD_MAIN} H {cx(5)}"),
    ("t1", "s2", f"M {cx(3)},{Y_TBD_MAIN} V {Y_TBD_SHORT} H {cx(4)}"),
    ("s2", "tm2", f"M {cx(4)},{Y_TBD_SHORT} H {cx(5)} V {Y_TBD_MAIN}"),
    ("tm2", "t2", f"M {cx(5)},{Y_TBD_MAIN} H {cx(6)}"),
    ("t2", "r0", f"M {cx(6)},{Y_TBD_MAIN} V {Y_TBD_REL} H {cx(7)}"),
    ("t2", "tf", f"M {cx(6)},{Y_TBD_MAIN} H {cx(8)}"),
    ("r0", "r1", f"M {cx(7)},{Y_TBD_REL} H {cx(9)}"),
]
for frm, to, path_d in tbd_edges:
    d.o.append(
        f'<path data-from="{frm}" data-to="{to}" d="{path_d}" '
        f'fill="none" stroke="{MUTED}" stroke-width="1.6"/>'
    )

# 체리픽 직각 화살표 (trunk fix -> release/1.2 hotfix)
d.arrow(
    [(cx(8), Y_TBD_MAIN + 10), (cx(8), 456), (cx(9), 456), (cx(9), Y_TBD_REL - 12)],
    c=ACC,
    m="acc",
    sw=1.6,
    dash="5 4",
)
d.t(cx(8) - 12, 444, "cherry-pick", 11, ACC, MONO, "end", 600)

# 커밋 점
commit_dot("t0", "tbd-main", 0, Y_TBD_MAIN, INFO)
commit_dot("s1", "tbd-short", 1, Y_TBD_SHORT, INFO)
commit_dot("tm1", "tbd-main", 2, Y_TBD_MAIN, OK, merge=True)
commit_dot("t1", "tbd-main", 3, Y_TBD_MAIN, INFO)
commit_dot("s2", "tbd-short", 4, Y_TBD_SHORT, INFO)
commit_dot("tm2", "tbd-main", 5, Y_TBD_MAIN, OK, merge=True)
commit_dot("t2", "tbd-main", 6, Y_TBD_MAIN, INFO)
commit_dot("r0", "tbd-rel", 7, Y_TBD_REL, OK)
commit_dot("tf", "tbd-main", 8, Y_TBD_MAIN, ACC)
commit_dot("r1", "tbd-rel", 9, Y_TBD_REL, ACC)

# 태그 및 짧은 라벨
d.t(cx(1), Y_TBD_SHORT + 24, "PR ≤1d", 11, MUTED, MONO)
d.t(cx(4), Y_TBD_SHORT + 24, "PR ≤1d", 11, MUTED, MONO)
tag_pill("v1.2.0", 7, Y_TBD_REL - 22, OK, "r0")
tag_pill("fix (trunk)", 8, Y_TBD_MAIN - 22, ACC, "tf")
tag_pill("v1.2.1", 9, Y_TBD_REL + 34, ACC, "r1")

# 범례 (margin >= 16px: 656 - (604 + 24) = 28px)
d.legend(
    604,
    [
        ("일반 커밋", INFO),
        ("병합 · 릴리스", OK),
        ("trunk 수정 · 체리픽 핫픽스", ACC),
    ],
)

d.save("02-01.branch-strategies.svg")
