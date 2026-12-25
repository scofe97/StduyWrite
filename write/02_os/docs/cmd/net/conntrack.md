---
title: conntrack 참조 시트
tags: [linux, cheatsheet, network, netfilter, conntrack, cli, reference]
status: draft
source:
  - conntrack(8) — Debian Bookworm conntrack 1:1.4.7-1+b2 (https://manpages.debian.org/bookworm/conntrack/conntrack.8.en.html)
  - Linux Kernel Documentation nf_conntrack-sysctl.rst (https://docs.kernel.org/networking/nf_conntrack-sysctl.html)
  - Netfilter conntrack-tools project (https://www.netfilter.org/projects/conntrack-tools/)
  - Linux kernel v6.12 net/netfilter/nf_conntrack_core.c (https://github.com/torvalds/linux/blob/v6.12/net/netfilter/nf_conntrack_core.c)
allow:
  - 192.0.2.0/24 · 192.0.2.1 · 192.0.2.2 · 198.51.100.1 · 198.51.100.2 · 198.51.100.10 · 203.0.113.10  # RFC 5737 문서용 대역 예시 주소
related:
  - ../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md
  - ../../network/03-02.%ED%8C%A8%ED%82%B7%EC%9D%B4%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EB%84%A4%20%EC%9E%90%EB%A6%AC.md
  - ../../network/06-01.%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EB%B9%84%EB%8C%80%EC%B9%AD%20%EA%B2%BD%EB%A1%9C%EC%99%80%20%EC%83%81%ED%83%9C%20%EC%9E%A5%EB%B9%84.md
  - ./iptables.md
updated: 2026-12-25
---

# conntrack 참조 시트

---

> 리눅스 커널의 Netfilter 연결 추적 테이블을 조회·감시·삭제하는 `conntrack` 명령의 핵심 옵션과 컨테이너 실측 출력을 정리했습니다.

## 개요

> 패킷 단위가 아니라 흐름 단위로 현재 연결 수, CPU별 실패 통계, NAT 변환 튜플, 실시간 상태 변화를 다룹니다.

이 도구는 `conntrack` 패키지(`1:1.4.7-1+b2`)의 바이너리 `/usr/sbin/conntrack` 입니다. 출력은 Debian 12.15 `--privileged` 컨테이너에서 직접 실행해 얻었습니다. 커널은 `7.2.12-orbstack-00394-gbecdd6130068` 입니다.[^env]

커널 Netlink 인터페이스로 접근하므로 `root` 또는 `CAP_NET_ADMIN` 권한이 필요합니다. 이 컨테이너에는 `/proc/net/nf_conntrack` 과 `/proc/net/stat/nf_conntrack` 가 없습니다. `nf_conntrack_max` 는 읽기 전용이며 차이는 [권한 요구와 컨테이너 sysctl 제약](#권한-요구와-컨테이너-sysctl-제약)에 적었습니다.



## 핵심 문법

> 한 번에 동작 플래그 하나를 고릅니다. 프로토콜(`-p`)과 방향별 주소·포트·상태 조건을 뒤에 붙입니다.

```bash
# 호출 형태 (conntrack --help 의 Usage 와 Commands 요약)
Usage: conntrack [commands] [options]
Commands:
  -L [table] [options]     List conntrack or expectation table
  -G [table] parameters    Get conntrack or expectation
  -D [table] parameters    Delete conntrack or expectation
  -I [table] parameters    Create a conntrack or expectation
  -U [table] parameters    Update a conntrack
  -E [table] [options]     Show events
  -F [table]               Flush table
  -C [table]               Show counter
  -S                       Show statistics
Tables: conntrack, expect, dying, unconfirmed

# 현재 추적 중인 흐름 수만 확인한다 (흐름 수와 포화율 확인)
conntrack -C

# CPU별 누적 카운터를 확인한다 (CPU별 통계 카운터 판독)
conntrack -S

# 조건에 맞는 흐름 목록을 조회한다 (흐름 목록 조회와 필터)
conntrack -L -p tcp --dport 80 --state ESTABLISHED

# NAT 변환된 양방향 튜플만 골라 본다 (NAT 양방향 튜플 읽기)
conntrack -L -n

# 실시간 상태 전이 이벤트를 스트림으로 받는다 (실시간 이벤트 감시)
conntrack -E -e NEW,UPDATE,DESTROY -o timestamp

# 조건에 맞는 흐름을 골라 삭제한다 (특정 흐름 삭제와 전체 비우기)
conntrack -D -p tcp -s <출발지IP> -d <목적지IP> --sport <원본포트> --dport <목적지포트>
```

### 통계 카운터 항목

```bash
# conntrack v1.4.7 의 -S 출력 필드 (CPU마다 한 줄, 커널 누적치)
# found            NAT 등에서 고를 튜플이 이미 쓰이고 있던 횟수
# invalid          체크섬·상태 오류 등으로 추적 불가 판정된 패킷 수
# insert           conntrack -I 같은 ctnetlink 직접 삽입 횟수
# insert_failed    동일 5-튜플 충돌·SNAT 포트 고갈 등으로 삽입 실패한 횟수
# drop             추적 실패나 테이블 포화로 폐기한 패킷 수
# early_drop       상한 도달 시 ASSURED 가 아닌 흐름을 먼저 비운 횟수
# error            메모리 할당·이벤트 처리 등 내부 오류 횟수
# search_restart   동시 변경으로 해시 탐색을 처음부터 다시 돈 횟수
# clash_resolve    동시 삽입 충돌을 커널이 내부적으로 해소한 횟수
# chaintoolong     해시 버킷 체인이 안전 길이 한도를 넘어 삽입을 거부한 횟수

# 구형 /proc/net/stat/nf_conntrack 전용 열 (v1.4.7 -S 출력에는 없음)
# entries          현재 활성 엔트리 수 (대체: conntrack -C)
# searched         해시 테이블 조회 시도 횟수
# new              새 흐름 생성 시도 횟수
# ignore           추적 제외 또는 이미 연결된 패킷으로 건너뛴 수
# delete           테이블에서 삭제된 흐름 수
```



## 종료 코드

> 정상 종료는 `0`, 잘못된 명령줄 인자·옵션 조합은 `2`, 나머지 런타임·권한·대상 미존재 오류는 `1` 입니다.[^exit]

```bash
# 0  정상 실행
# 1  권한 부족, 일치 흐름 없음(-D·-G) 등 일반 오류
# 2  알 수 없는 옵션, 잘못된 인자 값, 명령과 맞지 않는 옵션 조합

# 알 수 없는 플래그 (종료 코드 2)
conntrack --badflag; echo $?
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): unknown option `--badflag'
Try `conntrack -h' or 'conntrack --help' for more information.
2
```

```bash
# -e 에 허용되지 않는 이벤트 이름을 넘긴 경우 (종료 코드 2)
conntrack -E -e BADMASK; echo $?
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): Bad parameter `BADMASK'
Try `conntrack -h' or 'conntrack --help' for more information.
2
```

```bash
# 삭제할 흐름이 없으면 0건 출력과 함께 1 로 끝난다
conntrack -D -p tcp --orig-port-dst 59999; echo $?
# conntrack v1.4.7 (conntrack-tools): 0 flow entries have been deleted.
# 1

# 단일 조회(-G) 대상이 없을 때도 1 로 끝난다
conntrack \
  -G \
  -p tcp \
  -s 192.0.2.1 \
  -d 192.0.2.2 \
  --sport 12345 \
  --dport 80; echo $?
# conntrack v1.4.7 (conntrack-tools): Operation failed: such conntrack doesn't exist
# 1
```



## 유스케이스

> 컨테이너 격리 네트워크에서 흐름 생성, 카운터 확인, 필터링, 실시간 감시, 개별 삭제, 전체 비우기까지 순서대로 실행합니다.

### 실습 준비

> 아래 블록을 실행하면 이 시트의 모든 예제가 돌아가는 Debian 12.15 컨테이너와 RFC 5737 문서 대역 가상 네트워크가 준비됩니다.

```bash
# OrbStack 환경이면 필요 시 소켓을 지정하고 전용 컨테이너를 띄운다 (컨테이너 밖 호스트에서 실행)
export DOCKER_HOST="unix://$HOME/.orbstack/run/docker.sock"
docker run -d --name cmd-sheet-conntrack --privileged debian:bookworm-slim sleep 3600

docker exec -i cmd-sheet-conntrack bash -c \
  'mkdir -p /tmp/cmd-conntrack-work && apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends conntrack iptables iproute2 netcat-openbsd'

# 이후 예는 컨테이너 안 셸에서 실행한다
docker exec -it cmd-sheet-conntrack bash
```

```bash
# 이후 모든 예제(「흐름 수와 포화율 확인」부터 여러 곳)가 쓰는 가상 네트워크를 만든다
cd /tmp/cmd-conntrack-work

ip netns add client
ip link add veth-c-host type veth peer name veth-c
ip link set veth-c netns client
ip addr add 192.0.2.1/24 dev veth-c-host
ip link set veth-c-host up
ip netns exec client ip addr add 192.0.2.2/24 dev veth-c
ip netns exec client ip link set lo up
ip netns exec client ip link set veth-c up
ip netns exec client ip route add default via 192.0.2.1

ip netns add server
ip link add veth-s-host type veth peer name veth-s
ip link set veth-s netns server
ip addr add 198.51.100.1/24 dev veth-s-host
ip addr add 198.51.100.10/24 dev veth-s-host
ip link set veth-s-host up
ip netns exec server ip addr add 198.51.100.2/24 dev veth-s
ip netns exec server ip link set lo up
ip netns exec server ip link set veth-s up
ip netns exec server ip route add default via 198.51.100.1

echo 1 > /proc/sys/net/ipv4/ip_forward
```

컨테이너 netns 안에서는 `iptables` 상태 기반 규칙이나 NAT 규칙을 넣기 전까지 `conntrack` 항목이 만들어지지 않습니다. 이 환경에서 규칙 추가 전 TCP 연결을 열었을 때 `conntrack -C` 는 `0` 그대로였습니다.

```bash
# 상태 추적 훅을 활성화하는 iptables 규칙을 넣는다 (규칙 없으면 count=0 유지)
iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
```

### 흐름 수와 포화율 확인

> `conntrack -C` 는 현재 개수만 반환하므로 반드시 상한 파일 `nf_conntrack_max` 와 나란히 두고 사용률을 계산합니다.

```bash
# 예시 TCP 연결(client·호스트)과 응답 없는 UDP 흐름을 만든다
ip netns exec server nc -k -l -p 8080 >/dev/null 2>&1 &
SRV_PID=$!
ip netns exec server nc -u -l -p 9090 >/dev/null 2>&1 &
UDP_SRV=$!
sleep 0.2

ip netns exec client bash -c \
  'exec 3<>/dev/tcp/198.51.100.2/8080; echo hello >&3; sleep 60' >/dev/null 2>&1 &
CLI_PID=$!
bash -c 'exec 4<>/dev/tcp/198.51.100.2/8080; echo host-check >&4; exec 4>&-'
echo "ping-udp" | ip netns exec client nc -u -w 1 198.51.100.2 9090 >/dev/null 2>&1 || true
sleep 0.3

# 현재 추적 중인 흐름 총수를 출력한다
#   -C   지정 테이블(기본 conntrack)의 현재 엔트리 개수를 출력한다
conntrack -C    # 3

# expectation 테이블의 엔트리 개수를 본다
conntrack -C expect    # 0

# nf_conntrack_max 대비 현재 포화율을 퍼센트로 계산한다
awk -v c="$(conntrack -C)" \
  '{printf "count=%d max=%d usage=%.4f%%\n", c, $1, (c/$1)*100}' \
  /proc/sys/net/netfilter/nf_conntrack_max
# count=3 max=327680 usage=0.0009%
```

이 컨테이너의 `nf_conntrack_max` 는 `327680` 이고 `nf_conntrack_buckets` 는 `262144` 입니다. 기본값 유도 규칙은 커널과 환경마다 다릅니다. 상한을 외우지 말고 해당 노드에서 직접 읽습니다.[^max-ns]

### CPU별 통계 카운터 판독

> `-S` 는 현재 개수가 아니라 커널이 코어별로 쌓아 둔 누적 실패·충돌 카운터를 출력합니다.

```bash
# CPU별 conntrack 통계 카운터를 확인한다
#   -S   커널 연결 추적 통계를 코어별 한 줄씩 출력한다
conntrack -S
```

```bash
# 결과
cpu=0   	found=0 invalid=0 insert=0 insert_failed=0 drop=0 early_drop=0 error=0 search_restart=0 clash_resolve=0 chaintoolong=0 
cpu=1   	found=0 invalid=0 insert=0 insert_failed=0 drop=0 early_drop=0 error=0 search_restart=0 clash_resolve=0 chaintoolong=0 
cpu=2   	found=0 invalid=0 insert=0 insert_failed=0 drop=0 early_drop=0 error=0 search_restart=0 clash_resolve=0 chaintoolong=0 
cpu=3   	found=0 invalid=0 insert=0 insert_failed=0 drop=0 early_drop=0 error=0 search_restart=0 clash_resolve=0 chaintoolong=0 
cpu=4   	found=0 invalid=0 insert=0 insert_failed=0 drop=0 early_drop=0 error=0 search_restart=0 clash_resolve=0 chaintoolong=0 
cpu=5   	found=0 invalid=0 insert=0 insert_failed=0 drop=0 early_drop=0 error=0 search_restart=0 clash_resolve=0 chaintoolong=0 
cpu=6   	found=0 invalid=0 insert=0 insert_failed=0 drop=0 early_drop=0 error=0 search_restart=0 clash_resolve=0 chaintoolong=0 
cpu=7   	found=0 invalid=0 insert=0 insert_failed=0 drop=0 early_drop=0 error=0 search_restart=0 clash_resolve=0 chaintoolong=0 
```

이 컨테이너에서는 정상 흐름만 만든 시점에 8개 CPU 값이 모두 `0` 이었습니다. 일반 패킷 흐름만으로는 `found`(NAT 튜플 충돌 확인)와 `insert`(`conntrack -I` 같은 직접 삽입)가 늘지 않습니다.[^stat] 운영 노드에서는 10초 간격으로 두 번 찍어 증가분을 비교합니다.

- `insert_failed` 와 `drop` 이 함께 오르면 SNAT 포트 고갈이나 멀티코어 5-튜플 경합을 의심합니다.
- `insert_failed` 없이 `early_drop` 과 `drop` 만 오르면 `nf_conntrack_max` 포화가 원인입니다.
- `chaintoolong` 이 오르면 해시 버킷(`nf_conntrack_buckets`) 대비 충돌 체인이 길어진 상태입니다.

### 흐름 목록 조회와 필터

> `-L` 은 기본적으로 모든 주소와 포트를 숫자로 찍습니다. `-p`·`-s`·`-d`·`--dport`·`--state`·`-u`·`-o` 조합으로 대상을 좁힙니다.

```bash
# 전체 흐름 목록을 조회한다
#   -L   지정 테이블(기본 conntrack)의 흐름 엔트리를 나열한다
conntrack -L
```

```bash
# 결과 (임시 포트 번호와 출력 순서는 실행마다 달라진다)
conntrack v1.4.7 (conntrack-tools): 3 flow entries have been shown.
udp      17 28 src=192.0.2.2 dst=198.51.100.2 sport=40032 dport=9090 [UNREPLIED] src=198.51.100.2 dst=192.0.2.2 sport=9090 dport=40032 mark=0 use=1
tcp      6 431998 ESTABLISHED src=192.0.2.2 dst=198.51.100.2 sport=36050 dport=8080 src=198.51.100.2 dst=192.0.2.2 sport=8080 dport=36050 [ASSURED] mark=0 use=1
tcp      6 118 TIME_WAIT src=198.51.100.1 dst=198.51.100.2 sport=45468 dport=8080 src=198.51.100.2 dst=198.51.100.1 sport=8080 dport=45468 [ASSURED] mark=0 use=1
```

세 번째 숫자(`28`, `431998`, `118`)는 만료까지 남은 수명(초)입니다. `[ASSURED]` 는 양방향 응답을 받아 `early_drop` 에서 보호되는 흐름입니다. `[UNREPLIED]` 는 아직 응답이 없는 흐름입니다.

```bash
# UDP 흐름만 골라 조회한다
#   -p   L4 프로토콜(tcp·udp·icmp 등)로 거른다
conntrack -L -p udp
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): 1 flow entries have been shown.
udp      17 28 src=192.0.2.2 dst=198.51.100.2 sport=40032 dport=9090 [UNREPLIED] src=198.51.100.2 dst=192.0.2.2 sport=9090 dport=40032 mark=0 use=1
```

```bash
# 원본 방향 출발지(-s)와 목적지(-d)로 거른다
#   -s   원본 방향 출발지 IP 주소(--orig-src)
#   -d   원본 방향 목적지 IP 주소(--orig-dst)
conntrack -L -s 192.0.2.2 -d 198.51.100.2
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): 2 flow entries have been shown.
udp      17 28 src=192.0.2.2 dst=198.51.100.2 sport=40032 dport=9090 [UNREPLIED] src=198.51.100.2 dst=192.0.2.2 sport=9090 dport=40032 mark=0 use=1
tcp      6 431998 ESTABLISHED src=192.0.2.2 dst=198.51.100.2 sport=36050 dport=8080 src=198.51.100.2 dst=192.0.2.2 sport=8080 dport=36050 [ASSURED] mark=0 use=1
```

```bash
# TCP 목적지 포트와 연결 상태로 좁힌다 (-p tcp 를 반드시 앞에 둔다)
#   --dport   원본 방향 목적지 포트(--orig-port-dst 의 별칭)
#   --state   TCP 상태(ESTABLISHED·TIME_WAIT·SYN_SENT 등)로 거른다
conntrack \
  -L \
  -p tcp \
  --dport 8080 \
  --state ESTABLISHED
```

```bash
# 결과 (임시 포트 번호는 실행마다 달라진다)
conntrack v1.4.7 (conntrack-tools): 1 flow entries have been shown.
tcp      6 431998 ESTABLISHED src=192.0.2.2 dst=198.51.100.2 sport=36050 dport=8080 src=198.51.100.2 dst=192.0.2.2 sport=8080 dport=36050 [ASSURED] mark=0 use=1
```

`--state TIME_WAIT` 로 바꾸면 `TIME_WAIT` 항목만 추릴 수 있습니다. 응답을 받은 흐름만 보려면 `-u ASSURED`, 미응답 흐름만 보려면 `-u UNREPLIED` 를 씁니다.

```bash
# 앞선 연결 중 종료 직후 TIME_WAIT 상태인 TCP 항목만 조회한다
conntrack -L -p tcp --state TIME_WAIT
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): 1 flow entries have been shown.
tcp      6 118 TIME_WAIT src=198.51.100.1 dst=198.51.100.2 sport=45468 dport=8080 src=198.51.100.2 dst=198.51.100.1 sport=8080 dport=45468 [ASSURED] mark=0 use=1
```

```bash
# L3 프로토콜 이름·번호(ipv4 2)까지 함께 본다
#   -o   출력 형식(extended·timestamp·ktimestamp·id·xml·labels)을 지정한다
conntrack -L -o extended
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): 3 flow entries have been shown.
ipv4     2 udp      17 28 src=192.0.2.2 dst=198.51.100.2 sport=40032 dport=9090 [UNREPLIED] src=198.51.100.2 dst=192.0.2.2 sport=9090 dport=40032 mark=0 use=1
ipv4     2 tcp      6 431998 ESTABLISHED src=192.0.2.2 dst=198.51.100.2 sport=36050 dport=8080 src=198.51.100.2 dst=192.0.2.2 sport=8080 dport=36050 [ASSURED] mark=0 use=1
ipv4     2 tcp      6 118 TIME_WAIT src=198.51.100.1 dst=198.51.100.2 sport=45468 dport=8080 src=198.51.100.2 dst=198.51.100.1 sport=8080 dport=45468 [ASSURED] mark=0 use=1
```

### NAT 양방향 튜플 읽기

> DNAT·SNAT 를 거친 흐름은 한 줄 안에 원본 방향 튜플과 응답 방향 튜플 두 쌍이 서로 다른 IP·포트로 나란히 찍힙니다.

```bash
# 앞선 client 연결을 닫아 서버 nc 리스너를 비운 뒤 NAT 규칙을 추가한다
kill "$CLI_PID" 2>/dev/null || true
wait "$CLI_PID" 2>/dev/null || true

# DNAT(203.0.113.10:80 -> 198.51.100.2:8080)와 SNAT(198.51.100.10) 규칙을 추가한다
iptables \
  -t nat \
  -A PREROUTING \
  -d 203.0.113.10 \
  -p tcp \
  --dport 80 \
  -j DNAT \
  --to-destination 198.51.100.2:8080

iptables \
  -t nat \
  -A POSTROUTING \
  -s 192.0.2.0/24 \
  -o veth-s-host \
  -j SNAT \
  --to-source 198.51.100.10

# NAT 규칙을 거치는 TCP 연결을 연다
ip netns exec client bash -c \
  'exec 3<>/dev/tcp/203.0.113.10/80; echo nat-hi >&3; sleep 60' >/dev/null 2>&1 &
NAT_CLI=$!
sleep 0.4

# SNAT 변환이 걸린 흐름만 골라 조회한다 (IP 를 붙이면 해당 SNAT IP 로 거른다)
#   -n   SNAT 변환된 흐름만 거른다 (--src-nat [ip])
conntrack -L -n 198.51.100.10
```

```bash
# 결과 (임시 포트 번호는 실행마다 달라진다)
conntrack v1.4.7 (conntrack-tools): 1 flow entries have been shown.
tcp      6 431999 ESTABLISHED src=192.0.2.2 dst=203.0.113.10 sport=50550 dport=80 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50550 [ASSURED] mark=0 use=1
```

위 한 줄을 두 쌍으로 끊어 읽으면 DNAT 와 SNAT 변환 결과가 한눈에 드러납니다.

- 원본 방향: `src=192.0.2.2 dst=203.0.113.10 sport=50550 dport=80` (클라이언트 송신 헤더)
- 응답 방향: `src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50550` (서버 응답 기대 헤더)

원본 `dst=203.0.113.10:80` 이 응답 `src=198.51.100.2:8080` 으로 바뀌어 DNAT 이 적용됐습니다. 원본 `src=192.0.2.2` 가 응답 `dst=198.51.100.10` 으로 바뀌어 SNAT 도 함께 적용됐습니다.

```bash
# DNAT 변환된 흐름을 거를 때는 원래 VIP 가 아니라 변환된 목적지 IP 를 넘긴다
#   -g   DNAT 변환된 흐름만 거른다 (--dst-nat [ip])
conntrack -L -g 203.0.113.10    # conntrack v1.4.7 (conntrack-tools): 0 flow entries have been shown.
conntrack -L -g 198.51.100.2
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): 1 flow entries have been shown.
tcp      6 431999 ESTABLISHED src=192.0.2.2 dst=203.0.113.10 sport=50550 dport=80 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50550 [ASSURED] mark=0 use=1
```

```bash
# 커널 내부 고유 ID 와 함께 extended 형식으로 조회한다
#   -f   L3 프로토콜(ipv4·ipv6)로 거른다
conntrack \
  -L \
  -f ipv4 \
  -p tcp \
  --dport 80 \
  -o extended,id
```

```bash
# 결과 (임시 포트와 id 는 실행마다 달라진다)
conntrack v1.4.7 (conntrack-tools): 1 flow entries have been shown.
ipv4     2 tcp      6 431999 ESTABLISHED src=192.0.2.2 dst=203.0.113.10 sport=50550 dport=80 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50550 [ASSURED] mark=0 use=1 id=3655066643
```

위 `-o extended,id` 출력에서 `id=` 는 흐름을 추적·갱신하는 식별자입니다. `use=` 는 현재 커널 참조 카운트이며 `-G` 조회 중에는 `use=2` 로 찍힙니다.

### 실시간 이벤트 감시

> `-E` 는 테이블을 통째로 덤프하지 않고 흐름이 생기거나 상태가 바뀌고 지워지는 순간만 Netlink 스트림으로 찍습니다.

```bash
# 앞선 NAT 연결을 닫아 리스너가 새 연결을 즉시 받게 한 뒤 감시를 시작한다
kill "$NAT_CLI" 2>/dev/null || true
wait "$NAT_CLI" 2>/dev/null || true

# 새 흐름 생성, 상태 전이, 삭제 이벤트를 시각과 함께 기록한다
#   -E   실시간 연결 추적 이벤트를 스트림으로 출력한다
#   -e   받을 이벤트 마스크(NEW·UPDATE·DESTROY)를 쉼표로 고른다
conntrack \
  -E \
  -e NEW,UPDATE,DESTROY \
  -o timestamp > /tmp/cmd-conntrack-work/ev.out 2>&1 &
EV_PID=$!
sleep 0.3

ip netns exec client bash -c \
  'exec 3<>/dev/tcp/203.0.113.10/80; echo bye >&3; exec 3>&-'
sleep 0.4
kill -INT "$EV_PID"
wait "$EV_PID" 2>/dev/null || true

cat /tmp/cmd-conntrack-work/ev.out
```

```bash
# 결과 (시각과 임시 포트, 종료 전이 순서 일부는 실행마다 달라진다)
[1798184733.315529]	    [NEW] tcp      6 120 SYN_SENT src=192.0.2.2 dst=203.0.113.10 sport=50552 dport=80 [UNREPLIED] src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50552
[1798184733.315624]	 [UPDATE] tcp      6 60 SYN_RECV src=192.0.2.2 dst=203.0.113.10 sport=50552 dport=80 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50552
[1798184733.315684]	 [UPDATE] tcp      6 432000 ESTABLISHED src=192.0.2.2 dst=203.0.113.10 sport=50552 dport=80 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50552 [ASSURED]
[1798184733.315695]	 [UPDATE] tcp      6 120 FIN_WAIT src=192.0.2.2 dst=203.0.113.10 sport=50552 dport=80 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50552 [ASSURED]
[1798184733.315820]	 [UPDATE] tcp      6 30 LAST_ACK src=192.0.2.2 dst=203.0.113.10 sport=50552 dport=80 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50552 [ASSURED]
[1798184733.315836]	 [UPDATE] tcp      6 120 TIME_WAIT src=192.0.2.2 dst=203.0.113.10 sport=50552 dport=80 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=50552 [ASSURED]
conntrack v1.4.7 (conntrack-tools): 6 flow events have been shown.
```

대량 이벤트 환경에서 `ENOBUFS` 가 뜨면 `-b` 로 Netlink 수신 버퍼 바이트 수를 늘립니다.[^buf] 리눅스 커널은 `SO_RCVBUF` 요청값을 내부적으로 2배 잡아 설정합니다.

```bash
# Netlink 수신 버퍼를 4MiB(커널 실제 설정 8MiB)로 키워 NEW 이벤트만 받는다
#   -b   Netlink 소켓 수신 버퍼 크기(바이트)를 지정한다
conntrack \
  -E \
  -b 4194304 \
  -e NEW > /tmp/cmd-conntrack-work/buf.out 2>&1 &
BUF_PID=$!
sleep 0.3
kill -INT "$BUF_PID"
wait "$BUF_PID" 2>/dev/null || true
cat /tmp/cmd-conntrack-work/buf.out
```

```bash
# 결과 (즉시 SIGINT 로 종료했을 때)
NOTICE: Netlink socket buffer size has been set to 8388608 bytes.
conntrack v1.4.7 (conntrack-tools): 0 flow events have been shown.
```

### 특정 흐름 삭제와 전체 비우기

> 방화벽 차단 규칙을 뒤에 추가해도 기존 연결은 유지됩니다. 특정 5-튜플만 `-D` 로 지워 재평가를 유도합니다.

```bash
# 앞선 80번 흐름과 섞이지 않게 8081번 DNAT 규칙을 추가한다
iptables \
  -t nat \
  -A PREROUTING \
  -d 203.0.113.10 \
  -p tcp \
  --dport 8081 \
  -j DNAT \
  --to-destination 198.51.100.2:8080

# DESTROY 감시는 반드시 흐름 생성 전에 켠다 (nf_conntrack_events=2)
conntrack \
  -E \
  -e DESTROY \
  -o timestamp > /tmp/cmd-conntrack-work/destroy.out 2>&1 &
DEST_PID=$!
sleep 0.3

# 직렬로 NAT TCP 연결 3건을 열어 리스너 대기열 경합 없이 흐름을 만든다
for i in 1 2 3; do
  ip netns exec client bash -c \
    'exec 3<>/dev/tcp/203.0.113.10/8081; echo "del-$1" >&3; exec 3>&-' _ "$i"
done
sleep 0.3

# 현재 전체 흐름 수(기존 5건 + 새 3건)를 확인하고 첫 번째 흐름의 출발지 포트를 뽑는다
#   -D        조건에 맞는 흐름 엔트리를 삭제한다
#   --sport   원본 방향 출발지 포트(--orig-port-src 의 별칭)
conntrack -C    # 8

S1=$(conntrack -L -p tcp -s 192.0.2.2 -d 203.0.113.10 --dport 8081 2>/dev/null \
  | head -n 1 \
  | awk '{for(i=1;i<=NF;i++) if($i~/^sport=/){sub("sport=","",$i); print $i; exit}}')

conntrack \
  -D \
  -p tcp \
  -s 192.0.2.2 \
  -d 203.0.113.10 \
  --sport "$S1" \
  --dport 8081
```

```bash
# 결과 (지운 뒤 conntrack -C 는 7 로 줄어든다)
conntrack v1.4.7 (conntrack-tools): 1 flow entries have been deleted.
tcp      6 119 TIME_WAIT src=192.0.2.2 dst=203.0.113.10 sport=55690 dport=8081 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=55690 [ASSURED] mark=0 use=1
```

이 환경은 `nf_conntrack_events=2`(auto)로 동작합니다. 흐름 생성 전에 `-E -e DESTROY` 를 켜 두어야 `[USERSPACE]` 표식이 달린 삭제 이벤트가 기록됩니다.[^events]

```bash
# --sport 없이 지우면 일치하는 나머지 흐름 2건이 한꺼번에 삭제된다
conntrack \
  -D \
  -p tcp \
  -s 192.0.2.2 \
  -d 203.0.113.10 \
  --dport 8081
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): 2 flow entries have been deleted.
tcp      6 119 TIME_WAIT src=192.0.2.2 dst=203.0.113.10 sport=55698 dport=8081 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=55698 [ASSURED] mark=0 use=1
tcp      6 119 TIME_WAIT src=192.0.2.2 dst=203.0.113.10 sport=55714 dport=8081 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=55714 [ASSURED] mark=0 use=1
```

```bash
# 백그라운드 DESTROY 감시를 끝내고 기록된 이벤트 3건을 확인한다
sleep 0.2
kill -INT "$DEST_PID"
wait "$DEST_PID" 2>/dev/null || true
cat /tmp/cmd-conntrack-work/destroy.out
```

```bash
# 결과 (시각·임시 포트·portid 는 실행마다 달라진다)
[1798184734.649262]	[DESTROY] tcp      6 119 TIME_WAIT src=192.0.2.2 dst=203.0.113.10 sport=55690 dport=8081 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=55690 [ASSURED] [USERSPACE] portid=3024920492 progname=conntrack
[1798184734.651552]	[DESTROY] tcp      6 119 TIME_WAIT src=192.0.2.2 dst=203.0.113.10 sport=55698 dport=8081 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=55698 [ASSURED] [USERSPACE] portid=4189412444
[1798184734.651666]	[DESTROY] tcp      6 119 TIME_WAIT src=192.0.2.2 dst=203.0.113.10 sport=55714 dport=8081 src=198.51.100.2 dst=198.51.100.10 sport=8080 dport=55714 [ASSURED] [USERSPACE] portid=4189412444
conntrack v1.4.7 (conntrack-tools): 3 flow events have been shown.
```

운영 호스트에서 `conntrack -F` 를 습관적으로 치지 마십시오. 모든 활성 상태와 NAT 매핑이 지워져 기존 통신이 끊어집니다.[^flush] 아래 예는 격리된 컨테이너에서만 실행했습니다.

```bash
# 격리 컨테이너의 테이블 전체를 비운다 (운영 서버 실행 금지)
#   -F   지정 테이블의 모든 흐름 엔트리를 즉시 삭제한다
conntrack -C    # 5
conntrack -F    # conntrack v1.4.7 (conntrack-tools): connection tracking table has been emptied.
conntrack -C    # 0
```



## 주의사항과 동작 원리

> 옵션 이름 혼동, 포트·경합 병목, 컨테이너 격리 제약처럼 실무에서 자주 걸리는 함정과 원인을 모았습니다.

### 숫자 출력이 아닌 SNAT 필터 -n

> `conntrack -L -n` 은 `iptables` 의 `--numeric` 과 달리 SNAT 변환된 흐름만 거르는 `--src-nat` 옵션입니다.[^src-nat]

```bash
# 앞선 NAT 규칙을 비우고 일반 TCP·UDP 흐름 3건을 새로 만든다
iptables -t nat -F
ip netns exec client bash -c \
  'exec 3<>/dev/tcp/198.51.100.2/8080; echo plain >&3; sleep 60' >/dev/null 2>&1 &
PLAIN_CLI=$!
bash -c 'exec 4<>/dev/tcp/198.51.100.2/8080; echo host-check >&4; exec 4>&-'
echo "ping-udp" | ip netns exec client nc -u -w 1 198.51.100.2 9090 >/dev/null 2>&1 || true
sleep 0.3

# SNAT 규칙 없이 일반 TCP·UDP 흐름만 있는 상태에서 -n 을 붙이면 0건이 나온다
conntrack -L -n    # conntrack v1.4.7 (conntrack-tools): 0 flow entries have been shown.

# 원본 IP(192.0.2.2)를 -n 인자로 주어도 SNAT 변환이 없어 역시 0건이다
conntrack -L -n 192.0.2.2    # conntrack v1.4.7 (conntrack-tools): 0 flow entries have been shown.
```

`conntrack` 은 역방향 DNS 조회 없이 IP 와 포트를 숫자로 출력합니다. DNAT 필터 `-g` 는 원래 VIP 가 아닌 변환된 목적지 IP 를 받습니다. `--any-nat`(`-j`)은 SNAT 와 DNAT 를 모두 맞춥니다.

### 옵션 순서와 명령 조합 제약

> `--dport` 와 `--state` 는 반드시 `-p tcp` 뒤에 써야 합니다. 명령마다 허용하는 옵션도 엄격히 나뉩니다.

```bash
# -p tcp 보다 --dport 를 먼저 쓰면 파서가 알 수 없는 옵션으로 거부한다 (종료 코드 2)
conntrack -L --dport 80 -p tcp
# conntrack v1.4.7 (conntrack-tools): unknown option `--dport'
# Try `conntrack -h' or 'conntrack --help' for more information.

# -p 없이 --state 만 써도 같은 오류가 난다 (종료 코드 2)
conntrack -L --state ESTABLISHED
# conntrack v1.4.7 (conntrack-tools): unknown option `--state'
# Try `conntrack -h' or 'conntrack --help' for more information.

# -C 는 프로토콜 필터를 받지 않는다 (종료 코드 2)
conntrack -C -p tcp
# conntrack v1.4.7 (conntrack-tools): Illegal option `--protonum' with this command
# Try `conntrack -h' or 'conntrack --help' for more information.

# -b 는 -E 전용이라 -L 과 함께 쓰면 거부된다 (종료 코드 2)
conntrack -L -b 4194304
# conntrack v1.4.7 (conntrack-tools): Illegal option `--buffer-size' with this command
# Try `conntrack -h' or 'conntrack --help' for more information.

# -z(카운터 원자적 초기화)는 필터 옵션과 함께 쓸 수 없다 (종료 코드 2)
conntrack -L -p tcp --dport 80 -z
# conntrack v1.4.7 (conntrack-tools): Can't use -z with filtering parameters
# Try `conntrack -h' or 'conntrack --help' for more information.
```

`-e` 이벤트 마스크도 `-L` 과 같이 쓰면 거부됩니다. 이때 오류는 `Illegal option '--event-mask' with this command` 이고 종료 코드는 `2` 입니다.

### 여유 중 insert_failed 발생

> `conntrack -C` 가 `nf_conntrack_max` 에 한참 못 미쳐도 SNAT 포트 고갈이나 멀티코어 경합 때문에 `insert_failed` 와 `drop` 이 늘어날 수 있습니다.

- 증상 확인(미실행, 매뉴얼·소스 기준): 컨테이너에서 6만 개 가까운 포트를 소진하지 못해 재현하지 않았습니다. 운영 호스트에서는 `conntrack -S` 를 10초 간격으로 찍어 `insert_failed`·`drop` 증가분을 함께 봅니다.
- 원인: 같은 목적지·출구 IP 의 가용 소스 포트가 바닥날 때 발생합니다. 여러 코어가 `POSTROUTING` 에서 같은 5-튜플을 골라 `CONFIRM` 시점에 충돌해도 삽입이 실패합니다.
- 대응: `nf_conntrack_max` 를 올려도 풀리지 않습니다. SNAT·MASQUERADE 규칙에 `--random-fully` 를 붙이거나 출구 IP 풀과 연결 재사용을 넓힙니다.

### tcp_loose와 비대칭 INVALID

> `nf_conntrack_tcp_loose` 기본값은 `1` 이어서 `SYN` 을 못 본 중도 `ACK` 패킷으로 새 흐름 항목을 만들어 버립니다.[^loose]

```bash
# 이 컨테이너에서도 644 권한으로 읽기와 쓰기가 가능하다
cat /proc/sys/net/netfilter/nf_conntrack_tcp_loose    # 1
echo 0 > /proc/sys/net/netfilter/nf_conntrack_tcp_loose
cat /proc/sys/net/netfilter/nf_conntrack_tcp_loose    # 0
echo 1 > /proc/sys/net/netfilter/nf_conntrack_tcp_loose
```

비대칭 경로에서 리턴 `SYN-ACK` 만 들어오면 `INVALID` 로 분류됩니다. 이어지는 데이터 `ACK` 는 `tcp_loose=1` 에서 `ESTABLISHED` 로 픽업됩니다. 값이 `0` 이면 중도 픽업이 꺼져 `ACK` 도 `INVALID` 가 됩니다. 실제 차단 여부는 `INVALID DROP` 규칙 유무가 가릅니다.

### 권한 요구와 컨테이너 sysctl 제약

> `conntrack` 은 `root` 또는 `CAP_NET_ADMIN` 이 필요합니다. 일부 커널 sysctl 은 컨테이너 네임스페이스에서 읽기 전용입니다.[^max-ns]

```bash
# 일반 사용자(nobody)로 -L·-S 를 실행하면 모두 종료 코드 1 로 실패한다
su -s /bin/sh nobody -c 'conntrack -L'
# conntrack v1.4.7 (conntrack-tools): Operation failed: sorry, you must be root or get CAP_NET_ADMIN capability to do this

su -s /bin/sh nobody -c 'conntrack -S'
# conntrack v1.4.7 (conntrack-tools): Can't open /proc interface

# -C 는 stderr 오류와 함께 종료 코드 1 을 돌려주지만 stdout 에 count 값(3)은 찍힌다
su -s /bin/sh nobody -c 'conntrack -C'; echo "rc=$?"
```

```bash
# 결과
conntrack v1.4.7 (conntrack-tools): Operation failed: sorry, you must be root or get CAP_NET_ADMIN capability to do this
3
rc=1
```

```bash
# 컨테이너 netns 안에서는 nf_conntrack_max 가 444 읽기 전용이라 쓸 수 없다
stat -c '%a' /proc/sys/net/netfilter/nf_conntrack_max    # 444
echo 327680 > /proc/sys/net/netfilter/nf_conntrack_max
# bash: /proc/sys/net/netfilter/nf_conntrack_max: Permission denied
```

`nf_conntrack_buckets` 와 `nf_conntrack_max` 조정은 노드 호스트에서 해야 합니다(미실행, 매뉴얼 기준). 이 컨테이너에는 `sysctl` 바이너리가 없습니다. `/proc/net/nf_conntrack` 과 `/proc/net/stat/nf_conntrack` 도 존재하지 않습니다.

### 대량 트래픽에서 필터 없는 -L 부담

> 수십만~수백만 엔트리가 쌓인 운영 서버에서 필터 없이 `conntrack -L` 을 치면 커널 해시 테이블 전체를 덤프하느라 CPU 와 Netlink 버퍼 부담이 커집니다(미실행, 매뉴얼 기준).

먼저 `conntrack -C` 와 `conntrack -S` 로 포화율과 실패 카운터를 확인합니다. 개별 흐름은 `-p`·`-s`·`-d`·`--dport` 필터로 좁힙니다. 실시간 감시가 목적이면 `-E` 와 `-b` 를 씁니다.

### timestamp와 ktimestamp 차이

> `-o timestamp` 는 유저스페이스 이벤트 수신 시각을 찍는 옵션이라 `-L` 목록 출력에서는 아무 시각도 붙지 않습니다.[^output]

```bash
# 이 컨테이너 커널에는 nf_conntrack_timestamp sysctl 이 없다
ls /proc/sys/net/netfilter/nf_conntrack_timestamp
# ls: cannot access '/proc/sys/net/netfilter/nf_conntrack_timestamp': No such file or directory

# 따라서 -L -o timestamp 는 일반 -L 과 같은 줄만 출력한다
conntrack -L -o timestamp
```

```bash
# 결과 (임시 포트 번호와 출력 순서는 실행마다 달라진다)
conntrack v1.4.7 (conntrack-tools): 3 flow entries have been shown.
tcp      6 431999 ESTABLISHED src=192.0.2.2 dst=198.51.100.2 sport=36066 dport=8080 src=198.51.100.2 dst=192.0.2.2 sport=8080 dport=36066 [ASSURED] mark=0 use=1
udp      17 29 src=192.0.2.2 dst=198.51.100.2 sport=59865 dport=9090 [UNREPLIED] src=198.51.100.2 dst=192.0.2.2 sport=9090 dport=59865 mark=0 use=1
tcp      6 119 TIME_WAIT src=198.51.100.1 dst=198.51.100.2 sport=45484 dport=8080 src=198.51.100.2 dst=198.51.100.1 sport=8080 dport=45484 [ASSURED] mark=0 use=1
```

흐름 시작 시각은 `-o ktimestamp` 로 볼 수 있습니다. 단 커널에서 `nf_conntrack_timestamp=1` 을 지원하고 켜야 합니다(미실행, 매뉴얼 기준).

### 실습 정리

```bash
# 컨테이너 밖 호스트에서 실행한다. 임시 파일과 백그라운드 프로세스도 함께 지워진다
docker rm -fv cmd-sheet-conntrack
```



## 관련 문서

> 진단 도구 선택, 패킷 폐기 지점, 비대칭 경로, 방화벽 규칙 문법은 아래 문서에서 이어서 봅니다.

- [무엇을 보려면 무엇을 치는가](../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md) — `tcpdump`·`ss`·`conntrack`·`ethtool -S` 관측 단위 비교
- [패킷이 사라지는 네 자리](../../network/03-02.%ED%8C%A8%ED%82%B7%EC%9D%B4%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EB%84%A4%20%EC%9E%90%EB%A6%AC.md) — `nf_conntrack_max` 포화와 SNAT `insert_failed`·`early_drop` 구분
- [호스트 라우팅·비대칭 경로와 상태 장비](../../network/06-01.%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EB%B9%84%EB%8C%80%EC%B9%AD%20%EA%B2%BD%EB%A1%9C%EC%99%80%20%EC%83%81%ED%83%9C%20%EC%9E%A5%EB%B9%84.md) — `nf_conntrack_tcp_loose=1` 비대칭 픽업과 `INVALID` 처리 원리
- [iptables 참조 시트](./iptables.md) — 상태 추적 규칙(`-m conntrack --ctstate`)과 DNAT·SNAT 설정법



## 참고 자료

> 검증은 OrbStack Debian 12.15 컨테이너에서 했고, 옵션과 종료 코드·커널 sysctl 설명은 아래 1차 자료와 대조했습니다.

- 검증 환경: OrbStack Docker `29.8.2`, Debian `12.15` (`debian:bookworm-slim`, `--privileged`), 커널 `7.2.12-orbstack-00394-gbecdd6130068`, 2026-12-25
- 패키지 버전: `conntrack 1:1.4.7-1+b2`, `iptables 1.8.9-2` (`iptables v1.8.9 (nf_tables)`), `iproute2 6.1.0-3`, `netcat-openbsd 1.219-1`
- [conntrack(8) — Debian Bookworm man page](https://manpages.debian.org/bookworm/conntrack/conntrack.8.en.html)
- [Linux Kernel Documentation — nf_conntrack-sysctl](https://docs.kernel.org/networking/nf_conntrack-sysctl.html)
- [Netfilter conntrack-tools 프로젝트](https://www.netfilter.org/projects/conntrack-tools/)
- [Linux kernel v6.12 — nf_conntrack_core.c](https://github.com/torvalds/linux/blob/v6.12/net/netfilter/nf_conntrack_core.c)

[^env]: 컨테이너에서 `conntrack --version` 은 `conntrack v1.4.7 (conntrack-tools)` 를, `command -v conntrack` 은 `/usr/sbin/conntrack` 을 출력했습니다.
[^stat]: Linux v6.12 `net/netfilter/nf_conntrack_core.c`. `insert` 는 `nf_conntrack_hash_check_insert`(L934, ctnetlink 직접 삽입 경로)에서만, `found` 는 `nf_conntrack_tuple_taken`(L1386, NAT 튜플 충돌 확인)에서만 증가하며, `early_drop_list`(L1423)는 `IPS_ASSURED_BIT` 가 없는 흐름만 지웁니다.
[^exit]: `conntrack(8)` DIAGNOSTICS. "The exit code is 0 for correct function. Errors which appear to be caused by invalid command line parameters cause an exit code of 2. Any other errors cause an exit code of 1."
[^max-ns]: Linux 커널 `nf_conntrack-sysctl.rst`. `nf_conntrack_buckets` 는 "only writeable in the initial net namespace" 로 제한되며, 기본 `nf_conntrack_max` 는 `nf_conntrack_buckets` 와 같게 잡힌다고 적혀 있습니다.
[^buf]: `conntrack(8)` `-b, --buffer-size value`. "Set the Netlink socket buffer size in bytes. This option is useful if the command line tool reports ENOBUFS errors."
[^events]: Linux 커널 `nf_conntrack-sysctl.rst`. `nf_conntrack_events` 의 `2 - auto (default)` 는 "allocates the extension if a userspace program is listening to ctnetlink events" 로 동작합니다.
[^flush]: `conntrack(8)` `-F, --flush`. "Flush the whole given table"
[^src-nat]: `conntrack(8)` `-n, --src-nat`·`-g, --dst-nat`·`-j, --any-nat`. 각각 source NAT, destination NAT, any NAT 연결 필터링 옵션으로 정의됩니다.
[^loose]: Linux 커널 `nf_conntrack-sysctl.rst`. `nf_conntrack_tcp_loose` 기본값은 `not 0 - enabled (default)` 이며 `0` 이면 이미 수립된 연결의 중도 픽업을 끕니다.
[^output]: `conntrack(8)` `-o, --output [extended,xml,save,timestamp,id,ktimestamp,labels]`. "With ktimestamp, it displays the in-kernel timestamp available since 2.6.38 (you can enable it via the sysctl(8) key net.netfilter.nf_conntrack_timestamp)."
