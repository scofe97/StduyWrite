---
title: tcpdump 참조 시트
tags: [linux, cheatsheet, tcpdump, packet, pcap, network, cli, reference]
status: draft
source:
  - tcpdump(1) official man page (https://www.tcpdump.org/manpages/tcpdump.1.html)
  - pcap-filter(7) official man page (https://www.tcpdump.org/manpages/pcap-filter.7.html)
  - macOS 26.6.2 /usr/sbin/tcpdump (4.99.1, libpcap 1.10.1, man tcpdump 실측)
allow:
  - 198.51.100.10 · 203.0.113.2 · 203.0.113.3  # RFC 5737 문서용 대역 예시 주소 (pcap 출력 주소 치환 포함)
related:
  - ../README.md
  - ./nc.md
  - ./ss.md
  - ./traceroute.md
  - ../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md
  - ../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md
  - ../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md
updated: 2026-12-14
---

# tcpdump 참조 시트

---

> CLI 환경에서 네트워크 인터페이스를 오가는 패킷을 실시간 캡처하거나 pcap 파일로 저장·필터링하는 `tcpdump` 의 핵심 옵션과 판독법을 모았습니다.

## 개요

> `tcpdump` 는 `libpcap` 과 BPF(Berkeley Packet Filter)로 커널에서 조건에 맞는 패킷만 골라 터미널에 출력하거나 파일에 기록하는 패킷 캡처 도구입니다.

GUI 도구인 Wireshark 를 띄울 수 없는 폐쇄망 리눅스 서버에서 패킷 송수신 여부를 확정할 때 씁니다. 라이브 인터페이스 캡처에는 `root` 또는 Linux `CAP_NET_RAW` 권한이 필요합니다. 이미 저장된 `.pcap` 파일을 `-r` 로 읽을 때는 일반 권한으로 실행됩니다.[^priv]

파일 읽기·필터·인터페이스 조회는 macOS 26.6.2 `/usr/sbin/tcpdump`(`4.99.1`)에서 실습 랩 캡처 파일로 실측했습니다. Linux `-i any` 라이브 캡처는 공식 매뉴얼을 확인해 적었습니다.[^env]



## 핵심 문법

> 인터페이스(`-i`), 출력 형식(`-nn`), 저장·읽기(`-w`·`-r`) 옵션을 앞에 두고 BPF 캡처 필터 식을 맨 뒤에 적습니다.

```bash
# 호출 형태 (tcpdump 4.99.1 man 페이지 SYNOPSIS 요약)
tcpdump [-AbdDefhHIJKlLnNOpqStuUvxX#] [-c count] [-i interface] [-r file] [-s snaplen] [-w file] [expression]

# 캡처 가능한 인터페이스 목록 확인 (인터페이스 목록 확인)
tcpdump -D

# 특정 호스트·포트의 실시간 캡처 — Linux (특정 호스트·포트 실시간 캡처)
sudo tcpdump -nn -i any host 198.51.100.10 and port 443

# SYN·RST·FIN 핸드셰이크 이상만 필터링 (SYN·RST 플래그만 골라 보기)
tcpdump -nn -c 3 -r a1-handshake.pcap 'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'

# 파일 저장 뒤 나중에 읽기 (pcap 저장과 오프라인 분석)
sudo tcpdump -nn -i any -s 0 -c 100 -w capture.pcap 'host 198.51.100.10 and port 443'
tcpdump -nn -r capture.pcap
```

### 자주 쓰는 TCP 플래그 표기

> 출력의 `Flags [...]` 칸 한 글자가 연결 성공·거절·종료를 바로 갈라 줍니다.

```bash
# [S]   SYN — 연결 시작 요청 (발신만 반복되고 응답 없으면 중간 방화벽 DROP 의심)
# [S.]  SYN-ACK — 상대 서버가 포트를 열고 연결 수락
# [.]   ACK — 수신 확인 (3-way handshake 완료 또는 데이터 확인)
# [R]   RST — 상대 커널 또는 중간 장비가 연결을 즉시 거절·초기화
# [R.]  RST-ACK — 닫힌 포트에 SYN 이 닿았을 때 서버 커널이 돌려주는 거절 응답
# [F.]  FIN-ACK — 정상 연결 종료 요청
# [P.]  PSH-ACK — 애플리케이션 페이로드 즉시 전달
```



## 종료 코드

> 정상 종료 시 `0` 을 돌려주고, 인터페이스 오류·권한 부족·BPF 문법 오류면 `1` 을 냅니다.[^exit-code]

```bash
# 0  정상 종료 (-c 개수 도달, EOF, 또는 SIGINT 로 중단)
# 1  없는 인터페이스, 캡처 권한 부족, 잘못된 BPF 필터 문법

# 없는 인터페이스를 지정하면 1 을 돌려준다 (macOS 실측)
tcpdump -i nonexistent0 2>&1; echo $?
```

```bash
# 결과
tcpdump: nonexistent0: No such device exists
(No such device exists)
1
```



## 유스케이스

### 인터페이스 목록 확인

> 서버에 NIC 가 여럿이거나 브리지·CNI 인터페이스가 많을 때 먼저 캡처 대상 이름을 확인합니다.

```bash
# 사용 가능한 네트워크 인터페이스 나열 (macOS 실측)
#   -D   시스템이 캡처할 수 있는 인터페이스 번호와 이름 출력
tcpdump -D | head -n 5
```

```bash
# 결과
1.en0 [Up, Running, Wireless, Associated]
2.utun0 [Up, Running]
3.awdl0 [Up, Running, Wireless, Associated]
4.llw0 [Up, Running, Connection status unknown]
5.utun1 [Up, Running]
```

Linux 서버에서는 어느 인터페이스로 패킷이 나가는지 불확실할 때 `-i any` 를 쓰면 모든 인터페이스를 한 번에 잡습니다.[^any]

### 특정 호스트·포트 실시간 캡처

> 방화벽 ACL 이 의심될 때는 발신 서버와 수신 서버 양쪽에서 같은 호스트·포트 필터로 동시에 캡처합니다.

```bash
# Linux 서버 양단에서 SYN 송신·수신 여부 확인 (미실행, Linux 매뉴얼 기준)
#   -nn   IP 주소와 포트 번호를 호스트명·서비스명으로 바꾸지 않고 숫자로 출력
#   -i    캡처할 인터페이스 이름 (Linux 에서 any 는 전체 인터페이스)
#   -c    지정한 패킷 수를 잡으면 자동 종료
sudo tcpdump -nn -i any -c 20 'host 198.51.100.10 and port 443'
```

발신 측에서 `[S]` 가 찍히는데 수신 측에서 `[S]` 가 전혀 안 보이면 두 서버 사이의 네트워크 ACL·방화벽이나 라우팅에서 패킷이 버려진 것입니다.

### pcap 저장과 오프라인 분석

> 운영 서버에서 긴 분석을 직접 하지 않고 `-w` 로 원본을 저장한 뒤 로컬에서 `-r` 이나 Wireshark 로 열어 봅니다.

```bash
# 기존 pcap 파일에서 처음 4개 패킷 읽기 (macOS 실측, 랩 캡처 파일)
#   -r   라이브 인터페이스 대신 저장된 pcap 파일에서 읽기
tcpdump -nn -c 4 -r ~/study/runners-lab/net/paw/04-tls/pcap/a1-handshake.pcap
```

아래는 주소만 문서용 대역(`203.0.113.0/24`)으로 바꾼 실측 출력입니다.

```bash
# 결과
reading from file /Users/simbohyeon/study/runners-lab/net/paw/04-tls/pcap/a1-handshake.pcap, link-type EN10MB (Ethernet)
00:24:17.510945 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [S], seq 3990368839, win 64240, options [mss 1460,sackOK,TS val 2903332709 ecr 0,nop,wscale 10], length 0
00:24:17.511700 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [S], seq 3990368839, win 64240, options [mss 1460,sackOK,TS val 2903332709 ecr 0,nop,wscale 10], length 0
00:24:17.512394 IP 203.0.113.2.4433 > 203.0.113.3.52066: Flags [S.], seq 3749399912, ack 3990368840, win 65160, options [mss 1460,sackOK,TS val 447681464 ecr 2903332709,nop,wscale 10], length 0
00:24:17.512399 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [.], ack 1, win 63, options [nop,nop,TS val 2903332710 ecr 447681464], length 0
```

`-w` 로 파일에 저장할 때는 `-s 0`(전체 패킷 길이 보존)을 붙여야 본문이 잘리지 않습니다. `-C 100 -W 5` 를 함께 주면 100MB 단위로 파일 5개만 순환해 디스크가 차는 사고를 막습니다.

### SYN·RST 플래그만 골라 보기

> 트래픽이 많은 서버에서는 BPF 비트 마스크 필터로 연결 시작(`SYN`)과 거절(`RST`) 패킷만 추려냅니다.

```bash
# TCP SYN 또는 RST 비트가 켜진 패킷만 출력 (macOS 실측)
tcpdump -nn -c 3 -r ~/study/runners-lab/net/paw/04-tls/pcap/a1-handshake.pcap \
  'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'
```

아래도 주소만 문서용 대역(`203.0.113.0/24`)으로 바꾼 실측 출력입니다.

```bash
# 결과
reading from file /Users/simbohyeon/study/runners-lab/net/paw/04-tls/pcap/a1-handshake.pcap, link-type EN10MB (Ethernet)
00:24:17.510945 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [S], seq 3990368839, win 64240, options [mss 1460,sackOK,TS val 2903332709 ecr 0,nop,wscale 10], length 0
00:24:17.511700 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [S], seq 3990368839, win 64240, options [mss 1460,sackOK,TS val 2903332709 ecr 0,nop,wscale 10], length 0
00:24:17.512394 IP 203.0.113.2.4433 > 203.0.113.3.52066: Flags [S.], seq 3749399912, ack 3990368840, win 65160, options [mss 1460,sackOK,TS val 447681464 ecr 2903332709,nop,wscale 10], length 0
```

괄호와 `&`·`|` 기호는 셸이 해석하지 못하도록 BPF 식 전체를 작은따옴표로 감쌉니다.[^bpf]



## 주의사항과 동작 원리

### 필터 없는 SSH 캡처의 무한 루프

> 원격 SSH 세션에서 필터 없이 `tcpdump` 를 돌리면 자신의 터미널 출력이 다시 캡처돼 화면이 폭주합니다.

```bash
# SSH 트래픽(22번 포트)을 빼고 캡처하는 기본 습관 (미실행, 원격 서버용)
sudo tcpdump -nn -i any 'not port 22'
```

원격 서버에서는 항상 `not port 22` 를 넣거나 대상 호스트·포트를 명시해 자기 SSH 세션을 제외합니다.

### 방화벽보다 먼저 잡히는 수신 패킷

> Linux 에서 `tcpdump` 는 `AF_PACKET` 훅으로 동작하므로 수신 패킷은 `iptables`·`nftables` 가 `DROP` 하기 전에 잡히고, 송신 패킷은 방화벽 통과 뒤에 잡힙니다.

수신 서버의 `tcpdump` 에 `[S]` 가 보이는데 응답이 안 나가면 네트워크 ACL 은 통과한 상태입니다. 이때는 내부 방화벽(`firewalld`·`iptables`), 역경로 검증(`rp_filter`), 리스닝 소켓의 `accept` 큐를 점검합니다. 애플리케이션 미기동이라면 무응답이 아니라 `[R.]` 가 나갑니다.[^hook]

### 종료 요약의 커널 드롭 수치

> 캡처를 마칠 때 출력되는 `packets dropped by kernel` 이 0보다 크면 트래픽이 너무 빨라 일부 패킷을 놓쳤다는 뜻입니다.

이 값이 늘어나면 BPF 필터 범위를 좁히거나 `-B 8192`(캡처 버퍼 8MiB 확장)와 `-w` 파일 저장을 함께 써서 출력 병목을 줄입니다.[^priv]



## 관련 문서

> 포트 진단, 소켓 상태, 패킷 분석 이론을 함께 봅니다.

- [nc 참조 시트](./nc.md) — 임시 리스너 열기와 TCP 포트 연결 확인
- [traceroute 참조 시트](./traceroute.md) — 패킷이 막히는 중간 라우터 홉 추적
- [ss 참조 시트](./ss.md) — 로컬 서버의 실제 리스닝 소켓과 포트 확인
- [무엇을 보려면 무엇을 치는가](../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md) — 계층별 관측 도구와 양단 캡처의 관측 경계
- [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md) — RST·DROP·REJECT, ICMP Type 3 코드, 위조 RST 의 TTL 판별
- [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md) — 방화벽 차단 판별 순서



## 참고 자료

> macOS 실측과 tcpdump·libpcap 공식 매뉴얼을 기준으로 작성했습니다.

- 검증 환경: macOS 26.6.2 `/usr/sbin/tcpdump` (`4.99.1`, `libpcap 1.10.1`)
- [tcpdump(1) 공식 매뉴얼](https://www.tcpdump.org/manpages/tcpdump.1.html)
- [pcap-filter(7) 공식 매뉴얼](https://www.tcpdump.org/manpages/pcap-filter.7.html)

[^priv]: tcpdump(1) 공식 매뉴얼 DESCRIPTION·`-B` 항목 — 라이브 캡처 권한 및 `dropped by kernel` 정의. <https://www.tcpdump.org/manpages/tcpdump.1.html>
[^env]: macOS 26.6.2 `tcpdump 4.99.1` 실측 및 Linux `tcpdump(1)` 매뉴얼 대조 기준(2026-12-14).
[^exit-code]: macOS 26.6.2 실측 및 `tcpdump` 소스 종료 규약 기준.
[^any]: tcpdump(1) `-i` 항목 — Linux 2.2 이상에서 `any` 가상 인터페이스는 모든 인터페이스의 패킷을 캡처합니다.
[^bpf]: pcap-filter(7) 공식 매뉴얼 — `tcp[tcpflags]`, `tcp-syn`, `tcp-rst` 비트 마스크 구문. <https://www.tcpdump.org/manpages/pcap-filter.7.html>
[^hook]: Linux 커널 `AF_PACKET` 소켓은 수신(`__netif_receive_skb`) 단계에서 Netfilter 수신 필터링보다 먼저 패킷 복사본을 받습니다.
