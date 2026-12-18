---
title: 06_observability/docs/opentelemetry — OpenTelemetry 운영
tags: [moc, observability, opentelemetry, otel-operator, otel-collector, sampling]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../observability-keywords.md
  - ../../book/mastering_prometheus/14-01.Prometheus%20와%20OpenTelemetry%20통합%20—%20규격·Collector·OTLP%20수신구.md
  - ../../../04_messaging/docs/contract/03-01.분산%20추적·Baggage·라우팅%20헤더.md
updated: 2026-12-19
---

# OpenTelemetry 운영

---

> Kubernetes 환경에서 OpenTelemetry Operator 자동계측 주입과 2티어 Collector 파이프라인의 샘플링·보호 가드 운영 기준을 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 자동계측과 Collector 운영
  - [01-01.OTel Operator 자동계측·Collector 샘플링](01-01.OTel%20Operator%20자동계측·Collector%20샘플링.md) — `Instrumentation` CRD 주입, 2티어 Tail 샘플링, `memory_limiter` 보호 가드



## 관련 문서

- [관측 공식 문서 노트](../README.md) — docs 하위 주제 폴더 전체 지도
- [06_observability MOC](../../README.md) — 관측성 대분류 목차와 폴더 경계 기준
- [14-01.Prometheus 와 OpenTelemetry 통합](../../book/mastering_prometheus/14-01.Prometheus%20와%20OpenTelemetry%20통합%20—%20규격·Collector·OTLP%20수신구.md) — OTel 명세 구조와 OTLP 프로토콜·Prometheus 수신구 정본
- [03-01.분산 추적·Baggage·라우팅 헤더](../../../04_messaging/docs/contract/03-01.분산%20추적·Baggage·라우팅%20헤더.md) — Outbox·Kafka 비동기 경계의 W3C `traceparent`·`baggage` 전파 정본
- [02-06.Grafana Beyla](../../02_LGTMStack/02-06.Grafana%20Beyla.md) — 커널 수준 eBPF 무코드 자동계측과의 역할 비교
