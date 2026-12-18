---
title: 06_observability MOC
tags: [moc, observability, grafana, tempo, loki, opentelemetry, 305p]
status: published
related: []
updated: 2026-12-18
---

# 06_observability

> 로깅·메트릭·트레이싱 세 축과 Grafana LGTM 스택 운영 문서, 그리고 305P 실 운영기록을 모읍니다.



## 경계 기준

Alert 룰 설계와 SLO는 본 디렉토리에 속합니다. 같은 룰을 CI/CD 파이프라인에서 배포·검증하는 절차는 `07_devops/`로 갑니다.

신호 4단계 모델·PromQL·LogQL 기본은 [`01_Foundations/`](01_Foundations/)와 [`02_LGTMStack/`](02_LGTMStack/)에 둡니다. OpenTelemetry 자체 규격과 Tempo·Loki·Prometheus 설정은 `02_LGTMStack/`에 속합니다. 오브젝트 스토리지 자체는 [`../05_data/`](../05_data/README.md)로 갑니다.



## 키워드

### observability-keywords.md

키워드 파일: [observability-keywords.md](observability-keywords.md)

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · 관측 가능성의 자리 | 5편 | 구조화 이벤트가 기본 단위 |
| 2단계 · 계측 | 6편 | — |
| 3단계 · 지표와 PromQL | 8편 | 집계 연산자 · 이항 연산자 · 함수 |
| 4단계 · 로그와 트레이스 | 8편 | 트레이싱 배포 · 오버헤드 · 샘플링 |
| 5단계 · 알림과 SLO | 4편 | SLI · SLO · 에러 버짓 |
| 6단계 · 확장과 운영 | 7편 | — |
| 7단계 · 플랫폼 | 8편 | — |



## 하위 폴더·문서 목록

### 01_Foundations — 기초: 시그널과 SLO

- [01-01.모니터링.md](01_Foundations/01-01.모니터링.md) — 관측 스택 입문
- [01-02.관측 기술스택.md](01_Foundations/01-02.관측%20기술스택.md) — 신호 생산·수집·저장·시각화 4단계 모델
- [01-03.시그널 모델 — Golden Signals, RED, USE.md](01_Foundations/01-03.시그널%20모델%20—%20Golden%20Signals,%20RED,%20USE.md)
- [01-04.SLO와 알림 — Error Budget, Burn Rate.md](01_Foundations/01-04.SLO와%20알림%20—%20Error%20Budget,%20Burn%20Rate.md) — burn rate 이론과 알림 룰 SSOT를 정리합니다. 요청·윈도우 기반 SLO와 Sloth·Pyrra 자동 생성은 정독 노트 [13-01](book/mastering_prometheus/13-01.SLO%20를%20Prometheus%20로%20정의하고%20알림하기%20—%20요청·윈도우%20기반과%20Sloth·Pyrra.md)에서 다룹니다.
- [01-05.Logback 기초.md](01_Foundations/01-05.Logback%20기초.md) — SLF4J 관계·4대 구성요소·패턴·root=OFF·EvaluatorFilter·MDC (로그 신호 생산 계층)

### 02_LGTMStack — LGTM 컴포넌트

- [02-01.Grafana Core.md](02_LGTMStack/02-01.Grafana%20Core.md) — 시각화 계층, datasource 모델
- [02-02.Grafana Alloy.md](02_LGTMStack/02-02.Grafana%20Alloy.md) — OTel Collector 기반 통합 수집기. 2026-03-02 지원이 끝난 Promtail 과의 차이도 다룹니다
- [02-03.Grafana Loki.md](02_LGTMStack/02-03.Grafana%20Loki.md) — 라벨 기반 로그 저장소
- [02-04.Grafana Tempo.md](02_LGTMStack/02-04.Grafana%20Tempo.md) — 분산 trace 백엔드
- [02-05.Grafana Mimir.md](02_LGTMStack/02-05.Grafana%20Mimir.md) — 분산 메트릭 스토리지
- [02-06.Grafana Beyla.md](02_LGTMStack/02-06.Grafana%20Beyla.md) — eBPF 기반 자동 계측
- [02-07.LGTM K8s 통합 배포.md](02_LGTMStack/02-07.LGTM%20K8s%20통합%20배포.md)

### docs — 개념 노트

- [docs/exporters/](./docs/exporters/README.md) — 데이터베이스·미들웨어 Prometheus exporter 수집 구조, 최소 권한 계정, 고카디널리티 차단과 스크레이프 운영 가드를 다룹니다.
  - [01-01.mysqld_exporter 수집 구조와 최소 권한.md](./docs/exporters/01-01.mysqld_exporter%20수집%20구조와%20최소%20권한.md) — 멀티 타깃 `/probe` 연동, 최소 권한 계정·`.my.cnf`, 기본·선택 수집기 카디널리티 경계, 스크레이프 운영 가드
- [docs/incident-management/](docs/incident-management/README.md) — 장애 대응 SOP·런북·포스트모템과 메트릭·로그 상관 분석·AI 보조 RCA 총 4편을 다룹니다.
  - [01-01.장애 대응 SOP.md](docs/incident-management/01-01.장애%20대응%20SOP.md) — 탐지·분류·원인 분석·복구·보고 표준 절차
  - [01-02.런북.md](docs/incident-management/01-02.런북.md) — 알림별 실행 절차 작성과 점검 기준
  - [01-03.포스트모템.md](docs/incident-management/01-03.포스트모템.md) — 사고 회고와 후속 조치 마감
  - [01-04.메트릭·로그 상관 분석과 AI 보조 RCA.md](docs/incident-management/01-04.메트릭·로그%20상관%20분석과%20AI%20보조%20RCA.md) — `node_exporter`·Loki 라벨 조인, 시간축 교차 조사, MCP 읽기 전용 AI 보조 RCA

### 단행본 정독·기타 폴더

- [book/mastering_prometheus/](book/mastering_prometheus/README.md) — *Mastering Prometheus*(Packt) 단행본 정독 노트 20편(15개 장)입니다. Prometheus를 운영·확장(extend) 관점에서 훑습니다. Thanos·VictoriaMetrics 저장 계층, promtool·Pint CI 검증, Sloth·Pyrra SLO 도구, OTel 통합을 다룹니다. 각 편은 책 사실 대조와 실측 및 정오표 검증을 거쳤습니다. MOC는 [book/mastering_prometheus/README.md](book/mastering_prometheus/README.md)입니다.
- `LGTM/` — LGTM 스택 추가 자료 (TBD)
- `_practice/` — 코드 실습 자산 (LGTM lab PoC)



## 예정 주제 — 관측 저장소 심화 (TBD)

> LGTM 스택(Mimir·Loki)이 메트릭·로그를 저장하는 한 가지 답이라면, 같은 문제를 다른 방식으로 푸는 저장 계층이 현장에 흔합니다. Prometheus 원본 생태계의 장기저장(Thanos)과 역색인 기반 로그 검색(OpenSearch)을 LGTM 대비 관점으로 익힙니다.

- **Thanos** — ✅ *작성됨.* 단일 노드 보존과 수평 확장 부재를 메우는 장기보존·글로벌 쿼리·다운샘플링 계층입니다. Mimir([02-05](02_LGTMStack/02-05.Grafana%20Mimir.md))와 같은 문제를 푸는 다른 해법이라 나란히 비교하면 좋습니다. 장기 데이터의 저장 백엔드로 오브젝트 스토리지(→ `05_data`의 MinIO편)를 씁니다. (실환경 예시: CMP 3.0.4 dataplatform이 Prometheus→Thanos→MinIO 구성)
  - 정독 노트: 저장 경로 [10-01](book/mastering_prometheus/10-01.Thanos%20저장%20경로%20—%20Sidecar·Compactor·Store.md) · 쿼리 경로 [10-02](book/mastering_prometheus/10-02.Thanos%20쿼리%20경로%20—%20Query·Query%20Frontend·Ruler·Receiver.md) · Mimir·VictoriaMetrics 대조 [09-02](book/mastering_prometheus/09-02.VictoriaMetrics%20와%20Grafana%20Mimir.md)
- **OpenSearch** — 역색인 기반 로그·검색 분석 엔진(Elasticsearch 포크)입니다. Loki([02-03](02_LGTMStack/02-03.Grafana%20Loki.md))가 라벨 기반 최소 인덱싱이라면 OpenSearch는 전문(full-text) 역색인입니다. 저장 비용과 쿼리 표현력의 트레이드오프가 정반대라는 점이 대비 포인트입니다.

경계: 신호 4단계 모델·PromQL·LogQL 기본은 [`01_Foundations/`](01_Foundations/)와 [`02_LGTMStack/`](02_LGTMStack/)에 있습니다. 여기 예정 범위는 비-LGTM 저장 계층(Thanos·OpenSearch)의 구조와 LGTM 대비만 다룹니다. 오브젝트 스토리지 자체는 [`../05_data/`](../05_data/README.md)로 갑니다.



## 예정 주제 — 플랫폼 운영 신호

> 플랫폼 엔지니어링에서 이 카테고리가 맡는 몫입니다. 키워드는 [observability-keywords.md](observability-keywords.md) 1단계(RED·USE), 5단계(Toil), 7단계(GPU 지표)에 있습니다.

RED·USE 는 [01-03.시그널 모델](01_Foundations/01-03.%EC%8B%9C%EA%B7%B8%EB%84%90%20%EB%AA%A8%EB%8D%B8%20%E2%80%94%20Golden%20Signals%2C%20RED%2C%20USE.md) 이 이미 다룹니다.

- `book/{슬러그}/` — 《Site Reliability Engineering》을 정독하면 여기에 둡니다. Toil·SLO·포스트모템 행의 책 열이 이 책을 가리킵니다.
- `docs/gpu-telemetry/` — DCGM Exporter 로 GPU 사용률과 메모리를 Prometheus 에 모으는 노트입니다. Exporter 는 GPU 노드마다 DaemonSet 으로 뜹니다. 모델 서빙의 확장 판단은 [`10_AI/`](../10_AI/README.md) 9단계가 맡고, 여기는 신호를 모으는 데까지입니다.



## 장애 관리

> 알림이 울린 뒤에 누가 무엇을 판단하고, 그 기록을 어떻게 후속 조치로 닫는지 배울 자리입니다.

본문 4편(`01-01`~`01-04`)이 작성돼 있습니다. 네 편은 앞 편을 전제로 읽는 연재라 번호를 붙입니다.

| 자리 | 범위 | 작성된 문서 (4편) |
|---|---|---|
| [`docs/incident-management/`](docs/incident-management/README.md) | 탐지·대응·복구·회고의 전 주기(온콜·런북·SOP·포스트모템)와 메트릭·로그 상관 분석·AI 보조 RCA | `01-01.장애 대응 SOP.md` → `01-02.런북.md` → `01-03.포스트모템.md` → `01-04.메트릭·로그 상관 분석과 AI 보조 RCA.md` |

경계는 이렇습니다.

- 알림 룰과 SLO 이론: [`01_Foundations/`](01_Foundations/) 에 두고 여기서는 링크합니다.
- 변경 관리(등급·승인·사후 확인): [`07_devops/docs/governance/`](../07_devops/docs/governance/README.md) 가 맡습니다.
- 개별 장애 사례: 최상위 [`troubleshooting/`](../troubleshooting/README.md) 에 둡니다.
- 런북 자동화: [`10_AI/`](../10_AI/README.md) 몫이며 런북 작성법은 다시 쓰지 않습니다.
- 사내 사례와 사내 양식: 넣지 않고 일반 양식만 씁니다.

## 보강 후보 — troubleshooting 사례에서 온 개념

> troubleshooting 사례를 정리하다 나왔지만 이 폴더에 아직 설명이 없는 개념입니다. 문서를 쓰면 행을 지우고 사례 쪽에서 그 문서로 링크합니다.

| 개념 | 나온 사례 | 들어갈 자리 | 상태 |
|---|---|---|---|
| 모니터링 경로가 감시 대상과 자원을 공유하면 필요할 때 눈이 멂(관측 경로 분리) | [수거량에 비해 지나치게 긴 멈춤](../troubleshooting/01_language/2026-09-08_%EC%88%98%EA%B1%B0%EB%9F%89%EC%97%90%20%EB%B9%84%ED%95%B4%20%EC%A7%80%EB%82%98%EC%B9%98%EA%B2%8C%20%EA%B8%B4%20%EB%A9%88%EC%B6%A4.md) | 관측 시스템의 의존 분리(메타 모니터링) 문서 | 없음 |
