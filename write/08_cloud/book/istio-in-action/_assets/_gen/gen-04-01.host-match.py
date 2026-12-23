# 04-01 §2 Host 헤더에 따라 갈리는 두 응답 — 실패부터 보이는 실습.
# 본문 요구: Host: localhost 로 갔고, 게이트웨이도 VirtualService 도 그 호스트를 모르니 404.
#           -H "Host: webapp.istioinaction.io" 를 붙이면 200. 게이트웨이는 선언된 가상 호스트만 안다.
# 값 근거: 04-01 §2 및 ch04.txt 4.2.2 (GET /api/catalog, Host: localhost, 404 Not Found, outbound|8080||webapp, 저장소 port: 80, 200).
# 타입 스펙: type-sequence — 주체 셋(curl · 인그레스 게이트웨이 · webapp)의 시간순 메시지. alt 프레임 하나에 두 구간.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, WARN, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


def text_w(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


class KSeq13(Seq):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(s, names, y0=104, lane_w=228):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 20, nm, 14, INK, KR, "middle", 600)
            fam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
            s.t(x, y0 + 40, sub, 13, MUTED, fam)
        s.lane_top = y0 + 48
        return s.LX

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 40


W, H = 920, 684
d = KSeq13(
    W, H, "SEQUENCE · 04-01 §2",
    "Host 헤더에 따라 갈리는 두 응답",
    "같은 경로를 두 번 부른다. Host: localhost는 선언된 가상 호스트가 아니라 404로 끝나고, "
    "Host: webapp.istioinaction.io는 VirtualService가 만든 라우트를 타고 webapp 까지 가서 200 을 받는다.",
    lead="게이트웨이는 Gateway·VirtualService에 선언된 가상 호스트만 인식",
)

LX = d.lanes(
    [
        ("curl", "클러스터 밖"),
        ("인그레스 게이트웨이", "Envoy · 8080"),
        ("webapp", "istioinaction 네임스페이스"),
    ],
    y0=100,
    lane_w=228,
)
XC, XG, XW = LX["curl"], LX["인그레스 게이트웨이"], LX["webapp"]
d.rails(612)


def call(a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
    x1, x2 = LX[a], LX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 10 * s} {y} L {x2 - 12 * s} {y}", c, 1.5, m=mk, dash=dash)
    fam = KR if any("가" <= ch <= "힣" for ch in label) else MONO
    d.t((x1 + x2) / 2, y - 8, label, 13, c, fam, "middle", 600 if c == ACC else 400)
    if sub:
        sfam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
        d.t((x1 + x2) / 2, y + 18, sub, 13 if sfam == KR else 12, MUTED, sfam)


def state(x, txt, y, c, w):
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 13}" width="{w}" height="26" rx="5" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
    d.t(x, y + 5, txt, 13, c, KR)


FX, FY, FH = XC - 76, 172, 424
FW = (XW + 76) - FX
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="rgba(245,245,245,0.04)" stroke="rgba(245,245,245,0.22)" stroke-width="1"/>')
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" fill="{PAPER}" stroke="rgba(245,245,245,0.22)" stroke-width="1"/>')
d.t(FX + 22, FY + 13, "ALT", 10, MUTED, MONO)
d.t(XC + 20, FY + 36, "[Host: localhost]", 12, MUTED, MONO, "start")

call("curl", "인그레스 게이트웨이", "GET /api/catalog", 236)
state(XG, "선언된 가상 호스트가 아님", 274, WARN, 212)
call("인그레스 게이트웨이", "curl", "404 Not Found", 312, WARN, "warn", "4 3")

DIV = 344
d.line(FX + 8, DIV, FX + FW - 8, DIV, "rgba(245,245,245,0.20)", 1.0, "4 3")
d.t(XC + 20, DIV + 24, "[Host: webapp.istioinaction.io]", 12, MUTED, MONO, "start")

call("curl", "인그레스 게이트웨이", "GET /api/catalog", 408)
call("인그레스 게이트웨이", "webapp", "outbound|8080||webapp...", 452, ACC, "acc", sub="책 :8080 · 저장소 기준 :80")
call("webapp", "인그레스 게이트웨이", "200", 512, MUTED, "ar", "4 3")
call("인그레스 게이트웨이", "curl", "200 + 상품 목록 JSON", 560, ACC, "acc", "4 3")

d.legend(H - 44, [("선언되지 않은 호스트", WARN), ("VirtualService가 낸 길", ACC)])
d.save("04-01.host-match.svg")
print("ok 04-01 host-match")
