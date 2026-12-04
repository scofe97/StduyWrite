---
title: 08_cloud/docs/istio — Istio 공식문서 정독
tags: [moc, istio, service-mesh, official-docs]
status: final
related:
  - ../README.md
  - ../../README.md
  - ../../book/istio-in-action/README.md
updated: 2026-12-04
---

# Istio 공식문서 정독

---

> istio.io 공식문서를 1차 자료로 삼아 궁금한 주제만 한 편씩 파고드는 자리입니다. 전체 개념을 순서대로 훑는 일은 [book/istio-in-action/](../../book/istio-in-action/README.md)의 정독 노트가 맡습니다.

## 폴더 규칙

> 문서는 폴더 바로 아래에 두고, 주제 묶음과 편 순서에 따라 `NN-MM.` 번호를 붙입니다.

파일 이름은 `{묶음}-{편}.{제목}.md` 꼴로 짓습니다. 묶음은 `01` 데이터 플레인, `02` 컨트롤 플레인, `03` 트래픽 관리, `04` 확장 네 갈래입니다. `05` 보안, `06` 관측성, `07` 운영·진단은 아직 문서가 없는 후보 묶음입니다. 다루는 대상이 둘 이상이면 `와/과` 대신 `·` 로 잇고, 제목의 ` — ` 부제는 파일명에서 뺍니다.

도식과 생성기는 문서 옆의 `_assets/` 와 `_assets/_gen/` 에 둡니다. 이름은 문서 번호와 맞춰 `_assets/{문서번호}.{주제}.svg`, `_assets/_gen/gen-{문서번호}.{주제}.py` 로 짓습니다. 도식 센서(`dd-verify-all.sh`)가 문서 앞머리 번호로 같은 폴더의 자산을 찾기 때문입니다.

공식 문서의 어느 페이지를 읽었는지는 프론트매터 `source` 가 맡습니다. 작성한 문서의 istio.io 주소에는 읽은 판을 `/v1.32/` 처럼 박고, 아직 쓰지 않은 주제 후보 표는 `/latest/` 주소를 둡니다.



## 문서 목록

> 01~04 묶음은 작성된 편과 아직 쓰지 않은 공식문서 후보를, 05~07 묶음은 후보만 모았습니다. 정독 노트(`book/istio-in-action`)가 이미 깊게 다룬 주제는 해당 편으로 링크합니다.

### 01 데이터 플레인

파드 안 사이드카의 가로채기·시동·종료 순서와 Ambient 데이터 플레인(노드별 `ztunnel`, 네임스페이스·서비스 단위 `waypoint`)을 다룹니다.

| 제목 | 한 줄 소개 |
|------|-----------|
| [01-01. 사이드카 트래픽 가로채기와 iptables 체인](01-01.%EC%82%AC%EC%9D%B4%EB%93%9C%EC%B9%B4%20%ED%8A%B8%EB%9E%98%ED%94%BD%20%EA%B0%80%EB%A1%9C%EC%B1%84%EA%B8%B0%C2%B7iptables%20%EC%B2%B4%EC%9D%B8.md) | 파드를 드나드는 트래픽이 어느 iptables 체인을 지나 Envoy 15001·15006 에 닿는지, 무엇이 예외인지 봅니다. |
| [01-02. 사이드카 시동·종료 순서](01-02.%EC%82%AC%EC%9D%B4%EB%93%9C%EC%B9%B4%20%EC%8B%9C%EB%8F%99%C2%B7%EC%A2%85%EB%A3%8C%20%EC%88%9C%EC%84%9C.md) | `holdApplicationUntilProxyStarts`·네이티브 사이드카·`terminationDrainDuration` 으로 앱과 프록시의 순서를 맞추는 법을 봅니다. |
| [01-03. Ambient 모드와 ztunnel·waypoint](01-03.Ambient%20%EB%AA%A8%EB%93%9C%C2%B7ztunnel%C2%B7waypoint.md) | 사이드카 없이 L4 와 L7 을 두 층으로 나눈 데이터 플레인의 동작 원리와 ztunnel·waypoint 의 책임 경계를 봅니다. |

#### 아직 쓰지 않은 주제 후보

| 주제 | 공식문서 URL | 왜 이 묶음인가 |
|------|-------------|---------------|
| DNS 프록싱 (`istio-agent` 15053·자동 VIP 할당) | https://istio.io/latest/docs/ops/configuration/traffic-management/dns-proxy/ | 데이터 플레인이 파드 DNS 질의를 가로채 `ServiceEntry` 를 푸는 경로입니다. (VM 쪽 기초는 [book 13-01](../../book/istio-in-action/13-01.%EC%9E%90%EB%8F%99%EC%9C%BC%EB%A1%9C%20%EB%90%98%EB%8D%98%20%EC%9D%BC%EC%9D%B4%20%EB%AA%A9%EB%A1%9D%EC%9D%B4%20%EB%90%98%EC%96%B4%20%EB%82%98%ED%83%80%EB%82%9C%EB%8B%A4.md)에 있음) |
| 프로토콜 선택 (`appProtocol`·포트 명명·server-first) | https://istio.io/latest/docs/ops/configuration/traffic-management/protocol-selection/ | Envoy 리스너가 연결을 L4 로 넘길지 L7 필터로 열지를 데이터 플레인에서 정하는 기준입니다. |
| Istio CNI 노드 에이전트와 비특권 리디렉션 | https://istio.io/latest/docs/setup/additional-setup/cni/ | `istio-init` 의 특권을 빼고 노드 CNI 가 파드 네트워크 규칙을 거는 방식입니다. (개요는 [book 00-02](../../book/istio-in-action/00-02.%EB%B6%80%EB%A1%9D%20%E2%80%94%20%EC%82%AC%EC%9D%B4%EB%93%9C%EC%B9%B4%EB%A5%BC%20%EC%9D%B4%EB%A3%A8%EB%8A%94%20%EB%84%B7%EA%B3%BC%20VM%20%EC%9D%B4%20%EB%B0%9B%EB%8A%94%20%EB%8B%A4%EC%84%AF%20%ED%8C%8C%EC%9D%BC.md)에 있음) |
| 앱 헬스 체크 재작성 (kubelet 프로브와 mTLS) | https://istio.io/latest/docs/ops/configuration/mesh/app-health-check/ | STRICT mTLS 환경에서 kubelet 프로브를 `istio-agent` 가 가로채 앱으로 중계하는 동작입니다. |
| Waypoint 배치와 적용 범위 | https://istio.io/latest/docs/ambient/usage/waypoint/ | `01-03` 뒤 단계로 waypoint 를 서비스·파드에 붙이는 범위, 네임스페이스를 넘는 사용, waypoint 통과 강제를 다룹니다. |

### 02 컨트롤 플레인

`istiod` 가 쿠버네티스·Istio 리소스를 읽어 xDS 로 변환·동기화하고, 설정 스코프·리비전·인증서를 관리하는 과정을 다룹니다.

| 제목 | 한 줄 소개 |
|------|-----------|
| [02-01. xDS 동기화 프로토콜](02-01.xDS%20%EB%8F%99%EA%B8%B0%ED%99%94%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C.md) | Istio 리소스가 xDS 로 바뀌어 Envoy 에 닿고, ACK·NACK 로 받아들여지는 과정을 봅니다. |

#### 아직 쓰지 않은 주제 후보

| 주제 | 공식문서 URL | 왜 이 묶음인가 |
|------|-------------|---------------|
| 설정 스코프 (`exportTo`·`Sidecar`·네임스페이스 격리) | https://istio.io/latest/docs/ops/configuration/mesh/configuration-scoping/ | `istiod` 가 xDS 푸시 범위와 프록시 메모리를 줄이는 제어면 규칙입니다. (푸시 튜닝 기초는 [book 11-01](../../book/istio-in-action/11-01.%EC%BB%A8%ED%8A%B8%EB%A1%A4%20%ED%94%8C%EB%A0%88%EC%9D%B8%EC%9D%98%20%EC%84%B1%EB%8A%A5%EC%9D%80%20%EB%82%A1%EC%9D%80%20%EC%84%A4%EC%A0%95%EC%9D%98%20%EC%88%98%EB%AA%85%EC%9D%B4%EB%8B%A4.md)에 있음) |
| 카나리 업그레이드와 리비전 태그 (`istioctl tag`) | https://istio.io/latest/docs/setup/upgrade/canary/ | 여러 판의 `istiod` 를 함께 띄우고 네임스페이스 단위로 제어 평면을 전환·롤백하는 절차입니다. |
| 플러그인 CA 인증서 (`cacerts` 시크릿) | https://istio.io/latest/docs/tasks/security/cert-management/plugin-ca-cert/ | `istiod` 자체 서명 CA 대신 조직의 루트·중간 CA 인증서를 `cacerts` 로 꽂아 워크로드 인증서를 발급하는 구성입니다. |
| 배포 모델과 외부 컨트롤 플레인 | https://istio.io/latest/docs/ops/deployment/deployment-models/ | 단일·멀티 클러스터와 멀티 네트워크에서 `istiod` 와 게이트웨이를 배치하는 공식 기준입니다. (멀티 클러스터 기초는 [book 12-01](../../book/istio-in-action/12-01.%EA%B2%BD%EA%B3%84%EB%A5%BC%20%EC%A7%80%EC%9A%B0%EB%8A%94%20%EC%A0%84%EC%A0%9C%20%EC%85%8B%EA%B3%BC%20%EB%82%A8%EB%8A%94%20%ED%95%9C%20%EC%9E%90%EB%A6%AC.md)에 있음) |

### 03 트래픽 관리

클러스터 안팎의 L4·L7 경로 제어, 진입·이탈 게이트웨이, 장애 주입과 로드밸런싱 정책을 다룹니다.

| 제목 | 한 줄 소개 |
|------|-----------|
| [03-01. VirtualService 라우팅](03-01.VirtualService%20%EB%9D%BC%EC%9A%B0%ED%8C%85.md) | 라우트를 넘기는 `delegate`, 이기는 라우트를 정하는 매치 순서, 경로를 바꾸는 `rewrite` 와 `redirect` 를 봅니다. |
| [03-02. Gateway·TLS 종료·ext-authz](03-02.Gateway%C2%B7TLS%20%EC%A2%85%EB%A3%8C%C2%B7ext-authz.md) | 앞단 L4 패스스루와 Istio Gateway TLS 종료, `ext-authz` 외부 인증, `mesh` 게이트웨이, `excludeOutboundPorts` 예외를 봅니다. |

#### 아직 쓰지 않은 주제 후보

| 주제 | 공식문서 URL | 왜 이 묶음인가 |
|------|-------------|---------------|
| Kubernetes Gateway API 통합 (`HTTPRoute`·GAMMA) | https://istio.io/latest/docs/tasks/traffic-management/ingress/gateway-api/ | Istio 공식 차세대 트래픽 API 로, 진입 게이트웨이와 메시 내부 라우팅을 표준 리소스로 묶습니다. |
| 장애 주입 (`Fault Injection` — `delay`·`abort`) | https://istio.io/latest/docs/tasks/traffic-management/fault-injection/ | `VirtualService` 로 지연과 HTTP 오류를 주입해 앱의 복원력과 타임아웃 설정 오류를 시험합니다. 같은 `VirtualService` 에 재시도·타임아웃을 함께 두는 구성은 지원되지 않습니다. |
| Egress Gateway 와 외부 TLS Origination | https://istio.io/latest/docs/tasks/traffic-management/egress/egress-gateway/ | 메시 밖 트래픽을 전용 Egress Gateway 로 모아 감사·방화벽·외부 TLS 발신을 통제합니다. (`ServiceEntry` 기초는 [book 05-01](../../book/istio-in-action/05-01.%EC%9C%84%ED%97%98%EC%97%90%20%EB%85%B8%EC%B6%9C%EB%90%98%EB%8A%94%20%ED%8A%B8%EB%9E%98%ED%94%BD%EC%9D%84%20%EC%A4%84%EC%97%AC%20%EA%B0%80%EB%8A%94%20%EC%88%9C%EC%84%9C.md)에 있음) |
| 로컬리티 로드밸런싱 (`Locality Load Balancing`) | https://istio.io/latest/docs/tasks/traffic-management/locality-load-balancing/ | `DestinationRule` 이상치 감지와 결합해 같은 리전·존을 우선 호출하고 장애 시 인접 존으로 넘깁니다. |
| `DestinationRule` 회복탄력성 (타임아웃·재시도·서킷 브레이커) | https://istio.io/latest/docs/concepts/traffic-management/ | book 에 있음 — [book 06-01](../../book/istio-in-action/06-01.%EC%8B%A4%ED%8C%A8%EB%A5%BC%20%EA%B2%AC%EB%94%94%EB%8A%94%20%EC%9D%BC%EC%9D%84%20%ED%94%84%EB%A1%9D%EC%8B%9C%EB%A1%9C%20%EC%98%AE%EA%B2%BC%EC%9D%84%20%EB%95%8C.md) 이 커넥션 풀·이상치 감지를 이미 깊게 다룹니다. |

### 04 확장

기본 Istio API 로 모자란 프록시 동작을 Wasm 모듈, Envoy 필터 패치, 외부 인가·처리 서버 연동으로 넓히는 방법을 다룹니다.

| 제목 | 한 줄 소개 |
|------|-----------|
| [04-01. WasmPlugin 확장](04-01.WasmPlugin%20%ED%99%95%EC%9E%A5.md) | WasmPlugin 이 모듈을 받아 Envoy 필터 체인의 정해진 자리에 끼우는 과정과 필드를 봅니다. |

#### 아직 쓰지 않은 주제 후보

| 주제 | 공식문서 URL | 왜 이 묶음인가 |
|------|-------------|---------------|
| `EnvoyFilter` 패치 모델과 업그레이드 호환성 | https://istio.io/latest/docs/reference/config/networking/envoy-filter/ | Envoy xDS 설정을 직접 고치는 `applyTo`·`match`·`patch` 규칙과 `WasmPlugin` 대비 위험을 다룹니다. (비교 개요는 [book 14-01](../../book/istio-in-action/14-01.Envoy%EB%A5%BC%20%EC%83%88%EB%A1%9C%20%EB%B9%8C%EB%93%9C%ED%95%98%EC%A7%80%20%EC%95%8A%EC%9C%BC%EB%A0%A4%EA%B3%A0%20%EB%82%B8%20%EB%84%A4%20%EA%B0%9C%EC%9D%98%20%EB%AC%B8.md)에 있음) |
| Envoy Rate Limit 확장 (로컬·글로벌 속도 제한) | https://istio.io/latest/docs/tasks/policy-enforcement/rate-limit/ | `EnvoyFilter` 와 외부 Rate Limit 서비스로 요청 수 제한 필터를 프록시 체인에 꽂는 패턴입니다. |
| Extension Providers 와 `CUSTOM` 외부 인가 연동 | https://istio.io/latest/docs/tasks/security/authorization/authz-custom/ | `MeshConfig` 의 `extensionProviders` 로 외부 서버를 등록하고 정책에서 호출하는 확장 경계입니다. |
| `ProxyConfig` CRD (워크로드별 프록시 설정) | https://istio.io/latest/docs/reference/config/networking/proxy-config/ | 전역 `MeshConfig` 를 건드리지 않고 메시·네임스페이스·워크로드 단위로 `concurrency`·`environmentVariables`·프록시 이미지 종류를 정합니다. 필드는 동적으로 반영되지 않아 워크로드를 재시작해야 합니다. |

### 05 보안 (아직 문서 없음)

`PeerAuthentication`·`RequestAuthentication`·`AuthorizationPolicy` 로 mTLS, JWT 인증, 인가를 거는 방법을 묶습니다. 기초는 [book 09-01](../../book/istio-in-action/09-01.%EA%B1%B0%EC%9D%98%20%EC%95%88%EC%A0%84%ED%95%9C%20%EA%B8%B0%EB%B3%B8%EA%B0%92%EC%9D%84%20%EB%8B%AB%EC%95%84%20%EA%B0%80%EB%8A%94%20%EC%88%9C%EC%84%9C.md)이 맡고, 공식문서 편은 book 에 없는 `DRY-RUN`·Ambient 의 L4/L7 인가 분리를 다룹니다.

| 주제 | 공식문서 URL | 왜 이 묶음인가 |
|------|-------------|---------------|
| 보안 개념 (mTLS·인증·인가 모델) | https://istio.io/latest/docs/concepts/security/ | 신원·인증·인가가 어떤 구조로 맞물리는지 공식 정의로 먼저 잡는 자리입니다. |
| 인증 정책 (`PeerAuthentication`·`RequestAuthentication`) | https://istio.io/latest/docs/tasks/security/authentication/authn-policy/ | `STRICT` mTLS 를 메시·네임스페이스·워크로드 단위로 켜고 JWT 로 최종 사용자를 인증하는 실습입니다. |
| HTTP 트래픽 인가 (`AuthorizationPolicy`) | https://istio.io/latest/docs/tasks/security/authorization/authz-http/ | `ALLOW` 정책으로 HTTP 요청을 허용 범위 안으로 제한하는 방법입니다. |

### 06 관측성 (아직 문서 없음)

메트릭·액세스 로그·분산 트레이싱을 `Telemetry` API 로 선언해 설정하는 방법과 Envoy 통계를 다룹니다. [book 07-01](../../book/istio-in-action/07-01.%EB%AF%B8%EB%A6%AC%20%EC%A0%95%ED%95%98%EC%A7%80%20%EC%95%8A%EC%95%98%EB%8D%98%20%EA%B2%83%EC%9D%84%20%EB%82%98%EC%A4%91%EC%97%90%20%EC%84%B8%EB%A0%A4%EB%A9%B4.md)과 [book 08-01](../../book/istio-in-action/08-01.%EB%A9%94%EC%8B%9C%EA%B0%80%20%EC%A0%88%EB%B0%98%EA%B9%8C%EC%A7%80%EB%A7%8C%20%ED%95%B4%20%EC%A3%BC%EB%8A%94%20%EC%9D%BC.md)이 기초를 다루고, 공식문서 편은 `Telemetry` API 기준의 현재 설정 방식으로 갈립니다.

| 주제 | 공식문서 URL | 왜 이 묶음인가 |
|------|-------------|---------------|
| `Telemetry` API 개요 | https://istio.io/latest/docs/tasks/observability/telemetry/ | 메트릭·로그·트레이싱 설정이 메시·네임스페이스·워크로드로 상속되고 덮어써지는 구조의 출발점입니다. |
| 액세스 로그 설정 | https://istio.io/latest/docs/tasks/observability/logs/telemetry-api/ | 액세스 로그를 `Telemetry` 로 켜고 OpenTelemetry 공급자로 보내는 방법입니다. |
| 분산 트레이싱 설정 | https://istio.io/latest/docs/tasks/observability/distributed-tracing/telemetry-api/ | 추적 공급자를 등록하고 샘플링 비율과 태그를 `Telemetry` 로 정하는 방법입니다. |
| Envoy 통계 | https://istio.io/latest/docs/ops/configuration/telemetry/envoy-stats/ | Envoy 가 기록하는 통계를 파드에서 읽는 방법과 클러스터 통계 이름을 정하는 방법입니다. |

### 07 운영·진단 (아직 문서 없음)

`istioctl` 진단 명령, ControlZ, 성능 기준, 네트워크 장애 증상별 대응을 다룹니다. 사이드카 진단 기초는 [book 10-01](../../book/istio-in-action/10-01.%ED%94%84%EB%A1%9D%EC%8B%9C%EB%8A%94%20%EB%8B%A4%20%EC%95%8C%EA%B3%A0%20%EC%9E%88%EA%B3%A0%20%EC%82%AC%EB%9E%8C%EC%9D%80%20%EB%AA%BB%20%EC%9D%BD%EB%8A%94%EB%8B%A4.md)과 [book 00-04](../../book/istio-in-action/00-04.%EB%B6%80%EB%A1%9D%20%E2%80%94%20%ED%8F%AC%ED%8A%B8%20%EC%97%B4%EB%84%B7%EA%B3%BC%20%EB%94%94%EB%B2%84%EA%B7%B8%20%EC%97%94%EB%93%9C%ED%8F%AC%EC%9D%B8%ED%8A%B8%20%EC%A7%80%EB%8F%84.md)에 있고, 공식문서 편은 최신 명령과 성능 가이드로 갈립니다.

| 주제 | 공식문서 URL | 왜 이 묶음인가 |
|------|-------------|---------------|
| `istioctl analyze` | https://istio.io/latest/docs/ops/diagnostic-tools/istioctl-analyze/ | 라이브 클러스터나 로컬 파일의 Istio 설정 문제를 찾아 주는 도구입니다. |
| 프록시 설정 조회 (`proxy-config`) | https://istio.io/latest/docs/ops/diagnostic-tools/proxy-cmd/ | `proxy-status` 로 동기화 상태를, `proxy-config` 로 Envoy 가 받은 설정을 읽는 방법입니다. |
| ControlZ | https://istio.io/latest/docs/ops/diagnostic-tools/controlz/ | `istiod` 내부 상태를 브라우저나 REST 로 보고 조작하는 화면입니다. |
| 성능과 확장성 | https://istio.io/latest/docs/ops/deployment/performance-and-scalability/ | Istio 1.24 부하 시험에서 사이드카·waypoint·ztunnel 의 CPU·메모리 사용량과 지연을 공식 측정치로 봅니다. |
| 네트워크 장애 진단 | https://istio.io/latest/docs/ops/common-problems/network-issues/ | 자주 나는 네트워크 문제의 증상과 원인을 짚는 공식 문제 해결 목록입니다. |



## 관련 문서

> 이 폴더가 딛고 서거나 이어지는 이웃입니다.

- [08_cloud MOC](../README.md) — 클라우드 인프라 대분류 지도
- [Istio in Action 정독 인덱스](../../book/istio-in-action/README.md) — 사이드카 기반 Istio 기초 이론과 동작 원리 정독 노트
- [쿠버네티스 공식문서 정독](../kubernetes/README.md) — 파드 네트워킹과 노드 런타임 아키텍처
