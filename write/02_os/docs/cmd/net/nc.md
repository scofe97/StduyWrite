---
title: nc 참조 시트
tags: [linux, cheatsheet, nc, netcat, ncat, tcp, udp, network, cli, reference]
status: draft
source:
  - OpenBSD nc(1) (https://man.openbsd.org/nc.1)
  - Debian netcat-openbsd nc_openbsd(1) (1.219-1, https://manpages.debian.org/bookworm/netcat-openbsd/nc_openbsd.1.en.html)
  - Debian netcat-traditional nc.traditional(1) (1.10-47, https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html)
  - Nmap Ncat Reference Guide (Ncat 7.99SVN, https://nmap.org/book/ncat-man.html)
  - Nmap Changelog (https://nmap.org/changelog.html)
  - macOS 26.6.2 /usr/bin/nc (man nc, nc -h 실측)
related:
  - ../README.md
  - ./ss.md
  - ./firewall-cmd.md
  - ./iptables.md
updated: 2026-12-13
---

# nc 참조 시트

---

> TCP·UDP 연결 확인과 소켓 입출력을 다루는 `nc` 의 사용법을 구현별 차이와 함께 실측 예제로 모았습니다.

## 개요

> `nc` 는 임의의 TCP·UDP 포트에 접속하거나 직접 열어 표준 입출력으로 데이터를 주고받는 네트워크 도구입니다.

같은 이름 `nc` 아래 세 갈래 구현이 공존합니다. Debian·Ubuntu 기본은 OpenBSD netcat(`netcat-openbsd`)입니다. 옛 hobbit 판은 `netcat-traditional` 이고, RHEL 계열은 Nmap 프로젝트의 `ncat`(`nmap-ncat`)을 `nc` 로 제공하기도 합니다.[^impl]

구현마다 옵션 문법과 지원 범위가 다르므로 점검 전에 어떤 구현인지 먼저 확인합니다. 실행 출력은 macOS 26.6.2 `/usr/bin/nc`(Apple 의 OpenBSD 파생판)에서 `127.0.0.1` 로 실측했습니다. Linux 전용 `ss`·`tcpdump` 연계와 타 구현 동작은 각 공식 매뉴얼을 확인해 적었습니다.[^env]



## 핵심 문법

> 접속 대상(호스트·포트)을 위치 인자로 주고, `-z`·`-l`·`-u` 같은 옵션으로 검사·리슨·프로토콜을 전환합니다.

```bash
# 호출 형태 (macOS /usr/bin/nc man 페이지 SYNOPSIS 요약)
nc [-46AcDCdhklnrtUuvz] [-p source_port] [-w timeout] [hostname] [port[s]]

# 설치된 nc 구현과 바이너리 경로 확인 (내 nc 구현 확인)
readlink -f "$(command -v nc)"
nc -h 2>&1 | head -n 3

# TCP 포트 열림 확인 (TCP 포트 열림 확인)
nc -vz -w 3 127.0.0.1 18450

# UDP 포트 검사 (UDP 포트 확인의 한계)
nc -vzu -w 2 127.0.0.1 18459

# 포트를 열어 파일·텍스트 수신과 송신 (리슨과 파일·텍스트 전송)
nc -l 18451 > recv.txt
nc -w 2 127.0.0.1 18451 < hello.txt

# 간단한 요청 전송 (간단한 HTTP 요청 보내기)
printf 'HEAD /hello.txt HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' | nc -w 3 127.0.0.1 18452

# 소켓·패킷 도구와 연계 (tcpdump·ss와 함께 보기)
ss -tln 'sport = :18450'
```

### 구현별 옵션 차이

> 같은 옵션이라도 구현에 따라 문법이 다르거나 아예 지원하지 않습니다.

```bash
# 구현별 주요 차이 (각 공식 매뉴얼 원문 대조)
# -l 포트 지정  OpenBSD·macOS: nc -l 8080 (-p 와 동시 지정 불가)
#               Debian netcat-openbsd: nc -l 8080 또는 nc -l -p 8080 둘 다 허용
#               netcat-traditional: nc -l -p 8080 (-p 필수)
#               ncat: ncat -l 8080 (위치 인자 또는 -p)
#
# -z (Zero-I/O) OpenBSD·macOS·netcat-traditional: 지원
#               ncat: Nmap 7.25BETA2(2016)부터 지원, 그 이전 판(예: 6.40)에는 없음
#
# -w (타임아웃) OpenBSD·macOS·netcat-openbsd: 접속·유휴 타임아웃 겸용 (-l 에는 무효)
#               ncat: 접속 타임아웃 전용 (유휴 타임아웃은 -i / --idle-timeout 별도)
#
# -e (명령 실행) netcat-traditional·ncat: 접속 뒤 지정 명령 실행 지원
#               OpenBSD·macOS·netcat-openbsd: 보안상 미지원 (OpenBSD -e 는 TLS 이름)
#
# EOF 뒤 종료   OpenBSD: -N (입력 EOF 뒤 shutdown(2) 호출)
#               Debian netcat-openbsd: -N 과 -q 초 둘 다 지원
#               netcat-traditional: -q 초 지원 (-N 없음)
#               ncat: 기본 종료, 유지하려면 --no-shutdown, 지연 종료는 -q 시간
```

구현별 매뉴얼 근거는 각주에 모았습니다.[^diff-lp][^diff-z][^diff-w][^diff-eof]



## 종료 코드

> 연결이 성공하면 `0`, 연결 실패나 옵션 오류면 `0` 이 아닌 값을 돌려줍니다.[^exit-code]

```bash
# OpenBSD·macOS nc
# 0   연결 또는 작업 성공
# >0  연결 거부·타임아웃·옵션 오류 (실측값 1)

# Nmap ncat
# 0   오류 없음
# 1   네트워크 오류 (Connection refused, Connection reset 등)
# 2   그 밖의 오류 (잘못된 옵션, 없는 파일 등)

# 닫힌 TCP 포트에 접속을 시도하면 1 을 돌려준다
nc -vz -w 3 127.0.0.1 18459; echo $?    # nc: connectx to 127.0.0.1 port 18459 (tcp) failed: Connection refused / 1
```



## 유스케이스

### 실습 준비

> 아래 블록을 실행하면 이 시트의 예제가 쓰는 임시 폴더, 시험 파일, 테스트 서버가 `127.0.0.1` 에 준비됩니다(macOS 26.6.2 실측).

```bash
# 작업 폴더와 전송용 파일 생성 (리슨과 파일·텍스트 전송, 간단한 HTTP 요청 보내기)
mkdir -p /tmp/nc-lab && cd /tmp/nc-lab
printf 'hello netcat\n' > hello.txt

# 18450: TCP 연결만 받고 응답하지 않는 시험 서버 (TCP 포트 열림 확인, -z 성공은 TCP 연결까지)
python3 -c '
import socket, time
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 18450))
s.listen(5)
while True:
    c, _ = s.accept()
    time.sleep(5)
    c.close()
' &
echo $! > pids

# 18452: 정적 HTTP 시험 서버 (간단한 HTTP 요청 보내기)
python3 -m http.server 18452 --bind 127.0.0.1 --directory /tmp/nc-lab >/dev/null 2>&1 &
echo $! >> pids
```

### 내 nc 구현 확인

> 실제 바이너리 경로와 도움말 첫 줄로 어느 구현인지 가립니다.

```bash
# 심볼릭 링크를 풀어 실제 바이너리 경로를 확인한다
readlink -f "$(command -v nc)"    # /usr/bin/nc

# 도움말 첫 줄에서 구현 특유의 옵션이나 배너를 읽는다
nc -h 2>&1 | head -n 3
```

```bash
# 결과 (macOS /usr/bin/nc — --apple-* 옵션이 보이면 macOS 기본판)
usage: nc [-46AacCDdEFhklMnOortUuvz] [-K tc] [-b boundif] [-i interval] [-p source_port]
	  [--apple-recv-anyif] [--apple-awdl-unres]
	  [--apple-boundif ifbound]
```

Linux 에서는 심볼릭 링크 대상이 `/bin/nc.openbsd`, `/bin/nc.traditional`, `/usr/bin/ncat` 가운데 하나로 갈립니다. 소속 패키지는 Debian 계열은 `dpkg -S`, RHEL 계열은 `rpm -qf` 에 실제 바이너리 경로를 넘겨 확인합니다(macOS 환경이라 미실행).

### TCP 포트 열림 확인

> 데이터를 보내지 않고 대상 호스트의 TCP 포트가 열려 있는지 제한 시간 안에 확인합니다.

```bash
# 열린 TCP 포트 확인
#   -v        진단 메시지를 표준 오류에 출력한다
#   -z        데이터를 보내지 않고 연결 가능 여부만 검사한다
#   -w 3      접속·유휴 제한 시간을 3초로 둔다
nc \
  -v \
  -z \
  -w 3 \
  127.0.0.1 18450; echo $?
# Connection to 127.0.0.1 port 18450 [tcp/*] succeeded! / 0

# DNS 조회 없이 숫자 주소만 쓰려면 -n 을 붙인다 (방화벽·폐쇄망에서 지연 방지)
#   -n        도메인 이름·포트 이름 해석을 건너뛴다
nc -vzn -w 3 127.0.0.1 18450; echo $?    # Connection to 127.0.0.1 port 18450 [tcp/*] succeeded! / 0

# 닫힌 포트는 즉시 Connection refused 와 종료 코드 1 을 낸다
nc -vz -w 3 127.0.0.1 18459; echo $?    # nc: connectx to 127.0.0.1 port 18459 (tcp) failed: Connection refused / 1
```

원격 호스트를 점검할 때도 같은 꼴로 `nc -vz -w 3 192.0.2.10 443` 처럼 씁니다. 방화벽이 패킷을 버리면(DROP) `Connection refused` 가 오지 않으므로 `-w` 로 제한 시간을 두어야 명령이 멈추지 않습니다.

### UDP 포트 확인의 한계

> `-u` 로 UDP 모드를 켜더라도 응답이 없다는 사실만으로는 포트가 열렸다고 단정할 수 없습니다.

```bash
# 아무 프로세스도 듣지 않는 UDP 18459 포트에 검사한다
#   -u        TCP 대신 UDP 를 쓴다
nc -vzu -w 2 127.0.0.1 18459; echo $?    # Connection to 127.0.0.1 port 18459 [udp/*] succeeded! / 0
```

아무 서버도 없는데 `succeeded!` 와 종료 코드 `0` 이 나왔습니다. 이유는 아래 「UDP -uz 의 거짓 성공」 에서 풉니다.

### 리슨과 파일·텍스트 전송

> 한쪽에서 포트를 열어 듣고 다른 쪽에서 표준 입력을 흘려 파일이나 짧은 문자열을 보냅니다.

```bash
# 수신 측: 18451 포트를 열어 받은 내용을 recv.txt 에 저장한다 (백그라운드 실행)
#   -l        접속을 시도하지 않고 들어오는 연결을 기다린다
nc -l 18451 > recv.txt &

# 송신 측: hello.txt 내용을 18451 포트로 보내고 2초 유휴 뒤 닫는다
nc -w 2 127.0.0.1 18451 < hello.txt; echo $?    # 0

# 수신 파일 확인
cat recv.txt    # hello netcat
```

한 번 연결이 끝나도 계속 듣고 싶으면 `-k` 를 함께 줍니다(`nc -lk 18451`). 입력 EOF 뒤 소켓을 바로 닫으려면 OpenBSD 계열은 `-N`, Debian·`ncat` 계열은 `-q 0` 을 붙입니다.

### 간단한 HTTP 요청 보내기

> `curl` 이 없는 최소 컨테이너나 장비에서 텍스트 프로토콜 응답을 직접 확인할 때 씁니다.

```bash
# HTTP/1.0 요청 헤더를 보내고 응답 헤더를 받는다
printf 'HEAD /hello.txt HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' \
  | nc -w 3 127.0.0.1 18452
```

```bash
# 결과
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.14.4
Date: Sun, 13 Dec 2026 05:37:36 GMT
Content-type: text/plain
Content-Length: 13
Last-Modified: Sun, 13 Dec 2026 05:37:35 GMT
```

HTTP 는 줄 끝이 CRLF(`\r\n`)여야 하므로 `printf` 에 `\r\n` 을 명시합니다. HTTPS(TLS) 는 평문 `nc` 로 통과하지 못하므로 `ncat --ssl example.com 443` 이나 `openssl s_client` 를 씁니다.

### tcpdump·ss와 함께 보기

> `nc` 는 연결 시도 결과만 알려 주므로, 패킷 왕복과 서버 소켓 상태는 `tcpdump`·`ss` 로 함께 확인합니다.

```bash
# Linux 서버 쪽에서 해당 포트가 실제 LISTEN 중인지와 수신 큐를 본다 (macOS 미실행)
ss -tln 'sport = :18450'

# TCP 핸드셰이크 패킷(SYN, SYN-ACK, ACK, RST)을 직접 잡는다 (루트 권한 필요, 미실행)
sudo tcpdump -nn -i any 'host 192.0.2.10 and port 443'
```

`tcpdump` 에서 `SYN` 만 나가고 응답이 없으면 경로·방화벽 DROP, `RST` 가 돌아오면 포트 미오픈이나 REJECT 입니다. 서버 소켓 큐와 프로세스 확인은 [ss 참조 시트](./ss.md)를 참고합니다.

### 실습 정리

```bash
# 띄운 시험 서버를 멈추고 임시 폴더를 지운다
kill $(cat /tmp/nc-lab/pids) 2>/dev/null
rm -rf /tmp/nc-lab
```



## 주의사항과 동작 원리

### -z 성공은 TCP 연결까지

> `nc -vz` 가 `succeeded!` 를 내더라도 애플리케이션이 정상 응답한다는 뜻은 아닙니다.

```bash
# 18450 서버는 accept() 만 하고 응답을 주지 않는다. 그래도 -z 는 성공한다
nc -vz -w 2 127.0.0.1 18450; echo $?    # Connection to 127.0.0.1 port 18450 [tcp/*] succeeded! / 0

# 실제 HTTP 요청을 보내면 2초 뒤 빈 출력으로 끝난다
printf 'HEAD / HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' | nc -w 2 127.0.0.1 18450 | wc -c    # 0
```

`-z` 는 데이터를 보내지 않고 TCP 3-way handshake(`SYN` → `SYN-ACK` → `ACK`) 완료만 본 뒤 연결을 닫습니다.[^z-meaning] 프로세스가 멈춰 있어도 커널이 연결을 받아 두면 `-z` 는 `0` 을 반환합니다. 서비스 정상 여부는 실제 프로토콜 요청이나 헬스 체크로 확인해야 합니다.

### UDP -uz 의 거짓 성공

> UDP 는 연결 수립 절차가 없어 `nc -vzu` 가 닫힌 포트에서도 성공을 보고합니다.

```bash
# 닫힌 UDP 18459 포트에서 종료 코드 0 이 나온다
nc -vzu -w 2 127.0.0.1 18459; echo $?    # Connection to 127.0.0.1 port 18459 [udp/*] succeeded! / 0
```

OpenBSD `nc(1)` 매뉴얼은 `-uz` 조합의 UDP 스캔이 대상 장비 상태와 무관하게 항상 성공을 보고한다고 명시합니다.[^udp-caveat] 도달 여부는 수신 측 `tcpdump` 로 확인하거나, DNS 질의처럼 프로토콜 응답 패킷을 직접 받아 검증합니다.

### 구현마다 갈리는 -l·-p

> 스크립트에 `nc -l -p 18455` 를 고정해 두면 OpenBSD·macOS 환경에서 바로 실패합니다.

```bash
# macOS /usr/bin/nc 에서 -l 과 -p 만 주면 포트가 빠졌다고 오류를 낸다
nc -l -p 18455; echo $?    # nc: missing port with option -l / 1

# 포트 번호를 위치 인자로 주면 정상으로 연다
nc -l 18455
```

전통 `netcat-traditional` 은 `-l -p 포트` 를 요구하지만, OpenBSD `nc` 는 `-l` 과 `-p` 동시 사용을 금지합니다.[^diff-lp] 여러 배포판에서 돌 스크립트는 먼저 구현을 판별하거나 `ncat`·`python3` 처럼 인터페이스가 고정된 도구를 고릅니다.



## 관련 문서

> 네트워크 진단에서 `nc` 와 함께 보는 시트입니다.

- [ss 참조 시트](./ss.md) — 서버 쪽 리슨 포트, TCP 상태, 소켓 큐(`Recv-Q`·`Send-Q`)와 프로세스를 확인할 때
- [firewall-cmd 참조 시트](./firewall-cmd.md) — `nc -vz` 가 막혔을 때 firewalld 의 zone·포트 허용 규칙을 볼 때
- [iptables 참조 시트](./iptables.md) — Netfilter 체인의 DROP·REJECT 규칙과 패킷 카운터를 추적할 때
- [리눅스 명령어 시트](../README.md) — 다른 리눅스 명령어 시트 목록



## 참고 자료

> 검증 환경, 공식 매뉴얼, 각주 근거입니다.

- 검증 환경: macOS 26.6.2 (Darwin 25.6.0), `/usr/bin/nc` — 2026-12-13 실측
- [OpenBSD nc(1)](https://man.openbsd.org/nc.1)
- [Debian nc_openbsd(1) — netcat-openbsd 1.219-1](https://manpages.debian.org/bookworm/netcat-openbsd/nc_openbsd.1.en.html)
- [Debian nc.traditional(1) — netcat-traditional 1.10-47](https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html)
- [Nmap Ncat Reference Guide — ncat(1)](https://nmap.org/book/ncat-man.html)
- [Nmap Changelog](https://nmap.org/changelog.html)

[^impl]: Debian 은 `netcat-openbsd` 와 `netcat-traditional` 패키지를 별도 제공하며 각각 `nc_openbsd(1)`·`nc.traditional(1)` 매뉴얼을 둡니다. Nmap 프로젝트의 `ncat(1)` 은 RHEL 계열에서 `nmap-ncat` 패키지로 배포됩니다.
[^env]: macOS 26.6.2 `/usr/bin/nc` 는 `nc -h` 에서 `--apple-*` 확장 옵션을 함께 출력하는 Apple 의 OpenBSD 파생판입니다. Linux 전용 명령(`ss`, `dpkg -S`, `rpm -qf`)과 루트 권한이 필요한 `tcpdump` 는 본문에서 미실행으로 밝혔습니다.
[^diff-lp]: OpenBSD `nc(1)` `-l` — "Cannot be used together with any of the options -psxz." <https://man.openbsd.org/nc.1> / Debian `nc_openbsd(1)` `-l` — "The destination and port to listen on can be specified either as non-optional arguments, or with options -s and -p respectively." <https://manpages.debian.org/bookworm/netcat-openbsd/nc_openbsd.1.en.html> / Debian `nc.traditional(1)` SYNOPSIS — "nc -l -p port [-options] [hostname] [port]" <https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html>
[^diff-z]: Nmap Changelog `Nmap 7.25BETA2 [2016-09-01]` — "[Ncat] [GH#444] Added a -z option to Ncat." <https://nmap.org/changelog.html> 현행 `ncat(1)` 옵션 요약 — "-z Zero-I/O mode, report connection status only" <https://nmap.org/book/ncat-man.html>
[^diff-w]: OpenBSD `nc(1)` `-w` — "Connections which cannot be established or are idle timeout after timeout seconds. The -w flag has no effect on the -l option, i.e. nc will listen forever for a connection, with or without the -w flag." <https://man.openbsd.org/nc.1> / `ncat(1)` — "-w, --wait <time> Connect timeout", "-i, --idle-timeout <time> Idle read/write timeout" <https://nmap.org/book/ncat-man.html>
[^diff-eof]: OpenBSD `nc(1)` `-N` — "shutdown(2) the network socket after EOF on the input." <https://man.openbsd.org/nc.1> / Debian `nc_openbsd(1)` `-q` — "after EOF on stdin, wait the specified number of seconds and then quit. ... Specifying a non-negative seconds implies -N." <https://manpages.debian.org/bookworm/netcat-openbsd/nc_openbsd.1.en.html> / `ncat(1)` — "--no-shutdown Continue half-duplex when receiving EOF on stdin", "-q <time> After EOF on stdin, wait <time> then quit." <https://nmap.org/book/ncat-man.html>
[^exit-code]: OpenBSD `nc(1)` EXIT STATUS — "The nc utility exits 0 on success, and >0 if an error occurs." <https://man.openbsd.org/nc.1> / `ncat(1)` Exit Code — "0 means there was no error. 1 means there was a network error of some kind, for example 'Connection refused' or 'Connection reset'. 2 is reserved for all other errors, like an invalid option or a nonexistent file." <https://nmap.org/book/ncat-man.html>
[^z-meaning]: OpenBSD `nc(1)` `-z` — "Only scan for listening daemons, without sending any data to them. Cannot be used together with -l." <https://man.openbsd.org/nc.1>
[^udp-caveat]: OpenBSD `nc(1)` CAVEATS — "UDP port scans using the -uz combination of flags will always report success irrespective of the target machine's state. However, in conjunction with a traffic sniffer either on the target machine or an intermediary device, the -uz combination could be useful for communications diagnostics." <https://man.openbsd.org/nc.1>
