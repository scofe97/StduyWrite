## 2026-12-19 에 정한 병행 트랙: 리눅스 네트워크 트러블슈팅 (2026-12-19 ~ 2027-02-27, 착수 대기)

가상화 트랙을 주축으로 두고 병행하며 위 방향(변하지 않는 근본)을 리눅스 네트워크·패킷 진단·Kubernetes 네트워크 트러블슈팅에 적용한다.

- 최종 목표: 신규 서버 ACL 차단부터 L2/L3·동적 라우팅·VXLAN·TCP/`conntrack`/NAT·MTU/PMTUD·DNS·K8s(`Calico` `NetworkPolicy`·`kube-proxy`·CoreDNS)까지 고장난 랩과 `tcpdump`/`tshark` 캡처로 직접 진단하고 복구한다. 장애 증상을 들으면 어느 계층에서 어떤 명령으로 드롭·차단 지점을 특정할지 짚고 말로 설명한다.
- 단계 목표
  - G1 (01-02): Linux amd64 전용 VM(`containerlab`·`docker`·`tshark`)을 구축하고 `00-onramp` 뒤 신규 서버 ACL 진단(임시 리스너·DROP vs RST·`traceroute -T -p`·`mtr -T -P`·양단 `tcpdump`)을 3노드 토폴로지에서 실측한다. 진단과 드롭 구간 추적을 3분 안에 말로 설명한다.
  - G2 (01-16): L2·L3·동적 라우팅(OSPF/BGP FRR)과 `tshark` CLI 판독을 완주한다. 블라인드 `CP-1` 단독 해결·사례 승격과 L2/L3 드릴 2건을 마친다.
  - G3 (01-30): VXLAN·TCP 3-way·`conntrack`·NAT·비대칭 경로와 TCP pcap 판독을 완주한다. 블라인드 `CP-2` 단독 해결·사례 승격과 TCP/NAT 드릴 2건을 마친다.
  - G4 (02-13): MTU/MSS/PMTUD·터널 MTU·DNS TTL·ICMP 차단·NAT 헤어핀과 DNS/HTTP pcap 판독을 마치고 호스트 드릴 2건을 풀이한다. 18랩과 `CP-1`/`CP-2` 를 완주하고 「증상 → 계층 → 첫 확인 명령」 역색인을 완성한다.
  - G5 (02-27): `kind` + `Calico`(`iptables` 데이터플레인)에서 `NetworkPolicy`·`kube-proxy`·CoreDNS 장애 깨뜨리기를 실측해 사례 2건으로 승격한다(`Cilium` eBPF 는 노트로 비교). 최종 구두 문답 평가를 통과한다.
- 공부 방식: 장애 실습 주도 5단 흐름(증상·예측 먼저·실습/관측·정본 역참조/증상 역색인·깨뜨리기/pcap 판독·사흘 뒤 블라인드 승격)으로 돈다. 기존 정본은 이어받고 실습 메모·장애 사례·최소 부속물만 채운다.
- 진행 상태 정본: `write/_growth/tracks/linux-net-troubleshooting/STATE.md`
