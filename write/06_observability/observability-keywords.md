---
title: 관측 가능성 개발 키워드
tags: [keywords, observability, monitoring, prometheus, grafana, opentelemetry, slo]
status: final
source:
  - ../06_observability/book/mastering_prometheus/README.md
  - ../06_observability/book/observability_with_grafana/README.md
related:
  - ../README.md
  - ../02_os/os-keywords.md
  - ../08_cloud/k8s-keywords.md
  - ../02_os/network-keywords.md
updated: 2026-12-25
---

# 관측 가능성 개발 키워드
---

> 관측 가능성 개발 키워드 표. 문서를 쓸 때 참고합니다.



## 1단계 · 관측 가능성의 자리

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 모니터링과 관측 가능성의 차이 | 필수 | [Prometheus의 자리](../06_observability/book/mastering_prometheus/01-01.%EA%B4%80%EC%B8%A1%20%EA%B0%80%EB%8A%A5%EC%84%B1%C2%B7%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%C2%B7Prometheus%EC%9D%98%20%EC%9E%90%EB%A6%AC.md) | Observability Engineering 1장 |
| 세 신호 — 지표 · 로그 · 트레이스 | 필수 | [Prometheus 너머](../06_observability/book/mastering_prometheus/15-01.Prometheus%20%EB%84%88%EB%A8%B8%20%E2%80%94%20%EC%84%B8%20%EC%8B%A0%ED%98%B8%EB%A5%BC%20%EC%9E%87%EB%8A%94%20%EA%B4%80%EC%B8%A1%20%EA%B0%80%EB%8A%A5%EC%84%B1%EA%B3%BC%20exemplar.md) | Mastering Prometheus 1·15장 |
| 구조화 이벤트가 기본 단위 | 필수 | | Observability Engineering 5·6장 |
| 고카디널리티와 질문 중심 사고 | 추천 | | Observability Engineering 8장 |
| Grafana 스택과 페르소나 · LGTM | 추천 | [Grafana 스택](../06_observability/book/observability_with_grafana/01-01.%EA%B4%80%EC%B8%A1%20%EA%B0%80%EB%8A%A5%EC%84%B1%EA%B3%BC%20Grafana%20%EC%8A%A4%ED%83%9D%20%E2%80%94%20%ED%8C%8C%EB%82%98%EB%A7%88%20%EC%9A%B4%ED%95%98%C2%B7%ED%8E%98%EB%A5%B4%EC%86%8C%EB%82%98%C2%B7LGTM.md) | Observability with Grafana 1장 |
| Metrics Server 와 시계열 DB 의 갈림 | 추천 | [자원 모니터링 파이프라인](../08_cloud/docs/kubernetes/operations/03-02.%EC%9E%90%EC%9B%90%20%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8.md) · [모니터링 개요·트러블슈팅 루틴](../08_cloud/docs/kubernetes/operations/03-01.%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%EA%B0%9C%EC%9A%94%C2%B7%ED%8A%B8%EB%9F%AC%EB%B8%94%EC%8A%88%ED%8C%85%20%EB%A3%A8%ED%8B%B4.md) | |
| SRE 가 보는 관측과 모니터링 | 추천 | | Site Reliability Engineering 8장 |
| 관측 가능성의 기원 | 선택 | | Observability Engineering 3장 |
| RED · USE 방법 — 서비스는 요청 · 오류 · 지연, 자원은 사용률 · 포화 · 오류 | 추천 | [시그널 모델](docs/foundations/01-02.시그널%20모델%20—%20Golden%20Signals,%20RED,%20USE.md) | Systems Performance 2장 |
| 용어를 먼저 고정하기 | 추천 | [Prometheus 용어집](../06_observability/book/mastering_prometheus/00-01.%EC%9A%A9%EC%96%B4%EC%A7%91.md) | |



## 2단계 · 계측

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 로그 형식 · 구조화 필드 · 민감정보 제거 | 필수 | [계측 표준](../06_observability/book/observability_with_grafana/02-01.%EA%B3%84%EC%B8%A1%20%E2%80%94%20%EB%A1%9C%EA%B7%B8%20%ED%98%95%EC%8B%9D%C2%B7%EB%A9%94%ED%8A%B8%EB%A6%AD%20%ED%83%80%EC%9E%85%C2%B7%ED%8A%B8%EB%A0%88%EC%9D%B4%EC%8B%B1%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C%C2%B7%EC%9D%B8%ED%94%84%EB%9D%BC%20%ED%91%9C%EC%A4%80.md) | Observability with Grafana 2장 |
| 로그 출력과 수집의 갈림 — 파일 회전 대 stdout · kubelet 의 로그 회전 · 노드 수집기 | 추천 | [로그 수집 경로](../07_devops/book/aic_ai-infra-claude/04-02.%EB%A1%9C%EA%B7%B8%EC%99%80%20%EC%95%8C%EB%A6%BC%20%E2%80%94%20Loki%C2%B7Fluent%20Bit%C2%B7PrometheusRule.md) · [컨테이너 로그·kubelet 로그 회전](../08_cloud/docs/kubernetes/operations/03-06.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%A1%9C%EA%B7%B8%C2%B7kubelet%20%EB%A1%9C%EA%B7%B8%20%ED%9A%8C%EC%A0%84.md) | Production Kubernetes 9장 |
| counter · gauge · histogram · summary | 필수 | [데이터 모델](../06_observability/book/mastering_prometheus/03-01.%EB%8D%B0%EC%9D%B4%ED%84%B0%20%EB%AA%A8%EB%8D%B8.md) | Prometheus Up & Running 3장 |
| exposition · exporter · 클라이언트 라이브러리 | 필수 | [mysqld_exporter 수집·권한](./docs/exporters/01-01.mysqld_exporter%20수집%20구조와%20최소%20권한.md) · [Node Exporter 해부](./book/mastering_prometheus/08-01.Node%20Exporter%20—%20exporter%20의%20해부와%20collector.md) | Prometheus Up & Running 4장 |
| 라벨 설계와 카디널리티 한계 | 필수 | [데이터 모델](../06_observability/book/mastering_prometheus/03-01.%EB%8D%B0%EC%9D%B4%ED%84%B0%20%EB%AA%A8%EB%8D%B8.md) | Prometheus Up & Running 5장 |
| OpenTelemetry 로 계측하기 | 필수 | [OTel Operator 자동계측·Collector 샘플링](docs/opentelemetry/01-01.OTel%20Operator%20자동계측·Collector%20샘플링.md) · [Prometheus와 OTel](../06_observability/book/mastering_prometheus/14-01.Prometheus%20%EC%99%80%20OpenTelemetry%20%ED%86%B5%ED%95%A9%20%E2%80%94%20%EA%B7%9C%EA%B2%A9%C2%B7Collector%C2%B7OTLP%20%EC%88%98%EC%8B%A0%EA%B5%AC.md) · [Grafana Beyla](docs/lgtm/01-02.Grafana%20Beyla.md) | Observability Engineering 7장 |
| 트레이싱 프로토콜 · 컨텍스트 전파 | 필수 | [계측 표준](../06_observability/book/observability_with_grafana/02-01.%EA%B3%84%EC%B8%A1%20%E2%80%94%20%EB%A1%9C%EA%B7%B8%20%ED%98%95%EC%8B%9D%C2%B7%EB%A9%94%ED%8A%B8%EB%A6%AD%20%ED%83%80%EC%9E%85%C2%B7%ED%8A%B8%EB%A0%88%EC%9D%B4%EC%8B%B1%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C%C2%B7%EC%9D%B8%ED%94%84%EB%9D%BC%20%ED%91%9C%EC%A4%80.md) | Distributed Tracing 2·3장 |
| 비동기 경계의 컨텍스트 전파 — 메시지 헤더에 싣기 · PRODUCER 와 CONSUMER span · `traceparent` | 추천 | [분산 추적·Baggage·라우팅 헤더](../04_messaging/docs/contract/03-01.분산%20추적·Baggage·라우팅%20헤더.md) | Distributed Tracing 3장 |
| 계측 모범 사례 | 추천 | | Distributed Tracing 4장 |
| 인프라 계측 표준 | 추천 | [계측 표준](../06_observability/book/observability_with_grafana/02-01.%EA%B3%84%EC%B8%A1%20%E2%80%94%20%EB%A1%9C%EA%B7%B8%20%ED%98%95%EC%8B%9D%C2%B7%EB%A9%94%ED%8A%B8%EB%A6%AD%20%ED%83%80%EC%9E%85%C2%B7%ED%8A%B8%EB%A0%88%EC%9D%B4%EC%8B%B1%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C%C2%B7%EC%9D%B8%ED%94%84%EB%9D%BC%20%ED%91%9C%EC%A4%80.md) | Observability with Grafana 2장 |
| 학습 환경 세우기 — OTel 데모 | 선택 | [학습 환경](../06_observability/book/observability_with_grafana/03-01.%ED%95%99%EC%8A%B5%20%ED%99%98%EA%B2%BD%20%E2%80%94%20Grafana%20Cloud%C2%B7OTel%20%EB%8D%B0%EB%AA%A8%C2%B7%EC%9E%90%EA%B2%A9%EC%A6%9D%EB%AA%85%EA%B3%BC%20%ED%8A%B8%EB%9F%AC%EB%B8%94%EC%8A%88%ED%8C%85.md) | Observability with Grafana 3장 |



## 3단계 · 지표와 PromQL

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Prometheus 데이터 모델 | 필수 | [데이터 모델](../06_observability/book/mastering_prometheus/03-01.%EB%8D%B0%EC%9D%B4%ED%84%B0%20%EB%AA%A8%EB%8D%B8.md) | Mastering Prometheus 3장 |
| TSDB 쓰기 경로 | 필수 | [TSDB 쓰기 경로](../06_observability/book/mastering_prometheus/03-02.TSDB%20%EC%93%B0%EA%B8%B0%20%EA%B2%BD%EB%A1%9C.md) | Mastering Prometheus 3장 |
| TSDB 저장 구조 — 블록 · WAL · 압축 | 필수 | [TSDB 저장 구조](../06_observability/book/mastering_prometheus/03-03.TSDB%20%EC%A0%80%EC%9E%A5%20%EA%B5%AC%EC%A1%B0.md) | Mastering Prometheus 3장 |
| PromQL 기초 | 필수 | [PromQL 기초](../06_observability/book/mastering_prometheus/03-04.PromQL%20%EA%B8%B0%EC%B4%88.md) | Prometheus Up & Running 13장 |
| 집계 연산자 · 이항 연산자 · 함수 | 필수 | | Prometheus Up & Running 14~16장 |
| range query · step · 시간 창 | 추천 | | Prometheus Up & Running 13장 |
| 레코딩 룰 | 추천 | [최적화와 디버깅 §4](../06_observability/book/mastering_prometheus/07-01.%EC%B5%9C%EC%A0%81%ED%99%94%EC%99%80%20%EB%94%94%EB%B2%84%EA%B9%85.md#4-%EB%A0%88%EC%BD%94%EB%94%A9-%EB%A3%B0--%EB%AF%B8%EB%A6%AC-%EA%B3%84%EC%82%B0%ED%95%B4-%EB%91%90%EA%B8%B0) · [Prometheus SLO — recording rule](../06_observability/book/mastering_prometheus/13-01.SLO%20%EB%A5%BC%20Prometheus%20%EB%A1%9C%20%EC%A0%95%EC%9D%98%ED%95%98%EA%B3%A0%20%EC%95%8C%EB%A6%BC%ED%95%98%EA%B8%B0%20%E2%80%94%20%EC%9A%94%EC%B2%AD%C2%B7%EC%9C%88%EB%8F%84%EC%9A%B0%20%EA%B8%B0%EB%B0%98%EA%B3%BC%20Sloth%C2%B7Pyrra.md#recording-rule-%EB%A1%9C-slo-%EC%A0%95%EC%9D%98%ED%95%98%EA%B8%B0) | Prometheus Up & Running 17장 |
| 서비스 디스커버리와 relabeling | 필수 | [SD와 relabeling](../06_observability/book/mastering_prometheus/04-01.%EC%84%9C%EB%B9%84%EC%8A%A4%20%EB%94%94%EC%8A%A4%EC%BB%A4%EB%B2%84%EB%A6%AC%EC%99%80%20relabeling.md) | Mastering Prometheus 4장 |
| 컨테이너와 Kubernetes 지표 | 필수 | [k8s 로드맵](../08_cloud/k8s-keywords.md) | Prometheus Up & Running 9장 |
| Node Exporter 해부와 collector — node_exporter 가 노드 지표를 내보내고 Prometheus 가 긁어 Alertmanager 로 알림을 보내는 연결 | 추천 | [Node Exporter](../06_observability/book/mastering_prometheus/08-01.Node%20Exporter%20%E2%80%94%20exporter%20%EC%9D%98%20%ED%95%B4%EB%B6%80%EC%99%80%20collector.md) | Mastering Prometheus 8장 · [Node exporter 가이드](https://prometheus.io/docs/guides/node-exporter/) · [Alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) |
| Prometheus 배포와 Operator · `kube-prometheus-stack`(`kube-state-metrics` · admission webhook · `node-exporter` DaemonSet 권한) | 추천 | [Prometheus 배포](../06_observability/book/mastering_prometheus/02-01.Prometheus%20%EB%B0%B0%ED%8F%AC%20%E2%80%94%20%EC%8A%A4%ED%83%9D%20%EA%B5%AC%EC%84%B1%EC%9A%94%EC%86%8C%EC%99%80%20Operator.md) · [Alloy·node_exporter 최소 권한](docs/lgtm/01-01.Grafana%20Alloy.md) | Mastering Prometheus 2장 |



## 4단계 · 로그와 트레이스

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Loki 와 LogQL · 파이프라인 · 메트릭 쿼리 · 오브젝트 스토리지 백엔드(S3/MinIO 버킷·자격증명) | 필수 | [Loki 와 LogQL](../06_observability/book/observability_with_grafana/04-01.Loki%20%EC%99%80%20LogQL%20%E2%80%94%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8%C2%B7%EB%A9%94%ED%8A%B8%EB%A6%AD%20%EC%BF%BC%EB%A6%AC%C2%B7%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md) · [Grafana Loki](docs/lgtm/02-01.Grafana%20Loki.md) | Observability with Grafana 4장 |
| 로그 수집기 — Fluent Bit DaemonSet · Promtail(2026-03-02 지원 종료, Grafana Alloy 로 이전) | 추천 | [Fluent Bit](../07_devops/book/aic_ai-infra-claude/04-02.%EB%A1%9C%EA%B7%B8%EC%99%80%20%EC%95%8C%EB%A6%BC%20%E2%80%94%20Loki%C2%B7Fluent%20Bit%C2%B7PrometheusRule.md) · [Grafana Alloy](docs/lgtm/01-01.Grafana%20Alloy.md) | [Promtail](https://grafana.com/docs/loki/latest/send-data/promtail/) |
| 라벨과 검색 빈도의 균형 | 필수 | [Loki 와 LogQL](../06_observability/book/observability_with_grafana/04-01.Loki%20%EC%99%80%20LogQL%20%E2%80%94%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8%C2%B7%EB%A9%94%ED%8A%B8%EB%A6%AD%20%EC%BF%BC%EB%A6%AC%C2%B7%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md) | Observability with Grafana 4장 |
| 로그 저장소 보존 기간(retention)과 디스크 상한 — retention 이 걸리기 전에 디스크가 차면 쓰기가 거부되는 경우 · Compactor 가 보존 기간을 적용하는 방식 | 추천 | [Grafana Loki — 보존·Compactor·스토리지 상한](docs/lgtm/02-01.Grafana%20Loki.md#%EB%B3%B4%EC%A1%B4compactor%EC%8A%A4%ED%86%A0%EB%A6%AC%EC%A7%80-%EC%83%81%ED%95%9C) | [Loki Log retention](https://grafana.com/docs/loki/latest/operations/storage/retention/) |
| 감사 로그 관측 파이프라인 · WORM 불변 보존 · 이상 탐지 경보 | 추천 | [감사 로그 수집·불변 보존·이상 탐지 경보 파이프라인](docs/audit/01-01.%EA%B0%90%EC%82%AC%20%EB%A1%9C%EA%B7%B8%20%EC%88%98%EC%A7%91%C2%B7%EB%B6%88%EB%B3%80%20%EB%B3%B4%EC%A1%B4%C2%B7%EC%9D%B4%EC%83%81%20%ED%83%90%EC%A7%80%20%EA%B2%BD%EB%B3%B4%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8.md) | |
| Tempo 와 TraceQL · 구조 연산자 | 필수 | [Tempo 와 TraceQL](../06_observability/book/observability_with_grafana/06-01.Tempo%20%EC%99%80%20TraceQL%20%E2%80%94%20%EA%B5%AC%EC%A1%B0%20%EC%97%B0%EC%82%B0%EC%9E%90%C2%B7%EC%A0%84%ED%8C%8C%20%ED%97%A4%EB%8D%94%C2%B7%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md) · [Grafana Tempo](docs/lgtm/02-02.Grafana%20Tempo.md) | Observability with Grafana 6장 |
| 지표 수집 프로토콜과 저장 아키텍처 | 추천 | [메트릭 수집·저장](../06_observability/book/observability_with_grafana/05-01.%EB%A9%94%ED%8A%B8%EB%A6%AD%20%E2%80%94%20%EC%88%98%EC%A7%91%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C%C2%B7%EC%A0%80%EC%9E%A5%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7exemplar.md) | Observability with Grafana 5장 |
| exemplar — 지표에서 트레이스로 | 추천 | [Prometheus 너머](../06_observability/book/mastering_prometheus/15-01.Prometheus%20%EB%84%88%EB%A8%B8%20%E2%80%94%20%EC%84%B8%20%EC%8B%A0%ED%98%B8%EB%A5%BC%20%EC%9E%87%EB%8A%94%20%EA%B4%80%EC%B8%A1%20%EA%B0%80%EB%8A%A5%EC%84%B1%EA%B3%BC%20exemplar.md) | Mastering Prometheus 15장 |
| 트레이싱 배포 · 오버헤드 · 샘플링 | 필수 | [OTel Operator 자동계측·Collector 샘플링](docs/opentelemetry/01-01.OTel%20Operator%20자동계측·Collector%20샘플링.md) | Distributed Tracing 5·6장 |
| 기준 성능 개선과 복구 | 추천 | | Distributed Tracing 8·9장 |
| 로그 검색 백엔드 — 색인 · 매핑 · 애널라이저 | 선택 | [데이터 색인](../06_observability/book/dgos_opensearch/04-01.%EB%8D%B0%EC%9D%B4%ED%84%B0%20%EC%83%89%EC%9D%B8%20%E2%80%94%20%EC%9D%B8%EB%8D%B1%EC%8A%A4%C2%B7%EB%A7%A4%ED%95%91%C2%B7%EC%95%A0%EB%84%90%EB%9D%BC%EC%9D%B4%EC%A0%80.md) · [검색 핵심 API](../06_observability/book/dgos_opensearch/05-01.%EA%B2%80%EC%83%89%20%ED%95%B5%EC%8B%AC%20API%20%E2%80%94%20%EC%BF%BC%EB%A6%AC%20%EC%B2%98%EB%A6%AC%EC%99%80%20leaf%20%EC%BF%BC%EB%A6%AC.md) | OpenSearch 4·5장 |
| 로그 분석과 시각화 · 집계 | 선택 | [분석과 시각화](../06_observability/book/dgos_opensearch/07-01.%EB%B6%84%EC%84%9D%EA%B3%BC%20%EC%8B%9C%EA%B0%81%ED%99%94%20%E2%80%94%20%EC%A7%91%EA%B3%84%C2%B7%EB%8C%80%EC%8B%9C%EB%B3%B4%EB%93%9C%C2%B7%EA%B4%80%EC%B8%A1%EC%84%B1.md) | OpenSearch 7장 |
| 검색 백엔드 운영 — 지표 · 백업 · DR · Elasticsearch·OpenSearch 샤드·레플리카 · 인덱스 수명주기(ILM · ISM) | 선택 | [모니터링·백업·복구](../06_observability/book/dgos_opensearch/13-01.%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%C2%B7%EB%B0%B1%EC%97%85%C2%B7%EB%B3%B5%EA%B5%AC%20%E2%80%94%20%EC%A7%80%ED%91%9C%C2%B7admission%20control%C2%B7DR.md) | OpenSearch 13장 |



## 5단계 · 알림과 SLO

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Alertmanager — 라우팅 · 그룹핑 · 억제 · HA | 필수 | [Alertmanager](../06_observability/book/mastering_prometheus/05-01.Alertmanager%20%E2%80%94%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EA%B7%B8%EB%A3%B9%ED%95%91%C2%B7%EC%96%B5%EC%A0%9C%C2%B7HA.md) | Mastering Prometheus 5장 |
| 견고한 알림과 룰 단위 테스트 | 필수 | [알림 룰 테스트](../06_observability/book/mastering_prometheus/05-02.%EA%B2%AC%EA%B3%A0%ED%95%9C%20%EC%95%8C%EB%A6%BC%EA%B3%BC%20%EB%A3%B0%20%EB%8B%A8%EC%9C%84%20%ED%85%8C%EC%8A%A4%ED%8A%B8.md) | Mastering Prometheus 5장 |
| 알림 피로 · 침묵 규칙 | 추천 | [Alertmanager — 침묵(Silence)](../06_observability/book/mastering_prometheus/05-01.Alertmanager%20%E2%80%94%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EA%B7%B8%EB%A3%B9%ED%95%91%C2%B7%EC%96%B5%EC%A0%9C%C2%B7HA.md#5-%EC%8B%9C%EA%B0%84-%EA%B5%AC%EA%B0%84--%EC%83%88%EB%B2%BD%EC%97%90-%EA%B9%A8%EC%9A%B0%EC%A7%80-%EC%95%8A%EA%B8%B0) (침묵 규칙 중심, 알림 피로는 §4 `repeat_interval` 참고) | Prometheus Up & Running 18·19장 |
| 메타 모니터링 · Dead Man's Switch(Watchdog) · 관측 경로 분리 | 추천 | [메타 모니터링·Dead Man's Switch와 관측 경로 분리](docs/platform/02-01.%EB%A9%94%ED%83%80%20%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%C2%B7Dead%20Man%27s%20Switch%EC%99%80%20%EA%B4%80%EC%B8%A1%20%EA%B2%BD%EB%A1%9C%20%EB%B6%84%EB%A6%AC.md) | [Prometheus Watchdog 런북](https://runbooks.prometheus-operator.dev/runbooks/general/watchdog/) |
| SLI · SLO · 에러 버짓 | 필수 | [SLO와 알림](docs/foundations/01-03.SLO와%20알림%20—%20Error%20Budget,%20Burn%20Rate.md) | Site Reliability Engineering 7장 |
| SLO 를 Prometheus 로 정의하기 · burn rate | 필수 | [Prometheus SLO](../06_observability/book/mastering_prometheus/13-01.SLO%20%EB%A5%BC%20Prometheus%20%EB%A1%9C%20%EC%A0%95%EC%9D%98%ED%95%98%EA%B3%A0%20%EC%95%8C%EB%A6%BC%ED%95%98%EA%B8%B0%20%E2%80%94%20%EC%9A%94%EC%B2%AD%C2%B7%EC%9C%88%EB%8F%84%EC%9A%B0%20%EA%B8%B0%EB%B0%98%EA%B3%BC%20Sloth%C2%B7Pyrra.md) | Mastering Prometheus 13장 |
| 합성 모니터링 · Blackbox Exporter — 외부 프로브 · DNS·TCP·TLS·HTTP 단계 지연 · 인증서 만료 알림 | 추천 | [Blackbox Exporter·합성 모니터링](docs/exporters/02-01.Blackbox%20Exporter·합성%20모니터링.md) | Observability with Grafana 9장 · [blackbox_exporter](https://github.com/prometheus/blackbox_exporter) |
| 브라우저·E2E 합성 모니터링 · Playwright | 추천 | [Blackbox Exporter·합성 모니터링](docs/exporters/02-01.Blackbox%20Exporter%C2%B7%ED%95%A9%EC%84%B1%20%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81.md) | |
| 사고 관리 · 온콜 · 지휘 체계 | 추천 | [장애 대응 SOP](docs/incident-management/01-01.장애%20대응%20SOP.md) · [런북](docs/incident-management/01-02.런북.md)([API 서버 무응답](docs/incident-management/01-02.런북.md#api-서버-무응답)·[여러 서비스 동시 중단](docs/incident-management/01-02.런북.md#여러-서비스-동시-중단)) · [사고 관리](../06_observability/book/observability_with_grafana/09-01.%EC%82%AC%EA%B3%A0%20%EA%B4%80%EB%A6%AC%20%E2%80%94%20%EA%B8%88%EC%9D%80%EB%8F%99%20%EC%A7%80%ED%9C%98%C2%B7SLI%20%EC%95%8C%EB%A6%BC%C2%B7IRM%20%EB%8F%84%EA%B5%AC%20%EC%85%8B.md) | Site Reliability Engineering 9장 |
| Toil — 반복 운영 일을 재고 상한 두기 | 추천 | [Toil 측정·상한·자동화 기준](../07_devops/docs/platform/01-04.Toil%20측정·상한·자동화%20기준.md) | Site Reliability Engineering 5장 |
| 사고에서 배우기 · 포스트모템 | 추천 | [포스트모템](docs/incident-management/01-03.포스트모템.md) | Site Reliability Engineering 10장 |
| 근거의 출처를 함께 남기기 | 추천 | | |
| SLO 기반 신뢰성 | 추천 | | Observability Engineering 11장 |
| 에이전트 기반 원인 분석 · 맥락 비용 | 선택 | [메트릭·로그 상관 분석과 AI 보조 RCA](docs/incident-management/02-01.메트릭·로그%20상관%20분석과%20AI%20보조%20RCA.md) · [당근 발표 정리](../_digest/devops/2026-10-10_당근_빌더_밋업_2026_인프라_발표_5편.md) · [AI 로드맵](../10_AI/ai-keywords.md) | |



## 6단계 · 확장과 운영

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 샤딩 · 페더레이션 · 고가용성 | 필수 | [샤딩·페더레이션·고가용성](../06_observability/book/mastering_prometheus/06-01.%EC%83%A4%EB%94%A9%C2%B7%ED%8E%98%EB%8D%94%EB%A0%88%EC%9D%B4%EC%85%98%C2%B7%EA%B3%A0%EA%B0%80%EC%9A%A9%EC%84%B1.md) | Mastering Prometheus 6장 |
| 최적화와 디버깅 | 필수 | [최적화와 디버깅](../06_observability/book/mastering_prometheus/07-01.%EC%B5%9C%EC%A0%81%ED%99%94%EC%99%80%20%EB%94%94%EB%B2%84%EA%B9%85.md) | Mastering Prometheus 7장 |
| remote write · remote read · 에이전트 | 추천 | [remote write·read](../06_observability/book/mastering_prometheus/09-01.remote%20write%20%EC%99%80%20remote%20read%20%E2%80%94%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C%C2%B7%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8%C2%B7%ED%8A%9C%EB%8B%9D.md) | Mastering Prometheus 9장 |
| Thanos 저장 경로 — Sidecar · Compactor · Store | 추천 | [Thanos 저장 경로](../06_observability/book/mastering_prometheus/10-01.Thanos%20%EC%A0%80%EC%9E%A5%20%EA%B2%BD%EB%A1%9C%20%E2%80%94%20Sidecar%C2%B7Compactor%C2%B7Store.md) | Mastering Prometheus 10장 |
| Thanos 쿼리 경로 — Query · Ruler · Receiver | 추천 | [Thanos 쿼리 경로](../06_observability/book/mastering_prometheus/10-02.Thanos%20%EC%BF%BC%EB%A6%AC%20%EA%B2%BD%EB%A1%9C%20%E2%80%94%20Query%C2%B7Query%20Frontend%C2%B7Ruler%C2%B7Receiver.md) | Mastering Prometheus 10장 |
| VictoriaMetrics · Grafana Mimir | 추천 | [VictoriaMetrics·Mimir](../06_observability/book/mastering_prometheus/09-02.VictoriaMetrics%20%EC%99%80%20Grafana%20Mimir.md) · [Grafana Mimir](docs/lgtm/02-03.Grafana%20Mimir.md) | Mastering Prometheus 9장 |
| Prometheus 와 OpenTelemetry 통합 · OTLP 수신구 | 추천 | [Prometheus와 OTel](../06_observability/book/mastering_prometheus/14-01.Prometheus%20%EC%99%80%20OpenTelemetry%20%ED%86%B5%ED%95%A9%20%E2%80%94%20%EA%B7%9C%EA%B2%A9%C2%B7Collector%C2%B7OTLP%20%EC%88%98%EC%8B%A0%EA%B5%AC.md) | Mastering Prometheus 14장 |
| 서버 측 보안 | 선택 | | Prometheus Up & Running 20장 |



## 7단계 · 플랫폼

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 대시보드 — 목적 정의 · 시각화 선택 · 인지 부하 | 필수 | [대시보드](../06_observability/book/observability_with_grafana/08-01.%EB%8C%80%EC%8B%9C%EB%B3%B4%EB%93%9C%20%E2%80%94%20%EB%AA%A9%EC%A0%81%20%EC%A0%95%EC%9D%98%C2%B7%EC%8B%9C%EA%B0%81%ED%99%94%20%EC%84%A0%ED%83%9D%C2%B7%EC%9D%B8%EC%A7%80%20%EB%B6%80%ED%95%98%20%EC%A4%84%EC%9D%B4%EA%B8%B0.md) · [Grafana Core](docs/lgtm/03-01.Grafana%20Core.md) | Observability with Grafana 8장 |
| Jsonnet — YAML 을 손으로 쓰지 않기 | 추천 | [Jsonnet](../06_observability/book/mastering_prometheus/11-01.Jsonnet%20%E2%80%94%20YAML%20%EC%9D%84%20%EC%86%90%EC%9C%BC%EB%A1%9C%20%EC%93%B0%EC%A7%80%20%EC%95%8A%EA%B8%B0%20%EC%9C%84%ED%95%9C%20%EC%96%B8%EC%96%B4.md) | Mastering Prometheus 11장 |
| 모니터링 믹스인 — 규칙과 대시보드를 패키지로 | 추천 | [모니터링 믹스인](../06_observability/book/mastering_prometheus/11-02.%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%EB%AF%B9%EC%8A%A4%EC%9D%B8%20%E2%80%94%20%EA%B7%9C%EC%B9%99%EA%B3%BC%20%EB%8C%80%EC%8B%9C%EB%B3%B4%EB%93%9C%EB%A5%BC%20%ED%8C%A8%ED%82%A4%EC%A7%80%EB%A1%9C.md) | Mastering Prometheus 11장 |
| CI 로 규칙 검증 — promtool · amtool · Pint | 추천 | [CI로 규칙 검증](../06_observability/book/mastering_prometheus/12-01.CI%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8%EC%9C%BC%EB%A1%9C%20Prometheus%20%EA%B2%80%EC%A6%9D%20%E2%80%94%20promtool%C2%B7amtool%C2%B7Pint.md) | Mastering Prometheus 12장 |
| 코드형 인프라 — 네 층 분할 · Helm · Terraform | 추천 | [코드형 인프라](../06_observability/book/observability_with_grafana/10-01.%EC%BD%94%EB%93%9C%ED%98%95%20%EC%9D%B8%ED%94%84%EB%9D%BC%20%E2%80%94%20%EB%84%A4%20%EC%B8%B5%20%EB%B6%84%ED%95%A0%C2%B7Helm%20%EC%9A%B0%EC%84%A0%EC%88%9C%EC%9C%84%C2%B7Terraform%20%EA%B4%80%EB%A6%AC.md) | Observability with Grafana 10장 |
| 플랫폼 데이터 아키텍처 · 수집 참조 구조 · RBAC | 추천 | [플랫폼 설계](../06_observability/book/observability_with_grafana/11-01.%ED%94%8C%EB%9E%AB%ED%8F%BC%20%EC%84%A4%EA%B3%84%20%E2%80%94%20%EB%8D%B0%EC%9D%B4%ED%84%B0%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7%EC%88%98%EC%A7%91%20%EC%B0%B8%EC%A1%B0%20%EA%B5%AC%EC%A1%B0%C2%B7RBAC.md) · [LGTM K8s 통합 배포](docs/lgtm/03-02.LGTM%20K8s%20통합%20배포.md) | Observability with Grafana 11장 |
| 상용 통합 관측 플랫폼과 오픈소스 스택의 비교 — Datadog 과 LGTM · APM·로그·지표 연결 · 과금 축과 카디널리티 · 직접 운영하는 부담 · 벤더 종속 | 선택 | [Datadog·LGTM 통합 관측 비교](docs/platform/01-01.Datadog·LGTM%20통합%20관측%20비교.md) | |
| 인프라 관측 — K8s 수집기와 클라우드 3사 | 추천 | [인프라 관측](../06_observability/book/observability_with_grafana/07-01.%EC%9D%B8%ED%94%84%EB%9D%BC%20%EA%B4%80%EC%B8%A1%20%E2%80%94%20%EC%BF%A0%EB%B2%84%EB%84%A4%ED%8B%B0%EC%8A%A4%20%EC%88%98%EC%A7%91%EA%B8%B0%EC%99%80%20%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%203%EC%82%AC%20%EC%97%B0%EA%B2%B0.md) | Observability with Grafana 7장 |
| 클라우드 기본 모니터링 — AWS CloudWatch 지표 · 로그 · 대시보드 | 선택 | [AWS CloudWatch](../07_devops/book/fdsd_fundamentals-devops/10-01.How%20to%20Monitor%20Your%20Systems.md) |  |
| GPU 지표 — DCGM Exporter DaemonSet · GPU 사용률 · 메모리 | 선택 | | [dcgm-exporter](https://github.com/NVIDIA/dcgm-exporter) |
| RUM — Faro SDK · Web Vitals | 선택 | [RUM](../06_observability/book/observability_with_grafana/12-01.RUM%20%E2%80%94%20Faro%20SDK%C2%B7Web%20Vitals%C2%B7%ED%94%84%EB%A1%A0%ED%8A%B8%EC%97%90%EC%84%9C%20%EB%B0%B1%EC%97%94%EB%93%9C%EB%A1%9C.md) | Observability with Grafana 12장 |
| 관측 가능성 주도 개발 | 선택 | | Observability Engineering 9장 |
| AI 에이전트의 자리 | 선택 | [메트릭·로그 상관 분석과 AI 보조 RCA](docs/incident-management/02-01.메트릭·로그%20상관%20분석과%20AI%20보조%20RCA.md#4-mcp-기반-ai-보조-rca) | Observability Engineering 10장 |
| 드릴다운 계층 · 서비스 맵 | 추천 | [당근 발표 정리](../_digest/devops/2026-10-10_당근_빌더_밋업_2026_인프라_발표_5편.md) | |
| 노드와 Pod 수명 이벤트를 지표와 한 시간축에 | 추천 | [메트릭·로그 상관 분석과 AI 보조 RCA](docs/incident-management/02-01.메트릭·로그%20상관%20분석과%20AI%20보조%20RCA.md) · [당근 발표 정리](../_digest/devops/2026-10-10_당근_빌더_밋업_2026_인프라_발표_5편.md) | |



## 넣지 않은 것

> 다른 문서가 정본이거나 이 로드맵의 축과 다른 것들입니다.

| 대상 | 이유 |
|---|---|
| perf · Ftrace · eBPF 의 커널 관측 | [OS 로드맵](../02_os/os-keywords.md) 5단계가 맡습니다. 여기는 애플리케이션이 스스로 내보내는 신호입니다 |
| 이벤트 · `kubectl` 로 좁히는 오브젝트 진단 | [Kubernetes 로드맵](../08_cloud/k8s-keywords.md) 7단계가 맡습니다 |
| 패킷 캡처와 Hubble 의 흐름 관측 | [네트워크 로드맵](../02_os/network-keywords.md) 3·6단계가 맡습니다 |
| JVM 프로파일과 힙 덤프 | [JVM 로드맵](../01_language/jvm-keywords.md) 6·7단계가 맡습니다 |
| `06_observability` 의 프로젝트 노트 | LGTM 스택 구축 기록입니다. 순서를 정하는 근거가 아니라 사례입니다 |
| OpenSearch 의 검색 애플리케이션 축 | 9·10장은 검색 제품을 만드는 쪽입니다. 4단계는 로그 백엔드로만 씁니다 |
| Grafana Pyroscope · k6 · Locust | 소장 책에 장은 있지만 정독 노트가 없습니다. 프로파일링과 부하 시험이 필요해질 때 엽니다. Locust 는 소장본 장 없이 [공식 문서](https://docs.locust.io/)를 봅니다 |
