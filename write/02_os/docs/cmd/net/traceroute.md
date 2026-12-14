---
title: traceroute 참조 시트
tags: [linux, cheatsheet, traceroute, network, routing, acl, cli, reference]
status: draft
source:
  - Linux traceroute(8) by Dmitry Butskoy (https://manpages.debian.org/bookworm/traceroute/traceroute.db.1.en.html)
  - macOS 26.6.2 /usr/sbin/traceroute (Version 1.4a12+Darwin, man traceroute 실측)
  - RFC 792 Internet Control Message Protocol (https://www.rfc-editor.org/rfc/rfc792)
allow:
  - 127.0.0.1 · 192.0.2.0/24 · 198.51.100.0/24 · 203.0.113.0/24  # 루프백 및 RFC 5737 문서용 대역 예시 주소
related:
  - ../README.md
  - ./nc.md
  - ./tcpdump.md
  - ./iptables.md
  - ../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md
updated: 2026-12-14
---

# traceroute 참조 시트

---

> IP 패킷의 TTL 을 1씩 늘려 목적지까지 거치는 홉과 패킷이 막히는 경계를 찾는 `traceroute` 의 사용법을 Linux 와 macOS 구현 차이와 함께 정리합니다.

## 개요

> `traceroute` 는 TTL 을 1부터 올려 보내고 중간 라우터가 돌려주는 ICMP Time Exceeded 응답으로 경로를 추적하는 진단 도구입니다.

리눅스 서버의 주류 구현은 Dmitry Butskoy 판(`traceroute` 패키지)입니다. macOS 는 BSD 파생판(`1.4a12+Darwin`)을 씁니다.[^impl] 두 구현은 TCP 프로브 지정 옵션이 다르므로 실행 전에 버전을 확인합니다.

루프백과 기본 출력은 macOS 26.6.2 `/usr/sbin/traceroute` 에서 실측했습니다. Linux 전용 `-T`(TCP SYN)와 권한 동작은 Linux `traceroute(8)` 매뉴얼을 확인해 적었습니다.[^env]



## 핵심 문법

> 프로브 프로토콜과 홉 제한 옵션을 먼저 주고, 추적할 목적지 호스트나 IP 를 마지막 인자로 넘깁니다.

```bash
# 호출 형태 (macOS /usr/sbin/traceroute)
traceroute [-adDeFInrSvx] [-f first_ttl] [-m max_ttl] [-P proto] [-p port] [-q nqueries] [-w waittime] host [packetlen]

# 호출 형태 (Linux traceroute by Dmitry Butskoy — 미실행, 매뉴얼 기준)
traceroute [-46dFITnreAUDV] [-f first_ttl] [-m max_ttl] [-p port] [-q nqueries] [-w waittime] host [packetlen]

# DNS 역조회 없이 빠르게 홉 확인 (기본 UDP 홉 추적)
traceroute -n -m 15 -q 1 -w 1 127.0.0.1

# Linux 방화벽·ACL 구간 TCP SYN 추적 (TCP SYN 홉 추적)
sudo traceroute -n -T -p 443 -q 1 -w 2 198.51.100.10

# macOS 방화벽·ACL 구간 TCP 추적 (TCP SYN 홉 추적)
sudo traceroute -n -P tcp -p 443 -q 1 -w 2 198.51.100.10

# ICMP Echo 기반 홉 추적 (ICMP Echo 홉 추적)
sudo traceroute -n -I -q 1 -w 1 127.0.0.1
```

### 구현별 옵션 차이

> 같은 목적이라도 Linux 구현과 macOS BSD 구현은 TCP 지정과 대기 시간 단위가 다릅니다.

```bash
# TCP SYN 프로브   Linux: -T -p 443 (root 또는 CAP_NET_RAW 필요)
#                  macOS: -P tcp -p 443 (-T 없음, TCP 프로브는 root 필요)
#
# ICMP Echo 프로브 Linux·macOS 공통: -I (root 또는 CAP_NET_RAW 필요)
#
# 포트 고정        Linux: -T 는 기본으로 -p 포트를 고정해 전송
#                  macOS: -e 를 붙여야 매 프로브마다 포트 번호가 늘어나지 않음
#
# -w 대기 시간     Linux: 정수·소수 또는 세 값(here,near,far) 허용
#                  macOS: 초 단위 양의 정수만 허용
```

구현 차이는 Linux 매뉴얼과 macOS `man traceroute` 기준으로 정리했습니다.[^impl]



## 종료 코드

> 정상 추적 완료 시 `0` 을 돌려주며, 잘못된 인자나 이름 해석 실패 시 구현에 따라 `0` 이 아닌 코드를 냅니다.[^exit-code]

```bash
# Linux traceroute (Dmitry Butskoy)
# 0   추적 완료 (모든 홉이 * 로 끝나도 명령 자체는 0)
# >0  잘못된 옵션, 호스트 이름 해석 실패, 소켓 권한 부족

# macOS /usr/sbin/traceroute (실측)
traceroute -n -m 3 -q 1 -w 1 127.0.0.1 >/dev/null; echo $?    # 0
traceroute -n -m 1 256.256.256.256 2>/dev/null; echo $?       # 1
```



## 유스케이스

### 기본 UDP 홉 추적

> 별도 프로토콜 옵션이 없으면 UDP 고번대 포트(기본 33434부터 증가)로 프로브를 보내 각 홉 IP 와 왕복 시간을 출력합니다.

```bash
# DNS 역조회를 끄고 최대 3홉, 홉당 1회, 대기 1초로 추적 (macOS 실측)
#   -n   IP 를 호스트 이름으로 역조회하지 않고 숫자로만 출력
#   -m   최대 TTL(홉 수) 상한
#   -q   홉당 전송하는 프로브 횟수 (기본 3)
#   -w   응답 대기 시간(초)
traceroute -n -m 3 -q 1 -w 1 127.0.0.1
```

```bash
# 결과
traceroute to 127.0.0.1 (127.0.0.1), 3 hops max, 40 byte packets
 1  127.0.0.1  0.363 ms
```

폐쇄망에서는 사내 역방향 DNS 가 비어 타임아웃으로 홉마다 수 초씩 멈추기 쉬우므로 `-n` 을 기본으로 붙입니다.

### TCP SYN 홉 추적

> 방화벽이 UDP 와 ICMP 를 막고 특정 TCP 포트만 허용할 때는 TCP SYN 프로브로 실제 서비스 경로를 따라갑니다.

```bash
# Linux 서버에서 대상 TCP 443 포트의 차단 지점 추적 (미실행, Linux 매뉴얼 기준)
#   -T   UDP 대신 TCP SYN 패킷으로 프로브 전송 (Linux 전용)
#   -p   목적지 포트 지정 (-T 와 함께 쓰면 포트를 고정)
sudo traceroute -n -T -p 443 -q 1 -w 2 198.51.100.10

# macOS 에서 같은 목적의 고정 포트 TCP 추적 (미실행, 원격 대상용)
#   -P   전송 프로토콜 지정 (tcp·icmp·udp)
#   -e   프로브마다 목적지 포트가 증가하지 않게 고정 (macOS 전용)
sudo traceroute -n -P tcp -e -p 443 -q 1 -w 2 198.51.100.10
```

중간 홉까지 IP 가 찍히다 특정 라우터 뒤부터 전부 `*` 로 끝나면 그 게이트웨이 또는 다음 보안 장비에서 해당 TCP 포트를 `DROP` 하는 상태입니다.

### ICMP Echo 홉 추적

> UDP 고번대 포트가 차단된 망에서 ICMP Echo 허용 구간만 빠르게 확인할 때 `-I` 를 씁니다.

```bash
# ICMP Echo Request 로 홉 추적 (macOS 실측)
#   -I   UDP 대신 ICMP Echo Request 사용
traceroute -n -I -m 1 -q 1 -w 1 127.0.0.1
```

```bash
# 결과
traceroute to 127.0.0.1 (127.0.0.1), 1 hops max, 48 byte packets
 1  127.0.0.1  0.241 ms
```

### 응답 기호 읽기

> 홉 출력 뒤에 붙는 `!` 기호는 단순 타임아웃이 아니라 중간 장비가 명시적으로 거절한 ICMP 오류를 뜻합니다.

```bash
# 대표 응답 기호 (Linux·macOS 매뉴얼 공통)
# *    대기 시간(-w) 안에 응답 없음 (방화벽 DROP 또는 ICMP Time Exceeded 비활성)
# !H   Host Unreachable (대상 호스트 도달 불가)
# !N   Network Unreachable (라우팅 경로 없음)
# !P   Protocol Unreachable (대상 프로토콜 차단)
# !X   Communication Administratively Prohibited (방화벽 ACL 이 ICMP 로 명시 차단)
```



## 주의사항과 동작 원리

### 중간 홉 별표와 실제 차단 오판

> 중간 홉 하나만 `*` 로 비고 다음 홉과 목적지가 정상 응답하면 패킷이 막힌 것이 아니라 그 라우터가 ICMP Time Exceeded 응답을 생략한 상태입니다.

```bash
# 개념 예시 — 2번 홉이 ICMP 생성을 껐지만 3번 홉과 목적지는 정상 도달
#  1  192.0.2.1      0.4 ms
#  2  *
#  3  198.51.100.10  1.2 ms
```

중간 `*` 뒤로 목적지가 응답하면 전달 경로는 정상입니다. 반대로 특정 홉 이후 끝까지 `*` 만 이어지면 패킷이 버려졌거나 반환 경로가 끊긴 상태입니다. 이때는 양단 `tcpdump` 로 확정합니다.[^rfc792]

### 루프백 TCP 프로브 한계

> macOS BSD `traceroute` 는 루프백(`127.0.0.1`)처럼 이더넷 링크 헤더가 없는 인터페이스에서 `-P tcp` 응답을 해석하지 못합니다.

```bash
# macOS 루프백에서 -P tcp 를 실행 (실측)
traceroute -n -P tcp -p 443 -m 1 -q 1 -w 1 127.0.0.1
```

```bash
# 결과 (data link 0 경고 뒤 * 출력)
traceroute to 127.0.0.1 (127.0.0.1), 1 hops max, 40 byte packets
# cannot process TCP packet with data link 0
 1  *
```

실제 라우터를 거치는 외부·사설망 인터페이스를 대상으로 실행해야 TCP 응답을 정상 판독합니다.

### 경로 루프와 비대칭 경로 판독

> 같은 홉 주소가 번갈아 반복되면 경로 루프이고 비대칭 경로는 반대편에서 다시 추적해야 드러납니다.

```bash
# 개념 예시 — 두 라우터 사이를 오가며 최대 홉(-m)까지 같은 주소가 반복
#  2  198.51.100.1  1.1 ms
#  3  198.51.100.2  1.4 ms
#  4  198.51.100.1  1.8 ms
#  5  198.51.100.2  2.1 ms

# 양단 경로 확인 (미실행, Linux 원격 양단 확인용)
ip route get 203.0.113.10                   # 발신 서버에서 목적지로 나가는 다음 홉·인터페이스 조회
traceroute -n -m 15 -q 1 -w 1 192.0.2.10    # 목적지 서버에서 발신지(192.0.2.10)로 역방향 추적
```

두 라우터의 경로표가 서로를 다음 홉으로 가리키면 패킷이 두 장비 사이를 맴돌다 TTL 이 `0` 에 닿아 버려집니다. `traceroute` 출력에서는 같은 홉 주소 쌍이 최대 홉 수(`-m`)에 이를 때까지 번갈아 찍힙니다. IP TTL 감소와 ICMP Time Exceeded(Type 11) 원리는 [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)에 정리되어 있습니다.

`traceroute` 는 발신지에서 목적지로 가는 길의 라우터가 보낸 ICMP 응답만 표시합니다. 응답 패킷이 돌아오는 길은 이 출력에 나타나지 않습니다. 가는 길과 오는 길이 다른 비대칭 경로(asymmetric routing)에서는 반대쪽 지연이 왕복 시간에 섞여 특정 홉 지연이 튈 수 있습니다. 양쪽 경로를 대조하려면 양단 서버에서 `ip route get` 으로 출력 인터페이스를 확인하고 반대편에서도 `traceroute` 를 실행합니다.

연속 프로브로 경로 변화와 손실을 추적하는 방법은 [mtr 참조 시트](./mtr.md)를 참고합니다. 비대칭 경로에서 커널이 반환 패킷을 버리는 `rp_filter` 판정은 [커널이 패킷을 판정하는 층](../../../../08_cloud/book/networking-and-kubernetes/02-02.%EC%BB%A4%EB%84%90%EC%9D%B4%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%ED%8C%90%EC%A0%95%ED%95%98%EB%8A%94%20%EC%B8%B5%20%E2%80%94%20Netfilter%C2%B7Conntrack%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85.md)에서 다룹니다.



## 관련 문서

> 포트 연결 확인, 패킷 캡처, 신규 서버 ACL 진단 절차를 함께 봅니다.

- [nc 참조 시트](./nc.md) — 목적지 TCP·UDP 포트 열림 확인과 임시 리스너 열기
- [tcpdump 참조 시트](./tcpdump.md) — 양단 서버에서 SYN·RST 패킷 송수신 직접 확인
- [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md) — `nc`·`traceroute`·`tcpdump` 를 묶은 ACL 진단 순서



## 참고 자료

> macOS 실측과 Linux 매뉴얼·RFC 원문을 기준으로 작성했습니다.

- 검증 환경: macOS 26.6.2 `/usr/sbin/traceroute` (`Version 1.4a12+Darwin`)
- [Linux traceroute(8) — Debian Bookworm](https://manpages.debian.org/bookworm/traceroute/traceroute.db.1.en.html)
- [RFC 792 — Internet Control Message Protocol](https://www.rfc-editor.org/rfc/rfc792)

[^impl]: Debian Bookworm `traceroute(8)`(Dmitry Butskoy) 는 `-T` 를 TCP SYN 프로브로 정의하며, macOS `man traceroute`(1.4a12+Darwin) 는 `-P proto` 와 `-e`(고정 포트)를 제공합니다.
[^env]: macOS 26.6.2 로컬 실행 결과와 Linux `traceroute(8)` 매뉴얼 대조 기준(2026-12-14).
[^exit-code]: Linux `traceroute(8)` 및 macOS 26.6.2 실측 결과 기준.
[^rfc792]: RFC 792, Time Exceeded Message(Type 11) 및 Destination Unreachable Message(Type 3) 정의. <https://www.rfc-editor.org/rfc/rfc792>
