---
title: dig 참조 시트
tags: [linux, cheatsheet, network, dns, bind, cli, reference]
status: draft
source:
  - "Debian Bookworm dig(1) — bind9-dnsutils 1:9.18.33-1~deb12u2 (https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html)"
  - "Debian 12.15 bind9-dnsutils 1:9.18.49-1~deb12u3 · bind9 1:9.18.49-1~deb12u3 (OrbStack Docker 실측)"
  - "macOS 26.6.2 /usr/bin/dig — DiG 9.10.6 (man 1 dig macOS NOTICE 확인)"
  - "RFC 1035 Domain Names - Implementation and Specification (https://www.rfc-editor.org/rfc/rfc1035)"
  - "RFC 2606 Reserved Top Level DNS Names (https://www.rfc-editor.org/rfc/rfc2606)"
  - "RFC 6761 Special-Use Domain Names (https://www.rfc-editor.org/rfc/rfc6761)"
allow:
  - 127.0.0.1 · ::1 · 192.0.2.1 · 192.0.2.10 · 192.0.2.20 · 192.0.2.30 · 192.0.2.40 · 192.0.2.50 · 192.0.2.99 · 2001:db8::10  # 루프백 및 RFC 5737·RFC 3849 문서용 예시 주소
  - example.test · broken.test · secret.test · hostsonly.test · example.com  # RFC 2606·RFC 6761 예약 및 공개 표준 예시 도메인
related:
  - ../README.md
  - ./nc.md
  - ./curl.md
  - ../../network/02-01.bind9%C2%B7Split%20DNS.md
  - ../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md
updated: 2026-12-25
---

# dig 참조 시트

---

> DNS 네임서버에 직접 질의해 응답 코드, 헤더 플래그, 위임 경로, DNSSEC 서명, 캐시 잔여 TTL 을 진단하는 `dig` 사용법과 함정을 정리합니다.

## 개요

> 권한 네임서버와 재귀 리졸버에 원하는 질의를 보내 DNS 패킷의 각 섹션과 상태 코드를 그대로 확인하는 CLI 도구입니다.

Debian·Ubuntu 계열은 `bind9-dnsutils` 패키지로 `/usr/bin/dig` 를 제공합니다. 이 시트는 Debian 12.15 컨테이너에서 실측했습니다. 서버는 로컬 `bind9` 이중 구성입니다.[^env]

예제 도메인(`example.test`, `broken.test`, `secret.test`)은 로컬 예약 이름입니다. IP(`192.0.2.x`, `2001:db8::10`)도 문서용 예약 주소입니다. 외부로 나가는 조회는 `+trace` 의 `example.com` 과, 재귀 서버가 루트에 묻는 `hostsonly.test` 입니다. 폐쇄망에서는 두 결과가 다를 수 있습니다.

macOS 26.6.2 는 `DiG 9.10.6`(`/usr/bin/dig`)을 기본 포함합니다. macOS `man dig` 는 `RETURN CODES` 절이 없습니다. 또한 macOS `dig` 는 `/etc/resolver/*` 를 거치지 않습니다.[^macos-notice]



## 핵심 문법

> `@서버` 로 질의 대상을 고르고, 도메인·레코드 타입과 `-` 또는 `+` 옵션으로 전송 방식과 출력 섹션을 정합니다.

```bash
# 버전 확인
dig -v    # DiG 9.18.49-1~deb12u3-Debian

# 호출 형태 (Debian 12.15 dig -h 출력)
dig [@global-server] [domain] [q-type] [q-class] {q-opt}
    {global-d-opt} host [@local-server] {local-d-opt}
    [ host [@local-server] {local-d-opt} [...]]

# 권한 네임서버와 재귀 리졸버 분리 질의 (권한·재귀 서버 분리 질의)
dig @127.0.0.1 -p 5353 www.example.test A

# IP 주소로 PTR 역방향 질의 (레코드 타입과 역방향 조회)
dig @127.0.0.1 -p 5353 -x 192.0.2.10

# 답 섹션만 출력 (출력 섹션 제어)
dig @127.0.0.1 +short www.example.test A

# 루트부터 권한 서버까지 위임 추적 (루트 위임 경로 추적)
dig @127.0.0.1 +trace example.com A

# TCP 강제 조회 (UDP 절단과 TCP 전환)
dig @127.0.0.1 -p 5353 +tcp big.example.test TXT

# DNSSEC 서명과 검증 우회 조회 (DNSSEC 검증과 CD 플래그)
dig @127.0.0.1 +dnssec www.example.test A
dig @127.0.0.1 +cd www.broken.test A

# 재귀 없이 캐시 적중만 확인 (비재귀 캐시 확인)
dig @127.0.0.1 +norecurse mail.example.test A

# 파일에 적은 여러 도메인 일괄 질의 (파일 기반 일괄 조회)
dig @127.0.0.1 -p 5353 -f /tmp/dig-lab/queries.txt
```

인자 없이 실행하면 `/etc/resolv.conf` 서버에 루트(`.`) `NS` 를 조회합니다.[^dig-resolv]

### 기본 출력 섹션과 플래그

> 기본 `dig` 응답은 헤더의 `status` 와 `flags`, EDNS 정보, 네 개의 섹션, 통계 줄로 구성됩니다.

```bash
# HEADER 와 주요 status 값
# NOERROR    질의가 정상 처리됨 (ANSWER: 0 이면 이름은 있으나 해당 타입이 없는 NODATA)
# NXDOMAIN   질의한 도메인 이름이 존재하지 않음
# SERVFAIL   서버 내부 오류, 상위 응답 실패, 또는 DNSSEC 검증 실패
# REFUSED    allow-query 등 서버 정책으로 질의가 거부됨

# flags 비트 (켜져 있을 때만 줄에 표시됨)
# qr         응답(Query Response) 패킷임을 표시
# aa         권한 서버(Authoritative Answer)의 직접 응답
# tc         UDP 응답 크기 한도를 넘어 잘림(Truncated) 표시
# rd         클라이언트가 재귀 질의(Recursion Desired)를 요청함
# ra         서버가 재귀 질의(Recursion Available)를 지원함
# ad         DNSSEC 검증 통과(Authenticated Data) 표시
# cd         서버의 DNSSEC 검증 생략(Checking Disabled) 요청

# OPT PSEUDOSECTION 및 본문 섹션과 통계 줄
# EDNS       flags: do 는 DNSSEC 요청(DO 비트), udp: 1232 는 최대 UDP 수신 크기
# EDE        확장 DNS 오류 코드 (예: EDE: 18 (Prohibited))
# QUESTION   실제로 보낸 도메인·클래스·레코드 타입
# ANSWER     질의에 대한 최종 응답 레코드와 잔여 TTL(초)
# AUTHORITY  위임 네임서버(NS) 또는 부정 캐시용 SOA 레코드
# ADDITIONAL 네임서버·메일서버 IP(글루)나 EDNS OPT 의사 레코드
# Query time 서버 응답 대기 시간(msec), SERVER 는 응답 IP#포트와 (UDP)|(TCP)
```



## 종료 코드

> `dig` 의 종료 코드 `0` 은 DNS 응답 패킷을 받았다는 뜻일 뿐이며, `NXDOMAIN`·`REFUSED`·`SERVFAIL` 도 `0` 을 돌려줍니다.[^exit-codes]

```bash
# 코드  man dig(1) 뜻                                    실측 재현 여부
# 0     DNS 응답 수신 (NXDOMAIN 등 오류 상태 포함)        재현 (NOERROR·NXDOMAIN·REFUSED·SERVFAIL)
# 1     사용법·옵션 오류                                  재현 (--badoption)
# 8     지정한 배치 파일(-f)을 열지 못함                  재현 (없는 파일 경로)
# 9     서버에서 응답이 없음 (연결 거부·타임아웃)         재현 (닫힌 포트·무응답 대역)
# 10    내부 오류 (Internal error)                        미실행 (공식 매뉴얼 대조)
```

아래는 Debian 12.15 `DiG 9.18.49-1~deb12u3-Debian` 에서 코드 `0`·`1`·`8`·`9` 를 재현한 결과입니다. 코드 `0` 예제는 로컬 권한 서버가 필요하므로 아래 명령은 「실습 준비」를 마친 뒤 실행합니다.

```bash
# 0: 존재하지 않는 이름(NXDOMAIN)도 응답 패킷을 받았으므로 종료 코드는 0 이다
dig @127.0.0.1 -p 5353 +short missing.example.test A; echo $?    # 0

# 1: 알 수 없는 옵션은 사용법 오류로 끝난다
dig --badoption 2>&1 | head -n 1; echo "${PIPESTATUS[0]}"
# Invalid option: --badoption / 1

# 8: 존재하지 않는 배치 파일(-f)
dig -f /tmp/dig-lab/no-such-file.txt 2>&1 | tail -n 1; echo "${PIPESTATUS[0]}"
# dig: couldn't open specified batch file / 8

# 9: 닫힌 UDP 포트(즉시 connection refused)와 무응답 대역(타임아웃)
dig @127.0.0.1 \
  -p 5399 \
  +time=1 \
  +tries=1 \
  www.example.test A 2>&1 | grep -E 'communications|no servers'; echo "${PIPESTATUS[0]}"
# ;; communications error to 127.0.0.1#5399: connection refused / ;; no servers could be reached (종료 코드 9)

dig @192.0.2.1 \
  +time=1 \
  +tries=1 \
  www.example.test A 2>&1 | grep -E 'communications|no servers'; echo "${PIPESTATUS[0]}"
# ;; communications error to 192.0.2.1#53: timed out / ;; no servers could be reached (종료 코드 9)
```

코드 `10` 은 정상 CLI 인자로 재현하기 어려워 `dig(1)` 매뉴얼 항목만 적었습니다.



## 유스케이스

### 실습 준비

> 아래 블록을 Debian 12 컨테이너(`bind9-dnsutils`, `bind9` 설치)에서 실행하면 권한 서버(`127.0.0.1:5353`, `::1:5353`)와 재귀 서버(`127.0.0.1:53`, `::1:53`)가 뜹니다.

```bash
# 작업 폴더와 존 파일 생성 (권한·재귀 서버 분리 질의, 레코드 타입과 역방향 조회부터 여러 곳)
mkdir -p /tmp/dig-lab/auth /tmp/dig-lab/rec
cat <<'EOF' > /tmp/dig-lab/auth/db.example.test
$TTL 300
@           IN  SOA  ns1.example.test. admin.example.test. ( 2026122501 3600 900 604800 300 )
@           IN  NS   ns1.example.test.
ns1         IN  A    127.0.0.1
ns1         IN  AAAA ::1
www         IN  A    192.0.2.10
www         IN  AAAA 2001:db8::10
alias       IN  CNAME www.example.test.
@           IN  MX   10 mail.example.test.
mail        IN  A    192.0.2.20
@           IN  TXT  "v=spf1 mx -all"
_http._tcp  IN  SRV  10 5 80 www.example.test.
leaf.ent    IN  A    192.0.2.30
big         IN  TXT  "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
big         IN  TXT  "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc" "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd"
big         IN  TXT  "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee" "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
big         IN  TXT  "gggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg" "hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh"
EOF

# DNSSEC 서명용 키 생성 및 존 서명 (example.test 정상, broken.test 불일치 신뢰 앵커용)
pushd /tmp/dig-lab/auth >/dev/null
dnssec-keygen -q -a ECDSAP256SHA256 -n ZONE example.test
dnssec-keygen -q -f KSK -a ECDSAP256SHA256 -n ZONE example.test
dnssec-signzone -Q -o example.test -S -K . -f db.example.test.signed db.example.test >/dev/null
EX_KSK=$(grep -h " 257 " Kexample.test.*.key | awk '{k=""; for(i=7;i<=NF;i++) k=k $i; print k}')
cat <<'EOF' > /tmp/dig-lab/auth/db.broken.test
$TTL 300
@    IN  SOA  ns1.broken.test. admin.broken.test. ( 2026122501 3600 900 604800 300 )
@    IN  NS   ns1.broken.test.
ns1  IN  A    127.0.0.1
www  IN  A    192.0.2.40
EOF
dnssec-keygen -q -a ECDSAP256SHA256 -n ZONE broken.test
dnssec-keygen -q -f KSK -a ECDSAP256SHA256 -n ZONE broken.test
dnssec-signzone -Q -o broken.test -S -K . -f db.broken.test.signed db.broken.test >/dev/null
FAKE_KEY=$(dnssec-keygen -q -f KSK -a ECDSAP256SHA256 -n ZONE broken.test.fake | xargs -I{} awk '!/^;/{k=""; for(i=7;i<=NF;i++) k=k $i; print k}' {}.key)
popd >/dev/null

# allow-query 거부용 존과 RFC 5737 역방향 존 생성
printf '%s\n' '$TTL 300' \
  '@ IN SOA ns1.secret.test. admin.secret.test. ( 2026122501 3600 900 604800 300 )' \
  '@ IN NS ns1.secret.test.' 'ns1 IN A 127.0.0.1' 'www IN A 192.0.2.50' \
  > /tmp/dig-lab/auth/db.secret.test
printf '%s\n' '$TTL 300' \
  '@ IN SOA ns1.example.test. admin.example.test. ( 2026122501 3600 900 604800 300 )' \
  '@ IN NS ns1.example.test.' '10 IN PTR www.example.test.' \
  > /tmp/dig-lab/auth/db.2.0.192.in-addr.arpa

# 권한 서버(5353)와 재귀 서버(53) 설정 작성 및 기동
cat <<'EOF' > /tmp/dig-lab/auth/named.conf
options {
    directory "/tmp/dig-lab/auth"; pid-file none; session-keyfile none;
    listen-on port 5353 { 127.0.0.1; }; listen-on-v6 port 5353 { ::1; };
    recursion no; dnssec-validation no; allow-query { any; };
};
zone "example.test" { type primary; file "db.example.test.signed"; };
zone "broken.test" { type primary; file "db.broken.test.signed"; };
zone "secret.test" { type primary; file "db.secret.test"; allow-query { none; }; };
zone "2.0.192.in-addr.arpa" { type primary; file "db.2.0.192.in-addr.arpa"; };
EOF
cat <<EOF > /tmp/dig-lab/rec/named.conf
options {
    directory "/tmp/dig-lab/rec"; pid-file none; session-keyfile none;
    listen-on port 53 { 127.0.0.1; }; listen-on-v6 port 53 { ::1; };
    recursion yes; allow-query { localhost; }; allow-recursion { localhost; };
    dnssec-validation auto; minimal-responses no;
};
trust-anchors {
    "example.test." static-key 257 3 13 "${EX_KSK}";
    "broken.test." static-key 257 3 13 "${FAKE_KEY}";
};
zone "example.test" { type forward; forward only; forwarders port 5353 { 127.0.0.1; }; };
zone "broken.test" { type forward; forward only; forwarders port 5353 { 127.0.0.1; }; };
zone "2.0.192.in-addr.arpa" { type forward; forward only; forwarders port 5353 { 127.0.0.1; }; };
EOF

named-checkconf /tmp/dig-lab/auth/named.conf
named-checkconf /tmp/dig-lab/rec/named.conf
named -g -c /tmp/dig-lab/auth/named.conf >/tmp/dig-lab/auth.log 2>&1 &
echo $! > /tmp/dig-lab/auth.pid
named -g -c /tmp/dig-lab/rec/named.conf >/tmp/dig-lab/rec.log 2>&1 &
echo $! > /tmp/dig-lab/rec.pid
sleep 1

# /etc/hosts 우회 확인용 항목과 로컬 리졸버 지정
echo "nameserver 127.0.0.1" > /etc/resolv.conf
grep -q "hostsonly.test" /etc/hosts || echo "192.0.2.99 hostsonly.test" >> /etc/hosts
```

호스트의 `/etc/resolv.conf` 와 `/etc/hosts` 는 덮어쓰지 말고 일회성 컨테이너에서만 실행합니다.

### 권한·재귀 서버 분리 질의

> `@서버` 와 `-p` 로 권한 서버(`127.0.0.1:5353`)와 재귀 서버(`127.0.0.1:53`)를 직접 갈라 물어보면 응답 플래그(`aa` vs `ra`·`ad`) 차이가 드러납니다.

```bash
# 권한 서버(5353) 직접 질의 — aa 플래그가 켜지고 ra 는 꺼진다
#   @SERVER   /etc/resolv.conf 대신 질의할 네임서버 주소
#   -p PORT   기본 53 대신 사용할 UDP·TCP 포트 번호
dig @127.0.0.1 -p 5353 www.example.test A
```

```bash
# 결과
; <<>> DiG 9.18.49-1~deb12u3-Debian <<>> @127.0.0.1 -p 5353 www.example.test A
; (1 server found)
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 29792
;; flags: qr aa rd; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1
;; WARNING: recursion requested but not available

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags:; udp: 1232
; COOKIE: a35ad889a3e59247010000006b2e18de0447fd4312a08864 (good)
;; QUESTION SECTION:
;www.example.test.		IN	A

;; ANSWER SECTION:
www.example.test.	300	IN	A	192.0.2.10

;; Query time: 0 msec
;; SERVER: 127.0.0.1#5353(127.0.0.1) (UDP)
;; WHEN: Fri Dec 25 07:18:54 UTC 2026
;; MSG SIZE  rcvd: 89
```

`MX` 응답은 대상 호스트 IP 를 `ADDITIONAL SECTION` 에 함께 싣습니다. 없는 이름(`missing.example.test`) 조회는 `AUTHORITY SECTION` 에 `SOA` 를 채웁니다.

```bash
# MX 응답의 ADDITIONAL 섹션 확인
dig @127.0.0.1 -p 5353 example.test MX | grep -E "SECTION:|example\.test\."
```

```bash
# 결과
;; OPT PSEUDOSECTION:
;; QUESTION SECTION:
;example.test.			IN	MX
;; ANSWER SECTION:
example.test.		300	IN	MX	10 mail.example.test.
;; ADDITIONAL SECTION:
mail.example.test.	300	IN	A	192.0.2.20
```

재귀 서버(`127.0.0.1:53`)의 플래그와 `-4`·`-6` 전송 계열 분리는 아래처럼 확인합니다.

```bash
# 권한(aa)과 재귀(ra·ad) 플래그 비교 (noall·comments 는 「출력 섹션 제어」에서 설명)
dig @127.0.0.1 -p 5353 +noall +comments www.example.test A | grep -E "status:|flags:"
# ;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 20543
# ;; flags: qr aa rd; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1

dig @127.0.0.1 +noall +comments www.example.test A | grep -E "status:|flags:"
# ;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 21340
# ;; flags: qr rd ra ad; QUERY: 1, ANSWER: 1, AUTHORITY: 13, ADDITIONAL: 27

# IPv4(-4) 와 IPv6(-6) 전송 경로 고정 (short 는 「출력 섹션 제어」에서 설명)
#   -4        IPv4 소켓으로만 질의를 전송한다
#   -6        IPv6 소켓으로만 질의를 전송한다
dig @127.0.0.1 \
  -p 5353 \
  -4 \
  +short \
  www.example.test A    # 192.0.2.10

dig @::1 \
  -p 5353 \
  -6 \
  +short \
  www.example.test A    # 192.0.2.10
```

### 레코드 타입과 역방향 조회

> 도메인 뒤의 타입 인자로 `A`·`AAAA`·`CNAME`·`NS`·`MX`·`TXT`·`SOA`·`SRV` 를 조회하고, `-x` 로 `PTR` 이름을 찾습니다.

```bash
# 주요 레코드 타입 조회 (권한 서버 5353 직접 질의)
#   +noall    모든 출력 섹션과 주석을 먼저 끈다
#   +answer   ANSWER 섹션만 다시 켠다
dig @127.0.0.1 -p 5353 +noall +answer www.example.test A
dig @127.0.0.1 -p 5353 +noall +answer www.example.test AAAA
dig @127.0.0.1 -p 5353 +noall +answer alias.example.test CNAME
dig @127.0.0.1 -p 5353 +noall +answer alias.example.test A
dig @127.0.0.1 -p 5353 +noall +answer example.test NS
dig @127.0.0.1 -p 5353 +noall +answer example.test MX
dig @127.0.0.1 -p 5353 +noall +answer example.test TXT
dig @127.0.0.1 -p 5353 +noall +answer example.test SOA
dig @127.0.0.1 -p 5353 +noall +answer _http._tcp.example.test SRV

# 역방향 조회(-x): in-addr.arpa 이름으로 자동 변환해 PTR 을 질의한다
#   -x ADDR   IPv4·IPv6 주소를 역방향 존 이름으로 바꿔 PTR 질의를 보낸다
dig @127.0.0.1 \
  -p 5353 \
  +noall \
  +answer \
  -x 192.0.2.10
```

```bash
# 결과 (명령 실행 순서대로)
www.example.test.	300	IN	A	192.0.2.10
www.example.test.	300	IN	AAAA	2001:db8::10
alias.example.test.	300	IN	CNAME	www.example.test.
alias.example.test.	300	IN	CNAME	www.example.test.
www.example.test.	300	IN	A	192.0.2.10
example.test.		300	IN	NS	ns1.example.test.
example.test.		300	IN	MX	10 mail.example.test.
example.test.		300	IN	TXT	"v=spf1 mx -all"
example.test.		300	IN	SOA	ns1.example.test. admin.example.test. 2026122501 3600 900 604800 300
_http._tcp.example.test. 300	IN	SRV	10 5 80 www.example.test.
10.2.0.192.in-addr.arpa. 300	IN	PTR	www.example.test.
```

`alias.example.test A` 는 `CNAME` 대상과 최종 `A` 레코드를 함께 돌려줍니다. `SOA` 숫자는 순서대로 `Serial`, `Refresh`, `Retry`, `Expire`, `Negative Cache TTL`(초)입니다.

### 출력 섹션 제어

> 스크립트 파싱에는 `+short` 나 `+noall +answer` 를 쓰고, 장애 진단에는 상태 코드를 유지하는 `+noall +answer +comments` 를 씁니다.

```bash
# 값만 출력 — CNAME 은 체인을 따라 줄마다 대상과 IP 를 찍는다
#   +short      답 값만 한 줄씩 출력한다 (헤더·상태 코드·TTL 생략)
dig @127.0.0.1 -p 5353 +short www.example.test A    # 192.0.2.10
dig @127.0.0.1 -p 5353 +short alias.example.test A
# www.example.test.
# 192.0.2.10

# ~/.digrc 기본 옵션을 무시하고 깨끗한 조건으로 질의한다
#   -r          홈 디렉터리의 ~/.digrc 설정 파일을 읽지 않는다
dig @127.0.0.1 \
  -r \
  -p 5353 \
  +short \
  www.example.test A    # 192.0.2.10

# 답과 함께 헤더·status·flags·EDNS 를 남긴다
#   +comments   헤더·OPT 의사 레코드·섹션 이름 주석을 출력한다
dig @127.0.0.1 \
  -p 5353 \
  +noall \
  +answer \
  +comments \
  www.example.test A

# 지연 시간·서버·응답 크기만 덧붙이려면 +stats 를 켠다
#   +stats      Query time, SERVER, WHEN, MSG SIZE 통계 줄을 출력한다
dig @127.0.0.1 \
  -p 5353 \
  +noall \
  +answer \
  +stats \
  www.example.test A
```

```bash
# 결과 (두 명령 순서대로)
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 51681
;; flags: qr aa rd; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1
;; WARNING: recursion requested but not available

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags:; udp: 1232
; COOKIE: 40a70e10a5947ef7010000006b2e18fbdfd100327f7821c0 (good)
;; ANSWER SECTION:
www.example.test.	300	IN	A	192.0.2.10
www.example.test.	300	IN	A	192.0.2.10
;; Query time: 0 msec
;; SERVER: 127.0.0.1#5353(127.0.0.1) (UDP)
;; WHEN: Fri Dec 25 07:19:17 UTC 2026
;; MSG SIZE  rcvd: 89
```

`+comments` 와 `+stats` 를 함께 켜면 상태 코드와 응답 지연을 한 번에 확인합니다.[^comments-opt]

### 루트 위임 경로 추적

> `+trace` 는 캐시를 건너뛰고 루트(`.`)부터 TLD, 권한 네임서버까지 반복 질의해 위임이 끊긴 단계를 찾습니다.

```bash
# DNSSEC 서명 줄을 숨기고 단계별 대표 NS 와 수신 줄만 본다 (공개 도메인 example.com 1건)
#   +trace      루트 네임서버부터 반복 질의해 위임 경로를 순서대로 출력한다
#   +nodnssec   +trace 가 자동으로 켜는 DNSSEC(RRSIG·DS) 출력을 끈다
#   +time=T     질의당 제한 시간을 T초로 설정한다 (기본 5, 1 미만은 1로 올림)
#   +tries=T    UDP·TCP 시도 횟수를 T회로 설정한다 (기본 3, 0 이하는 1로 올림)
dig @127.0.0.1 \
  +trace \
  +nodnssec \
  +time=2 \
  +tries=1 \
  example.com A 2>&1 | grep -E "a\.(root|gtld)-servers\.net\.|^example\.com\.|^;; Received"
```

```bash
# 결과
.			518217	IN	NS	a.root-servers.net.
;; Received 851 bytes from 127.0.0.1#53(127.0.0.1) in 0 ms
com.			172800	IN	NS	a.gtld-servers.net.
;; Received 836 bytes from 202.12.27.33#53(m.root-servers.net) in 7 ms
example.com.		172800	IN	NS	hera.ns.cloudflare.com.
example.com.		172800	IN	NS	elliott.ns.cloudflare.com.
;; Received 359 bytes from 192.55.83.30#53(m.gtld-servers.net) in 198 ms
example.com.		300	IN	A	172.66.147.243
example.com.		300	IN	A	104.20.23.154
;; Received 72 bytes from 173.245.58.162#53(hera.ns.cloudflare.com) in 7 ms
```

응답 서버 IP 와 지연 시간(ms)은 실행마다 다릅니다. 폐쇄망에서는 루트 서버에 닿지 못하므로 `+time`·`+tries` 로 대기를 줄입니다.[^time-tries]

### UDP 절단과 TCP 전환

> UDP 응답이 EDNS0 버퍼(`+bufsize`)나 512바이트 한도를 넘으면 서버가 `tc` 비트를 켜고, `dig` 는 자동으로 TCP 로 재질의합니다.[^tcp-opt]

```bash
# +ignore 로 TCP 재질의를 막으면 tc 비트와 ANSWER: 0 상태를 그대로 본다
#   +bufsize=B  EDNS0 로 알리는 최대 UDP 응답 크기(바이트, 0~65535)
#   +ignore     UDP 응답이 잘려도(TC=1) TCP 로 재시도하지 않는다
dig @127.0.0.1 \
  -p 5353 \
  +bufsize=512 \
  +ignore \
  big.example.test TXT | grep -E "status:|flags:|udp:|SERVER:|MSG SIZE:"

# +ignore 를 빼면 잘린 응답 뒤 자동으로 TCP 재질의를 수행한다
dig @127.0.0.1 \
  -p 5353 \
  +bufsize=512 \
  big.example.test TXT | grep -E "Truncated|status:|flags:|SERVER:|MSG SIZE:"

# 처음부터 TCP 53 전송 강제 (방화벽이 TCP 53 만 막았는지 분리할 때 유용)
#   +tcp        UDP 대신 TCP 로 질의를 보낸다 (+vc 와 동일)
dig @127.0.0.1 \
  -p 5353 \
  +tcp \
  big.example.test TXT | grep -E "status:|flags:|SERVER:|MSG SIZE:|Query time:"
```

```bash
# 결과 (세 명령 순서대로)
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 27737
;; flags: qr aa tc rd; QUERY: 1, ANSWER: 0, AUTHORITY: 0, ADDITIONAL: 1
; EDNS: version: 0, flags:; udp: 1232
;; SERVER: 127.0.0.1#5353(127.0.0.1) (UDP)
;; Truncated, retrying in TCP mode.
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 4966
;; flags: qr aa rd; QUERY: 1, ANSWER: 4, AUTHORITY: 0, ADDITIONAL: 1
; EDNS: version: 0, flags:; udp: 1232
;; SERVER: 127.0.0.1#5353(127.0.0.1) (TCP)
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 65493
;; flags: qr aa rd; QUERY: 1, ANSWER: 4, AUTHORITY: 0, ADDITIONAL: 1
; EDNS: version: 0, flags:; udp: 1232
;; Query time: 0 msec
;; SERVER: 127.0.0.1#5353(127.0.0.1) (TCP)
```

대형 TXT 나 DNSSEC 응답이 타임아웃될 때 `+tcp` 가 성공하면 UDP 단편화 드롭을 의심합니다.

### DNSSEC 검증과 CD 플래그

> `+dnssec` 는 `DO` 비트를 켜서 서명(`RRSIG`)을 받고, `SERVFAIL` 이 날 때 `+cd` 로 검증 문제인지 서버 장애인지 가릅니다.

```bash
# 신뢰 앵커가 일치하는 example.test — flags 에 ad, OPT 에 do, ANSWER 에 RRSIG 가 나온다
#   +dnssec     EDNS OPT 레코드의 DO 비트를 켜서 DNSSEC 레코드를 요청한다
dig @127.0.0.1 \
  +dnssec \
  +noall \
  +comments \
  +answer \
  www.example.test A | grep -E "status:|flags:|do;|www\.example\.test\."
```

```bash
# 결과
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 11094
;; flags: qr rd ra ad; QUERY: 1, ANSWER: 2, AUTHORITY: 14, ADDITIONAL: 25
; EDNS: version: 0, flags: do; udp: 1232
www.example.test.	118	IN	A	192.0.2.10
www.example.test.	118	IN	RRSIG	A 13 3 300 20270124061841 20261225061841 40572 example.test. DGnNM4I8txxTL/l8DhPC+XEO2+G06hX3ej5hwdvpUeZyqCbRpBMzRY5Q NSAcEyLWv9EZvL7ExIgrU67qcr77qg==
```

신뢰 앵커가 어긋난 `broken.test` 는 기본 조회에서 `SERVFAIL` 로 막힙니다. `+cd` 를 붙이면 검증을 건너뛰고 A 레코드를 반환합니다.[^dnssec-opt][^cd-opt]

```bash
# 기본 조회: DNSSEC 검증 실패로 SERVFAIL 반환
dig @127.0.0.1 \
  +noall \
  +comments \
  +answer \
  www.broken.test A | grep -E "status:|flags:|www\.broken\.test\."

# +cd 조회: 검증을 생략(cd 플래그 표시)하고 실제 A 레코드 반환
#   +cd         질의에 CD(Checking Disabled) 비트를 켜서 서버의 DNSSEC 검증을 건너뛴다
dig @127.0.0.1 \
  +cd \
  +noall \
  +comments \
  +answer \
  www.broken.test A | grep -E "status:|flags:|www\.broken\.test\."
```

```bash
# 결과 (두 명령 순서대로)
;; ->>HEADER<<- opcode: QUERY, status: SERVFAIL, id: 25980
;; flags: qr rd ra; QUERY: 1, ANSWER: 0, AUTHORITY: 0, ADDITIONAL: 1
; EDNS: version: 0, flags:; udp: 1232
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 3530
;; flags: qr rd ra cd; QUERY: 1, ANSWER: 1, AUTHORITY: 13, ADDITIONAL: 27
; EDNS: version: 0, flags:; udp: 1232
www.broken.test.	118	IN	A	192.0.2.40
```

`+cd` 에서만 `NOERROR` 와 IP 가 나오면 서버 장애가 아니라 DNSSEC 검증 실패입니다. DS/DNSKEY 불일치나 서명 만료를 먼저 확인합니다.

### 비재귀 캐시 확인

> `+norecurse` 는 `RD` 비트를 `0` 으로 내려 재귀 리졸버가 캐시된 레코드만 답하는지 확인합니다.[^recurse-opt]

```bash
# 1) 캐시 전 조회: flags 에서 rd 가 빠지고 ANSWER: 0 으로 돌아온다
#   +norecurse  질의의 RD(Recursion Desired) 비트를 꺼서 캐시 확인이나 권한 응답만 받는다
dig @127.0.0.1 \
  +norecurse \
  +noall \
  +comments \
  +answer \
  www.example.test AAAA | grep -E "status:|flags:|AAAA"
# ;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 18330
# ;; flags: qr ra ad; QUERY: 1, ANSWER: 0, AUTHORITY: 13, ADDITIONAL: 27

# 2) 일반 재귀 질의로 캐시에 올린다
dig @127.0.0.1 +short www.example.test AAAA    # 2001:db8::10

# 3) 같은 비재귀 질의가 캐시 적중으로 ANSWER: 1 을 돌려준다
dig @127.0.0.1 \
  +norecurse \
  +noall \
  +comments \
  +answer \
  www.example.test AAAA | grep -E "status:|flags:|AAAA"
```

```bash
# 결과 (3번 명령 출력)
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 52871
;; flags: qr ra ad; QUERY: 1, ANSWER: 1, AUTHORITY: 13, ADDITIONAL: 27
www.example.test.	300	IN	AAAA	2001:db8::10
```

### 파일 기반 일괄 조회

> 도메인과 타입을 한 줄에 하나씩 파일에 적어 `-f` 로 넘기면 `dig` 한 번으로 모두 조회합니다.

```bash
# 질의 목록 파일 생성
cat <<'EOF' > /tmp/dig-lab/queries.txt
www.example.test A
alias.example.test CNAME
example.test MX
EOF

# 배치 파일로 일괄 조회
#   -f FILE     줄마다 적은 질의 목록을 순서대로 실행한다
dig @127.0.0.1 \
  -p 5353 \
  -f /tmp/dig-lab/queries.txt \
  +noall \
  +answer
```

```bash
# 결과
www.example.test.	300	IN	A	192.0.2.10
alias.example.test.	300	IN	CNAME	www.example.test.
example.test.		300	IN	MX	10 mail.example.test.
```

### 실습 정리

> 아래 「주의사항과 동작 원리」의 명령까지 실행해 본 뒤 지웁니다.

```bash
# 권한·재귀 named 프로세스를 종료하고 임시 폴더를 지운다
kill "$(cat /tmp/dig-lab/auth.pid)" "$(cat /tmp/dig-lab/rec.pid)" 2>/dev/null
rm -rf /tmp/dig-lab
```

일회성 컨테이너를 썼다면 호스트에서 컨테이너를 삭제해 `/etc/resolv.conf` 와 `/etc/hosts` 변경까지 정리합니다.



## 주의사항과 동작 원리

### +short 의 오류 은폐

> `+short` 는 `NODATA`·`NXDOMAIN`·`REFUSED`·`SERVFAIL` 네 경우를 모두 빈 출력과 종료 코드 `0` 으로 숨깁니다.

```bash
# 네 가지 서로 다른 상태가 모두 빈 출력([])과 종료 코드 0 으로 뭉개진다
printf 'NODATA: [%s] rc=%d\n' "$(dig @127.0.0.1 -p 5353 +short ent.example.test A)" $?
printf 'NXDOMAIN: [%s] rc=%d\n' "$(dig @127.0.0.1 -p 5353 +short missing.example.test A)" $?
printf 'REFUSED: [%s] rc=%d\n' "$(dig @127.0.0.1 -p 5353 +short www.secret.test A)" $?
printf 'SERVFAIL: [%s] rc=%d\n' "$(dig @127.0.0.1 +short www.broken.test A)" $?

# +short 와 +comments 를 함께 줘도 +short 가 전역으로 우선해 헤더를 숨긴다
dig @127.0.0.1 -p 5353 +short +comments missing.example.test A; echo "RC=$?"
```

```bash
# 결과
NODATA: [] rc=0
NXDOMAIN: [] rc=0
REFUSED: [] rc=0
SERVFAIL: [] rc=0
RC=0
```

`+short` 는 전역 옵션이라 뒤따르는 `+comments` 보다 우선합니다.[^short-opt] 장애 진단은 `+noall +answer +comments` 로 실행합니다.

```bash
# +noall +answer +comments 로 네 상태 코드를 구분한다
dig @127.0.0.1 -p 5353 +noall +answer +comments ent.example.test A | grep -E "status:|EDE:"
# ;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 9760

dig @127.0.0.1 -p 5353 +noall +answer +comments missing.example.test A | grep -E "status:|EDE:"
# ;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 42958

dig @127.0.0.1 -p 5353 +noall +answer +comments www.secret.test A | grep -E "status:|EDE:"
# ;; ->>HEADER<<- opcode: QUERY, status: REFUSED, id: 45330
# ; EDE: 18 (Prohibited)

dig @127.0.0.1 +noall +answer +comments www.broken.test A | grep -E "status:|EDE:"
# ;; ->>HEADER<<- opcode: QUERY, status: SERVFAIL, id: 19063
```

### OS 스텁 리졸버 우회

> `dig` 는 `/etc/hosts`, `nsswitch.conf`, macOS `/etc/resolver` 를 거치지 않고 `/etc/resolv.conf` 또는 `@서버` 로 직접 질의합니다.

```bash
# /etc/hosts 에 192.0.2.99 hostsonly.test 가 있어도 getent 와 dig 의 결과가 갈린다
getent hosts hostsonly.test    # 192.0.2.99      hostsonly.test

dig +noall +comments hostsonly.test A | grep -E "status:|flags:"
# ;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 41973
# ;; flags: qr rd ra ad; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1
```

Linux 의 OS 이름 해석 전체는 `getent hosts` 나 `resolvectl query` 로 확인합니다. macOS Split DNS 는 `scutil --dns` 나 `dscacheutil` 로 확인합니다.[^dig-resolv][^macos-notice]

### 응답 TTL 과 캐시 잔여값

> 재귀 리졸버가 돌려주는 TTL 숫자는 원본 설정 TTL 이 아니라 캐시 만료까지 남은 잔여 초입니다.

```bash
# 원본 존 파일($TTL 300)인데 3초 간격으로 재귀 리졸버에 물으면 289 -> 286 으로 줄어든다
dig @127.0.0.1 +noall +answer www.example.test A
# www.example.test.	289	IN	A	192.0.2.10

sleep 3
dig @127.0.0.1 +noall +answer www.example.test A
# www.example.test.	286	IN	A	192.0.2.10
```

원본 TTL 설정값을 확인하려면 권한 네임서버(`@권한서버`)에 직접 질의합니다.

### 종료 코드 0 의 범위

> 종료 코드만 검사하면 `NXDOMAIN` 은 물론, IPv4 주소에 `-6` 을 준 실수까지 성공(`0`)으로 통과합니다.

```bash
# IPv4 전용 주소(@127.0.0.1)에 -6 만 강제하면 질의를 못 보내고도 종료 코드 0 으로 끝난다
dig @127.0.0.1 \
  -p 5353 \
  -6 \
  +time=1 \
  +tries=1 \
  www.example.test A; echo "RC=$?"
```

```bash
# 결과
;; Skipping mapped address '::ffff:127.0.0.1'
;; No acceptable nameservers
RC=0
```

자동화 스크립트에서는 종료 코드 `0` 만 믿지 않습니다. `+noall +comments` 출력에서 `status: NOERROR` 와 `ANSWER:` 개수를 함께 검사합니다.[^exit-codes]

### +trace 와 @서버 범위

> `+trace` 는 DNSSEC 레코드를 자동 요청하며, `@서버` 는 초기 루트(`.`) `NS` 목록 질의에만 쓰입니다.[^trace-opt]

```bash
# +nodnssec 없이 +trace 를 돌리면 단계마다 RRSIG 와 DS 가 함께 출력된다
dig @127.0.0.1 \
  +trace \
  +time=2 \
  +tries=1 \
  example.com A 2>&1 | grep -E "IN[[:space:]]+(DS|RRSIG)|Received" | awk '{print substr($0,1,95)}'
```

```bash
# 결과
.			518217	IN	RRSIG	NS 8 0 518400 20270107050000 20261225040000 8763 . b4HGtXqO19VoP2iYyuVzG91K
;; Received 1137 bytes from 127.0.0.1#53(127.0.0.1) in 0 ms
com.			86400	IN	DS	19718 13 2 8ACBB0CD28F41250A80A491389424D341522D946B0DA0C0291F2D3D7 71D7805A
com.			86400	IN	RRSIG	DS 8 1 86400 20270107050000 20261225040000 8763 . K/z8Olquvml8+eiov0pXVA8
;; Received 1199 bytes from 192.112.36.4#53(g.root-servers.net) in 194 ms
example.com.		86400	IN	DS	2371 13 2 C988EC423E3880EB8DD8A46FE06CA230EE23F35B578D64E78B29C3E1 C8
example.com.		86400	IN	RRSIG	DS 13 2 86400 20261231013434 20261224002434 65344 com. Hd/dttFHnZm
;; Received 506 bytes from 192.35.51.30#53(f.gtld-servers.net) in 87 ms
example.com.		300	IN	RRSIG	A 13 2 300 20261226082146 20261224062146 34505 example.com. +b7D/Bl2
;; Received 179 bytes from 172.64.32.162#53(hera.ns.cloudflare.com) in 8 ms
```

둘째 단계부터는 직전 응답의 `NS` 서버에 직접 접속합니다. 사내 전용 존은 `@사내DNS +trace` 로 내부 위임을 검증할 수 없습니다.



## 관련 문서

> DNS 아키텍처와 계층별 진단 흐름, 인접 네트워크 명령어 시트입니다.

- [bind9·Split DNS](../../network/02-01.bind9%C2%B7Split%20DNS.md) — 권한 서버 구성, macOS·Linux Split DNS, CoreDNS 3단계 진단
- [무엇을 보려면 무엇을 치는가](../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md) — 증상별 네트워크 진단 명령 선택 기준
- [curl 참조 시트](./curl.md) — DNS 해석 이후 TCP·TLS·HTTP 단계와 종료 코드 `6` 진단
- [nc 참조 시트](./nc.md) — 이름 해석 뒤 TCP·UDP 포트 열림 확인
- [리눅스 명령어 시트](../README.md) — 다른 리눅스 명령어 시트 목록



## 참고 자료

> Debian 12.15 실측 결과와 `dig(1)`·macOS `man 1 dig` 공식 문서를 기준으로 작성했습니다.

- 검증 환경: Debian 12.15 (`debian:bookworm-slim` 컨테이너), 2026-12-25 실측
- 패키지 버전: `bind9-dnsutils 1:9.18.49-1~deb12u3` (`DiG 9.18.49-1~deb12u3-Debian`), `bind9 1:9.18.49-1~deb12u3`
- 매뉴얼 대조: Debian Bookworm `dig(1)`(`1:9.18.33-1~deb12u2`, 2025-01-20), macOS 26.6.2 `DiG 9.10.6`
- [Debian Bookworm dig(1) Manual](https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html)
- [RFC 1035 — Domain Names](https://www.rfc-editor.org/rfc/rfc1035)
- [RFC 2606 — Reserved Top Level DNS Names](https://www.rfc-editor.org/rfc/rfc2606)
- [RFC 6761 — Special-Use Domain Names](https://www.rfc-editor.org/rfc/rfc6761)

[^env]: Debian 12.15 `dpkg-query -W bind9-dnsutils bind9` 와 `dig -v` 실측(`bind9-dnsutils 1:9.18.49-1~deb12u3`, `bind9 1:9.18.49-1~deb12u3`, `DiG 9.18.49-1~deb12u3-Debian`). Debian Bookworm 온라인 매뉴얼 기준 버전(`9.18.33-1~deb12u2`)과 패치 버전이 다릅니다.
[^macos-notice]: macOS 26.6.2 `man 1 dig` `macOS NOTICE` — "The dig command does not use the host name and address resolution or the DNS query routing mechanisms used by other processes running on macOS."
[^dig-resolv]: Debian Bookworm `dig(1)` `DESCRIPTION` — "Unless it is told to query a specific name server, dig tries each of the servers listed in /etc/resolv.conf. If no usable server addresses are found, dig sends the query to the local host." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^exit-codes]: Debian Bookworm `dig(1)` `RETURN CODES` — "`0`: DNS response received, including NXDOMAIN status / `1`: Usage error / `8`: Couldn't open batch file / `9`: No reply from server / `10`: Internal error." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^comments-opt]: Debian Bookworm `dig(1)` `+comments, +nocomments` — "This option toggles the display of some comment lines in the output, with information about the packet header and OPT pseudosection, and the names of the response section." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^time-tries]: Debian Bookworm `dig(1)` `+timeout=T` · `+tries=T` — "The default timeout is 5 seconds. An attempt to set T to less than 1 is silently set to 1." / "The default is 3. If T is less than or equal to zero, the number of tries is silently rounded up to 1." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^tcp-opt]: Debian Bookworm `dig(1)` `+tcp, +notcp` — "The default behavior is to use UDP unless a type any or ixfr=N query is requested, in which case the default is TCP. AXFR queries always use TCP. To prevent retry over TCP when TC=1 is returned from a UDP query, use +ignore." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^dnssec-opt]: Debian Bookworm `dig(1)` `+dnssec, +do` — "This option requests that DNSSEC records be sent by setting the DNSSEC OK (DO) bit in the OPT record in the additional section of the query." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^cd-opt]: Debian Bookworm `dig(1)` `+cd, +cdflag` — "This option sets [or does not set] the CD (checking disabled) bit in the query. This requests the server to not perform DNSSEC validation of responses." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^recurse-opt]: Debian Bookworm `dig(1)` `+recurse, +norecurse` — "This option toggles the setting of the RD (recursion desired) bit in the query. This bit is set by default, which means dig normally sends recursive queries." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^short-opt]: Debian Bookworm `dig(1)` `+short, +noshort` — "This option always has a global effect; it cannot be set globally and then overridden on a per-lookup basis." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
[^trace-opt]: Debian Bookworm `dig(1)` `+trace, +notrace` — "If @server is also specified, it affects only the initial query for the root zone name servers. +dnssec is also set when +trace is set, to better emulate the default queries from a name server." <https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html>
