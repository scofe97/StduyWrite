# 02-01 §6 다크 런치 요청 한 건이 지나는 실제 길 — Pod 와 프록시(Envoy)를 갈라 그린다.
# 값 출처: book-source-code 088fbcc ch2/ingress-gateway.yaml(Gateway·webapp VirtualService),
#       services/webapp/controllers/utils.go(ExtractHeaders: x- 헤더 복사), clients/catalog.go(SetHeaders),
#       노트 §6 매니페스트(catalog VirtualService·DestinationRule, subset version-v1/version-v2).
# 타입 스펙: type-architecture — 경계(Pod)·컴포넌트(Envoy·앱)·요청 경로. 화살표가 요청 하나의 순서를 나른다.
#           istiod 는 뺐다 — 설정이 Envoy 에 들어가는 길은 §3 핵심 질문으로 따로 다룬다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, INFO, PAPER, PAPER2, RULE, KR, MONO

def zone(x, y, w, h, label):
    # 영역 이름은 12px muted — 8px soft 는 eyebrow 전용(diagram-draw 「타이포그래피」). 이 폴더 dd.py 에는 D.zone 이 없다.
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" '
               f'stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    tw = len(label) * 7.44 + 16
    d.o.append(f'<rect x="{x + 12}" y="{y - 9}" width="{tw}" height="18" fill="{PAPER}"/>')
    d.t(x + 20, y + 4.2, label, 12, MUTED, MONO, "start", 600)

W, H = 1000, 590
d = D(W, H, "ISTIO IN ACTION · 02-01 §6",
      "다크 런치 요청 한 건이 지나는 길",
      "curl 이 보낸 x-dark-launch: v2 요청이 인그레스 게이트웨이 Envoy, webapp Pod 의 사이드카와 앱, "
      "catalog-v2 Pod 의 사이드카와 앱을 차례로 지난다. Gateway 와 webapp VirtualService 는 게이트웨이 Envoy 에, "
      "catalog VirtualService 와 DestinationRule 은 호출하는 쪽인 webapp 사이드카에 실린다. 헤더를 다음 요청으로 옮기는 것은 webapp 앱이다.",
      "규칙은 요청을 내보내는 쪽 Envoy 에 실리고, 헤더를 잇는 일은 앱이 합니다")

def comp(x, y, w, h, tag, name, lines, focal=False):
    if focal:
        d.tone(x, y, w, h, ACC, 6, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
    d.o.append(f'<rect x="{x + 12}" y="{y + 12}" width="{len(tag) * 7 + 14}" height="16" rx="2" fill="{INK}14"/>')
    d.t(x + 19, y + 24, tag, 10, INK, MONO, "start", 600)
    d.t(x + 12, y + 50, name, 13, ACC if focal else INK, MONO if name.isascii() else KR, "start", 600)
    yy = y + 72
    for txt, mono in lines:
        d.t(x + 12, yy, txt, 12, MUTED, MONO if mono else KR, "start")
        yy += 19

# 클러스터 밖 호출자
comp(16, 224, 118, 104, "CLIENT", "curl", [("x-dark-launch", True), (": v2", True)])

# 인그레스 게이트웨이 Pod — 앱 없이 Envoy 만
zone(158, 178, 196, 196, "ingressgateway Pod")
comp(172, 206, 168, 154, "ENVOY", "istio-proxy",
     [("Gateway", True), ("80/HTTP 문을 엶", False), ("VS webapp", True), ("→ host webapp", True)])

# webapp Pod — 사이드카 Envoy + 앱
zone(378, 150, 266, 368, "webapp Pod")
comp(394, 178, 234, 150, "ENVOY", "istio-proxy (사이드카)",
     [("VS catalog → subset 선택", False), ("DR catalog → 라벨 묶음", False), ("들어온 요청은 앱으로", False)])
comp(394, 400, 234, 102, "APP", "webapp 컨테이너",
     [("x- 헤더를 새 요청에 복사", False), ("→ catalog 호출", False)], focal=True)

# catalog Pod 둘 — 각자 사이드카 + 앱
zone(668, 150, 316, 168, "catalog-v2 Pod · version: v2")
comp(682, 178, 134, 124, "ENVOY", "istio-proxy", [("받아서 앱으로", False)])
comp(832, 178, 138, 124, "APP", "catalog v2", [("imageUrl 포함", True)])
zone(668, 350, 316, 168, "catalog Pod · version: v1")
comp(682, 378, 134, 124, "ENVOY", "istio-proxy", [("받아서 앱으로", False)])
comp(832, 378, 138, 124, "APP", "catalog v1", [("imageUrl 없음", True)])

# 요청 경로 — 헤더가 실린 길은 info
d.arrow([(134, 276), (170, 276)], INFO, "info", 1.5)
d.arrow([(340, 276), (392, 276)], INFO, "info", 1.5)
d.arrow([(430, 328), (430, 398)], INFO, "info", 1.5)
d.t(440, 356, "① 받은 요청", 12, INFO, KR, "start", 600)
d.arrow([(590, 400), (590, 330)], INFO, "info", 1.5)
d.t(582, 380, "② 새 요청", 12, INFO, KR, "end", 600)
# 사이드카가 고른 갈래
d.arrow([(628, 240), (680, 240)], INFO, "info", 1.5)
d.path("M 628 300 L 656 300 L 656 440 L 680 440", MUTED, 1.2, m="ar", dash="5 4")
d.arrow([(816, 240), (830, 240)], INFO, "info", 1.5)
d.arrow([(816, 440), (830, 440)], MUTED, "ar", 1.2)

d.legend(540, [("x-dark-launch: v2 가 실린 길", INFO), ("헤더 없는 요청의 길", MUTED), ("헤더를 잇는 앱 몫", ACC)])
d.save("02-01.dark-launch-path.svg")
