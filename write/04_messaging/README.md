---
title: 04_messaging MOC
tags: [moc, messaging, kafka, redpanda, spring-kafka, temporal]
status: final
related:
  - docs/README.md
  - messaging-keywords.md
  - ../03_architecture/05_edd/README.md
  - ../05_data/README.md
  - ../09_spring/README.md
updated: 2026-12-18
---

# 04_messaging

---

> Kafka·Redpanda·Avro·Schema Registry·Temporal 같은 메시징 구현 기술과 Spring Kafka 운영, 분산 일관성 패턴 노트를 모은 영역입니다.

## 경계 기준

> 구현 도구와 메시징 패턴은 이 폴더에 두고, EDA 설계 이론과 분산 시스템 일반론은 이웃 카테고리로 나눕니다.

| 영역 | 다루는 내용 |
|---|---|
| 본 폴더 (`04_messaging/`) | Kafka·Redpanda·Avro·Temporal 도구 원리와 Spring Kafka 운영, 일관성·예외 처리 구현 패턴 |
| [`03_architecture/05_edd/`](../03_architecture/05_edd/README.md) | EDA 이론·원칙·토폴로지·단일 작성자 원칙과 설계 결정 기준 |
| [`05_data/`](../05_data/README.md) | 분산 시스템 일반 이론과 관계형·비관계형 저장소 운영 |
| [`09_spring/`](../09_spring/README.md) | 스프링 프레임워크 자체 동작과 전 카테고리 Spring 문서 집계 |



## 키워드

> 메시징 도메인 핵심 개념을 단계별로 엮은 로드맵과 노트 연결은 키워드 파일에서 관리합니다.

- [messaging-keywords.md](./messaging-keywords.md) — 브로커 원리부터 계약·일관성·장애 격리·스트림 처리까지 개념·우선순위·노트를 정리한 로드맵입니다.



## 하위 폴더

> 공식 문서와 주제별 정본 노트는 `docs/` 아래 12개 폴더에 두며, 단행본 정독 자리는 `book/` 에 비워 두었습니다.

- [`docs/`](docs/README.md) — 12개 주제·제품 폴더 지도와 번호별 요약 (본문 84편 + HTML 시각화 2편)
  - [`kafka/`](docs/kafka/README.md) — 브로커·로그·토픽, Producer, Consumer, AdminClient, 보안·모니터링·트래픽 격리 (21편 + HTML 2편)
  - [`spring-kafka/`](docs/spring-kafka/README.md) — Spring Kafka 운영·설정 패턴과 공통 정책 설정·검증·이식 (10편)
  - [`error-handling/`](docs/error-handling/README.md) — 예외 처리·DLT·Backoff 와 Poison Message·Retry Storm 장애 격리 (6편)
  - [`contract/`](docs/contract/README.md) — EIP·Schema Registry·Avro·EventEnvelope·거버넌스·분산 추적·라우팅 헤더 (10편)
  - [`consistency/`](docs/consistency/README.md) — Saga, Outbox, Inbox·Exactly-Once, Debezium CDC (15편)
  - [`connect/`](docs/connect/README.md) — Source·Sink 커넥터 개념과 Kafka Connect 운영·SMT·CDC 실전 (5편)
  - [`redpanda/`](docs/redpanda/README.md) — Redpanda 브로커·인증과 Redpanda Connect 문법·실습·장애 복구 (7편)
  - [`stream-processing/`](docs/stream-processing/README.md) — Kafka Streams, Spring Boot 통합, 스트림 처리 진화 (3편)
  - [`cqrs-event-sourcing/`](docs/cqrs-event-sourcing/README.md) — 읽기·쓰기 분리(CQRS)와 이벤트 소싱 (2편)
  - [`temporal/`](docs/temporal/README.md) — Workflow 오케스트레이션, Temporal 핵심·Spring 통합, EDA+CDC 통합 (4편)
  - [`flink/`](docs/flink/README.md) — Apache Flink 2.3 공식 문서 읽기 지도 (예정 13편)
  - [`franz-go/`](docs/franz-go/README.md) — Go Kafka 클라이언트 `kgo`·`kadm` 정리 (1편)
- `book/` — 단행본 정독 노트 자리입니다. 아직 작성한 책 노트는 없어 비어 있습니다.



## 학습 흐름

> 브로커 원리와 메시지 계약으로 토대를 잡은 뒤 일관성·장애 격리와 스트림·워크플로우로 넓혀 갑니다.

1. 기본 축: [`kafka/`](docs/kafka/README.md) → [`contract/`](docs/contract/README.md) → [`spring-kafka/`](docs/spring-kafka/README.md)
2. 신뢰성·운영 축: [`error-handling/`](docs/error-handling/README.md) → [`consistency/`](docs/consistency/README.md)
3. 데이터 통합·심화 축: [`connect/`](docs/connect/README.md) · [`redpanda/`](docs/redpanda/README.md) → [`stream-processing/`](docs/stream-processing/README.md) · [`cqrs-event-sourcing/`](docs/cqrs-event-sourcing/README.md) → [`temporal/`](docs/temporal/README.md) · [`flink/`](docs/flink/README.md) · [`franz-go/`](docs/franz-go/README.md)

각 폴더 안에서는 앞 번호(`01`, `02` …) 순서로 읽으면 개념에서 운영으로 자연스럽게 이어집니다.
