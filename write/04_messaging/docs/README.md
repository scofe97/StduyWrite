---
title: 04_messaging/docs MOC — 주제·제품별 메시징 노트
tags: [moc, messaging, kafka, spring-kafka, redpanda, temporal, flink, franz-go]
status: final
related:
  - ../README.md
  - ../messaging-keywords.md
  - kafka/README.md
  - spring-kafka/README.md
  - error-handling/README.md
  - contract/README.md
  - consistency/README.md
  - connect/README.md
  - redpanda/README.md
  - stream-processing/README.md
  - cqrs-event-sourcing/README.md
  - temporal/README.md
  - flink/README.md
  - franz-go/README.md
  - ../../05_data/docs/README.md
updated: 2026-12-18
---

# 04_messaging/docs

---

> 메시징 브로커·클라이언트·계약·일관성·커넥터·스트림 처리·워크플로우 노트를 12개 하위 폴더로 묶은 지도입니다. 각 폴더 안의 자세한 주제는 폴더별 `README.md` 에서 확인합니다.

## 폴더별 주제

> 앞 번호는 각 폴더 안의 주제 묶음이고, 뒤 번호는 읽기 순서입니다. 편 수는 디스크 기준 본문 수량입니다.

- [kafka/](kafka/README.md) 21편 + HTML 시각화 2편. Apache Kafka 브로커·클라이언트 원리와 비동기 트래픽 격리를 다룹니다.
  - 01 브로커·로그·토픽 설계 / 02 Producer / 03 Consumer(+ `_assets/` HTML 2편) / 04 AdminClient / 05 보안·Quota·모니터링 / 06 트래픽 격리·메시 연동
- [spring-kafka/](spring-kafka/README.md) 10편. Spring Kafka 운영 패턴과 공통 정책 구성을 다룹니다.
  - 01 운영·설정 패턴 / 02 공통 정책 설정·검증·이식
- [error-handling/](error-handling/README.md) 6편. 메시징 예외 처리와 장애 격리 패턴을 다룹니다.
  - 01 예외 처리·DLT·Backoff / 02 장애 격리·회복탄력성 패턴
- [contract/](contract/README.md) 10편. 이벤트 스키마·거버넌스와 분산 추적·라우팅 헤더를 다룹니다.
  - 01 메시지 계약·스키마 기초 / 02 Avro 실전·거버넌스·명세 / 03 분산 추적·Baggage·라우팅 헤더
- [consistency/](consistency/README.md) 15편. 분산 일관성과 전달 보장 패턴을 다룹니다.
  - 01 Saga / 02 Outbox / 03 Inbox·Exactly-Once / 04 CDC
- [connect/](connect/README.md) 5편. 커넥터 개념과 Kafka Connect 운영을 다룹니다.
  - 01 커넥터 개념 / 02 Kafka Connect
- [redpanda/](redpanda/README.md) 7편. Redpanda 브로커와 Redpanda Connect 운영을 다룹니다.
  - 01 Redpanda 브로커·운영 / 02 Redpanda Connect 문법·실습 / 03 Redpanda Connect 운영·장애
- [stream-processing/](stream-processing/README.md) 3편. 스트림 처리 모델과 진화를 다룹니다.
  - 01 Kafka Streams·스트림 처리 진화
- [cqrs-event-sourcing/](cqrs-event-sourcing/README.md) 2편. 읽기·쓰기 분리와 이벤트 소싱을 다룹니다.
  - 01 CQRS·Event Sourcing
- [temporal/](temporal/README.md) 4편. Temporal 기반 워크플로우 오케스트레이션과 EDA·CDC 통합을 다룹니다.
  - 01 Workflow 오케스트레이션·Temporal 핵심·Spring Boot 통합 / 02 EDA+CDC+Temporal 통합 아키텍처
- [flink/](flink/README.md) 지도만 있음(예정 13편). Apache Flink 2.3 공식 문서 읽기 지도를 둡니다.
  - 01 `table-sql` / 02 `deployment` / 03 `operations` (예정)
- [franz-go/](franz-go/README.md) 1편. Go Kafka 클라이언트 `kgo`·`kadm` 패키지 정리를 둡니다.



## 관련 문서

- [04_messaging MOC](../README.md) — 메시징 카테고리 전체 지도와 학습 흐름
- [messaging-keywords.md](../messaging-keywords.md) — 단계별 개념 키워드와 노트 연결 표
- [03_architecture/05_edd](../../03_architecture/05_edd/README.md) — EDA 설계 원칙·토폴로지 정본
- [05_data/docs](../../05_data/docs/README.md) — 데이터 영역 공식 문서·제품 노트 지도
