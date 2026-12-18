---
title: 04_messaging/docs/cqrs-event-sourcing — CQRS와 이벤트 소싱
tags: [moc, messaging, cqrs, event-sourcing, kafka]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../stream-processing/README.md
  - ../consistency/README.md
  - ../../../03_architecture/05_edd/README.md
updated: 2026-12-18
---

# CQRS와 이벤트 소싱

---

> 쓰기 모델과 읽기 모델을 분리하는 CQRS 구현과, 현재 상태 대신 이벤트 시계열을 진실의 원천으로 저장하는 Event Sourcing 패턴을 다룹니다.

## 번호별 주제

> 01장 한 묶음에서 Kafka 기반 CQRS 구현을 먼저 살펴본 뒤 Event Sourcing 구조와 트레이드오프로 이어 갑니다.

- 01 CQRS·Event Sourcing (2편) — Kafka 기반 읽기·쓰기 분리(CQRS)와 이벤트 시계열을 원천으로 삼는 Event Sourcing



## 관련 문서

- [04_messaging/docs MOC](../README.md) — 12개 하위 폴더 전체 지도
- [04_messaging MOC](../../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [stream-processing](../stream-processing/README.md) — KTable·State Store 기반 스트림 집계와 진화
- [consistency](../consistency/README.md) — Outbox·Inbox·CDC 를 활용한 분산 상태 동기화
- [03_architecture/05_edd](../../../03_architecture/05_edd/README.md) — EDA 토폴로지와 단일 작성자 원칙
