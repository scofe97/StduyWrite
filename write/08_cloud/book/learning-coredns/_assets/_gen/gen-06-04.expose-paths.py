# 06-04 §6 「클러스터 밖에서 닿게 하기」 — 외부 IP 를 이름으로 알리는 두 길과 원서 사이드바의 권고.
# 원서 근거: 원서 6장 p.42-43 (external DNS p.42-43, k8s_external p.43-44, 사이드바 "Running a CoreDNS Instance for External Names" p.43).
# 본문 근거: 이 노트 §6 — external DNS 는 외부 DNS 서버를 API 로 고치는 컨트롤러, k8s_external 은 CoreDNS 가
#            <service>.<namespace>.<zone> 으로 직접 답하고 SOA·NS 로 위임받는다. 사이드바: 외부 이름 전용 CoreDNS 를 따로.
# 예시 값: 203.0.113.10(문서용 주소)·web·default 는 설명용, services.example.com 은 원서 예제 존.
# 타입 스펙: type-architecture — 구성요소와 이름이 흐르는 경로 둘, 그리고 권고 배치가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 880, 520
d = D(W, H, "LEARNING COREDNS · 06-04 §6",
      "외부 IP 를 이름으로 알리는 두 길",
      "LoadBalancer 서비스가 외부 IP 를 받은 뒤 그 이름을 바깥에 알리는 길은 둘이다. external DNS 는 바깥 DNS 서버에 레코드를 써 넣고, "
      "k8s_external 은 CoreDNS 가 위임받은 존에서 직접 답한다.",
      "주황 상자가 저자들의 권고입니다")


def node(x, y, w, h, title, sub, focal=False, mono_sub=False):
    if focal:
        d.tone(x, y, w, h, ACC, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + 12, y + 28, title, 13, ACC if focal else INK, KR, "start", 600)
    d.t(x + 12, y + 50, sub, 12, MUTED, MONO if mono_sub else KR, "start")


def arrow(x1, y, x2, label, sub=None, mono_top=False):
    d.path(f"M {x1 + 2} {y} L {x2 - 3} {y}", MUTED, 1.3, m="ar")
    mx = (x1 + x2) / 2
    if label:
        d.t(mx, y - 9, label, 12 if not mono_top else 11, INK if mono_top else MUTED, MONO if mono_top else KR)
    if sub:
        d.t(mx, y + 18, sub, 11, MUTED, MONO)


# 상단: external-dns
d.t(20, 118, "external-dns", 12, SOFT, MONO, "start", 600)
node(20, 128, 140, 68, "Service web", "LB 203.0.113.10")
node(224, 128, 184, 68, "external-dns 컨트롤러", "Service · Ingress 감시")
node(480, 128, 176, 68, "바깥 DNS 서버", "Route 53 · CoreDNS")
node(724, 128, 136, 68, "바깥 클라이언트", "바깥 서버에 질의")
arrow(160, 162, 224, "감시")
arrow(408, 162, 480, "API 기록")
arrow(656, 162, 724, "A 응답")

# 하단: k8s_external (끝 상자 대칭 + 응답 레코드는 화살표 라벨로)
d.t(20, 238, "k8s_external", 12, SOFT, MONO, "start", 600)
node(20, 248, 140, 68, "Service web", "LB 203.0.113.10")
node(224, 248, 260, 68, "CoreDNS · k8s_external", "services.example.com 존")
node(724, 248, 136, 68, "바깥 클라이언트", "CoreDNS 에 질의")
arrow(160, 282, 224, "읽음")
arrow(484, 282, 724, "web.default.services.example.com", "A 203.0.113.10 · SOA · NS", mono_top=True)

node(20, 352, 840, 68, "외부 이름 전용 CoreDNS 별도 배포",
     "바깥 서비스 거부 공격 · 클러스터 DNS 다운 시 서비스 상당수 동반 중단", focal=True)

d.t(20, 448, "k8s_external · kubernetes 플러그인과 함께일 때만 동작 · 상위 존의 NS 위임 필요", 13, MUTED, KR, "start")

d.legend(464, [("저자들의 권고", ACC)])
d.save("06-04.expose-paths.svg")
