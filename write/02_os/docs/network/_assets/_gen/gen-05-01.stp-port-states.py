# 사실 출처: IEEE 802.1D / IEEE 802.1w (RFC 4188 · RFC 4318) / Linux net/bridge/br_stp.c
# 타입 스펙: type-state
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더하고 상태 기호·존을 추가한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def zone(self, x, y, w, h, title):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{PAPER2}" fill-opacity="0.45" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 3"/>'
        )
        self.t(x + 14, y + 22, title, 12, MUTED, KR, "start", 600)

    def start_dot(self, cx, cy):
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{INK}"/>')

    def end_dot(self, cx, cy, c=OK):
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="none" stroke="{c}" stroke-width="1.5"/>')
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{c}"/>')

    def state_card(self, x, y, w, h, name, line1, line2, c, focal=False):
        sw = 1.4 if focal else 1.2
        op = "18" if focal else "14"
        self.tone(x, y, w, h, c, r=8, op=op, sw=sw)
        self.t(x + w // 2, y + 24, name, 13, INK, MONO, "middle", 600)
        self.t(x + w // 2, y + 46, line1, 12, c, KR)
        self.t(x + w // 2, y + 66, line2, 12, MUTED, KR)

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 48


W, H = 920, 560
d = Canvas(
    W,
    H,
    "STP 802.1D VS RSTP 802.1W",
    "802.1D STP와 802.1w RSTP 포트 상태 전이 비교",
    "IEEE 802.1D는 Blocking에서 Listening(15초)과 Learning(15초)을 거쳐 Forwarding까지 30초를 기다린다. IEEE 802.1w RSTP는 앞 세 상태를 Discarding으로 합치고 Proposal/Agreement와 Edge Port로 30초 대기를 생략한다.",
    "시작: 포트 UP · 토폴로지 변경 — 802.1D는 15s×2(30s) 대기, 802.1w는 P/A로 즉시 수렴",
)

# Zone 1: IEEE 802.1D STP
Z1_Y, Z1_H = 96, 192
d.zone(16, Z1_Y, W - 32, Z1_H, "IEEE 802.1D (STP) · 15s×2 = 30s")

# Track A coordinates (multiples of 4)
AY = 144
AH = 80
A_CY = AY + AH // 2  # 184
AW = 140
AX1, AX2, AX3, AX4 = 96, 292, 488, 684

# Start dot A -> Blocking
d.start_dot(40, A_CY)
d.arrow([(48, A_CY), (AX1 - 4, A_CY)], MUTED, "ar", sw=1.4)
d.t(70, A_CY - 12, "A1 UP", 12, MUTED, MONO)

# Blocking -> Listening
d.arrow([(AX1 + AW, A_CY), (AX2 - 4, A_CY)], WARN, "warn", sw=1.5)
d.t((AX1 + AW + AX2) // 2, A_CY - 12, "A2 선출", 12, WARN, KR)

# Listening -> Learning
d.arrow([(AX2 + AW, A_CY), (AX3 - 4, A_CY)], WARN, "warn", sw=1.5)
d.t((AX2 + AW + AX3) // 2, A_CY - 12, "A3 15s", 12, WARN, MONO)

# Learning -> Forwarding
d.arrow([(AX3 + AW, A_CY), (AX4 - 4, A_CY)], OK, "ok", sw=1.5)
d.t((AX3 + AW + AX4) // 2, A_CY - 12, "A4 15s", 12, OK, MONO)

# Forwarding -> End dot A (52px arrow for visual balance & lint compliance)
d.arrow([(AX4 + AW, A_CY), (872, A_CY)], OK, "ok", sw=1.4)
d.end_dot(884, A_CY, OK)

# Return path: topology change / non-designated back to Blocking
d.arrow(
    [(AX4 + AW // 2, AY + AH), (AX4 + AW // 2, 256), (AX1 + AW // 2, 256), (AX1 + AW // 2, AY + AH + 4)],
    BAD,
    "bad",
    sw=1.3,
    dash="4 3",
)
d.t((AX1 + AX4 + AW) // 2, 276, "비지정 포트 · 루프 시 Blocking 복귀", 12, BAD, KR)

# State cards A
d.state_card(AX1, AY, AW, AH, "Blocking", "BPDU 수신만", "학습 ✗ · 전달 ✗", BAD)
d.state_card(AX2, AY, AW, AH, "Listening", "15s 타이머", "학습 ✗ · 전달 ✗", WARN)
d.state_card(AX3, AY, AW, AH, "Learning", "15s 타이머", "학습 ✓ · 전달 ✗", WARN)
d.state_card(AX4, AY, AW, AH, "Forwarding", "데이터 전달", "학습 ✓ · 전달 ✓", OK)


# Zone 2: IEEE 802.1w RSTP
Z2_Y, Z2_H = 304, 196
d.zone(16, Z2_Y, W - 32, Z2_H, "IEEE 802.1w (RSTP) · 3상태 · 3×Hello(6s)")

BY = 352
BH = 80
B_CY = BY + BH // 2  # 392
BX1, BW1 = 96, 212
BX2, BW2 = 396, 168
BX3, BW3 = 652, 172

# Start dot B -> Discarding
d.start_dot(40, B_CY)
d.arrow([(48, B_CY), (BX1 - 4, B_CY)], MUTED, "ar", sw=1.4)
d.t(70, B_CY - 12, "B1 UP", 12, MUTED, MONO)

# Discarding -> Learning (focal ACC)
d.arrow([(BX1 + BW1, B_CY), (BX2 - 4, B_CY)], ACC, "acc", sw=1.6)
d.t((BX1 + BW1 + BX2) // 2, B_CY - 12, "B2 P/A", 12, ACC, MONO)

# Learning -> Forwarding (OK)
d.arrow([(BX2 + BW2, B_CY), (BX3 - 4, B_CY)], OK, "ok", sw=1.6)
d.t((BX2 + BW2 + BX3) // 2, B_CY - 12, "B3 즉시", 12, OK, MONO)

# Forwarding -> End dot B
d.arrow([(BX3 + BW3, B_CY), (872, B_CY)], OK, "ok", sw=1.4)
d.end_dot(884, B_CY, OK)

# Edge Port bypass: Discarding -> Forwarding directly
d.arrow(
    [(BX1 + BW1 // 2, BY + BH), (BX1 + BW1 // 2, 460), (BX3 + BW3 // 2, 460), (BX3 + BW3 // 2, BY + BH + 4)],
    OK,
    "ok",
    sw=1.4,
    dash="4 3",
)
d.t((BX1 + BW1 // 2 + BX3 + BW3 // 2) // 2, 482, "B2b Edge Port (즉시 Forwarding)", 12, OK, KR)

# State cards B
d.state_card(BX1, BY, BW1, BH, "Discarding", "Disabled·Blocking·Listening", "학습 ✗ · 전달 ✗", BAD)
d.state_card(BX2, BY, BW2, BH, "Learning", "합의 뒤 즉시 통과", "학습 ✓ · 전달 ✗", ACC, focal=True)
d.state_card(BX3, BY, BW3, BH, "Forwarding", "빠른 수렴", "학습 ✓ · 전달 ✓", OK)

d.legend(
    516,
    [
        ("차단 · 폐기", BAD),
        ("802.1D 15s 대기", WARN),
        ("RSTP P/A 즉시 전환", ACC),
        ("정상 전달", OK),
    ],
)

d.save("05-01.stp-port-states.svg")
