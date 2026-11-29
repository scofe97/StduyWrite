# 01-01 §5 책 Figure 1.9 의 요청 흐름 — 인그레스 → Shopping Cart → Tax v1 / v1.1, istiod 설정, 텔레메트리 송출.
# 번호는 본문의 번호 목록 1~5 와 같다.
# 타입 스펙: type-architecture — 요청 경로(가로)와 설정(위)·텔레메트리(아래). 초점 1(v1.1 로 가는 일부 요청).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, INFO, MUTED, SOFT, INK, PAPER, KR, MONO

d = D(1000, 540, "ISTIO IN ACTION · 01-01 §5", "인그레스에서 Tax 두 버전까지",
      "메시 밖 클라이언트의 요청이 인그레스 게이트웨이로 들어와 Shopping Cart 를 지나 Tax 로 간다. 일부 요청은 Tax v1.1 로 간다. "
      "istiod 는 프록시를 설정하고 메트릭과 span 은 수집 백엔드로 간다.",
      "번호는 본문의 다섯 단계와 같습니다")

def num(x, y, n):
    d.o.append(f'<rect x="{x - 10}" y="{y - 10}" width="20" height="20" rx="4" fill="{PAPER}" stroke="{INK}66" stroke-width="1"/>')
    d.t(x, y + 4, str(n), 13, INK, MONO)

def node(x, y, w, h, name, sub, c=None):
    if c: d.tone(x, y, w, h, c)
    else: d.box(x, y, w, h)
    d.t(x + w / 2, y + h / 2 - 4, name, 14, INK, KR, "middle", 600)
    d.t(x + w / 2, y + h / 2 + 17, sub, 13, c if c else MUTED)

node(392, 96, 240, 56, "istiod", "컨트롤 플레인")
node(24, 240, 112, 64, "클라이언트", "메시 밖")
node(216, 240, 152, 64, "인그레스", "Istio 게이트웨이")
node(456, 240, 176, 64, "Shopping Cart", "프록시 + 앱")
node(760, 200, 176, 60, "Tax v1", "나머지 요청")
node(760, 300, 176, 60, "Tax v1.1", "일부 요청", ACC)

d.arrow([(136, 272), (216, 272)], MUTED, "ar", 1.8); num(176, 252, 1)
d.arrow([(368, 272), (456, 272)], MUTED, "ar", 1.8); num(412, 252, 2)
d.path("M 632 272 L 696 272", MUTED, 1.8)
d.arrow([(696, 272), (696, 230), (760, 230)], MUTED, "ar", 1.8)
d.arrow([(696, 272), (696, 330), (760, 330)], ACC, "acc", 1.8)
num(664, 252, 3)

# 설정
d.path("M 512 152 L 512 188", INFO, 1.4)
d.path("M 292 188 L 544 188", INFO, 1.4)
d.path("M 292 188 L 292 238", INFO, 1.4, m="info")
d.path("M 544 188 L 544 238", INFO, 1.4, m="info")
d.path("M 632 124 L 976 124 L 976 330 L 938 330", INFO, 1.4, m="info")
d.path("M 976 230 L 938 230", INFO, 1.4, m="info")
num(512, 170, 4)
d.t(660, 112, "프록시 설정", 13, INFO, KR, "start")

# 텔레메트리
node(392, 440, 240, 56, "수집 백엔드", "메트릭·트레이스 저장소")
d.path("M 292 304 L 292 468 L 390 468", OK, 1.4, m="ok", dash="5 4")
d.path("M 544 304 L 544 438", OK, 1.4, m="ok", dash="5 4")
d.path("M 848 360 L 848 468 L 634 468", OK, 1.4, m="ok", dash="5 4")
num(544, 380, 5)
d.t(560, 385, "메트릭·span", 13, OK, KR, "start")
d.save("01-01.request-routing.svg")
