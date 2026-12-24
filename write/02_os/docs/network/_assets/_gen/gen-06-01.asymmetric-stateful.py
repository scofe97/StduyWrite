# 사실 출처: Linux net/netfilter/nf_conntrack_proto_tcp.c (sNO+SYNACK->sIV, sNO+ACK->sES, tcp_loose=1), RFC 9293 (RST on unexpected SYN-ACK)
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


W, H = 960, 796
d = SeqFlow(
    W,
    H,
    "ASYMMETRIC PATH MIDDLEBOX SEQUENCE",
    "비대칭 경로에서 중간 장비 유형별 세 가지 운명",
    "클라이언트 10.10.1.10:51000에서 서버 10.10.2.20:80으로 SYN이 직행하고 응답 SYN-ACK만 중간 장비 198.51.100.1을 경유할 때, 무상태 L3 라우터는 소스를 보존해 정상 수립되는 반면, stateless NAT는 소스를 198.51.100.1:80으로 변조해 클라이언트 RST와 타임아웃을 유발하고, stateful conntrack은 SYN-ACK를 INVALID로 판정해 DROP 시 차단하거나 tcp_loose=1 미차단 시 connect 이후 데이터 패킷에서 변조해 연결이 끊어지는 대비를 보인다.",
    "SYN 직행 · SYN-ACK만 중간 장비 경유 — 무상태 라우터는 정상, NAT·conntrack 은 주소 변조 또는 INVALID 로 실패",
)

CENTERS = (144, 480, 816)
d.lanes(
    [
        ("클라이언트", "10.10.1.10:51000"),
        ("중간 장비 (리턴만 경유)", "198.51.100.1"),
        ("서버", "10.10.2.20:80"),
    ],
    CENTERS,
    y0=96,
    lane_w=236,
)
d.rails(724)

# Shared start: SYN bypasses middlebox, SYN-ACK enters middlebox
d.t(156, 172, "시작: TCP 연결 요청", 13, INFO, KR, "start", 600)
d.msg(
    "클라이언트",
    "서버",
    "1 SYN 10.10.1.10:51000 → 10.10.2.20:80",
    204,
    INFO,
    "info",
    lx=312,
    sub="포워드 직행",
)
d.act("서버", 204, 256)
d.msg(
    "서버",
    "중간 장비 (리턴만 경유)",
    "2 SYN-ACK src=10.10.2.20:80",
    252,
    INFO,
    "info",
    dash="4 3",
    sub="리턴만 경유",
)

# ALT combined fragment: 2 regions (Stateless Router vs NAT/Stateful Middlebox)
FX, FY, FW, FH = 40, 284, 880, 428
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

DIV_Y = 408
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# Region 1: Stateless L3 Router (Normal)
d.t(160, 308, "[A: 무상태 L3 라우터 (헤더 보존)]", 13, OK, KR, "start", 600)
d.act("중간 장비 (리턴만 경유)", 324, 356)
d.msg(
    "중간 장비 (리턴만 경유)",
    "클라이언트",
    "3a SYN-ACK src=10.10.2.20:80",
    344,
    OK,
    "ok",
    dash="4 3",
)
d.msg(
    "클라이언트",
    "서버",
    "4a ACK → ESTABLISHED",
    384,
    OK,
    "ok",
    lx=312,
)

# Region 2: Rewrite / Stateful Middlebox (stateless NAT & stateful conntrack)
d.t(160, 432, "[B: NAT · 상태 장비 (SYN 미관측)]", 13, BAD, KR, "start", 600)

# Sub-case B1: stateless NAT (focal = ACC)
d.pill("중간 장비 (리턴만 경유)", "stateless NAT 변조", 464, ACC, focal=True)
d.act("중간 장비 (리턴만 경유)", 484, 556)
d.msg(
    "중간 장비 (리턴만 경유)",
    "클라이언트",
    "3b SYN-ACK src=198.51.100.1:80",
    508,
    ACC,
    "acc",
    dash="4 3",
)
d.msg(
    "클라이언트",
    "중간 장비 (리턴만 경유)",
    "4b RST (미지 소켓)",
    548,
    BAD,
    "bad",
    sub="SYN 재전송 · 타임아웃",
)

# Sub-case B2: stateful conntrack (INVALID DROP vs tcp_loose=1 pickup)
d.pill("중간 장비 (리턴만 경유)", "conntrack: INVALID", 592, WARN)
d.act("중간 장비 (리턴만 경유)", 612, 692)
d.msg(
    "중간 장비 (리턴만 경유)",
    "클라이언트",
    "3c DROP 미적용: SYN-ACK 통과",
    628,
    WARN,
    "warn",
    dash="4 3",
    sub="DROP 시 타임아웃",
)
d.msg(
    "중간 장비 (리턴만 경유)",
    "클라이언트",
    "4c tcp_loose=1: DATA src=198.51.100.1:80",
    680,
    BAD,
    "bad",
    dash="4 3",
    sub="connect OK · 데이터 사망",
)

d.legend(
    740,
    [
        ("공통 요청", INFO),
        ("무상태 정상", OK),
        ("주소 변조 (초점)", ACC),
        ("INVALID · 부분 픽업", WARN),
        ("RST · 데이터 사망", BAD),
    ],
)

d.save("06-01.asymmetric-stateful.svg")
