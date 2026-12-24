# 06-03 §1 — CoreDNS 파드 하나가 뜨려면 자원 네 범주가 한 파드로 모여야 한다.
# 본문 근거: 이 노트 §1 의 네 범주(API 접근 권한·ConfigMap·Service·Deployment)와 §2~§4 의 이름.
# 원서 근거: 6장 "Kubernetes" p.23("Cluster DNS Deployment Resources", 네 범주 단락), p.24(ServiceAccount, ClusterRole),
#            p.26(Service), p.27(Deployment). ConfigMap 은 p.18 "Default Configuration" 에서 다룬다.
# 매니페스트 근거: kubeadm manifests.go 의 ServiceAccount coredns·ClusterRole system:coredns·Service kube-dns
#            (ports dns 53/UDP · dns-tcp 53/TCP · metrics 9153/TCP)·Deployment coredns.
# 타입 스펙: type-architecture — 구성요소 다섯과 그 사이의 참조 관계가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 880, 540
d = D(W, H, "LEARNING COREDNS · 06-03 §1",
      "네 범주가 한 파드로 모인다",
      "권한 묶음은 파드가 API 서버를 읽게 하고, ConfigMap 은 Corefile 을 마운트하고, Deployment 는 파드를 띄우고, "
      "Service 는 질의를 파드로 전달한다. Corefile 은 이 넷 가운데 하나일 뿐이다.",
      "주황 상자가 네 범주가 모이는 자리입니다")


def card(x, y, w, h, title, lines):
    d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + 16, y + 26, title, 14, INK, KR, "start", 600)
    for j, (txt, fam) in enumerate(lines):
        d.t(x + 16, y + 50 + j * 20, txt, 12, MUTED, fam, "start")


d.box(340, 100, 200, 52, PAPER2, RULE, 1.0, 8)
d.t(440, 132, "API 서버", 14, INK, KR, "middle", 600)

d.tone(332, 232, 216, 96, ACC, 8, "12", 1.4)
d.t(440, 272, "CoreDNS 파드", 15, ACC, KR, "middle", 600)
d.t(440, 300, "네 범주가 모이는 자리", 12, MUTED, KR)
d.path("M 440 230 L 440 156", MUTED, 1.4, m="ar")
d.t(452, 198, "list · watch", 12, MUTED, MONO, "start")

card(20, 100, 240, 104, "API 접근 권한", [("ServiceAccount coredns", MONO), ("ClusterRole system:coredns", MONO), ("ClusterRoleBinding", MONO)])
card(20, 356, 240, 80, "ConfigMap coredns", [("Corefile · 볼륨 마운트", KR)])
card(620, 100, 240, 104, "Deployment coredns", [("복제본 수 · 갱신 전략", KR), ("dnsPolicy · 자원 · 프로브", KR), ("serviceAccountName", MONO)])
card(620, 356, 240, 80, "Service kube-dns", [("53/UDP · 53/TCP · 9153", MONO)])

d.path("M 140 206 L 140 260 L 328 260", MUTED, 1.3, m="ar")
d.t(234, 248, "권한 부여", 12, MUTED, KR, "middle")

d.path("M 140 354 L 140 304 L 328 304", MUTED, 1.3, m="ar")
d.t(234, 328, "설정 마운트", 12, MUTED, KR, "middle")

d.path("M 740 206 L 740 260 L 552 260", MUTED, 1.3, m="ar")
d.t(646, 248, "파드 생성·관리", 12, MUTED, KR, "middle")

d.path("M 740 354 L 740 304 L 552 304", MUTED, 1.3, m="ar")
d.t(646, 328, "질의 전달", 12, MUTED, KR, "middle")

d.t(20, 472, "Corefile 은 넷 중 하나 · ConfigMap 은 앞 편 주제", 13, MUTED, KR, "start")

d.legend(492, [("넷이 모이는 파드", ACC)])
d.save("06-03.four-resources.svg")
