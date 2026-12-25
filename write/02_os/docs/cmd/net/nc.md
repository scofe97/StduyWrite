---
title: nc 참조 시트
tags: [linux, cheatsheet, nc, netcat, ncat, tcp, udp, network, cli, reference]
status: final
source:
  - OpenBSD nc(1) (https://man.openbsd.org/nc.1)
  - FreeBSD nc(1) (15.2-RELEASE, https://man.freebsd.org/cgi/man.cgi?query=nc&sektion=1)
  - Debian netcat-openbsd nc_openbsd(1) (1.219-1, https://manpages.debian.org/bookworm/netcat-openbsd/nc_openbsd.1.en.html)
  - Ubuntu 24.04 LTS netcat-openbsd (1.226-1ubuntu2, readlink -f·dpkg-query·nc -h·man nc 읽기 전용 조회)
  - Debian netcat-traditional nc.traditional(1) (1.10-47, https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html)
  - Nmap Ncat Reference Guide (Ncat 7.99SVN, https://nmap.org/book/ncat-man.html)
  - Nmap Changelog (https://nmap.org/changelog.html)
  - macOS 26.6.2 /usr/bin/nc (man nc·nc -h 실측)
related:
  - ../README.md
  - ./ss.md
  - ./tcpdump.md
  - ./firewall-cmd.md
  - ./iptables.md
updated: 2026-12-25
---

# nc 참조 시트

---

> TCP·UDP 포트 연결 확인과 배너·파일 입출력을 다루는 `nc` 의 사용법을 구현별 차이와 함께 정리했습니다.

## 개요

> 같은 `nc` 이름 아래 옵션 문법과 타임아웃 동작이 다른 네 갈래 구현이 섞여 있어 점검 전에 구현부터 가려야 합니다.

Debian·Ubuntu 기본은 OpenBSD netcat(`netcat-openbsd`)입니다. 초기 netcat 원작자 별칭인 *Hobbit* 의 구판은 `netcat-traditional` 입니다. RHEL 계열은 Nmap 프로젝트의 `ncat`(`nmap-ncat`)을 `nc` 로 제공하기도 합니다.[^impl]

실행 출력은 macOS 26.6.2 `/usr/bin/nc` 에서 `127.0.0.1` 과 `192.0.2.1` 로 실측했습니다. macOS `/usr/bin/nc` 는 Apple 의 OpenBSD 파생판입니다. Linux `netcat-openbsd` 1.226-1ubuntu2 는 Ubuntu 24.04 LTS 에서 패키지·도움말·매뉴얼만 읽기 전용으로 조회했습니다. 그 밖의 구현과 Linux 전용 명령은 공식 매뉴얼과 대조했습니다.[^env]



## 핵심 문법

> 호스트·포트를 위치 인자로 주고, `-z`·`-l`·`-u` 옵션으로 검사·리슨·프로토콜을 전환합니다.

```bash
# 호출 형태 (macOS /usr/bin/nc -h usage 발췌; Apple 확장 옵션 생략, 전체는 nc -h)
nc [-46AacCDdEFhklMnOortUuvz] [-G conntimo] [-i interval]
   [-p source_port] [-s source_ip_address] [-w timeout] [hostname] [port[s]]

# 심볼릭 링크 대상과 도움말로 구현 판별 (내 nc 구현 확인)
readlink -f "$(command -v nc)"
nc -h 2>&1 | head -n 3

# 데이터 없이 TCP 포트 열림 검사 — macOS 전용 -G 사용, Linux 는 -G 대신 -w 3 (TCP 포트 열림 확인)
nc -vz -G 3 127.0.0.1 18450

# UDP 전송 진단 — 닫힌 포트도 항상 succeeded! 와 0 반환 (UDP 포트 확인의 한계)
nc -vzu -w 2 127.0.0.1 18459

# 파일 수신과 송신 — 터미널 2개나 & 로 실행, hello.txt 는 「실습 준비」에서 생성 (리슨과 파일·텍스트 전송)
#   netcat-traditional 은 -l -p 18451 형태 필요, -l 127.0.0.1 은 로컬 바인딩 제한
nc -l 127.0.0.1 18451 > recv.txt &
nc -w 2 127.0.0.1 18451 < hello.txt

# HTTP/1.0 헤더 요청 전송 (간단한 HTTP 요청 보내기)
printf 'HEAD /hello.txt HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' | nc -w 3 127.0.0.1 18452

# 접속 직후 서버 인사말 읽기 (서버 배너 확인)
nc -w 1 127.0.0.1 18453 < /dev/null

# 소켓·패킷 도구와 연계 — ss 는 Linux 전용 (tcpdump·ss와 함께 보기)
ss -tln 'sport = :18450'
```

### 구현별 옵션 차이

> 같은 플래그라도 구현에 따라 뜻이 정반대이거나 지원하지 않으므로 아래 주석 대조표로 확인합니다.

```bash
# 항목           구현                 동작 (매뉴얼 대조 · macOS/Ubuntu 표시분 직접 확인)
# -l 포트 지정   OpenBSD              nc -l 8080 (-p·-s·-x·-z 와 동시 사용 불가)
#                macOS /usr/bin/nc    nc -l 8080 (-p·-s·-z 와 동시 사용 불가, 실측)
#                netcat-openbsd       nc -l 8080 또는 nc -l -p 8080 모두 허용 (Ubuntu man 조회)
#                netcat-traditional   nc -l -p 8080 (-p 필수)
#                ncat                 ncat -l 8080 (위치 인자 또는 -p)
#
# -z (Zero-I/O)  OpenBSD·macOS        지원 (포트 범위 lo-hi 포함)
#                netcat-openbsd       지원 (포트 범위 lo-hi 포함, Ubuntu man 조회)
#                netcat-traditional   지원 (포트 범위 lo-hi 포함)
#                ncat                 Nmap 7.25BETA2(2016)부터 지원, 이전 판 없음, 포트 범위 미지원
#
# -w (타임아웃)  OpenBSD              접속·유휴 겸용 (-l 에는 무효)
#                netcat-openbsd       접속·유휴 겸용 (-l 에는 무효, Ubuntu man 조회)
#                macOS /usr/bin/nc    유휴 전용, TCP 접속 제한은 -G 초 (-l 에는 무효, 실측)
#                                     nc -h 는 "connects and final net reads" 로 출력하므로 주의
#                netcat-traditional   접속·최종 읽기 타임아웃 (man 표기: connects and final net reads)
#                ncat                 접속 전용 (유휴 타임아웃은 -i / --idle-timeout 별도)
#
# -e·-c 옵션     netcat-traditional   -e 파일 · -c 셸 명령 실행 (보안 주의)
#                ncat                 -e 파일 · -c/--sh-exec 셸 명령 실행 (보안 주의)
#                OpenBSD              명령 실행 미지원 (-c 는 TLS 켜기, -e 이름은 TLS 호스트명 검증)
#                macOS /usr/bin/nc    명령 실행 미지원 (-c 는 CRLF 줄바꿈 변환)
#                netcat-openbsd       명령 실행 미지원 (CRLF 변환은 대문자 -C)
#
# EOF 뒤 종료    OpenBSD              -N (입력 EOF 뒤 shutdown(2) 호출, -q 없음)
#                macOS /usr/bin/nc    반닫힘 -N·-q 없음 (-N 은 adaptive write timeout num_probes, 실측)
#                netcat-openbsd       -N 과 -q 초 모두 지원 (-q 0 이상은 -N 포함, 음수는 무한 대기)
#                netcat-traditional   -q 초 지원 (-N 없음; -q 0 은 응답 대기 없이 즉시 종료, 음수는 무한 대기)
#                ncat                 기본 반닫힘 뒤 상대가 닫을 때까지 수신 (억제는 --no-shutdown)
#                                     -q 시간은 Nmap 7.96(2025)부터 (기본 초, ms·s·m·h 지원, 음수는 무한 대기)
```

구현별 매뉴얼 근거는 각주에 모았습니다.[^diff-lp][^diff-z][^diff-w][^diff-ce][^diff-eof]



## 종료 코드

> TCP 연결 성공은 `0`, 거부·타임아웃·옵션 오류는 `0` 이 아닌 값을 돌려줍니다. 단 UDP `-uz` 는 닫힌 포트에서도 `0` 을 돌려줍니다.[^exit-code]

```bash
# FreeBSD nc(1) (매뉴얼 EXIT STATUS 절 명시)
# 0   성공
# >0  오류

# macOS /usr/bin/nc (매뉴얼 EXIT STATUS 절 없음, 직접 실측값)
# 0   연결·전송 성공, 닫힌 UDP -vzu 포함
# 1   연결 거부, -G 접속 타임아웃, 잘못된 옵션

# OpenBSD nc(1) · netcat-openbsd · netcat-traditional
# -   공식 매뉴얼에 EXIT STATUS 절 없음 (Linux 바이너리 미실행으로 값 미확인)

# Nmap ncat(1) (매뉴얼 Exit Code 절 명시)
# 0   오류 없음
# 1   네트워크 오류 (Connection refused, Connection reset 등)
# 2   그 밖의 오류 (잘못된 옵션, 없는 파일 등)

# 닫힌 TCP 포트에 접속하면 macOS 에서 종료 코드 1 을 돌려준다 (DROP 차단은 -G 초로 제한)
nc -vz -G 3 127.0.0.1 18459; echo $?    # nc: connectx to 127.0.0.1 port 18459 (tcp) failed: Connection refused / 1
```



## 유스케이스

### 실습 준비

> `python3` 가 설치된 환경에서 아래 블록을 실행하면 `127.0.0.1` 에 시험 파일과 서버 3종(18450·18452·18453)이 기동됩니다.

```bash
# 작업 폴더와 전송용 파일 생성 (리슨과 파일·텍스트 전송, 간단한 HTTP 요청 보내기)
mkdir -p /tmp/nc-lab && cd /tmp/nc-lab
printf 'hello netcat\n' > hello.txt

# 18450: TCP 연결만 받고 응답하지 않는 서버 (TCP 포트 열림 확인, -z 성공은 TCP 연결까지)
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

# 18452: 정적 HTTP 서버 (간단한 HTTP 요청 보내기)
python3 -m http.server 18452 --bind 127.0.0.1 --directory /tmp/nc-lab >/dev/null 2>&1 &
echo $! >> pids

# 18453: 접속 직후 배너만 보내는 TCP 서버 (서버 배너 확인)
python3 -c '
import socket, time
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 18453))
s.listen(5)
while True:
    c, _ = s.accept()
    c.sendall(b"SSH-2.0-TestBanner_1.0\r\n")
    time.sleep(3)
    c.close()
' &
echo $! >> pids

# 기동 대기 뒤 프로세스 생존 확인 (모두 alive 가 찍혀야 준비 완료)
sleep 0.3
for p in $(cat pids); do kill -0 "$p" && echo "pid $p alive"; done
```

### 내 nc 구현 확인

> 심볼릭 링크 대상과 도움말 첫 줄, 패키지 조회로 어느 구현인지 가립니다.

```bash
# 실제 바이너리 경로 확인 (macOS 실측)
readlink -f "$(command -v nc)"    # /usr/bin/nc

# 도움말 앞 3줄 확인 (macOS 실측)
nc -h 2>&1 | head -n 3
```

```bash
# 결과 (macOS /usr/bin/nc — --apple-* 옵션이 보이면 macOS 기본판)
usage: nc [-46AacCDdEFhklMnOortUuvz] [-K tc] [-b boundif] [-i interval] [-p source_port]
	  [--apple-recv-anyif] [--apple-awdl-unres]
	  [--apple-boundif ifbound]
```

```bash
# 결과 (Ubuntu 24.04 LTS 읽기 전용 조회 — 첫 줄에 Debian patchlevel 배너 출력)
OpenBSD netcat (Debian patchlevel 1.226-1ubuntu2)
usage: nc [-46CDdFhklNnrStUuvZz] [-I length] [-i interval] [-M ttl]
```

```bash
# Linux 에서 소속 패키지 확인 (읽기 전용 조회, Ubuntu 24.04 usrmerge 환경은 /bin 경로 확인)
NC_BIN="$(readlink -f "$(command -v nc)")"
dpkg -S "$NC_BIN" 2>/dev/null || dpkg -S "/bin/$(basename "$NC_BIN")" 2>/dev/null || rpm -qf "$NC_BIN"
```

Linux 의 다른 두 구현은 공식 매뉴얼 기준(미실행)으로 이렇게 구분합니다. `netcat-traditional` 은 `-l -p port` 구문과 `-e`·`-c` 명령 실행 옵션을 안내합니다. `Nmap ncat` 은 `--version` 을 지원하며 도움말 첫머리에 `Ncat 7.99SVN ( https://nmap.org/ncat )` 꼴의 배너를 출력합니다.

Ubuntu 24.04 LTS 에서 `readlink -f` 결과는 `/usr/bin/nc.openbsd` 입니다. 반면 `dpkg -S` 에는 `/bin/nc.openbsd` 로 등록돼 있습니다.

### TCP 포트 열림 확인

> 데이터를 보내지 않고 대상 호스트의 TCP 포트가 열려 있는지 제한 시간 안에 확인합니다.

```bash
# 열린 TCP 포트 확인 (macOS 실측)
#   -v        진단 메시지를 표준 오류에 출력한다
#   -z        데이터를 보내지 않고 연결 가능 여부만 검사한다
#   -G 3      TCP 접속 제한 시간을 3초로 둔다 (macOS 전용, Linux 는 -w 3 사용)
nc \
  -v \
  -z \
  -G 3 \
  127.0.0.1 18450; echo $?
# Connection to 127.0.0.1 port 18450 [tcp/*] succeeded! / 0

# DNS 조회 없이 숫자 주소만 쓰려면 -n 을 붙인다 (폐쇄망 지연 방지)
#   -n        도메인 이름·포트 이름 해석을 건너뛴다
nc -vzn -G 3 127.0.0.1 18450; echo $?    # Connection to 127.0.0.1 port 18450 [tcp/*] succeeded! / 0

# 닫힌 포트는 즉시 Connection refused 와 종료 코드 1 을 낸다
nc -vz -G 3 127.0.0.1 18459; echo $?    # nc: connectx to 127.0.0.1 port 18459 (tcp) failed: Connection refused / 1

# 응답 없는 주소(DROP 모사, RFC 5737)는 -G 1 로 1초 만에 끊긴다 (macOS 에서 -w 1 은 접속 타임아웃에 듣지 않아 커널 기본 75초 대기)
nc -vz -G 1 192.0.2.1 443; echo $?    # nc: connectx to 192.0.2.1 port 443 (tcp) failed: Operation timed out / 1
```

방화벽이 패킷을 버리면(DROP) `Connection refused` 가 오지 않습니다. macOS 는 `-G`, Linux 구현은 `-w` 로 접속 제한 시간을 두어야 명령이 멈추지 않습니다.

### UDP 포트 확인의 한계

> `-u` 로 UDP 모드를 켜더라도 `-vzu` 는 닫힌 포트에서 항상 성공을 보고합니다.

```bash
# 아무 프로세스도 듣지 않는 UDP 18459 포트에 검사한다
#   -u        TCP 대신 UDP 를 쓴다
nc -vzu -w 2 127.0.0.1 18459; echo $?    # Connection to 127.0.0.1 port 18459 [udp/*] succeeded! / 0
```

UDP 는 연결 수립 절차가 없어 닫힌 포트에도 `succeeded!` 와 종료 코드 `0` 이 나옵니다. 근거와 대체 진단법은 아래 「UDP -uz 의 거짓 성공」 에 모았습니다.

### 리슨과 파일·텍스트 전송

> 한쪽에서 로컬 주소로 포트를 열어 듣고 다른 쪽에서 표준 입력을 흘려 파일이나 문자열을 보냅니다.

```bash
# 수신 측: 127.0.0.1:18451 만 열어 recv.txt 에 저장한다 (호스트 생략 시 *:18451 전체 인터페이스 바인딩)
#   -l        접속을 시도하지 않고 들어오는 연결을 기다린다
nc -l 127.0.0.1 18451 > recv.txt &
LPID=$!
sleep 0.2

# 송신 측: hello.txt 를 보낸다 (상대가 닫지 않으면 유휴 2초 뒤 종료; 먼저 닫으면 약 0.01초 만에 종료 실측)
nc -w 2 127.0.0.1 18451 < hello.txt; echo $?    # 0

# 수신 프로세스 종료 대기 뒤 파일 내용 확인
wait "$LPID"
cat recv.txt    # hello netcat
```

계속 듣고 싶으면 `-k` 를 함께 줍니다(`nc -lk 127.0.0.1 18451`). `ncat` 은 `--allow 192.0.2.10` 처럼 접속 허용 호스트를 추가로 제한할 수 있습니다.

`shutdown(2)` 은 소켓의 송신 방향만 먼저 닫아 입력 끝(EOF)을 알리는 시스템 콜입니다. 입력 EOF 뒤 반닫힘하고 응답까지 받으려면 OpenBSD 는 `-N`, `netcat-openbsd` 는 `-N` 또는 `-q 0` 을 씁니다. `ncat` 은 기본으로 반닫힘 뒤 상대가 닫을 때까지 수신하므로 별도 옵션이 필요 없습니다. `netcat-traditional` 은 `-q 0` 이 응답을 읽지 않고 바로 종료하므로 `-q <대기 초>`(양의 정수)를 줍니다.[^diff-eof]

macOS `/usr/bin/nc` 의 `-N` 은 adaptive write timeout 탐지 횟수 옵션입니다. 인자 없이 주면 오류(`rc=1`)로 끝납니다.

```bash
# macOS /usr/bin/nc 에서 -N 을 반닫힘 옵션으로 쓰면 실패한다 (실측)
nc -N -vz 127.0.0.1 18459; echo $?    # nc: invalid tcp adaptive write timeout value / 1
```

### 간단한 HTTP 요청 보내기

> `curl` 이 없는 최소 컨테이너나 장비에서 텍스트 프로토콜 응답을 직접 확인할 때 씁니다.

```bash
# HTTP/1.0 요청 헤더를 보내고 응답 헤더를 받는다
printf 'HEAD /hello.txt HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' \
  | nc -w 3 127.0.0.1 18452
```

```bash
# 결과 (macOS 실측)
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.14.4
Date: Fri, 25 Dec 2026 05:08:19 GMT
Content-type: text/plain
Content-Length: 13
Last-Modified: Fri, 25 Dec 2026 05:08:17 GMT
```

HTTP 는 줄 끝이 CRLF(`\r\n`)여야 하므로 `printf` 에 `\r\n` 을 적습니다. HTTPS(TLS) 는 평문 `nc` 로 통과하지 못하므로 `openssl s_client` 나 `ncat --ssl` 을 씁니다. `ncat --ssl` 은 서버 인증서를 검증하지 않으므로 신뢰·도메인 검증이 필요하면 `--ssl-verify` 를 붙입니다.

### 서버 배너 확인

> SSH·SMTP 처럼 접속 직후 인사말을 보내는 TCP 서비스의 버전 응답을 제한 시간 안에 읽습니다.

```bash
# 입력을 바로 닫아(< /dev/null) 모든 구현에서 배너만 읽고 1초 유휴 뒤 끊는다 (macOS 실측)
#   < /dev/null   stdin EOF 전달 (OpenBSD·macOS·netcat-openbsd 는 -d 로도 대체 가능)
nc -w 1 127.0.0.1 18453 < /dev/null; echo $?    # SSH-2.0-TestBanner_1.0 / 0
```

무응답 호스트에 멈추지 않으려면 macOS 는 `-G 2`, Linux 는 `-w 2` 를 함께 줍니다. SMTP 같은 요청 대기 서비스는 `printf 'QUIT\r\n' | nc -w 2 192.0.2.10 25` 꼴로 종료 명령을 보냅니다.

### tcpdump·ss와 함께 보기

> `nc` 는 연결 시도 결과만 알려 주므로, 패킷 왕복과 서버 소켓 상태는 `tcpdump`·`ss` 로 함께 확인합니다.

```bash
# Linux 서버 쪽에서 해당 포트가 실제 LISTEN 중인지와 수신 큐를 본다 (Linux 전용, 미실행)
ss -tln 'sport = :18450'

# TCP 핸드셰이크 패킷(SYN, SYN-ACK, ACK, RST)을 직접 잡는다 (루트 권한 필요, 미실행)
sudo tcpdump -nn -i any 'host 192.0.2.10 and port 443'
```

`tcpdump` 에서 `SYN` 만 나가고 응답이 없으면 경로·방화벽 DROP 입니다. `RST` 가 돌아오면 포트 미오픈이거나 TCP RST 로 거부하는 REJECT 차단입니다. 패킷 캡처 필터와 방화벽 훅 순서는 [tcpdump 참조 시트](./tcpdump.md), 서버 소켓 큐 확인은 [ss 참조 시트](./ss.md)를 참고합니다.

### 실습 정리

```bash
# 띄운 시험 서버를 멈추고 홈으로 이동한 뒤 임시 폴더를 지운다
kill $(cat /tmp/nc-lab/pids) 2>/dev/null
cd ~ && rm -rf /tmp/nc-lab
```



## 주의사항과 동작 원리

### -z 성공은 TCP 연결까지

> `nc -vz` 가 `succeeded!` 를 내더라도 애플리케이션이 정상 응답한다는 뜻은 아닙니다.

```bash
# 18450 서버는 accept() 만 하고 응답을 주지 않는다. 그래도 -z 는 성공한다 (macOS 실측)
nc -vz -G 2 127.0.0.1 18450; echo $?    # Connection to 127.0.0.1 port 18450 [tcp/*] succeeded! / 0

# 실제 HTTP 요청을 보내면 2초 유휴 뒤 빈 출력(0바이트)으로 끝난다
printf 'HEAD / HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' | nc -w 2 127.0.0.1 18450 | wc -c    # 0
```

`-z` 는 데이터를 보내지 않고 TCP 3-way handshake 완료만 본 뒤 연결을 닫습니다.[^z-meaning] 핸드셰이크는 `SYN`, `SYN-ACK`, `ACK` 세 단계입니다. 프로세스가 멈춰 있어도 커널이 연결을 받아 두면 `-z` 는 `0` 을 돌려주므로 서비스 정상 여부는 실제 요청으로 확인합니다.

### UDP -uz 의 거짓 성공

> UDP 는 연결 수립 절차가 없어 `nc -vzu` 가 닫힌 포트에서도 성공을 보고합니다.

앞선 「UDP 포트 확인의 한계」 실행 결과처럼 닫힌 UDP `18459` 포트에서도 `succeeded!` 와 종료 코드 `0` 이 나옵니다. OpenBSD `nc(1)` `CAVEATS` 는 `-uz` 스캔이 항상 성공을 보고한다고 명시합니다.[^udp-caveat] 도달 여부는 수신 측 `tcpdump` 로 확인하거나 DNS 질의처럼 프로토콜 응답 패킷을 직접 받아 검증합니다.

### 구현마다 갈리는 -l·-p

> 스크립트에 `nc -l -p 18455` 를 고정해 두면 OpenBSD·macOS 환경에서 바로 실패합니다.

```bash
# macOS /usr/bin/nc 에서 -l 과 -p 만 주면 포트가 빠졌다고 오류를 낸다 (실측)
nc -l -p 18455 2>&1 | head -n 1    # nc: missing port with option -l

# 포트 번호를 위치 인자로 주면 정상으로 연다 (종료는 Ctrl+C)
nc -l 127.0.0.1 18455
```

`netcat-traditional` 은 `-l -p 포트` 를 요구합니다. 반면 OpenBSD 와 macOS `nc` 는 `-l` 과 `-p` 동시 사용을 금지합니다.[^diff-lp] 여러 배포판에서 돌 스크립트는 먼저 구현을 판별하거나 `ncat`·`python3` 처럼 인터페이스가 고정된 도구를 고릅니다.



## 관련 문서

> 네트워크 진단에서 `nc` 와 함께 보는 시트입니다.

- [ss 참조 시트](./ss.md) — 서버 쪽 리슨 포트, TCP 상태, 소켓 큐(`Recv-Q`·`Send-Q`)와 프로세스를 확인할 때
- [tcpdump 참조 시트](./tcpdump.md) — 양단에서 SYN·SYN-ACK·RST 패킷 송수신을 직접 확인할 때
- [firewall-cmd 참조 시트](./firewall-cmd.md) — `nc -vz` 가 막혔을 때 firewalld 의 zone·포트 허용 규칙을 볼 때
- [iptables 참조 시트](./iptables.md) — Netfilter 체인의 DROP·REJECT 규칙과 패킷 카운터를 추적할 때
- [리눅스 명령어 시트](../README.md) — 다른 리눅스 명령어 시트 목록



## 참고 자료

> 검증 환경, 공식 매뉴얼, 각주 근거입니다.

- 직접 실측: macOS 26.6.2 (Darwin 25.6.0), `/usr/bin/nc` — 2026-12-25
- 읽기 전용 조회: Ubuntu 24.04 LTS, `netcat-openbsd` 1.226-1ubuntu2 (`readlink -f`·`dpkg-query`·`nc -h`·`man nc`, 실행·송수신 미수행) — 2026-12-25
- 공식 매뉴얼 대조(미설치): [OpenBSD nc(1)](https://man.openbsd.org/nc.1) · [FreeBSD nc(1) 15.2-RELEASE](https://man.freebsd.org/cgi/man.cgi?query=nc&sektion=1) · [Debian nc.traditional(1) 1.10-47](https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html) · [Nmap Ncat Reference Guide 7.99SVN](https://nmap.org/book/ncat-man.html) · [Nmap Changelog](https://nmap.org/changelog.html)
- [Debian nc_openbsd(1) — netcat-openbsd 1.219-1](https://manpages.debian.org/bookworm/netcat-openbsd/nc_openbsd.1.en.html)

[^impl]: Debian 은 `netcat-openbsd` 와 `netcat-traditional` 패키지를 별도 제공하며 각각 `nc_openbsd(1)`·`nc.traditional(1)` 매뉴얼을 둡니다. Nmap 프로젝트의 `ncat(1)` 은 RHEL 계열에서 `nmap-ncat` 패키지로 배포됩니다.
[^env]: macOS 26.6.2 `/usr/bin/nc` 는 `nc -h` 에서 `--apple-*` 확장 옵션을 함께 출력하는 Apple 의 OpenBSD 파생판입니다. Ubuntu 24.04 LTS `netcat-openbsd` 는 패키지·매뉴얼 읽기 전용 조회만 수행했고, `netcat-traditional`·`ncat`·`ss`·`tcpdump` 는 미실행입니다.
[^diff-lp]: OpenBSD `nc(1)` `-l` — "Cannot be used together with any of the options -psxz." <https://man.openbsd.org/nc.1> / Debian `nc_openbsd(1)` `-l` — "The destination and port to listen on can be specified either as non-optional arguments, or with options -s and -p respectively." <https://manpages.debian.org/bookworm/netcat-openbsd/nc_openbsd.1.en.html> / Debian `nc.traditional(1)` SYNOPSIS — "nc -l -p port [-options] [hostname] [port]" <https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html>
[^diff-z]: Nmap Changelog `Nmap 7.25BETA2 [2016-09-01]` — "[Ncat] [GH#444] Added a -z option to Ncat. ... Port ranges are not supported since we recommend a certain other tool for port scanning." <https://nmap.org/changelog.html> 현행 `ncat(1)` — "-z Zero-I/O mode, report connection status only" <https://nmap.org/book/ncat-man.html>
[^diff-w]: OpenBSD `nc(1)` `-w` — "Connections which cannot be established or are idle timeout after timeout seconds. The -w flag has no effect on the -l option" <https://man.openbsd.org/nc.1> / macOS `man nc` — `-G conntimeout` "TCP connection timeout in seconds.", `-w timeout` "If a connection and stdin are idle for more than timeout seconds, then the connection is silently closed." / `nc.traditional(1)` — "-w secs timeout for connects and final net reads" <https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html> / `ncat(1)` — "-w, --wait <time> Connect timeout", "-i, --idle-timeout <time> Idle read/write timeout" <https://nmap.org/book/ncat-man.html>
[^diff-ce]: OpenBSD `nc(1)` — "-c Use TLS to connect or listen. ... -e name Only accept the TLS peer certificate if it contains the name." <https://man.openbsd.org/nc.1> / `nc.traditional(1)` — "-c string specify shell commands to exec after connect ... -e filename specify filename to exec after connect" <https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html> / macOS `nc -h` — `-c` "Send CRLF as line-ending" / Ubuntu 24.04 `netcat-openbsd` `nc -h` — `-C` "Send CRLF as line-ending"
[^diff-eof]: OpenBSD `nc(1)` `-N` — "shutdown(2) the network socket after EOF on the input." <https://man.openbsd.org/nc.1> / macOS `nc -h` — `-N num_probes` "Number of probes to send before generating a write timeout event" (`--apple-tcp-adp-wtimo`) / Debian `nc_openbsd(1)` `-q` — "after EOF on stdin, wait the specified number of seconds and then quit. If seconds is negative, wait forever (default). Specifying a non-negative seconds implies -N." <https://manpages.debian.org/bookworm/netcat-openbsd/nc_openbsd.1.en.html> / `nc.traditional(1)` `-q` — "after EOF on stdin, wait the specified number of seconds and then quit. If seconds is negative, wait forever." <https://manpages.debian.org/bookworm/netcat-traditional/nc.traditional.1.en.html> (`netcat` 1.10-47 `debian/patches/quit.patch` 는 `o_quit == 0` 에서 `shutdown`·`close`·`exit(0)` 즉시 종료, `o_quit > 0` 에서 `alarm` 대기) / `ncat(1)` — "--no-shutdown Continue half-duplex when receiving EOF on stdin", "-q <time> After EOF on stdin, wait <time> then quit.", "Options taking a time assume seconds. Append 'ms' for milliseconds, 's' for seconds, 'm' for minutes, or 'h' for hours (e.g. 500ms)." <https://nmap.org/book/ncat-man.html> (`nmap` `ncat/ncat_connect.c` 는 `!o.noshutdown` 기본 반닫힘 후 수신 유지) / Nmap Changelog — "when adding the -q option in Ncat 7.96" <https://nmap.org/changelog.html>
[^exit-code]: OpenBSD `nc(1)`·Debian `nc_openbsd(1)`·`nc.traditional(1)`·macOS `man nc` 모두 `EXIT STATUS` 절이 없습니다. FreeBSD `nc(1)` EXIT STATUS — "The nc utility exits 0 on success, and >0 if an error occurs." <https://man.freebsd.org/cgi/man.cgi?query=nc&sektion=1> / `ncat(1)` Exit Code — "0 means there was no error. 1 means there was a network error of some kind, for example 'Connection refused' or 'Connection reset'. 2 is reserved for all other errors, like an invalid option or a nonexistent file." <https://nmap.org/book/ncat-man.html>
[^z-meaning]: OpenBSD `nc(1)` `-z` — "Only scan for listening daemons, without sending any data to them. Cannot be used together with -l." <https://man.openbsd.org/nc.1>
[^udp-caveat]: OpenBSD `nc(1)` CAVEATS — "UDP port scans using the -uz combination of flags will always report success irrespective of the target machine's state. However, in conjunction with a traffic sniffer either on the target machine or an intermediary device, the -uz combination could be useful for communications diagnostics." <https://man.openbsd.org/nc.1>
