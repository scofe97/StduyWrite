# 04-01 §4 HTTPS 리다이렉트 — 평문 80 요청이 301을 받아 443으로 재요청하는 2회 왕복.
# 본문 요구(04-01 「HTTPS 리다이렉트」): 80 포트에 httpsRedirect: true 를 두면 평문 HTTP 요청에
#           301 Moved Permanently 와 Location: https://... 를 돌려줘 클라이언트가 443 으로 재요청한다.
#           단, 301 을 받기 전 첫 HTTP 요청은 평문으로 도착한다.
# 값 근거: 04-01 §4 및 ch4/coolstore-gw-tls-redirect.yaml (:80 HTTP httpsRedirect: true, :443 HTTPS SIMPLE, webapp).
# 타입 스펙: type-sequence — 세 참여자(클라이언트 · 인그레스 게이트웨이 · webapp) 사이의 2회 왕복 시간순 메시지.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, OK, WARN, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 920, 668


def text_w(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


class KSeq13(Seq):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(s, names, y0=100, lane_w=228):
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


d = KSeq13(
    W, H, "SEQUENCE · 04-01 §4",
    "HTTPS 리다이렉트 — 평문 80에서 443으로 2회 왕복",
    "클라이언트가 80 포트로 평문 HTTP 요청을 보내면 게이트웨이가 301 Moved Permanently와 https Location 헤더를 돌려준다. "
    "클라이언트는 443 포트로 TLS 재요청을 보내고, 게이트웨이가 SIMPLE로 종료한 뒤 Auto mTLS로 webapp에 전달한다.",
    lead="첫 요청은 80 포트로 평문 도착, 301 응답 뒤 443 포트에서 암호화 통신 시작",
)

LX = d.lanes(
    [
        ("클라이언트", "curl · 브라우저"),
        ("인그레스 게이트웨이", ":80 HTTP · :443 HTTPS"),
        ("webapp", "istioinaction 네임스페이스"),
    ],
    y0=100,
    lane_w=228,
)
XC, XG, XW = LX["클라이언트"], LX["인그레스 게이트웨이"], LX["webapp"]
d.rails(600)


def call(a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
    x1, x2 = LX[a], LX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 10 * s} {y} L {x2 - 12 * s} {y}", c, 1.5, m=mk, dash=dash)
    fam = KR if any("가" <= ch <= "힣" for ch in label) else MONO
    d.t((x1 + x2) / 2, y - 8, label, 13, c, fam, "middle", 600 if c in (ACC, OK, WARN) else 400)
    if sub:
        sfam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
        d.t((x1 + x2) / 2, y + 18, sub, 13 if sfam == KR else 12, MUTED, sfam)


def state(x, txt, y, c, w):
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 13}" width="{w}" height="26" rx="5" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
    d.t(x, y + 5, txt, 13, c, KR if any("가" <= ch <= "힣" for ch in txt) else MONO, "middle", 600)


# 1차 왕복: 80 평문 -> 301 (레인 사이에 배치해 생명선과 겹침 제거)
d.t(XC + 16, 174, "1차 왕복 · 평문 :80", 13, WARN, KR, "start", 600)
call("클라이언트", "인그레스 게이트웨이", "1. GET http://.../api/catalog", 206, WARN, "warn", sub="첫 요청은 평문으로 도착")
state(XG, ":80 httpsRedirect: true", 252, ACC, 212)
call("인그레스 게이트웨이", "클라이언트", "2. 301 Moved Permanently", 300, ACC, "acc", "4 3", sub="Location: https://webapp...")

# 왕복 구분선
d.line(36, 340, W - 36, 340, RULE, 1.0, "4 3")

# 2차 왕복: 443 TLS -> webapp
d.t(XC + 16, 366, "2차 왕복 · 암호화 :443", 13, OK, KR, "start", 600)
call("클라이언트", "인그레스 게이트웨이", "3. GET https://.../api/catalog", 398, OK, "ok", sub="SNI + TLS 핸드셰이크")
state(XG, ":443 SIMPLE · TLS 종료", 442, OK, 204)
call("인그레스 게이트웨이", "webapp", "4. Auto mTLS 전달", 484, OK, "ok", sub="양쪽 프록시 간 암호화")
call("webapp", "인그레스 게이트웨이", "5. 200 OK", 538, MUTED, "ar", "4 3")
call("인그레스 게이트웨이", "클라이언트", "6. 200 OK · HTTPS 응답", 580, OK, "ok", "4 3")

d.legend(H - 44, [
    ("평문 80 첫 요청", WARN),
    ("301 리다이렉트(핵심)", ACC),
    ("443 TLS · Auto mTLS", OK),
])
d.save("04-01.https-redirect-sequence.svg")
print("ok 04-01 https-redirect-sequence")
