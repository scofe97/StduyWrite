#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Raft 리더 로그 기록 → AppendEntries 병렬 복제 → 과반수 커밋 → 상태 머신 적용 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def fam(txt):
    return KR if has_kr(txt) else MONO


class RaftSeq(Seq):
    """Seq 서브클래스 — 한글 라벨에 KR 폰트(12px↑)를 적용하고 중간 레인 겹침을 피한다."""

    def lanes_fixed(s, items, y0=96, lane_w=168, centers=(112, 344, 576, 808)):
        s.LX = {}
        for (nm, sub, stroke), cx in zip(items, centers):
            s.LX[nm] = cx
            s.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, stroke, 1.1)
            s.t(cx, y0 + 20, nm, 13, ACC if stroke == ACC else INK, fam(nm), "middle", 600)
            s.t(cx, y0 + 38, sub, 12 if has_kr(sub) else 11, MUTED, fam(sub))
        s.lane_top = y0 + 48
        return s.LX

    def activation(s, actor, y_top, y_bot):
        cx = s.LX[actor]
        s.o.append(
            f'<rect x="{cx - 4}" y="{y_top}" width="8" height="{y_bot - y_top}" '
            f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.9"/>'
        )

    def call(s, a, b, label, y, c=MUTED, mk="ar", dash=None, label_x=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = label_x if label_x is not None else (x1 + x2) // 2
        sz = 12 if has_kr(label) else 11
        s.t(mx, y - 10, label, sz, c, fam(label), "middle", 600)

    def badge(s, a, txt, y, c, focal=False):
        x = s.LX[a]
        kr = has_kr(txt)
        sz = 12 if kr else 11
        w = sum((sz * 1.02 if "가" <= ch <= "힣" else sz * 0.64) for ch in txt) + 20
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

d = RaftSeq(
    W,
    H,
    "SEQUENCE · RAFT LOG REPLICATION (3-NODE)",
    "Raft 로그 복제와 과반수 커밋 시퀀스",
    "Client 가 SET x=1 을 보내면 Leader(Term 5) 가 로컬 로그 (T5, idx=7) 를 기록하고 "
    "Follower 1·2 에 AppendEntries(prev=6) 를 병렬 전송한다. Follower 1 의 OK 로 과반수(2/3)가 "
    "달성되면 리더가 Commit 후 Client 에 응답하고, 다음 AppendEntries(leaderCommit=7) 로 "
    "팔로워 상태 머신에 적용한다.",
    lead="리더가 로그 (T5, idx=7) 기록 후 과반수(2/3) 응답으로 커밋·응답하고, 다음 RPC 로 팔로워 적용을 전파합니다",
)

d.lanes_fixed(
    [
        ("Client", "요청 주체", INFO),
        ("Leader", "Term 5 · idx=6", ACC),
        ("Follower 1", "Term 5 · idx=6", RULE),
        ("Follower 2", "Term 5 · idx=6", RULE),
    ]
)

d.rails(576)
# Leader activation bars segmented around state badges (avoids rect overlap)
d.activation("Leader", 176, 204)
d.activation("Leader", 236, 364)
d.activation("Leader", 396, 532)
d.activation("Follower 1", 264, 340)
d.activation("Follower 2", 296, 452)

# 1. Client -> Leader
d.call("Client", "Leader", "1. SET x=1", 180, INFO, mk="info")

# Leader local log append
d.badge("Leader", "로그 기록 (T5, idx=7)", 220, INFO)

# 2. Parallel AppendEntries(prev=6)
d.call("Leader", "Follower 1", "2. AppendEntries(prev=6)", 268, INFO, mk="info")
d.call(
    "Leader",
    "Follower 2",
    "2'. AppendEntries(prev=6)",
    300,
    INFO,
    mk="info",
    label_x=(576 + 808) // 2,
)

# 3. Follower 1 OK -> Quorum 2/3 reached
d.call("Follower 1", "Leader", "3. OK (idx=7)", 340, OK, mk="ok", dash="4 4")

# Leader Commit + Apply (single FOCAL event)
d.badge("Leader", "Commit idx=7 (2/3)", 380, ACC, focal=True)

# 4. Headline success reply to Client
d.call("Leader", "Client", "4. OK (커밋 완료)", 424, ACC, mk="acc")

# Slow Follower 2 delayed OK (after client reply — leader did not block)
d.call(
    "Follower 2",
    "Leader",
    "OK (지연)",
    452,
    WARN,
    mk="warn",
    dash="4 4",
    label_x=(576 + 808) // 2,
)

# 5. Next AppendEntries / Heartbeat with leaderCommit=7
d.call("Leader", "Follower 1", "5. Append(leaderCommit=7)", 492, OK, mk="ok")
d.call(
    "Leader",
    "Follower 2",
    "5'. Append(leaderCommit=7)",
    524,
    OK,
    mk="ok",
    label_x=(576 + 808) // 2,
)

# Follower state machine apply
d.badge("Follower 1", "Apply idx=7", 556, OK)
d.badge("Follower 2", "Apply idx=7", 556, OK)

d.legend(
    LEG_Y,
    [
        ("쓰기·복제 요청", INFO),
        ("과반수 커밋·응답 (Focal)", ACC),
        ("ACK·커밋 전파", OK),
        ("지연 팔로워 응답", WARN),
    ],
)

out = ASSETS / "01-01.raft-election-replication.svg"
d.save(str(out))
print(f"wrote {out.name}")
