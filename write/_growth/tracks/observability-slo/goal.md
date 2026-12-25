# 관측성(LGTM·OTel)·SLO

> [상위 방향](../../goal.md)을 DevOps·SRE·인프라 역량 강화 중기 2순위인 LGTM·OTel/Tempo 관측성과 SLI/SLO·경보 설계에 적용한다. 메트릭·로그 수집 사각지대와 오탐 튜닝 경험을 분산 추적(OTel/Tempo)과 SLO Error Budget 체계로 확장한다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/observability-slo/` 으로 이동



## 최종 목표

- Prometheus·Loki·Grafana Alloy·Tempo·Alertmanager(LGTM+OTel) 스택을 선언형으로 구축한다.
- 메트릭·로그(`trace_id`)·트레이스 3축 상관관계로 지연과 오류 원인을 추적한다.
- Multi-Window Multi-Burn-Rate SLO 와 `promtool test rules` CI 검증, `absent()` 메타 모니터링을 실측한다.
- 피크 실측 기반 Pod QoS(`requests/limits`) 전환과 오탐 알림 감소를 정량 전후 비교로 설명한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 (+7d) | - | GCP 1모듈 위에 LGTM(Prometheus·Loki·Grafana Alloy·Alertmanager)을 선언형으로 배포한다. 앱 NS `PodSecurity baseline` 유지·관측 NS 최소 권한 분리를 포함한 PSA 3단 NS 분리 GitOps 코드화(`sync-wave: "-1"`)와 Alloy RO rootfs `/tmp` `emptyDir` 분리를 구성하고 `emptyDir.sizeLimit` 설정·파드 재생성 시 WAL/positions 손실 대 영구 경로 트레이드오프를 확인한다. 수집기 0개 침묵 중단을 감지하는 3계층 메타 경보(`KubeDaemonSetNotScheduled`·`up == 0`·`absent()`)와 `Watchdog`(`vector(1)`) 외부 하트비트(Dead Man's Switch), Alertmanager HA gossip(9094) 중복 억제를 깨뜨리기 실험으로 검증하고 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다. |
| **G2** | 2주차 전반 (+11d) | - | OpenTelemetry Collector 와 Tempo 분산 추적 파이프라인을 연동한다. 샘플 앱 요청의 span p95 지연 분해와 Grafana Loki 로그↔Tempo `trace_id` 상관관계 대시보드를 JSON/Provisioning 코드로 완성한다. 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다. |
| **G3** | 2주차 후반~3주차 전반 (+16d) | - | SLI/SLO Multi-Window Multi-Burn-Rate `PrometheusRule` 과 `promtool test rules` CI 단위 테스트 게이트(음성 1·양성 2 픽스처)를 작성한다. Alertmanager `inhibit_rules`·라우팅을 검증하고 `limits` 부재·사이드카 혼입에 따른 메모리 분모 왜곡 오탐을 `cAdvisor` 컨테이너 필터(`container!=""`·`container!="POD"`)와 앱 경보에서 분리한 사이드카(`istio-proxy`) `85%` 전용 메모리 경보로 재현·해소해 실측한다. 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다. |
| **G4** | 3주차 후반 (+21d) | - | 피크 부하 실측(p95/p99) 기반으로 Pod `requests/limits` QoS 를 전환한다. 부하를 걸어 HPA 확장과 CPU throttling 을 함께 관측한다. 레지스트리 인증 실패·계정 잠금 급증을 선제 탐지하는 Loki 로그 경보(감사 로그 5대 시나리오 외 직접 작성·검증할 실습 산출물)를 구축한다. CI 빌드 큐 적체·빌드 실패율·빌드 파드 OOM 경보를 추가하고 튜닝 전후 오탐 알림 감소율을 정량 계측한다. 검증 직후 GCP 모듈을 즉시 `terraform destroy` 하고 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화·대조가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · LGTM 선언형 배포·PSA 분리·메타 모니터링 (G1)**
  - [docs/lgtm/03-02](../../../06_observability/docs/lgtm/03-02.LGTM%20K8s%20통합%20배포.md) — LGTM 스택 K8s 선언형 통합 배포
  - [docs/lgtm/01-01](../../../06_observability/docs/lgtm/01-01.Grafana%20Alloy.md) — Grafana Alloy 수집 파이프라인·권한 경계
  - [mastering_prometheus/02-01](../../../06_observability/book/mastering_prometheus/02-01.Prometheus%20배포%20—%20스택%20구성요소와%20Operator.md) — Prometheus Operator 와 `ServiceMonitor` 구성
  - [mastering_prometheus/04-01](../../../06_observability/book/mastering_prometheus/04-01.서비스%20디스커버리와%20relabeling.md) — 서비스 디스커버리·`up == 0`·relabeling
  - [security/02-01](../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity·securityContext·PSA.md) — `PodSecurity baseline`·RO rootfs·`securityContext` 분리
- **2단계 · OTel Collector·Tempo 분산 추적·3축 상관관계 (G2)**
  - [opentelemetry/01-01](../../../06_observability/docs/opentelemetry/01-01.OTel%20Operator%20자동계측·Collector%20샘플링.md) — OTel Collector 파이프라인·샘플링·자동계측
  - [docs/lgtm/02-02](../../../06_observability/docs/lgtm/02-02.Grafana%20Tempo.md) — Grafana Tempo 분산 추적 저장·조회
  - [observability_with_grafana/06-01](../../../06_observability/book/observability_with_grafana/06-01.Tempo%20와%20TraceQL%20—%20구조%20연산자·전파%20헤더·아키텍처.md) — TraceQL·`traceparent` 전파 헤더·지연 분해
  - [mastering_prometheus/14-01](../../../06_observability/book/mastering_prometheus/14-01.Prometheus%20와%20OpenTelemetry%20통합%20—%20규격·Collector·OTLP%20수신구.md) — Prometheus·OTel OTLP 연동 규격
  - [mastering_prometheus/15-01](../../../06_observability/book/mastering_prometheus/15-01.Prometheus%20너머%20—%20세%20신호를%20잇는%20관측%20가능성과%20exemplar.md) — 메트릭·로그·트레이스 3축 연결과 exemplar
  - [observability_with_grafana/08-01](../../../06_observability/book/observability_with_grafana/08-01.대시보드%20—%20목적%20정의·시각화%20선택·인지%20부하%20줄이기.md) — 대시보드 목적 정의·시각화 선택·인지 부하 줄이기
  - [observability_with_grafana/10-01](../../../06_observability/book/observability_with_grafana/10-01.코드형%20인프라%20—%20네%20층%20분할·Helm%20우선순위·Terraform%20관리.md) — 관측 수집·저장·시각화 프로비저닝·Helm 값 우선순위·대시보드/알림 코드화
- **3단계 · Multi-Window Burn-Rate SLO·`promtool` CI·오탐 해소 (G3)**
  - [docs/foundations/01-03](../../../06_observability/docs/foundations/01-03.SLO와%20알림%20—%20Error%20Budget,%20Burn%20Rate.md) — SLI/SLO·Error Budget·Multi-Window Burn Rate
  - [mastering_prometheus/13-01](../../../06_observability/book/mastering_prometheus/13-01.SLO%20를%20Prometheus%20로%20정의하고%20알림하기%20—%20요청·윈도우%20기반과%20Sloth·Pyrra.md) — Prometheus SLO `PrometheusRule` 구현
  - [mastering_prometheus/05-01](../../../06_observability/book/mastering_prometheus/05-01.Alertmanager%20—%20라우팅·그룹핑·억제·HA.md) — Alertmanager `inhibit_rules`·라우팅·그룹핑
  - [mastering_prometheus/05-02](../../../06_observability/book/mastering_prometheus/05-02.견고한%20알림과%20룰%20단위%20테스트.md) — 논리 연산자·`for` 기간·`_over_time`·`promtool test rules` 단위 테스트
  - [mastering_prometheus/12-01](../../../06_observability/book/mastering_prometheus/12-01.CI%20파이프라인으로%20Prometheus%20검증%20—%20promtool·amtool·Pint.md) — `promtool test rules`·`amtool` CI 검증 게이트
  - [operations/03-02](../../../08_cloud/docs/kubernetes/operations/03-02.자원%20모니터링%20파이프라인.md) — cAdvisor·kubelet 메트릭 엔드포인트·`workingSetBytes` 계측 경계
- **4단계 · 피크 기반 Pod QoS 전환·Loki 선제 경보·정량 검증 (G4)**
  - [observability_with_grafana/04-01](../../../06_observability/book/observability_with_grafana/04-01.Loki%20와%20LogQL%20—%20파이프라인·메트릭%20쿼리·아키텍처.md) — LogQL 파이프라인·로그 범위 집계·메트릭 쿼리
  - [audit/01-01](../../../06_observability/docs/audit/01-01.감사%20로그%20수집·불변%20보존·이상%20탐지%20경보%20파이프라인.md) — 감사 로그 이상 탐지 경보 파이프라인
  - [workloads/02-01](../../../08_cloud/docs/kubernetes/workloads/02-01.OOMKilled%20사례%20—%20Endowus%20Rebalance%20서비스.md) — `requests/limits` 와 OOMKilled 경계 사례
  - [workloads/02-02](../../../08_cloud/docs/kubernetes/workloads/02-02.Pod%20종료%20코드·Graceful%20Shutdown·비정상%20종료%20진단.md) — QoS 축출·비정상 종료 코드 진단

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1단계 기초·스택 비교 | [docs/foundations/01-02](../../../06_observability/docs/foundations/01-02.시그널%20모델%20—%20Golden%20Signals,%20RED,%20USE.md) · [docs/lgtm/03-01](../../../06_observability/docs/lgtm/03-01.Grafana%20Core.md) · [docs/lgtm/02-01](../../../06_observability/docs/lgtm/02-01.Grafana%20Loki.md) · [observability_with_grafana/07-01](../../../06_observability/book/observability_with_grafana/07-01.인프라%20관측%20—%20쿠버네티스%20수집기와%20클라우드%203사%20연결.md) · [platform/01-01](../../../06_observability/docs/platform/01-01.Datadog·LGTM%20통합%20관측%20비교.md) | 시그널 모델(RED/USE), Grafana/Loki 구조, LGTM 대 상용 스택 비교가 필요할 때 |
| 2단계 상관 분석·계측 | [observability_with_grafana/02-01](../../../06_observability/book/observability_with_grafana/02-01.계측%20—%20로그%20형식·메트릭%20타입·트레이싱%20프로토콜·인프라%20표준.md) · [observability_with_grafana/05-01](../../../06_observability/book/observability_with_grafana/05-01.메트릭%20—%20수집%20프로토콜·저장%20아키텍처·exemplar.md) · [incident-management/02-01](../../../06_observability/docs/incident-management/02-01.메트릭·로그%20상관%20분석과%20AI%20보조%20RCA.md) · [exporters/02-01](../../../06_observability/docs/exporters/02-01.Blackbox%20Exporter·합성%20모니터링.md) · [istio-in-action/07-01](../../../08_cloud/book/istio-in-action/07-01.미리%20정하지%20않았던%20것을%20나중에%20세려면.md) · [istio-in-action/08-01](../../../08_cloud/book/istio-in-action/08-01.메시가%20절반까지만%20해%20주는%20일.md) | 로그·트레이스 계측 규격, exemplar, 메트릭·로그 상관 RCA, 합성 프로브 기준, Envoy·`istiod` 메트릭·Prometheus 스크랩, 메시 분산 추적 헤더 전파 경계·Kiali 를 보강할 때 |
| 3단계 PromQL·사고 대응 | [mastering_prometheus/03-04](../../../06_observability/book/mastering_prometheus/03-04.PromQL%20기초.md) · [mastering_prometheus/07-01](../../../06_observability/book/mastering_prometheus/07-01.최적화와%20디버깅.md) · [observability_with_grafana/09-01](../../../06_observability/book/observability_with_grafana/09-01.사고%20관리%20—%20금은동%20지휘·SLI%20알림·IRM%20도구%20셋.md) · [incident-management/01-01](../../../06_observability/docs/incident-management/01-01.장애%20대응%20SOP.md) · [incident-management/01-02](../../../06_observability/docs/incident-management/01-02.런북.md) | PromQL 집계·디버깅, SLI 알림과 사고 대응 SOP·런북 연계를 확인할 때 |
| 4단계 보안·로그·장애 | [operations/03-01](../../../08_cloud/docs/kubernetes/operations/03-01.모니터링%20개요·트러블슈팅%20루틴.md) · [security/05-01](../../../08_cloud/docs/kubernetes/security/05-01.Audit%20Policy·감사%20로그와%20프록시·IAM%20추적%20경계.md) · [observability_with_grafana/11-01](../../../06_observability/book/observability_with_grafana/11-01.플랫폼%20설계%20—%20데이터%20아키텍처·수집%20참조%20구조·RBAC.md) · [dgos_opensearch/07-01](../../../06_observability/book/dgos_opensearch/07-01.분석과%20시각화%20—%20집계·대시보드·관측성.md) · [긴 로그 유실 수집기](../../../troubleshooting/02_os/2026-09-21_긴%20로그만%20간헐적으로%20사라지는%20수집기.md) · [힙은 평평한데 죽는 컨테이너](../../../troubleshooting/01_language/2026-09-14_힙은%20평평한데%20몇%20시간마다%20죽는%20컨테이너.md) | K8s 감사 로그 추적, Loki 대 OpenSearch 로그 관측 비교, 로그 수집기 유실·메모리 OOM 사례를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Google SRE Workbook Ch.5(Alerting on SLOs·Multi-Window Multi-Burn-Rate)
  - Prometheus Docs(Alerting Rules·PromQL Functions `absent()`·`promtool test rules`·Alertmanager `inhibit_rules`)
  - OpenTelemetry Spec(OTLP·W3C Trace Context `traceparent`·Collector)
  - Grafana Alloy · Grafana Loki(LogQL/Ruler) · Grafana Tempo(TraceQL) Docs
  - Kubernetes Docs(Pod Security Admission·Resource Management & QoS Classes)
- **실습 코드 저장소**
  - LGTM+OTel 선언형 설정·`PrometheusRule`·대시보드 JSON 은 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`platform/`·`charts/`·`scripts/`)에서 관리한다.
- **제외 범위**
  - 상용 APM(Datadog·New Relic) 유료 플랜 구축
  - 대규모 장기 메트릭 보존(Thanos/Mimir 멀티 리전 운영)



## 공부 방식

읽고 끝내지 않는다. DevOps·SRE 핵심 공백 해소와 면접 추가 질문 공세 방어를 위해 아래 5단 흐름과 비용·저장소 원칙을 지킨다.

- 예측 먼저 → 구축·관측 → 깨뜨리기 실험 → 증상 역색인 → 사흘 뒤 블라인드 드릴
- 단계별 3분 면접 구두 방어 및 이력서 시나리오 발전 포인트 메모
- 실습 환경·비용: GCP 1모듈 직렬(`apply→완주→destroy`, `pd-standard`, 월 ₩50,000 상한)로 고정비를 최소화한다. 검증을 마치면 즉시 `terraform destroy` 한다.
- 포트폴리오 관리: 선언형 스택 설정과 CI 검증 워크플로우는 `k8s-practice-manifest`(`platform/`·`scripts/`, 샘플 앱 계측은 `k8s-practice-app`)로 관리하고 `write/` 에는 개념·검증 기록만 둔다.



## 진행 상태 정본

- `write/_growth/tracks/observability-slo/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/observability-slo/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
