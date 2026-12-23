# 05-01 §4 미러된 요청은 응답을 버린다.
# 본문 근거: 05-01 §4 ("webapp 의 Istio 프록시가 실요청을 v1 로 보내고 그 응답을 돌려주는 동시에, 복제본을 v2 로 보내고 v2 의 응답은 무시").
# 값 근거: ch05 §5.4 — v1 수신 Host: catalog.istioinaction:80, v2 수신 Host: catalog.istioinaction-shadow:80.
# 타입 스펙: type-architecture — 구성요소(webapp · 사이드카 · catalog v1 · catalog v2)와 연결. 존 하나(catalog 서비스), 초점 1(미러 경로).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += round(w) + 48


W, H = 960, 488
d = D13(
    W, H, "ISTIO IN ACTION · 05-01 §4",
    "미러된 요청은 응답을 버린다",
    "webapp 의 사이드카가 실요청을 catalog v1 로 보내고 응답을 돌려준다. 같은 요청의 복제본을 catalog v2 로 fire-and-forget 으로 보내며 v2 의 응답은 프록시가 폐기한다. v2 가 수신하는 Host 헤더에는 -shadow 가 붙는다(DNS 이름 아님).",
    "v2 응답은 프록시가 버리고, 쓰기 부작용은 앱이 -shadow 헤더로 막는다",
)


def node(x, y, w, h, title, subs, focal=False):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 26, title, 14, ACC if focal else INK, KR, "middle", 600)
    for i, (txt, fam, sz) in enumerate(subs):
        d.t(x + w / 2, y + 50 + i * 22, txt, sz, MUTED, fam)


# 존 — catalog 서비스(두 subset). 제목을 존 안쪽 상단에 배치해 테두리 겹침 방지
d.o.append(f'<rect x="608" y="100" width="328" height="304" rx="8" fill="rgba(245,245,245,0.02)" stroke="rgba(245,245,245,0.12)" stroke-width="0.9"/>')
d.t(624, 124, "catalog · DestinationRule subset", 13, MUTED, KR, "start", 600)

WA = (24, 192, 148, 84)     # webapp (y=192..276)
SC = (224, 164, 224, 136)   # webapp 사이드카 (y=164..300)
V1 = (628, 144, 292, 88)    # catalog v1 (y=144..232)
V2 = (628, 292, 292, 88)    # catalog v2 (y=292..380)

# 화살표 (모든 끝점이 상자 변에 정확히 접촉)
d.path("M 172 220 H 222", MUTED, 1.3, m="ar")                       # webapp → 사이드카
d.path("M 224 252 H 174", MUTED, 1.3, m="ar", dash="4 3")           # 사이드카 → webapp 응답
d.t(198, 272, "응답", 13, MUTED, KR)

d.path("M 448 180 H 626", MUTED, 1.3, m="ar")                       # 실요청 → v1 (y=180 in SC & V1)
d.t(536, 168, "실요청 100%", 13, MUTED, KR)

d.path("M 628 212 H 450", MUTED, 1.3, m="ar", dash="4 3")           # v1 응답 ← (y=212 in V1 144..232 & SC 164..300)
d.t(536, 232, "v1 응답", 13, MUTED, KR)

# 복제본 → v2 (y=268 in SC -> y=324 in V2)
d.path("M 448 268 H 528 Q 536 268 536 276 V 316 Q 536 324 544 324 H 626", ACC, 1.5, m="acc")
d.t(524, 322, "복제본 · fire-and-forget", 13, ACC, KR, "end")

# v2 응답 프록시 × 폐기 (V2 좌변 y=356 -> x=552 에서 × 차단)
d.path("M 628 356 H 556", SOFT, 1.2, dash="3 4")
d.line(542, 348, 554, 364, MUTED, 1.6)
d.line(542, 364, 554, 348, MUTED, 1.6)
d.t(534, 361, "프록시 × (응답 무시)", 13, MUTED, KR, "end")

node(*WA, "webapp", [("요청을 보낸 앱", KR, 13)])
node(*SC, "Istio 프록시", [
    ("webapp 사이드카", KR, 13),
    ("VirtualService", MONO, 12),
    ("mirror: version-v2", MONO, 12),
])
node(*V1, "catalog v1", [
    ("수신 Host 헤더", KR, 13),
    ("catalog.istioinaction:80", MONO, 11),
])
node(*V2, "catalog v2", [
    ("수신 Host 헤더 (DNS 아님)", KR, 13),
    ("catalog.istioinaction-shadow:80", MONO, 11),
], focal=True)

LGY = 428
d.legend(LGY, [("미러 경로 — 응답은 프록시가 버림", ACC), ("실요청과 응답", MUTED)])
assert LGY + 24 + 16 <= H, (LGY, H)
d.save(os.path.join(ASSETS, "05-01.mirroring.svg"))
