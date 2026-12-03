---
title: 02_os/docs/proxy — 프록시와 로드밸런서
tags: [moc, proxy, load-balancer, reverse-proxy, nginx, haproxy, official-docs]
status: draft
source:
  - https://nginx.org/en/docs/
  - https://docs.haproxy.org/2.8/configuration.html
related:
  - ../../README.md
  - ../../os-keywords.md
review:
  status: pending
updated: 2026-11-30
---

# 02_os/docs/proxy — 프록시와 로드밸런서
---
> 웹 서버이자 리버스 프록시인 Nginx 와 TCP·HTTP 프록시이자 로드밸런서인 HAProxy 는 인프라 앞단에서 같은 문제(헤더 전달, 타임아웃/버퍼링, 헬스체크, TLS 종료 및 인증서 체인)를 서로 다른 철학과 설정 모델로 해결합니다. 두 구현체를 나란히 놓고 비교할 때 설정 문법의 차이와 동작 메커니즘이 선명해집니다.

## 왜 주제 폴더로 묶는가

> docs 의 기본 규칙은 제품마다 폴더 하나지만 Nginx 와 HAProxy 는 인프라 경계에서 동일한 L7 리버스 프록시 역할을 분담하므로 나란히 비교할 때 원리가 가장 잘 드러납니다.

클라이언트와 백엔드 서버 사이에서 역방향 프록시가 수행하는 핵심 역할은 명확합니다. 클라이언트 식별 정보인 IP 와 프로토콜 및 호스트를 백엔드로 전달하는 일이 첫째입니다. 업스트림 연결 및 응답 기한을 관리하고 502·504 상태 코드를 생성하는 일이 둘째입니다. 여기에 백엔드 서버 건강 검사와 장애 격리, 그리고 TLS 핸드셰이크 종료와 인증서 체인 검증이 더해집니다.

Nginx 는 웹 서버의 설정 모델 위에서 프록시를 설정합니다. 지시어를 컨텍스트(http·server·location)에 적으며 하위 컨텍스트가 상위 정의를 물려받는 상속 규칙으로 동작합니다.

반면 HAProxy 는 프록시와 부하 분산 자체를 위한 설정 모델을 씁니다. 프런트엔드와 백엔드를 섹션으로 나누고 동작을 명시적인 규칙(`http-request`·`option`)으로 적습니다. 같은 네트워크 문제를 두 소프트웨어가 서로 다른 설정 어휘로 해결합니다. 그래서 제품별로 폴더를 쪼개기보다 주제 폴더 하나에서 나란히 다루는 편이 문제의 본질을 파악하기에 유리합니다.



## 문서 목록

> 01 번대는 Nginx 와 HAProxy 가 공통으로 다루는 프록시 핵심 메커니즘 연재입니다. 번호가 읽기 순서입니다.

02 번대는 쿠버네티스 환경에서 프록시가 놓이는 계층을 실측으로 정리한 연재입니다.

| 번호 | 제목 | 핵심 내용 | 주 1차 자료 |
|---|---|---|---|
| 01-01 | [proxy_set_header·option forwardfor](./01-01.proxy_set_header·option%20forwardfor.md) | 클라이언트 원래 정보(IP, 프로토콜, 호스트)를 전달하는 설정, 상속 단절 주의점, 다중 프록시 신뢰 경계(`set_real_ip_from`) | Nginx `ngx_http_proxy_module`·`ngx_http_realip_module`, HAProxy `option forwardfor`, RFC 7239 |
| 01-02 | [proxy_read_timeout·client_max_body_size·timeout server](./01-02.proxy_read_timeout·client_max_body_size·timeout%20server.md) | 502 와 504 가 갈리는 지점, 업스트림 연결·응답 기한 초과가 504 를 만드는 과정(HAProxy `sH`·`sC`), 요청 본문 크기와 전송 시간 제한(413·408) | Nginx `ngx_http_proxy_module`·`ngx_http_core_module`·`ngx_http_upstream.c`, HAProxy `timeout`, RFC 9110 |
| 01-03 | [Health Checks·max_fails](./01-03.Health%20Checks·max_fails.md) | 프록시가 백엔드를 UP·DOWN 으로 판정하는 규칙, HAProxy 능동 검사(`check`·`inter`·`rise`·`fall`·`option httpchk`)와 Nginx 수동 판정(`max_fails`·`fail_timeout`), 장애 감지 시점 비교 | HAProxy `check`·`inter`·`fall`·`rise`·`option httpchk`, Nginx `ngx_http_upstream_module` server 매개변수·`ngx_http_upstream_round_robin.c` |
| 01-04 | [SSL certificate chains·crt](./01-04.SSL%20certificate%20chains·crt.md) | 서버 인증서와 중간 인증서를 한 파일에 잇는 순서와 순서가 틀렸을 때 생기는 일, TLS Certificate 목록 순서 규약, Nginx 결합 파일과 키 불일치 오류, HAProxy `crt` PEM 구성, `openssl s_client -showcerts` 확인 | Nginx Configuring HTTPS servers, HAProxy `crt`, RFC 8446 §4.4.2, OpenSSL `s_client` |
| 02-01 | [계층 1 — API 로드밸런서](./02-01.api-loadbalancer.md) | API 서버 앞의 L4 로드밸런서, 직접 설치한 HAProxy 와 OpenShift static pod 의 관리 차이, api-server 주소를 푸는 세 방식 | kubeconfig 문서, keepalived, kubeadm HA considerations, kubespray ha-mode |
| 02-02 | [계층 2 — 진입 리버스 프록시](./02-02.ingress-reverse-proxy.md) | L4 와 L7 의 차이, Istio gateway 경로, OpenShift Router 관리 구조 | 라이브 실측, 관련 책 노트 |
| 02-03 | [계층 3 — 아웃바운드 격리](./02-03.outbound-isolation.md) | forward proxy 와 내부 미러, 레지스트리를 두는 위치 | 라이브 실측, 관련 책 노트 |
| 02-04 | [보충 — kubelet 기초](./02-04.kubelet-basics.md) | kubelet 의 입력과 출력, 노드 등록, kubeconfig 의 `server:` 칸 | kubelet·kubeadm·static pod·nodes·kubeconfig 문서 |



## 환경 비교 — 프록시가 가리키는 세 계층

> "프록시 서버" 한 단어가 세 환경에서 서로 다른 계층을 가리킵니다. 그래서 어느 계층인지부터 가르고, 계층마다 개념·설치·관리·설정을 따로 봅니다.

이 절은 다른 환경에 프록시를 세울 때 쓸 재사용 가이드입니다. 동시에 로드밸런서·리버스 프록시·아웃바운드 격리가 각각 무엇을 푸는지 배우기 위한 학습 노트입니다. 2026-11-06 에 세 클러스터를 `kubectl` 로, 환경 X·Y 바스티온을 SSH 읽기 전용으로 직접 확인했습니다. 그래서 여기 적힌 소프트웨어·포트·관리 방식은 추정이 아니라 실측입니다.

계층별 상세는 위 「문서 목록」의 02 번대 네 편에 나눠 두었습니다.

환경 이름은 02 번대에서 같은 뜻으로 씁니다. 환경 X·Y 는 직접 설치한 클러스터이고 환경 Z 는 OpenShift 클러스터입니다. 환경 W 는 api-server 주소를 견줄 때만 나오는 네 번째 클러스터입니다. IP·도메인·노드 이름·리소스 이름은 예시 값으로 바꿨습니다. 포트와 NodePort 번호도 80·443·6443 같은 알려진 기본값을 빼고 예시 값입니다.

세 계층은 요청이 지나는 위치가 다릅니다.

- 계층 1: 쿠버네티스 제어 평면(API 서버) 앞의 L4 로드밸런서
- 계층 2: 사용자 트래픽이 서비스로 들어가는 L7 진입 프록시
- 계층 3: 클러스터가 바깥으로 나갈 때의 아웃바운드 경로

세 계층의 위치와 트래픽 방향을 비교하면 다음과 같습니다.

![세 계층 트래픽 방향 지도](_assets/02-00.three-layers-map.svg)



### 가장 큰 갈림 — 자가구축 vs 플랫폼 관리

> 세 환경은 두 부류로 갈립니다. 누가 프록시를 설치하고 관리하느냐가 다릅니다.

![자가구축과 플랫폼 관리의 프록시 운영 비교](_assets/02-00.self-built-vs-platform.svg)

환경 X 와 환경 Y 는 사람이 직접 세운 클러스터이고, kubespray(안에서 kubeadm 을 씁니다)로 설치했을 가능성이 높습니다. 근거는 [02-01편](02-01.api-loadbalancer.md#kubespray-로-설치했을-가능성)에 있습니다. 그래서 API 로드밸런서를 사람이 깝니다. 클러스터 밖의 노드(환경 X 는 배스티온, 환경 Y 는 deploy)에 HAProxy 를 apt 로 설치하고 systemd 로 띄웁니다. 설정 파일 `/etc/haproxy/haproxy.cfg` 도 손으로 관리합니다.

환경 Z 는 OpenShift 4.20 입니다. 사용자가 로드밸런서를 따로 설치하지 않습니다. 클러스터 설치 과정이 마스터마다 HAProxy·keepalived 를 static pod 로 자동으로 깝니다. 오퍼레이터가 그 파드를 관리하므로, 사람이 설정 파일을 직접 고치지 않습니다.

이 차이가 세 계층 전체를 가릅니다. 자가구축은 "무엇을 어디에 깔지" 사람이 정하고, 플랫폼은 "설치가 알아서 깐 것"을 사람이 조회만 합니다. 그래서 같은 역할의 프록시라도 관리 지점이 노드의 systemd 냐, 클러스터 안 오퍼레이터냐로 갈립니다.

> 더 깊게: [static pod와 kubelet의 매니페스트 디렉토리 (kubernetes-in-action 17-01)](../../../08_cloud/book/kubernetes-in-action/17-01.DaemonSet%20기초%20—%20노드마다%20하나·node%20selector·업데이트.md#daemon-파드-검사--nodeaffinity)



### 세 계층 한눈 비교

> 계층마다 트래픽 방향·OSI 수준·보는 대상이 다릅니다. 환경별 구현과 관리 지점도 함께 봅니다.

같은 "프록시" 라도 계층마다 방향·보는 것·관리 지점이 다릅니다. 어느 한 계층만 봐서는 세 환경의 같은 꼴과 다른 꼴을 한자리에서 비교하기 어렵습니다.

| 구분 | 계층 1 API LB | 계층 2 진입 프록시 | 계층 3 아웃바운드 |
|------|--------------|-------------------|------------------|
| 방향 | 안으로(제어 평면) | 안으로(사용자) | 바깥으로 |
| OSI | L4(TCP) | L7(HTTP) | 격리 전략 |
| 보는 것 | 연결만 | Host·경로·TLS | 목적지 |
| 환경 Z | OpenShift static pod HAProxy+keepalived | OpenShift Router(Route) | 외부 VM 레지스트리 |
| 환경 X | 배스티온 systemd HAProxy | Istio gateway(NodePort) | 내부 미러(클러스터 안 Nexus·Harbor) |
| 환경 Y | deploy systemd HAProxy 2.8.5 | Istio gateway(NodePort) | 내부 미러(deploy Nexus) |

환경 X 와 환경 Y 는 계층 1·2 구현이 같은 꼴입니다. 바스티온/deploy 의 HAProxy 가 API(9443)와 서비스 진입(443)을 함께 받습니다. 서비스 진입은 다시 클러스터 안 Istio 로 넘깁니다. 환경 Z 만 OpenShift 라 두 계층 모두 플랫폼이 관리합니다.

> 더 깊게: [L4가 보는 것과 L7이 보는 것 (kubernetes-in-action 12-01)](../../../08_cloud/book/kubernetes-in-action/12-01.Ingress로%20여러%20서비스를%20한%20IP에%20노출하기.md#l4가-보는-것과-l7이-보는-것) · [L4가 고르는 단위 (networking-and-kubernetes 02-03)](../../../08_cloud/book/networking-and-kubernetes/02-03.iptables·IPVS·eBPF%20—%20kube-proxy를%20이해하는%20세%20기술.md#l4가-고르는-단위--연결-하나에-한-번)



### 다른 환경에 설치할 때 — 재사용 체크리스트

> 새 환경에 프록시를 세운다면 계층 순서로 묻습니다. 각 계층은 하나의 질문으로 갈립니다.

계층 1은 "마스터가 여럿인가"로 갈립니다. HA 라면 API 앞에 L4 로드밸런서가 필요합니다. kubeadm·kubespray 로 자가구축하면 바스티온에 HAProxy(`mode tcp`, `9443→6443`)를 두는 것이 가장 단순합니다. 운영 이중화는 keepalived VIP 나 kube-vip 로 더합니다. OpenShift 처럼 설치가 이 계층을 자동으로 까는 배포판이면 직접 세우지 않습니다.

계층 2는 "어떤 진입 프록시를 쓸 것인가"입니다. 단순 host·경로 라우팅이면 nginx ingress controller 로 충분합니다. 서비스 간 통신까지 관리하는 메시가 필요하면 Istio 를 씁니다. 온프렘이라 클라우드 LoadBalancer 가 없으면 NodePort 나 MetalLB 로 노출 방식을 먼저 정합니다.

계층 3은 "외부로 나갈 수 있는 망인가"입니다. 막힌 망이면 두 길 중 하나입니다. forward proxy 로 통제된 문을 두거나, 내부 미러(Nexus·Harbor)로 필요한 것을 안에 복제합니다. 폐쇄망 환경은 내부 미러를 자주 택합니다.

새 환경에 프록시를 세울 때 계층 순서로 판단하는 재사용 흐름은 다음과 같습니다.

![계층별 프록시 재사용 결정 흐름도](_assets/02-00.reuse-checklist.svg)

> 더 깊게: [온프레미스에는 LoadBalancer를 채울 주체가 없다 (kubernetes-in-action 12-01)](../../../08_cloud/book/kubernetes-in-action/12-01.Ingress로%20여러%20서비스를%20한%20IP에%20노출하기.md#그-로드밸런서는-누가-만드나) · [Ingress는 스펙이고 구현은 컨트롤러다 (networking-and-kubernetes 05-03)](../../../08_cloud/book/networking-and-kubernetes/05-03.Ingress와%20Service%20Mesh%20—%20L7의%20두%20층.md#1-ingress--스펙과-구현의-분리) · [자체 레지스트리 운영 (container-security 06-02)](../../../08_cloud/book/container-security/06-02.이미지%20공급망%20보안%20—%20빌드부터%20배포까지.md#자체-레지스트리-운영)



## 아직 안 쓴 주제

> 앞으로 쓸 후보입니다. 지금 연재는 Nginx 와 HAProxy 에 공통인 메커니즘만 다뤄서, HAProxy 설정 전체를 읽는 편이 없습니다.

- HAProxy 설정 구조 — `global`·`defaults`·`frontend`·`backend` 가 나눠 맡는 일
- HAProxy TCP 모드 — 쿠버네티스 API 서버(6443) 앞에 두는 L4 로드밸런싱



## 1차 자료

> 공식 문서와 표준 RFC 규격입니다. HAProxy 매뉴얼은 2.8 판으로 고정했고, nginx.org 문서는 판을 나눠 두지 않아 늘 최신 판을 가리킵니다.

### Nginx 공식 문서
- [Module ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html): `proxy_set_header`, `$proxy_add_x_forwarded_for`, `proxy_pass` 동작 규약
- [Module ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html): `set_real_ip_from`, `real_ip_header`, `real_ip_recursive`
- [Module ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html): `client_max_body_size`, 시간 제한
- [Configuring HTTPS servers](https://nginx.org/en/docs/http/configuring_https_servers.html): SSL 인증서 체인 구성

### HAProxy 공식 문서
- [HAProxy 2.8 Configuration Manual](https://docs.haproxy.org/2.8/configuration.html): `option forwardfor`, `http-request set-header`, `ssl_fc`, 건강 검사, 타임아웃 키워드

### 인터넷 표준 규약 (RFC)
- [RFC 7239: Forwarded HTTP Extension](https://www.rfc-editor.org/rfc/rfc7239): 프록시 경로 상의 전달 정보 표준 규격 및 신뢰 모델
- [RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc8446): §4.4.2 Certificate 메시지 내 체인 순서 규약
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110): 게이트웨이 및 프록시 상태 코드(502 Bad Gateway, 504 Gateway Timeout 등)



## 관련 문서

> 프록시와 연계되는 네트워크 및 상위 문서입니다.

- [02_os/ MOC](../../README.md) — OS 공통 기반 및 네트워크
- [OS 학습 로드맵](../../os-keywords.md) — 네트워크 계층 및 소켓 통신
- [Ingress와 Service Mesh — L7의 두 층](../../../08_cloud/book/networking-and-kubernetes/05-03.Ingress와%20Service%20Mesh%20—%20L7의%20두%20층.md) — 인그레스 컨트롤러와 L7 프록시
