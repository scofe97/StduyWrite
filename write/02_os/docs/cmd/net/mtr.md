---
title: mtr 참조 시트
tags: [linux, cheatsheet, mtr, network, routing, acl, cli, reference]
status: draft
source:
  - Debian Bookworm mtr(8) (mtr-tiny, https://manpages.debian.org/bookworm/mtr-tiny/mtr.8.en.html)
  - traviscross/mtr man/mtr.8.in · README.md · SECURITY · ui/mtr.c (https://github.com/traviscross/mtr)
allow:
  - 192.0.2.1 · 198.51.100.1 · 198.51.100.2 · 203.0.113.10  # RFC 5737 문서 예시 주소
related:
  - ../README.md
  - ./traceroute.md
  - ./tcpdump.md
  - ./nc.md
  - ../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md
updated: 2026-12-14
---

# mtr 참조 시트

---

> 목적지까지의 홉별 패킷 손실률과 왕복 지연을 연속으로 집계하는 `mtr` 의 리포트·TCP 옵션과 허위 손실 판독 기준을 정리합니다.

## 개요

> `mtr` 은 `traceroute` 의 홉 탐색과 `ping` 의 연속 측정을 한 도구로 합쳐 경로 전체의 손실과 지연 변화를 보여 줍니다.

Debian·Ubuntu 는 `mtr-tiny` 나 `mtr` 패키지로, RHEL 계열은 `mtr` 패키지로 배포합니다. 패킷 송수신은 하위 프로세스 `mtr-packet` 이 맡습니다. raw 소켓을 열어야 하므로 Linux `CAP_NET_RAW` 권한(`setcap cap_net_raw+ep`)이나 `root` 권한이 필요합니다.[^priv]

로컬 환경에 `mtr` 과 Linux 컨테이너가 없어 모든 명령을 미실행(매뉴얼 기준)으로 적었습니다. 옵션과 동작은 Debian Bookworm `mtr(8)` 과 업스트림 `traviscross/mtr` 소스를 대조했습니다.[^env]



## 핵심 문법

> 출력 형식과 프로브 프로토콜 옵션을 먼저 두고, 추적할 목적지 호스트나 IP 를 마지막 인자로 넘깁니다.

```bash
# 호출 형태 (Debian Bookworm mtr(8) 기준 — :PORT 표기는 업스트림 master 기능, 미실행)
mtr [-4|-6] [-r] [-w] [-n] [-b] [-z] [-c COUNT] [-i INTERVAL] [-T|-u] [-P PORT] HOSTNAME

# 리포트 모드로 20회 연속 측정 (리포트 모드 기본 측정)
mtr -n -r -w -c 20 203.0.113.10

# 호스트명·IP·ASN 을 잘림 없이 함께 출력 (호스트명·IP·ASN 함께 보기)
mtr -r -w -b -z -c 20 203.0.113.10

# 방화벽·ACL 구간 TCP SYN 홉 추적 (방화벽 ACL 점검용 TCP 모드)
sudo mtr -n -r -w -c 20 -T -P 443 203.0.113.10

# UDP 프로브와 전송 간격 조정 (UDP 프로브와 전송 간격 조정)
sudo mtr -n -r -w -c 30 -u -P 53 -i 0.2 203.0.113.10
```

### 기본 통계 열 읽기

> 기본 출력은 `LS NABWV` 순서의 7개 열로 홉별 손실률과 왕복 지연(ms) 분포를 보여 줍니다.

```bash
# 기본 통계 열 (traviscross/mtr ui/mtr.c 기본 필드 "LS NABWV" 기준)
# Loss%   응답을 받지 못한 프로브 비율 (%)
# Snt     해당 홉으로 보낸 총 프로브 수
# Last    가장 최근에 돌아온 응답의 왕복 시간 (ms)
# Avg     수신한 응답들의 평균 왕복 시간 (ms)
# Best    지금까지 기록된 최소 왕복 시간 (ms)
# Wrst    지금까지 기록된 최대 왕복 시간 (ms)
# StDev   왕복 시간의 표준편차 (ms) — 값이 클수록 지연 변동(지터)이 큼
```

`Wrst` 와 `StDev` 가 특정 홉부터 함께 커져 목적지까지 이어지면 그 구간의 링크 혼잡이나 대기열 지연을 의심합니다.[^fields]



## 종료 코드

> 정상 측정 완료 시 `0` 을 돌려주며, 잘못된 옵션·포트 지정 오류·이름 해석 실패 시 `1` 을 냅니다.[^exit-code]

```bash
# traviscross/mtr ui/mtr.c 기준 (미실행, 소스·매뉴얼 기준)
# 0   정상 종료 (일부·전체 홉이 ??? 로 끝나거나 손실이 있어도 명령 자체는 0)
# 1   잘못된 옵션·범위 초과, -T/-u/-S 없이 -P 단독 지정(master), 호스트 이름 해석 실패, 권한 부족
```



## 유스케이스

### 리포트 모드 기본 측정

> 대화형 화면 대신 지정 횟수만큼 프로브를 보낸 뒤 요약 표를 표준 출력으로 남기고 끝냅니다.

```bash
# DNS 역조회를 끄고 20회 측정해 리포트 출력 (미실행, 매뉴얼 기준)
#   -n   IP 를 호스트 이름으로 역조회하지 않고 숫자 주소로 출력
#   -r   리포트 모드 — 지정 횟수(-c)만큼 측정한 뒤 통계 출력 후 종료
#   -w   와이드 리포트 — 긴 호스트명이나 IP 가 잘리지 않게 출력
#   -c   홉당 전송할 프로브 사이클 수 (기본 10)
mtr \
  -n \
  -r \
  -w \
  -c 20 \
  203.0.113.10
```

폐쇄망에서는 역방향 DNS 응답이 없어 출력이 지연되기 쉬우므로 `-n` 을 기본으로 붙이고, 파일 저장이나 장애 증적 수집에는 `-r -w` 를 씁니다.

### 호스트명·IP·ASN 함께 보기

> ISP 경계나 외부 구간에서 어느 자율 시스템(AS)을 거쳐 가는지 호스트명과 IP 를 함께 찍어 확인합니다.

```bash
# 호스트명, 숫자 IP, AS 번호를 한 줄에 함께 출력 (미실행, 매뉴얼 기준)
#   -b   호스트명과 숫자 IP 주소를 나란히 표시 (-w 와 함께 써야 잘리지 않음)
#   -z   각 홉의 AS(Autonomous System) 번호 조회 (--ipinfo 0 과 동일)
mtr \
  -r \
  -w \
  -b \
  -z \
  -c 20 \
  203.0.113.10
```

`-z` 는 외부 DNS(`origin.asn.cymru.com`)로 AS 번호를 조회합니다. 사설망이나 외부 DNS 가 막힌 폐쇄망에서는 `AS???` 로 찍힙니다.[^aslookup]

### 방화벽 ACL 점검용 TCP 모드

> ICMP 를 차단하거나 허용 정책이 다른 방화벽 구간에서는 실제 서비스 포트로 TCP SYN 프로브를 보냅니다.

```bash
# 대상 TCP 443 포트로 20회 연속 추적 (미실행, 매뉴얼 기준)
#   -T   ICMP Echo 대신 TCP SYN 패킷으로 프로브 전송
#   -P   목적지 포트 지정 (-T·-u·-S 와 함께 사용, 미지정 시 TCP 기본 80)
sudo mtr \
  -n \
  -r \
  -w \
  -c 20 \
  -T \
  -P 443 \
  203.0.113.10
```

기본 ICMP Echo 모드는 방화벽이 ICMP 와 TCP 정책을 다르게 둘 때 실제 ACL 상태와 어긋납니다. `-T -P <포트>` 로 실제 서비스 포트를 두드리면 특정 TCP 포트만 `DROP` 하는 경계를 짚어 냅니다.[^tcp-mode]

### UDP 프로브와 전송 간격 조정

> DNS·NTP 같은 UDP 서비스 경로를 확인하거나 짧은 시간에 많은 표본을 모을 때 `-u` 와 `-i` 를 씁니다.

```bash
# UDP 53번 포트로 0.2초 간격 30회 측정 (미실행, 매뉴얼 기준)
#   -u   ICMP Echo 대신 UDP 데이터그램으로 프로브 전송
#   -i   프로브 전송 간격(초, 기본 1초; 1초 미만 값은 root 권한 필요)
sudo mtr \
  -n \
  -r \
  -w \
  -c 30 \
  -u \
  -P 53 \
  -i 0.2 \
  203.0.113.10
```

`-u` 만 주고 `-P` 를 생략하면 프로브마다 목적지 포트가 달라지고, `-P` 를 주면 목적지 포트가 고정되며 대신 출발지 포트가 바뀝니다. 간격(`-i`)을 너무 짧게 잡으면 중간 라우터의 ICMP 속도 제한에 먼저 걸려 허위 손실이 커질 수 있습니다.[^interval]



## 주의사항과 동작 원리

### 중간 홉 손실과 ICMP 속도 제한

> 중간 홉에 높은 `Loss%` 가 찍혀도 그 뒤 홉과 최종 목적지가 `0.0%` 이면 실제 패킷 유실이 아니라 그 라우터의 ICMP 속도 제한입니다.

```bash
# 개념 예시 — 2번 홉 손실이 60% 여도 3·4번 홉이 0.0% 이면 전달 경로는 정상
# HOST: local-host               Loss%   Snt   Last   Avg  Best  Wrst StDev
#   1.|-- 192.0.2.1               0.0%    20    0.5   0.6   0.4   0.9   0.1
#   2.|-- 198.51.100.1           60.0%    20    3.2   3.5   2.9   4.8   0.6
#   3.|-- 198.51.100.2            0.0%    20    4.1   4.3   3.8   5.1   0.3
#   4.|-- 203.0.113.10            0.0%    20    5.0   5.2   4.7   6.0   0.4
```

라우터는 패킷 전달보다 TTL 만료 ICMP 응답 생성에 낮은 우선순위와 속도 제한을 둡니다.[^rate-limit] 실제 유실은 시작한 홉부터 최종 목적지까지 이어지며, 단일 실행 별표 오판은 [traceroute 참조 시트](./traceroute.md)에서 다룹니다.

### -P 단독 지정과 프로토콜 오류

> `-P` 는 `-T`·`-u`·`-S` 와 함께 써야 의미가 있습니다. 0.95(Debian Bookworm)는 `-P` 만 주면 오류 없이 ICMP 로 측정하고, 업스트림 `master` 는 오류를 내고 끝냅니다.

```bash
# 주의 예 — 0.95(Bookworm)는 오류 없이 ICMP 로 측정, master 는 종료 코드 1 로 종료 (미실행, 소스 기준)
mtr -n -r -P 443 203.0.113.10

# 바른 호출 — TCP(-T) 또는 UDP(-u) 를 함께 지정
sudo mtr -n -r -T -P 443 203.0.113.10
```

프로토콜 옵션이 없으면 기본 프로토콜인 ICMP Echo 를 고릅니다. 0.95(Debian Bookworm)는 `-P` 의 포트 범위만 검사하고 ICMP 로 측정해 포트를 확인한 것처럼 보일 수 있습니다. 업스트림 `master` 는 ICMP 에 `-P` 가 붙으면 오류를 내고 끝냅니다.[^exit-code]

### 적은 표본과 다중 경로 표시

> 기본 사이클(`-c 10`)에서는 단 한 번의 응답 누락도 `10.0%` 손실로 확대되어 보입니다.

간헐 손실을 판정할 때는 `-c 50` 이상으로 표본을 늘려 일시적 속도 제한과 지속 손실을 가릅니다. 또한 ECMP(다중 경로) 구간에서는 같은 홉 번호에 라우터 IP 가 여러 줄 찍히며 이는 오류가 아니라 프로브마다 다른 경로를 탄 결과입니다.[^ecmp]



## 관련 문서

> 단일 홉 추적, 포트 연결 확인, 양단 패킷 캡처와 ACL 진단 절차를 함께 봅니다.

- [traceroute 참조 시트](./traceroute.md) — 단일 실행 홉 추적과 중간 홉 별표(`*`) 오판 기준
- [nc 참조 시트](./nc.md) — 목적지 TCP 포트 열림 확인과 임시 리스너 열기
- [tcpdump 참조 시트](./tcpdump.md) — 양단 서버에서 SYN·RST 패킷 송수신 직접 확인
- [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md) — `nc`·`traceroute`·`mtr`·`tcpdump` 를 묶은 ACL 진단 순서
- [실습 - traceroute·ICMP·흐름 표를 손으로 확인합니다](../../../book/cntd_computer-networking-top-down/05-04.%EC%8B%A4%EC%8A%B5%20-%20traceroute%C2%B7ICMP%C2%B7%ED%9D%90%EB%A6%84%20%ED%91%9C%EB%A5%BC%20%EC%86%90%EC%9C%BC%EB%A1%9C%20%ED%99%95%EC%9D%B8%ED%95%A9%EB%8B%88%EB%8B%A4.md) — 중간 홉 ICMP 속도 제한 실측(「한 번의 관찰로는 못 가릅니다」)



## 참고 자료

> Debian Bookworm `mtr(8)` 과 업스트림 `traviscross/mtr` 문서·소스를 기준으로 작성했습니다.

- 검증 환경: 미실행(로컬 macOS 에 `mtr` 미설치·Docker 미가동 — Debian Bookworm `mtr-tiny` 매뉴얼 및 업스트림 소스 대조)
- [Debian Bookworm mtr(8) — mtr-tiny](https://manpages.debian.org/bookworm/mtr-tiny/mtr.8.en.html)
- [traviscross/mtr — GitHub 저장소](https://github.com/traviscross/mtr)

[^priv]: `traviscross/mtr` `SECURITY` — `mtr-packet` 은 raw 소켓을 열기 위해 `setcap cap_net_raw+ep mtr-packet`, `root` 실행, 또는 setuid-root 중 하나가 필요합니다. <https://github.com/traviscross/mtr/blob/master/SECURITY>
[^env]: Debian Bookworm `mtr(8)` (`mtr-tiny`) 및 `traviscross/mtr` `master` 브랜치 `man/mtr.8.in`·`README.md`·`ui/mtr.c` 대조 기준(2026-12-14).
[^fields]: `traviscross/mtr` `ui/mtr.c` — 기본 표시 필드 `LS NABWV`(`Loss%`, `Snt`, `Last`, `Avg`, `Best`, `Wrst`, `StDev`) 정의 및 `man/mtr.8.in` `-o` 항목.
[^exit-code]: `traviscross/mtr` `ui/mtr.c` — 정상 종료 `EXIT_SUCCESS`(0), 옵션 오류·`-P` 단독 지정(`master`)·호스트 해석 실패 등 `EXIT_FAILURE`(1). `v0.95` 는 `case 'P'` 에서 포트 범위만 검사하고 ICMP 로 진행합니다.
[^aslookup]: `traviscross/mtr` `man/mtr.8.in` `-z`·`--ipinfo_provider4` 항목 — 기본 IPv4 AS 조회 공급자는 `origin.asn.cymru.com` 입니다.
[^tcp-mode]: `traviscross/mtr` `man/mtr.8.in` `-T`·`-P` 항목 — `-T` 는 TCP SYN 패킷을 사용하며 `-P` 미지정 시 기본 포트 80을 씁니다.
[^interval]: `traviscross/mtr` `man/mtr.8.in` `-i`·`-u`·`-P`·`-L` 항목 — 기본 간격 1초(1초 미만은 `root` 필요), UDP `-P` 지정 시 출발지 포트에 시퀀스를 인코딩합니다.
[^rate-limit]: `traviscross/mtr` `README.md` — "Intermediate routers may be configured to never send these ICMP responses, or may rate-limit them, so apparent loss at an intermediate hop does not always mean that forwarded traffic is being lost at that point."
[^ecmp]: `traviscross/mtr` `man/mtr.8.in` `-c` 항목 및 `ui/mtr.c` — 기본 사이클 `MaxPing = 10`. ECMP 표시 경로 상한 옵션(`-E 8`)은 업스트림 `master` 기능이며 Debian Bookworm `mtr(8)` 에는 없습니다.
