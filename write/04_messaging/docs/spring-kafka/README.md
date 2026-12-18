---
title: 04_messaging/docs/spring-kafka — Spring Kafka 운영과 설정 패턴
tags: [moc, messaging, spring-kafka, kafka, starter]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../kafka/README.md
  - ../error-handling/README.md
  - ../../../09_spring/README.md
updated: 2026-12-18
---

# Spring Kafka 운영

---

> Spring Kafka 기반 프로듀서·컨슈머 운영 패턴과 공통 정책 설정 모듈의 구조·검증·이식 기준을 다룹니다.

## 번호별 주제

> 01장에서 개별 운영 패턴을 익힌 뒤 02장에서 공통 설정 모듈의 조립과 이식 기준을 확인합니다.

- 01 운영·설정 패턴 (7편) — 스타터 패턴, `concurrency`·재시도, Manual Ack, Batch 부분 실패, 다중 직렬화·Avro, 토픽 파이프라인
- 02 공통 정책 설정·검증·이식 (3편) — 공통 설정 클래스 5종 기동·책임 종합, 학습 검증, 타 프로젝트 이식 가이드



## 관련 문서

- [04_messaging/docs MOC](../README.md) — 12개 하위 폴더 전체 지도
- [04_messaging MOC](../../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [kafka](../kafka/README.md) — 브로커 원리와 raw Producer·Consumer API
- [error-handling](../error-handling/README.md) — DLT·Backoff·예외 처리 통합과 장애 격리
- [09_spring MOC](../../../09_spring/README.md) — 스프링 프레임워크 본질 이론과 전체 색인
