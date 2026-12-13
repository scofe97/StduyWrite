# 09-01 §1 istiod 가 발급한 문서로 워크로드가 서로를 알아본다.
# 본문(저자 9.1.5): SPIFFE 신원은 spiffe://trust-domain/path 형식의 URI 이고, path 를 무엇으로 채울지는
#       규격이 열어 두었다. Istio 는 워크로드가 띄워진 서비스 어카운트로 채운다. 그 URI 를 X.509 에 실은 것이 SVID.
# 저자가 openssl 로 확인한 값(SAN 의 URI)과 루트 인증서 경로를 그대로 라벨에 쓴다.
# 타입 스펙: type-architecture — 구성요소(istiod CA · webapp 사이드카 · catalog 사이드카)와 연결.
#           존 2(istio-system · istioinaction), 초점 1(상호 인증 경로).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, PAPER, PAPER2, RULE, KR, MONO

W, H = 1000, 560
d = D(W, H, "ISTIO IN ACTION · 09-01 §1",
      "신원이 네트워크 위치에서 문서로 옮겨간다",
      "컨트롤 플레인이 워크로드마다 SVID 를 발급하고, 사이드카끼리 그 문서로 서로를 확인한다. "
      "IP 는 어디에도 쓰이지 않는다. 색이 붙은 경로가 그 확인이 일어나는 자리다.",
      "path 를 무엇으로 채울지는 규격이 열어 두었고 Istio 는 서비스 어카운트를 넣습니다")

def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" '
               f'stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    d.t(x + 16, y + 22, label, 12, MUTED, MONO, "start", 600)

def node(x, y, w, h, name, sub, focal=False):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
    d.t(x + w / 2, y + 30, name, 13, ACC if focal else INK, KR, "middle", 600)
    d.t(x + w / 2, y + 50, sub, 11, MUTED, MONO)

zone(60, 116, 280, 136, "ISTIO-SYSTEM")
zone(412, 116, 528, 200, "ISTIOINACTION")

node(88, 156, 228, 68, "istiod", "certificate authority")
node(440, 156, 220, 68, "webapp", "sa/webapp")
node(692, 156, 220, 68, "catalog", "sa/catalog")

# 발급 경로 — 컨트롤 플레인에서 두 워크로드로 내려가는 버스
d.path("M 200 224 L 200 288 L 552 288 L 552 226", INFO, 1.2, m="ar")
d.path("M 552 288 L 804 288 L 804 226", INFO, 1.2, m="ar")
d.t(232, 268, "SVID 발급 · 순환", 12, INFO, KR, "start", 600)

# 상호 인증 — 두 사이드카 사이
d.path("M 660 190 L 688 190", ACC, 1.6, m="acc")
d.t(676, 172, "mTLS", 11, ACC, MONO, "middle", 600)

# SVID 의 내용물 — 존 밖으로 내려 둔다
d.box(412, 356, 528, 116, PAPER2, RULE, 1.0, 6)
d.t(432, 382, "catalog 의 X.509 안에 든 것", 12, ACC, KR, "start", 600)
d.t(432, 406, "X509v3 Subject Alternative Name: critical", 11, MUTED, MONO, "start")
d.t(432, 428, "URI:spiffe://cluster.local/ns/istioinaction/sa/catalog", 11, INK, MONO, "start")
# URI 는 trust-domain 과 path 둘로 갈린다. mono 11px 문자폭 6.6px.
#   "URI:spiffe://" 13자 -> 432+85.8=518, "cluster.local" 13자 -> 518~604 (중앙 561),
#   나머지 "/ns/istioinaction/sa/catalog" 28자 -> 604~789 (중앙 696).
d.t(561, 452, "trust-domain", 11, MUTED, MONO)
d.t(696, 452, "path", 11, ACC, MONO, "middle", 600)
d.line(868, 224, 868, 356, MUTED, 1.0, "3 5")

d.legend(504, [("워크로드끼리 서로를 확인하는 자리", ACC), ("컨트롤 플레인이 내려보내는 것", INFO)])
d.save("09-01.identity-issuing.svg")
