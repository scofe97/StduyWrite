#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Watchdog 상시 발화와 외부 Heartbeat 침묵 경보 흐름 시퀀스 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import Seq, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    Seq, esc = _dd.Seq, _dd.esc
    PAPER, PAPER2, INK, MUTED, SOFT, RULE = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.SOFT, _dd.RULE
    ACC, OK, WARN, BAD, INFO = _dd.ACC, _dd.OK, _dd.WARN, _dd.BAD, _dd.INFO
    KR, MONO = _dd.KR, _dd.MONO


def _fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


def _est_w(txt, size):
    return sum(size * (1.0 if "가" <= ch <= "힣" else 0.62) for ch in str(txt))


class WatchdogSeq(Seq):
    """Seq 서브클래스: 한글은 KR 스택(12px+), 코드·수치는 MONO 스택, lead·범례도 12px로 출력한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 48 + len(lab) * 14

    def lanes_fixed(s, items, y0=100, lane_w=184, centers=(116, 336, 556, 776)):
        s.LX = {}
        for (nm, sub), cx in zip(items, centers):
            s.LX[nm] = cx
            s.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(cx, y0 + 20, nm, 13, INK, _fam(nm), "middle", 600)
            s.t(cx, y0 + 38, sub, 12, MUTED, _fam(sub))
        s.lane_top = y0 + 48
        return s.LX

    def activation(s, actor, y_top, y_bot):
        cx = s.LX[actor]
        s.o.append(
            f'<rect x="{cx - 4}" y="{y_top}" width="8" height="{y_bot - y_top}" '
            f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.9"/>'
        )

    def call(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 4 * d} {y} L {x2 - 4 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        s.t(mx, y - 10, label, 12, c, _fam(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 12, MUTED, _fam(sub))

    def self_check(s, actor, label, y, c=WARN, mk="warn", subs=None):
        x = s.LX[actor]
        s.path(
            f"M {x + 4} {y - 12} L {x + 28} {y - 12} L {x + 28} {y + 12} L {x + 4} {y + 12}",
            c,
            1.4,
            m=mk,
        )
        s.t(x + 36, y - 6, label, 12, c, _fam(label), "start", 600)
        if subs:
            for idx, line in enumerate(subs):
                s.t(x + 36, y + 12 + idx * 14, line, 12, MUTED, _fam(line), "start")

    def masked_text(s, x, y, txt, size, fill, anchor="start", weight=600, bg=PAPER):
        """생명선 점선이 글자 뒤를 가로지르지 않게 배경 패드를 먼저 깐다."""
        w = int(_est_w(txt, size)) + 10
        h = size + 6
        rx = x - w // 2 if anchor == "middle" else x - 5
        s.o.append(f'<rect x="{rx}" y="{y - size}" width="{w}" height="{h}" rx="3" fill="{bg}"/>')
        s.t(x, y, txt, size, fill, _fam(txt), anchor, weight)

    def section_frame(s, x, y, w, h, title, col):
        """시간순 구간 프레임(ALT 상호 배타 분기 대신 연속 구간 표현)."""
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" '
            f'fill="{PAPER2}" fill-opacity="0.72" stroke="{RULE}" stroke-width="1"/>'
        )
        s.masked_text(x + 16, y + 20, title, 12, col, "start", 600, bg=PAPER2)

    def status_pill(s, cx, y, txt, c, dash=None):
        w = int(_est_w(txt, 12)) + 24
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        s.o.append(
            f'<rect x="{cx - w // 2}" y="{y - 12}" width="{w}" height="24" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.2"{ds}/>'
        )
        s.t(cx, y + 4, txt, 12, c, _fam(txt), "middle", 600)


W, H = 920, 772
assert W % 4 == 0 and H % 4 == 0

d = WatchdogSeq(
    W,
    H,
    "META MONITORING · WATCHDOG HEARTBEAT SEQUENCE",
    "Watchdog 상시 발화와 외부 Heartbeat 침묵 경보 흐름",
    "정상 구간에서는 Prometheus Watchdog이 Alertmanager를 거쳐 00:00 첫 전송과 00:05 마지막 성공 ping으로 00:11까지 타이머를 리셋하고, 이어지는 장애 구간에서는 00:06 중단으로 00:10~00:11 예정 ping이 도착하지 않아 00:05 기준 Period 6분과 Grace Time 6분이 만료되는 00:17에 독립 채널로 침묵 경보를 발송한다.",
    lead="정상 구간(00:00~00:05)에 타이머를 리셋하고, 00:06 중단 뒤 Period 6m + Grace Time 6m 만료 시점(00:17)에 경보를 보냅니다",
)

# 4개 참여자 레인 (x=24..868, legend 우측선 872 와 정렬)
d.lanes_fixed(
    [
        ("Prometheus", "규칙 평가기"),
        ("Alertmanager", "Watchdog 라우트"),
        ("외부 수신기", "Dead Man's Switch"),
        ("독립 경보 채널", "SMS · 전화"),
    ],
    y0=100,
    lane_w=184,
    centers=(116, 336, 556, 776),
)

d.rails(712)

# 시작 요청 트리거 (생명선 점선 마스킹 적용)
d.masked_text(28, 170, "시작: 규칙 평가 (Operator 30s · 기본 1m)", 12, INFO, "start", 600)

# 시간순 구간 프레임 2개 (A 정상 구간 -> B 장애 구간, ALT 미사용)
d.section_frame(
    x=28,
    y=184,
    w=840,
    h=248,
    title="A. 정상 구간 · 00:00~00:05 (repeat_interval 5m, group_interval 1m)",
    col=OK,
)
d.section_frame(
    x=28,
    y=448,
    w=840,
    h=256,
    title="B. 장애 구간 · 00:06~00:17 (Period 6m + Grace Time 6m)",
    col=BAD,
)

# Activation bars
d.activation("Prometheus", 216, 412)
d.activation("Alertmanager", 216, 412)
d.activation("외부 수신기", 268, 412)
d.activation("외부 수신기", 576, 676)
d.activation("독립 경보 채널", 652, 676)

# Region A: 정상 구간 (A1 -> A2 -> A3 -> A4)
d.call(
    "Prometheus",
    "Alertmanager",
    "A1 Watchdog 상시 발화",
    232,
    INFO,
    mk="info",
    sub="00:00 · vector(1)",
)
d.call(
    "Alertmanager",
    "외부 수신기",
    "A2 첫 HTTP ping",
    284,
    OK,
    mk="ok",
    sub="00:00 · 5~6m 주기 전송",
)
d.call(
    "외부 수신기",
    "Alertmanager",
    "A3 200 OK",
    336,
    OK,
    mk="ok",
    dash="4 4",
    sub="Up · 타이머 리셋",
)
d.call(
    "Alertmanager",
    "외부 수신기",
    "A4 00:05 마지막 성공 ping",
    388,
    OK,
    mk="ok",
    sub="200 OK · 00:11까지 Up",
)

# Region B: 장애 구간 (B1 -> 00:10~00:11 미도착 -> B2 -> B3)
d.status_pill(226, 496, "B1 00:06 평가·전송 중단", BAD)
d.status_pill(446, 540, "00:10~00:11 예정 ping 미도착", BAD, dash="4 3")

d.self_check(
    "외부 수신기",
    "B2 00:17 만료 · Down",
    596,
    WARN,
    mk="warn",
    subs=("00:05 + Period 6m", "+ Grace Time 6m"),
)

# Focal 1곳 (ACC): 외부 수신기 -> 독립 경보 채널 침묵 경보 발송
d.call(
    "외부 수신기",
    "독립 경보 채널",
    "B3 침묵 경보 발송",
    664,
    ACC,
    mk="acc",
    sub="00:17 · 독립 채널",
)

d.legend(
    724,
    [
        ("규칙 발화", INFO),
        ("정상 ping", OK),
        ("경로 중단", BAD),
        ("유예 만료", WARN),
        ("침묵 경보", ACC),
    ],
)

out = d.save("02-01.watchdog-heartbeat-flow.svg")
print("wrote", out)
