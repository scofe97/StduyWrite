---
title: 06_observability/docs/lgtm — LGTM 스택
tags: [moc, observability, lgtm, grafana, alloy, loki, tempo, mimir, beyla]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../observability-keywords.md
  - ../foundations/README.md
  - ../opentelemetry/README.md
  - ../platform/01-01.Datadog·LGTM%20통합%20관측%20비교.md
updated: 2026-12-25
---

# LGTM 스택

---

> Grafana Labs의 오픈소스 관측 스택(Grafana Core·Alloy·Loki·Tempo·Mimir·Beyla) 개별 컴포넌트 아키텍처와 운영 기준, Kubernetes 환경 통합 배포 절차를 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 수집·계측
  - [01-01.Grafana Alloy](01-01.Grafana%20Alloy.md) — OTel Collector 기반 통합 수집기, 컴포넌트 그래프와 DaemonSet 최소 권한
  - [01-02.Grafana Beyla](01-02.Grafana%20Beyla.md) — 커널 수준 eBPF 기반 무코드 자동 계측
- 02 저장 백엔드
  - [02-01.Grafana Loki](02-01.Grafana%20Loki.md) — 라벨 기반 최소 인덱싱 로그 저장소, 보존 기간·Compactor 운영
  - [02-02.Grafana Tempo](02-02.Grafana%20Tempo.md) — 오브젝트 스토리지 기반 분산 트레이싱 백엔드와 TraceQL·Service Graph
  - [02-03.Grafana Mimir](02-03.Grafana%20Mimir.md) — 수평 확장 분산 메트릭 저장소와 멀티테넌트 카디널리티 관리
- 03 시각화·통합 배포
  - [03-01.Grafana Core](03-01.Grafana%20Core.md) — 시각화 계층, 데이터소스 프로비저닝, Exemplar 연동
  - [03-02.LGTM K8s 통합 배포](03-02.LGTM%20K8s%20통합%20배포.md) — Kubernetes 클러스터 내 Mimir·Loki·Tempo·Alloy·Grafana 배포 순서와 신호 연결



## 관련 문서

- [관측 공식 문서 노트](../README.md) — docs 하위 주제 폴더 전체 지도
- [06_observability MOC](../../README.md) — 관측성 대분류 목차와 폴더 경계 기준
- [관측 기초·시그널·SLO](../foundations/README.md) — 4단계 관측 계층, 시그널 모델, SLO·Burn Rate 기준
- [OpenTelemetry 운영](../opentelemetry/README.md) — 언어 에이전트 자동계측·Collector 샘플링 정본. 커널 eBPF 무코드 계측인 Beyla와 계측 깊이·권한 경계로 역할이 나뉩니다
- [01-01.Datadog·LGTM 통합 관측 비교](../platform/01-01.Datadog·LGTM%20통합%20관측%20비교.md) — 상용 SaaS 대 자가 운영 LGTM의 과금·운영 부담 비교
- [Observability with Grafana 정독](../../book/observability_with_grafana/README.md) — LGTM 설계 철학·LogQL·TraceQL·플랫폼 아키텍처 단행본 노트
