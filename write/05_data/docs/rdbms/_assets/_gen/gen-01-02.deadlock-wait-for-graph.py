#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Tx A 와 Tx B 의 역순 X-Lock 요청으로 발생한 순환 대기(Wait-For Graph)와 희생자 롤백 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def fam(txt):
    return KR if has_kr(txt) else MONO


class DeadlockSeq(Seq):
    """Seq 서브클래스 — 한글 라벨에 KR 폰트(12px↑)를 적용하고 배지와 활성 막대 겹침을 피한다."""

    def lanes_fixed(s, items, y0=96, lane_w=220, centers=(160, 460, 760)):
        s.LX = {}
        for (nm, sub, stroke), cx in zip(items, centers):
            s.LX[nm] = cx
            s.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, stroke, 1.1)
            s.t(cx, y0 + 21, nm, 14, ACC if stroke == ACC else INK, fam(nm), "middle", 600)
            s.t(cx, y0 + 39, sub, 12 if has_kr(sub) else 11, MUTED, fam(sub))
        s.lane_top = y0 + 48
        return s.LX

    def activation(s, actor, y_top, y_bot):
        cx = s.LX[actor]
        s.o.append(
            f'<rect x="{cx - 4}" y="{y_top}" width="8" height="{y_bot - y_top}" '
            f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.9"/>'
        )

    def call(s, a, b, label, y, c=MUTED, mk="ar", dash=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        sz = 12 if has_kr(label) else 11
        s.t(mx, y - 10, label, sz, c, fam(label), "middle", 600)

    def badge(s, a, txt, y, c, focal=False):
        x = s.LX[a]
        kr = has_kr(txt)
        sz = 12 if kr else 11
        w = sum((sz * 1.02 if "가" <= ch <= "힣" else sz * 0.64) for ch in txt) + 22
        w = int((w + 3) // 4 * 4)
        fill = f"{c}24" if focal else f"{c}18"
        sw = 1.5 if focal else 1.1
        s.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
            f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
        )
        s.t(x, y + 4, txt, sz, c, fam(txt), "middle", 600)


W, H = 920, 640
LEG_Y = 592
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = DeadlockSeq(
    W,
    H,
    "SEQUENCE · DEADLOCK DETECTION & VICTIM ROLLBACK",
    "순환 대기(Wait-For Graph) 탐지와 희생자 롤백",
    "Tx A 가 id=1 X-Lock 을, Tx B 가 id=2 X-Lock 을 획득한 뒤 Tx A 가 id=2 를 요청해 대기하고 "
    "Tx B 가 id=1 을 요청하면 Wait-For Graph 에 A→B→A 순환이 형성된다. Lock Manager 가 Tx B 를 "
    "희생자로 롤백(MySQL 1213 / PG 40P01)하면 id=2 잠금이 해제되어 Tx A 가 획득 후 커밋한다.",
    lead="두 트랜잭션이 서로의 X-Lock 을 역순으로 기다리면 Lock Manager 가 순환을 탐지해 한쪽을 롤백합니다",
)

d.lanes_fixed(
    [
        ("Tx A", "id=1 → id=2 갱신", INFO),
        ("DB Lock Manager", "Wait-For Graph", ACC),
        ("Tx B", "id=2 → id=1 갱신", WARN),
    ]
)

d.rails(572)

# Segmented activation bars (clear of badges by >= 16px)
d.activation("Tx A", 172, 340)
d.activation("Tx A", 384, 536)
d.activation("DB Lock Manager", 172, 412)
d.activation("DB Lock Manager", 456, 536)
d.activation("Tx B", 244, 488)

# 1. Tx A acquires X-Lock on id=1
d.call("Tx A", "DB Lock Manager", "1. UPDATE id=1 (X-Lock)", 180, INFO, mk="info")
d.call("DB Lock Manager", "Tx A", "id=1 X-Lock 획득", 216, OK, mk="ok", dash="4 4")

# 2. Tx B acquires X-Lock on id=2
d.call("Tx B", "DB Lock Manager", "2. UPDATE id=2 (X-Lock)", 252, INFO, mk="info")
d.call("DB Lock Manager", "Tx B", "id=2 X-Lock 획득", 288, OK, mk="ok", dash="4 4")

# 3. Tx A requests id=2 -> waits on Tx B
d.call("Tx A", "DB Lock Manager", "3. UPDATE id=2 (X-Lock)", 328, WARN, mk="warn")
d.badge("Tx A", "WAIT (id=2 대기)", 362, WARN)

# 4. Tx B requests id=1 -> cycle A -> B -> A detected
d.call("Tx B", "DB Lock Manager", "4. UPDATE id=1 (X-Lock)", 396, WARN, mk="warn")
d.badge("DB Lock Manager", "순환 탐지: A → B → A", 434, ACC, focal=True)

# 5. Lock Manager rolls back victim Tx B (1213 / 40P01)
d.call("DB Lock Manager", "Tx B", "5. ROLLBACK (1213 / 40P01)", 476, BAD, mk="bad", dash="4 4")
d.badge("Tx B", "id=2 X-Lock 해제", 508, BAD)

# 6. Tx A acquires id=2 and commits
d.call("DB Lock Manager", "Tx A", "6. id=2 X-Lock 획득", 520, OK, mk="ok", dash="4 4")
d.badge("Tx A", "COMMIT 완료", 554, OK)

d.legend(
    LEG_Y,
    [
        ("잠금 요청", INFO),
        ("획득·커밋", OK),
        ("대기·경합", WARN),
        ("순환 탐지(Focal)", ACC),
        ("희생자 롤백", BAD),
    ],
)

out = ASSETS / "01-02.deadlock-wait-for-graph.svg"
d.save(str(out))
print(f"wrote {out.name}")
