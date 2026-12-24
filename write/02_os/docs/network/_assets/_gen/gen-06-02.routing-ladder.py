# 사실 출처: RFC 2328 §8.2·§9.4·§10.1·§10.5·§10.6, RFC 4271 §3.2·§8.2.2, RFC 8212 §3, FRR docs (about.html, zebra.html, ospfd.html, bgp.html)
# 타입 스펙: type-flowchart
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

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
            x += int(tw) + 44


def diamond(d, cx, cy, hw, hh, c, op="14", sw=1.2):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>')


W, H = 960, 680
d = Canvas(
    W,
    H,
    "DYNAMIC ROUTING 4-STEP LADDER",
    "동적 라우팅 4단계 추적 사다리",
    "경로 미설치 장애를 1단계 이웃·세션(Full/Established), 2단계 프리픽스 광고(network·RFC 8212), 3단계 프리픽스 수신(PfxRcd), 4단계 RIB 선정과 커널 FIB 설치(zebra·ip route) 순서로 점검해 끊긴 지점을 특정하는 판단 흐름도.",
    "이웃 · 광고 · 수신 · FIB 설치 네 칸을 위에서 아래로 점검해 끊긴 단계와 원인을 분리",
)

# 열 좌표 (모두 4의 배수)
LX, LW = 24, 224             # 왼쪽: 조회 명령 상자 (x=24..248)
DCX, DHW, DHH = 388, 88, 32  # 중앙: 판단 다이아몬드 (x=300..476, h=64)
RX, RW = 560, 376            # 오른쪽: 끊김 원인 상자 (x=560..936)
BOX_H = 64

# 열 헤더
d.t(LX + LW // 2, 108, "단계별 조회 명령", 13, MUTED, KR, "middle", 600)
d.t(RX + RW // 2, 108, "아니오 분기 · 대표 끊김 원인", 13, MUTED, KR, "middle", 600)

# 시작 Oval (rx=18)
START_Y, START_H = 96, 36
d.box(DCX - 88, START_Y, 176, START_H, PAPER2, RULE, 1.1, r=18)
d.t(DCX, START_Y + 23, "시작: 경로 미설치", 13, INK, KR, "middle", 600)

ROWS = [
    {
        "cmd1": "1 이웃 · 세션",
        "cmd2": "show ip ospf neighbor",
        "cmd3": "show bgp summary",
        "q": "1 Full · Up?",
        "q_col": INFO,
        "fail_col": BAD,
        "fail_mk": "bad",
        "f1": "OSPF: Area · 타이머 · 인증 불일치",
        "f2": "BGP: TCP 179 차단 · Active 반복",
    },
    {
        "cmd1": "2 프리픽스 광고",
        "cmd2": "show ip ospf database",
        "cmd3": "... advertised-routes",
        "q": "2 광고 송신?",
        "q_col": ACC,
        "fail_col": WARN,
        "fail_mk": "warn",
        "f1": "OSPF: network 누락 · LSA 부재",
        "f2": "BGP: network 누락 · RFC 8212 (Policy)",
    },
    {
        "cmd1": "3 프리픽스 수신",
        "cmd2": "show bgp summary (PfxRcd)",
        "cmd3": "... neighbors <ip> routes",
        "q": "3 수신 통과?",
        "q_col": INFO,
        "fail_col": WARN,
        "fail_mk": "warn",
        "f1": "인바운드 정책 거부 (RFC 8212)",
        "f2": "AS-PATH 루프 차단 · Next-Hop 불통",
    },
    {
        "cmd1": "4 RIB · 커널 FIB",
        "cmd2": "show ip route (zebra)",
        "cmd3": "ip route show · get",
        "q": "4 FIB 설치?",
        "q_col": INFO,
        "fail_col": BAD,
        "fail_mk": "bad",
        "f1": "zebra AD 밀림 (eBGP 20 < OSPF 110)",
        "f2": "Next-Hop 미해석 · 커널 설치 실패",
    },
]

Y0 = 164
STRIDE = 100

# 시작 -> 1번 다이아몬드
d.arrow([(DCX, START_Y + START_H), (DCX, Y0 - 4)], OK, "ok", sw=1.5)

for i, row in enumerate(ROWS):
    top = Y0 + i * STRIDE
    cy = top + DHH  # 196, 296, 396, 496
    bot = top + BOX_H

    # 왼쪽 조회 명령 상자
    d.tone(LX, top, LW, BOX_H, INFO, r=6, op="10", sw=1.1)
    d.t(LX + 12, top + 20, row["cmd1"], 13, INK, KR, "start", 600)
    d.t(LX + 12, top + 38, row["cmd2"], 11, MUTED, MONO, "start")
    d.t(LX + 12, top + 54, row["cmd3"], 11, MUTED, MONO, "start")

    # 명령 상자 -> 다이아몬드 (수평 직선)
    d.arrow([(LX + LW, cy), (DCX - DHW - 4, cy)], INFO, "info", sw=1.3, dash="4 3")

    # 중앙 판단 다이아몬드 (2번만 ACC focal)
    is_focal = row["q_col"] == ACC
    diamond(d, DCX, cy, DHW, DHH, row["q_col"], op="18" if is_focal else "12", sw=1.5 if is_focal else 1.2)
    d.t(DCX, cy + 5, row["q"], 13, ACC if is_focal else INK, KR, "middle", 600)

    # 오른쪽 분기(아니오) 수평 화살표 + 끊김 원인 상자
    d.arrow([(DCX + DHW, cy), (RX - 4, cy)], row["fail_col"], row["fail_mk"], sw=1.5)
    d.t((DCX + DHW + RX) // 2, cy - 10, "아니오", 13, row["fail_col"], KR, "middle", 600)

    d.tone(RX, top, RW, BOX_H, row["fail_col"], r=6, op="12", sw=1.2)
    d.t(RX + 14, top + 26, row["f1"], 13, INK, KR, "start")
    d.t(RX + 14, top + 48, row["f2"], 13, MUTED, KR, "start")

    # 아래 분기(예) 수직 화살표 -> 다음 다이아몬드 또는 최종 종료 타원
    next_top = Y0 + (i + 1) * STRIDE
    d.arrow([(DCX, bot), (DCX, next_top - 4)], OK, "ok", sw=1.5)
    d.t(DCX - 12, bot + 22, "예", 13, OK, KR, "end", 600)

# 종료 Oval (rx=18)
END_Y, END_H = Y0 + 4 * STRIDE, 36  # 564..600
d.tone(DCX - 88, END_Y, 176, END_H, OK, r=18, op="18", sw=1.4)
d.t(DCX, END_Y + 23, "커널 FIB 포워딩 정상", 13, OK, KR, "middle", 600)

d.legend(
    628,
    [
        ("조회 · 정상 판단", INFO),
        ("다음 단계 · 정상", OK),
        ("핵심 함정 (광고 관문)", ACC),
        ("정책 · 고착 중단", WARN),
        ("세션 · 설치 실패", BAD),
    ],
)

d.save("06-02.routing-ladder.svg")
