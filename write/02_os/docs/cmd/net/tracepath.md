---
title: tracepath 참조 시트
tags: [linux, cheatsheet, network, pmtu, icmp, cli, reference]
status: draft
source:
  - Debian Bookworm tracepath(8) — iputils-tracepath 3:20221126-1+deb12u1 (https://manpages.debian.org/bookworm/iputils-tracepath/tracepath.8.en.html)
  - iputils 20221126 upstream tracepath.c (https://github.com/iputils/iputils/blob/20221126/tracepath.c)
  - iputils 20221126 upstream doc/tracepath.xml (https://github.com/iputils/iputils/blob/20221126/doc/tracepath.xml)
  - RFC 1191 Path MTU Discovery (https://www.rfc-editor.org/rfc/rfc1191)
  - RFC 8201 Path MTU Discovery for IP version 6 (https://www.rfc-editor.org/rfc/rfc8201)
allow:
  - 127.0.0.1 · 192.0.2.1 · 192.0.2.2 · 198.51.100.1 · 198.51.100.2 · 203.0.113.1 · 203.0.113.2 · 203.0.113.129 · 203.0.113.130 · 2001:db8:1::1 · 2001:db8:1::2 · 2001:db8:2::1 · 2001:db8:2::2  # 루프백 및 RFC 5737·RFC 3849 문서용 예시 주소
related:
  - ../README.md
  - ./traceroute.md
  - ./ping.md
  - ./mtr.md
  - ../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md
  - ../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md
updated: 2026-12-25
---

# tracepath 참조 시트

---

> `root` 권한 없이 목적지까지의 홉 경로와 **경로 MTU**(PMTU, Path Maximum Transmission Unit)를 함께 추적하는 Linux `iputils` 전용 도구입니다.

## 개요

> **MTU**(Maximum Transmission Unit)는 링크가 한 번에 넘기는 최대 패킷 바이트 수입니다. `tracepath` 는 UDP 패킷에 단편화 금지 비트를 켜서 보내며 경로상 최소 MTU 와 각 홉 주소를 찾습니다.

`iputils-tracepath` 패키지의 외부 바이너리(`/usr/bin/tracepath`)입니다. `CAP_NET_RAW`(raw 소켓을 열도록 주는 Linux 세부 권한)나 `setuid` 비트 없이 동작합니다.[^env] 일반 UDP 소켓(`SOCK_DGRAM`)에 `IP_RECVERR` 와 `IPV6_RECVERR` 옵션을 켭니다. 그다음 `MSG_ERRQUEUE` 오류 큐에서 ICMP 오류를 읽습니다.[^src]

**ICMP**(Internet Control Message Protocol)는 IP 계층의 오류 보고와 진단 메시지를 운반하는 제어 프로토콜입니다. macOS 는 `iputils` 계열을 싣지 않아 `tracepath` 를 기본 제공하지 않습니다.[^env] 모든 명령은 Debian 12.15 컨테이너의 3개 네임스페이스에서 실측했습니다. 패키지 버전은 `iputils-tracepath 3:20221126-1+deb12u1` 입니다.



## 핵심 문법

> 옵션을 먼저 나열하고 목적지 호스트 이름이나 IP 주소를 마지막 인자로 넘깁니다.

```bash
# 버전과 빌드 기능 확인 (종료 코드 0)
tracepath -V

# 호출 형태 (Debian Bookworm iputils 20221126 tracepath -h 실측)
tracepath [options] <destination>

# DNS 역조회 없이 경로와 PMTU 추적 (기본 경로와 PMTU 추적)
tracepath -n 198.51.100.2

# 호스트 이름과 IP 주소 함께 출력 (이름과 IP 병기 출력)
tracepath -b 198.51.100.2

# 초기 패킷 길이를 지정해 특정 경계만 시험 (초기 패킷 크기 지정)
tracepath \
  -n \
  -l 1400 \
  198.51.100.2

# 최대 홉 수와 시작 목적지 포트 지정 (최대 홉과 포트 지정)
tracepath \
  -n \
  -m 1 \
  -p 50000 \
  198.51.100.2

# IPv4 또는 IPv6 주소 패밀리 고정 (IPv4와 IPv6 고정 추적)
tracepath -4 -n 198.51.100.2
tracepath -6 -n 2001:db8:2::2
```

### 옵션과 기본값

> 옵션은 8개뿐이며 소문자 `-v` 는 없고 버전 확인은 대문자 `-V` 입니다.[^src]

```bash
# 옵션          기본값          동작 (iputils 20221126 tracepath -h 및 tracepath.c 기준)
# -4            미지정(자동)    IPv4 만 사용 (-6 과 동시 지정 시 종료 코드 2)
# -6            미지정(자동)    IPv6 만 사용 (-4 와 동시 지정 시 종료 코드 2)
# -n            해석 수행       IP 역조회를 생략하고 숫자 IP 주소만 출력
# -b            비활성          호스트 이름과 괄호 안 IP 주소를 함께 출력
# -l <length>   65535 / 128000  초기 패킷 길이 바이트 (IPv4 65535, IPv6 128000)
# -m <hops>     30              최대 홉 수(TTL 상한, 허용 범위 0~255)
# -p <port>     44444           시작 UDP 목적지 포트 (허용 범위 0~65535)
# -V            없음            버전과 빌드 옵션을 stdout 에 출력하고 종료 코드 0
```

매뉴얼(`tracepath(8)`)은 무작위 포트를 언급합니다. 그러나 `20221126` 구현은 `DEFAULT_BASEPORT = 44444` 에서 시작합니다.[^src][^man]

**TTL**(Time To Live)은 패킷의 최대 홉 수 제한 값입니다. 구형 표기인 `destination/port` 문법도 그대로 동작합니다.

### 출력 필드 해석

> 각 행은 프로브 TTL, 응답 노드, 비대칭 힌트, **RTT**(왕복 시간, Round-Trip Time), 상태 키워드 순서로 구성됩니다.[^man][^src]

```bash
# 출력 토큰                   뜻
# 1:                          송신 TTL 이 응답 정보로 확인된 홉 번호
# 1?:                         송신 TTL 을 직접 얻지 못해 현재 ctl->ttl 로 추정한 홉 번호
# [LOCALHOST]                 패킷이 망으로 나가지 않고 로컬 커널 송신 단계에서 거부됨
# asymm <N>                   Time Exceeded 응답 TTL 로 역산한 반환 홉 수 N (순방향과 다를 때)
# pmtu <N>                    로컬 또는 중간 라우터 오류로 갱신된 경로 MTU 바이트 수
# reached                     목적지 UDP 포트 닫힘 응답(ECONNREFUSED) 수신 완료
# no reply                    1초 대기 3회 시도 동안 응답 없음 (홉당 약 3초 소요)
# Too many hops: pmtu <N>     최대 홉(-m)까지 목적지 미도달
# Resume: pmtu <N> ...        최종 요약 (도달 시 hops <송신> back <추정 반환> 병기)
# !H · !N · !A                호스트 도달 불가 · 망 도달 불가 · 접근 거부(EACCES)
# !P                          EPROTO 수신 시 출력 (Linux ICMP Code 2 는 NET ERROR 출력)
```

`tracepath(8)` 매뉴얼은 `asymm` 옆 숫자를 순방향과 반환 홉의 차이라고 설명합니다(오타로 `async` 표기).[^man] 실제 `tracepath.c` 는 차이가 아니라 역산한 반환 홉 수(`rethops`) 자체를 출력합니다.[^src]



## 종료 코드

> 정상 추적 완료뿐 아니라 `no reply` 나 `Too many hops` 로 끝나도 종료 코드는 `0` 입니다.[^src]

```bash
# 0    추적 완료 (-V, -m 0, no reply, Too many hops, NET ERROR 포함)
# 1    이름 해석 실패, 소켓 오류, 인자 범위 초과 (-l 28, -m 256, -p 70000 등)
# 2    -4 와 -6 동시 지정
# 255  -h 도움말, 알 수 없는 옵션(-Z, -v), 목적지 인자 누락 (usage() 의 exit(-1))

# 알 수 없는 옵션과 도움말 (usage() 경로, 실측)
tracepath -h >/dev/null 2>&1; echo $?                     # 255
tracepath -Z 198.51.100.2 >/dev/null 2>&1; echo $?        # 255
tracepath -v 198.51.100.2 >/dev/null 2>&1; echo $?        # 255

# -4 와 -6 동시 지정 (실측)
tracepath -4 -6 198.51.100.2 >/dev/null 2>&1; echo $?     # 2

# 오버헤드 이하 패킷 길이(IPv4 28, IPv6 48)와 범위 초과 인자 (실측)
tracepath -n -l 28 198.51.100.2 2>&1; echo "rc=$?"
tracepath -6 -n -l 48 2001:db8:2::2 2>&1; echo "rc=$?"
tracepath -n -m 256 198.51.100.2 2>&1; echo "rc=$?"
tracepath -n -p 70000 198.51.100.2 2>&1; echo "rc=$?"
tracepath -n nonexistent.invalid 2>&1; echo "rc=$?"
```

```bash
# 결과 (Debian 12 · iputils 20221126 — DNS 가 없는 망에서는 Temporary failure in name resolution)
tracepath: pktlen must be within: 28 < value <= 2147483647
rc=1
tracepath: pktlen must be within: 48 < value <= 2147483647
rc=1
tracepath: invalid argument: '256': out of range: 0 <= value <= 255
rc=1
tracepath: invalid argument: '70000': out of range: 0 <= value <= 65535
rc=1
tracepath: nonexistent.invalid: Name or service not known
rc=1
```

자동화 스크립트에서 종료 코드 `0` 만 보면 블랙홀 실패를 성공으로 오판합니다. 성공 여부는 출력 마지막 줄에 `reached` 가 찍혔는지와 `Resume: pmtu` 값으로 판정합니다.



## 유스케이스

### 실습 준비

> 아래 스크립트는 3개 네트워크 네임스페이스(`client`, `router`, `server`)로 MTU 1500 에서 1400 으로 좁아지는 라우터 경로를 만듭니다.

실행 환경은 `--privileged` 권한의 Debian 12.15 컨테이너입니다. `iputils-tracepath`, `iproute2 6.1.0-3`, `iptables 1.8.9-2 (nf_tables)`, `procps 2:4.0.2-3`(`sysctl` 제공)을 설치했습니다. 여기서 만든 토폴로지는 「기본 경로와 PMTU 추적」부터 여러 곳에서 씁니다.

```bash
# client(MTU 1500) - router(1500/1400) - server(MTU 1400) 네임스페이스 구성
for ns in client router server; do ip netns del "$ns" 2>/dev/null || true; done
ip netns add client
ip netns add router
ip netns add server

# 두 개의 veth 쌍 생성 및 네임스페이스 배치
ip link add veth-c type veth peer name veth-r1
ip link add veth-r2 type veth peer name veth-s
ip link set veth-c netns client
ip link set veth-r1 netns router
ip link set veth-r2 netns router
ip link set veth-s netns server

# 루프백 활성화
for ns in client router server; do ip netns exec "$ns" ip link set lo up; done

# client IPv4·IPv6 주소와 기본 경로 (MTU 1500)
ip netns exec client ip addr add 192.0.2.2/24 dev veth-c
ip netns exec client ip -6 addr add 2001:db8:1::2/64 dev veth-c nodad
ip netns exec client ip link set veth-c up
ip netns exec client ip route add default via 192.0.2.1 dev veth-c
ip netns exec client ip -6 route add default via 2001:db8:1::1 dev veth-c

# router 설정: server 측 veth-r2 MTU 를 1400 으로 낮추고 포워딩 활성화
ip netns exec router ip addr add 192.0.2.1/24 dev veth-r1
ip netns exec router ip -6 addr add 2001:db8:1::1/64 dev veth-r1 nodad
ip netns exec router ip link set veth-r1 up
ip netns exec router ip addr add 198.51.100.1/24 dev veth-r2
ip netns exec router ip -6 addr add 2001:db8:2::1/64 dev veth-r2 nodad
ip netns exec router ip link set veth-r2 mtu 1400 up
ip netns exec router sysctl -qw net.ipv4.ip_forward=1
ip netns exec router sysctl -qw net.ipv6.conf.all.forwarding=1

# server IPv4·IPv6 주소와 기본 경로 (MTU 1400)
ip netns exec server ip addr add 198.51.100.2/24 dev veth-s
ip netns exec server ip -6 addr add 2001:db8:2::2/64 dev veth-s nodad
ip netns exec server ip link set veth-s mtu 1400 up
ip netns exec server ip route add default via 198.51.100.1 dev veth-s
ip netns exec server ip -6 route add default via 2001:db8:2::1 dev veth-s

# -b 와 이름 해석 실험용 /etc/hosts 항목 추가
grep -q "198.51.100.2" /etc/hosts || \
  printf "192.0.2.1 router.example\n198.51.100.2 server.example\n" >> /etc/hosts
```

### 기본 경로와 PMTU 추적

> 일반 사용자(`nobody`) 권한으로 `-n` 을 붙여 DNS 역조회 없이 경로와 MTU 감소를 한 번에 확인합니다.

```bash
# ping_group_range 비활성(1 0) 상태에서도 비권한 실행 확인 (실측)
ip netns exec client cat /proc/sys/net/ipv4/ping_group_range    # 1	0

# 경로 캐시를 비우고 비권한 사용자로 IPv4 경로·PMTU 추적 (실측)
#   -n   IP 역조회 생략 (숫자 IP 주소만 출력)
ip netns exec client ip route flush cache
ip netns exec client su -s /bin/sh nobody -c "tracepath -n 198.51.100.2"
```

```bash
# 결과 (Debian 12 · iputils 20221126)
 1?: [LOCALHOST]                      pmtu 1500
 1:  192.0.2.1                                             0.193ms 
 1:  192.0.2.1                                             0.007ms 
 2:  192.0.2.1                                             0.006ms pmtu 1400
 2:  198.51.100.2                                          0.086ms reached
     Resume: pmtu 1400 hops 2 back 2 
```

첫 줄은 기본 `65535` 바이트가 로컬 송신 인터페이스(`veth-c`, MTU `1500`)를 넘어 줄어든 결과입니다. 2번 홉의 `pmtu 1400` 은 `router` 가 보낸 ICMP Type 3 Code 4 응답입니다. 이 오류의 이름은 `Fragmentation Needed` 입니다.[^rfc1191]

`1: 192.0.2.1` 이 두 번 찍힙니다. `main()` 루프가 `ctl.mtu` 변경을 보고 같은 TTL 을 한 번 더 시도하기 때문입니다.[^src]

### 이름과 IP 병기 출력

> 기본 출력은 호스트 이름만 표시하며, IP 와 이름을 함께 보려면 `-b` 를 붙입니다.

```bash
# 기본 이름 해석 실행과 -b 병기 실행 비교 (실측)
#   -b   호스트 이름과 괄호 안 IP 주소를 함께 출력
ip netns exec client ip route flush cache
ip netns exec client tracepath server.example

ip netns exec client ip route flush cache
ip netns exec client tracepath -b 198.51.100.2
```

```bash
# 결과 (Debian 12 · iputils 20221126)
 1?: [LOCALHOST]                      pmtu 1500
 1:  router.example                                        0.101ms 
 1:  router.example                                        0.010ms 
 2:  router.example                                        0.004ms pmtu 1400
 2:  server.example                                        0.062ms reached
     Resume: pmtu 1400 hops 2 back 2 
 1?: [LOCALHOST]                      pmtu 1500
 1:  router.example (192.0.2.1)                            0.019ms 
 1:  router.example (192.0.2.1)                            0.005ms 
 2:  router.example (192.0.2.1)                            0.002ms pmtu 1400
 2:  server.example (198.51.100.2)                         0.008ms reached
     Resume: pmtu 1400 hops 2 back 2 
```

폐쇄망이나 역방향 DNS 가 비어 있는 구간에서는 이름 조회가 홉마다 대기 시간을 늘리므로 `-n` 을 기본으로 붙입니다.

### 초기 패킷 크기 지정

> `-l` 로 초기 패킷 길이를 직접 주면 특정 바이트 경계가 어느 홉에서 거부되는지 바로 가릅니다.

```bash
# 캐시 초기화 후 1400B(통과)와 1401B(2번 홉에서 pmtu 1400 감소) 비교 (실측)
#   -l   초기 UDP·IP 전체 패킷 길이 바이트 (IPv4 최소 29, IPv6 최소 49, 0 은 기본값 복귀)
ip netns exec client ip route flush cache
ip netns exec client tracepath -n -l 1400 198.51.100.2

ip netns exec client ip route flush cache
ip netns exec client tracepath -n -l 1401 198.51.100.2
```

```bash
# 결과 (Debian 12 · iputils 20221126)
 1:  192.0.2.1                                             0.193ms 
 2:  198.51.100.2                                          0.053ms reached
     Resume: pmtu 1400 hops 2 back 2 
 1:  192.0.2.1                                             0.076ms 
 2:  192.0.2.1                                             0.009ms pmtu 1400
 2:  198.51.100.2                                          0.028ms reached
     Resume: pmtu 1400 hops 2 back 2 
```

`-l 1400` 과 `-l 1401` 모두 로컬 MTU `1500` 이하라 `1?: [LOCALHOST]` 줄이 나오지 않습니다. 최소 경계값인 IPv4 `-l 29`(헤더 28B 초과)와 IPv6 `-l 49`(헤더 48B 초과)도 그대로 동작합니다.

```bash
# IPv4 와 IPv6 최소 허용 길이 실측
ip netns exec client tracepath -n -l 29 198.51.100.2
ip netns exec client tracepath -6 -n -l 49 2001:db8:2::2
```

```bash
# 결과 (Debian 12 · iputils 20221126)
 1:  192.0.2.1                                             0.170ms 
 2:  198.51.100.2                                          0.193ms reached
     Resume: pmtu 29 hops 2 back 2 
 1:  2001:db8:1::1                                         0.186ms 
 2:  2001:db8:2::2                                         0.053ms reached
     Resume: pmtu 49 hops 2 back 2 
```

### 최대 홉과 포트 지정

> `-m` 으로 탐색 홉 상한을 줄여 대기 시간을 아끼고, `-p` 로 시작 UDP 목적지 포트를 바꿉니다.

```bash
# 최대 1홉으로 제한해 1번 홉까지만 확인 (실측)
#   -m   최대 홉 수 상한 (기본 30, 범위 0~255)
ip netns exec client ip route flush cache
ip netns exec client tracepath \
  -n \
  -m 1 \
  198.51.100.2
```

```bash
# 결과 (Debian 12 · iputils 20221126)
 1?: [LOCALHOST]                      pmtu 1500
 1:  192.0.2.1                                             0.037ms 
 1:  192.0.2.1                                             0.004ms 
     Too many hops: pmtu 1500
     Resume: pmtu 1500 
```

`-p` 로 준 포트는 고정되지 않고 프로브마다 `1` 씩 증가합니다(`hisptr` 슬롯 64개 순환).[^src] `router` 의 `FORWARD` 카운터로 2번 홉(두 번째 프로브)에 도착한 목적지 포트를 확인할 수 있습니다.

```bash
# router 에서 50000·50001·44445 카운터 등록 후 -p 50000 과 기본값 비교 (실측)
#   -p   시작 UDP 목적지 포트 (기본 44444, 프로브마다 1씩 증가)
ip netns exec router iptables -F FORWARD
ip netns exec router iptables -Z FORWARD
ip netns exec router iptables -A FORWARD -p udp --dport 50000 -j ACCEPT
ip netns exec router iptables -A FORWARD -p udp --dport 50001 -j ACCEPT
ip netns exec router iptables -A FORWARD -p udp --dport 44445 -j ACCEPT
ip netns exec client tracepath \
  -n \
  -l 1400 \
  -p 50000 \
  198.51.100.2 >/dev/null
ip netns exec router iptables -L FORWARD -n -v -x

# -p 생략 시 기본 포트(44444)에서 시작해 2번 홉이 44445 로 도착 (실측)
ip netns exec router iptables -Z FORWARD
ip netns exec client tracepath \
  -n \
  -l 1400 \
  198.51.100.2 >/dev/null
ip netns exec router iptables -L FORWARD -n -v -x
ip netns exec router iptables -F FORWARD
```

```bash
# 결과 (Debian 12 · iptables 1.8.9 nf_tables)
Chain FORWARD (policy ACCEPT 1 packets, 576 bytes)
    pkts      bytes target     prot opt in     out     source               destination         
       0        0 ACCEPT     17   --  *      *       0.0.0.0/0            0.0.0.0/0            udp dpt:50000
       1     1400 ACCEPT     17   --  *      *       0.0.0.0/0            0.0.0.0/0            udp dpt:50001
       0        0 ACCEPT     17   --  *      *       0.0.0.0/0            0.0.0.0/0            udp dpt:44445
Chain FORWARD (policy ACCEPT 1 packets, 576 bytes)
    pkts      bytes target     prot opt in     out     source               destination         
       0        0 ACCEPT     17   --  *      *       0.0.0.0/0            0.0.0.0/0            udp dpt:50000
       0        0 ACCEPT     17   --  *      *       0.0.0.0/0            0.0.0.0/0            udp dpt:50001
       1     1400 ACCEPT     17   --  *      *       0.0.0.0/0            0.0.0.0/0            udp dpt:44445
```

1번 홉 프로브(`50000` 또는 `44444`)는 `router` 에서 TTL 이 만료되어 `FORWARD` 를 지나지 않습니다. 두 번째 프로브만 `50001` 과 `44445` 규칙에 각각 `1` 패킷(`1400` 바이트)으로 집계되었습니다.

### IPv4와 IPv6 고정 추적

> 듀얼 스택 호스트 이름이 있을 때 `-4` 나 `-6` 으로 프로토콜을 고정하며, 별도 `tracepath6` 바이너리는 Debian 12 에 설치되지 않습니다.

```bash
# IPv4 와 IPv6 경로·PMTU 각각 고정 추적 (실측)
#   -4   IPv4 만 사용
#   -6   IPv6 만 사용 (Packet Too Big 기반 PMTU 발견)
ip netns exec client ip route flush cache
ip netns exec client tracepath -4 -n 198.51.100.2

ip netns exec client ip -6 route flush cache
ip netns exec client tracepath -6 -n 2001:db8:2::2
```

```bash
# 결과 (Debian 12 · iputils 20221126)
 1?: [LOCALHOST]                      pmtu 1500
 1:  192.0.2.1                                             0.035ms 
 1:  192.0.2.1                                             0.007ms 
 2:  192.0.2.1                                             0.014ms pmtu 1400
 2:  198.51.100.2                                          0.009ms reached
     Resume: pmtu 1400 hops 2 back 2 
 1?: [LOCALHOST]                        0.024ms pmtu 1500
 1:  2001:db8:1::1                                         0.059ms 
 1:  2001:db8:1::1                                         0.004ms 
 2:  2001:db8:1::1                                         0.003ms pmtu 1400
 2:  2001:db8:2::2                                         0.010ms reached
     Resume: pmtu 1400 hops 2 back 2 
```

IPv6 도 `router` 의 ICMPv6 Type 2(`Packet Too Big`)를 받아 `pmtu 1400` 으로 줄입니다.[^rfc8201]

### PMTU 블랙홀 재현

> 중간 장비가 ICMP `Fragmentation Needed`(Type 3 Code 4)를 버리면 `tracepath` 는 좁은 구간 이후 모든 홉에서 `no reply` 로 멈춥니다.

**PMTU 블랙홀**은 큰 패킷이 경로 MTU 를 초과해 버려졌지만 오류 알림이 발신자에 닿지 않아 통신이 조용히 멎는 상태입니다. `router` 의 `OUTPUT` 체인에서 커널이 생성한 오류 패킷을 `DROP` 하면 현상을 그대로 재현할 수 있습니다.

```bash
# router 가 ICMP Type 3 Code 4 를 버리게 설정하고 client 에서 -m 4 로 추적 (실측)
ip netns exec client ip route flush cache
ip netns exec router iptables -F OUTPUT
ip netns exec router iptables \
  -I OUTPUT \
  -p icmp \
  --icmp-type fragmentation-needed \
  -j DROP
ip netns exec client tracepath \
  -n \
  -m 4 \
  198.51.100.2; echo "rc=$?"
ip netns exec router iptables -L OUTPUT -n -v -x
ip netns exec router iptables -F OUTPUT
```

```bash
# 결과 (Debian 12 · iputils 20221126 — 2~4번 홉 각 3회 총 9건 차단, rc=0)
 1?: [LOCALHOST]                      pmtu 1500
 1:  192.0.2.1                                             0.146ms 
 1:  192.0.2.1                                             0.007ms 
 2:  no reply
 3:  no reply
 4:  no reply
     Too many hops: pmtu 1500
     Resume: pmtu 1500 
rc=0
Chain OUTPUT (policy ACCEPT 0 packets, 0 bytes)
    pkts      bytes target     prot opt in     out     source               destination         
       9     5184 DROP       1    --  *      *       0.0.0.0/0            0.0.0.0/0            icmptype 3 code 4
```

IPv6 에서도 `router` 가 ICMPv6 Type 2(`packet-too-big`)를 버리면 같은 `no reply` 정지가 일어납니다.

```bash
# router 가 ICMPv6 Packet Too Big 을 버릴 때의 블랙홀 재현 (실측)
ip netns exec client ip -6 route flush cache
ip netns exec router ip6tables -F OUTPUT
ip netns exec router ip6tables \
  -I OUTPUT \
  -p icmpv6 \
  --icmpv6-type packet-too-big \
  -j DROP
ip netns exec client tracepath \
  -6 \
  -n \
  -m 4 \
  2001:db8:2::2; echo "rc=$?"
ip netns exec router ip6tables -L OUTPUT -n -v -x
ip netns exec router ip6tables -F OUTPUT
```

```bash
# 결과 (Debian 12 · iputils 20221126 — 9건×1280B = 11520B 차단)
 1?: [LOCALHOST]                        0.079ms pmtu 1500
 1:  2001:db8:1::1                                         0.044ms 
 1:  2001:db8:1::1                                         0.007ms 
 2:  no reply
 3:  no reply
 4:  no reply
     Too many hops: pmtu 1500
     Resume: pmtu 1500 
rc=0
Chain OUTPUT (policy ACCEPT 0 packets, 0 bytes)
    pkts      bytes target     prot opt in     out     source               destination         
       9    11520 DROP       58   --  *      *       ::/0                 ::/0                 ipv6-icmptype 2
```

IPv4 와 IPv6 모두 `2`~`4` 번 홉이 3회씩 재시도해 정확히 `9` 건이 차단되었습니다. 블랙홀 복구 절차와 `iptables` `TCPMSS` 클램핑은 [무엇을 보려면 무엇을 치는가](../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md#경로-mtu-진단-명령-4종-비교)에 있습니다.

### 비대칭 반환 경로 재현

> 반환 패킷이 별도 라우터(`ret`)를 한 홉 더 거쳐 돌아오면 `asymm` 과 `Resume` 의 `back` 값이 순방향보다 크게 찍힙니다.

```bash
# 임시 ret 네임스페이스로 반환 경로만 1홉 늘린 뒤 tracepath 실행 및 원복 (실측)
ip netns add ret
ip link add veth-r3 type veth peer name veth-ret1
ip link add veth-ret2 type veth peer name veth-c2
ip link set veth-r3 netns router
ip link set veth-ret1 netns ret
ip link set veth-ret2 netns ret
ip link set veth-c2 netns client
ip netns exec ret ip link set lo up
ip netns exec router ip addr add 203.0.113.1/24 dev veth-r3
ip netns exec router ip link set veth-r3 up
ip netns exec ret ip addr add 203.0.113.2/24 dev veth-ret1
ip netns exec ret ip link set veth-ret1 up
ip netns exec ret ip addr add 203.0.113.129/25 dev veth-ret2
ip netns exec ret ip link set veth-ret2 up
ip netns exec ret sysctl -qw net.ipv4.ip_forward=1
ip netns exec client ip addr add 203.0.113.130/25 dev veth-c2
ip netns exec client ip link set veth-c2 up

# router 가 client 로 돌려보내는 응답만 ret 경유로 우회, 비대칭 유입 허용 위해 rp_filter 해제
ip netns exec router ip route replace 192.0.2.2/32 via 203.0.113.2 dev veth-r3
ip netns exec ret ip route replace 192.0.2.2/32 via 203.0.113.130 dev veth-ret2
ip netns exec client sysctl -qw net.ipv4.conf.veth-c2.rp_filter=0
ip netns exec client sysctl -qw net.ipv4.conf.all.rp_filter=0
ip netns exec client ip route flush cache
ip netns exec client tracepath -n -l 1400 198.51.100.2

# 임시 비대칭 경로와 ret 네임스페이스 원복
ip netns exec router ip route del 192.0.2.2/32 via 203.0.113.2 dev veth-r3
ip netns exec client sysctl -qw net.ipv4.conf.veth-c2.rp_filter=2
ip netns exec client sysctl -qw net.ipv4.conf.all.rp_filter=2
ip netns exec client ip link del veth-c2
ip netns exec router ip link del veth-r3
ip netns del ret
```

```bash
# 결과 (Debian 12 · iputils 20221126)
 1:  203.0.113.1                                           0.103ms asymm  2 
 2:  198.51.100.2                                          0.042ms reached
     Resume: pmtu 1400 hops 2 back 3 
```

1번 홉의 `asymm  2` 는 홉 수 차이가 아닙니다. 응답 TTL(`63`)로 역산한 반환 홉 수 `2`(`65 - 63`)입니다.[^src] `router` 는 출구(`veth-r3`) 주소를 써서 `203.0.113.1` 로 답했습니다. 목적지 응답은 3홉으로 돌아와 `back 3` 이 찍혔습니다.

### 실습 정리

> 「주의사항과 동작 원리」 실습까지 마친 뒤 실행해 네임스페이스를 지웁니다.

```bash
# 「실습 준비」에서 만든 네임스페이스와 /etc/hosts 추가 항목 삭제
for ns in client router server; do ip netns del "$ns" 2>/dev/null || true; done
grep -vE '^(192\.0\.2\.1 router\.example|198\.51\.100\.2 server\.example)$' /etc/hosts > /tmp/hosts.clean && \
  cat /tmp/hosts.clean > /etc/hosts && \
  rm -f /tmp/hosts.clean
```



## 주의사항과 동작 원리

### 로컬 호스트 줄의 의미

> `1?: [LOCALHOST] pmtu 1500` 은 루프백 장애나 자기 자신으로 가는 루프가 아닙니다.

`tracepath` 는 `-l` 을 생략하면 IPv4 `65535`, IPv6 `128000` 바이트로 첫 프로브를 보냅니다.[^src] 송신 인터페이스 MTU(`1500`)보다 크므로 커널이 패킷을 망으로 내보내지 않고 즉시 오류(`SO_EE_ORIGIN_LOCAL`)로 돌려줍니다. 이때 출력되는 줄이 `1?: [LOCALHOST] pmtu 1500` 이며, 로컬 커널이 알려 준 출구 MTU 를 뜻합니다.[^src][^man]

### 경로 MTU 캐시 잔존

> 한 번 `pmtu 1400` 을 배운 직후 다시 실행하면 2번 홉이 아니라 `1?: [LOCALHOST] pmtu 1400` 으로 바로 찍힙니다.

```bash
# 직전 추적 이후 커널 경로 캐시 확인과 재실행 (실측)
ip netns exec client ip route get 198.51.100.2
ip netns exec client tracepath -n 198.51.100.2
```

```bash
# 결과 (Debian 12 · iputils 20221126 — 캐시 만료 전 재실행)
198.51.100.2 via 192.0.2.1 dev veth-c src 192.0.2.2 uid 0 
    cache expires 581sec mtu 1400 
 1?: [LOCALHOST]                      pmtu 1400
 1:  192.0.2.1                                             0.028ms 
 1:  192.0.2.1                                             0.007ms 
 2:  198.51.100.2                                          0.007ms reached
     Resume: pmtu 1400 hops 2 back 2 
```

`router` 의 링크 MTU 를 원복한 뒤에도 캐시(`expires 581sec`)가 만료되기 전에는 `pmtu 1400` 이 남아 있습니다. 바뀐 구간을 즉시 다시 검증할 때는 `ip route flush cache` 로 캐시를 먼저 비운 뒤 실행합니다.

### 거부 신호와 오류 매핑

> Linux 커널의 ICMP `errno` 변환 때문에 방화벽 관리 차단(Code 13)이 `!H` 로 보이고 프로토콜 도달 불가(Code 2)는 `NET ERROR` 로 끝납니다.

```bash
# router FORWARD REJECT 유형별 tracepath 출력 대조 (실측)
for rtype in icmp-host-unreachable icmp-net-unreachable icmp-proto-unreachable icmp-admin-prohibited; do
  echo "--- $rtype ---"
  ip netns exec client ip route flush cache
  ip netns exec router iptables -F FORWARD
  ip netns exec router iptables \
    -I FORWARD \
    -d 198.51.100.2 \
    -p udp \
    -j REJECT \
    --reject-with "$rtype"
  ip netns exec client tracepath -n -l 1400 198.51.100.2 2>&1
done
ip netns exec router iptables -F FORWARD
```

```bash
# 결과 (Debian 12 · iputils 20221126 — icmp-proto-unreachable 의 NET ERROR 는 stderr)
--- icmp-host-unreachable ---
 1:  192.0.2.1                                             0.070ms 
 2:  192.0.2.1                                             0.015ms !H
     Resume: pmtu 1400 
--- icmp-net-unreachable ---
 1:  192.0.2.1                                             0.049ms 
 2:  192.0.2.1                                             0.095ms !N
     Resume: pmtu 1400 
--- icmp-proto-unreachable ---
 1:  192.0.2.1                                             0.225ms 
 2:  192.0.2.1                                             0.089ms 
tracepath: NET ERROR: Protocol not available
     Resume: pmtu 1400 
--- icmp-admin-prohibited ---
 1:  192.0.2.1                                             0.059ms 
 2:  192.0.2.1                                             0.320ms !H
     Resume: pmtu 1400 
```

`tracepath.c` 는 `EACCES` 일 때만 `!A` 를, `EPROTO` 일 때만 `!P` 를 찍습니다.[^src] Linux 커널은 Code 13 을 `EHOSTUNREACH` 로, Code 2 를 `ENOPROTOOPT` 로 변환합니다. 그래서 방화벽 정책 차단이 `!H` 로 섞이므로 `traceroute` 의 `!X` 와 구분해서 읽어야 합니다([TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)).

### UDP 고정과 macOS 미지원

> `tracepath` 는 UDP 프로브만 보내며 Linux 전용이므로, TCP 포트 **ACL**(Access Control List, 허용·차단 규칙) 진단이나 macOS 환경에서는 다른 도구를 씁니다.

UDP 고번대 포트(`44444` 이상)를 막는 방화벽 구간에서는 대상 서버에 닿아도 마지막 홉이 `no reply` 로 끝납니다. TCP `443` 같은 특정 서비스 포트의 차단 지점은 `traceroute -T -p 443` 으로 확인합니다([traceroute 참조 시트](./traceroute.md)).

macOS 는 Linux 의 `MSG_ERRQUEUE` 오류 큐 API 가 없어 `tracepath` 를 제공하지 않습니다. macOS 에서 경로 MTU 한계를 시험할 때는 `ping -D -s <크기>` 를 씁니다([ping 참조 시트](./ping.md)).



## 관련 문서

> 경로 추적, 연속 손실 측정, MTU 진단 절차를 함께 봅니다.

- [traceroute 참조 시트](./traceroute.md) — TCP SYN(`-T`), ICMP(`-I`), 고정 포트 UDP(`-U`) 기반 홉 추적
- [ping 참조 시트](./ping.md) — DF 비트(`-M do`·macOS `-D`)로 단일 패킷 크기 경계 시험
- [mtr 참조 시트](./mtr.md) — 연속 프로브로 홉별 손실률과 ICMP 속도 제한 판독
- [무엇을 보려면 무엇을 치는가](../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md) — `ping`·`tracepath`·`ip route get`·`ss -tin` 기반 PMTUD 진단과 처방
- [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md) — ICMP Type 3 코드 매핑(`EHOSTUNREACH` 겹침)과 TTL 역산 원리



## 참고 자료

> Debian Bookworm 컨테이너 실측, `iputils 20221126` 업스트림 소스·매뉴얼, RFC 문서를 대조했습니다.

- 검증 환경 (Linux): Debian 12.15(`debian:bookworm-slim` `--privileged`). 커널 `7.2.12-orbstack-00394-gbecdd6130068` 입니다.
- 설치 패키지: `iputils-tracepath 3:20221126-1+deb12u1`, `iproute2 6.1.0-3`, `iptables 1.8.9-2 (nf_tables)`, `procps 2:4.0.2-3` 입니다.
- 검증 환경 (macOS): macOS 26.6.2 (25G83) 에서 `tracepath` 미제공 확인
- [Debian Bookworm tracepath(8) — iputils-tracepath 3:20221126-1+deb12u1](https://manpages.debian.org/bookworm/iputils-tracepath/tracepath.8.en.html)
- [iputils 20221126 upstream — tracepath.c](https://github.com/iputils/iputils/blob/20221126/tracepath.c)
- [iputils 20221126 upstream — doc/tracepath.xml](https://github.com/iputils/iputils/blob/20221126/doc/tracepath.xml)
- [RFC 1191 — Path MTU Discovery](https://www.rfc-editor.org/rfc/rfc1191)
- [RFC 8201 — Path MTU Discovery for IP version 6](https://www.rfc-editor.org/rfc/rfc8201)

[^env]: Debian 12.15 컨테이너에서 `/usr/bin/tracepath` 권한(`-rwxr-xr-x`)과 `ping_group_range`(`1 0`) 상태의 `nobody` 무-`root` 실행 확인, macOS 26.6.2 미제공 확인(2026-12-25).
[^src]: `iputils 20221126` `tracepath.c`: 기본값(47–62행), `data_wait` 1초(103–107행), `MSG_ERRQUEUE`·`SO_EE_ORIGIN_LOCAL`·`rethops`·`asymm`·`EPROTO`·`EACCES`(165–340행), `hisptr` 증가(383행), `usage()` `exit(-1)`(414행), `-4`·`-6` 충돌 `error(2, ...)`(459–464행), `strtol_or_err`·`pktlen_error`(474–480·621행), `ctl.mtu != old_mtu` 재시도(591–598행). <https://github.com/iputils/iputils/blob/20221126/tracepath.c>
[^man]: `iputils 20221126` `doc/tracepath.xml` 및 Debian Bookworm `tracepath(8)` — `DESCRIPTION`·`OPTIONS`·`OUTPUT` 항목. <https://manpages.debian.org/bookworm/iputils-tracepath/tracepath.8.en.html>
[^rfc1191]: RFC 1191 — IPv4 Path MTU Discovery 및 ICMP Type 3 Code 4(`Fragmentation Needed and DF Set`) 동작. <https://www.rfc-editor.org/rfc/rfc1191>
[^rfc8201]: RFC 8201 — IPv6 Path MTU Discovery 및 ICMPv6 Type 2(`Packet Too Big`) 동작. <https://www.rfc-editor.org/rfc/rfc8201>
