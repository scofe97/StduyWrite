#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Webhook 수신부터 HMAC 검증·즉시 202 Accepted·비동기 큐 전달·멱등 실행·DLQ 격리까지 시간순 교환.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

# ── 레이아웃 좌표 (type-sequence conventions, 모든 좌표 4의 배수) ─────────────
W, H = 960, 744
LANE_W = 180
Y_ACT = 104
ACT_H = 44
Y_RAIL_TOP = Y_ACT + ACT_H + 8  # 156
Y_RAIL_BOT = 672
LEG_Y = 696
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

ACTORS = [
    ("발신자", "GitHub · Alert"),
    ("Gateway", "HMAC · Dedup"),
    ("Queue · DLQ", "Event Broker"),
    ("Worker", "Idempotent"),
]
# 4개 레인 중심 x (stride = 236, 좌우 여백 확보)
CX = [124, 360, 596, 832]
assert all(x % 4 == 0 for x in CX)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_auto(d, x, y, txt, size=13, fill=INK, anchor="middle", weight=400):
    fam = KR if has_kr(txt) else MONO
    sz = size if has_kr(txt) else min(size, 11)
    d.t(x, y, txt, sz, fill, fam, anchor, weight)


d = D(
    W,
    H,
    "SEQUENCE · 03-01 · WEBHOOK ASYNC PIPELINE",
    "Webhook 수신·즉시 202 응답·비동기 멱등 처리",
    "발신자(GitHub 또는 Alertmanager)가 X-Hub-Signature-256 헤더와 evt-904 이벤트를 POST /webhook 으로 보내면 "
    "Gateway 가 HMAC-SHA256 서명과 Event ID 중복을 확인하고 Queue 에 적재한 뒤 40ms 안에 202 Accepted 를 반환한다. "
    "이후 Worker 가 비동기로 이벤트를 소비해 멱등 키를 확인하고 실행하며, 성공 시 감사 로그를 남기고 3회 실패 시 dlq.ops 로 격리한다.",
    lead="Gateway 는 검증과 큐 적재 직후 202 Accepted 를 반환하고, 무거운 실행과 재시도는 Worker 가 비동기로 분리합니다",
)

# Async fire-and-forget 용 열린 화살촉(open arrowhead) 마커 추가
open_defs = (
    f'<marker id="open-info" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
    f'<polyline points="1 1, 7 4, 1 7" fill="none" stroke="{INFO}" stroke-width="1.4"/></marker>'
    f'<marker id="open-bad" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
    f'<polyline points="1 1, 7 4, 1 7" fill="none" stroke="{BAD}" stroke-width="1.4"/></marker>'
)
d.o.insert(2, open_defs)

# ── 1. 참여자 상자 및 생명선(Lifelines) ──────────────────────────────────────
for (nm, sub), cx in zip(ACTORS, CX):
    d.box(cx - LANE_W // 2, Y_ACT, LANE_W, ACT_H, PAPER2, RULE, 1.0, r=6)
    text_auto(d, cx, Y_ACT + 20, nm, 13, INK, "middle", 600)
    d.t(cx, Y_ACT + 36, sub, 11, MUTED, MONO, "middle", 400)
    d.line(cx, Y_RAIL_TOP, cx, Y_RAIL_BOT, RULE, 1.0, "3 4")


def act_bar(idx, y1, y2, stroke=MUTED):
    cx = CX[idx]
    d.o.append(
        f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
        f'fill="{PAPER2}" stroke="{stroke}" stroke-width="0.9"/>'
    )


def msg(a, b, label, y, c=INFO, mk="info", dash=None, sub=None, sw=1.5):
    x1, x2 = CX[a], CX[b]
    dir_ = 1 if x2 > x1 else -1
    d.arrow([(x1 + 8 * dir_, y), (x2 - 8 * dir_, y)], c, mk, sw, dash=dash)
    mx = (x1 + x2) // 2
    text_auto(d, mx, y - 10, label, 13, c, "middle", 600)
    if sub:
        text_auto(d, mx, y + 18, sub, 13, MUTED, "middle", 400)


# ── 2. ALT Combined Fragment 프레임 (Worker 성공 vs 3회 실패 DLQ) ────────────
# 참여 레인: Queue·DLQ(CX[2]=596) 와 Worker(CX[3]=832) 만 포함
# ALT 탭(532..576)은 Queue 레인(596) 왼쪽에, Guard 라벨(616~)은 두 레인 사이 빈 공간에 배치
ALT_X, ALT_Y = 532, 492
ALT_W, ALT_H = 384, 168
ALT_DIV_Y = 580
d.o.append(
    f'<rect x="{ALT_X}" y="{ALT_Y}" width="{ALT_W}" height="{ALT_H}" rx="4" '
    f'fill="{INK}08" stroke="{INK}38" stroke-width="1"/>'
)
# ALT 오퍼레이터 탭 (프레임 내부 좌상단에 완전 포함, 레인 596 과 비접촉)
d.o.append(
    f'<rect x="{ALT_X}" y="{ALT_Y}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(ALT_X + 22, ALT_Y + 13, "ALT", 9, MUTED, MONO, "middle", 600)
# Guard 1 (성공 분기, 레인 596 오른쪽 여백에 배치)
d.t(CX[2] + 16, ALT_Y + 20, "[exec ok]", 10, OK, MONO, "start", 600)
# 분기 구분 점선
d.line(ALT_X + 8, ALT_DIV_Y, ALT_X + ALT_W - 8, ALT_DIV_Y, f"{INK}33", 1.0, "4 3")
# Guard 2 (3회 실패 분기, 레인 596 오른쪽 여백에 배치)
d.t(CX[2] + 16, ALT_DIV_Y + 20, "[retry 3x failed]", 10, BAD, MONO, "start", 600)

# ── 3. Activation Bars (ALT 프레임·상태 칩과 겹치지 않도록 정확히 분리) ───────
act_bar(0, 176, 364, MUTED)       # 발신자: 요청 ~ 202 응답 수신
act_bar(1, 176, 364, INFO)        # Gateway: 수신 ~ 202 반환
act_bar(2, 276, 324, INFO)        # Queue: enqueue ~ ACK
act_bar(2, 408, 432, INFO)        # Queue: 비동기 consume 전달
act_bar(3, 412, 436, INFO)        # Worker: 수신 직후
act_bar(3, 504, 648, MUTED)       # Worker: ALT 프레임 내부 처리 (완전 포함)
act_bar(2, 536, 564, OK)          # Queue: commit 수신 (ALT 내부 완전 포함)
act_bar(2, 616, 644, BAD)         # Queue·DLQ: dlq.ops 수신 (ALT 내부 완전 포함)

# ── 4. 시간순 메시지 교환 (총 7개 메시지 + 1 self-loop + 1 상태 칩) ──────────
# (1) 발신자 → Gateway
msg(0, 1, "POST /webhook", 180, INFO, "info", sub="X-Hub-Signature-256 · evt-904")

# (2) Gateway 내부 검증 (self-loop, CX[1]=360 오른쪽 → CX[2]=596 왼쪽 여유 공간)
gx = CX[1]
d.arrow(
    [(gx + 8, 216), (gx + 36, 216), (gx + 36, 240), (gx + 8, 240)],
    INFO,
    "info",
    1.4,
)
d.t(gx + 46, 224, "HMAC 검증 · ID 중복 체크", 13, INFO, KR, "start", 600)
d.t(gx + 46, 242, "timing-safe compare", 11, MUTED, MONO, "start", 400)

# (3) Gateway → Queue (동기 enqueue)
msg(1, 2, "enqueue(evt-904)", 284, INFO, "info")

# (4) Queue → Gateway (동기 ACK, dashed + filled)
msg(2, 1, "ACK offset=4821", 320, MUTED, "ar", dash="5 4")

# (5) Gateway → 발신자 (단일 Focal: solid ACC + filled acc)
msg(1, 0, "202 Accepted (40ms)", 360, ACC, "acc", sub="타임아웃 10s 회피", sw=1.8)

# (6) Queue → Worker (비동기 전달: dashed + open arrowhead)
msg(2, 3, "consume(evt-904)", 420, INFO, "open-info", dash="5 4")

# (7) Worker 내부 멱등 실행 상태 칩 (activation bar 436 아래, ALT 492 위 독립 배치)
wx = CX[3]
pw, ph = 180, 28
d.box(wx - pw // 2, 452, pw, ph, PAPER2, INFO, 1.1, r=6)
d.t(wx, 471, "멱등 키 확인 · 실행", 13, INK, KR, "middle", 600)

# (8) ALT Region 1: 성공 시 commit + 감사 로그 (dashed OK + filled ok)
msg(3, 2, "commit · 감사 로그", 548, OK, "ok", dash="5 4")

# (9) ALT Region 2: 3회 실패 시 DLQ 격리 (dashed BAD + open-bad)
msg(3, 2, "push → dlq.ops", 624, BAD, "open-bad", dash="5 4", sub="지수 백오프 소진")

# ── 5. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("수신·검증·전달", INFO),
        ("즉시 202 응답(Focal)", ACC),
        ("멱등 완료·감사 로그", OK),
        ("3회 실패 → DLQ", BAD),
    ],
)

out = ASSETS / "03-01.webhook-async-pattern.svg"
d.save(str(out))
print(f"wrote {out.name}")
