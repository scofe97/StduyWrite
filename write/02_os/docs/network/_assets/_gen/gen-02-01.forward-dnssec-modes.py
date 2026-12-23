# 사실 출처: BIND 9 ARM (forward first/only, validate-except, dnssec-validation), BIND 9.18.49 실측
# 타입 스펙: type-flowchart
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더하고 마름모 분기를 그린다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def diamond(self, cx, cy, dx, dy, fill, stroke, sw=1.2):
        pts = f"{cx},{cy - dy} {cx + dx},{cy} {cx},{cy + dy} {cx - dx},{cy}"
        self.o.append(
            f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )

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
            x += int(tw) + 40


W, H = 960, 576
d = Canvas(
    W,
    H,
    "BIND9 FORWARD · DNSSEC BRANCH",
    "bind9 forward 모드와 사설 존 DNSSEC 검증 분기",
    "상위 DNS 무응답 시 forward first 는 루트 재귀를 시도해 폐쇄망에서 타임아웃되고 forward only 는 즉시 실패한다. 사설 존 type forward 응답은 validate-except 가 없으면 NXDOMAIN·SERVFAIL 로 차단되고 예외 등록 시 정상 응답한다.",
    "상위 무응답 시 forward 모드 차이와 사설 존 전달 시 DNSSEC 예외(validate-except) 유무 분기",
)

# Column centers (4 outcomes, 4px grid)
C1, C2, C3, C4 = 120, 344, 596, 844
BOX_W = 192

Y_START = 92
CY_D1 = 192
CY_D2 = 288
Y_ACT = 364
H_ACT = 56
Y_END = 452
H_END = 40

# Connectors drawn first (strictly orthogonal)
# Start -> D1
d.arrow([(480, Y_START + 40), (480, CY_D1 - 36)], MUTED, "ar", sw=1.4)

# D1 -> D2 (Left: No response)
d.arrow([(480 - 112, CY_D1), (232, CY_D1), (232, CY_D2 - 36)], WARN, "warn", sw=1.5)
d.t(356, CY_D1 - 12, "무응답", 13, WARN, KR, "end")

# D1 -> D3 (Right: Private zone answer received)
d.arrow([(480 + 112, CY_D1), (720, CY_D1), (720, CY_D2 - 36)], ACC, "acc", sw=1.5)
d.t(604, CY_D1 - 12, "사설 존 응답", 13, ACC, KR, "start")

# D2 -> C1 (first) & C2 (only)
d.arrow([(232 - 84, CY_D2), (C1, CY_D2), (C1, Y_ACT - 4)], WARN, "warn", sw=1.5)
d.t(140, CY_D2 - 12, "first (기본)", 13, WARN, KR, "end")

d.arrow([(232 + 84, CY_D2), (C2, CY_D2), (C2, Y_ACT - 4)], WARN, "warn", sw=1.5)
d.t(324, CY_D2 - 12, "only (폐쇄망 권장)", 13, WARN, KR, "start")

# D3 -> C3 (no validate-except) & C4 (with validate-except)
d.arrow([(720 - 92, CY_D2), (C3, CY_D2), (C3, Y_ACT - 4)], BAD, "bad", sw=1.5)
d.t(616, CY_D2 - 12, "없음 (auto)", 13, BAD, KR, "end")

d.arrow([(720 + 92, CY_D2), (C4, CY_D2), (C4, Y_ACT - 4)], OK, "ok", sw=1.5)
d.t(824, CY_D2 - 12, "있음 (예외)", 13, OK, KR, "start")

# Action -> End ovals
for cx, c, mk in ((C1, BAD, "bad"), (C2, WARN, "warn"), (C3, BAD, "bad"), (C4, OK, "ok")):
    d.arrow([(cx, Y_ACT + H_ACT), (cx, Y_END - 4)], c, mk, sw=1.4)

# Start oval (rx=20)
d.box(312, Y_START, 336, 40, PAPER2, RULE, 1.1, r=20)
d.t(480, Y_START + 25, "시작: 비권한 도메인 질의 (forwarders)", 13, INK, KR, "middle", 600)

# Decision diamonds
d.diamond(480, CY_D1, 112, 32, PAPER2, MUTED, 1.2)
d.t(480, CY_D1 + 5, "1 상위 DNS 응답?", 13, INK, KR, "middle", 600)

d.diamond(232, CY_D2, 84, 32, PAPER2, WARN, 1.3)
d.t(232, CY_D2 + 5, "forward 모드?", 13, INK, KR, "middle", 600)

d.diamond(720, CY_D2, 92, 32, f"{ACC}16", ACC, 1.5)
d.t(720, CY_D2 + 5, "validate-except?", 13, ACC, MONO, "middle", 600)

# Action rectangles (rx=6)
d.tone(C1 - BOX_W // 2, Y_ACT, BOX_W, H_ACT, WARN, r=6, op="12", sw=1.2)
d.t(C1, Y_ACT + 24, "2a 루트 재귀 시도", 13, INK, KR, "middle", 600)
d.t(C1, Y_ACT + 44, "외부 53 포트 전송", 13, MUTED, KR)

d.tone(C2 - BOX_W // 2, Y_ACT, BOX_W, H_ACT, WARN, r=6, op="12", sw=1.2)
d.t(C2, Y_ACT + 24, "2b 루트 재귀 생략", 13, INK, KR, "middle", 600)
d.t(C2, Y_ACT + 44, "상위만 확인 후 종료", 13, MUTED, KR)

d.tone(C3 - BOX_W // 2, Y_ACT, BOX_W, H_ACT, BAD, r=6, op="12", sw=1.2)
d.t(C3, Y_ACT + 24, "3a 루트 위임 검증 실패", 13, INK, KR, "middle", 600)
d.t(C3, Y_ACT + 44, "사설 존 서명 부재", 13, MUTED, KR)

d.tone(C4 - BOX_W // 2, Y_ACT, BOX_W, H_ACT, OK, r=6, op="12", sw=1.2)
d.t(C4, Y_ACT + 24, "3b DNSSEC 검증 우회", 13, INK, KR, "middle", 600)
d.t(C4, Y_ACT + 44, "validate-except 적용", 13, OK, KR)

# End ovals (rx=20)
d.tone(C1 - BOX_W // 2, Y_END, BOX_W, H_END, BAD, r=20, op="16", sw=1.3)
d.t(C1, Y_END + 25, "폐쇄망 타임아웃", 13, BAD, KR, "middle", 600)

d.tone(C2 - BOX_W // 2, Y_END, BOX_W, H_END, WARN, r=20, op="14", sw=1.2)
d.t(C2, Y_END + 25, "즉시 실패 반환", 13, WARN, KR, "middle", 600)

d.tone(C3 - BOX_W // 2, Y_END, BOX_W, H_END, BAD, r=20, op="16", sw=1.3)
d.t(C3, Y_END + 25, "NXDOMAIN · SERVFAIL", 12, BAD, MONO, "middle", 600)

d.tone(C4 - BOX_W // 2, Y_END, BOX_W, H_END, OK, r=20, op="16", sw=1.3)
d.t(C4, Y_END + 25, "정상 IP 응답 반환", 13, OK, KR, "middle", 600)

d.legend(524, [
    ("DNSSEC 예외 분기", ACC),
    ("정상 응답", OK),
    ("즉시 실패 · 우회 지연", WARN),
    ("타임아웃 · 검증 실패", BAD),
])

d.save("02-01.forward-dnssec-modes.svg")
