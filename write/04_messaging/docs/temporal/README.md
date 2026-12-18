---
title: 04_messaging/docs/temporal — Temporal 워크플로우 오케스트레이션
tags: [moc, workflow, temporal, eda, orchestration, cdc]
status: final
source:
  - https://docs.temporal.io/
  - https://temporal.io/blog/
related:
  - ../README.md
  - ../../README.md
  - ../consistency/README.md
  - ../consistency/01-02.Orchestration Saga.md
  - ../consistency/01-03.Saga 엔진 비교.md
  - ../consistency/04-01.CDC.md
updated: 2026-12-18
---

# Temporal 워크플로우

---

> 긴 실행 흐름과 복잡한 분기, 보상 처리가 필요한 분산 환경에서 Temporal 워크플로우 엔진의 동작 원리와 Spring Boot·EDA·CDC 통합 패턴을 다룹니다.

## 번호별 주제

> 01장에서 Temporal 자체 개념과 Spring 통합을 익힌 뒤, 02장에서 EDA·CDC 와 결합한 전체 파이프라인 구조를 확인합니다.

- 01 Workflow 오케스트레이션·Temporal 핵심·Spring Boot 통합 (3편)
  - 손코딩 오케스트레이션 한계와 부하 흡수, 결정성·Event History 재생·Worker·Task Queue·Signal/Query/Timer
  - Spring Boot Bean 구성과 `@KafkaListener` 연동
- 02 EDA+CDC+Temporal 통합 아키텍처 (1편) — 5단 파이프라인 책임 분리, 3계층 재시도, Task Queue 백프레셔, 운영 함정

사전 지식으로 [Orchestration Saga](../consistency/01-02.Orchestration%20Saga.md), [Saga 엔진 비교](../consistency/01-03.Saga%20%EC%97%94%EC%A7%84%20%EB%B9%84%EA%B5%90.md), [CDC](../consistency/04-01.CDC.md)를 먼저 보면 통합 경계가 분명해집니다.



## 관련 문서

- [04_messaging/docs MOC](../README.md) — 12개 하위 폴더 전체 지도
- [04_messaging MOC](../../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [consistency](../consistency/README.md) — Saga 일반 구조·엔진 선택 매트릭스·Outbox·CDC
- [03_architecture/05_edd](../../../03_architecture/05_edd/README.md) — EDA 기초와 오케스트레이션 설계 원칙
- [05_data MOC](../../../05_data/README.md) — 분산 시스템 일반 이론
