---
title: 04_messaging/docs/connect — 커넥터 개념과 Kafka Connect
tags: [moc, messaging, connect, kafka-connect, debezium, smt]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../redpanda/README.md
  - ../consistency/README.md
  - ../kafka/README.md
updated: 2026-12-18
---

# 커넥터와 Kafka Connect

---

> 외부 데이터 시스템과 메시징 브로커 사이를 코드 없이 잇는 커넥터 개념과 Apache Kafka Connect 아키텍처·REST API·SMT·CDC 운영을 다룹니다.

## 번호별 주제

> 01장에서 Source·Sink 커넥터 모델을 이해한 뒤 02장에서 Kafka Connect 분산 운영과 JDBC·Debezium 선택 기준을 확인합니다.

- 01 커넥터 개념 (2편) — Source·Sink 기본 데이터 통합 모델, 직접 구현 대신 커넥터를 도입하는 판단 기준과 실전 사례
- 02 Kafka Connect (3편) — Distributed·Standalone 모드와 worker·task, REST API·SMT, JDBC vs Debezium CDC 비교



## 관련 문서

- [04_messaging/docs MOC](../README.md) — 12개 하위 폴더 전체 지도
- [04_messaging MOC](../../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [redpanda](../redpanda/README.md) — Redpanda Connect 문법·실습·장애 복구
- [consistency](../consistency/README.md) — Debezium 기반 CDC 와 Outbox 패턴
- [kafka](../kafka/README.md) — Kafka 브로커 원리와 Connect 모니터링 메트릭
