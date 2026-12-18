---
title: 04_messaging/docs/kafka — Apache Kafka 원리와 운영
tags: [moc, kafka, broker, producer, consumer, adminclient, monitoring]
status: final
related:
  - ../README.md
  - ../../README.md
  - ../spring-kafka/README.md
  - ../consistency/README.md
  - ../redpanda/README.md
updated: 2026-12-18
---

# Apache Kafka 노트

---

> Kafka 브로커의 커밋 로그·리더 선출·토픽 설계부터 Producer·Consumer·AdminClient 내부 동작, 보안·Quota·모니터링까지 다룹니다. Spring Kafka 클라이언트 운영은 형제 폴더로 분리했습니다.

## 번호별 주제

> 01장 브로커 바닥 구조에서 시작해 발행(02)·소비(03)·관리(04)·운영 관측(05) 순서로 읽습니다. 06장은 후속 작성 예정 자리입니다.

- 01 브로커·로그·토픽 설계 (4편) — 커밋 로그, Raft 리더 선출, Retention·Compaction·Tombstone, 토픽 설계
- 02 Producer (3편) — send-path 파이프라인, 전송 모드와 retriable 오류, key·sticky·커스텀 파티셔너
- 03 Consumer (5편 + `_assets/` HTML 2편) — Consumer Group, 리밸런스, 오프셋 커밋, poll·wakeup 종료, 심화 설정
  - 시각화: [리밸런스 프로토콜](./_assets/03-02-rebalance.html) · [오프셋 커밋 API](./_assets/03-03-offset-commit.html)
- 04 AdminClient (3편) — 토픽 CRUD, 설정·컨슈머 그룹 lag·오프셋 리셋, 파티션·replica 재배치와 테스트
- 05 보안·Quota·모니터링 (5편) — SASL/ACL/TLS, Quota·Throttling, 신뢰성 검증, Infra·Broker·Client 메트릭
- 06 트래픽 격리·메시 연동 (예정) — Envoy Kafka 한계와 비동기 Canary·Swimlane 격리(P0-1 `#18` 예정)



## 관련 문서

- [04_messaging/docs MOC](../README.md) — 12개 하위 폴더 전체 지도
- [04_messaging MOC](../../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [spring-kafka](../spring-kafka/README.md) — Spring Kafka 클라이언트 운영·설정 패턴
- [consistency](../consistency/README.md) — Idempotent Producer·Transactions·Saga·Outbox·Inbox
- [redpanda](../redpanda/README.md) — Kafka 프로토콜 호환 Redpanda 브로커와 Connect 비교
