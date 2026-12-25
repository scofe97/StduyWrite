---
title: 06_observability MOC
tags: [moc, observability, grafana, tempo, loki, opentelemetry]
status: published
related:
  - observability-keywords.md
  - docs/README.md
updated: 2026-12-25
---

# 06_observability

> 로깅·메트릭·트레이싱 세 축과 Grafana LGTM 스택, OpenTelemetry·Exporter·장애 관리 운영 문서를 모읍니다.



## 경계 기준

Alert 룰 설계와 SLO는 본 디렉토리에 속합니다. 같은 룰을 CI/CD 파이프라인에서 배포·검증하는 절차는 `07_devops/`로 갑니다.

신호 4단계 모델·PromQL·LogQL 기본은 [`docs/foundations/`](docs/foundations/README.md)와 [`docs/lgtm/`](docs/lgtm/README.md)에 둡니다. OpenTelemetry 운영은 `docs/opentelemetry/`, Tempo·Loki·Mimir·Alloy 설정은 `docs/lgtm/`에 속합니다. 오브젝트 스토리지 자체는 [`../05_data/`](../05_data/README.md)로 갑니다.



## 키워드

### observability-keywords.md

키워드 파일: [observability-keywords.md](observability-keywords.md)

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · 관측 가능성의 자리 | 5편 | 구조화 이벤트가 기본 단위 |
| 2단계 · 계측 | 8편 | — |
| 3단계 · 지표와 PromQL | 8편 | 집계 연산자 · 이항 연산자 · 함수 |
| 4단계 · 로그와 트레이스 | 12편 | — |
| 5단계 · 알림과 SLO | 10편 | — |
| 6단계 · 확장과 운영 | 8편 | — |
| 7단계 · 플랫폼 | 12편 | — |



## 하위 폴더·문서 목록

### docs — 개념 노트

공식 문서·1차 자료 기반 관측 운영 노트 전체 지도는 [docs/README.md](docs/README.md)(7개 폴더 총 21편)에서 확인합니다.

- [docs/audit/](docs/audit/README.md) — 감사 로그 수집·불변 보존·이상 탐지 경보 파이프라인 1편을 다룹니다.
  - [01-01.감사 로그 수집·불변 보존·이상 탐지 경보 파이프라인.md](docs/audit/01-01.감사%20로그%20수집·불변%20보존·이상%20탐지%20경보%20파이프라인.md) — 4대 소스 정규화·WORM 적재·이상 경보
- [docs/exporters/](docs/exporters/README.md) — 데이터베이스·미들웨어 exporter와 합성 모니터링 프로브 운영 총 2편을 다룹니다.
  - [01-01.mysqld_exporter 수집 구조와 최소 권한.md](docs/exporters/01-01.mysqld_exporter%20수집%20구조와%20최소%20권한.md) — 멀티 타깃 `/probe` 연동, 최소 권한 계정·`.my.cnf`, 기본·선택 수집기 카디널리티 경계, 스크레이프 운영 가드
  - [02-01.Blackbox Exporter·합성 모니터링.md](docs/exporters/02-01.Blackbox%20Exporter·합성%20모니터링.md) — `/probe` 4종 모듈, 멀티 타깃 relabeling, 단계 지연·인증서 만료 알림
- [docs/foundations/](docs/foundations/README.md) — 관측 4단계 계층, 시그널 모델, SLO·Burn Rate 알림과 Logback 기초 총 4편을 다룹니다.
  - [01-01.관측 기술스택.md](docs/foundations/01-01.관측%20기술스택.md) — 신호 생산·수집·저장·시각화 4단계 모델
  - [01-02.시그널 모델 — Golden Signals, RED, USE.md](docs/foundations/01-02.시그널%20모델%20—%20Golden%20Signals,%20RED,%20USE.md) — 서비스·자원별 핵심 지표 선정과 카디널리티 경계
  - [01-03.SLO와 알림 — Error Budget, Burn Rate.md](docs/foundations/01-03.SLO와%20알림%20—%20Error%20Budget,%20Burn%20Rate.md) — burn rate 이론과 알림 룰 SSOT를 정리합니다. 요청·윈도우 기반 SLO와 Sloth·Pyrra 자동 생성은 정독 노트 [13-01](book/mastering_prometheus/13-01.SLO%20를%20Prometheus%20로%20정의하고%20알림하기%20—%20요청·윈도우%20기반과%20Sloth·Pyrra.md)에서 다룹니다.
  - [02-01.Logback 기초.md](docs/foundations/02-01.Logback%20기초.md) — SLF4J 관계·4대 구성요소·패턴·root=OFF·EvaluatorFilter·MDC (로그 신호 생산 계층)
- [docs/incident-management/](docs/incident-management/README.md) — 장애 대응 SOP·런북·포스트모템과 메트릭·로그 상관 분석·AI 보조 RCA 총 4편을 다룹니다.
  - [01-01.장애 대응 SOP.md](docs/incident-management/01-01.장애%20대응%20SOP.md) — 탐지·분류·원인 분석·복구·보고 표준 절차
  - [01-02.런북.md](docs/incident-management/01-02.런북.md) — 알림별 실행 절차 작성과 점검 기준
  - [01-03.포스트모템.md](docs/incident-management/01-03.포스트모템.md) — 사고 회고와 후속 조치 마감
  - [02-01.메트릭·로그 상관 분석과 AI 보조 RCA.md](docs/incident-management/02-01.메트릭·로그%20상관%20분석과%20AI%20보조%20RCA.md) — `node_exporter`·Loki 라벨 조인, 시간축 교차 조사, MCP 읽기 전용 AI 보조 RCA
- [docs/lgtm/](docs/lgtm/README.md) — Grafana LGTM 스택 수집·계측 2편, 저장 백엔드 3편, 시각화·K8s 통합 배포 2편, 총 7편을 다룹니다.
  - [01-01.Grafana Alloy.md](docs/lgtm/01-01.Grafana%20Alloy.md) — OTel Collector 기반 통합 수집기. 2026-03-02 지원이 끝난 Promtail 과의 차이도 다룹니다
  - [01-02.Grafana Beyla.md](docs/lgtm/01-02.Grafana%20Beyla.md) — eBPF 기반 자동 계측
  - [02-01.Grafana Loki.md](docs/lgtm/02-01.Grafana%20Loki.md) — 라벨 기반 로그 저장소
  - [02-02.Grafana Tempo.md](docs/lgtm/02-02.Grafana%20Tempo.md) — 분산 trace 백엔드
  - [02-03.Grafana Mimir.md](docs/lgtm/02-03.Grafana%20Mimir.md) — 분산 메트릭 스토리지
  - [03-01.Grafana Core.md](docs/lgtm/03-01.Grafana%20Core.md) — 시각화 계층, datasource 모델
  - [03-02.LGTM K8s 통합 배포.md](docs/lgtm/03-02.LGTM%20K8s%20통합%20배포.md) — Kubernetes 환경 LGTM 통합 배포 순서와 신호 연결
- [docs/opentelemetry/](docs/opentelemetry/README.md) — Kubernetes OTel 자동계측과 Collector 샘플링·운영 가드 1편을 다룹니다.
  - [01-01.OTel Operator 자동계측·Collector 샘플링.md](docs/opentelemetry/01-01.OTel%20Operator%20자동계측·Collector%20샘플링.md) — CRD 주입, 2티어 Tail 샘플링, `memory_limiter` 보호 가드
- [docs/platform/](docs/platform/README.md) — 상용 통합 관측 SaaS와 오픈소스 스택 비교, 메타 모니터링·관측 경로 분리 총 2편을 다룹니다.
  - [01-01.Datadog·LGTM 통합 관측 비교.md](docs/platform/01-01.Datadog·LGTM%20통합%20관측%20비교.md) — 수집·상관 구조, 4대 과금 축, 비용 통제와 OTel 이중 전송
  - [02-01.메타 모니터링·Dead Man's Switch와 관측 경로 분리.md](docs/platform/02-01.메타%20모니터링·Dead%20Man%27s%20Switch와%20관측%20경로%20분리.md) — 동반 장애 5대 의존 축 분리, `Watchdog`·외부 Dead Man's Switch, 자체 감시 지표와 차단 훈련

### 단행본 정독

- [book/mastering_prometheus/](book/mastering_prometheus/README.md) — *Mastering Prometheus*(Packt) 24편(15개 장 본문 22편 + 용어집·치트시트 2편)입니다. Thanos·VictoriaMetrics, promtool·Pint CI, Sloth·Pyrra, OTel 통합을 다룹니다.
- [book/observability_with_grafana/](book/observability_with_grafana/README.md) — *Observability with Grafana*(Packt) 12편(1~12장)입니다. LGTM 스택과 계측·LogQL·TraceQL·대시보드·사고 관리·IaC·플랫폼·RUM을 다룹니다.
- [book/dgos_opensearch/](book/dgos_opensearch/README.md) — *The Definitive Guide to OpenSearch*(O'Reilly) 14편(전권)입니다. 역색인 검색·로그 분석 엔진의 색인·쿼리·집계·보안·모니터링·스케일링을 다룹니다.



## 관측 저장소 심화

> LGTM 스택(Mimir·Loki)이 메트릭·로그를 저장하는 한 가지 답이라면, 같은 문제를 다른 방식으로 푸는 저장 계층이 현장에 흔합니다. Prometheus 원본 생태계의 장기저장(Thanos)과 역색인 기반 로그 검색(OpenSearch)을 LGTM 대비 관점으로 익힙니다.

- **Thanos** — ✅ *작성됨.* 단일 노드 보존과 수평 확장 부재를 메우는 장기보존·글로벌 쿼리·다운샘플링 계층입니다. Mimir([02-03](docs/lgtm/02-03.Grafana%20Mimir.md))와 같은 문제를 푸는 다른 해법이라 나란히 비교하면 좋습니다. 장기 데이터는 오브젝트 스토리지(S3·MinIO 등, [`05_data`](../05_data/README.md))에 저장합니다.
  - 정독 노트: 저장 경로 [10-01](book/mastering_prometheus/10-01.Thanos%20저장%20경로%20—%20Sidecar·Compactor·Store.md) · 쿼리 경로 [10-02](book/mastering_prometheus/10-02.Thanos%20쿼리%20경로%20—%20Query·Query%20Frontend·Ruler·Receiver.md) · Mimir·VictoriaMetrics 대조 [09-02](book/mastering_prometheus/09-02.VictoriaMetrics%20와%20Grafana%20Mimir.md)
- **OpenSearch** — ✅ *작성됨.* 역색인 기반 로그·검색 분석 엔진(Elasticsearch 포크)입니다. Loki([02-01](docs/lgtm/02-01.Grafana%20Loki.md))가 라벨 기반 최소 인덱싱이라면 OpenSearch는 전문(full-text) 역색인입니다. 저장 비용과 쿼리 표현력의 트레이드오프가 정반대라는 점이 대비 포인트입니다.
  - 정독 노트: [dgos_opensearch MOC](book/dgos_opensearch/README.md) (14개 장 전권) · 색인 [04-01](book/dgos_opensearch/04-01.데이터%20색인%20—%20인덱스·매핑·애널라이저.md) · 분석·시각화 [07-01](book/dgos_opensearch/07-01.분석과%20시각화%20—%20집계·대시보드·관측성.md) · 모니터링·DR [13-01](book/dgos_opensearch/13-01.모니터링·백업·복구%20—%20지표·admission%20control·DR.md)

경계: 신호 4단계 모델·PromQL·LogQL 기본은 [`docs/foundations/`](docs/foundations/README.md)와 [`docs/lgtm/`](docs/lgtm/README.md)에 있습니다. 여기 범위는 비-LGTM 저장 계층(Thanos·OpenSearch)의 구조와 LGTM 대비만 다룹니다. 오브젝트 스토리지 자체는 [`../05_data/`](../05_data/README.md)로 갑니다.



## 예정 주제 — 플랫폼 운영 신호

> 플랫폼 엔지니어링에서 이 카테고리가 맡는 몫입니다. 키워드는 [observability-keywords.md](observability-keywords.md) 1단계(RED·USE), 5단계(Toil), 7단계(GPU 지표)에 있습니다.

RED·USE 는 [01-02.시그널 모델](docs/foundations/01-02.시그널%20모델%20—%20Golden%20Signals,%20RED,%20USE.md) 이 이미 다룹니다.

- `book/{슬러그}/` — 《Site Reliability Engineering》을 정독하면 여기에 둡니다. Toil·SLO·포스트모템 행의 책 열이 이 책을 가리킵니다.
- `docs/gpu-telemetry/` — DCGM Exporter 로 GPU 사용률과 메모리를 Prometheus 에 모으는 노트입니다. Exporter 는 GPU 노드마다 DaemonSet 으로 뜹니다. 모델 서빙의 확장 판단은 [`10_AI/`](../10_AI/README.md) 9단계가 맡고, 여기는 신호를 모으는 데까지입니다.



## 장애 관리

> 알림이 울린 뒤에 누가 무엇을 판단하고, 그 기록을 어떻게 후속 조치로 닫는지 배울 자리입니다.

본문 4편(`01-01`~`01-03`, `02-01`)이 작성돼 있습니다. 앞 세 편은 대응 절차·양식이고, `02-01` 은 메트릭·로그 상관 분석과 AI 보조 RCA 를 다룹니다.

| 자리 | 범위 | 작성된 문서 (4편) |
|---|---|---|
| [`docs/incident-management/`](docs/incident-management/README.md) | 탐지·대응·복구·회고의 전 주기(온콜·런북·SOP·포스트모템)와 메트릭·로그 상관 분석·AI 보조 RCA | `01-01.장애 대응 SOP.md` → `01-02.런북.md` → `01-03.포스트모템.md` → `02-01.메트릭·로그 상관 분석과 AI 보조 RCA.md` |

경계는 이렇습니다.

- 알림 룰과 SLO 이론: [`docs/foundations/`](docs/foundations/README.md) 에 두고 여기서는 링크합니다.
- 변경 관리(등급·승인·사후 확인): [`07_devops/docs/governance/`](../07_devops/docs/governance/README.md) 가 맡습니다.
- 개별 장애 사례: 최상위 [`troubleshooting/`](../troubleshooting/README.md) 에 둡니다.
- 런북 자동화: [`10_AI/`](../10_AI/README.md) 몫이며 런북 작성법은 다시 쓰지 않습니다.
- 사내 사례와 사내 양식: 넣지 않고 일반 양식만 씁니다.

## 보강 후보 — troubleshooting 사례에서 온 개념

> troubleshooting 사례를 정리하다 나왔지만 이 폴더에 아직 설명이 없는 개념입니다. 문서를 쓰면 행을 지우고 사례 쪽에서 그 문서로 링크합니다.

| 개념 | 나온 사례 | 들어갈 자리 | 상태 |
|---|---|---|---|
| — | — | — | 현재 남은 보강 후보 없음 |
