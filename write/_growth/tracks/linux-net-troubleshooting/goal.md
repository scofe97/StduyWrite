# 리눅스 네트워크 트러블슈팅

> 이직 역량 강화 중기 3순위 트랙(단, **우선 모듈 G1 ACL·패킷 드릴은 면접 전 언제든 1~2주 독립 투입 가능**)으로, [상위 방향](../../goal.md)(변하지 않는 근본)을 GCP `net-lab` 1VM(`pd-standard`, G1·G3~G5)과 `k8s-cluster` 3VM(`pd-standard`, G2)에 계단식으로 적용한다.

## 일정

- **예상 기간**: 42d (6주 — 우선 모듈 14d(2주) + 심화 모듈 28d(4주), 여유 시 확장)
- **모듈 편성**: 우선 모듈(G1~G2 · 면접 직결, G1 은 1~2주 독립 투입 가능) + 심화 모듈(G3~G5 · 호스트·라우팅·터널 전 구간)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/linux-net-troubleshooting/` 으로 이동



## 최종 목표

- 신규 서버 ACL 차단·L2/L3·동적 라우팅(OSPF/BGP)·VXLAN 을 고장난 랩과 `tcpdump`/`tshark` 캡처로 진단·복구한다.
- TCP/`conntrack`/NAT·MTU/PMTUD·DNS 도 같은 캡처와 랩으로 진단·복구한다.
- K8s(`Calico` `NetworkPolicy`·`kube-proxy`·CoreDNS·L7 캡처) 구간까지 같은 방식으로 진단·복구한다.
- 장애 증상을 들으면 계층별 첫 확인 명령으로 드롭 지점을 짚고 면접 꼬리질문에 3분 안에 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1 [우선]** | 1주차 (+7d) | - | GCP `net-lab` 1VM(`pd-standard`, `containerlab`·`docker`·`tshark`)을 띄워 `00-onramp` 뒤 신규 서버 ACL 진단(임시 리스너 `nc -lk`·`DROP` vs `RST`·`traceroute -T -p`·`mtr -T -P`·양단 `tcpdump`)을 3노드 토폴로지에서 실측한다. 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다(독립 드릴 모드일 때는 완료 즉시 `net-lab` `terraform destroy`). |
| **G2 [우선]** | 2주차 (+14d) | - | GCP `k8s-cluster` 3VM(`pd-standard`)을 다시 `apply` 해 K8s + Calico(`iptables` 데이터플레인) 구간에서 `NetworkPolicy`(DNS UDP/TCP 53 차단 포함)·`kube-proxy`·CoreDNS·`externalTrafficPolicy: Local`(4요소)·NodePort SNAT·HTTPS ALPN `h2`/WebSocket 패킷 캡처를 실측·깨뜨린다. 사례 2건 승격과 3분 구두 방어·시나리오 발전 메모를 마친 뒤 `k8s-cluster` 를 즉시 `terraform destroy` 한다. |
| **G3 [심화]** | 3~4주차 (+28d) | - | L2·L3·동적 라우팅(OSPF/BGP FRR)과 `tshark` CLI 판독을 완주한다. 블라인드 `CP-1` 단독 해결·사례 승격과 L2/L3 드릴 2건, 3분 구두 방어·시나리오 발전 메모를 마친다. |
| **G4 [심화]** | 5주차 (+35d) | - | VXLAN·TCP 3-way·`conntrack`·NAT·비대칭 경로와 TCP pcap 판독을 완주한다. 블라인드 `CP-2` 단독 해결·사례 승격과 TCP/NAT 드릴 2건, 3분 구두 방어·시나리오 발전 메모를 마친다. |
| **G5 [심화]** | 6주차 (+42d) | - | MTU/MSS/PMTUD·터널 MTU·DNS TTL·ICMP 차단·NAT 헤어핀과 DNS/HTTP pcap 판독·호스트 드릴 2건을 풀이한다. 18랩 완주와 「증상 → 계층 → 첫 확인 명령」 역색인·3분 구두 방어를 마친 뒤 GCP `net-lab` 을 즉시 `terraform destroy` 한다. |



## 학습 문서·자료

새 이론 정본을 쓰지 않고 장애 실습과 기존 정본 역참조로 진행한다. 단계별 필수 정본·표적 복습을 먼저 소화하고 선택 문서는 막히거나 심화·비교가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본·복습)

- **1단계 · `00-onramp`·신규 서버 ACL 진단 (G1 · 우선)**
  - 필수 정본
    - [network-fundamentals-lab/01-01](../../../02_os/project/network-fundamentals-lab/01-01.주소를%20읽고%20도구%20셋을%20든다.md) — 주소·도구 셋
    - [network/03-04](../../../02_os/docs/network/03-04.신규%20서버%20네트워크%20ACL%20진단.md) — 신규 서버 ACL 진단
    - [network/03-03](../../../02_os/docs/network/03-03.TCP·ICMP%20차단%20신호와%20TTL.md) — TCP·ICMP 차단 신호·TTL
    - [network/03-01](../../../02_os/docs/network/03-01.무엇을%20보려면%20무엇을%20치는가.md) — 무엇을 보려면 무엇을 치는가
  - 표적 복습
    - [learning-modern-linux/07-03](../../../02_os/book/learning-modern-linux/07-03.주고받는%20일은%20결국%20몇%20개의%20명령으로%20줄어든다.md) (§3·§7)
    - [networking-and-kubernetes/02-04](../../../08_cloud/book/networking-and-kubernetes/02-04.Linux%20네트워크%20진단%20도구%20—%20계층%20순서대로%20수사하기.md) (§2~§6)
  - 실습 랩
    - `network-fundamentals-lab/00-onramp`
    - `runners-lab/k8s/networking-and-kubernetes/netns-bridge` (보조 참조)
    - `k8s-practice-manifest` `labs/` 3노드 ACL `containerlab` 토폴로지 (구성 예정)
- **2단계 · K8s 네트워크 브리지·Calico `iptables`·L7 캡처 (G2 · 우선)**
  - 필수 정본
    - [kubernetes/networking/01-02](../../../08_cloud/docs/kubernetes/networking/01-02.Service·Ingress%20접속%20불가%20진단.md) — Service·Ingress 접속 불가 진단
    - [kubernetes/networking/04-01](../../../08_cloud/docs/kubernetes/networking/04-01.NetworkPolicy%20트래픽%20분할과%20CNI%20강제.md) — `NetworkPolicy` Default Deny·DNS 53 예외·CNI 강제
  - 표적 복습
    - [networking-and-kubernetes/04-02](../../../08_cloud/book/networking-and-kubernetes/04-02.CNI와%20kube-proxy%20—%20Pod%20네트워크의%20배선공과%20로드밸런서.md) — CNI·`kube-proxy`
    - [networking-and-kubernetes/04-03](../../../08_cloud/book/networking-and-kubernetes/04-03.NetworkPolicy와%20DNS%20—%20클러스터%20안의%20방화벽과%20이름.md) — `NetworkPolicy`·DNS
    - [networking-and-kubernetes/02-03](../../../08_cloud/book/networking-and-kubernetes/02-03.iptables·IPVS·eBPF%20—%20kube-proxy를%20이해하는%20세%20기술.md) — `iptables`·IPVS·eBPF
    - [networking-and-kubernetes/04-04](../../../08_cloud/book/networking-and-kubernetes/04-04.Kubernetes%20네트워크%20실습%20—%20CNI%20부재부터%20정책·DNS까지.md) — K8s 네트워크 실습
    - [learning-coredns/06-02](../../../08_cloud/book/learning-coredns/06-02.기본%20Corefile의%20줄마다%20이유가%20있다.md) (§2~§5)
    - [learning-coredns/06-04](../../../08_cloud/book/learning-coredns/06-04.명세%20밖으로%20나가면%20이식성을%20내준다.md) (§4~§5)
    - [network/04-01](../../../02_os/docs/network/04-01.HTTP%20파싱%20경계·Request%20Smuggling·h2c%20DoS.md) (§3~§4 · HTTPS ALPN `h2`·`h2c` 실측)
    - [proxy/03-01](../../../02_os/docs/proxy/03-01.WebSocket%20프록시와%20Upgrade·Connection%20전달.md) (§1·§3 · WebSocket 업그레이드·오류 진단)
  - 실습 랩·산출물
    - `runners-lab/net/podwire/deploy/kind-cluster.yaml` (보조 참조)
    - `k8s-practice-manifest` `labs/` K8s + Calico(`iptables`)·L7 캡처 깨뜨리기 세트 (구성 예정)
    - `write/troubleshooting/{02_os,08_cloud}/` 승격 사례 (작성 예정)
- **3단계 · L2·L3·동적 라우팅(OSPF/BGP)·`tshark`·`CP-1` (G3 · 심화)**
  - 필수 정본
    - [network-fundamentals-lab/02-01](../../../02_os/project/network-fundamentals-lab/02-01.같은%20세그먼트%20안에서만%20통한다.md) — L2·ARP·VLAN
    - [network-fundamentals-lab/03-01](../../../02_os/project/network-fundamentals-lab/03-01.세그먼트를%20넘으면%20테이블이%20전부다.md) — L3·LPM·TTL
    - [network-fundamentals-lab/03-02](../../../02_os/project/network-fundamentals-lab/03-02.라우트가%20스스로%20걸어오게%20한다.md) — OSPF·BGP
  - 표적 복습
    - [paw/02-05](../../../02_os/book/paw_packet-analysis-wireshark/02-05.터미널에서%20같은%20화면을%20읽는%20법.md) (`tshark` CLI)
    - [learning-modern-linux/07-01](../../../02_os/book/learning-modern-linux/07-01.결국은%20선과%20공기를%20타고%20다니는%20비트다.md) (§3~§5·§8~§9)
    - [networking-and-kubernetes/01-03](../../../08_cloud/book/networking-and-kubernetes/01-03.IP·라우팅·Ethernet%20—%20패킷이%20길을%20찾는%20법.md) (§2~§4)
    - [cntd/05-02](../../../02_os/book/cntd_computer-networking-top-down/05-02.AS%20안과%20AS%20사이.md) (§2~§4)
    - [cntd/05-04](../../../02_os/book/cntd_computer-networking-top-down/05-04.%EC%8B%A4%EC%8A%B5%20-%20traceroute%C2%B7ICMP%C2%B7%ED%9D%90%EB%A6%84%20%ED%91%9C%EB%A5%BC%20%EC%86%90%EC%9C%BC%EB%A1%9C%20%ED%99%95%EC%9D%B8%ED%95%A9%EB%8B%88%EB%8B%A4.md) (§2)
  - 실습 랩
    - `network-fundamentals-lab` `01~06`·`17`·`checkpoints/cp1`
    - `runners-lab/k8s/networking-and-kubernetes/bgp` (보조 참조)
- **4단계 · VXLAN·TCP 3-way·`conntrack`·NAT·비대칭 경로·`CP-2` (G4 · 심화)**
  - 필수 정본
    - [network-fundamentals-lab/04-01](../../../02_os/project/network-fundamentals-lab/04-01.라우터%20너머에%20같은%20L2를%20만든다.md) — VXLAN
    - [network-fundamentals-lab/05-01](../../../02_os/project/network-fundamentals-lab/05-01.%EC%97%B0%EA%B2%B0%EC%9D%80%20%EC%96%91%20%EB%81%9D%EB%A7%8C%EC%9D%98%20%EC%9D%BC%EC%9D%B4%20%EC%95%84%EB%8B%88%EB%8B%A4.md) — TCP·`conntrack`·NAT·비대칭
  - 표적 복습
    - [paw/03-01](../../../02_os/book/paw_packet-analysis-wireshark/03-01.TCP%20연결의%20생애.md) (§2~§6)
    - [paw/03-02](../../../02_os/book/paw_packet-analysis-wireshark/03-02.TCP가%20어긋날%20때.md) (§1~§5)
    - [paw/03-03](../../../02_os/book/paw_packet-analysis-wireshark/03-03.실습%20—%20연결의%20생애를%20직접%20잡기.md) (묶음 C)
    - [networking-and-kubernetes/02-02](../../../08_cloud/book/networking-and-kubernetes/02-02.커널이%20패킷을%20판정하는%20층%20—%20Netfilter·Conntrack·라우팅.md) (§1~§3)
    - [cntd/03-04](../../../02_os/book/cntd_computer-networking-top-down/03-04.흐름%20제어와%20연결%20관리,%20그리고%20혼잡.md) (§1~§3)
  - 실습 랩
    - `network-fundamentals-lab` `07~11`·`checkpoints/cp2`
    - `runners-lab/net/paw/03-tcp-lifecycle` (보조 참조)
    - `runners-lab/k8s/networking-and-kubernetes/close-wait-server.go` (보조 참조)
- **5단계 · MTU/MSS/PMTUD·터널 MTU·DNS TTL·ICMP 차단·NAT 헤어핀 (G5 · 심화)**
  - 필수 정본
    - [network-fundamentals-lab/06-01](../../../02_os/project/network-fundamentals-lab/06-01.작은%20것은%20되고%20큰%20것만%20멎는다.md) — MTU·PMTUD·터널 MTU
    - [network-fundamentals-lab/07-01](../../../02_os/project/network-fundamentals-lab/07-01.길은%20멀쩡한데%20안%20통할%20때.md) — DNS·ICMP 차단·NAT 헤어핀
  - 표적 복습
    - [paw/05-02](../../../02_os/book/paw_packet-analysis-wireshark/05-02.이름과%20요청.md) (§1~§4)
    - [paw/05-04](../../../02_os/book/paw_packet-analysis-wireshark/05-04.실습%20—%20이름과%20요청을%20직접%20잡기.md) (묶음 C)
    - [learning-modern-linux/07-02](../../../02_os/book/learning-modern-linux/07-02.포트가%20있어야%20서비스를%20가리킬%20수%20있고%20이름이%20있어야%20사람이%20기억한다.md) (§5~§7)
    - [cntd/04-03](../../../02_os/book/cntd_computer-networking-top-down/04-03.IP%20—%20데이터그램과%20주소.md) (§1·§5)
  - 실습 랩·산출물
    - `network-fundamentals-lab` `12~16`
    - `runners-lab/net/paw/05-dhcp` (보조 참조)
    - `runners-lab/net/learning-coredns` (보조 참조)
    - 「증상 → 계층 → 첫 확인 명령」 역색인 (작성 예정)

### 선택 문서 (막힐 때·심화·비교 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1단계 보조·명령 시트 | [network/03-02](../../../02_os/docs/network/03-02.패킷이%20사라지는%20네%20자리.md) · [nc](../../../02_os/docs/cmd/net/nc.md) · [curl](../../../02_os/docs/cmd/net/curl.md) · [ss](../../../02_os/docs/cmd/net/ss.md) · [tcpdump](../../../02_os/docs/cmd/net/tcpdump.md) · [traceroute](../../../02_os/docs/cmd/net/traceroute.md) · [mtr](../../../02_os/docs/cmd/net/mtr.md) · [iptables](../../../02_os/docs/cmd/net/iptables.md) · [firewall-cmd](../../../02_os/docs/cmd/net/firewall-cmd.md) | 호스트 내부 드롭 지점이나 도구별 옵션·종료 코드·주의사항을 조회할 때 |
| 2단계 서비스·CoreDNS | [networking-and-kubernetes/05-01](../../../08_cloud/book/networking-and-kubernetes/05-01.StatefulSet·Endpoints·EndpointSlices%20—%20서비스의%20재료.md) · [05-02](../../../08_cloud/book/networking-and-kubernetes/05-02.Service%205유형%20—%20ClusterIP에서%20LoadBalancer까지.md) · [learning-coredns/08-01](../../../08_cloud/book/learning-coredns/08-01.무엇을%20볼지%20좁히는%20손잡이가%20도구마다%20다르다.md) | EndpointSlice·Service 유형·`externalTrafficPolicy: Local`·CoreDNS 관측을 확인할 때 |
| 2단계 Cilium 비교 | [cilium-up-and-running/01-01](../../../08_cloud/book/cilium-up-and-running/01-01.Cilium%20은%20eBPF%20데이터패스로%20iptables%20기반%20CNI%20의%20한계를%20넘는다.md) · [06-01](../../../08_cloud/book/cilium-up-and-running/06-01.Cilium%20은%20kube-proxy%20를%20eBPF%20로%20대신하고%20외부%20서비스에%20IP%20와%20경로를%20붙인다.md) · [12-01](../../../08_cloud/book/cilium-up-and-running/12-01.Cilium%20정책은%20라벨에서%20만든%20identity%20로%20허용을%20판정하고%20정책이%20붙으면%20기본%20거부가%20된다.md) · [16-02](../../../08_cloud/book/cilium-up-and-running/16-02.Day%202%20장애는%20상태%20확인에서%20기능별%20점검%20순서로%20좁혀%20간다.md) | Calico `iptables` 실측 결과를 Cilium eBPF 구조·정책·점검 순서와 대조할 때 |
| 3단계 이론·캡처 | [cntd/06-03](../../../02_os/book/cntd_computer-networking-top-down/06-03.주소가%20둘인%20이유와%20이더넷.md) · [cntd/06-04](../../../02_os/book/cntd_computer-networking-top-down/06-04.스위치는%20어떻게%20배우고%20무엇으로%20갈라놓는가.md) · [paw/02-01](../../../02_os/book/paw_packet-analysis-wireshark/02-01.패킷을%20잡는%20법.md) (§4~§7) | ARP·스위치 학습·802.1Q 규격이나 BPF 캡처 필터 위치가 헷갈릴 때 |
| 4단계 TCP 심화 | [tii/13-01](../../../02_os/book/tii_tcp-ip-illustrated/13-01.TCP%20연결은%20세%20세그먼트로%20열고%20네%20세그먼트로%20닫는다.md) · [13-03](../../../02_os/book/tii_tcp-ip-illustrated/13-03.TCP%20상태는%20연결의%20과거를%20기억하고%20RST는%20그%20기억을%20끊는다.md) · [13-04](../../../02_os/book/tii_tcp-ip-illustrated/13-04.서버의%20연결%20큐와%20SYN%20쿠키는%20수락%20전에%20작동한다.md) · [17-01](../../../02_os/book/tii_tcp-ip-illustrated/17-01.keepalive%20는%20조용한%20연결에%20탐침을%20보내%20상대가%20살아%20있는지%20묻는다.md) · [systems-performance/10-02](../../../02_os/book/systems-performance/10-02.네트워크%20—%20아키텍처.md) (§2·§4) | SYN 재전송·RST·연결 큐·keepalive·오프로드(TSO/GRO)를 깊게 볼 때 |
| 5단계 MTU·DNS·관측 | [network/02-01](../../../02_os/docs/network/02-01.bind9·Split%20DNS.md) · [tii/13-02](../../../02_os/book/tii_tcp-ip-illustrated/13-02.TCP%20옵션은%2040바이트%20안에서%20능력과%20한계를%20알린다.md) · [systems-performance/10-01](../../../02_os/book/systems-performance/10-01.네트워크%20—%20배경·모델·핵심%20개념.md) · [10-03](../../../02_os/book/systems-performance/10-03.네트워크%20—%20방법론·실험·튜닝.md) · [10-04](../../../02_os/book/systems-performance/10-04.네트워크%20—%20관측%20도구.md) · [kubernetes/networking/02-01](../../../08_cloud/docs/kubernetes/networking/02-01.포트%20보안·CNI%20오버레이%20선택.md) (§4~§5) | Split DNS·MSS/PMTUD·지연 실험·오버레이 MTU 계산을 보강할 때 |
| 드릴·색인·사후 개념 | [network-fundamentals-lab/README](../../../02_os/project/network-fundamentals-lab/README.md) · [_drill/candidates](../../../troubleshooting/_drill/candidates.md) · [_drill/sources](../../../troubleshooting/_drill/sources.md) · [흐름을 가르는 다섯 값](../../../troubleshooting/_concepts/common-흐름을-가르는-다섯-값.md) · [라우팅 테이블을 둘이 만질 때](../../../troubleshooting/_concepts/os-한-노드의-라우팅-테이블을-둘이-만질-때.md) · [노드 간 경로를 누가 퍼뜨리는가](../../../troubleshooting/_concepts/kubernetes-노드-간-경로를-누가-퍼뜨리는가.md) | 랩 제약 확인·드릴 선정 시에 열며, 개념 노트 3편은 풀이 후 사후 정리용으로만 본다 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - RFC 792(ICMP) · RFC 9293(TCP) · RFC 1122/1812 · RFC 8212(eBGP)
  - RFC 2923/4459(PMTUD·터널 MTU) · RFC 7348(VXLAN) · RFC 9110/6455/9113(HTTP/WebSocket/HTTP/2)
  - Linux Kernel Docs(`ip-sysctl` · `nf_conntrack-sysctl` · `statistics`) · nftables Wiki
  - `ss(8)` · `tcpdump(8)` · `traceroute(8)` · `mtr(8)` · `iptables-extensions(8)`
  - Kubernetes Docs · Calico Docs
- **랩·실습 저장소·드릴 원천**
  - `gnu-gnu/network-fundamentals-lab` (18랩 + `CP-1`/`CP-2`)
  - `kiku99/Infratice` (`_drill/candidates.md`) · SadServers (`Porto` · `Lyon` · `Bangalore`)
  - 실습 환경: GCP 1모듈 직렬(월 ₩50,000 상한)로 운영한다. G1·G3~G5 는 `net-lab` 1VM(`pd-standard`)을 쓴다. G2 는 `k8s-cluster` 3VM(`pd-standard`)을 다시 `apply` 해 실측하고 완료 즉시 `destroy` 한다. G1 에서 G2 로 이어 갈 때도 `k8s-cluster` 를 `apply` 하기 전에 `net-lab` 을 `destroy` 하고 G3 에서 다시 띄운다. G1·G2 단독 종료 시에도 사용 중인 VM 을 즉시 `destroy` 한다.
  - 코드 관리: 실전 토폴로지·매니페스트는 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`labs/`·`infra/`·`scripts/`)에서 관리한다(`runners-lab` 기존 랩은 보조 참조).
- **제외 범위**
  - TLS·PKI·mTLS(`pki-mtls` 트랙 소유) · Istio 트래픽 관리(`k8s-3vm-istio-gitops` 트랙 소유) · `lampson-lab`(`pki-mtls` 후속 심화)
  - Cilium eBPF 재설치·Hubble·FQDN(`k8s-day2-ebpf-finops` 트랙 소유)
  - `_digest/` 전량 · 구세대 `netstat` · DHCP 본류 편입(`paw/05-01`·`05-03` 게이트 보조만)



## 공부 방식

읽고 끝내지 않는다. 이직 기술역량 강화와 면접 꼬리질문 방어를 위해 장애 실습 주도 6단 흐름으로 돈다.

- 예측 먼저
- 구축·관측 (GCP 1모듈 직렬 `apply → 완주 → destroy`, `pd-standard` 기본)
- 깨뜨리기 실험·pcap 판독
- 증상 역색인·정본 역참조
- 사흘 뒤 블라인드 드릴·사례 승격
- 단계별 3분 면접 구두 방어 및 이력서 시나리오 발전 포인트 메모



## 진행 상태 정본

- `write/_growth/tracks/linux-net-troubleshooting/STATE.md`



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/linux-net-troubleshooting/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
