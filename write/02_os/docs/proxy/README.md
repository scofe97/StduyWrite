---
title: 02_os/docs/proxy — 프록시와 로드밸런서
tags: [moc, proxy, load-balancer, reverse-proxy, nginx, haproxy, envoy, official-docs]
status: draft
source:
  - https://nginx.org/en/docs/
  - https://docs.haproxy.org/2.8/configuration.html
  - https://www.envoyproxy.io/docs/envoy/v1.40.0/
related:
  - ../../README.md
  - ../../os-keywords.md
  - ../../network-keywords.md
  - ../../project/npg-lab/README.md
review:
  status: pending
updated: 2026-12-18
---

# 프록시와 로드밸런서
---
> 웹 서버이자 리버스 프록시인 Nginx 와 TCP·HTTP 프록시이자 로드밸런서인 HAProxy 는 인프라 앞단에서 같은 문제(헤더 전달, 타임아웃/버퍼링, 헬스체크, TLS 종료 및 인증서 체인)를 서로 다른 철학과 설정 모델로 해결합니다. 두 구현체를 나란히 놓고 비교할 때 설정 문법의 차이와 동작 메커니즘이 선명해집니다.

## 번호별 주제

> 00 번대는 참고 편 자리, 01 번대는 프록시 공통 메커니즘, 02 번대는 쿠버네티스 환경에서 프록시가 놓이는 계층, 03 번대는 프로토콜 전환과 스트리밍을 다룹니다.

- **00 참고**: 아직 쓴 편이 없습니다.
- **01 공통 메커니즘**: Nginx·HAProxy·Envoy 를 나란히 놓고 보는 연재이며, 번호가 읽기 순서입니다. 앞 네 편은 [클라이언트 정보 전달과 신뢰 경계](./01-01.proxy_set_header·option%20forwardfor.md), [502·504 와 시간·크기 제한](./01-02.proxy_read_timeout·client_max_body_size·timeout%20server.md), [백엔드 건강 판정과 드레인](./01-03.Health%20Checks·max_fails.md), [TLS 인증서 체인과 갱신](./01-04.SSL%20certificate%20chains·crt.md)입니다. 뒤 두 편은 [Server-First 프록시 교착](./01-06.ssl_preread·inspect-delay·tls_inspector.md)과 [업스트림 연결 풀과 유휴 기한](./01-07.upstream%20keepalive·http-reuse·idle%20timeout.md)입니다.
- **02 놓이는 계층**: 라이브 환경을 실측해 [세 계층의 비교](./02-00.three-layers-overview.md)를 먼저 보고, [API 서버 HA·로드밸런서](../../../08_cloud/docs/kubernetes/operations/01-05.API%20서버%20HA·로드밸런서.md)(정본은 `08_cloud`), [진입 리버스 프록시](./02-02.ingress-reverse-proxy.md), [아웃바운드 격리](./02-03.outbound-isolation.md), [Envoy 426·헬스체크 설계](./02-04.Envoy%20426·헬스체크%20설계.md)를 차례로 다룹니다.
- **03 프로토콜 전환·스트리밍**: [WebSocket 프록시와 Upgrade·Connection 전달](./03-01.WebSocket%20프록시와%20Upgrade·Connection%20전달.md)에서 hop-by-hop 헤더 제거, HTTP/1.0·HTTP/2(RFC 8441) 제약, Nginx·HAProxy·Envoy 의 업그레이드 설정과 `1006` 유휴 끊김 진단을 다룹니다.



## 아직 안 쓴 주제

> 네트워크·쿠버네티스 키워드 표에서 프록시에 걸리는 행을 기준으로 뽑은 후보입니다. Envoy 는 별도 장을 두지 않고 Nginx·HAProxy 와 같은 메커니즘의 세 번째 구현체로 넣습니다.

### 00 참고

- 00-01 HAProxy 설정 구조: `global`·`defaults`·`frontend`·`backend` 가 나눠 맡는 일

### 01 공통 메커니즘

01-01~01-03 의 Envoy 보강은 반영을 마쳤습니다. 기존 편 중 남은 보강 항목은 다음과 같습니다.

- 01-01 보강: CDN 이 넘기는 `CF-Connecting-IP`·`True-Client-IP`
- 01-04 보강: Envoy [TLS](https://www.envoyproxy.io/docs/envoy/v1.40.0/intro/arch_overview/security/ssl)·[SDS](https://www.envoyproxy.io/docs/envoy/v1.40.0/configuration/security/secret)

새 편 후보는 다음과 같습니다.

- 01-05 L4 프록시와 TLS passthrough·SNI·PROXY protocol
  - Nginx [`stream`](https://nginx.org/en/docs/stream/ngx_stream_proxy_module.html)·[`ssl_preread`](https://nginx.org/en/docs/stream/ngx_stream_ssl_preread_module.html)
  - HAProxy [`mode tcp`·`send-proxy`](https://docs.haproxy.org/2.8/configuration.html)
  - Envoy [`tcp_proxy`](https://www.envoyproxy.io/docs/envoy/v1.40.0/configuration/listeners/network_filters/tcp_proxy_filter)·[`proxy_protocol`](https://www.envoyproxy.io/docs/envoy/v1.40.0/configuration/listeners/listener_filters/proxy_protocol)
  - [PROXY protocol 규격](https://www.haproxy.org/download/2.8/doc/proxy-protocol.txt)
- 01-08 부하 분산 알고리즘과 draining: 연결 단위와 요청 단위 분산, HTTP/2·gRPC 장기 연결 편중
  - 구현: Nginx [`upstream`](https://nginx.org/en/docs/http/ngx_http_upstream_module.html), HAProxy [`balance`](https://docs.haproxy.org/2.8/configuration.html), Envoy [load balancers](https://www.envoyproxy.io/docs/envoy/v1.40.0/intro/arch_overview/upstream/load_balancing/load_balancers)
- 01-09 rate limit 과 429: Nginx [`limit_req`](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html), HAProxy [`stick-table`](https://docs.haproxy.org/2.8/configuration.html), Envoy [local rate limit](https://www.envoyproxy.io/docs/envoy/v1.40.0/configuration/http/http_filters/local_rate_limit_filter)
- 01-10 앞단 인증 위임과 OAuth2 Proxy: Nginx [`auth_request`](https://nginx.org/en/docs/http/ngx_http_auth_request_module.html), [OAuth2 Proxy 연동](https://oauth2-proxy.github.io/oauth2-proxy/configuration/integrations/nginx/), Envoy [`ext_authz`](https://www.envoyproxy.io/docs/envoy/v1.40.0/configuration/http/http_filters/ext_authz_filter)

보류한 주제는 다음과 같습니다.

- 재시도와 실패 분류: Nginx [`proxy_next_upstream`](https://nginx.org/en/docs/http/ngx_http_proxy_module.html), HAProxy [`retries`·`redispatch`](https://docs.haproxy.org/2.8/configuration.html)
- half-close·배압·버퍼링, gRPC 스트리밍 (WebSocket 은 [03-01](./03-01.WebSocket%20프록시와%20Upgrade·Connection%20전달.md)으로 승격해 작성 완료)
- reload 와 graceful shutdown: [Controlling nginx](https://nginx.org/en/docs/control.html), HAProxy [`hard-stop-after`](https://docs.haproxy.org/2.8/configuration.html)
- 액세스 로그의 타이밍 지표와 response flag: Envoy [access logging](https://www.envoyproxy.io/docs/envoy/v1.40.0/configuration/observability/access_log/usage)
- CDN 뒤 오리진 보호(CDN IP 허용·클라이언트 인증서 확인)

HAProxy 는 2.8, Envoy 는 1.40.0 판으로 고정합니다. nginx.org 는 판을 나눠 두지 않아 최신 판을 봅니다.

### 다른 곳에 정본이 있는 주제

- Envoy 의 listener·route·cluster 구조와 정적 설정·xDS: [Envoy가 맡는 일과 Istio가 보태는 일](../../../08_cloud/book/istio-in-action/03-01.Envoy가%20맡는%20일과%20Istio가%20보태는%20일.md)
- filter chain 과 확장: [Envoy를 새로 빌드하지 않으려고 낸 네 개의 문](../../../08_cloud/book/istio-in-action/14-01.Envoy를%20새로%20빌드하지%20않으려고%20낸%20네%20개의%20문.md)
- xDS 동기화: [xDS 동기화 프로토콜](../../../08_cloud/docs/istio/02-01.xDS%20동기화%20프로토콜.md)
- Istio 의 timeout·재시도·outlier detection: [실패를 견디는 일을 프록시로 옮겼을 때](../../../08_cloud/book/istio-in-action/06-01.실패를%20견디는%20일을%20프록시로%20옮겼을%20때.md)
- Istio Gateway 의 TLS 종료·ext-authz: [Gateway·TLS 종료·ext-authz](../../../08_cloud/docs/istio/03-02.Gateway·TLS%20종료·ext-authz.md)
- rate limit 알고리즘과 동시성 제한: [처리율 제한기의 다섯 알고리즘](../../../03_architecture/book/system-design/04-01.처리율%20제한기는%20토큰%20버킷·누출%20버킷·고정%20윈도·이동%20윈도%20로그·이동%20윈도%20카운터로%20요청을%20센다.md), [Retry Storm 방지](../../../04_messaging/docs/error-handling/02-02.Retry%20Storm%20%EB%B0%A9%EC%A7%80%20%E2%80%94%20%EB%B0%B1%EC%98%A4%ED%94%84%20jitter%C2%B7%EB%8F%99%EC%8B%9C%EC%84%B1%20%EC%A0%9C%ED%95%9C%C2%B7%EC%84%9C%ED%82%B7.md)



## 1차 자료

> 공식 문서와 표준 RFC 규격입니다. HAProxy 매뉴얼은 2.8 판, Envoy 문서는 1.40.0 판으로 고정했고, nginx.org 문서는 판을 나눠 두지 않아 늘 최신 판을 가리킵니다.

### Nginx 공식 문서
- [Module ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html): `proxy_set_header`, `$proxy_add_x_forwarded_for`, `proxy_pass` 동작 규약
- [Module ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html): `keepalive`, `keepalive_timeout`, `max_conns`
- [Module ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html): `set_real_ip_from`, `real_ip_header`, `real_ip_recursive`
- [Module ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html): `client_max_body_size`, 시간 제한
- [Configuring HTTPS servers](https://nginx.org/en/docs/http/configuring_https_servers.html): SSL 인증서 체인 구성
- [Module ngx_stream_ssl_preread_module](https://nginx.org/en/docs/stream/ngx_stream_ssl_preread_module.html): `ssl_preread`, `$ssl_preread_server_name`, `$ssl_preread_protocol`
- [Module ngx_stream_core_module](https://nginx.org/en/docs/stream/ngx_stream_core_module.html): `preread_timeout`, `preread_buffer_size`

### HAProxy 공식 문서
- [HAProxy 2.8 Configuration Manual](https://docs.haproxy.org/2.8/configuration.html): `option forwardfor`, `http-request set-header`, `ssl_fc`, 건강 검사, 타임아웃 키워드, `tcp-request inspect-delay`

### Envoy 공식 문서
- [Life of a Request](https://www.envoyproxy.io/docs/envoy/v1.40.0/intro/life_of_a_request): 요청이 listener·filter chain·cluster 를 지나는 순서
- [Connection pooling](https://www.envoyproxy.io/docs/envoy/v1.40.0/intro/arch_overview/upstream/connection_pooling) · [How do I configure timeouts?](https://www.envoyproxy.io/docs/envoy/v1.40.0/faq/configuration/timeouts): 업스트림 연결 풀과 `idle_timeout`·라우트 기한
- [TLS Inspector](https://www.envoyproxy.io/docs/envoy/v1.40.0/configuration/listeners/listener_filters/tls_inspector) · [HTTP Inspector](https://www.envoyproxy.io/docs/envoy/v1.40.0/configuration/listeners/listener_filters/http_inspector) · [listener.proto](https://www.envoyproxy.io/docs/envoy/v1.40.0/api-v3/config/listener/v3/listener.proto): 초기 바이트 감지 리스너 필터와 `listener_filters_timeout`

### 프로토콜·서비스 메시 공식 문서
- [Istio 1.32 Application Requirements](https://istio.io/v1.32/docs/ops/deployment/application-requirements/) · [Protocol Selection](https://istio.io/v1.32/docs/ops/configuration/traffic-management/protocol-selection/): Server-First 프로토콜, `PERMISSIVE` mTLS, `appProtocol`·포트명 선언
- [MySQL 8.4 Connection Phase](https://dev.mysql.com/doc/dev/mysql-server/latest/page_protocol_connection_phase.html) · [Lost Connection (ERROR 2013)](https://dev.mysql.com/doc/refman/8.4/en/error-lost-connection.html): 초기 핸드셰이크 패킷과 `ERROR 2013` 진단
- [MariaDB Connecting](https://mariadb.com/docs/server/reference/clientserver-protocol/1-connecting/connection): 서버 우선 Initial Handshake Packet
- [PostgreSQL Frontend/Backend Protocol](https://www.postgresql.org/docs/current/protocol-flow.html): `StartupMessage`·`SSLRequest` 시작 흐름

### 인터넷 표준 규약 (RFC)
- [RFC 959: File Transfer Protocol (FTP)](https://www.rfc-editor.org/rfc/rfc959): §5.4 서버 `220` 인사말 규약
- [RFC 4253: SSH Transport Layer Protocol](https://www.rfc-editor.org/rfc/rfc4253): §4.2 양쪽 식별 문자열 동시 송신 규약
- [RFC 5321: Simple Mail Transfer Protocol (SMTP)](https://www.rfc-editor.org/rfc/rfc5321): §3.1 서버 `220` 인사말과 세션 개시
- [RFC 7239: Forwarded HTTP Extension](https://www.rfc-editor.org/rfc/rfc7239): 프록시 경로 상의 전달 정보 표준 규격 및 신뢰 모델
- [RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc8446): §2 `ClientHello` 개시 및 §4.4.2 Certificate 체인 순서 규약
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110): 게이트웨이 및 프록시 상태 코드(502 Bad Gateway, 504 Gateway Timeout 등)
- [RFC 9112: HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112) · [RFC 9113: HTTP/2](https://www.rfc-editor.org/rfc/rfc9113): 클라이언트 요청 줄 및 §3.4 연결 프리페이스
- [RFC 9293: Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293): §3.5 3-way handshake 연결 수립



## 관련 문서

> 프록시와 연계되는 네트워크 및 상위 문서입니다.

- [02_os/ MOC](../../README.md) — OS 공통 기반 및 네트워크
- [OS 학습 로드맵](../../os-keywords.md) — 네트워크 계층 및 소켓 통신
- [npg-lab 프로젝트 인덱스](../../project/npg-lab/README.md) — 리버스 프록시 구현·장애 리허설과 ADR
- [Ingress와 Service Mesh — L7의 두 층](../../../08_cloud/book/networking-and-kubernetes/05-03.Ingress와%20Service%20Mesh%20—%20L7의%20두%20층.md) — 인그레스 컨트롤러와 L7 프록시
