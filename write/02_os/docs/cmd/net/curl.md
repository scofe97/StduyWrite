---
title: "curl 참조 시트"
tags: [linux, cheatsheet, curl, http, https, tls, network, acl, cli, reference]
status: draft
source:
  - "curl(1) Official Manual (https://curl.se/docs/manpage.html)"
  - "libcurl-errors(3) Error Codes (https://curl.se/libcurl/c/libcurl-errors.html)"
  - "Everything curl — Exit codes (https://everything.curl.dev/cmdline/exitcode.html)"
  - "macOS 26.6.2 /usr/bin/curl (curl 8.7.1, man curl·man libcurl-errors 실측)"
allow:
  - 127.0.0.1 · 192.0.2.1  # 루프백 및 RFC 5737 TEST-NET-1 문서 예시 주소
  - "Authorization: Bearer %s · demo-token-123"  # 로컬 echo 시험용 자리표시·가짜 토큰
related:
  - ../README.md
  - ./nc.md
  - ./traceroute.md
  - ./tcpdump.md
  - ../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md
  - ../../../book/learning-modern-linux/07-03.%EC%A3%BC%EA%B3%A0%EB%B0%9B%EB%8A%94%20%EC%9D%BC%EC%9D%80%20%EA%B2%B0%EA%B5%AD%20%EB%AA%87%20%EA%B0%9C%EC%9D%98%20%EB%AA%85%EB%A0%B9%EC%9C%BC%EB%A1%9C%20%EC%A4%84%EC%96%B4%EB%93%A0%EB%8B%A4.md
  - ../../../book/paw_packet-analysis-wireshark/04-03.%EC%97%B4%EC%87%A0%EC%99%80%20%EC%8B%A4%ED%8C%A8.md
  - ../../../book/paw_packet-analysis-wireshark/05-02.%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD.md
updated: "2026-12-21"
---

# curl 참조 시트

---

> HTTP·HTTPS 연결 진단과 구간별 시간 계측, 종료 코드 판독에 쓰는 `curl` 핵심 옵션과 실패 코드 대조 기준을 정리합니다.

## 개요

> `curl` 은 URL 로 데이터를 주고받으며 DNS·TCP·TLS·HTTP 각 단계의 실패 원인과 지연 시간을 확인하는 CLI 도구입니다.

대부분의 리눅스 배포판은 `curl` 패키지로 외부 바이너리(`/usr/bin/curl`)를 제공합니다. macOS 는 Apple 이 빌드한 `/usr/bin/curl` 을 기본 포함합니다.

이 시트의 출력은 macOS 26.6.2 `/usr/bin/curl`(`8.7.1`, `LibreSSL/3.3.6`)에서 실측했습니다. 로컬 서버(`127.0.0.1`)와 문서용 대역(`192.0.2.1`)을 썼습니다. Linux 배포판은 curl 버전과 TLS 백엔드에 따라 오류 문구가 다를 수 있습니다. 판정은 종료 코드로 합니다.[^env]



## 핵심 문법

> 동작·타임아웃·출력 형식을 옵션으로 지정하고, 요청할 대상 URL 을 인자로 넘깁니다.

```bash
# 호출 형태 (man curl SYNOPSIS)
curl [options / URLs]

# 연결·TLS·HTTP 헤더 전체 추적 (연결 과정 상세 추적)
curl -v -o /dev/null http://127.0.0.1:18550/ok

# 본문을 버리고 상태 코드와 구간별 시간만 출력 (구간별 시간과 상태 코드 계측)
curl -sS -o /dev/null -w 'code=%{http_code} tcp=%{time_connect}s total=%{time_total}s\n' http://127.0.0.1:18550/ok

# 접속 제한 시간과 전체 제한 시간 지정 (연결·전체 시간 제한)
curl -sS --connect-timeout 2 -m 5 http://127.0.0.1:18550/ok

# HTTP 4xx·5xx 응답을 종료 코드 22 로 실패 처리 (HTTP 4xx·5xx 실패 처리)
curl -sS -f -o /dev/null http://127.0.0.1:18550/missing

# 특정 IP 로 고정 접속하며 TLS 인증서 검증 우회 (인증서 우회와 주소 고정)
curl -sS -k --resolve app.example:18553:127.0.0.1 https://app.example:18553/

# IPv4 또는 IPv6 경로만 강제 사용 (IPv4·IPv6 경로 분리)
curl -sS -4 --connect-timeout 2 http://127.0.0.1:18550/ok

# 자격증명 헤더를 표준 입력 설정으로 전달 (인증 헤더와 -K -)
printf 'header = "Authorization: Bearer %s"\n' "$TOKEN" \
  | curl -sS -K - http://127.0.0.1:18550/echo-auth

# ../ 경로를 정규화하지 않고 원문 그대로 전송 (경로 원문 전송과 본문 크기 측정)
curl -sS --path-as-is http://127.0.0.1:18550/a/../b
```

### 주요 -w 형식 지정자

> `-w` 옵션은 전송이 끝난 뒤 상태 코드와 단계별 누적 시간을 표준 출력에 찍습니다.

```bash
# 로컬 HTTP 서버(127.0.0.1:18550/ok) 실측값 기준 (시간 단위는 초, 시작 시점부터의 누적값)
# %{http_code}           200       마지막 HTTP(S) 응답 상태 코드 (응답 전 실패 시 000)
# %{time_namelookup}     0.000062  시작부터 DNS 이름 해석 완료까지 걸린 시간
# %{time_connect}        0.000246  시작부터 TCP 3-way handshake 완료까지 걸린 시간
# %{time_appconnect}     0.000000  시작부터 TLS/SSH 핸드셰이크 완료까지 시간 (평문 HTTP 는 0)
# %{time_starttransfer}  0.000832  시작부터 응답 첫 바이트(TTFB) 수신까지 걸린 시간
# %{time_total}          0.000886  전체 요청 완료까지 걸린 총 시간
# %{remote_ip}           127.0.0.1 실제로 연결한 원격 IP 주소
```

각 시간 변수는 구간 길이가 아니라 시작 시점부터의 누적 초입니다. 예를 들어 순수 TLS 협상 시간은 `time_appconnect - time_connect` 로 구합니다.[^writeout]



## 종료 코드

> `curl` 은 전송에 성공하면 `0` 을 돌려주며, 실패하면 어느 계층에서 끊겼는지에 따라 `libcurl` 오류 번호를 종료 코드로 반환합니다.[^exit-codes]

```bash
# 코드 | libcurl 이름 · 뜻                                   | 끊긴 층        | 다음에 볼 것
# 0    | CURLE_OK · 요청·전송 완료 (-f 없으면 4xx/5xx 포함)  | 정상(또는 앱)  | %{http_code} 로 2xx/4xx/5xx 확인
# 6    | CURLE_COULDNT_RESOLVE_HOST · 호스트 이름 해석 실패  | DNS            | dig·/etc/resolv.conf·검색 도메인
# 7    | CURLE_COULDNT_CONNECT · 호스트·프록시 연결 실패     | TCP(포트·RST)  | 수신 서버 ss -tlnp·임시 리스너·방화벽 REJECT
# 22   | CURLE_HTTP_RETURNED_ERROR · HTTP >= 400 (-f 사용)   | HTTP(앱)       | 상태 코드·서버 로그 (네트워크는 개방)
# 28   | CURLE_OPERATION_TIMEDOUT · 지정 제한 시간 초과      | TCP DROP·지연  | --connect-timeout vs -m 구분·traceroute -T·tcpdump
# 35   | CURLE_SSL_CONNECT_ERROR · SSL/TLS 핸드셰이크 실패   | TLS 협상       | 포트 TLS 여부·버전·암호 스위트 (openssl s_client)
# 47   | CURLE_TOO_MANY_REDIRECTS · 리다이렉트 한도 초과     | HTTP(라우팅)   | curl -v 로 Location 순환 확인
# 52   | CURLE_GOT_NOTHING · 서버가 아무 응답 없이 연결 종료 | HTTP(서버·LB)  | 앱 크래시·앞단 프록시·keepalive 타임아웃
# 56   | CURLE_RECV_ERROR · 네트워크 데이터 수신 중 실패     | TCP(수신 RST)  | 전송 중 연결 절단·프록시·방화벽 idle timeout
# 60   | CURLE_PEER_FAILED_VERIFICATION · 서버 인증서 실패   | TLS 검증       | 인증서 만료·SAN·중간 체인·로컬 CA 저장소
```

아래는 macOS 26.6.2 `/usr/bin/curl` 로 연결 전·수립 단계의 세 코드(`6`·`7`·`28`)를 재현한 결과입니다.

```bash
# 6: 존재하지 않는 도메인 — DNS 해석 실패
curl -sS --connect-timeout 2 http://no-such-host.invalid; echo $?
# curl: (6) Could not resolve host: no-such-host.invalid / 6

# 7: 닫힌 포트 — 0ms 만에 즉시 RST 반환 (경로는 통과)
curl -sS --connect-timeout 2 http://127.0.0.1:18559; echo $?
# curl: (7) Failed to connect to 127.0.0.1 port 18559 after 0 ms: Couldn't connect to server / 7

# 28: 무응답 대역 — 지정 시간(2초) 동안 SYN 응답 없음
curl -sS --connect-timeout 2 http://192.0.2.1:443; echo $?
# curl: (28) Failed to connect to 192.0.2.1 port 443 after 2009 ms: Timeout was reached / 28
```

코드 `6` 의 `dig` 구분과 계층 원리는 [주고받는 일은 결국 몇 개의 명령으로 줄어든다](../../../book/learning-modern-linux/07-03.%EC%A3%BC%EA%B3%A0%EB%B0%9B%EB%8A%94%20%EC%9D%BC%EC%9D%80%20%EA%B2%B0%EA%B5%AD%20%EB%AA%87%20%EA%B0%9C%EC%9D%98%20%EB%AA%85%EB%A0%B9%EC%9C%BC%EB%A1%9C%20%EC%A4%84%EC%96%B4%EB%93%A0%EB%8B%A4.md)에 이어집니다. DNS·HTTP 패킷은 [이름과 요청](../../../book/paw_packet-analysis-wireshark/05-02.%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD.md)에서, TLS 실패는 [열쇠와 실패](../../../book/paw_packet-analysis-wireshark/04-03.%EC%97%B4%EC%87%A0%EC%99%80%20%EC%8B%A4%ED%8C%A8.md)에서 다룹니다.



## 유스케이스

### 실습 준비

> 아래 블록을 실행하면 이 시트의 예제가 쓰는 로컬 HTTP·빈 응답·RST·자체 서명 HTTPS 시험 서버가 `127.0.0.1` 에 뜹니다(macOS 26.6.2 실측).

```bash
# 작업 폴더와 자체 서명 인증서 생성 (인증서 우회와 주소 고정)
mkdir -p /tmp/curl-lab
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout /tmp/curl-lab/key.pem -out /tmp/curl-lab/cert.pem \
  -days 1 -subj '/CN=app.example' 2>/dev/null

# 시험 서버 기동: 18550(HTTP), 18551(빈 응답), 18552(수신 중 RST), 18553(HTTPS)
# (연결 과정 상세 추적, 구간별 시간과 상태 코드 계측부터 여러 곳)
python3 - <<'PY' >/dev/null 2>&1 &
import http.server, socket, ssl, struct, threading, time

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        routes = {'/ok': (200, b'ok\n'), '/missing': (404, b'not found\n'), '/err': (503, b'unavailable\n')}
        if self.path == '/slow':
            time.sleep(2.5)
            code, body = 200, b'slow\n'
        elif self.path == '/loop':
            self.send_response(302); self.send_header('Location', '/loop'); self.end_headers(); return
        elif self.path == '/echo-auth':
            auth = self.headers.get('Authorization', '(none)')
            code, body = 200, f'auth={auth}\n'.encode()
        elif self.path == '/empty':
            code, body = 200, b''
        elif self.path in ('/a/../b', '/b'):
            code, body = 200, f'path={self.path}\n'.encode()
        else:
            code, body = routes.get(self.path, (200, b'tls-ok\n'))
        self.send_response(code); self.send_header('Content-Length', str(len(body))); self.end_headers()
        self.wfile.write(body)

def serve_close(port, rst=False):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('127.0.0.1', port)); s.listen(5)
    while True:
        c, _ = s.accept(); c.recv(1024)
        if rst: c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('ii', 1, 0))
        c.close()

h1 = http.server.ThreadingHTTPServer(('127.0.0.1', 18550), Handler)
h2 = http.server.ThreadingHTTPServer(('127.0.0.1', 18553), Handler)
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain('/tmp/curl-lab/cert.pem', '/tmp/curl-lab/key.pem')
h2.socket = ctx.wrap_socket(h2.socket, server_side=True)
for fn in (h1.serve_forever, h2.serve_forever, lambda: serve_close(18551), lambda: serve_close(18552, True)):
    threading.Thread(target=fn, daemon=True).start()
time.sleep(600)
PY
echo $! > /tmp/curl-lab/pid
```

### 연결 과정 상세 추적

> `-v` 를 붙이면 DNS 해석, TCP 연결, TLS 협상, 송수신 HTTP 헤더가 표준 오류에 순서대로 찍힙니다.

```bash
# 본문은 버리고 연결·헤더 흐름만 확인한다
#   -v            연결 진행 정보(*), 송신 헤더(>), 수신 헤더(<)를 표준 오류에 출력한다
#   -o /dev/null  응답 본문을 화면 대신 /dev/null 로 버린다
curl -v -o /dev/null http://127.0.0.1:18550/ok
```

```bash
# 결과 (진행률 막대 생략)
*   Trying 127.0.0.1:18550...
* Connected to 127.0.0.1 (127.0.0.1) port 18550
> GET /ok HTTP/1.1
> Host: 127.0.0.1:18550
> User-Agent: curl/8.7.1
> Accept: */*
>
* Request completely sent off
* HTTP 1.0, assume close after body
< HTTP/1.0 200 OK
< Server: BaseHTTP/0.6 Python/3.14.4
< Date: Mon, 14 Dec 2026 12:24:57 GMT
< Content-Length: 3
<
{ [3 bytes data]
* Closing connection
```

`* Connected to ...` 줄이 찍혔다면 TCP 3-way handshake 는 이미 통과한 상태입니다. 그 뒤에 멈추거나 끊기면 네트워크 ACL 이 아니라 TLS 나 애플리케이션 응답을 의심합니다.

### 구간별 시간과 상태 코드 계측

> 진행률 막대와 본문을 끄고 `-w` 로 상태 코드와 단계별 누적 시간을 한 줄로 뽑습니다.

```bash
# 상태 코드와 DNS·TCP·TLS·TTFB·전체 시간을 한 줄로 측정한다
#   -s            진행률 막대와 오류 메시지를 숨긴다
#   -S            -s 와 함께 써서 실패 시 오류 메시지만 다시 출력한다
#   -w FORMAT     전송 완료 뒤 지정한 형식 문자열을 표준 출력에 찍는다
curl \
  -sS \
  -o /dev/null \
  -w 'code=%{http_code} dns=%{time_namelookup}s tcp=%{time_connect}s tls=%{time_appconnect}s ttfb=%{time_starttransfer}s total=%{time_total}s\n' \
  http://127.0.0.1:18550/ok
# code=200 dns=0.000062s tcp=0.000246s tls=0.000000s ttfb=0.000832s total=0.000886s
```

`tcp - dns` 가 크면 네트워크 왕복이나 SYN 재전송, HTTPS 에서 `tls - tcp` 가 크면 TLS 협상 지연, `ttfb - tls`(평문 HTTP 는 `tls=0` 이므로 `ttfb - tcp`)가 크면 서버 처리 지연입니다.

### 연결·전체 시간 제한

> `--connect-timeout` 은 DNS 해석·TCP·TLS 연결 단계만 제한하고, `-m` 은 응답 수신을 포함한 전체 요청 시간을 제한합니다.

```bash
# 1) 연결 단계에서 막히면 --connect-timeout 으로 2초 만에 끊는다 (종료 코드 28)
#   --connect-timeout N  연결 수립 단계에 허용할 최대 시간(초, 소수 허용)
curl -sS --connect-timeout 2 http://192.0.2.1:443; echo $?
# curl: (28) Failed to connect to 192.0.2.1 port 443 after 2009 ms: Timeout was reached / 28

# 2) 연결은 성공했지만 서버 응답이 느리면 -m 으로 1초 만에 끊는다 (종료 코드 28)
#   -m N                 연결과 전송을 합한 전체 최대 시간(초, --max-time 과 동일)
curl -sS --connect-timeout 2 -m 1 http://127.0.0.1:18550/slow; echo $?
# curl: (28) Operation timed out after 1005 milliseconds with 0 bytes received / 28
```

둘 다 종료 코드 `28` 이지만 오류 문구가 다릅니다. `Failed to connect ...`, `Connection timed out after ...`, `Connection timeout after ...` 는 연결 단계에서 끊긴 것입니다. `Operation timed out ... with 0 bytes received` 는 대개 연결 뒤 응답 지연입니다. TCP 연결이 됐는지는 `-w '%{time_connect}'` 가 0 보다 큰지로 봅니다(TLS 협상 단계 지연은 `%{time_appconnect}` 가 0 으로 남습니다).

### HTTP 4xx·5xx 실패 처리

> 기본 `curl` 은 HTTP `404` 나 `503` 을 받아도 종료 코드 `0` 을 내므로, 스크립트에서 실패로 잡으려면 `-f` 를 붙입니다.

```bash
# -f 가 없으면 404 를 받아도 종료 코드는 0 이다
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18550/missing; echo $?
# 404 / 0

# -f 를 켜면 HTTP 400 이상 응답이 종료 코드 22 로 바뀐다
#   -f            HTTP 400 이상 오류 시 본문을 출력하지 않고 종료 코드 22 로 실패한다 (--fail)
curl -sS -f -o /dev/null http://127.0.0.1:18550/missing; echo $?
# curl: (22) The requested URL returned error: 404 / 22

curl -sS -f -o /dev/null http://127.0.0.1:18550/err; echo $?
# curl: (22) The requested URL returned error: 503 / 22
```

### 연결 이후 실패 코드 재현

> TCP 연결이 맺어진 뒤에도 TLS 불일치(`35`), 리다이렉트 순환(`47`), 빈 응답(`52`), 수신 중 리셋(`56`)이 각기 다른 코드로 갈립니다.

```bash
# 35: 평문 HTTP 포트에 https 로 접속 — TLS 핸드셰이크 실패
curl -sS --connect-timeout 2 https://127.0.0.1:18550/ok; echo $?
# curl: (35) LibreSSL/3.3.6: error:1404B42E:SSL routines:ST_CONNECT:tlsv1 alert protocol version / 35

# 47: -L 로 리다이렉트를 따라가다 --max-redirs 한도 초과
#   -L            3xx Location 헤더를 따라 재요청한다 (--location)
#   --max-redirs  최대 리다이렉트 허용 횟수를 제한한다
curl -sS -L --max-redirs 3 -o /dev/null http://127.0.0.1:18550/loop; echo $?
# curl: (47) Maximum (3) redirects followed / 47

# 52: 연결을 받고 아무 바이트도 보내지 않고 닫는 서버
curl -sS http://127.0.0.1:18551/; echo $?
# curl: (52) Empty reply from server / 52

# 56: 요청 수신 직후 서버가 TCP RST 로 연결을 강제 절단
curl -sS http://127.0.0.1:18552/; echo $?
# curl: (56) Recv failure: Connection reset by peer / 56
```

### 인증서 우회와 주소 고정

> DNS 를 건드리지 않고 특정 백엔드 IP 를 찌르면서 HTTPS SNI 와 `Host` 헤더를 유지하려면 `--resolve` 를 씁니다.

```bash
# DNS 변경 없이 app.example:18553 을 127.0.0.1 로 고정 접속한다 — 자체 서명 인증서라 60 실패
#   --resolve H:P:IP  지정한 호스트:포트를 DNS 조회 없이 해당 IP 로 해석한다
curl -sS --resolve app.example:18553:127.0.0.1 https://app.example:18553/; echo $?
# curl: (60) SSL certificate problem: self signed certificate / 60

# -k 로 인증서 검증을 건너뛰어 TCP·TLS 협상과 HTTP 응답까지만 확인한다
#   -k            TLS 서버 인증서 체인·이름 검증을 건너뛴다 (--insecure)
curl \
  -sS \
  -k \
  --resolve app.example:18553:127.0.0.1 \
  -o /dev/null \
  -w 'code=%{http_code} tcp=%{time_connect}s tls=%{time_appconnect}s\n' \
  https://app.example:18553/; echo $?
# code=200 tcp=0.000159s tls=0.004768s / 0
```

URL 에 IP 를 넣고 `Host` 헤더만 바꾸면 TLS SNI(Server Name Indication)가 빠져 인증서가 어긋납니다. `--resolve` 는 URL 에 도메인을 그대로 두므로 SNI 와 `Host` 헤더가 함께 맞습니다.[^resolve]

### IPv4·IPv6 경로 분리

> 듀얼 스택 환경에서 한쪽 IP 계열만 막혔을 때 `-4` 와 `-6` 으로 어느 주소 계열이 실패하는지 가릅니다.

```bash
# IPv4 경로로만 접속을 강제한다
#   -4            이름 해석과 연결에 IPv4 만 사용한다 (--ipv4)
curl -sS -4 --resolve app.example:18550:127.0.0.1 -o /dev/null -w '%{http_code} %{remote_ip}\n' http://app.example:18550/ok
# 200 127.0.0.1

# IPv4 전용 서버(127.0.0.1:18553)에 IPv6 만 강제하면 ::1 에 리스너가 없어 7 로 실패한다
#   -6            이름 해석과 연결에 IPv6 만 사용한다 (--ipv6)
curl -sS -6 --connect-timeout 2 http://localhost:18553/; echo $?
# curl: (7) Failed to connect to localhost port 18553 after 0 ms: Couldn't connect to server / 7
```

### 인증 헤더와 -K -

> 인증 토큰과 비밀번호는 명령줄 인자 대신 권한을 제한한 파일이나 표준 입력 설정(`-K -`)으로 넘깁니다.

```bash
# 권한을 본인 읽기·쓰기(600)로 제한한 설정 파일에 헤더를 적고 -K 로 읽는다
#   -K FILE       지정한 파일에서 curl 인자 설정을 읽는다 (--config)
cat <<'EOF' > /tmp/curl-auth.cfg
header = "Authorization: Bearer demo-token-123"
EOF
chmod 600 /tmp/curl-auth.cfg
curl -sS -K /tmp/curl-auth.cfg http://127.0.0.1:18550/echo-auth
# auth=Bearer demo-token-123

# 파일조차 남기지 않으려면 -K - 로 표준 입력에서 설정 줄을 읽는다
TOKEN='demo-token-123'
printf 'header = "Authorization: Bearer %s"\n' "$TOKEN" \
  | curl -sS -K - http://127.0.0.1:18550/echo-auth
# auth=Bearer demo-token-123

# Basic 인증도 같은 방식으로 user 설정 줄을 넘기고 종료 시 변수를 지운다
API_USER='demo-user'
API_PASS='demo-pass'
printf 'user = "%s:%s"\n' "$API_USER" "$API_PASS" \
  | curl -sS -K - http://127.0.0.1:18550/echo-auth
unset TOKEN API_USER API_PASS
# auth=Basic ZGVtby11c2VyOmRlbW8tcGFzcw==
```

대화형 셸에서 비밀번호를 받을 때는 `read -rs` 로 화면 출력과 이력 노출을 줄입니다. OS 기본 `$USER` 변수를 덮어쓰지 않게 `API_USER` 같은 별도 이름을 씁니다. 설정 값 안에 `"` 나 `\` 가 들어 있으면 아래처럼 먼저 이스케이프해야 값이 잘리지 않습니다.[^config-opt]

```bash
# \ 와 " 를 이스케이프하지 않으면 \b 는 b 로 바뀌고 " 뒤의 c 가 잘린다
API_USER='demo-user'
API_PASS='a\b"c'
printf 'user = "%s:%s"\n' "$API_USER" "$API_PASS" \
  | curl -sS -K - http://127.0.0.1:18550/echo-auth
# auth=Basic ZGVtby11c2VyOmFi  (원문: demo-user:ab)

# \ 와 " 를 각각 \\ 와 \" 로 이스케이프해 원문을 보존한다
ESC_PASS=$(printf '%s' "$API_PASS" | sed 's/\\/\\\\/g; s/"/\\"/g')
printf 'user = "%s:%s"\n' "$API_USER" "$ESC_PASS" \
  | curl -sS -K - http://127.0.0.1:18550/echo-auth
unset API_USER API_PASS ESC_PASS
# auth=Basic ZGVtby11c2VyOmFcYiJj  (원문: demo-user:a\b"c)
```

### 경로 원문 전송과 본문 크기 측정

> `--path-as-is` 는 URL 경로의 `/../` 정규화를 막고, `-D`·`-o` 분리와 `wc -c` 조합은 빈 응답 본문을 정확히 셉니다.

```bash
# 기본 동작: curl 이 /a/../b 를 /b 로 정규화해 전송한다
curl -sS http://127.0.0.1:18550/a/../b
# path=/b

# --path-as-is 를 붙이면 /../ 를 정리하지 않고 원문 경로를 서버에 보낸다
#   --path-as-is  URL 경로의 /../ 와 /./ 구간을 정규화하지 않고 그대로 보낸다
curl -sS --path-as-is http://127.0.0.1:18550/a/../b
# path=/a/../b

# 응답 헤더와 본문을 별도 파일로 분리해 빈 응답(/empty) 본문 크기를 측정한다
#   -D FILE       수신한 응답 헤더를 지정 파일에 저장한다 (--dump-header)
#   -o FILE       응답 본문을 지정 파일에 저장한다 (--output)
curl \
  -sS \
  -D /tmp/hdr.txt \
  -o /tmp/body.txt \
  http://127.0.0.1:18550/empty
grep -iE '^HTTP/|^content-length:' /tmp/hdr.txt
wc -c < /tmp/body.txt
```

```bash
# 결과
HTTP/1.0 200 OK
Content-Length: 0
       0
```

`-i` 로 헤더와 본문을 섞어 파이프로 자르면 빈 줄(`\r\n`) 때문에 `2` 바이트 오차가 생깁니다. 빈 응답인지 판정할 때는 `-D`·`-o` 로 나눈 뒤 `wc -c` 로 잽니다.[^path-as-is][^dump-header]

### 실습 정리

```bash
# 시험 서버 프로세스를 멈추고 임시 폴더와 예제 파일을 지운다
kill $(cat /tmp/curl-lab/pid) 2>/dev/null
rm -rf /tmp/curl-lab /tmp/curl-auth.cfg /tmp/hdr.txt /tmp/body.txt
```



## 주의사항과 동작 원리

### -f 없이 4xx·5xx 는 종료 코드 0

> 헬스 체크나 CI 스크립트에 `-f` 를 빼면 서버가 `500`·`503` 을 돌려줘도 `curl` 이 성공(`0`)으로 끝납니다.

```bash
# -f 없이 503 을 받으면 종료 코드 0 이 나와 장애를 놓친다
curl -sS -o /dev/null http://127.0.0.1:18550/err; echo $?    # 0

# -f 를 붙이면 400 이상 응답을 종료 코드 22 로 걸러낸다
curl -sS -f -o /dev/null http://127.0.0.1:18550/err; echo $?
# curl: (22) The requested URL returned error: 503 / 22
```

`curl` 은 HTTP 상태 코드와 무관하게 서버와 응답을 주고받았다면 전송 성공(`0`)으로 봅니다. `curl(1)` 매뉴얼은 종료 코드 `22` 가 `-f`/`--fail` 을 지정했을 때만 반환된다고 못 박습니다.[^fail-opt] 오류 본문까지 함께 남기면서 종료 코드 `22` 를 받으려면 `--fail-with-body` 를 씁니다.

### 응답이 왔으면 네트워크는 열림

> HTTP `401`·`403`·`404`·`502`·`503` 응답이 돌아왔거나 종료 코드 `22`·`35`·`52`·`56`·`60` 이 떴다면, 프록시·L7 방화벽 차단이나 중간 장비 `RST` 예외를 빼면 방화벽 ACL 은 이미 열린 상태입니다.

```bash
# 404 가 돌아왔다는 사실 자체가 DNS → 라우팅 → TCP 3-way handshake 통과를 뜻한다
curl -sS -o /dev/null -w 'code=%{http_code} tcp=%{time_connect}s\n' http://127.0.0.1:18550/missing
# code=404 tcp=0.000246s
```

HTTP 상태 코드나 TLS 오류는 TCP 연결이 수립되고 패킷이 양방향으로 오간 뒤에야 만들어집니다. 다만 중간 프록시나 L7 방화벽이 `403`·`502` 를 대신 돌려주거나, 중간 보안 장비가 `RST` 를 끼워 넣어 `35`·`56` 이 나는 예외가 있습니다. 이 예외가 아니라면 방화벽 ACL 개방을 다시 요청하지 말고, TLS 인증서·프록시·애플리케이션 로그를 조사합니다. TCP 차단(`DROP`·`REJECT`)과 닫힌 포트(`7`) 판정은 [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md)과 [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)에서 이어서 봅니다.

### -k 는 진단에 한정해 사용

> `-k` 를 운영 스크립트에 고정하면 인증서 위조와 만료를 전혀 감지하지 못합니다.

```bash
# 자체 서명 인증서 오류(60)를 일시적으로 우회해 상위 HTTP 응답만 확인할 때만 쓴다
curl -sS -k --resolve app.example:18553:127.0.0.1 -o /dev/null -w '%{http_code}\n' https://app.example:18553/
# 200
```

`-k`(`--insecure`)는 TLS 인증서 검증 단계를 통째로 생략합니다.[^insecure-opt] 사설 CA 환경에서는 `-k` 대신 `--cacert <CA파일>` 로 신뢰할 인증서를 명시하거나 시스템 CA 저장소에 등록합니다.

### -H·-u 의 ps 와 history 노출

> `-H`·`-u` 로 넘긴 자격증명은 셸 이력과 프로세스 인자 조회에 노출될 수 있으므로 `-K -` 를 쓰고 `-v` 공유를 피합니다.

```bash
# macOS 26.6.2 실측: /slow 요청이 진행 중일 때 ps -ww -o args= 로 프로세스 인자를 조회한다
# 1) -H 는 토큰 원문이 그대로 남는다
curl -sS -H "Authorization: Bearer demo-token-123" http://127.0.0.1:18550/slow >/dev/null &
CPID=$!; sleep 0.3; ps -ww -o args= -p "$CPID"; wait "$CPID"

# 2) -u 는 curl 이 인자를 공백으로 덮어쓰지만 기동 직후 찰나에 보일 수 있다
curl -sS -u "demo-user:demo-pass" http://127.0.0.1:18550/slow >/dev/null &
CPID=$!; sleep 0.3; ps -ww -o args= -p "$CPID"; wait "$CPID"

# 3) -K - 는 자격증명이 프로세스 인자에 아예 오르지 않는다
printf 'header = "Authorization: Bearer %s"\n' "demo-token-123" \
  | curl -sS -K - http://127.0.0.1:18550/slow >/dev/null &
CPID=$!; sleep 0.3; ps -ww -o args= -p "$CPID"; wait "$CPID"
```

```bash
# 결과 (실측 순서대로)
/usr/bin/curl -sS -H Authorization: Bearer demo-token-123 http://127.0.0.1:18550/slow
/usr/bin/curl -sS -u                     http://127.0.0.1:18550/slow
/usr/bin/curl -sS -K - http://127.0.0.1:18550/slow
```

명령줄 `argv` 는 Linux 의 `/proc/<pid>/cmdline` 이나 `ps` 와 셸 이력 파일에 남습니다. `-u` 는 지원 환경에서 인자를 가려 주지만 기동 직후 찰나에 보일 수 있습니다. 그래서 `curl(1)` 도 파일이나 표준 입력 사용을 권합니다.[^user-ps]

```bash
# -K - 로 인자 노출을 막아도 -v 를 함께 켜면 Authorization 헤더가 stderr 에 그대로 찍힌다
TOKEN='demo-token-123'
printf 'header = "Authorization: Bearer %s"\n' "$TOKEN" \
  | curl -sS -v -K - -o /dev/null http://127.0.0.1:18550/echo-auth 2>&1 \
  | grep -iE '^(> GET|> Authorization|< HTTP/)'
unset TOKEN
```

```bash
# 결과
> GET /echo-auth HTTP/1.1
> Authorization: Bearer demo-token-123
< HTTP/1.0 200 OK
```

`-v` 출력에는 인증 헤더와 자격증명이 평문으로 섞이므로, 디버깅 로그나 터미널 화면을 공유할 때는 민감한 줄을 먼저 가립니다.[^verbose-secret]



## 관련 문서

> 포트 연결·경로 추적·패킷 캡처 시트와 프로토콜 원리 노트입니다.

- [nc 참조 시트](./nc.md) — HTTP 없이 TCP 포트 열림 확인과 임시 리스너 열기
- [traceroute 참조 시트](./traceroute.md) — `curl` `28` 타임아웃 시 막히는 홉 경계 추적
- [tcpdump 참조 시트](./tcpdump.md) — `7`·`28`·`56` 원인을 양단 패킷(`SYN`·`RST`)으로 확정
- [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md) — 빈 서버에서 `nc`·`curl`·`traceroute`·`tcpdump` 를 묶은 ACL 진단 절차
- [실습 — 이름과 요청을 직접 잡기](../../../book/paw_packet-analysis-wireshark/05-04.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%9D%B4%EB%A6%84%EA%B3%BC%20%EC%9A%94%EC%B2%AD%EC%9D%84%20%EC%A7%81%EC%A0%91%20%EC%9E%A1%EA%B8%B0.md) — `curl` 코드 `6`·`7` 을 Wireshark 패킷으로 대조하는 실습
- [리눅스 명령어 시트](../README.md) — 다른 리눅스 명령어 시트 목록



## 참고 자료

> macOS 26.6.2 실측과 `curl(1)`·`libcurl-errors(3)` 공식 매뉴얼을 기준으로 작성했습니다.

- 검증 환경: macOS 26.6.2 (Darwin 25.6.0), `/usr/bin/curl` (`curl 8.7.1`, `libcurl/8.7.1`, `LibreSSL/3.3.6`) — 2026-12-14 실측
- 추가 실측(2026-12-21): 동일 환경에서 `-K -`·`--path-as-is`·`-D`/`-o`·`ps` 노출 확인
- [curl(1) Official Manual](https://curl.se/docs/manpage.html)
- [libcurl-errors(3) — error codes in libcurl](https://curl.se/libcurl/c/libcurl-errors.html)
- [Everything curl — Exit codes](https://everything.curl.dev/cmdline/exitcode.html)

[^env]: macOS 26.6.2 `/usr/bin/curl --version` 실측(`curl 8.7.1 (x86_64-apple-darwin25.0) libcurl/8.7.1 (SecureTransport) LibreSSL/3.3.6`). Linux 배포판은 curl 버전과 TLS 백엔드(OpenSSL·GnuTLS 등)에 따라 오류 문구가 다를 수 있으며, 판정은 종료 코드로 합니다.
[^writeout]: `curl(1)` `-w, --write-out` — "`time_namelookup`: The time, in seconds, it took from the start until the name resolving was completed." / "`time_connect`: ... until the TCP connect to the remote host (or proxy) was completed." / "`time_appconnect`: ... until the SSL/SSH/etc connect/handshake to the remote host was completed." / "`time_starttransfer`: ... until the first byte is received." <https://curl.se/docs/manpage.html>
[^exit-codes]: `libcurl-errors(3)` — `CURLE_OK (0)`, `CURLE_COULDNT_RESOLVE_HOST (6)`, `CURLE_COULDNT_CONNECT (7)`, `CURLE_HTTP_RETURNED_ERROR (22)`, `CURLE_OPERATION_TIMEDOUT (28)`, `CURLE_SSL_CONNECT_ERROR (35)`, `CURLE_TOO_MANY_REDIRECTS (47)`, `CURLE_GOT_NOTHING (52)`, `CURLE_RECV_ERROR (56)`, `CURLE_PEER_FAILED_VERIFICATION (60)`. <https://curl.se/libcurl/c/libcurl-errors.html>
[^resolve]: `curl(1)` `--resolve <[+]host:port:addr[,addr]...>` — "Provide a custom address for a specific host and port pair. Using this, you can make the curl requests(s) use a specified address and prevent the otherwise normally resolved address to be used." <https://curl.se/docs/manpage.html>
[^fail-opt]: `curl(1)` EXIT CODES `22` — "HTTP page not retrieved. The requested URL was not found or returned another error with the HTTP error code being 400 or above. This return code only appears if -f, --fail is used." <https://curl.se/docs/manpage.html>
[^insecure-opt]: `curl(1)` `-k, --insecure` — "By default, every secure connection curl makes is verified to be secure before the transfer takes place. This option makes curl skip the verification step and proceed without checking." <https://curl.se/docs/manpage.html>
[^config-opt]: `curl(1)` `-K, --config <file>` — "Specify the filename to -K, --config as '-' to make curl read the file from stdin." / "Within double quotes the following escape sequences are available: `\\`, `\"`, `\t`, `\n`, `\r` and `\v`. A backslash preceding any other letter is ignored." <https://curl.se/docs/manpage.html>
[^path-as-is]: `curl(1)` `--path-as-is` — "Tell curl to not handle sequences of /../ or /./ in the given URL path. Normally curl squashes or merges them according to standards but with this option set you tell it not to do that." <https://curl.se/docs/manpage.html>
[^dump-header]: `curl(1)` `-D, --dump-header <filename>` — "(HTTP FTP) Write the received protocol headers to the specified file. If no headers are received, the use of this option creates an empty file." <https://curl.se/docs/manpage.html>
[^user-ps]: `curl(1)` `-u, --user <user:password>` — "On systems where it works, curl hides the given option argument from process listings. This is not enough to protect credentials from possibly getting seen by other users on the same system as they still are visible for a moment before cleared. Such sensitive data should be retrieved from a file instead or similar and never used in clear text in a command line." <https://curl.se/docs/manpage.html>
[^verbose-secret]: `curl(1)` `-v, --verbose` — "Note that verbose output of curl activities and network traffic might contain sensitive data, including user names, credentials or secret data content. Be aware and be careful when sharing trace logs with others." <https://curl.se/docs/manpage.html>
