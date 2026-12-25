---
title: ip 참조 시트
tags: [linux, cheatsheet, network, iproute2, cli, reference]
status: draft
source:
  - iproute2 ip(8)·ip-address(8)·ip-link(8)·ip-route(8)·ip-neighbour(8)·ip-netns(8) (iproute2 6.1.0-3, Debian 12.15 컨테이너의 man 원문)
  - https://man7.org/linux/man-pages/man8/ip.8.html
  - https://man7.org/linux/man-pages/man8/ip-address.8.html
  - https://man7.org/linux/man-pages/man8/ip-link.8.html
  - https://man7.org/linux/man-pages/man8/ip-route.8.html
  - https://man7.org/linux/man-pages/man8/ip-neighbour.8.html
  - https://man7.org/linux/man-pages/man8/ip-netns.8.html
allow:
  - 192.0.2.1 · 192.0.2.2 · 192.0.2.99 · 192.0.2.0/24 · 198.51.100.10 · 198.51.100.11 · 198.51.100.0/24 · 203.0.113.1 · 203.0.113.10 · 203.0.113.11 · 203.0.113.12 · 203.0.113.50 · 203.0.113.0/24  # RFC 5737 문서용 대역 예시 주소
  - 192.168.215.1 · 192.168.215.2 · 192.168.215.0/24  # OrbStack Docker 컨테이너 기본 브리지(RFC 1918) 실측 출력 주소
related:
  - ../README.md
  - ./netstat.md
  - ./ss.md
  - ../../network/05-01.L2%20루프·브로드캐스트%20스톰·STP.md
  - ../../network/06-01.호스트%20라우팅·비대칭%20경로와%20상태%20장비.md
  - ../../network/06-02.동적%20라우팅%20운영·OSPF%20인접·BGP%20광고%20사다리.md
updated: 2026-12-25
---

# ip 참조 시트

---

> 리눅스 커널의 인터페이스, IP 주소, 라우팅 테이블, 이웃 캐시, 네트워크 네임스페이스를 한 명령으로 다루는 `ip` 의 실측 사용법을 모았습니다.

## 개요

> `ip` 는 Netlink 소켓으로 커널 네트워크 스택을 조회·변경하는 iproute2 핵심 도구입니다.

옛 `ifconfig`·`route`·`arp` 를 하나로 합친 외부 바이너리입니다(`dpkg -S /bin/ip` 결과 `iproute2: /bin/ip`). 모든 출력은 OrbStack 위 Debian 12.15 `--privileged` 컨테이너에서 실측했습니다. 커널은 `7.2.12-orbstack-00394-gbecdd6130068` 이며 도구는 `iproute2 6.1.0-3`, `iputils-ping`, `jq 1.6` 입니다.

macOS 26.6.2 에는 `ip` 가 기본 설치돼 있지 않습니다(`command -v ip` 빈 출력). 대신 `/sbin/ifconfig` 와 `/sbin/route` 가 있습니다.[^env]



## 핵심 문법

> 전역 옵션으로 출력 형식이나 네임스페이스를 정하고, 객체 이름과 하위 명령으로 대상을 고릅니다.

```bash
# 호출 형태 (ip -h 출력 그대로)
Usage: ip [ OPTIONS ] OBJECT { COMMAND | help }
       ip [ -force ] -batch filename

# 요약 형식으로 주소를 본다 (주소 조회와 임시 설정)
ip -br addr

# IPv4 주소만 자세히 보고 추가·삭제한다 (주소 조회와 임시 설정)
ip -4 addr show dev <인터페이스>
ip addr add <주소/프리픽스> dev <인터페이스>
ip addr del <주소/프리픽스> dev <인터페이스>

# 링크 통계와 상태를 보고 바꾼다 (링크 상태·통계·MTU)
ip -s link show dev <인터페이스>
ip link set dev <인터페이스> mtu <바이트>

# 라우팅 테이블을 보고 실제 선택 경로를 계산한다 (라우팅 조회와 경로 판정)
ip route show
ip route get <목적지>

# 차단용 특수 라우트를 넣는다 (특수 라우트 등록과 확인)
ip route add <blackhole|unreachable|prohibit> <프리픽스>

# ARP/NDP 이웃 캐시와 상태를 다룬다 (이웃 캐시와 ARP 상태)
ip neigh show dev <인터페이스>
ip neigh change <주소> dev <인터페이스> nud <상태>

# JSON 으로 뽑아 jq 로 가공한다 (JSON 출력과 jq 가공)
ip -j addr show dev <인터페이스>

# 네트워크 네임스페이스를 만들고 veth 쌍을 잇는다 (네임스페이스와 veth 격리)
ip netns add <이름>
ip -n <이름> addr show
```

### 객체 약칭과 주요 옵션

> 모든 객체 이름은 고유 접두사까지 줄여 쓸 수 있고, 전역 옵션은 객체 이름 앞에 둡니다.

```bash
# 객체 약칭 (ip(8) DESCRIPTION 기준, 자주 쓰는 것만)
# address    addr, a         IPv4/IPv6 주소 관리
# link       l               네트워크 장치 상태·MTU·통계·가상 장치 생성
# route      r               커널 라우팅 테이블 조회·추가·삭제·판정
# rule       ru              정책 라우팅 데이터베이스(RPDB) 규칙 관리
# neighbour  neigh, n        ARP/NDP 이웃 캐시 조회·수정·삭제
# netns                      명명된 네트워크 네임스페이스 관리

# 자주 쓰는 전역 옵션 (ip(8) OPTIONS 기준)
# -4 / -6                    IPv4(inet) 또는 IPv6(inet6) 패밀리만 선택
# -br, -brief                간단한 표 형식으로 한 줄 요약 (addr·link·neigh show 지원)
# -s, -stats                 통계·시간 정보 추가 (두 번 주면 정보 증가)
# -h, -human-readable        통계 수치를 단위 접미사가 붙은 사람용 값으로 출력
# -j, -json                  JSON 배열 형식으로 출력
# -p, -pretty                JSON 출력에 들여쓰기와 줄바꿈 추가
# -n, -netns <이름>          지정한 네임스페이스로 전환해 실행
```



## 종료 코드

> 매뉴얼은 성공 0, 문법 오류 1, 커널 오류 2 로 적지만, 알 수 없는 전역 옵션은 실측에서 255 를 돌려줬습니다.[^exit]

```bash
# 0    명령 성공
# 1    문법·인자 오류, 존재하지 않는 장치 조회
# 2    커널이 보고한 오류 (예: 특수 라우트 조회, 권한·네트워크 오류)
# 255  알 수 없는 전역 옵션 (실측값)

# 버전 조회는 0 으로 끝난다
#   -V   ip 유틸리티 버전 문자열을 찍고 종료한다 (-Version)
ip -V; echo $?
# ip utility, iproute2-6.1.0, libbpf 1.1.2
# 0

# 알 수 없는 옵션은 오류 줄과 255 를 낸다
ip --badopt; echo $?
# Option "-badopt" is unknown, try "ip -help".
# 255

# 잘못된 IP 형식은 1 을 낸다
ip addr add 999.999.999.999/24 dev lo; echo $?
# Error: any valid prefix is expected rather than "999.999.999.999/24".
# 1

# 없는 장치 조회도 1 을 낸다
ip link show dev nonexistent0; echo $?
# Device "nonexistent0" does not exist.
# 1
```

특수 라우트를 `ip route get` 으로 조회하면 커널 오류 코드 `2` 가 나옵니다. `blackhole`·`unreachable`·`prohibit` 실측은 「특수 라우트 등록과 확인」 에 있습니다.



## 유스케이스

> 아래 예제는 `eth0` 를 건드리지 않고 가상 장치(`dummy0`, `veth`)와 네임스페이스(`ns-a`) 안에서 실행합니다.

### 실습 준비

> 컨테이너를 `--privileged` 로 띄운 뒤 아래 블록을 실행하면 모든 예제가 쓰는 가상 장치와 네임스페이스가 생깁니다.

`ip netns add` 는 `/run/netns` 를 공유 마운트합니다. 그래서 일반 `--cap-add=NET_ADMIN` 만으로는 `Operation not permitted` 로 실패합니다. 이 실측은 `--privileged` 컨테이너에 `iproute2`·`iputils-ping`·`jq` 를 설치한 뒤 진행했습니다.

```bash
# 격리 네임스페이스 ns-a 와 주소 실습용 dummy0 을 만든다
# 「주소 조회와 임시 설정」 부터 여러 곳에서 쓴다
ip netns add ns-a
ip link add dummy0 type dummy
ip link set dev dummy0 up

# 호스트와 ns-a 를 잇는 가상 이더넷(veth) 쌍을 만들고 한쪽을 ns-a 로 옮긴다
# 「링크 상태·통계·MTU」 부터 여러 곳에서 쓴다
ip link add veth-host type veth peer name veth-ns
ip link set dev veth-ns netns ns-a

# 양쪽에 RFC 5737 문서용 주소(192.0.2.0/24)를 올린다
#   -n   지정한 네트워크 네임스페이스에서 명령을 실행한다 (-netns)
ip addr add 192.0.2.1/24 dev veth-host
ip link set dev veth-host up
ip -n ns-a link set dev lo up
ip -n ns-a addr add 192.0.2.2/24 dev veth-ns
ip -n ns-a link set dev veth-ns up
```

### 주소 조회와 임시 설정

> `-br` 로 전체 인터페이스 요약을 훑고, `-4` 와 `dev` 로 특정 인터페이스의 IPv4 주소를 좁힌 뒤 주소를 넣고 뺍니다.

```bash
# 모든 인터페이스의 이름·상태·주소를 한 줄씩 요약해 본다
#   -br   기본 정보만 간결한 표 형식으로 출력한다 (-brief)
ip -br addr
```

```bash
# 결과
lo               UNKNOWN        127.0.0.1/8 ::1/128 
eth0@if619       UP             192.168.215.2/24 
dummy0           UNKNOWN        fe80::4c01:d6ff:fe93:45c7/64 
veth-host@if4    UP             192.0.2.1/24 fe80::1c1a:a7ff:fe4d:d7fd/64 
```

`lo` 와 `dummy0` 는 물리 캐리어가 없는 소프트웨어 장치라 상태가 `UNKNOWN` 으로 찍히지만 `UP` 플래그가 켜져 있습니다. `eth0@if619` 의 `192.168.215.2/24` 는 컨테이너 기본 브리지 주소입니다.

```bash
# IPv4 주소가 붙은 인터페이스만 자세히 본다
#   -4   IPv4(-family inet) 주소만 고른다
ip -4 addr show
```

```bash
# 결과
1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    inet 127.0.0.1/8 scope host lo
       valid_lft forever preferred_lft forever
2: eth0@if619: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP group default  link-netnsid 0
    inet 192.168.215.2/24 brd 192.168.215.255 scope global eth0
       valid_lft forever preferred_lft forever
5: veth-host@if4: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP group default qlen 1000 link-netns ns-a
    inet 192.0.2.1/24 scope global veth-host
       valid_lft forever preferred_lft forever
```

```bash
# 특정 인터페이스(veth-host)만 지정해 조회한다
#   dev   대상 네트워크 장치 이름을 지정한다
ip -4 addr show dev veth-host
```

```bash
# 결과
5: veth-host@if4: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP group default qlen 1000 link-netns ns-a
    inet 192.0.2.1/24 scope global veth-host
       valid_lft forever preferred_lft forever
```

```bash
# dummy0 에 IPv4 주소를 추가하고 상세 출력으로 확인한다
ip addr add 198.51.100.10/24 dev dummy0
ip -4 addr show dev dummy0
```

```bash
# 결과
3: dummy0: <BROADCAST,NOARP,UP,LOWER_UP> mtu 1500 qdisc noqueue state UNKNOWN group default qlen 1000
    inet 198.51.100.10/24 scope global dummy0
       valid_lft forever preferred_lft forever
```

```bash
# 같은 인터페이스에 보조 주소를 하나 더 올렸다가 지운다
ip addr add 198.51.100.11/24 dev dummy0
ip -br -4 addr show dev dummy0    # dummy0           UNKNOWN        198.51.100.10/24 198.51.100.11/24 

ip addr del 198.51.100.11/24 dev dummy0
ip -br -4 addr show dev dummy0    # dummy0           UNKNOWN        198.51.100.10/24 
```

`ip addr add` 는 기존 주소를 덮어쓰지 않고 한 인터페이스에 여러 주소를 나란히 붙입니다.

### 링크 상태·통계·MTU

> 링크의 업·다운·MTU 를 바꾸고 송수신 통계를 읽을 때 씁니다.

```bash
# iproute2 6.1.0 에서 -s 와 -br 을 같이 쓰면 통계 줄이 생략된다
#   -s   수신·송신 통계를 덧붙인다 (-stats, -statistics)
ip -s -br link
```

```bash
# 결과
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP> 
eth0@if619       UP             fa:a3:cc:c5:94:fa <BROADCAST,MULTICAST,UP,LOWER_UP> 
dummy0           UNKNOWN        4e:01:d6:93:45:c7 <BROADCAST,NOARP,UP,LOWER_UP> 
veth-host@if4    UP             1e:1a:a7:4d:d7:fd <BROADCAST,MULTICAST,UP,LOWER_UP> 
```

`man ip` 는 `-br` 이 기본 정보만 표 형식으로 찍는다고 적습니다. 이 버전에서는 `-s -s -br` 처럼 두 번 줘도 RX/TX 수치가 나오지 않습니다.[^brief] 실제 패킷 통계를 보려면 `-br` 을 빼고 `ip -s link` 를 씁니다.

```bash
# dummy0 의 상세 RX·TX 통계를 본다
ip -s link show dev dummy0
```

```bash
# 결과
3: dummy0: <BROADCAST,NOARP,UP,LOWER_UP> mtu 1500 qdisc noqueue state UNKNOWN mode DEFAULT group default qlen 1000
    link/ether 4e:01:d6:93:45:c7 brd ff:ff:ff:ff:ff:ff
    RX:  bytes packets errors dropped  missed   mcast           
             0       0      0       0       0       0 
    TX:  bytes packets errors dropped carrier collsns           
            70       1      0       0       0       0 
```

```bash
# 1400바이트 ping 으로 바이트 수를 키운 뒤 -h 로 단위 접미사(k·M)를 확인한다
#   -h   통계를 사람이 읽기 쉬운 단위 접미사로 출력한다 (-human-readable)
ping -c 1 -s 1400 192.0.2.2 >/dev/null
ip -h -s link show dev veth-host
```

```bash
# 결과
5: veth-host@if4: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP mode DEFAULT group default qlen 1000
    link/ether 32:a2:f3:53:92:c8 brd ff:ff:ff:ff:ff:ff link-netns ns-a
    RX:  bytes packets errors dropped  missed   mcast           
         1.75k       5      0       0       0       0 
    TX:  bytes packets errors dropped carrier collsns           
         1.75k       5      0       0       0       0 
```

```bash
# dummy0 을 내렸다가 MTU 를 1400 으로 바꾼 뒤 다시 올린다
#   down   장치 관리 상태를 DOWN 으로 바꾼다
#   mtu    최대 전송 단위(바이트)를 바꾼다
#   up     장치 관리 상태를 UP 으로 바꾼다
ip link set dev dummy0 down
ip -br link show dev dummy0    # dummy0           DOWN           4e:01:d6:93:45:c7 <BROADCAST,NOARP> 

ip link set dev dummy0 mtu 1400
ip link show dev dummy0
```

```bash
# 결과
3: dummy0: <BROADCAST,NOARP> mtu 1400 qdisc noqueue state DOWN mode DEFAULT group default qlen 1000
    link/ether 4e:01:d6:93:45:c7 brd ff:ff:ff:ff:ff:ff
```

```bash
# 변경한 dummy0 을 다시 올린다
ip link set dev dummy0 up
ip -br link show dev dummy0    # dummy0           UNKNOWN        4e:01:d6:93:45:c7 <BROADCAST,NOARP,UP,LOWER_UP> 
```

실제 운영 서버의 원격 SSH NIC 에 `down` 을 주면 접속이 끊기므로 반드시 콘솔 확보 뒤나 가상 장치에서만 시험합니다.

### 라우팅 조회와 경로 판정

> `ip route show` 로 `main` 테이블 엔트리를 나열하고, `ip route get` 으로 커널이 특정 목적지에 고를 실제 경로를 확인합니다.

```bash
# 기본(main) 라우팅 테이블을 출력한다
ip route show
```

```bash
# 결과
default via 192.168.215.1 dev eth0 
192.0.2.0/24 dev veth-host proto kernel scope link src 192.0.2.1 
192.168.215.0/24 dev eth0 proto kernel scope link src 192.168.215.2 
198.51.100.0/24 dev dummy0 proto kernel scope link src 198.51.100.10 
```

`proto kernel scope link` 줄은 인터페이스에 IPv4 프리픽스를 올릴 때 커널이 자동으로 만든 직결 경로입니다.

```bash
# 같은 세그먼트(192.0.2.2)는 게이트웨이 없이 veth-host 로 직결된다
ip route get 192.0.2.2
# 192.0.2.2 dev veth-host src 192.0.2.1 uid 0 
#     cache 

# 테이블에 없는 외부 목적지(203.0.113.1)는 기본 게이트웨이를 탄다
ip route get 203.0.113.1
# 203.0.113.1 via 192.168.215.1 dev eth0 src 192.168.215.2 uid 0 
#     cache 
```

`ip route get` 은 실제로 패킷을 보내지 않고 커널의 라우팅 결정(출구 장치, 다음 홉, 출발지 IP)만 그대로 돌려줍니다.[^route-get]

### 특수 라우트 등록과 확인

> `blackhole`·`unreachable`·`prohibit` 은 트래픽을 차단하되 ICMP 응답 여부와 로컬 `errno` 가 서로 다릅니다.[^route-types]

```bash
# 세 종류의 /32 특수 라우트를 등록한다
#   blackhole     패킷을 조용히 폐기한다 (로컬 송신자 오류 EINVAL)
#   unreachable   ICMP host unreachable 로 거절한다 (EHOSTUNREACH)
#   prohibit      ICMP administratively prohibited 로 거절한다 (EACCES)
ip route add blackhole 203.0.113.10/32
ip route add unreachable 203.0.113.11/32
ip route add prohibit 203.0.113.12/32

# 목적지 203.0.113.10 을 덮는 경로(기본 경로 + /32)를 모두 뽑는다
#   match   지정한 프리픽스를 덮는 경로만 고른다
ip route show match 203.0.113.10
# default via 192.168.215.1 dev eth0 
# blackhole 203.0.113.10 

# 등록된 특수 라우트 세 줄만 확인한다
ip route show | grep 203.0.113
```

```bash
# 결과
blackhole 203.0.113.10 
unreachable 203.0.113.11 
prohibit 203.0.113.12 
```

```bash
# ip route get 은 커널 오류를 받아 모두 종료 코드 2 를 돌려준다
ip route get 203.0.113.10; echo $?
# RTNETLINK answers: Invalid argument
# 2

ip route get 203.0.113.11; echo $?
# RTNETLINK answers: No route to host
# 2

ip route get 203.0.113.12; echo $?
# RTNETLINK answers: Permission denied
# 2
```

```bash
# 실제 ping 은 각 errno 에 맞는 오류 문구를 찍고 종료 코드 2 로 끝난다
ping -c 1 -W 1 203.0.113.10; echo $?
# ping: connect: Invalid argument
# 2

ping -c 1 -W 1 203.0.113.11; echo $?
# ping: connect: No route to host
# 2

ping -c 1 -W 1 203.0.113.12; echo $?
# ping: Do you want to ping broadcast? Then -b. If not, check your local firewall rules
# 2
```

`iputils-ping` 은 `prohibit` 이 낸 `EACCES` 오류를 브로드캐스트·로컬 방화벽 안내 문구로 바꿔 찍었습니다. 세 라우트 모두 확인을 마치면 지웁니다.

```bash
# 실습용 특수 라우트 세 줄을 지운다
ip route del blackhole 203.0.113.10/32
ip route del unreachable 203.0.113.11/32
ip route del prohibit 203.0.113.12/32
```

### 이웃 캐시와 ARP 상태

> `ip neigh` 는 같은 L2 세그먼트의 IP-MAC 매핑과 NUD(Neighbour Unreachability Detection) 상태를 보여 줍니다.[^nud]

```bash
# ns-a 로 ping 한 번을 보내 veth-host 이웃 캐시를 채운다
ping -c 1 -W 1 192.0.2.2 >/dev/null && ip neigh show dev veth-host
# 192.0.2.2 lladdr 36:7e:ec:28:c4:40 REACHABLE 

# 상태를 수동으로 STALE 로 바꾼다 (유효하지만 재확인 대상인 상태)
#   nud   이웃 도달 가능성 판정(NUD) 상태를 지정한다
ip neigh change 192.0.2.2 dev veth-host nud stale
ip neigh show dev veth-host
# 192.0.2.2 lladdr 36:7e:ec:28:c4:40 STALE 

# 존재하지 않는 같은 대역 IP 로 ping 한 뒤 4초 기다려 FAILED 를 확인한다
ping -c 1 -W 1 192.0.2.99 >/dev/null 2>&1 || true; sleep 4; ip neigh show dev veth-host
# 192.0.2.2 lladdr 36:7e:ec:28:c4:40 STALE 
# 192.0.2.99 FAILED 

# FAILED 항목을 직접 지우고 확인한다
ip neigh del 192.0.2.99 dev veth-host
ip neigh show dev veth-host    # 192.0.2.2 lladdr 36:7e:ec:28:c4:40 STALE 
```

`REACHABLE` 은 도달 확인 타이머가 살아 있는 상태입니다. `STALE` 은 캐시는 남아 있으나 다음 송신 때 재확인할 상태이고, `FAILED` 는 재시도 뒤에도 MAC 을 얻지 못한 상태입니다.

### JSON 출력과 jq 가공

> `-j` 는 파싱에 안전한 JSON 배열을 내므로 `grep`·`awk` 로 열 위치를 세지 않고 `jq` 로 필드를 뽑습니다.

```bash
# 한 줄 압축 JSON 배열로 출력한다
#   -j   결과를 JSON 으로 출력한다 (-json)
ip -j addr show dev veth-host
```

```bash
# 결과
[{"ifindex":5,"link_index":4,"ifname":"veth-host","flags":["BROADCAST","MULTICAST","UP","LOWER_UP"],"mtu":1500,"qdisc":"noqueue","operstate":"UP","group":"default","txqlen":1000,"link_type":"ether","address":"1e:1a:a7:4d:d7:fd","broadcast":"ff:ff:ff:ff:ff:ff","link_netnsid":1,"addr_info":[{"family":"inet","local":"192.0.2.1","prefixlen":24,"scope":"global","label":"veth-host","valid_life_time":4294967295,"preferred_life_time":4294967295},{"family":"inet6","local":"fe80::1c1a:a7ff:fe4d:d7fd","prefixlen":64,"scope":"link","valid_life_time":4294967295,"preferred_life_time":4294967295}]}]
```

```bash
# 사람이 읽기 쉽게 들여쓰기한다
#   -p   JSON 에 들여쓰기와 줄바꿈을 넣는다 (-pretty)
ip -j -p neigh show dev veth-host
```

```bash
# 결과
[ {
        "dst": "192.0.2.2",
        "lladdr": "8e:8e:cf:a8:29:ae",
        "state": [ "STALE" ]
    } ]
```

최상위가 JSON 배열이라 `jq` 에서 바로 `.ifname` 을 읽으면 `Cannot index array with string "ifname"` 오류(종료 코드 5)가 납니다. 반드시 `.[] |` 로 배열 원소를 먼저 풉니다.

```bash
# 인터페이스 이름·상태·첫 IPv4 주소를 평문 한 줄로 뽑는다
#   jq -r   문자열 결과의 바깥 따옴표를 벗겨 출력한다
ip -j addr show dev veth-host \
  | jq -r '.[] | "\(.ifname) \(.operstate) \(.addr_info[0].local)/\(.addr_info[0].prefixlen)"'
# veth-host UP 192.0.2.1/24

# 라우팅 테이블에서 목적지·장치·게이트웨이(없으면 direct)만 뽑는다
ip -j route show \
  | jq -r '.[] | "\(.dst) dev \(.dev) via \(.gateway // "direct")"'
```

```bash
# 결과
default dev eth0 via 192.168.215.1
192.0.2.0/24 dev veth-host via direct
192.168.215.0/24 dev eth0 via direct
198.51.100.0/24 dev dummy0 via direct
```

```bash
# -s 를 함께 주면 stats64 아래 RX·TX 카운터를 구조화된 숫자로 읽을 수 있다
ip -j -s link show dev veth-host \
  | jq '.[] | {ifname, mtu, rx_pkts: .stats64.rx.packets, rx_drop: .stats64.rx.dropped, tx_pkts: .stats64.tx.packets, tx_err: .stats64.tx.errors}'
```

```bash
# 결과
{
  "ifname": "veth-host",
  "mtu": 1500,
  "rx_pkts": 11,
  "rx_drop": 0,
  "tx_pkts": 14,
  "tx_err": 0
}
```

### 네임스페이스와 veth 격리

> `ip netns` 는 라우팅 테이블과 인터페이스가 분리된 가상 네트워크 스택을 만들며, `ip -n` 은 `ip netns exec <이름> ip` 의 축약입니다.[^netns]

```bash
# /run/netns 에 등록된 네임스페이스 목록을 본다
ip netns list    # ns-a (id: 1)

# -n 으로 ns-a 내부의 링크·주소·라우트를 조회한다
ip -n ns-a -br link
```

```bash
# 결과
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP> 
veth-ns@if5      UP             36:7e:ec:28:c4:40 <BROADCAST,MULTICAST,UP,LOWER_UP> 
```

```bash
ip -n ns-a -br addr
```

```bash
# 결과
lo               UNKNOWN        127.0.0.1/8 ::1/128 
veth-ns@if5      UP             192.0.2.2/24 fe80::347e:ecff:fe28:c440/64 
```

```bash
ip -n ns-a route show    # 192.0.2.0/24 dev veth-ns proto kernel scope link src 192.0.2.2 

# ip 가 아닌 일반 명령(ping 등)은 ip netns exec 로 실행한다
ip netns exec ns-a ping -c 2 -W 1 192.0.2.1
```

```bash
# 결과
PING 192.0.2.1 (192.0.2.1) 56(84) bytes of data.
64 bytes from 192.0.2.1: icmp_seq=1 ttl=64 time=0.021 ms
64 bytes from 192.0.2.1: icmp_seq=2 ttl=64 time=0.038 ms

--- 192.0.2.1 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1032ms
rtt min/avg/max/mdev = 0.021/0.029/0.038/0.008 ms
```

```bash
# 호스트 eth0 대역(192.168.215.1)은 ns-a 의 라우팅 테이블에 없어 도달할 수 없다
ip netns exec ns-a ping -c 1 -W 1 192.168.215.1; echo $?
# ping: connect: Network is unreachable
# 2

# ns-a 를 기본 네임스페이스로 삼은 실행 중 프로세스 PID 가 있는지 본다
# (백그라운드 프로세스가 없으면 빈 출력)
ip netns pids ns-a
```

`ip netns exec` 는 `ip` 명령에도 쓸 수 있습니다. 예를 들어 `ip netns exec ns-a ip -4 addr show dev veth-ns` 도 동작합니다. 다만 `ip` 만 실행할 때는 `ip -n ns-a` 가 더 짧습니다.



## 주의사항과 동작 원리

### 주소·경로의 재부팅 비영속성

> `ip addr add` 와 `ip route add` 는 커널 메모리의 실행 상태만 바꾸므로 재부팅하면 사라집니다.

```bash
# Debian slim 컨테이너에는 부팅 시 읽을 네트워크 설정 파일이 없다
ls -l /etc/network/interfaces 2>&1 || true
# ls: cannot access '/etc/network/interfaces': No such file or directory

# ip route save 는 텍스트 설정 파일이 아니라 원시 netlink 바이너리를 낸다
ip route save | wc -c    # 236
```

`ip route save` 출력은 바이너리이며 `restore` 로 복원하거나 `showdump` 로 읽습니다.[^save] 컨테이너에서 재부팅 자체는 실행하지 못했습니다. 영구 반영하려면 systemd-networkd·NetworkManager·Netplan·`/etc/network/interfaces` 같은 설정 파일에 적어야 합니다.

### 링크 누적 카운터 판독

> `ip -s link` 의 `RX`·`TX` 수치는 초당 처리량이 아니라 장치가 생기거나 부팅된 뒤 쌓인 누적값입니다.

```bash
# ping 전 veth-host 누적 카운터
ip -s link show dev veth-host
```

```bash
# 결과
5: veth-host@if4: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP mode DEFAULT group default qlen 1000
    link/ether 32:a2:f3:53:92:c8 brd ff:ff:ff:ff:ff:ff link-netns ns-a
    RX:  bytes packets errors dropped  missed   mcast           
          2406      13      0       0       0       0 
    TX:  bytes packets errors dropped carrier collsns           
          2532      16      0       0       0       0 
```

```bash
# 5패킷을 보낸 뒤 다시 읽으면 packets 가 각각 5씩 늘어나 있다
ping -c 5 -i 0.1 192.0.2.2 >/dev/null
ip -s link show dev veth-host
```

```bash
# 결과
5: veth-host@if4: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP mode DEFAULT group default qlen 1000
    link/ether 32:a2:f3:53:92:c8 brd ff:ff:ff:ff:ff:ff link-netns ns-a
    RX:  bytes packets errors dropped  missed   mcast           
          2896      18      0       0       0       0 
    TX:  bytes packets errors dropped carrier collsns           
          3022      21      0       0       0       0 
```

`RX` 의 `dropped` 와 `TX` 의 `errors` 가 0 이 아니어도 지금 장애라고 단정할 수 없습니다. 두 항목은 옛 `netstat -i` 의 `RX-DRP`·`TX-ERR` 에 해당합니다. 일정 간격으로 두 번 찍어 증가분이 있는지 먼저 확인합니다.

### route get과 show의 차이

> `ip route show` 는 기본 `main` 테이블만 나열하지만, `ip route get` 은 정책 라우팅 규칙(`ip rule`)과 `local` 테이블까지 모두 평가해 실제 선택 경로를 답합니다.[^route-get]

```bash
# 별도 테이블(100)에 경로를 넣고 우선순위 100 규칙으로 그 테이블을 먼저 보게 한다
#   table   대상 라우팅 테이블 번호나 이름을 고른다
ip route add 203.0.113.0/24 via 192.0.2.2 dev veth-host table 100
ip rule add to 203.0.113.0/24 lookup 100 priority 100

# 규칙 우선순위(숫자가 작을수록 먼저 평가)를 본다
ip rule show
```

```bash
# 결과
0:	from all lookup local
100:	from all to 203.0.113.0/24 lookup 100
32766:	from all lookup main
32767:	from all lookup default
```

```bash
# 기본 show(main 테이블)에는 203.0.113.0/24 가 보이지 않는다
ip route show | grep 203.0.113 || echo "no entry in main"    # no entry in main

# 테이블 100 을 직접 지정해야 보인다
ip route show table 100    # 203.0.113.0/24 via 192.0.2.2 dev veth-host 

# ip route get 은 rule 100 을 타서 table 100 의 경로를 바로 찾는다
ip route get 203.0.113.50
# 203.0.113.50 via 192.0.2.2 dev veth-host table 100 src 192.0.2.1 uid 0 
#     cache 

# fibmatch 를 붙이면 해소된 목적지 대신 매칭된 프리픽스 엔트리 자체를 찍는다
#   fibmatch   최종 dst 캐시 엔트리 대신 FIB 에서 일치한 원본 경로를 돌려준다
ip route get 203.0.113.50 fibmatch    # 203.0.113.0/24 via 192.0.2.2 dev veth-host table 100 

# 실험한 규칙과 경로를 지운다
ip rule del to 203.0.113.0/24 lookup 100 priority 100
ip route del 203.0.113.0/24 via 192.0.2.2 dev veth-host table 100
```

`ip route show` 에 경로가 없는데도 패킷이 다른 인터페이스로 나갈 때가 있습니다. 이때는 `ip route get <목적지>` 와 `ip rule show` 로 먼저 대조합니다.

### macOS 미제공과 대응 명령

> macOS 는 BSD 네트워킹 도구를 쓰므로 `ip` 명령이 없고, `/sbin/ifconfig` 와 `/sbin/route` 로 대신 조회합니다.[^env]

```bash
# macOS 26.6.2 실측: ip 는 없고 ifconfig·route 가 있다
command -v ip || echo "command -v ip: empty"    # command -v ip: empty

# 아래 대응 명령은 예시 (미실행, 매뉴얼 기준)
ifconfig en0              # ip addr show dev eth0 대응
netstat -rn               # ip route show 대응
route -n get 203.0.113.1  # ip route get 203.0.113.1 대응
arp -an                   # ip neigh show 대응
```

리눅스 명령을 macOS 호스트에서 바로 치면 `command not found` 가 나므로, 컨테이너나 리눅스 VM 안에서 실행해야 합니다.



## 실습 정리

> 실습에서 만든 네임스페이스와 가상 장치를 지워 컨테이너를 초기 상태로 되돌립니다.

```bash
# ns-a 를 지우면 안에 있던 veth-ns 와 쌍으로 묶인 호스트의 veth-host 도 함께 사라진다
ip netns del ns-a
ip link del dummy0

# lo 와 eth0 만 남았는지 확인한다
ip -br link
# lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP> 
# eth0@if619       UP             fa:a3:cc:c5:94:fa <BROADCAST,MULTICAST,UP,LOWER_UP> 

ip netns list    # (빈 출력)
```

컨테이너 자체를 내릴 때는 호스트에서 `docker rm -fv cmd-sheet-ip` 를 실행합니다.



## 관련 문서

> 라우팅 이론, L2 링크 개념, 소켓·옛 도구 비교는 아래 문서에서 이어서 봅니다.

- [L2 루프·브로드캐스트 스톰·STP](../../network/05-01.L2%20루프·브로드캐스트%20스톰·STP.md) — `ip link` 로 브리지·본딩·VLAN 필터링을 구성하는 원리
- [호스트 라우팅·비대칭 경로와 상태 장비](../../network/06-01.호스트%20라우팅·비대칭%20경로와%20상태%20장비.md) — `ip route get` 과 `blackhole`·비대칭 라우팅 판정 원리
- [동적 라우팅 운영·OSPF 인접·BGP 광고 사다리](../../network/06-02.동적%20라우팅%20운영·OSPF%20인접·BGP%20광고%20사다리.md) — OSPF·BGP 가 커널 FIB 에 설치한 경로를 `ip route` 로 대조하는 법
- [netstat 참조 시트](./netstat.md) — 옛 `netstat` 옵션과 `ip`·`ss` 대응
- [ss 참조 시트](./ss.md) — IP·경로 확인 다음 단계인 소켓·포트 조회
- [리눅스 명령어 시트](../README.md) — 다른 명령어 참조 시트 목록



## 참고 자료

> 검증 환경과 1차 man 원문 출처입니다.

- 검증 환경: OrbStack Docker `debian:bookworm-slim` (`--privileged`), Debian 12.15 — 2026-12-25 실측
- 커널·패키지: `7.2.12-orbstack-00394-gbecdd6130068`, `iproute2 6.1.0-3`, `iputils-ping 3:20221126-1+deb12u1`, `jq 1.6-2.1+deb12u3`
- [ip(8) — Linux manual page](https://man7.org/linux/man-pages/man8/ip.8.html)
- [ip-address(8) — Linux manual page](https://man7.org/linux/man-pages/man8/ip-address.8.html)
- [ip-link(8) — Linux manual page](https://man7.org/linux/man-pages/man8/ip-link.8.html)
- [ip-route(8) — Linux manual page](https://man7.org/linux/man-pages/man8/ip-route.8.html)
- [ip-neighbour(8) — Linux manual page](https://man7.org/linux/man-pages/man8/ip-neighbour.8.html)
- [ip-netns(8) — Linux manual page](https://man7.org/linux/man-pages/man8/ip-netns.8.html)

[^env]: macOS 26.6.2 에서 `command -v ip` 는 빈 출력이었고 `/sbin/ifconfig`, `/sbin/route` 파일이 존재함을 실측했습니다.
[^exit]: `ip(8)` EXIT STATUS — "Exit status is 0 if command was successful, and 1 if there is a syntax error. If an error was reported by the kernel exit status is 2." 컨테이너에서 `ip --badopt` 는 실측 종료 코드 255 를 반환했습니다.
[^brief]: `ip(8)` OPTIONS `-br, -brief` — "Print only basic information in a tabular format for better readability. This option is currently only supported by ip addr show , ip link show & ip neigh show commands." Debian 12.15(`iproute2 6.1.0-3`)에서 `ip -s -br link` 와 `ip -s -s -br link` 모두 통계를 찍지 않았습니다.
[^route-get]: `ip-route(8)` `ip route get` — "Note that this operation is not equivalent to ip route show. show shows existing routes. get resolves them and creates new clones if necessary. Essentially, get is equivalent to sending a packet along this path." `fibmatch` — "Return full fib lookup matched route. Default is to return the resolved dst entry".
[^route-types]: `ip-route(8)` Route types — `blackhole`: "Packets are discarded silently. The local senders get an EINVAL error.", `unreachable`: "Packets are discarded and the ICMP message host unreachable is generated. The local senders get an EHOSTUNREACH error.", `prohibit`: "Packets are discarded and the ICMP message communication administratively prohibited is generated. The local senders get an EACCES error."
[^nud]: `ip-neighbour(8)` `nud STATE` — `reachable`: "the neighbour entry is valid until the reachability timeout expires.", `stale`: "the neighbour entry is valid but suspicious.", `failed`: "max number of probes exceeded without success, neighbor validation has ultimately failed."
[^netns]: `ip-netns(8)` DESCRIPTION — "A network namespace is logically another copy of the network stack, with its own routes, firewall rules, and network devices." `ip(8)` `-n, -netns` — "Actually it just simplifies executing of: ip netns exec NETNS ip [ OPTIONS ] OBJECT { COMMAND | help }".
[^save]: `ip-route(8)` `ip route save` — "This command behaves like ip route show except that the output is raw data suitable for passing to ip route restore."
