---
title: 04_messaging/docs/error-handling — 메시징 예외 처리와 장애 격리
tags: [moc, messaging, kafka, error-handling, dlt, resilience]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../spring-kafka/README.md
  - ../consistency/README.md
  - ../../../09_spring/03_network/resilience/README.md
updated: 2026-12-18
---

# 메시징 예외 처리와 격리

---

> 메시지 소비 실패 시 재시도·DLT·Backoff 로 안전하게 복구하는 방법과, Poison Message·Retry Storm 확산을 막는 장애 격리 패턴을 다룹니다.

## 번호별 주제

> 01장에서 Spring Kafka 예외 처리와 백오프 구성을 익힌 뒤, 02장에서 운영 장애 확산을 막는 격리·회복탄력성 패턴으로 넘어갑니다.

- 01 예외 처리·DLT·Backoff (4편) — `DefaultErrorHandler`·DLT 발행, 통합 예외 처리, DLT 헤더 폭증 회고, Backoff 비교
- 02 장애 격리·회복탄력성 패턴 (2편) — Poison Message 격리 큐 설계, jitter·동시성 제한·서킷 기반 Retry Storm 방지



## 관련 문서

- [04_messaging/docs MOC](../README.md) — 12개 하위 폴더 전체 지도
- [04_messaging MOC](../../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [spring-kafka](../spring-kafka/README.md) — Manual Ack·Batch Listener·공통 정책 설정
- [consistency](../consistency/README.md) — Outbox 재시도 계층 분리와 소비 측 멱등 처리
- [Resilience4j](../../../09_spring/03_network/resilience/README.md) — 애플리케이션 계층 서킷 브레이커·재시도·동시성 제한
