---
title: 04_messaging/docs/consistency — 분산 일관성과 전달 보장 패턴
tags: [moc, messaging, consistency, saga, outbox, inbox, cdc, exactly-once]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../error-handling/README.md
  - ../temporal/README.md
  - ../../../05_data/README.md
updated: 2026-12-18
---

# 분산 일관성과 전달 보장

---

> DB 트랜잭션 하나로 묶을 수 없는 분산 환경에서 데이터 정합성과 전달 보장을 지키는 Saga·Outbox·Inbox·Exactly-Once·CDC 패턴을 다룹니다.

## 번호별 주제

> 01장 Saga 로 분산 흐름을 잡은 뒤 02장 발행 측(Outbox), 03장 소비·브로커 측(Inbox·EOS·Transactions), 04장 로그 기반 캡처(CDC) 순으로 읽습니다.

- 01 Saga (3편) — Choreography Saga, Orchestration Saga, 손코딩과 워크플로우 엔진 비교 선택 기준
- 02 Outbox (5편) — DB·발행 원자성, 폴러 스케일링, 변종 비교, 재시도 계층 분리, 0건 SELECT 와 polling cadence 튜닝
- 03 Inbox·Exactly-Once (6편) — 멱등 처리와 트랜잭션 경계, EOS 범위, Idempotent Producer, Kafka Transactions(2PC)
- 04 CDC (1편) — Debezium 기반 트랜잭션 로그 변경 데이터 캡처 구성과 운영



## 관련 문서

- [04_messaging/docs MOC](../README.md) — 12개 하위 폴더 전체 지도
- [04_messaging MOC](../../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [error-handling](../error-handling/README.md) — DLT·Backoff 와 Poison Message·Retry Storm 격리
- [temporal](../temporal/README.md) — Temporal 기반 워크플로우 오케스트레이션과 EDA·CDC 통합
- [05_data MOC](../../../05_data/README.md) — 트랜잭션·격리 수준과 분산 데이터 시스템 이론
