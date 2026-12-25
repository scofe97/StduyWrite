---
title: nft 참조 시트
tags: [linux, cheatsheet, network, netfilter, nftables, firewall, cli, reference]
status: draft
source:
  - nft(8) — Netfilter nftables manual page (https://www.netfilter.org/projects/nftables/manpage.html)
  - Debian Bookworm nft(8) — nftables 1.0.6-2+deb12u2 (https://manpages.debian.org/bookworm/nftables/nft.8.en.html)
  - nftables wiki — Netfilter hooks (https://wiki.nftables.org/wiki-nftables/index.php/Netfilter_hooks)
  - nftables wiki — Atomic rule replacement (https://wiki.nftables.org/wiki-nftables/index.php/Atomic_rule_replacement)
  - Red Hat Enterprise Linux 8 — Getting started with nftables (https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/configuring_and_managing_networking/getting-started-with-nftables_configuring-and-managing-networking)
allow:
  - 192.0.2.1 · 192.0.2.2 · 192.0.2.0/24 · 2001:db8:1::1 · 2001:db8:1::2 · 2001:db8:1::/64  # RFC 5737·RFC 3849 문서용 예시 주소
related:
  - ../../network/03-02.%ED%8C%A8%ED%82%B7%EC%9D%B4%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EB%84%A4%20%EC%9E%90%EB%A6%AC.md
  - ../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md
  - ./iptables.md
  - ./firewall-cmd.md
  - ./conntrack.md
updated: 2026-12-25
---

# nft 참조 시트

---

> 리눅스 커널 `nf_tables` 서브시스템의 테이블·체인·규칙·집합을 관리하고 원자적으로 교체하는 `nft` 사용법을 컨테이너 실측 출력으로 모았습니다.

## 개요

> `nft` 는 `iptables`·`ip6tables`·`arptables`·`ebtables` 가 나뉘어 다루던 패킷 필터링과 NAT 를 단일 도구와 계층으로 묶은 CLI 입니다.

이 명령은 `nftables` 패키지(`1.0.6-2+deb12u2`)의 외부 바이너리 `/usr/sbin/nft` 입니다. 모든 출력은 Debian 12.15 `--privileged` 컨테이너(커널 `7.2.12-orbstack-00394-gbecdd6130068`)에서 실측했습니다. macOS 에는 `nft` 가 없습니다(`command -v nft` 빈 출력).[^env]

Netfilter 훅의 위치와 conntrack 개입 시점은 [패킷이 사라지는 네 자리](../../network/03-02.%ED%8C%A8%ED%82%B7%EC%9D%B4%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EB%84%A4%20%EC%9E%90%EB%A6%AC.md)를 먼저 봅니다. ICMP 4타입 선별 허용의 배경은 [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)에 있습니다.



## 핵심 문법

> 전역 옵션 뒤에 동사(`add`·`insert`·`replace`·`delete`·`list`·`flush`)와 객체(`table`·`chain`·`rule`·`set`·`map`·`ruleset`)를 붙여 대상을 고릅니다.

```bash
# 호출 형태 (nft --help 의 Usage)
# Usage: nft [ options ] [ cmds... ]

# 테이블과 base chain 을 만들고 현재 규칙을 조회한다 (테이블·체인 생성과 조회)
nft add table <패밀리> <테이블>
nft 'add chain <패밀리> <테이블> <체인> { type <타입> hook <훅> priority <우선순위>; policy <정책>; }'
nft -n -a list ruleset

# handle 번호로 규칙을 끼우거나 바꾸고 지운다 (규칙 추가·삽입과 핸들 삭제)
nft insert rule <패밀리> <테이블> <체인> position <번호> <조건> <판정>
nft delete rule <패밀리> <테이블> <체인> handle <번호>

# 연결 상태·익명 집합·명명 집합·맵을 사용한다 (상태 추적과 익명·명명 집합)
nft add rule <패밀리> <테이블> <체인> ct state established,related accept
nft add set <패밀리> <테이블> <집합> '{ type inet_service; }'
nft add map <패밀리> <테이블> <맵> '{ type inet_proto : verdict; }'

# 속도 제한·카운터·로그를 걸어 트래픽을 관측한다 (속도 제한·카운터·로그)
nft 'add rule <패밀리> <테이블> <체인> <조건> limit rate 1/second burst 2 packets counter accept'

# 파일 문법을 검사한 뒤 원자적으로 교체한다 (검증과 원자적 파일 적용)
nft -c -f <파일>
nft -f <파일>

# 패킷이 어떤 규칙을 타는지 실시간 추적한다 (패킷 매칭 추적)
nft -n monitor trace
```

### 계층과 패밀리·훅·우선순위

```bash
# 객체 계층: family -> table -> chain(base 또는 regular) -> rule / set / map

# 주소 패밀리(family) 6종과 지원 훅(hook)
#   ip      IPv4 전용. 훅: prerouting, input, forward, output, postrouting
#   ip6     IPv6 전용. 훅: prerouting, input, forward, output, postrouting
#   inet    IPv4+IPv6 통합. 훅: prerouting, input, forward, output, postrouting, ingress
#   arp     IPv4 ARP 전용. 훅: input, output
#   bridge  L2 브리지 통과 프레임. 훅: prerouting, input, forward, output, postrouting
#   netdev  특정 NIC 직결(L3 진입 전·출구). 훅: ingress, egress

# base chain 속성 (type·hook·priority 모두 필수; 일부만 적으면 문법 오류, 중괄호 블록 전체 생략 시 일반 사용자 정의 체인)
#   type      filter(차단·허용), nat(주소 변환), route(경로 재평가)
#   hook      커널 Netfilter 진입 지점
#   priority  작은 숫자가 먼저 실행된다 (동일 훅 내 오름차순)
#   policy    규칙에 안 맞은 패킷의 기본 판정 (선택; accept 또는 drop, 생략 시 accept)

# 표준 priority 별칭과 숫자 값 (낮을수록 먼저 평가)
#   raw       -300   conntrack 이전 원시 처리
#   mangle    -150   패킷 헤더 수정
#   dstnat    -100   DNAT (prerouting)
#   filter       0   일반 필터링
#   security    50   보안 레이블(MAC)
#   srcnat     100   SNAT·MASQUERADE (postrouting)
```



## 종료 코드

> 성공은 0 이고 일반 오류는 1 이며, 메모리 할당 실패는 2, Netlink 소켓 열기 실패는 3 입니다.[^exit]

```bash
# 0  정상 종료
# 1  문법 오류, 없는 테이블, 권한 부족 등 일반 오류
# 2  메모리 할당 오류 (정상 컨테이너에서는 재현하지 못함)
# 3  Netlink 소켓 열기 실패 (정상 컨테이너에서는 재현하지 못함)
nft list ruleset; echo $?    # 0 (규칙이 비어 있어도 성공)

nft list table inet nope; echo $?
su -s /bin/sh nobody -c 'nft list ruleset'; echo $?
```

```bash
# 결과
Error: No such file or directory
list table inet nope
                ^^^^
1
Operation not permitted (you must be root)
netlink: Error: cache initialization failed: Operation not permitted
1
```

실측에서 `nobody` 실행은 종료 코드 3 대신 캐시 초기화 권한 거부로 `1` 을 냈습니다.



## 유스케이스

### 실습 준비

> 아래 블록을 실행하면 이 시트의 모든 예제가 돌아가는 Debian 12.15 컨테이너와 IPv4·IPv6 가상 네트워크가 준비됩니다.

```bash
# 컨테이너를 띄우고 nftables 와 실습 도구를 설치한다
#   --privileged   컨테이너 안에서 nf_tables 규칙을 변경하기 위해 필요하다
docker run -d --name cmd-sheet-nft --privileged debian:bookworm-slim sleep 3600
docker exec cmd-sheet-nft bash -c \
  'apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq nftables iproute2 iputils-ping iptables procps && mkdir -p /tmp/cmd-nft-work'

# 이후 예는 컨테이너 안의 셸에서 실행한다
docker exec -it cmd-sheet-nft bash
```

```bash
# IPv4·IPv6 검증(「속도 제한·카운터·로그」부터 여러 곳)에 쓸 client 네임스페이스를 만든다
ip netns add client
ip link add veth-c-host type veth peer name veth-c
ip link set veth-c netns client
ip addr add 192.0.2.1/24 dev veth-c-host
ip -6 addr add 2001:db8:1::1/64 dev veth-c-host nodad
ip link set veth-c-host up
ip netns exec client ip addr add 192.0.2.2/24 dev veth-c
ip netns exec client ip -6 addr add 2001:db8:1::2/64 dev veth-c nodad
ip netns exec client ip link set lo up
ip netns exec client ip link set veth-c up

# 양방향 기본 연결을 확인한다
ip netns exec client ping -c 1 -W 1 -q 192.0.2.1 | tail -n 2
ip netns exec client ping -6 -c 1 -W 1 -q 2001:db8:1::1 | tail -n 2
```

```bash
# 결과
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.049/0.049/0.049/0.000 ms
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.045/0.045/0.045/0.000 ms
```

### 테이블·체인 생성과 조회

> `inet` 패밀리 테이블과 `input` base chain 을 만든 뒤 출력 옵션을 바꿔 가며 규칙을 읽습니다.

```bash
# 듀얼 스택(IPv4+IPv6) 필터 테이블과 input 체인을 만든다
nft add table inet filter
nft 'add chain inet filter input { type filter hook input priority filter; policy accept; }'
nft add rule inet filter input tcp dport 22 accept

# 현재 테이블 목록과 전체 규칙셋을 조회한다
nft list tables    # table inet filter
nft list ruleset
```

```bash
# 결과
table inet filter {
	chain input {
		type filter hook input priority filter; policy accept;
		tcp dport 22 accept
	}
}
```

```bash
# 포트를 /etc/services 이름으로 바꿔 출력한다
#   -S   포트 번호를 서비스 이름(ssh 등)으로 변환해 표시한다
nft -S list chain inet filter input | grep dport
# tcp dport "ssh" accept
```

```bash
# 숫자와 handle 번호를 함께 출력한다
#   -n   우선순위·프로토콜·포트를 모두 숫자로 출력한다
#   -a   규칙·체인·테이블을 지우거나 바꿀 때 쓰는 handle 번호를 붙인다
nft -n -a list table inet filter
```

```bash
# 결과
table inet filter { # handle 1
	chain input { # handle 1
		type filter hook input priority 0; policy accept;
		tcp dport 22 accept # handle 2
	}
}
```

```bash
# 체인 priority 만 숫자로 바꾼다
#   -y   priority 별칭(filter 등)을 정수(0 등)로 표시한다
nft -y list chain inet filter input | grep priority
# type filter hook input priority 0; policy accept;
```

`nftables v1.0.6` 은 기본 출력에서 이미 포트 번호를 `22` 로 찍습니다. 서비스 이름이 필요할 때만 `-S` 를 붙입니다.

### 규칙 추가·삽입과 핸들 삭제

> `nft` 는 줄 번호 대신 커널이 붙인 `handle` 번호로 삽입 위치, 교체 대상, 삭제 대상을 가리킵니다.

```bash
# 루프백 허용 규칙을 체인 끝에 추가하고 handle 번호를 확인한다
nft add rule inet filter input iifname '"lo"' accept
nft -a list chain inet filter input
```

```bash
# 결과
table inet filter {
	chain input { # handle 1
		type filter hook input priority filter; policy accept;
		tcp dport 22 accept # handle 2
		iifname "lo" accept # handle 3
	}
}
```

```bash
# handle 2 앞에는 insert rule 로 443 을, 뒤에는 add rule 로 80 을 넣는다
#   position <N>   insert 는 N 바로 앞, add 는 N 바로 뒤에 새 규칙을 둔다
nft insert rule inet filter input position 2 tcp dport 443 accept
nft add rule inet filter input position 2 tcp dport 80 accept
nft -a list chain inet filter input
```

```bash
# 결과
table inet filter {
	chain input { # handle 1
		type filter hook input priority filter; policy accept;
		tcp dport 443 accept # handle 4
		tcp dport 22 accept # handle 2
		tcp dport 80 accept # handle 5
		iifname "lo" accept # handle 3
	}
}
```

```bash
# handle 5 를 8080 으로 교체하고 handle 4 를 지운다
nft replace rule inet filter input handle 5 tcp dport 8080 accept
nft delete rule inet filter input handle 4
nft -a list chain inet filter input
```

```bash
# 결과
table inet filter {
	chain input { # handle 1
		type filter hook input priority filter; policy accept;
		tcp dport 22 accept # handle 2
		tcp dport 8080 accept # handle 5
		iifname "lo" accept # handle 3
	}
}
```

```bash
# 다음 예제를 위해 체인 안의 규칙만 비운다 (체인과 정책은 남는다)
nft flush chain inet filter input
```

규칙이 삭제돼도 다른 규칙의 `handle` 번호는 당겨지지 않습니다. 반드시 작업 직전에 `-a` 로 번호를 다시 읽습니다.

### 상태 추적과 익명·명명 집합

> 연결 상태(`ct state`)와 여러 포트를 한 규칙으로 묶는 익명 집합, 런타임에 원소를 넣고 빼는 명명 집합·맵을 다룹니다.

```bash
# 연결 추적 상태 허용·차단과 익명 포트 집합을 넣는다
nft add rule inet filter input ct state established,related accept
nft add rule inet filter input ct state invalid drop
nft 'add rule inet filter input tcp dport { 22, 80, 443 } accept'

# 런타임에 수정할 수 있는 명명 집합(set)을 만들고 원소를 더하고 뺀다
nft add set inet filter allowed_ports '{ type inet_service; }'
nft add element inet filter allowed_ports '{ 22, 80, 443 }'
nft add rule inet filter input tcp dport @allowed_ports accept
nft delete element inet filter allowed_ports '{ 80 }'

# 키와 판정(verdict)을 짝짓는 맵(map)을 만들고 vmap 으로 조회한다
nft add map inet filter proto_action '{ type inet_proto : verdict; }'
nft add element inet filter proto_action '{ tcp : accept, udp : drop }'
nft add rule inet filter input meta l4proto vmap @proto_action

# 집합·맵 원소만 각각 확인한다
nft list set inet filter allowed_ports
nft list map inet filter proto_action
```

```bash
# 결과
table inet filter {
	set allowed_ports {
		type inet_service
		elements = { 22, 443 }
	}
}
table inet filter {
	map proto_action {
		type inet_proto : verdict
		elements = { tcp : accept, udp : drop }
	}
}
```

```bash
# 집합·맵 원소를 숨기고 뼈대만 본다
#   -t   set 과 map 안의 elements 목록을 생략해 긴 규칙셋을 빠르게 훑는다
nft -t list table inet filter
```

```bash
# 결과
table inet filter {
	set allowed_ports {
		type inet_service
	}

	map proto_action {
		type inet_proto : verdict
	}

	chain input {
		type filter hook input priority filter; policy accept;
		ct state established,related accept
		ct state invalid drop
		tcp dport { 22, 80, 443 } accept
		tcp dport @allowed_ports accept
		meta l4proto vmap @proto_action
	}
}
```

```bash
nft delete table inet filter
```

익명 집합(`{ 22, 80, 443 }`)은 규칙과 함께 고정돼 원소를 하나만 빼려면 규칙을 바꿔야 합니다. 자주 바뀌는 목록은 `@allowed_ports` 같은 명명 집합을 씁니다.

### 속도 제한·카운터·로그

> `counter` 로 매칭 패킷을 세고, `limit rate` 로 ICMP 요청 속도를 제한하며, 필수 IPv4·IPv6 ICMP 타입을 명시적으로 허용하는 규칙을 둡니다(`policy accept` 체인이라 다른 타입도 통과합니다).

```bash
# 속도 제한·로그·필수 ICMP 4타입(IPv6 는 packet-too-big 포함 5타입) 허용 규칙을 넣는다 (policy accept 라 나머지 타입도 통과)
nft add table inet filter
nft 'add chain inet filter input { type filter hook input priority filter; policy accept; }'
nft add rule inet filter input \
  icmp type echo-request \
  limit rate 1/second burst 2 packets \
  counter accept
nft add rule inet filter input \
  ip saddr 192.0.2.2 \
  icmp type echo-request \
  counter log prefix '"NFT-DROP: "' drop
nft 'add rule inet filter input icmp type { echo-reply, destination-unreachable, time-exceeded } accept'
nft add rule inet filter input \
  icmpv6 type '{ echo-request, echo-reply, destination-unreachable, packet-too-big, time-exceeded }' \
  counter accept

# IPv4 5패킷(버스트 2 초과분 차단 예상)과 IPv6 2패킷을 보낸다
ip netns exec client ping -c 5 -i 0.1 -W 1 192.0.2.1 | tail -n 3
ip netns exec client ping -6 -c 2 -i 0.1 -W 1 2001:db8:1::1 | tail -n 3
```

```bash
# 결과
--- 192.0.2.1 ping statistics ---
5 packets transmitted, 2 received, 60% packet loss, time 418ms
rtt min/avg/max/mdev = 0.013/0.025/0.038/0.012 ms
--- 2001:db8:1::1 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 103ms
rtt min/avg/max/mdev = 0.061/0.092/0.124/0.031 ms
```

```bash
# 카운터 증가분과 커널 로그를 확인한다
nft list chain inet filter input
dmesg | grep "NFT-DROP:"; echo $?    # 1 (이 컨테이너 dmesg 에는 출력되지 않음)
```

```bash
# 결과
table inet filter {
	chain input {
		type filter hook input priority filter; policy accept;
		icmp type echo-request limit rate 1/second burst 2 packets counter packets 2 bytes 168 accept
		ip saddr 192.0.2.2 icmp type echo-request counter packets 3 bytes 252 log prefix "NFT-DROP: " drop
		icmp type { echo-reply, destination-unreachable, time-exceeded } accept
		icmpv6 type { destination-unreachable, packet-too-big, time-exceeded, echo-request, echo-reply } counter packets 2 bytes 208 accept
	}
}
```

위 로그 규칙의 `counter` 는 3패킷·252바이트 올랐지만 컨테이너의 `dmesg` 에는 `NFT-DROP:` 줄이 없었습니다. 같은 현상이 [iptables 참조 시트](./iptables.md) 컨테이너 실측에서도 관찰됐으며 원인은 확인하지 못했습니다.

### 검증과 원자적 파일 적용

> `nft -c -f` 로 문법과 값 범위를 적용 전에 검사하고, 통과한 파일만 `nft -f` 로 한 번에 교체합니다.[^atomic]

```bash
# 범위 밖 포트가 든 잘못된 파일을 만들어 dry-run 검사를 돌린다
cat <<'EOF' > /tmp/cmd-nft-work/bad.nft
table inet bad {
    chain input {
        type filter hook input priority filter;
        tcp dport 99999 accept
    }
}
EOF

#   -c   커널에 반영하지 않고 파싱·검증만 수행한다 (--check)
#   -f   지정한 파일에서 규칙셋을 읽어 처리한다 (--file)
nft -c -f /tmp/cmd-nft-work/bad.nft; echo $?
```

```bash
# 결과
/tmp/cmd-nft-work/bad.nft:4:19-23: Error: Service out of range
        tcp dport 99999 accept
                  ^^^^^
1
```

```bash
# 기본 차단(policy drop) 기반 규칙셋 파일을 만들고 검증 후 원자적으로 적용한다
cat <<'EOF' > /tmp/cmd-nft-work/firewall.nft
#!/usr/sbin/nft -f

flush ruleset

table inet filter {
    chain input {
        type filter hook input priority filter; policy drop;
        ct state invalid drop
        iifname "lo" accept
        icmp type echo-request limit rate 5/second burst 10 packets accept
        icmp type echo-request drop
        ct state established,related accept
        icmp type { echo-reply, destination-unreachable, time-exceeded } accept
        icmpv6 type {
            echo-request, echo-reply, destination-unreachable, packet-too-big, time-exceeded,
            nd-neighbor-solicit, nd-neighbor-advert, nd-router-advert
        } accept
        tcp dport { 22, 80, 443 } accept
    }
}
EOF

nft -c -f /tmp/cmd-nft-work/firewall.nft; echo $?    # 0
nft -f /tmp/cmd-nft-work/firewall.nft; echo $?       # 0

# 적용 결과를 백업 파일로 저장하고 앞 5줄과 IPv4·IPv6(이웃 캐시 flush 뒤 NDP 포함) 응답을 확인한다
nft list ruleset > /tmp/cmd-nft-work/backup.nft
head -n 5 /tmp/cmd-nft-work/backup.nft
ip netns exec client ping -c 1 -W 1 -q 192.0.2.1 | tail -n 2
ip -6 neigh flush all
ip netns exec client ip -6 neigh flush all
ip netns exec client ping -6 -c 1 -W 1 -q 2001:db8:1::1 | tail -n 2
```

```bash
# 결과 (backup.nft 전체 13줄 중 앞 5줄과 IPv4·IPv6 ping 요약)
table inet filter {
	chain input {
		type filter hook input priority filter; policy drop;
		ct state invalid drop
		iifname "lo" accept
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.064/0.064/0.064/0.000 ms
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.037/0.037/0.037/0.000 ms
```

위 `nd-*` 세 타입은 IPv6 에서 이웃 MAC 주소와 라우터를 찾는 NDP 메시지라, 빼면 캐시 만료 뒤 통신이 끊깁니다. 실제 서비스에서 `flush ruleset` 을 쓸 때는 SSH 허용 줄을 두고, 테이블별 교체는 「flush ruleset 단독 실행 위험」을 봅니다.

### 패킷 매칭 추적

> 추적할 패킷에 `meta nftrace set 1` 표시를 달고 `nft -n monitor trace` 로 통과한 규칙과 최종 판정을 봅니다.

```bash
# 앞 절 firewall.nft 적용 직후 첫 규칙의 handle 번호를 확인한다
nft -a list chain inet filter input
```

```bash
# 결과
table inet filter {
	chain input { # handle 1
		type filter hook input priority filter; policy drop;
		ct state invalid drop # handle 2
		iifname "lo" accept # handle 3
		icmp type echo-request limit rate 5/second burst 10 packets accept # handle 4
		icmp type echo-request drop # handle 5
		ct state established,related accept # handle 6
		icmp type { echo-reply, destination-unreachable, time-exceeded } accept # handle 8
		icmpv6 type { destination-unreachable, packet-too-big, time-exceeded, echo-request, echo-reply, nd-router-advert, nd-neighbor-solicit, nd-neighbor-advert } accept # handle 10
		tcp dport { 22, 80, 443 } accept # handle 12
	}
}
```

규칙 번호가 `6 -> 8 -> 10 -> 12` 로 건너뛴 것은 익명 집합 3개가 각각 중간 handle(`7·9·11`)을 썼기 때문입니다.

```bash
# handle 2 앞에 추적 규칙을 끼워 넣고 1패킷을 추적한다
nft insert rule inet filter input \
  position 2 \
  ip saddr 192.0.2.2 \
  icmp type echo-request \
  meta nftrace set 1

timeout 2 nft -n monitor trace > /tmp/cmd-nft-work/trace.out &
sleep 0.3
ip netns exec client ping -c 1 -W 1 -q 192.0.2.1 >/dev/null
wait || true
cat /tmp/cmd-nft-work/trace.out
```

```bash
# 결과
trace id c04244b8 inet filter input packet: iif "veth-c-host" ether saddr 6a:c0:f8:37:a7:fc ether daddr 56:87:b2:bc:d6:d7 ip saddr 192.0.2.2 ip daddr 192.0.2.1 ip dscp 0x00 ip ecn 0x0 ip ttl 64 ip id 4363 ip protocol 1 ip length 84 icmp type 8 icmp code 0 icmp id 652 icmp sequence 1 @th,64,96 0xc192e6b000000006a850a00 
trace id c04244b8 inet filter input rule ip saddr 192.0.2.2 icmp type 8 meta nftrace set 1 (verdict continue)
trace id c04244b8 inet filter input rule icmp type 8 limit rate 5/second burst 10 packets accept (verdict accept)
```

```bash
# 추적 규칙(handle 13)을 지운다
nft delete rule inet filter input handle 13
```

`-n` 없이 `nft monitor trace` 를 돌리면 ICMP 코드 `0` 이 `net-unreachable` 로 찍힙니다. 실측에서도 같은 현상이 나왔으므로 추적을 켤 때는 `-n` 을 함께 씁니다.

### 실습 정리

```bash
# 「주의사항과 동작 원리」 명령까지 확인한 뒤 실습 컨테이너를 지운다 (안의 가상 네트워크와 /tmp/cmd-nft-work 도 함께 삭제된다)
docker rm -fv cmd-sheet-nft
```



## 주의사항과 동작 원리

### flush ruleset 단독 실행 위험

> 셸에서 `nft flush ruleset` 을 단독으로 치면 모든 패밀리와 테이블이 즉시 지워지고, 다른 도구가 만든 규칙까지 함께 날아갑니다.

```bash
# 테이블 하나만 정리할 때는 flush ruleset 대신 delete table 을 쓴다
nft add table inet extra
nft list tables
# table inet filter
# table inet extra

nft delete table inet extra
nft list tables    # table inet filter
```

`policy drop` 호스트에서 단독 `flush ruleset` 뒤에 규칙을 하나씩 넣으면 원격 접속이 끊길 수 있습니다. 컨테이너는 `docker exec` 환경이라 단절은 재현하지 못했습니다. 파일 상단에 `flush ruleset` 을 두고 `nft -f` 로 원자적 교체하는 방식만 확인했습니다.[^atomic]

### 상태 허용과 차단 규칙 순서

> 체인 앞쪽에 `ct state established,related accept` 가 있으면 뒤쪽에 붙인 차단이나 속도 제한 규칙은 이미 시작된 흐름에 닿지 않습니다.

```bash
# 상태 허용 규칙을 먼저 두고 연속 ping 이 시작된 뒤에 차단 규칙을 덧붙인다
nft flush ruleset
nft add table inet filter
nft 'add chain inet filter input { type filter hook input priority filter; policy accept; }'
nft add rule inet filter input ct state established,related counter accept

ip netns exec client ping -c 5 -i 0.2 -W 1 192.0.2.1 > /tmp/cmd-nft-work/ping_ct.out &
sleep 0.35
nft add rule inet filter input ip saddr 192.0.2.2 icmp type echo-request counter drop
wait
tail -n 3 /tmp/cmd-nft-work/ping_ct.out
nft -a list chain inet filter input
```

```bash
# 결과
--- 192.0.2.1 ping statistics ---
5 packets transmitted, 5 received, 0% packet loss, time 825ms
rtt min/avg/max/mdev = 0.037/0.070/0.109/0.026 ms
table inet filter {
	chain input { # handle 1
		type filter hook input priority filter; policy accept;
		ct state established,related counter packets 4 bytes 336 accept # handle 2
		ip saddr 192.0.2.2 icmp type echo-request counter packets 0 bytes 0 drop # handle 3
	}
}
```

```bash
# 속도 제한·차단을 상태 허용보다 앞에 두면 의도대로 2패킷만 통과한다
nft flush chain inet filter input
nft add rule inet filter input \
  icmp type echo-request \
  limit rate 1/second burst 2 packets \
  counter accept
nft add rule inet filter input icmp type echo-request counter drop
nft add rule inet filter input ct state established,related counter accept
ip netns exec client ping -c 5 -i 0.1 -W 1 192.0.2.1 | tail -n 3
nft list chain inet filter input
```

```bash
# 결과
--- 192.0.2.1 ping statistics ---
5 packets transmitted, 2 received, 60% packet loss, time 413ms
rtt min/avg/max/mdev = 0.053/0.056/0.060/0.003 ms
table inet filter {
	chain input {
		type filter hook input priority filter; policy accept;
		icmp type echo-request limit rate 1/second burst 2 packets counter packets 2 bytes 168 accept
		icmp type echo-request counter packets 3 bytes 252 drop
		ct state established,related counter packets 0 bytes 0 accept
	}
}
```

첫 패킷이 conntrack 장부에 오른 뒤의 ICMP 요청은 `established` 로 판정돼 `drop` 줄까지 내려오지 않습니다. 속도 제한이나 긴급 차단 규칙은 상태 허용 줄보다 앞(`insert rule`)에 둡니다.

### iptables-nft 혼용과 우선순위

> `iptables-nft` 와 `nft` 는 같은 커널 `nf_tables` 서브시스템을 공유하므로 한쪽의 `accept` 가 다른 쪽의 `drop` 을 덮어쓰지 못하고 `nft flush ruleset` 은 `iptables` 규칙까지 지웁니다.[^coexist]

```bash
# iptables-nft 로 DROP 규칙을 만들고, nft 에서 더 빠른 priority(-10) 로 accept 한다
nft flush ruleset
iptables -A INPUT -s 192.0.2.2 -j DROP
nft add table inet filter
nft 'add chain inet filter input { type filter hook input priority filter - 10; policy accept; }'
nft add rule inet filter input ip saddr 192.0.2.2 icmp type echo-request counter accept

ip netns exec client ping -c 1 -W 1 -q 192.0.2.1 | tail -n 2
nft -n list ruleset
```

```bash
# 결과
1 packets transmitted, 0 received, 100% packet loss, time 0ms

table ip filter {
	chain INPUT {
		type filter hook input priority 0; policy accept;
		ip saddr 192.0.2.2 counter packets 1 bytes 84 drop
	}
}
table inet filter {
	chain input {
		type filter hook input priority -10; policy accept;
		ip saddr 192.0.2.2 icmp type 8 counter packets 1 bytes 84 accept
	}
}
```

```bash
# nft flush ruleset 은 iptables-nft 가 만든 table ip filter 도 함께 비운다
nft flush ruleset
iptables -S INPUT    # -P INPUT ACCEPT
```

`inet filter input`(`priority -10`)이 먼저 `accept` 해도 현재 base chain 순회만 끝납니다. 패킷은 이어서 `ip filter INPUT`(`priority 0`)을 지나 결국 `drop` 됩니다. 같은 호스트에서는 한 관리 체계(`nft`·`firewalld`·`iptables-nft` 중 하나)만 씁니다.

### 셸의 중괄호와 세미콜론 이스케이프

> 셸에서 `{22,80,443}` 의 중괄호 확장이나 `;` 의 명령 분리가 먼저 일어나므로, `nft` 인자에 `{ ... }` 나 `;` 가 들어가면 작은따옴표로 감쌉니다.

```bash
# 공백 없는 {22,80,443} 은 bash 가 22 80 443 인자 3개로 쪼개 실패한다
nft add table inet filter
nft 'add chain inet filter input { type filter hook input priority filter; policy accept; }'
nft add rule inet filter input tcp dport {22,80,443} accept; echo $?
```

```bash
# 결과
Error: No symbol type information
add rule inet filter input tcp dport 22 80 443 accept
                                        ^^
1
```

```bash
# 따옴표 없는 세미콜론은 bash 가 문장 끝으로 잘라 구문 오류를 낸다
bash -c 'nft add chain inet filter testchain { type filter hook input priority filter; policy accept; }'; echo $?
```

```bash
# 결과
bash: -c: line 1: syntax error near unexpected token `}'
bash: -c: line 1: `nft add chain inet filter testchain { type filter hook input priority filter; policy accept; }'
2
```

```bash
# 전체 표현식을 작은따옴표로 감싸면 셸 해석을 피해 정상 등록된다
nft 'add rule inet filter input tcp dport { 22, 80, 443 } accept'; echo $?    # 0
nft delete table inet filter
```

`{ 22, 80, 443 }` 처럼 공백이 있으면 bash 는 중괄호 확장을 하지 않지만, `;` 와 섞이거나 공백을 빼면 바로 깨집니다. 습관적으로 작은따옴표로 감싸는 편이 안전합니다.

### 재부팅 영속성과 이름 풀이

> `nft` 명령으로 넣은 규칙은 커널 메모리에만 남고, Debian 은 `nftables.service` 를 켠 경우 `/etc/nftables.conf` 를 부팅 시 읽습니다.

```bash
# Debian 12.15 의 기본 설정 파일 내용을 확인한다
cat /etc/nftables.conf
```

```bash
# 결과
#!/usr/sbin/nft -f

flush ruleset

table inet filter {
	chain input {
		type filter hook input priority filter;
	}
	chain forward {
		type filter hook forward priority filter;
	}
	chain output {
		type filter hook output priority filter;
	}
}
```

이 컨테이너에는 `systemd` 가 없어 `nftables.service` 활성화와 재부팅 복원은 검증하지 못했습니다. 조회 출력의 서비스 이름 변환(`-S`)과 숫자 출력(`-n`·`-y`) 차이는 [테이블·체인 생성과 조회](#테이블체인-생성과-조회)에 있습니다.



## 관련 문서

> Netfilter 계층 원리와 인접 방화벽·추적 도구는 아래 문서에서 이어서 봅니다.

- [패킷이 사라지는 네 자리](../../network/03-02.%ED%8C%A8%ED%82%B7%EC%9D%B4%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EB%84%A4%20%EC%9E%90%EB%A6%AC.md) — Netfilter 훅과 conntrack 조회·등록 두 지점의 원리
- [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md) — ICMP 전면 차단 부작용과 4타입 선별 허용 정책
- [iptables 참조 시트](./iptables.md) — `iptables-nft` 명령 문법과 컨테이너 실측 출력
- [firewall-cmd 참조 시트](./firewall-cmd.md) — firewalld 상위 데몬이 만든 `inet firewalld` 체인 확인
- [conntrack 참조 시트](./conntrack.md) — 커널 연결 추적 테이블 조회·통계·삭제 도구



## 참고 자료

> 검증은 Debian 12.15 `--privileged` 컨테이너에서 수행했고, 종료 코드·훅·원자적 적용은 공식 문서와 대조했습니다.

- 검증 환경: Debian 12.15 컨테이너(`--privileged`), 커널 `7.2.12-orbstack-00394-gbecdd6130068`, 2026-12-25
- 패키지 버전: `nftables 1.0.6-2+deb12u2`, `iptables 1.8.9-2` (`nf_tables`), `iproute2 6.1.0-3`, `iputils-ping 3:20221126-1+deb12u1`
- [nft(8) — Netfilter 공식 매뉴얼](https://www.netfilter.org/projects/nftables/manpage.html)
- [Debian Bookworm nft(8)](https://manpages.debian.org/bookworm/nftables/nft.8.en.html)
- [nftables wiki — Netfilter hooks](https://wiki.nftables.org/wiki-nftables/index.php/Netfilter_hooks)
- [nftables wiki — Atomic rule replacement](https://wiki.nftables.org/wiki-nftables/index.php/Atomic_rule_replacement)
- [Red Hat Enterprise Linux 8 — Getting started with nftables](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/configuring_and_managing_networking/getting-started-with-nftables_configuring-and-managing-networking)

[^env]: 컨테이너에서 `nft -V` 는 `nftables v1.0.6 (Lester Gooch #5)` (`json: yes`, `libxtables: yes`)를, `readlink -f /usr/sbin/iptables` 는 `/usr/sbin/xtables-nft-multi` 를 출력했습니다. macOS 호스트에서는 `command -v nft` 가 빈 출력입니다.
[^exit]: nft(8) EXIT STATUS. "On success, nft exits with a status of 0. Unspecified errors cause it to exit with a status of 1; memory allocation errors cause it to exit with a status of 2; unable to open Netlink socket errors cause it to exit with a status of 3."
[^atomic]: nftables wiki, Atomic rule replacement. `nft -f` 로 읽은 파일 안의 명령은 단일 커널 트랜잭션으로 평가돼 기존 규칙셋과 새 규칙셋이 중간 공백 없이 원자적으로 교체됩니다.
[^coexist]: Red Hat Enterprise Linux 8, [Configuring and managing networking — Getting started with nftables](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/configuring_and_managing_networking/getting-started-with-nftables_configuring-and-managing-networking). `iptables-nft` 는 레거시 백엔드 대신 `nf_tables` 커널 API 로 같은 커널 인프라를 쓰므로, 네이티브 `nft` 명령과 같은 훅에서 순차 평가되며 `nft flush ruleset` 으로 함께 삭제될 수 있습니다.
