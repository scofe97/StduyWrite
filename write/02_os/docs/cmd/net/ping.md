---
title: ping 참조 시트
tags: [linux, cheatsheet, network, icmp, cli, reference]
status: draft
source:
  - Debian Bookworm ping(8) — iputils-ping 3:20221126-1+deb12u1 (https://manpages.debian.org/bookworm/iputils-ping/ping.8.en.html)
  - iputils 20221126 upstream ping/ping.c · iputils_common.c (https://github.com/iputils/iputils/blob/20221126/ping/ping.c)
  - macOS 26.6.2 (25G83) /sbin/ping · /sbin/ping6 (man ping · man ping6 · sysexits.h 실측)
  - RFC 792 Internet Control Message Protocol (https://www.rfc-editor.org/rfc/rfc792)
allow:
  - 127.0.0.1 · 127.0.0.2 · 192.0.2.1 · 192.0.2.2 · 192.0.2.10 · 198.51.100.1 · ::1 · 2001:db8:1::1 · 2001:db8:1::2  # 루프백 및 RFC 5737·RFC 3849 문서용 예시 주소
related:
  - ../README.md
  - ./traceroute.md
  - ./mtr.md
  - ./nc.md
  - ./ss.md
  - ./tcpdump.md
  - ../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md
  - ../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md
  - ../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md
updated: 2026-12-25
---

# ping 참조 시트

---

> ICMP Echo 로 호스트 도달 여부, 왕복 지연(RTT), 패킷 손실, 경로 MTU 한계를 시험하는 `ping` 사용법과 Linux·macOS 옵션 차이를 정리합니다.

## 개요

> 대상 호스트에 Echo Request 를 보내 돌아오는 Echo Reply 로 네트워크 도달성과 왕복 시간을 잽니다.

ICMP(Internet Control Message Protocol)는 IP 계층의 오류 보고와 진단 메시지를 운반하는 프로토콜입니다.[^rfc792] Linux 배포판은 보통 `iputils-ping` 패키지의 `/usr/bin/ping` 을 씁니다. macOS 는 BSD 파생판인 `/sbin/ping` 과 `/sbin/ping6` 을 제공합니다.[^env]

Linux 는 Debian 12.15(`iputils-ping 3:20221126-1+deb12u1`) 컨테이너에서 실측했습니다. macOS 는 26.6.2 호스트에서 실측했습니다. 컨테이너의 `ping_group_range` 는 `0 2147483647` 입니다. 그래서 일반 사용자 권한의 `SOCK_DGRAM` ICMP 소켓으로도 동작합니다.



## 핵심 문법

> 프로브 횟수·대기·크기·인터페이스 옵션을 먼저 적고 목적지 호스트나 IP 를 마지막 인자로 넘깁니다.

```bash
# 구현·버전 확인 (Linux: 버전 출력 후 종료 코드 0 / macOS: -V 없음)
ping -V

# 호출 형태 (Debian Bookworm iputils 20221126 ping -h 실측)
ping [options] <destination>

# 호출 형태 (macOS 26.6.2 /sbin/ping Usage 실측)
ping [-AaDdfnoQqRrv] [-c count] [-G sweepmaxsize] [-g sweepminsize] [-h sweepincrsize] [-i wait] [-l preload] [-M mask | time] [-m ttl] [-p pattern] [-S src_addr] [-s packetsize] [-t timeout] [-W waittime] [-z tos] host

# 호출 형태 (macOS 26.6.2 /sbin/ping6 Usage 실측)
ping6 [-DdfHmnNoqrRtvwW] [-a addrtype] [-b bufsiz] [-c count] [-g gateway] [-h hoplimit] [-I interface] [-i wait] [-l preload] [-p pattern] [-S sourceaddr] [-s packetsize] [-z tclass] [hops ...] host

# 횟수와 간격을 지정해 RTT·손실 요약 확인 (기본 도달과 RTT·손실 측정)
ping \
  -n \
  -q \
  -c 3 \
  -i 0.2 \
  127.0.0.1

# 발신 인터페이스나 IP 주소 고정 (발신 인터페이스와 주소 지정)
ping \
  -I dummy0 \
  -c 1 \
  -v \
  192.0.2.1

# 단편화 금지(DF)로 IPv4 경로 MTU 한계 시험 (IPv4 경로 MTU 시험)
ping \
  -M do \
  -s 1472 \
  -c 1 \
  127.0.0.2

# IPv6 경로 MTU 한계 시험 (IPv6 경로 MTU 시험)
ping \
  -6 \
  -I dummy0 \
  -M do \
  -s 1452 \
  -c 1 \
  -W 1 \
  2001:db8:1::2
```

### iputils 와 BSD 옵션 차이

> 같은 `-W`·`-t`·`-D`·`-M` 플래그라도 Linux `iputils` 와 macOS BSD 구현은 단위와 뜻이 정반대입니다.

```bash
# 항목              Linux (iputils 20221126)               macOS (BSD /sbin/ping · ping6)
# -W 응답 대기      초 단위 실수 (기본 10초, -W 0 은 무한) 밀리초(ms) 단위 정수
# -t 플래그         IP TTL 설정 (0~255)                    전체 타임아웃(초)
# -m 플래그         fwmark 패킷 태깅                       IP TTL 설정 (기본 net.inet.ip.ttl)
# -D 플래그         줄마다 Unix 타임스탬프 출력            Don't Fragment(DF) 비트 설정
# 타임스탬프 출력   -D                                     --apple-time (Apple 전용)
# -M 플래그         PMTU 전략 (do · dont · want)           ICMP 메시지 (mask · time)
# DF 비트 설정      -M do                                  -D (ping6 도 -D 로 단편화 금지)
# -w 플래그         전체 마감 시간(초)                     ping 에 없음 (-t 사용)
# 발신 주소·NIC     -I <주소|인터페이스|VRF>               유니캐스트 주소는 -S (-I 는 멀티캐스트 전용)
# IPv6 호출         ping -6                                별도 바이너리 /sbin/ping6 (-6 거부)
# icmp_seq 시작값   1 부터 증가                            0 부터 증가
# 응답 통계 표준편차 mdev                                  stddev (ping6 는 std-dev)
# 미응답 종료 코드  1                                      2
```

Linux `iputils` 는 버전 `s20150815` 부터 `ping6` 를 `ping` 으로 통합했습니다.[^iputils-man] macOS 는 IPv4 와 IPv6 바이너리가 여전히 분리되어 있으며 `/sbin/ping -6` 은 종료 코드 `64` 로 실패합니다.



## 종료 코드

> Linux `iputils` 는 미응답을 `1`, 기타 오류를 `2` 로 가릅니다. macOS BSD 는 미응답이 `2` 이고 인자·해석 오류는 `<sysexits.h>` 코드를 돌려줍니다.[^exit-code]

```bash
# Linux (iputils 20221126)
# 0   정상 (응답 1건 이상 수신; -c 와 -w 병행 시 count 건 모두 수신)
# 1   응답 0건, -c·-w 병행 시 count 미달, 또는 숫자 인자 범위 초과 오류
# 2   잘못된 옵션(-Z), -h 도움말, 이름 해석 실패, 없는 인터페이스(-I)

# macOS (BSD /sbin/ping)
# 0   응답 1건 이상 수신 (-c·-t 병행 시 count 미달이어도 1건 이상이면 0)
# 2   전송 성공했으나 응답 0건 또는 sendto: Message too long
# 64  EX_USAGE (잘못된 옵션, -6, -M do, 유니캐스트 -I)
# 68  EX_NOHOST (호스트 이름 해석 실패)

# Linux: 잘못된 옵션, 범위 초과(-s -1), 이름 해석 실패, 없는 인터페이스
ping -Z 127.0.0.1 >/dev/null 2>&1; echo $?                          # 2
ping -c 1 -s -1 127.0.0.1 >/dev/null 2>&1; echo $?                  # 1
ping -c 1 -W 1 nonexistent.invalid >/dev/null 2>&1; echo $?         # 2
ping -I noiface0 -c 1 127.0.0.1 >/dev/null 2>&1; echo $?            # 2

# Linux: -c 3 과 -w 1 병행 시 2건만 돌아오면 1
ping \
  -c 3 \
  -i 0.8 \
  -w 1 \
  127.0.0.1 >/dev/null; echo $?                                     # 1

# macOS: -c 3 과 -t 1 병행 시 2건만 돌아와도 0
/sbin/ping \
  -c 3 \
  -i 0.8 \
  -t 1 \
  127.0.0.1 >/dev/null; echo $?                                     # 0

# macOS: 잘못된 옵션과 이름 해석 실패
/sbin/ping -Z 127.0.0.1 >/dev/null 2>&1; echo $?                    # 64
/sbin/ping -c 1 -W 200 nonexistent.invalid >/dev/null 2>&1; echo $? # 68
```

Linux `iputils 20221126` 은 숫자 범위 검사에 `strtol_or_err` 함수를 씁니다. 이 함수가 `EXIT_FAILURE`(`1`)로 종료해 `-s -1` 같은 범위 초과도 `2` 가 아닌 `1` 을 냅니다.[^iputils-src]



## 유스케이스

### 실습 준비

> 아래 블록을 실행하면 오프라인 환경에서 MTU 1400 경계와 발신 인터페이스 지정을 재현하는 Linux 인터페이스가 준비됩니다.

실행 환경은 `NET_ADMIN` 과 `NET_RAW` 권한을 준 Debian 12.15 컨테이너입니다. `iputils-ping 3:20221126-1+deb12u1` 과 `iproute2 6.1.0-3` 을 설치했습니다. 여기서 만든 인터페이스는 「발신 인터페이스와 주소 지정」부터 여러 곳에서 씁니다.

```bash
# MTU 1400 더미 인터페이스와 IPv4·IPv6 문서용 주소, 루프백 /32 MTU 경로 생성
ip link add dummy0 type dummy
ip link set dummy0 mtu 1400 up
ip addr add 192.0.2.1/24 dev dummy0
ip addr add 192.0.2.10/24 dev dummy0
ip -6 addr add 2001:db8:1::1/64 dev dummy0 nodad
ip route replace local 127.0.0.2/32 dev lo src 127.0.0.1 mtu 1400
```

이 컨테이너 권한에서는 `ip netns add` 가 `/run/netns` 마운트 권한 부족으로 실패합니다. 그래서 `dummy0` 와 루프백 경로로 로컬 MTU 제한을 재현했습니다.

### 기본 도달과 RTT·손실 측정

> 횟수와 간격을 제한해 왕복 지연(RTT) 분포와 패킷 손실률을 출력합니다.

```bash
# 기본 출력으로 0.2초 간격 3회 측정 (Linux 실측)
#   -c   보내고 받을 Echo 횟수 (생략 시 Ctrl+C 까지 무한 전송)
#   -i   패킷 간 전송 간격(초, 실수 허용, 기본 1초; 비특권은 최소 2ms)
ping -c 3 -i 0.2 127.0.0.1
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 127.0.0.1 (127.0.0.1) 56(84) bytes of data.
64 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=1.11 ms
64 bytes from 127.0.0.1: icmp_seq=2 ttl=64 time=0.028 ms
64 bytes from 127.0.0.1: icmp_seq=3 ttl=64 time=0.029 ms

--- 127.0.0.1 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 407ms
rtt min/avg/max/mdev = 0.028/0.388/1.108/0.508 ms
```

`56(84) bytes of data` 에서 `56` 은 ICMP 페이로드 크기입니다. `84` 는 IP 헤더 20B 와 ICMP 헤더 8B 를 더한 전체 길이입니다. `mdev` 는 RTT 의 모집단 표준편차로 값이 클수록 지연 변동(지터)이 큽니다.[^iputils-man]

```bash
# DNS 역조회와 회선별 출력을 생략하고 요약만 출력 (Linux 실측)
#   -n   IP 역조회 생략 (폐쇄망 DNS 대기 방지)
#   -q   요약 줄만 출력 (개별 응답 줄 생략)
ping \
  -n \
  -q \
  -c 3 \
  -i 0.2 \
  127.0.0.1
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 127.0.0.1 (127.0.0.1) 56(84) bytes of data.

--- 127.0.0.1 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 416ms
rtt min/avg/max/mdev = 0.008/0.018/0.026/0.007 ms
```

```bash
# macOS 기본 출력 확인 — icmp_seq=0 시작과 stddev 표기 (macOS 실측)
/sbin/ping -c 3 -i 0.2 127.0.0.1
```

```bash
# 결과 (macOS 26.6.2)
PING 127.0.0.1 (127.0.0.1): 56 data bytes
64 bytes from 127.0.0.1: icmp_seq=0 ttl=64 time=0.061 ms
64 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=0.098 ms
64 bytes from 127.0.0.1: icmp_seq=2 ttl=64 time=0.074 ms

--- 127.0.0.1 ping statistics ---
3 packets transmitted, 3 packets received, 0.0% packet loss
round-trip min/avg/max/stddev = 0.061/0.078/0.098/0.015 ms
```

### 발신 인터페이스와 주소 지정

> 멀티홈 서버나 VRF 환경에서 출발지 NIC 나 IP 주소를 명시해 특정 경로를 시험합니다.

```bash
# 인터페이스 이름으로 발신 NIC 지정 (「실습 준비」의 dummy0 사용, Linux 실측)
#   -I   Linux 는 IP 주소·인터페이스명·VRF 명을 모두 수용
#   -v   소켓 유형과 주소 해석 상세 정보 출력
ping \
  -I dummy0 \
  -c 1 \
  -v \
  192.0.2.1
```

```bash
# 결과 (Debian 12 · iputils 20221126)
ping: sock4.fd: 3 (socktype: SOCK_DGRAM), sock6.fd: 4 (socktype: SOCK_DGRAM), hints.ai_family: AF_UNSPEC

ai->ai_family: AF_INET, ai->ai_canonname: '192.0.2.1'
PING 192.0.2.1 (192.0.2.1) from 192.0.2.1 dummy0: 56(84) bytes of data.
64 bytes from 192.0.2.1: icmp_seq=1 ttl=64 time=0.409 ms

--- 192.0.2.1 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.409/0.409/0.409/0.000 ms
```

```bash
# 같은 dummy0 의 보조 IP(192.0.2.10)를 출발지 주소로 고정 (Linux 실측)
ping \
  -I 192.0.2.10 \
  -c 1 \
  -v \
  192.0.2.1
```

```bash
# 결과 (Debian 12 · iputils 20221126)
ping: sock4.fd: 3 (socktype: SOCK_DGRAM), sock6.fd: 4 (socktype: SOCK_DGRAM), hints.ai_family: AF_UNSPEC

ai->ai_family: AF_INET, ai->ai_canonname: '192.0.2.1'
PING 192.0.2.1 (192.0.2.1) from 192.0.2.10 : 56(84) bytes of data.
64 bytes from 192.0.2.1: icmp_seq=1 ttl=64 time=0.369 ms

--- 192.0.2.1 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.369/0.369/0.369/0.000 ms
```

macOS 에서 유니캐스트 출발지 IP 를 고정할 때는 `-I` 대신 `-S` 를 씁니다.

```bash
# macOS 유니캐스트 출발지 주소 지정 (macOS 실측)
#   -S   유니캐스트 출발지 IP 고정 (macOS 전용, Linux -S 는 SO_SNDBUF)
/sbin/ping \
  -S 127.0.0.1 \
  -c 1 \
  127.0.0.1
```

```bash
# 결과 (macOS 26.6.2)
PING 127.0.0.1 (127.0.0.1) from 127.0.0.1: 56 data bytes
64 bytes from 127.0.0.1: icmp_seq=0 ttl=64 time=0.056 ms

--- 127.0.0.1 ping statistics ---
1 packets transmitted, 1 packets received, 0.0% packet loss
round-trip min/avg/max/stddev = 0.056/0.056/0.056/0.000 ms
```

### 타임스탬프와 프로토콜 고정

> 간헐적 끊김 시점을 로그와 맞추려고 각 응답 줄에 시각을 찍거나 IPv4·IPv6 중 하나를 고정합니다.

```bash
# Linux Unix 타임스탬프(초.마이크로초) 출력 (Linux 실측)
#   -D   각 응답 줄 앞에 Unix epoch 타임스탬프 출력 (Linux 전용)
ping \
  -D \
  -c 2 \
  -i 0.2 \
  127.0.0.1
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 127.0.0.1 (127.0.0.1) 56(84) bytes of data.
[1798181951.602632] 64 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=0.007 ms
[1798181951.808342] 64 bytes from 127.0.0.1: icmp_seq=2 ttl=64 time=0.019 ms

--- 127.0.0.1 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 206ms
rtt min/avg/max/mdev = 0.007/0.013/0.019/0.006 ms
```

```bash
# Linux IPv4·IPv6 명시 고정 (Linux 실측)
#   -4   IPv4 만 사용
#   -6   IPv6 만 사용 (macOS 는 별도 /sbin/ping6 사용)
ping -4 -c 1 127.0.0.1
ping -6 -c 1 ::1
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 127.0.0.1 (127.0.0.1) 56(84) bytes of data.
64 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=0.004 ms

--- 127.0.0.1 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.004/0.004/0.004/0.000 ms
PING ::1(::1) 56 data bytes
64 bytes from ::1: icmp_seq=1 ttl=64 time=1.25 ms

--- ::1 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 1.247/1.247/1.247/0.000 ms
```

```bash
# macOS 시각 출력과 IPv6 호출 (macOS 실측)
/sbin/ping --apple-time -c 1 127.0.0.1
/sbin/ping6 -c 1 ::1
```

```bash
# 결과 (macOS 26.6.2)
PING 127.0.0.1 (127.0.0.1): 56 data bytes
15:59:26.637649 64 bytes from 127.0.0.1: icmp_seq=0 ttl=64 time=0.080 ms

--- 127.0.0.1 ping statistics ---
1 packets transmitted, 1 packets received, 0.0% packet loss
round-trip min/avg/max/stddev = 0.080/0.080/0.080/0.000 ms
PING6(56=40+8+8 bytes) ::1 --> ::1
16 bytes from ::1, icmp_seq=0 hlim=64 time=0.090 ms

--- ::1 ping6 statistics ---
1 packets transmitted, 1 packets received, 0.0% packet loss
round-trip min/avg/max/std-dev = 0.090/0.090/0.090/0.000 ms
```

macOS `ping6` 의 기본 `56` 바이트는 IPv6 40B, ICMPv6 8B, 데이터 8B 의 합입니다. `-s 8` 미만이면 RTT(`time=` 과 요약 줄)가 빠집니다.

### 대기 시간과 미응답 감시

> 응답 없는 대상에서 스크립트가 오래 멈추지 않게 대기 시간(`-W`)과 전체 마감 시간(`-w`)을 제한하고 `-O` 로 누락을 바로 표시합니다.

```bash
# 무응답 대상에서 0.3초 간격 2회 전송하며 미응답 시퀀스 즉시 보고 (Linux 실측)
#   -O   다음 패킷 전송 전까지 응답이 없는 시퀀스를 no answer yet 으로 출력
#   -W   응답이 전혀 없을 때의 패킷 대기 시간(초, 실수 허용; macOS 는 ms 정수)
ping \
  -O \
  -c 2 \
  -W 0.3 \
  -i 0.3 \
  192.0.2.2
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 192.0.2.2 (192.0.2.2) 56(84) bytes of data.
no answer yet for icmp_seq=1

--- 192.0.2.2 ping statistics ---
2 packets transmitted, 0 received, 100% packet loss, time 300ms
```

```bash
# 전체 마감 시간(-w) 1초 안에 3건 수신 요구 → 2건만 와서 종료 코드 1 (Linux 실측)
#   -w   수신 여부와 무관한 전체 마감 시간(초, Linux 전용)
ping \
  -c 3 \
  -i 0.8 \
  -w 1 \
  127.0.0.1
echo "rc=$?"
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 127.0.0.1 (127.0.0.1) 56(84) bytes of data.
64 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=0.070 ms
64 bytes from 127.0.0.1: icmp_seq=2 ttl=64 time=0.035 ms

--- 127.0.0.1 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 852ms
rtt min/avg/max/mdev = 0.035/0.052/0.070/0.017 ms
rc=1
```

Linux `-W` 는 응답이 하나라도 돌아온 뒤에는 `2 × RTT` 를 기준으로 기다립니다.[^iputils-man] 이 예제는 0% 손실이어도 마감 안에 `-c 3` 을 채우지 못해 종료 코드 `1` 로 끝납니다.

### IPv4 경로 MTU 시험

> **DF**(Don't Fragment) 비트를 켜고 IPv4 최대 패킷 1500B(`-s 1472`)를 보내 단편화 없이 지나가는 크기의 경계를 찾습니다.

```bash
# 「실습 준비」의 127.0.0.2(mtu 1400) 경로 속성 확인 (Linux 실측)
ip route get 127.0.0.2
```

```bash
# 결과 (Debian 12 · iproute2 6.1.0)
local 127.0.0.2 dev lo src 127.0.0.1 uid 0 
    cache <local> mtu 1400 
```

```bash
# DF 켜고 1500B(1472+20+8) 및 1401B(1373+20+8) 전송 — MTU 1400 초과 실패 (Linux 실측)
#   -M   PMTU 발견 전략: do(단편화 금지) · want(PMTU 발견+로컬 단편화) · dont(DF 해제)
#   -s   ICMP 페이로드 바이트 수 (기본 56; IPv4 헤더 20B + ICMP 헤더 8B 가 추가됨)
ping \
  -M do \
  -s 1472 \
  -c 1 \
  127.0.0.2

ping \
  -M do \
  -s 1373 \
  -c 1 \
  127.0.0.2
```

```bash
# 결과 (Debian 12 · iputils 20221126 — stderr 는 ping: 줄, 나머지는 stdout)
PING 127.0.0.2 (127.0.0.2) 1472(1500) bytes of data.
ping: local error: message too long, mtu=1400

--- 127.0.0.2 ping statistics ---
1 packets transmitted, 0 received, +1 errors, 100% packet loss, time 0ms

PING 127.0.0.2 (127.0.0.2) 1373(1401) bytes of data.
ping: local error: message too long, mtu=1400

--- 127.0.0.2 ping statistics ---
1 packets transmitted, 0 received, +1 errors, 100% packet loss, time 0ms
```

```bash
# 정확한 경계 1400B(1372+20+8)는 통과, want·dont 는 1500B 도 단편화 통과 (Linux 실측)
ping \
  -M do \
  -s 1372 \
  -c 1 \
  127.0.0.2

ping \
  -M want \
  -s 1472 \
  -c 1 \
  127.0.0.2

ping \
  -M dont \
  -s 1472 \
  -c 1 \
  127.0.0.2
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 127.0.0.2 (127.0.0.2) 1372(1400) bytes of data.
1380 bytes from 127.0.0.2: icmp_seq=1 ttl=64 time=0.054 ms

--- 127.0.0.2 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.054/0.054/0.054/0.000 ms
PING 127.0.0.2 (127.0.0.2) 1472(1500) bytes of data.
1480 bytes from 127.0.0.2: icmp_seq=1 ttl=64 time=0.109 ms

--- 127.0.0.2 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.109/0.109/0.109/0.000 ms
PING 127.0.0.2 (127.0.0.2) 1472(1500) bytes of data.
1480 bytes from 127.0.0.2: icmp_seq=1 ttl=64 time=0.025 ms

--- 127.0.0.2 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.025/0.025/0.025/0.000 ms
```

표준 이더넷 1500B 는 `1472 + 20(IP) + 8(ICMP)` 이고, 경로 MTU 가 1400B 면 최댓값은 `1372` 입니다. PMTUD 블랙홀에서 `tracepath -n`·`ip route get`·`ss -tin` 을 함께 쓰는 절차는 [무엇을 보려면 무엇을 치는가](../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md#경로-mtu-진단-명령-4종-비교)가 정본입니다.

### IPv6 경로 MTU 시험

> IPv6 기본 헤더는 40B 이므로 1500B 프레임 시험은 `-s 1452`(`1452 + 40 + 8`), MTU 1400 경로 한계는 `-s 1352` 입니다.

```bash
# 「실습 준비」의 dummy0(mtu 1400)에서 IPv6 1500B·1401B 초과 시험 (Linux 실측)
ping \
  -6 \
  -I dummy0 \
  -M do \
  -s 1452 \
  -c 1 \
  -W 1 \
  2001:db8:1::2

ping \
  -6 \
  -I dummy0 \
  -M do \
  -s 1353 \
  -c 1 \
  -W 1 \
  2001:db8:1::2
```

```bash
# 결과 (Debian 12 · iputils 20221126 — IPv6 오류 문구는 mtu: 1400)
PING 2001:db8:1::2(2001:db8:1::2) from 2001:db8:1::1 dummy0: 1452 data bytes
ping: local error: message too long, mtu: 1400

--- 2001:db8:1::2 ping statistics ---
1 packets transmitted, 0 received, +1 errors, 100% packet loss, time 0ms

PING 2001:db8:1::2(2001:db8:1::2) from 2001:db8:1::1 dummy0: 1353 data bytes
ping: local error: message too long, mtu: 1400

--- 2001:db8:1::2 ping statistics ---
1 packets transmitted, 0 received, +1 errors, 100% packet loss, time 0ms
```

```bash
# 경계 1400B(1352+40+8)는 로컬 MTU 검사를 통과 (dummy0 는 상대 없음이라 응답은 없음, Linux 실측)
ping \
  -6 \
  -I dummy0 \
  -M do \
  -s 1352 \
  -c 1 \
  -W 0.3 \
  2001:db8:1::2
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 2001:db8:1::2(2001:db8:1::2) from 2001:db8:1::1 dummy0: 1352 data bytes

--- 2001:db8:1::2 ping statistics ---
1 packets transmitted, 0 received, 100% packet loss, time 0ms
```

IPv4 의 로컬 오류는 `mtu=1400` 처럼 등호를 쓰고, IPv6 는 `mtu: 1400` 처럼 콜론을 씁니다. 자동화 스크립트가 오류 문구를 파싱할 때 두 표기를 모두 고려합니다.

### 실습 정리

```bash
# 「실습 준비」에서 만든 루프백 MTU 경로와 dummy0 인터페이스 삭제
ip route del local 127.0.0.2/32 dev lo mtu 1400
ip link del dummy0
```



## 주의사항과 동작 원리

### macOS 핵심 옵션 반전

> Linux 명령을 macOS 에 그대로 붙여 넣으면 `-W`·`-t`·`-D`·`-M`·`-I` 가 오류를 내거나 전혀 다른 동작을 수행합니다.

```bash
# macOS 에서 Linux 옵션을 잘못 쓴 경우 (실측)
/sbin/ping -M do -c 1 127.0.0.1    # ping: invalid message: `d' (rc=64)
/sbin/ping -I lo0 -c 1 127.0.0.1   # ping: invalid multicast interface: `lo0' (rc=64)
/sbin/ping -6 -c 1 ::1             # ping: invalid option -- 6 (rc=64)

# macOS -D 는 타임스탬프가 아닌 DF 비트 — TTL 지정은 -m 사용 (실측)
/sbin/ping \
  -D \
  -c 1 \
  -s 1472 \
  -m 42 \
  127.0.0.1

# macOS -W 1 은 1초가 아니라 1밀리초 (루프백 0.133ms 라 통과, 원격에선 거의 타임아웃)
/sbin/ping -c 1 -W 1 127.0.0.1
```

```bash
# macOS raw 소켓 송신 상한(8192B) 때문에 -s 8184 까지 통과, -s 8185 부터 실패 (macOS 실측)
sysctl net.inet.raw.maxdgram    # net.inet.raw.maxdgram: 8192
/sbin/ping -D -s 8184 -c 1 127.0.0.1 >/dev/null; echo $?     # 0 (8184+8=8192, IP 헤더 20B 미포함)
/sbin/ping -D -s 8185 -c 1 127.0.0.1 2>&1 | grep -m1 sendto    # ping: sendto: Message too long
```

macOS `lo0` 의 MTU 는 `16384` 이지만 `net.inet.raw.maxdgram` 기본값 `8192` 가 먼저 걸립니다. 또한 `-t 1` 을 Linux 처럼 TTL 1 의도로 붙이면 1초 전체 타임아웃으로 동작해 의도와 어긋납니다.[^macos-man]

### ICMP 차단과 서비스 정상 오판

> `ping` 실패는 서비스 장애의 증거가 아니며, 반대로 `ping` 성공도 서비스 포트 개방의 증거가 아닙니다.

방화벽은 ICMP 와 TCP 규칙을 따로 둡니다. ICMP Echo(Type 8·0)만 `DROP` 된 구간에서는 `ping` 이 100% 손실이어도 웹·API 요청이 정상 응답합니다.

반대로 커널이 ICMP Echo 에 답해 `ping` 이 통과해도 애플리케이션이 내려가거나 ACL 이 TCP 포트를 막고 있을 수 있습니다. 서비스 도달성은 `nc`·`ss`·`curl` 로 직접 확인합니다([nc 참조 시트](./nc.md), [ss 참조 시트](./ss.md), [curl 참조 시트](./curl.md)). 진단 채널과 서비스 채널 분리는 [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)에 정리되어 있습니다.

### 응답 지연과 앱 지연의 분리

> `ping` 의 RTT 급증이나 간헐적 손실만으로 애플리케이션 지연을 단정하지 않습니다.

라우터와 서버는 실제 데이터 전달보다 ICMP Echo 응답 생성에 낮은 우선순위와 속도 제한을 둡니다. 컨트롤 플레인 CPU 가 바쁘면 전달 패킷은 정상인데도 `ping` 만 느리거나 빠질 수 있습니다.

경로 혼잡 여부는 `mtr` 로 연속 홉 손실을 비교해 봅니다([mtr 참조 시트](./mtr.md)). 실제 앱·소켓 지연은 `curl`·`ss` 와 양단 `tcpdump` 로 잽니다.

### 페이로드 크기와 RTT 계산

> 64비트 Linux 에서 `-s` 가 16바이트 미만이면 패킷에 `struct timeval` 을 넣을 자리가 없어 RTT 를 계산하지 못합니다.

```bash
# -s 15 는 time= 와 rtt 요약 줄이 사라지고 -s 16 부터 출력됨 (Linux 실측)
ping -c 1 -s 15 127.0.0.1
ping -c 1 -s 16 127.0.0.1
```

```bash
# 결과 (Debian 12 · iputils 20221126)
PING 127.0.0.1 (127.0.0.1) 15(43) bytes of data.
23 bytes from 127.0.0.1: icmp_seq=1 ttl=64

--- 127.0.0.1 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms

PING 127.0.0.1 (127.0.0.1) 16(44) bytes of data.
24 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=0.015 ms

--- 127.0.0.1 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.015/0.015/0.015/0.000 ms
```

Linux `ping(8)` 도 데이터 크기가 `struct timeval` 보다 작으면 RTT 를 출력하지 않는다고 명시합니다.[^iputils-man] IP 옵션이 없을 때 전체 프레임 크기는 IPv4 가 `-s + 28`, IPv6 가 `-s + 48` 입니다.

### DF 초과 두 오류 경로

> DF 초과 실패는 송신 호스트 커널이 바로 막는 `local error` 와 중간 라우터가 돌려주는 `Frag needed` 두 꼴로 나타납니다.

```bash
# 개념 예시 — 중간 라우터(192.0.2.254)가 ICMP Type 3 Code 4 를 반환할 때 (미실행, iputils 20221126 소스 기준)
# From 192.0.2.254 icmp_seq=1 Frag needed and DF set (mtu = 1400)
```

중간 라우터가 좁은 링크를 만나면 ICMP Type 3 Code 4 를 반환합니다. 메시지는 `Frag needed and DF set (mtu = %u)` 꼴입니다. 발신 커널은 이 값을 경로 MTU 캐시에 기록합니다.[^iputils-src]

같은 목적지로 다시 큰 패킷을 보내면 송신 커널이 송신 전에 막습니다. 이때 `ping: local error: message too long, mtu=1400` 이 출력됩니다.

앞선 「IPv4 경로 MTU 시험」에서는 루프백 경로의 `mtu 1400` 을 먼저 지정해 로컬 오류 경로를 직접 재현했습니다. 중간 라우터의 `Frag needed` 응답은 두 홉 이상을 나눈 `ip netns` 또는 별도 라우터 호스트가 필요하므로 미실행(소스 기준)으로 남깁니다.



## 관련 문서

> 경로 MTU 발견, 차단 신호 해석, ACL 진단 절차와 짝 도구를 이어서 봅니다.

- [traceroute 참조 시트](./traceroute.md) — 홉별 TTL 만료 응답 추적과 구현 차이
- [mtr 참조 시트](./mtr.md) — 연속 프로브 기반 홉별 손실률과 ICMP 속도 제한 판독
- [nc 참조 시트](./nc.md) — TCP·UDP 서비스 포트 실제 개방 여부 확인
- [ss 참조 시트](./ss.md) — TCP 소켓의 `mss`·`pmtu` 와 큐 상태 조회
- [tcpdump 참조 시트](./tcpdump.md) — 양단 패킷 캡처로 ICMP·TCP 실제 송수신 확정
- [무엇을 보려면 무엇을 치는가](../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md) — `ping`·`tracepath`·`ip route get`·`ss -tin` 기반 PMTUD 진단
- [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md) — ICMP Type 3 코드(`!F`·`!X`)와 진단·서비스 채널 분리
- [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md) — `ping` 만 보고 ACL 개방을 오판하지 않는 검증 순서



## 참고 자료

> Debian Bookworm 컨테이너 실측, macOS 호스트 실측, 공식 매뉴얼 및 업스트림 소스를 대조했습니다.

- 검증 환경 (Linux): Debian 12.15 (`debian:bookworm-slim` 컨테이너), `iputils-ping 3:20221126-1+deb12u1`, `iproute2 6.1.0-3`
- 검증 환경 (macOS): macOS 26.6.2 (25G83), `/sbin/ping`, `/sbin/ping6`
- [Debian Bookworm ping(8) — iputils-ping 3:20221126-1+deb12u1](https://manpages.debian.org/bookworm/iputils-ping/ping.8.en.html)
- [iputils 20221126 upstream — ping/ping.c](https://github.com/iputils/iputils/blob/20221126/ping/ping.c)
- [RFC 792 — Internet Control Message Protocol](https://www.rfc-editor.org/rfc/rfc792)

[^rfc792]: RFC 792 — ICMP Echo(Type 8)·Echo Reply(Type 0) 및 Destination Unreachable(Type 3) 정의. <https://www.rfc-editor.org/rfc/rfc792>
[^env]: Debian 12.15(`iputils-ping 3:20221126-1+deb12u1`) 컨테이너 및 macOS 26.6.2(25G83) 실측 기준(2026-12-25). Linux 컨테이너는 `ping_group_range` 가 `0 2147483647` 로 설정돼 `SOCK_DGRAM` ICMP 소켓을 사용했습니다.
[^iputils-man]: Debian Bookworm `ping(8)` (`iputils 20221126`) — `-W`·`-w`·`-M`·`-I`·`-D`·`mdev`·`ICMP PACKET DETAILS`·`HISTORY`(`s20150815` 이후 `ping6` 통합). <https://manpages.debian.org/bookworm/iputils-ping/ping.8.en.html>
[^exit-code]: Debian Bookworm `ping(8)` 종료 코드(`0`·`1`·`2`) 및 macOS 26.6.2 `man ping` EXIT STATUS(`0`·`2`·`<sysexits.h>`), `sysexits.h`(`EX_USAGE=64`, `EX_NOHOST=68`).
[^iputils-src]: `iputils 20221126` `iputils_common.c:84`(`strtol_or_err` 가 `EXIT_FAILURE` 로 종료), `ping/ping.c:1234-1236`(`Frag needed and DF set (mtu = %u)`), `ping/ping.c:1418-1419`(`local error: message too long, mtu=%u`). <https://github.com/iputils/iputils/blob/20221126/ping/ping.c>
[^macos-man]: macOS 26.6.2 `man ping`·`man ping6` — `-D`(DF 비트), `-W`(ms), `-t`(초 타임아웃), `-m`(TTL), `-M`(mask|time), `-S`(유니캐스트 출발지), `-I`(멀티캐스트 전용).
