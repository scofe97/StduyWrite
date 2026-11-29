# 01-01 §5 데이터 플레인과 컨트롤 플레인.
# 본문: istiod 가 프록시에 설정을 내려보내고, 운영자는 컨트롤 플레인이 노출한 API 로 조작한다(운영자는 평면 밖).
#       요청은 프록시를 지나고, 메트릭과 span 은 프록시에서 수집 백엔드로 간다. 서비스 이름은 책 Figure 1.9 의 것.
# 타입 스펙: type-architecture — 존 2(컨트롤·데이터), 밖의 운영자와 수집 백엔드. 초점 1(설정 경로).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, INFO, MUTED, SOFT, INK, PAPER, KR, MONO

d = D(1000, 580, "ISTIO IN ACTION · 01-01 §5", "설정의 길과 요청의 길",
      "운영자는 컨트롤 플레인의 API 로 의도를 넣는다. istiod 가 각 프록시를 설정한다. 서비스 요청은 프록시끼리 오가고 "
      "메트릭과 span 은 프록시에서 수집 백엔드로 간다.",
      "설정은 컨트롤 플레인에서 내려오고, 요청은 프록시를 지납니다")

def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    d.o.append(f'<rect x="{x + 12}" y="{y - 7}" width="{len(label) * 6 + 12}" height="14" fill="{PAPER}"/>')
    d.t(x + 18, y + 3, label, 8, SOFT, MONO, "start", 600)

def node(x, y, w, h, name, sub=None):
    d.box(x, y, w, h)
    if sub:
        d.t(x + w / 2, y + h / 2 - 4, name, 14, INK, KR, "middle", 600)
        d.t(x + w / 2, y + h / 2 + 18, sub, 13, MUTED)
    else:
        d.t(x + w / 2, y + h / 2 + 5, name, 14, INK, KR, "middle", 600)

node(32, 116, 176, 72, "운영자", "메시 밖")
zone(288, 104, 424, 96, "CONTROL PLANE")
node(360, 120, 280, 64, "istiod", "운영자 API·프록시 설정")
d.arrow([(208, 152), (360, 152)], INFO, "info", 1.4)
d.t(248, 140, "의도", 13, INFO)

zone(32, 272, 936, 160, "DATA PLANE")
def pod(x, name, label_x):
    d.o.append(f'<rect x="{x}" y="300" width="320" height="112" rx="8" fill="none" stroke="{INK}22" stroke-width="1"/>')
    d.t(label_x, 400, name, 13, INK, KR, "middle", 600)
pod(80, "Shopping Cart", 164); pod(600, "Tax", 836)
node(96, 312, 136, 64, "앱")
node(248, 312, 136, 64, "Envoy")
node(616, 312, 136, 64, "Envoy")
node(768, 312, 136, 64, "앱")

d.path("M 500 184 L 500 240", ACC, 1.5)
d.path("M 316 240 L 684 240", ACC, 1.5)
d.path("M 316 240 L 316 310", ACC, 1.5, m="acc")
d.path("M 684 240 L 684 310", ACC, 1.5, m="acc")
d.t(512, 228, "프록시 설정", 13, ACC, KR, "start", 600)

d.arrow([(384, 344), (616, 344)], MUTED, "ar", 1.8)
d.t(500, 332, "서비스 요청", 13, MUTED)

node(384, 480, 232, 56, "수집 백엔드", "메트릭·트레이스")
d.path("M 280 376 L 280 508 L 382 508", OK, 1.4, m="ok", dash="5 4")
d.path("M 720 376 L 720 508 L 618 508", OK, 1.4, m="ok", dash="5 4")
d.t(272, 468, "메트릭·span", 13, OK, KR, "end")
d.save("01-01.two-planes.svg")
