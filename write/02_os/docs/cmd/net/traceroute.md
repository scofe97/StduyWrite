---
title: traceroute 참조 시트
tags: [linux, cheatsheet, traceroute, network, routing, acl, cli, reference]
status: final
source:
  - Debian Bookworm traceroute.db(1) — Dmitry Butskoy Linux traceroute 1:2.1.2-1 (https://manpages.debian.org/bookworm/traceroute/traceroute.db.1.en.html)
  - Dmitry Butskoy traceroute upstream traceroute.c · mod-icmp.c · mod-tcp.c (https://github.com/8enet/traceroute)
  - Apple network_cmds traceroute.tproj/traceroute.c (https://github.com/apple-oss-distributions/network_cmds/blob/main/traceroute.tproj/traceroute.c)
  - macOS 26.6.2 (25G83) /usr/sbin/traceroute (Version 1.4a12+Darwin, man traceroute 실측)
  - RFC 792 Internet Control Message Protocol (https://www.rfc-editor.org/rfc/rfc792)
  - RFC 1812 Requirements for IP Version 4 Routers (https://www.rfc-editor.org/rfc/rfc1812)
allow:
  - 127.0.0.1 · 192.0.2.0/24 · 198.51.100.0/24 · 203.0.113.0/24  # 루프백 및 RFC 5737 문서용 대역 예시 주소
related:
  - ../README.md
  - ./mtr.md
  - ./nc.md
  - ./tcpdump.md
  - ./iptables.md
  - ../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md
  - ../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md
  - ../../network/06-01.%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EB%B9%84%EB%8C%80%EC%B9%AD%20%EA%B2%BD%EB%A1%9C%EC%99%80%20%EC%83%81%ED%83%9C%20%EC%9E%A5%EB%B9%84.md
  - ../../../../08_cloud/book/networking-and-kubernetes/02-02.%EC%BB%A4%EB%84%90%EC%9D%B4%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%ED%8C%90%EC%A0%95%ED%95%98%EB%8A%94%20%EC%B8%B5%20%E2%80%94%20Netfilter%C2%B7Conntrack%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85.md
updated: 2026-12-25
---

# traceroute 참조 시트

---

> Linux 와 macOS 구현 차이를 반영해 `traceroute` 명령과 응답 기호, 권한 조건, 주의사항을 정리합니다.

## 개요

> IP 패킷의 TTL 을 1부터 올려 보내 중간 라우터의 ICMP Time Exceeded 응답으로 경로와 차단 경계를 찾는 진단 도구입니다.

리눅스 주류 구현은 Dmitry Butskoy 판(`traceroute` 패키지, Debian 매뉴얼은 `traceroute.db(1)`)입니다.[^impl] macOS 는 BSD 파생판(`Version 1.4a12+Darwin`)을 씁니다.

두 구현은 TCP SYN 프로브(경로를 떠보려 TTL 을 조정해 보내는 진단 패킷) 옵션이 다르므로 실행 전에 버전을 확인합니다. macOS 로컬 실측과 Linux 매뉴얼·업스트림 대조 범위는 「참고 자료」에 적었습니다.[^env]



## 핵심 문법

> 프로브 프로토콜과 홉 제한 옵션을 먼저 주고, 추적할 목적지 호스트나 IP 를 마지막 인자로 넘깁니다.

```bash
# 구현·버전 확인 (Linux: 출력 후 종료 코드 0 / macOS: stderr 출력·Usage 표시 후 종료 코드 1)
traceroute --version

# 호출 형태 (macOS 26.6.2 /usr/sbin/traceroute Usage 실측)
traceroute [-adDeFInrSvx] [-A as_server] [-f first_ttl] [-g gateway] [-i iface] [-M first_ttl] [-m max_ttl] [-p port] [-P proto] [-q nqueries] [-s src_addr] [-t tos] [-w waittime] [-z pausemsecs] host [packetlen]

# 호출 형태 (Linux traceroute.db(1) SYNOPSIS — 미실행, 매뉴얼 기준)
traceroute [-46dFITUnreAV] [-f first_ttl] [-g gate,...] [-i device] [-m max_ttl] [-p port] [-s src_addr] [-q nqueries] [-N squeries] [-t tos] [-l flow_label] [-w waittimes] [-z sendwait] [-UL] [-D] [-P proto] [--sport=port] [-M method] [-O mod_options] [--mtu] [--back] host [packet_len]

# 예시 IP(198.51.100.10)는 RFC 5737 문서용 주소이므로 실제 대상 IP 로 바꿉니다
# DNS 역조회 없이 빠르게 홉 확인 (기본 UDP 홉 추적)
traceroute \
  -n \
  -m 15 \
  -q 1 \
  -w 1 \
  127.0.0.1

# Linux 고정 포트 UDP 53 추적 (고정 포트 UDP 추적)
traceroute \
  -n \
  -U \
  -p 53 \
  -q 1 \
  -w 1 \
  198.51.100.10

# Linux 방화벽·ACL 구간 TCP SYN 추적 (TCP SYN 홉 추적)
sudo traceroute \
  -n \
  -T \
  -p 443 \
  -q 1 \
  -w 2 \
  198.51.100.10

# macOS 방화벽·ACL 구간 고정 포트 TCP SYN 추적 (TCP SYN 홉 추적)
sudo traceroute \
  -n \
  -P tcp \
  -e \
  -p 443 \
  -q 1 \
  -w 2 \
  198.51.100.10

# macOS ICMP Echo 홉 추적 — setuid-root 라 무-sudo 가능 (ICMP Echo 홉 추적)
traceroute \
  -n \
  -I \
  -q 1 \
  -w 1 \
  127.0.0.1
```

ACL(Access Control List)은 라우터나 방화벽에서 출발지·목적지·포트 기준으로 패킷을 허용하거나 막는 규칙 목록입니다.

### 구현별 옵션 차이

> 같은 목적이라도 Linux 구현과 macOS BSD 구현은 기본 포트, 대기 시간 형식, 권한 모델이 다릅니다.

```bash
# 항목             Linux (Dmitry Butskoy)                    macOS (1.4a12+Darwin)
# TCP SYN 프로브   -T (기본 포트 80, root·CAP_NET_RAW)       -P tcp (기본 포트 33434, root·access_bpf)
# 고정 포트 UDP    -U (기본 포트 53, 비권한 허용)            -U 없음 (-e -p 53 조합으로 대체)
# ICMP Echo 프로브 -I (CAP_NET_RAW 또는 ping_group_range)    -I (setuid-root 라 일반 사용자 무-sudo)
# 포트 고정        -T·-U 는 기본으로 -p 포트를 고정          -e 없으면 첫 프로브부터 -p 값+1 로 증가
# -m 최대 홉 기본  30                                        sysctl net.inet.ip.ttl 값 (실측 64)
# -w 대기 시간     max[,here,near] 실수 (기본 5.0,3.0,10.0)  양의 정수 초만 허용 (기본 5)
# -z 전송 간격     10 초과면 ms, 이하 실수·정수는 초         항상 정수 밀리초 (0~3600000)
# 동시 전송        기본 -N 16 동시 전송                      순차 전송 (-N 없음)
```

Linux `-w` 는 쉼표(`,`)나 슬래시(`/`)로 세 값을 구분합니다. `max` 만 적으면 `here` 와 `near` 가 `0` 이 되어 적응형 대기 계산을 끕니다.[^impl]

CAP_NET_RAW 는 `root` 전체 권한 없이 raw 소켓을 열도록 프로세스에 주는 Linux 세부 권한입니다.



## 종료 코드

> 정상 추적 완료는 `0` 을 돌려주며, 오류 코드는 Linux 업스트림 구현과 macOS BSD 구현이 다릅니다.[^exit-code]

```bash
# Linux traceroute (Dmitry Butskoy 업스트림 traceroute.c 기준 — 미실행)
# 0   추적 완료 (모든 홉이 * 로 끝나도 명령 자체는 0)
# 1   시스템·소켓·권한 오류 (error · error_or_perm)
# 2   잘못된 옵션, 범위 초과, 호스트 이름 해석 실패 (CLIF_parse · ex_error)

# macOS /usr/sbin/traceroute (실측)
traceroute -n -m 3 -q 1 -w 1 127.0.0.1 >/dev/null; echo $?    # 0
traceroute -n -m 1 256.256.256.256 2>/dev/null; echo $?       # 1
traceroute -n -w 1.5 -m 1 127.0.0.1 2>/dev/null; echo $?      # 1
traceroute -n -w 0 -m 1 127.0.0.1 2>/dev/null; echo $?        # 1
traceroute --version 2>/dev/null; echo $?                     # 1
```

Linux 는 `1` 과 `2` 를 나누지만 macOS 는 인자 오류와 `--version` 까지 모두 `1` 로 끝납니다.



## 유스케이스

### 기본 UDP 홉 추적

> 프로토콜 옵션이 없으면 UDP 고번대 포트(Linux 기본 `33434`부터, macOS 는 `-p` 기준값에 1을 더한 `33435`부터 증가)로 프로브를 보내 각 홉 IP 와 왕복 시간을 출력합니다.

고번대 포트는 일반 서비스가 거의 듣지 않아 목적지에서 Port Unreachable 을 받기 쉬운 대역입니다.

```bash
# DNS 역조회를 끄고 최대 3홉, 홉당 1회, 대기 1초로 추적 (macOS 실측)
#   -n   IP 역조회 생략 (숫자 IP 만 출력)
#   -m   최대 TTL(홉 수) 상한 (Linux 기본 30, macOS 기본 64)
#   -q   홉당 프로브 전송 횟수 (기본 3)
#   -w   응답 대기 시간(초) — Linux 는 max[,here,near] 실수, macOS 는 정수
traceroute \
  -n \
  -m 3 \
  -q 1 \
  -w 1 \
  127.0.0.1
```

```bash
# 결과
traceroute to 127.0.0.1 (127.0.0.1), 3 hops max, 40 byte packets
 1  127.0.0.1  0.793 ms
```

첫 줄 `40 byte packets` 는 IP 헤더 20B 를 포함한 최소 패킷 크기입니다. macOS ICMP 는 `48`B 이고 Linux 기본값은 IPv4 `60`B, IPv6 `80`B 입니다. 홉 행은 `홉 번호  응답 IP  왕복 시간(ms)` 순서입니다.

기본값(`-q 3`)으로 실행하면 무응답 홉은 `* * *` 로, 일부만 빠지면 `1.2 ms  *  1.4 ms` 로 찍힙니다. 같은 홉에서 서로 다른 라우터 IP 가 응답하면(ECMP 등 다중 경로) 응답한 IP 가 모두 출력됩니다.

폐쇄망은 사내 역방향 DNS 가 비어 타임아웃으로 홉마다 멈추기 쉬우므로 `-n` 을 기본으로 붙입니다.

### 고정 포트 UDP 추적

> DNS(53)처럼 허용된 UDP 서비스 포트로 경로를 짚을 때는 포트를 올리지 않는 고정 포트 UDP 추적을 씁니다.

```bash
# Linux 에서 UDP 53번 고정 포트로 추적 (미실행, Linux 매뉴얼 기준)
#   -U   UDP 목적지 포트를 고정해 전송 (Linux 전용, 기본 53, 비권한 허용)
#   -p   목적지 포트 지정 (기본 UDP 33434, -U 는 53, -T 는 80)
traceroute \
  -n \
  -U \
  -p 53 \
  -q 1 \
  -w 1 \
  198.51.100.10

# macOS 에서 같은 목적의 고정 포트 UDP 추적 (미실행, 원격 대상용)
#   -e   프로브마다 목적지 포트가 늘어나지 않게 고정 (macOS 전용)
traceroute \
  -n \
  -e \
  -p 53 \
  -q 1 \
  -w 1 \
  198.51.100.10
```

`-U` 와 `-e` 고정 UDP 는 임의 데이터를 서비스 포트로 보내므로 대상 앱이 패킷을 그대로 받습니다. DNS 서버는 오류 응답을 보내기도 하지만, 다른 앱은 무시해 마지막 홉이 `*` 로 끝날 수 있습니다.[^impl]

### TCP SYN 홉 추적

> 방화벽이 UDP 와 ICMP 를 막고 특정 TCP 포트만 허용할 때는 TCP SYN 프로브로 서비스 경로를 따라갑니다.

```bash
# Linux 서버에서 대상 TCP 443 포트의 차단 지점 추적 (미실행, Linux 매뉴얼 기준)
#   -T   UDP 대신 TCP SYN 패킷으로 프로브 전송 (Linux 전용, 기본 80)
sudo traceroute \
  -n \
  -T \
  -p 443 \
  -q 1 \
  -w 2 \
  198.51.100.10

# macOS 에서 같은 목적의 고정 포트 TCP SYN 추적 (미실행, 원격 대상용)
#   -P   전송 프로토콜 지정 (macOS: udp·tcp·gre·icmp, -P tcp 도 TCP SYN 전송)
sudo traceroute \
  -n \
  -P tcp \
  -e \
  -p 443 \
  -q 1 \
  -w 2 \
  198.51.100.10
```

Linux `-T` 와 macOS `-P tcp` 는 둘 다 TCP `SYN` 플래그를 실어 보냅니다.[^apple-src] macOS 는 `-e` 를 빼면 첫 프로브부터 `444`·`445` 식으로 나가 `443` 을 검사하지 않으므로 방화벽 점검 시 `-e` 를 반드시 붙입니다.

권한도 구현마다 다릅니다. Linux `-T` 는 `root` 나 `CAP_NET_RAW` 가 필요합니다. macOS `-P tcp` 는 권한 해제 뒤 `/dev/bpf*` 를 열므로 `sudo` 나 `access_bpf` 그룹이 필요합니다.[^apple-src]

특정 홉 뒤부터 끝까지 `*` 만 이어지면 TCP 포트 DROP(방화벽이 응답 없이 패킷을 버리는 동작) 가능성이 있습니다. 반환 경로 단절이나 ICMP 응답 차단·속도 제한도 같은 모양을 만들므로 양단 `tcpdump` 로 확정합니다.

### ICMP Echo 홉 추적

> UDP 고번대 포트가 차단된 망에서 ICMP Echo 허용 구간만 확인할 때 `-I` 를 씁니다.

```bash
# macOS 에서 ICMP Echo Request 로 홉 추적 (무-sudo 실측)
#   -I   UDP 대신 ICMP Echo Request 사용
traceroute \
  -n \
  -I \
  -m 1 \
  -q 1 \
  -w 1 \
  127.0.0.1

# Linux 비권한 -I 가능 여부 확인 (사용자 GID 가 범위에 포함되면 무-sudo 실행 가능)
cat /proc/sys/net/ipv4/ping_group_range    # 1 0 이면 비권한 비활성 (root·CAP_NET_RAW 필요)
```

```bash
# 결과 (macOS 실측)
traceroute to 127.0.0.1 (127.0.0.1), 1 hops max, 48 byte packets
 1  127.0.0.1  0.438 ms
```

macOS `/usr/sbin/traceroute` 는 `setuid-root`(`-r-sr-xr-x`)입니다. raw 소켓을 연 뒤 권한을 내리므로 `-I` 에 `sudo` 가 필요 없습니다.[^apple-src]

Linux 는 커널 3.0(IPv4) 이상이면 `ping_group_range` 에 사용자 GID 가 들었을 때 비권한 실행됩니다. 이때는 `dgram` ICMP 소켓을 씁니다.[^impl]

### 응답 기호 읽기

> 왕복 시간 뒤의 `!` 기호는 타임아웃(`*`)과 달리 ICMP 오류 수신이나 응답 TTL 1 이하 같은 비정상 상태를 알립니다.

```bash
# 대표 응답 기호 (Linux·macOS 매뉴얼 및 RFC 1812 기준)
# *       대기 시간(-w) 안에 응답 없음 (DROP, ICMP 응답 비활성·속도 제한, 반환 경로 단절)
# !H      Host Unreachable (대상 호스트 도달 불가, ICMP Type 3 Code 1)
# !N      Network Unreachable (라우팅 경로 없음, ICMP Type 3 Code 0)
# !P      Protocol Unreachable (대상 프로토콜 차단·미지원, ICMP Type 3 Code 2)
# !X      Communication Administratively Prohibited (관리 정책 차단, ICMP Type 3 Code 13)
# !F      Fragmentation Needed (조각화 필요, Code 4 — macOS 는 !F-<mtu> 꼴로 경로 MTU 표시)
# !       단독 기호: 응답 패킷 TTL 이 1 이하 (macOS 기준, 수신 TTL 을 반사하는 경로 이상 징후)
# !<num>  기타 ICMP Unreachable 코드 번호 (RFC 1812 정의)
```

세부 코드와 Linux `errno` 대응표 및 `!F`(MTU 조각화) 해설은 [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)에 있습니다.



## 주의사항과 동작 원리

### 중간 홉 별표와 실제 차단 오판

> 중간 홉 하나만 `*` 로 비고 다음 홉과 목적지가 응답하면 패킷 차단이 아니라 해당 라우터가 ICMP Time Exceeded 응답을 생략한 상태입니다.

```bash
# 개념 예시 — 2번 홉이 ICMP 생성을 껐지만 3번 홉과 목적지는 정상 도달
#  1  192.0.2.1      0.4 ms
#  2  *
#  3  198.51.100.10  1.2 ms
```

중간 `*` 뒤로 목적지가 응답하면 전달 경로는 정상입니다.[^rfc792] 반대로 특정 홉 이후 끝까지 `*` 면 차단·반환 경로 단절·ICMP 억제가 후보이므로 양단 `tcpdump` 로 확정합니다.

### 루프백 TCP 프로브 한계

> macOS BSD `traceroute` 는 루프백(`lo0`)의 `DLT_NULL` 캡슐화 응답을 파싱하지 못해 `-P tcp` 에서 경고를 내고 `*` 로 끝납니다.

```bash
# macOS 루프백에서 -P tcp -e 실행 (실측)
traceroute \
  -n \
  -P tcp \
  -e \
  -p 443 \
  -m 1 \
  -q 1 \
  -w 1 \
  127.0.0.1
```

```bash
# 결과 (data link 0 경고 뒤 * 출력)
traceroute to 127.0.0.1 (127.0.0.1), 1 hops max, 40 byte packets
# cannot process TCP packet with data link 0
 1  *
```

DLT_NULL 은 `libpcap` 데이터링크 타입 `0` 으로, 이더넷 헤더 없이 주소 패밀리 정보 4바이트만 붙는 형식입니다. Apple `traceroute.c` 는 `DLT_EN10MB`·`DLT_LOOP`·`DLT_RAW` 만 분기합니다. `DLT_NULL` 은 분기 밖에 있어 처리되지 않습니다.[^apple-src]

따라서 macOS `-P tcp` 는 `en0` 같은 이더넷 인터페이스(`DLT_EN10MB`)를 경유하는 원격 대상을 상대로 실행해야 합니다.

### 동시 전송과 탐지 주의

> Linux 기본값인 동시 프로브 16개(`-N 16`)는 라우터 ICMP 속도 제한을 유발할 수 있고, half-open TCP SYN 도 보안 로그에는 남습니다.

```bash
# Linux 에서 ICMP 속도 제한을 피하며 순차 전송 (미실행, Linux 매뉴얼 기준)
#   -N   동시 전송 프로브 수 (기본 16, 불안정하면 1 로 낮춤)
#   -z   프로브 간 최소 대기 (Linux: 10 초과는 ms, 이하 실수는 초 / macOS: 항상 ms)
traceroute \
  -n \
  -N 1 \
  -z 0.5 \
  198.51.100.10

# macOS 에서 500ms 간격으로 천천히 전송 (미실행, 원격 대상용)
traceroute \
  -n \
  -z 500 \
  198.51.100.10
```

Linux `traceroute.db(1)` 는 `-T` 를 half-open 기법으로 설명합니다. 핸드셰이크를 끝내지 않고 `SYN-ACK` 에 `RST` 를 보내므로 대상 앱이 보지 못합니다.[^impl] 다만 방화벽·IDS 로그와 패킷 캡처에는 `SYN` 기록이 남으므로 운영 구간 점검 시 보안 팀과 미리 공유합니다.

### 경로 루프와 비대칭 경로 판독

> 같은 홉 주소 쌍이 반복되면 경로 루프이고, 비대칭 경로는 반대편에서 다시 추적해야 드러납니다.

```bash
# 개념 예시 — 두 라우터 사이를 오가며 최대 홉(-m)까지 같은 주소가 반복
#  2  198.51.100.1  1.1 ms
#  3  198.51.100.2  1.4 ms
#  4  198.51.100.1  1.8 ms
#  5  198.51.100.2  2.1 ms

# Linux 양단 경로 확인 (미실행, 원격 양단 확인용)
ip route get 203.0.113.10                     # 발신 서버에서 목적지로 나가는 다음 홉·인터페이스 조회
traceroute -n -m 15 -q 1 -w 1 192.0.2.10      # 목적지 서버에서 발신지(192.0.2.10)로 역방향 추적

# macOS 출발 경로 확인 (로컬 127.0.0.1 실측 통과, 원격 대상은 IP 교체)
route -n get 127.0.0.1                        # interface·destination·flags 확인
```

Linux 의 `--back` 옵션은 응답 패킷의 TTL 이 초기값 `64`·`128`·`255` 중 하나라고 가정해 역방향 홉 수를 추정합니다.[^impl] 경로 루프의 TTL 원리는 [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)에 정리되어 있습니다. 비대칭 경로는 [호스트 라우팅·비대칭 경로와 상태 장비](../../network/06-01.%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EB%B9%84%EB%8C%80%EC%B9%AD%20%EA%B2%BD%EB%A1%9C%EC%99%80%20%EC%83%81%ED%83%9C%20%EC%9E%A5%EB%B9%84.md)를, `rp_filter` 폐기는 [커널이 패킷을 판정하는 층](../../../../08_cloud/book/networking-and-kubernetes/02-02.%EC%BB%A4%EB%84%90%EC%9D%B4%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%ED%8C%90%EC%A0%95%ED%95%98%EB%8A%94%20%EC%B8%B5%20%E2%80%94%20Netfilter%C2%B7Conntrack%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85.md)을 참고합니다.

연속 프로브로 손실률과 경로 변화를 볼 때는 [mtr 참조 시트](./mtr.md)를 참고합니다.



## 관련 문서

> 포트 확인, 연속 측정, 양단 캡처, ACL 진단 절차를 함께 봅니다.

- [mtr 참조 시트](./mtr.md) — 연속 프로브로 홉별 손실률과 ICMP 속도 제한 판독
- [nc 참조 시트](./nc.md) — 목적지 TCP·UDP 포트 열림 확인과 임시 리스너 열기
- [tcpdump 참조 시트](./tcpdump.md) — 양단 서버에서 SYN·RST 패킷 송수신 직접 확인
- [iptables 참조 시트](./iptables.md) — 방화벽 체인·`DROP`·`REJECT` 규칙 조회
- [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md) — ICMP Type 3 세부 코드(`!F` 포함)와 TTL 루프 원리
- [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md) — `nc`·`traceroute`·`tcpdump` 를 묶은 ACL 진단 순서
- [호스트 라우팅·비대칭 경로와 상태 장비](../../network/06-01.%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EB%B9%84%EB%8C%80%EC%B9%AD%20%EA%B2%BD%EB%A1%9C%EC%99%80%20%EC%83%81%ED%83%9C%20%EC%9E%A5%EB%B9%84.md) — 왕복 비대칭 경로와 리턴 누락으로 인한 `*` 출력
- [커널이 패킷을 판정하는 층](../../../../08_cloud/book/networking-and-kubernetes/02-02.%EC%BB%A4%EB%84%90%EC%9D%B4%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%ED%8C%90%EC%A0%95%ED%95%98%EB%8A%94%20%EC%B8%B5%20%E2%80%94%20Netfilter%C2%B7Conntrack%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85.md) — 비대칭 경로의 `rp_filter` 폐기 판정



## 참고 자료

> macOS 실측과 Linux 매뉴얼·업스트림 소스·RFC 원문을 대조했습니다.

- 검증 환경 (macOS): macOS 26.6.2 (25G83) `/usr/sbin/traceroute` (`Version 1.4a12+Darwin`) 실측
- 검증 환경 (Linux): Ubuntu 24.04 LTS 개발 서버에서 `traceroute` 미설치 및 `ping_group_range` 확인(패킷 미송신)
- [Debian Bookworm traceroute.db(1) — traceroute 1:2.1.2-1](https://manpages.debian.org/bookworm/traceroute/traceroute.db.1.en.html)
- [Dmitry Butskoy traceroute 업스트림 소스 미러](https://github.com/8enet/traceroute)
- [Apple network_cmds — traceroute.tproj/traceroute.c](https://github.com/apple-oss-distributions/network_cmds/blob/main/traceroute.tproj/traceroute.c)
- [RFC 792 — Internet Control Message Protocol](https://www.rfc-editor.org/rfc/rfc792)
- [RFC 1812 — Requirements for IP Version 4 Routers](https://www.rfc-editor.org/rfc/rfc1812)

[^impl]: Debian Bookworm `traceroute.db(1)` (`1:2.1.2-1`, Dmitry Butskoy Linux `traceroute`) `-w`·`-U`·`-T`·`-I`·`-N`·`-z`·`--back` 항목. <https://manpages.debian.org/bookworm/traceroute/traceroute.db.1.en.html>
[^env]: macOS 26.6.2 (25G83) 로컬 실측과 Debian `traceroute.db(1)`·업스트림 소스 대조 기준(2026-12-25). Linux 서버는 `traceroute` 미설치로 명령 미실행.
[^exit-code]: Dmitry Butskoy 업스트림 `traceroute.c` (`error`·`error_or_perm` → `exit(1)`, `CLIF_parse`·`ex_error` → `exit(2)`) 및 macOS 26.6.2 실측(`0`·`1`) 기준.
[^apple-src]: Apple `network_cmds` `main` 브랜치 `traceroute.tproj/traceroute.c` — setuid 해제(`setuid(getuid())`), TCP `TH_SYN`, 포트 계산(`port + (fixedPort ? 0 : outdata->seq)`, `++seq`), `pcap_datalink` 분기(`DLT_LOOP`·`DLT_RAW`·`DLT_EN10MB`) 확인. macOS SDK `net/bpf.h` 의 `DLT_NULL` 은 `0`.
[^rfc792]: RFC 792 — Time Exceeded(Type 11) 및 Destination Unreachable(Type 3) 정의. <https://www.rfc-editor.org/rfc/rfc792>
