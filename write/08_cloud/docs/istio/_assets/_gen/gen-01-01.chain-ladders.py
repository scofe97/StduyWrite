# -*- coding: utf-8 -*-
"""ISTIO_INBOUND·ISTIO_OUTPUT 체인의 규칙 판정 사다리 두 장.

한 생성기가 두 장을 뽑는다 (writing-method: 장마다 타입을 선언한다).
선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
좌표는 모두 4의 배수다. 규칙이 위에서 아래로 평가되므로 세로로 쌓고, 일치하면 오른쪽으로 빠진다.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

OUT_DIR = pathlib.Path(__file__).parent.parent


def has_hangul(s):
    return any("가" <= ch <= "힣" for ch in str(s))


def label(d, x, y, txt, size=12, fill=INK, anchor="middle", weight=400):
    d.t(x, y, txt, size, fill, KR if has_hangul(txt) else MONO, anchor, weight)


def oval(d, x, y, w, h, txt, c):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" '
        f'fill="{c}14" stroke="{c}" stroke-width="1.2"/>'
    )
    label(d, x + w // 2, y + h // 2 + 5, txt, 13, c, "middle", 600)


def diamond(d, cx, cy, w, h, line1, line2, c):  # 글자가 변에 닿지 않도록 w=300, h=84 를 쓴다
    pts = f"{cx - w // 2},{cy} {cx},{cy - h // 2} {cx + w // 2},{cy} {cx},{cy + h // 2}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    label(d, cx, cy - 4, line1, 13, INK, "middle", 600)
    label(d, cx, cy + 14, line2, 12, MUTED, "middle")


def rect(d, x, y, w, h, line1, line2, c, focal=False):
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.4"/>'
        )
    else:
        d.tone(x, y, w, h, c, 6, "14", 1.2)
    label(d, x + w // 2, y + 17, line1, 13, ACC if focal else c, "middle", 600)
    if line2:
        label(d, x + w // 2, y + 35, line2, 12, MUTED, "middle")


# ───────────────────────── 1. 인바운드 ─────────────────────────
# 타입 스펙: type-flowchart
W1, H1 = 960, 636
d1 = D(
    W1, H1,
    "ISTIO_INBOUND · RULE LADDER",
    "인바운드 체인의 포트 판정 — 제외 포트는 RETURN, 나머지는 15006",
    "PREROUTING 의 TCP 패킷이 ISTIO_INBOUND 에서 15008, 관리 포트 15090·15021·15020 이면 RETURN 으로 빠지고, "
    "그 밖의 포트는 ISTIO_IN_REDIRECT 가 목적지 포트를 15006 으로 바꾼다",
    lead="규칙은 위에서 아래로 평가되고, 제외 포트가 먼저 빠져나간 뒤에야 REDIRECT 가 적용됩니다",
)
CX = 300
oval(d1, CX - 112, 100, 224, 36, "PREROUTING · TCP 패킷", INFO)
d1.arrow([(CX, 136), (CX, 164)], MUTED, "ar", 1.4)
rect(d1, CX - 100, 164, 200, 40, "ISTIO_INBOUND", "체인 안에서 위부터 평가", INFO)
d1.arrow([(CX, 204), (CX, 232)], MUTED, "ar", 1.4)

# 판정 1: 15008
diamond(d1, CX, 274, 300, 84, "목적지 포트", "15008 ?", INFO)
d1.arrow([(CX + 150, 274), (584, 274)], OK, "ok", 1.4)
label(d1, 588 - 28, 264, "일치", 12, OK, "middle")
rect(d1, 588, 250, 340, 48, "RETURN", "HBONE 터널 포트 (맨 앞 규칙)", OK)
d1.arrow([(CX, 316), (CX, 344)], MUTED, "ar", 1.4)
label(d1, CX + 12, 334, "아니면", 12, MUTED, "start")

# 판정 2: 관리 포트
diamond(d1, CX, 386, 300, 84, "목적지 포트", "15090 15021 15020 ?", INFO)
d1.arrow([(CX + 150, 386), (584, 386)], OK, "ok", 1.4)
label(d1, 588 - 28, 376, "일치", 12, OK, "middle")
rect(d1, 588, 362, 340, 48, "RETURN", "Envoy 메트릭 · 헬스 체크 · 병합 메트릭", OK)
d1.arrow([(CX, 428), (CX, 456)], MUTED, "ar", 1.4)
label(d1, CX + 12, 446, "아니면", 12, MUTED, "start")

rect(d1, CX - 140, 456, 280, 52, "ISTIO_IN_REDIRECT", "REDIRECT --to-ports 15006", INFO)
d1.arrow([(CX, 508), (CX, 540)], ACC, "acc", 1.4)
oval(d1, CX - 112, 540, 224, 36, "Envoy 인바운드 :15006", ACC)

d1.legend(596, [
    ("제외 포트 (RETURN)", OK),
    ("가로채기 (REDIRECT)", INFO),
    ("Envoy 리스너 도착", ACC),
])
d1.save(OUT_DIR / "01-01.inbound-ladder.svg")
print("생성 완료: 01-01.inbound-ladder.svg")

# ───────────────────────── 2. 아웃바운드 ─────────────────────────
# 타입 스펙: type-flowchart
W2 = 960
ROW_H, GAP = 40, 20
ROWS = [
    # (번호, 조건, 결과 1줄, 결과 2줄, 색, focal)
    ("1", "OutboundPortsExclude 포트 (옵션)", "RETURN", "제외 포트 직통", OK, False),
    ("2", "lo 인터페이스 · 출발지 127.0.0.6", "RETURN", "인바운드 패스스루", OK, False),
    ("3", "lo · 목적지 ≠ 127.0.0.1 · UID 1337", "ISTIO_IN_REDIRECT", ":15006", INFO, False),
    ("4", "lo · UID ≠ 1337", "RETURN", "앱의 루프백 직통", OK, False),
    ("5", "UID 1337", "RETURN", "Envoy · pilot-agent 송신", OK, False),
    ("6", "GID 1337 (3~5번과 같은 세 규칙)", "3~5번과 같은 결과", "", MUTED, False),
    ("7", "DNS 캡처 활성 (옵션)", "ISTIO_OUTPUT_DNS", "REDIRECT :15053", INFO, False),
    ("8", "목적지 127.0.0.1", "RETURN", "localhost 직통", OK, False),
    ("9", "OutboundIPRangesExclude 대역 (옵션)", "RETURN", "제외 대역 직통", OK, False),
    ("10", "나머지 (OutboundIPRangesInclude 기본 *)", "ISTIO_REDIRECT", ":15001", ACC, True),
]
TOP = 160
STRIDE = ROW_H + GAP
H2 = TOP + STRIDE * len(ROWS) + 76
d2 = D(
    W2, H2,
    "ISTIO_OUTPUT · RULE LADDER",
    "아웃바운드 체인의 평가 순서 — 예외가 먼저, 15001 은 마지막",
    "OUTPUT 의 패킷이 ISTIO_OUTPUT 에서 제외 포트, 127.0.0.6, UID·GID 1337, DNS, localhost, 제외 대역 순으로 "
    "검사되어 일치하면 RETURN 이나 15006 으로 빠지고, 어디에도 걸리지 않은 패킷만 ISTIO_REDIRECT 로 15001 에 간다",
    lead="규칙은 위에서 아래로 평가되고 첫 일치에서 끝납니다. 15001 로 가는 규칙이 맨 아래에 있는 이유입니다",
)
CXL = 312
oval(d2, CXL - 148, 92, 296, 36, "OUTPUT (nat) → ISTIO_OUTPUT", INFO)
d2.arrow([(CXL, 128), (CXL, TOP)], MUTED, "ar", 1.4)
LX, LW = 32, 560
RX, RW = 664, 264
for i, (no, cond, r1, r2, c, focal) in enumerate(ROWS):
    y = TOP + STRIDE * i
    d2.box(LX, y, LW, ROW_H, PAPER2, RULE, 1.0, 6)
    d2.t(LX + 24, y + 26, no, 13, SOFT, MONO, "middle", 600)
    d2.t(LX + 48, y + 26, cond, 13, INK, KR, "start")
    d2.arrow([(LX + LW, y + ROW_H // 2), (RX, y + ROW_H // 2)], c if c != MUTED else MUTED,
             {OK: "ok", INFO: "info", ACC: "acc", MUTED: "ar"}[c], 1.4)
    label(d2, (LX + LW + RX) // 2, y + ROW_H // 2 - 6, "일치", 12, c, "middle")
    if r2:
        rect(d2, RX, y - 4, RW, ROW_H + 8, r1, r2, c, focal)
    else:
        rect(d2, RX, y - 4, RW, ROW_H + 8, "", "", c, focal)
        label(d2, RX + RW // 2, y + 25, r1, 13, c, "middle", 600)
    if i < len(ROWS) - 1:
        d2.arrow([(CXL, y + ROW_H), (CXL, y + STRIDE)], MUTED, "ar", 1.2)
        label(d2, CXL + 12, y + ROW_H + 14, "아니면", 12, MUTED, "start")

d2.legend(H2 - 52, [
    ("RETURN (예외 직통)", OK),
    ("REDIRECT (15006·15053)", INFO),
    ("Envoy 15001", ACC),
])
d2.save(OUT_DIR / "01-01.outbound-ladder.svg")
print("생성 완료: 01-01.outbound-ladder.svg")
