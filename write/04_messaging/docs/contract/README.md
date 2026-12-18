---
title: 04_messaging/docs/contract — 메시지 계약·스키마·추적 헤더
tags: [moc, messaging, contract, avro, schema-registry, asyncapi, tracing]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../kafka/README.md
  - ../spring-kafka/README.md
  - ../../../03_architecture/05_edd/README.md
updated: 2026-12-18
---

# 메시지 계약과 스키마

---

> 이벤트의 형태와 호환성을 정의하는 메시지 계약·Avro·Schema Registry·AsyncAPI 거버넌스와 분산 추적 헤더 전파 규칙을 다룹니다.

## 번호별 주제

> 01장에서 메시지 분류와 직렬화 기초를 잡고, 02장에서 스키마 진화·명세·거버넌스로 넓힌 뒤 03장에서 컨텍스트 헤더 전파를 확인합니다.

- 01 메시지 계약·스키마 기초 (4편) — EIP 메시지 분류, Schema Registry, Avro 직렬화, EventEnvelope·CloudEvents
- 02 Avro 실전·거버넌스·명세 (5편) — 직렬화 예외 처리, 스키마 진화, 단일 토픽 다중 메시지, AsyncAPI 명세, 거버넌스
- 03 분산 추적·컨텍스트 헤더 전파 (1편) — MDC `trace-id` 와 W3C `traceparent` 전파(Baggage·라우팅 헤더 보강 예정)



## 관련 문서

- [04_messaging/docs MOC](../README.md) — 12개 하위 폴더 전체 지도
- [04_messaging MOC](../../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [kafka](../kafka/README.md) — 토픽 명명·파티션·키 설계와 브로커 구조
- [spring-kafka](../spring-kafka/README.md) — Avro Consumer 수신 패턴과 다중 직렬화 구성
- [03_architecture/05_edd](../../../03_architecture/05_edd/README.md) — 데이터 계약·이벤트 진화 설계 원칙
