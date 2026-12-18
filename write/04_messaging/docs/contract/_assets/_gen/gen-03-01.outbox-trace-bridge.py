#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Outbox 경계 traceparent·baggage 캡처, 스레드 단절, 원격 부모/Span Link 복원 및 Kafka 발행 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 960, 664
assert W % 4 == 0 and H % 4 == 0


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class OutboxSeq(Seq):
    """4개 레인을 4px 격자에 맞추고 한글은 KR 13px, 식별자·헤더 값은 MONO 11px 로 구분한다."""

    def lanes(self, names, y0=104, lane_w=192):
        self.LX = {}
        centers = [124, 360, 596, 832]
        for x, (nm, sub) in zip(centers, names):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            sz_n = 13 if has_kr(nm) else 12
            self.t(x, y0 + 20, nm, sz_n, INK, KR if has_kr(nm) else MONO, "middle", 600)
            sz_s = 13 if has_kr(sub) else 11
            self.t(x, y0 + 39, sub, sz_s, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, lane, y1, y2, c=MUTED):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{INK}0F" stroke="{c}" stroke-width="0.9"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 5 * sgn} {y} L {x2 - 5 * sgn} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        lsz = 13 if has_kr(label) else 11
        self.t(mx, y - 10, label, lsz, c, KR if has_kr(label) else MONO, "middle", 600)
        if sub:
            ssz = 13 if has_kr(sub) else 11
            self.t(mx, y + 18, sub, ssz, MUTED, KR if has_kr(sub) else MONO)

    def state(self, a, txt, y, c):
        x = self.LX[a]
        is_kr = has_kr(txt)
        sz = 13 if is_kr else 11
        w = int(sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt)) + 24)
        w = (w + 3) // 4 * 4
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(x, y + 4, txt, sz, c, KR if is_kr else MONO)


d = OutboxSeq(
    W,
    H,
    "SEQUENCE · OUTBOX TRACE CONTEXT BRIDGE",
    "Outbox 경계에서 traceparent 와 baggage 를 복원하는 흐름",
    "Request Thread 가 활성 Span 의 traceparent 와 baggage 값을 Outbox DB 에 저장하고 "
    "스레드·트랜잭션 경계 단절 뒤 Outbox Poller 가 미발행 행을 읽어 단건 발행은 원격 부모 복원, "
    "배치 발행은 Span Links 로 Kafka Record Headers 에 이어 붙이는 시간순 흐름이다.",
    lead="요청 스레드에서 문자열로 직렬화한 추적·Baggage 값을 폴러가 원격 부모 또는 Span Links 로 복원합니다",
)

d.lanes(
    [
        ("Request Thread", "HTTP · TX"),
        ("Outbox DB", "outbox_event"),
        ("Outbox Poller", "별도 스레드"),
        ("Kafka Broker", "Record Headers"),
    ],
    y0=104,
    lane_w=192,
)
d.rails(600)

# 활성 구간 막대 (ALT 경계·구분선과 겹치지 않게 분리)
d.act("Request Thread", 196, 248, INFO)
d.act("Outbox DB", 212, 248, INFO)
d.act("Outbox Poller", 304, 384, INFO)
d.act("Outbox DB", 304, 384, INFO)
d.act("Outbox Poller", 444, 484, ACC)
d.act("Kafka Broker", 444, 484, ACC)
d.act("Outbox Poller", 544, 580, OK)
d.act("Kafka Broker", 544, 580, OK)

# 1. 요청 스레드 활성 Span 상태
d.state("Request Thread", "Span a1b2 활성", 176, INFO)

# 2. Outbox 행에 traceparent·baggage 직렬화 저장
d.msg(
    "Request Thread",
    "Outbox DB",
    "INSERT 00-4bf9…-a1b2-01",
    224,
    c=INFO,
    mk="info",
    sub="baggage: x-swimlane=v2",
)

# 3. 스레드·TX 경계 단절선 (텍스트 좌우로 점선을 끊어 text-line 겹침 방지)
BOUND_Y = 272
d.line(28, BOUND_Y, 392, BOUND_Y, BAD, 1.2, "6 4")
d.line(564, BOUND_Y, 932, BOUND_Y, BAD, 1.2, "6 4")
d.t(478, BOUND_Y + 4, "스레드·TX 경계 단절", 13, BAD, KR, "middle", 600)

# 4. 폴러가 미발행 Outbox 행 조회 및 반환
d.msg(
    "Outbox Poller",
    "Outbox DB",
    "SELECT PENDING",
    316,
    c=MUTED,
    mk="ar",
    sub="미발행 행 조회",
)
d.msg(
    "Outbox DB",
    "Outbox Poller",
    "00-4bf9…-a1b2-01",
    372,
    c=INFO,
    mk="info",
    dash="5 4",
    sub="baggage: x-swimlane=v2",
)

# 5. ALT 결합 프래그먼트 — 단건 Parent-Child vs 배치 Span Links
FX, FY, FW, FH = 500, 404, 428, 188
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 13, "ALT", 8, MUTED, MONO, "middle", 600)

# 분기 1: 단건 발행 — 원격 부모 복원 (Focal: ACC)
d.t(612, 424, "[단건 · Parent-Child]", 13, ACC, KR, "start", 600)
d.msg(
    "Outbox Poller",
    "Kafka Broker",
    "00-4bf9…-c3d4-01",
    464,
    c=ACC,
    mk="acc",
    sub="parent=a1b2 · x-swimlane=v2",
)

# 분기 구분선
DIV_Y = 500
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# 분기 2: 배치 발행 — Span Links
d.t(612, 522, "[배치 · Span Links]", 13, OK, KR, "start", 600)
d.msg(
    "Outbox Poller",
    "Kafka Broker",
    "00-9e12…-f7e8-01",
    560,
    c=OK,
    mk="ok",
    sub="link:[a1b2] · x-swimlane=v2",
)

LEG_Y = 616
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("캡처·DB 조회", INFO),
        ("스레드 경계 단절", BAD),
        ("단건 부모 복원", ACC),
        ("배치 Span Link", OK),
    ],
)

out = ASSETS / "03-01.outbox-trace-bridge.svg"
d.save(str(out))
print(f"wrote {out.name}")
