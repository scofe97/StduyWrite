# 사실 출처: RFC 4787 §6, RFC 5382 §7.2 (Hairpinning Behavior), RFC 9293 (RST on unexpected SYN-ACK)
# 타입 스펙: type-sequence
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class SeqFlow(Seq):
    """dd.py 무수정으로 한글 스택·13px 크기·ALT 프레임·필을 지원하는 시퀀스 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(self, names, centers, y0=96, lane_w=236):
        self.LX = {}
        for (nm, sub), x in zip(names, centers):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 52, PAPER2, RULE, 1.0)
            self.t(x, y0 + 22, nm, 14, INK, KR, "middle", 600)
            self.t(x, y0 + 42, sub, 13 if has_kr(sub) else 12, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 52
        return self.LX

    def act(self, a, y1, y2):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}0F" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None, bold=True):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) // 2
        kr = has_kr(label)
        self.t(mx, y - 10, label, 13 if kr else 12, c, KR if kr else MONO, "middle", 600 if bold else 400)
        if sub:
            skr = has_kr(sub)
            self.t(mx, y + 18, sub, 13 if skr else 11, MUTED, KR if skr else MONO)

    def pill(self, a, txt, y, c, focal=False):
        x = self.LX[a]
        kr = has_kr(txt)
        sz = 13 if kr else 12
        w = int(text_w(txt, sz)) + 24
        fill = f"{c}1F" if focal else PAPER
        sw = "1.4" if focal else "1.1"
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="9" '
            f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
        )
        self.t(x, y + 5, txt, sz, c, KR if kr else MONO, "middle", 600)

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
            x += int(text_w(lab, 13)) + 36


W, H = 960, 780
d = SeqFlow(
    W,
    H,
    "NAT HAIRPINNING LOOPBACK SEQUENCE",
    "NAT 헤어핀 실패와 헤어핀 SNAT 왕복 경유 대비",
    "같은 10.10.1.0/24 서브넷의 내부 클라이언트 10.10.1.10:52000이 공인 주소 203.0.113.10:8080으로 SYN을 보낼 때, DNAT만 적용하면 소스 IP가 보존돼 내부 서버 10.10.1.20:80이 NAT를 건너뛰고 직접 SYN-ACK를 보내 클라이언트에서 주소·포트 불일치로 RST가 발생한다. 반면 헤어핀 SNAT로 소스를 10.10.1.1:41000으로 바꾸면 응답이 NAT를 경유해 203.0.113.10:8080으로 역변환되어 연결이 수립된다.",
    "DNAT만 적용하면 같은 /24 서버가 NAT를 건너뛰어 주소·포트 불일치 RST · 헤어핀 SNAT는 왕복 경유를 강제",
)

CENTERS = (144, 480, 816)
d.lanes(
    [
        ("내부 클라이언트", "10.10.1.10:52000"),
        ("NAT 게이트웨이", "203.0.113.10 / 10.10.1.1"),
        ("내부 서버 (같은 /24)", "10.10.1.20:80"),
    ],
    CENTERS,
    y0=96,
    lane_w=236,
)
d.rails(708)

# Shared start request
d.t(156, 172, "시작: 내부에서 공인 IP 접속", 13, INFO, KR, "start", 600)
d.msg(
    "내부 클라이언트",
    "NAT 게이트웨이",
    "1 SYN 10.10.1.10:52000 → 203.0.113.10:8080",
    204,
    INFO,
    "info",
)

# ALT combined fragment: DNAT only (hairpin fail) vs DNAT + hairpin SNAT (success)
FX, FY, FW, FH = 40, 232, 880, 464
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

DIV_Y = 456
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# Region 1: DNAT only (source preserved -> direct reply -> RST)
d.t(160, 256, "[A: DNAT만 적용 (헤어핀 실패)]", 13, BAD, KR, "start", 600)
d.pill("NAT 게이트웨이", "DNAT: dst→10.10.1.20:80", 288, WARN)
d.act("NAT 게이트웨이", 308, 340)
d.msg(
    "NAT 게이트웨이",
    "내부 서버 (같은 /24)",
    "2a SYN 10.10.1.10:52000 → 10.10.1.20:80",
    328,
    WARN,
    "warn",
    sub="src 보존 (같은 /24)",
)
d.act("내부 서버 (같은 /24)", 328, 380)
d.msg(
    "내부 서버 (같은 /24)",
    "내부 클라이언트",
    "3a SYN-ACK src=10.10.1.20:80",
    376,
    BAD,
    "bad",
    dash="4 3",
    lx=312,
    sub="NAT 우회 · 직행",
)
d.msg(
    "내부 클라이언트",
    "내부 서버 (같은 /24)",
    "4a RST (203.0.113.10:8080 불일치)",
    428,
    BAD,
    "bad",
    lx=312,
)

# Region 2: DNAT + Hairpin SNAT (forced symmetric return via NAT)
d.t(160, 480, "[B: DNAT + 헤어핀 SNAT (왕복 경유)]", 13, OK, KR, "start", 600)
d.pill("NAT 게이트웨이", "DNAT + SNAT (src→10.10.1.1)", 512, ACC, focal=True)
d.act("NAT 게이트웨이", 532, 664)
d.msg(
    "NAT 게이트웨이",
    "내부 서버 (같은 /24)",
    "2b SYN 10.10.1.1:41000 → 10.10.1.20:80",
    556,
    OK,
    "ok",
    sub="실IP 소실",
)
d.act("내부 서버 (같은 /24)", 556, 616)
d.msg(
    "내부 서버 (같은 /24)",
    "NAT 게이트웨이",
    "3b SYN-ACK 10.10.1.20:80 → 10.10.1.1:41000",
    608,
    OK,
    "ok",
    dash="4 3",
)
d.msg(
    "NAT 게이트웨이",
    "내부 클라이언트",
    "4b SYN-ACK src=203.0.113.10:8080",
    656,
    OK,
    "ok",
    dash="4 3",
    sub="역변환 · ESTABLISHED",
)

d.legend(
    724,
    [
        ("초기 요청", INFO),
        ("DNAT 소스 보존", WARN),
        ("NAT 우회 · RST", BAD),
        ("헤어핀 SNAT (초점)", ACC),
        ("왕복 역변환 성공", OK),
    ],
)

d.save("06-01.nat-hairpin.svg")
