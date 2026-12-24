---
title: "02_os/docs/network — 네트워크"
tags: [moc, network, tls]
status: draft
source:
  - https://www.rfc-editor.org/rfc/rfc9846
related:
  - ../../README.md
  - ../../network-keywords.md
  - ../proxy/README.md
updated: 2026-12-25
review:
  status: pending
---

# 네트워크
---

> 책 한 권에 묶이지 않는 네트워크 주제를 번호 묶음으로 모읍니다. 프로토콜의 동작, 설정이 바꾸는 것, 운영에서 확인하는 방법을 다룹니다.

## 번호별 주제

> 이미 파일이 있는 묶음만 장 번호를 붙이고, 아직 쓰지 않은 주제는 번호 없는 후보 묶음으로 둡니다.

- `01` TLS·PKI: 1.2·1.3 비교, 1.3 끄기 영향, 최소 버전 1.2, 적용 사례, 사설 Root CA 배포([01-05](./01-05.%EC%82%AC%EC%84%A4%20Root%20CA%C2%B7%EC%8B%A0%EB%A2%B0%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EB%B0%B0%ED%8F%AC.md)). [01-01 부터 읽습니다](./01-01.TLS%201.2%C2%B71.3%20%EB%B9%84%EA%B5%90.md).
- `02` DNS: bind9 권한 서버 구성, macOS·Linux Split DNS, CoreDNS 스텁 도메인 연동과 확인 명령. [02-01 부터 읽습니다](./02-01.bind9%C2%B7Split%20DNS.md).
- `03` 진단·관측: PMTUD([03-01](./03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md)), conntrack/SNAT([03-02](./03-02.%ED%8C%A8%ED%82%B7%EC%9D%B4%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EB%84%A4%20%EC%9E%90%EB%A6%AC.md)), ICMP([03-03](./03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)), ACL([03-04](./03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md)). [03-01 부터 읽습니다](./03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md).
- `04` HTTP 파싱 경계·전송: HTTP/1.1 메시지 경계(CL·TE)·Request Smuggling·경로 정규화·Nginx `location ^~` 우회 방어를 다룹니다. HTTP/2(`h2c`) Upgrade DoS 조건과 노출면 판정은 [04-01](./04-01.HTTP%20%ED%8C%8C%EC%8B%B1%20%EA%B2%BD%EA%B3%84%C2%B7Request%20Smuggling%C2%B7h2c%20DoS.md) 에서 봅니다.
- `05` L2 스위칭·루프: 이더넷 루프·브로드캐스트 스톰·FDB 오염과 STP(802.1D)/RSTP(802.1w)·LACP 비교를 다룹니다. Linux 브리지 STP·VLAN 필터링은 [05-01](./05-01.L2%20%EB%A3%A8%ED%94%84%C2%B7%EB%B8%8C%EB%A1%9C%EB%93%9C%EC%BA%90%EC%8A%A4%ED%8A%B8%20%EC%8A%A4%ED%86%B0%C2%B7STP.md) 에서 봅니다.
- `06` 호스트 경로·라우팅: `blackhole`·비대칭·헤어핀([06-01](./06-01.%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EB%B9%84%EB%8C%80%EC%B9%AD%20%EA%B2%BD%EB%A1%9C%EC%99%80%20%EC%83%81%ED%83%9C%20%EC%9E%A5%EB%B9%84.md)), OSPF·BGP(RFC 8212)·FRR([06-02](./06-02.%EB%8F%99%EC%A0%81%20%EB%9D%BC%EC%9A%B0%ED%8C%85%20%EC%9A%B4%EC%98%81%C2%B7OSPF%20%EC%9D%B8%EC%A0%91%C2%B7BGP%20%EA%B4%91%EA%B3%A0%20%EC%82%AC%EB%8B%A4%EB%A6%AC.md)).
- 후보 — `06` 보강: ECMP, 라우트 소유자(`proto`), policy routing·VRF, NTP·`chrony`, QoS·`tc`
- 후보 — 방화벽·경계 보안·DDoS: 방화벽 유형과 fail-open/fail-close, DDoS 공격·완화, 봇 관리·JA3/JA4, GRE·site-to-site 터널
- 후보 — 오버레이·멀티홉 터널: 메타데이터·traffic correlation, 오버레이 토폴로지, 멀티홉 계층 암호화, 경로 선택과 장애 전환
- 후보 — HTTP·전송 보강: HTTP 캐시(`Cache-Control`·`ETag`·`Vary`), HTTP 성능 축, 닫힌 소켓 쓰기(`EPIPE`·`SIGPIPE`·`RST`)
- 후보 — 데이터센터·광역 경로: spine-leaf(Clos), anycast, MPLS·SD-WAN, 네트워크 설정 자동화(NETCONF·gNMI·YANG)
- 후보 — 원시 소켓과 패킷 캡처 원리: `AF_PACKET`(`SOCK_RAW`·`ETH_P_ALL`)이 `AF_INET` 과 달리 L2 프레임 원본을 복사해 읽는 커널 통로이고 tcpdump·Wireshark 가 이를 쓰는 점, tcpdump 를 설치할 수 없는 폐쇄망에서 Python 표준 라이브러리로 캡처하는 방법
- 후보 — HTTP 인증 헤더: `Authorization: Basic` 이 암호화가 아니라 base64 인코딩이라 평문 HTTP 에서는 캡처로 아이디·비밀번호가 복원되는 이유, Bearer 와의 비교, 80 포트에서 HTTPS 로 리다이렉트하기 전에 자격 증명이 나가는 위험



## 1차 자료

> RFC 와 구현체의 공식 문서를 기준으로 삼습니다.

- [RFC 9846 — TLS 1.3](https://www.rfc-editor.org/rfc/rfc9846)
- [RFC 9325 — TLS 사용 권고](https://www.rfc-editor.org/rfc/rfc9325)
- [RFC 9110 — HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 9112 — HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112)
- [RFC 9113 — HTTP/2](https://www.rfc-editor.org/rfc/rfc9113)
- [nginx ngx_http_ssl_module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html)
- [RFC 2328 — OSPF Version 2](https://www.rfc-editor.org/rfc/rfc2328)
- [RFC 4271 — BGP-4](https://www.rfc-editor.org/rfc/rfc4271)
- [RFC 8212 — Default EBGP Route Propagation Behavior without Policies](https://www.rfc-editor.org/rfc/rfc8212)
- [Linux 커널 Bridge 문서](https://docs.kernel.org/networking/bridge.html)
- [Linux 커널 ip-sysctl 문서](https://docs.kernel.org/networking/ip-sysctl.html)
- [FRRouting 공식 문서](https://docs.frrouting.org/en/latest/about.html)



## 관련 문서

- [02_os 카테고리](../../README.md)
- [네트워크 개발 키워드](../../network-keywords.md)
- [프록시 문서](../proxy/README.md)
