---
title: 메시징 개발 키워드
tags: [keywords, messaging, kafka, redpanda, avro, schema-registry, spring-kafka, outbox, saga, cdc, kafka-streams, flink, temporal]
status: draft
source:
  - ./docs/README.md
related:
  - ./README.md
  - ./docs/README.md
  - ../05_data/data-keywords.md
  - ../09_spring/spring-keywords.md
  - ../06_observability/observability-keywords.md
  - ../02_os/network-keywords.md
updated: 2026-12-18
---

# 메시징 개발 키워드
---

> Kafka·Redpanda·Avro·Spring Kafka·일관성 패턴·스트림 처리·워크플로우의 핵심 키워드와 노트를 단계별로 묶은 표입니다.

## 1단계 · 브로커·토픽·클라이언트

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 분산 커밋 로그 · 파티션 · 복제 · ISR · acks — 브로커 구현체와 독립적인 메시징 핵심 구조 | 필수 | [메시지 큐 아키텍처](./docs/kafka/01-01.%EB%A9%94%EC%8B%9C%EC%A7%80%20%ED%81%90%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md) | [Kafka Design](https://kafka.apache.org/documentation/#design) · [Redpanda Architecture](https://docs.redpanda.com/current/get-started/architecture/) |
| 리더 선출 · Raft 합의 · Quorum · KRaft — 다수결 합의와 ISR 기반 리더십 비교 | 필수 | [리더 선출](./docs/kafka/01-02.%EB%A6%AC%EB%8D%94%20%EC%84%A0%EC%B6%9C.md) | [Raft 논문](https://raft.github.io/raft.pdf) · [KRaft](https://developer.confluent.io/learn/kraft/) |
| Log Retention · Log Compaction · Tombstone · 세그먼트 — 브로커 로그 정리 정책과 키 삭제 | 필수 | [메시지 정리](./docs/kafka/01-03.%EB%A9%94%EC%8B%9C%EC%A7%80%20%EC%A0%95%EB%A6%AC%20%E2%80%94%20Log%20Retention%C2%B7Compaction%C2%B7Tombstone.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch10 · [Kafka Compaction](https://kafka.apache.org/documentation/#compaction) |
| 토픽 설계 · Entity · Event · Command 토픽 · 명명 규칙 · 파티션 수 — 토픽 세분화와 키 선택 트레이드오프 | 필수 | [토픽 디자인](./docs/kafka/01-04.%ED%86%A0%ED%94%BD%20%EB%94%94%EC%9E%90%EC%9D%B8.md) | [Kafka Topic Config](https://kafka.apache.org/documentation/#configuration_topic) |
| Producer send-path · ProducerRecord · RecordMetadata · RecordAccumulator — 직렬화·파티션·배치 전송 내부 경로 | 필수 | [Producer 아키텍처](./docs/kafka/02-01.Producer%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch3 · [Producer API](https://kafka.apache.org/documentation/#producerapi) |
| Producer 생성 · Fire-and-Forget · 동기·비동기 전송 · Callback · Retriable 오류 — 필수 설정 3종과 오류 분기 | 필수 | [Producer 생성과 전송 모드](./docs/kafka/02-02.Producer%20%EC%83%9D%EC%84%B1%EA%B3%BC%20%EC%A0%84%EC%86%A1%20%EB%AA%A8%EB%93%9C.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch3 · [Producer Configs](https://kafka.apache.org/documentation/#producerconfigs) |
| Producer 파티셔너 · Murmur2 · Sticky Partitioner · 커스텀 파티셔너 — 키 기반 매핑과 파티션 증설 함정 | 필수 | [Producer 파티셔너](./docs/kafka/02-03.Producer%20%ED%8C%8C%ED%8B%B0%EC%85%94%EB%84%88.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch3 · [partitioner.class](https://kafka.apache.org/documentation/#producerconfigs_partitioner.class) |
| Consumer Group · Group Coordinator · JoinGroup · SyncGroup · 파티션 할당 전략 — 소비 병렬성과 오프셋 추적 | 필수 | [Consumer Group](./docs/kafka/03-01.Consumer%20Group.md) | [Kafka Consumer Design](https://kafka.apache.org/documentation/#design_consumerposition) · [Consumer Group Protocol](https://developer.confluent.io/courses/architecture/consumer-group-protocol/) |
| 리밸런스 프로토콜 · Eager · Cooperative Sticky · Static Group Membership · Rebalance Listener — Stop-the-World 완화와 KIP-429·KIP-345 | 필수 | [리밸런스 프로토콜](./docs/kafka/03-02.%EB%A6%AC%EB%B0%B8%EB%9F%B0%EC%8A%A4%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C.md) · [시각화](./docs/kafka/_assets/03-02-rebalance.html) | [KIP-429](https://cwiki.apache.org/confluence/display/KAFKA/KIP-429) · [KIP-345](https://cwiki.apache.org/confluence/display/KAFKA/KIP-345) |
| 오프셋 커밋 · enable.auto.commit · commitSync · commitAsync · 지정 오프셋 커밋 — 중복과 유실의 분기점 | 필수 | [오프셋 커밋 API](./docs/kafka/03-03.%EC%98%A4%ED%94%84%EC%85%8B%20%EC%BB%A4%EB%B0%8B%20API.md) · [시각화](./docs/kafka/_assets/03-03-offset-commit.html) | *Kafka: The Definitive Guide 2nd Ed.* Ch4 · [enable.auto.commit](https://kafka.apache.org/documentation/#consumerconfigs_enable.auto.commit) |
| Consumer poll 루프 · 스레드 안전(1 consumer per thread) · seek · wakeup — 하트비트 유지와 안전한 종료 | 필수 | [Consumer poll 루프와 종료](./docs/kafka/03-04.Consumer%20poll%20%EB%A3%A8%ED%94%84%EC%99%80%20%EC%A2%85%EB%A3%8C.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch4 · [Consumer API](https://kafka.apache.org/documentation/#consumerapi) |
| Consumer 설정 심화 · fetch.min.bytes · fetch.max.bytes · max.poll.interval.ms · client.rack · offsets.retention.minutes — 처리량·지연·멀티 DC 튜닝 | 추천 | [Consumer 설정 심화](./docs/kafka/03-05.Consumer%20%EC%84%A4%EC%A0%95%20%EC%8B%AC%ED%99%94.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch4 · [Consumer Configs](https://kafka.apache.org/documentation/#consumerconfigs) |
| AdminClient 기초 · 비동기 KafkaFuture · 결과적 일관성 · 토픽 CRUD — 명령형 클러스터 관리 입문 | 추천 | [AdminClient 기초와 토픽 관리](./docs/kafka/04-01.AdminClient%20%EA%B8%B0%EC%B4%88%EC%99%80%20%ED%86%A0%ED%94%BD%20%EA%B4%80%EB%A6%AC.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch5 · [Admin API](https://kafka.apache.org/documentation/#adminapi) |
| AdminClient 운영 · ConfigResource 수정 · 컨슈머 그룹 lag 조회 · 오프셋 리셋 · 클러스터 메타데이터 | 추천 | [AdminClient 설정·컨슈머그룹·클러스터](./docs/kafka/04-02.AdminClient%20%EC%84%A4%EC%A0%95%C2%B7%EC%BB%A8%EC%8A%88%EB%A8%B8%EA%B7%B8%EB%A3%B9%C2%B7%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch5 · [Admin API](https://kafka.apache.org/documentation/#adminapi) |
| AdminClient 고급 · createPartitions · deleteRecords · electLeaders · alterPartitionReassignments · MockAdminClient | 선택 | [AdminClient 고급 작업과 테스트](./docs/kafka/04-03.AdminClient%20%EA%B3%A0%EA%B8%89%20%EC%9E%91%EC%97%85%EA%B3%BC%20%ED%85%8C%EC%8A%A4%ED%8A%B8.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch5 · [Admin API](https://kafka.apache.org/documentation/#adminapi) |
| Go Kafka 클라이언트 · franz-go · kgo · kadm · kfake — 순수 Go 발행·소비·수동 커밋과 lag 계산 | 선택 | [franz-go kgo·kadm](./docs/franz-go/kgo%C2%B7kadm.md) | [kgo v1.22.2](https://pkg.go.dev/github.com/twmb/franz-go/pkg/kgo@v1.22.2) · [kadm v1.19.0](https://pkg.go.dev/github.com/twmb/franz-go/pkg/kadm@v1.19.0) |



## 2단계 · 메시지 계약·스키마·추적

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| EIP Message Pattern · Command · Document · Event · Format Indicator · Message Expiration — 메시지 의도 분류와 표준화 | 필수 | [EIP Message Pattern](./docs/contract/01-01.EIP%20Message%20Pattern.md) | [EIP Messaging Patterns](https://www.enterpriseintegrationpatterns.com/patterns/messaging/) · [CloudEvents](https://cloudevents.io/) |
| Schema Registry · 호환성 검사 · Subject Naming Strategy · Schema Resolution — 인프라 계층의 메시지 계약 강제 | 필수 | [Schema Registry](./docs/contract/01-02.Schema%20Registry.md) | [Confluent Schema Registry](https://docs.confluent.io/platform/current/schema-registry/index.html) · [Redpanda Schema Registry](https://docs.redpanda.com/current/manage/schema-reg/) |
| Apache Avro · Confluent Wire Format · SpecificRecord · Union · IDL — 스키마 분리 바이너리 직렬화 | 필수 | [Avro](./docs/contract/01-03.Avro.md) | [Avro Specification](https://avro.apache.org/docs/current/specification/) · [Avro Serdes](https://docs.confluent.io/platform/current/schema-registry/serdes-develop/serdes-avro.html) |
| Event Envelope · CloudEvents · Binary vs Structured Mode · Kafka Protocol Binding — 메타데이터 헤더와 페이로드 분리 | 필수 | [EventEnvelope 적용](./docs/contract/01-04.EventEnvelope%20%EC%A0%81%EC%9A%A9.md) | [CloudEvents v1.0.2](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md) · [Kafka Protocol Binding](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/bindings/kafka-protocol-binding.md) |
| Avro 직렬화·역직렬화 예외처리 — Producer 동기 롤백과 Consumer 즉시 DLQ 비대칭 전략 | 필수 | [Avro 직렬화 예외처리 전략](./docs/contract/02-01.Avro%20%EC%A7%81%EB%A0%AC%ED%99%94%20%EC%98%88%EC%99%B8%EC%B2%98%EB%A6%AC%20%EC%A0%84%EB%9E%B5.md) | [Spring Kafka Error Handling](https://docs.spring.io/spring-kafka/reference/kafka/annotation-error-handling.html) · [Confluent Serdes](https://docs.confluent.io/platform/current/schema-registry/serdes-develop/index.html) |
| Avro 스키마 진화 · BACKWARD · FORWARD · FULL 호환성 · default · alias · enum — 안전한 필드 변경과 배포 순서 | 필수 | [Avro 스키마 진화 패턴](./docs/contract/02-02.Avro%20%EC%8A%A4%ED%82%A4%EB%A7%88%20%EC%A7%84%ED%99%94%20%ED%8C%A8%ED%84%B4.md) | [Avro Schema Resolution](https://avro.apache.org/docs/current/specification/#schema-resolution) · [Confluent Avro Formats](https://docs.confluent.io/platform/current/schema-registry/avro.html) |
| 다중 이벤트 토픽 · TopicNameStrategy · RecordNameStrategy · TopicRecordNameStrategy — 한 토픽에 여러 Avro 레코드 공존과 디스패치 | 추천 | [한 토픽 다수 message 형태](./docs/contract/02-03.%ED%95%9C%20%ED%86%A0%ED%94%BD%20%EB%8B%A4%EC%88%98%20message%20%ED%98%95%ED%83%9C.md) | [Subject Name Strategy](https://docs.confluent.io/platform/current/schema-registry/serdes-develop/index.html#sr-schemas-subject-name-strategy) · [Class-Level @KafkaListener](https://docs.spring.io/spring-kafka/reference/kafka/receiving-messages/class-level-kafkalistener.html) |
| AsyncAPI v3.0 · SpringWolf · Schema-First — 채널·메시지 계약의 단일 명세와 자동 문서화 | 추천 | [AsyncAPI 명세](./docs/contract/02-04.AsyncAPI%20%EB%AA%85%EC%84%B8.md) | [AsyncAPI v3.0.0](https://www.asyncapi.com/docs/reference/specification/v3.0.0) · [SpringWolf](https://www.springwolf.dev/docs/quickstart) |
| 스키마 거버넌스 · CI 호환성 검사 자동화 · Schema Registry RBAC · Contract Testing · 데이터 카탈로그 | 추천 | [스키마 거버넌스](./docs/contract/02-05.%EC%8A%A4%ED%82%A4%EB%A7%88%20%EA%B1%B0%EB%B2%84%EB%84%8C%EC%8A%A4.md) | |
| trace-id · traceparent · W3C Trace Context · MDC 상관 키 — Outbox·Kafka 경계의 분산 추적 컨텍스트 전파 | 필수 | [분산 추적·Baggage·라우팅 헤더](./docs/contract/03-01.%EB%B6%84%EC%82%B0%20%EC%B6%94%EC%A0%81%C2%B7Baggage%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85%20%ED%97%A4%EB%8D%94.md) | [W3C Trace Context](https://www.w3.org/TR/trace-context/) · [Spring Kafka Micrometer](https://docs.spring.io/spring-kafka/reference/kafka/micrometer.html) |
| OpenTelemetry Baggage · 라우팅 헤더(`x-env`·`x-swimlane`) · RecordInterceptor — 비동기 컨텍스트·라우팅 키 전파 | 추천 | [분산 추적·Baggage·라우팅 헤더](./docs/contract/03-01.%EB%B6%84%EC%82%B0%20%EC%B6%94%EC%A0%81%C2%B7Baggage%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85%20%ED%97%A4%EB%8D%94.md) | [W3C Baggage](https://www.w3.org/TR/baggage/) · [OTel Messaging Spans](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/) |



## 3단계 · 분산 일관성과 전달 보장

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Choreography Saga · 보상 트랜잭션 · 자율 협력 — 중앙 조정자 없는 이벤트 연쇄와 2PC 회피 | 필수 | [Choreography Saga](./docs/consistency/01-01.Choreography%20Saga.md) | [Microservices.io Saga](https://microservices.io/patterns/data/saga.html) · [Azure Saga Architecture](https://learn.microsoft.com/en-us/azure/architecture/reference-architectures/saga/saga) |
| Orchestration Saga · 상태 머신 · Saga 테이블 · Pivot 트랜잭션 — 명시적 조정자 기반 단계 제어와 보상 | 필수 | [Orchestration Saga](./docs/consistency/01-02.Orchestration%20Saga.md) | [Microservices.io Saga](https://microservices.io/patterns/data/saga.html) · [Camunda Saga Orchestration](https://camunda.com/best-practices/orchestrating-the-saga/) |
| Saga 엔진 비교 · 손코딩 오케스트레이션 · Temporal · Cadence · Camunda 8 · Conductor · Step Functions | 추천 | [Saga 엔진 비교](./docs/consistency/01-03.Saga%20%EC%97%94%EC%A7%84%20%EB%B9%84%EA%B5%90.md) | |
| Transactional Outbox · Dual-Write 문제 · @TransactionalEventListener — DB 트랜잭션과 이벤트 발행의 원자성 | 필수 | [Outbox](./docs/consistency/02-01.Outbox.md) | [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html) · [Debezium Outbox](https://debezium.io/blog/2019/02/19/reliable-microservices-data-exchange-with-the-outbox-pattern/) |
| Outbox 스케일링 · 다중 폴러 병렬화 · Aggregate 순서 보존 · 쿼리·발행·업데이트 배치 최적화 | 추천 | [Outbox 스케일링](./docs/consistency/02-02.Outbox%20%EC%8A%A4%EC%BC%80%EC%9D%BC%EB%A7%81.md) | [Debezium Outbox](https://debezium.io/blog/2019/02/19/reliable-microservices-data-exchange-with-the-outbox-pattern/) |
| Outbox 변종 비교 · Polling Relay · Log-based CDC · PostgreSQL LISTEN/NOTIFY · DB 트리거 · Native 트랜잭션 | 추천 | [Outbox 변종 비교](./docs/consistency/02-03.Outbox%20%EB%B3%80%EC%A2%85%20%EB%B9%84%EA%B5%90.md) | |
| Outbox 재시도 레이어 분리 · Producer retries vs DB Outbox retry — 호출 내부 단기 재시도와 영속 재시도 경계 | 추천 | [Outbox 재시도 레이어 분리](./docs/consistency/02-04.Outbox%20%EC%9E%AC%EC%8B%9C%EB%8F%84%20%EB%A0%88%EC%9D%B4%EC%96%B4%20%EB%B6%84%EB%A6%AC.md) | |
| Outbox 폴러 · 0건 SELECT 비용 · Polling Cadence · Adaptive Backoff — 유휴 폴링 부하와 지연 균형 | 추천 | [Outbox 폴러 0건 SELECT와 polling cadence](./docs/consistency/02-05.Outbox%20%ED%8F%B4%EB%9F%AC%200%EA%B1%B4%20SELECT%20%EC%99%80%20polling%20cadence.md) | [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html) · [Spring Scheduling](https://docs.spring.io/spring-framework/reference/integration/scheduling.html) · [PostgreSQL LISTEN](https://www.postgresql.org/docs/current/sql-listen.html) |
| Inbox 패턴 · Idempotent Consumer · Preemptive Acquire — DB 고유 제약으로 구현하는 소비 측 중복 차단 | 필수 | [Inbox](./docs/consistency/03-01.Inbox.md) | [Idempotent Consumer](https://microservices.io/patterns/data/idempotent-consumer.html) · [Spring Kafka Reference](https://docs.spring.io/spring-kafka/reference/) |
| Inbox 트랜잭션 오염 · rollback-only · INSERT IGNORE · 멱등 어댑터 — Unique 위반 catch 시 JPA 트랜잭션 방어 | 추천 | [Inbox 트랜잭션 오염과 멱등 어댑터](./docs/consistency/03-02.Inbox%20%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98%20%EC%98%A4%EC%97%BC%EA%B3%BC%20%EB%A9%B1%EB%93%B1%20%EC%96%B4%EB%8C%91%ED%84%B0.md) | [Spring Transaction](https://docs.spring.io/spring-framework/reference/data-access/transaction.html) · [MariaDB INSERT IGNORE](https://mariadb.com/kb/en/insert-ignore/) |
| 컨슈머 트랜잭션 경계 · Inbox 사정거리 · MANDATORY 전파 · 영수증 vs 실행 큐 — 외부 부수 효과의 보호 한계 | 추천 | [컨슈머 진입점 트랜잭션 경계와 Inbox의 사정거리](./docs/consistency/03-03.%EC%BB%A8%EC%8A%88%EB%A8%B8%20%EC%A7%84%EC%9E%85%EC%A0%90%20%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98%20%EA%B2%BD%EA%B3%84%EC%99%80%20Inbox%EC%9D%98%20%EC%82%AC%EC%A0%95%EA%B1%B0%EB%A6%AC.md) | [Spring Kafka Transactions](https://docs.spring.io/spring-kafka/reference/kafka/transactions.html) |
| 전달 의미론 · At-most-once · At-least-once · Exactly-once(EOS) · Consumer 멱등성 — Kafka EOS 적용 범위와 DB 경계 | 필수 | [Exactly-once 의미론과 Consumer Idempotency](./docs/consistency/03-04.Exactly-once%20%EC%9D%98%EB%AF%B8%EB%A1%A0%EA%B3%BC%20Consumer%20Idempotency.md) | [Kafka Semantics](https://kafka.apache.org/documentation/#semantics) · [Spring Kafka Transactions](https://docs.spring.io/spring-kafka/reference/kafka/transactions.html) |
| Idempotent Producer · PID · 시퀀스 번호 · enable.idempotence · max.in.flight.requests — 발행 측 재시도 중복 제거 | 필수 | [Idempotent Producer](./docs/consistency/03-05.Idempotent%20Producer%20%E2%80%94%20PID%C2%B7%EC%8B%9C%ED%80%80%EC%8A%A4%C2%B7%EC%A4%91%EB%B3%B5%20%EB%B0%A9%EC%A7%80.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch8 · [enable.idempotence](https://kafka.apache.org/documentation/#producerconfigs_enable.idempotence) |
| Kafka Transactions · Zombie Fencing · Epoch · KIP-447 · isolation.level · LSO · 2PC — 멀티파티션 원자 쓰기와 트랜잭션 코디네이터 | 필수 | [Kafka Transactions 내부](./docs/consistency/03-06.Kafka%20Transactions%20%EB%82%B4%EB%B6%80%20%E2%80%94%20Zombie%20Fencing%C2%B72PC.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch8 · [Kafka Semantics](https://kafka.apache.org/documentation/#semantics) |
| CDC(Change Data Capture) · Debezium · binlog · WAL · EventRouter SMT — 트랜잭션 로그 기반 변경 스트리밍 | 필수 | [CDC](./docs/consistency/04-01.CDC.md) | [Debezium Documentation](https://debezium.io/documentation/reference/stable/index.html) |



## 4단계 · Spring 운영과 예외

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Kafka 공통 정책 스타터 · AutoConfiguration · 기본값 주입 · 명시적 오버라이드 — 조직 단위 retry·DLT·관측 표준화 | 추천 | [Kafka 공통 정책 스타터 패턴](./docs/spring-kafka/01-01.Kafka%20%EA%B3%B5%ED%86%B5%20%EC%A0%95%EC%B1%85%20%EC%8A%A4%ED%83%80%ED%84%B0%20%ED%8C%A8%ED%84%B4.md) | [Spring Boot Auto-Configuration](https://docs.spring.io/spring-boot/docs/current/reference/html/features.html#features.developing-auto-configuration) · [Spring Kafka Reference](https://docs.spring.io/spring-kafka/reference/) |
| Spring Kafka 스케일링 · concurrency · 런타임 컨슈머 · Blocking vs Non-blocking Retry · 메시지 필터링 | 필수 | [Spring Kafka 운영 고급](./docs/spring-kafka/01-02.Spring%20Kafka%20%EC%9A%B4%EC%98%81%20%EA%B3%A0%EA%B8%89.md) | |
| Manual Ack · AckMode 7종 · Auto Commit vs Manual Ack — 비즈니스 처리 완료 기준 오프셋 커밋 전략 | 필수 | [Manual Ack와 Offset Commit 정책](./docs/spring-kafka/01-03.Manual%20Ack%EC%99%80%20Offset%20Commit%20%EC%A0%95%EC%B1%85.md) | |
| Batch Listener · 부분 실패 처리 · BatchListenerFailedException — 단건 대비 처리량과 배치 ack 정책 | 추천 | [Batch Listener와 부분 실패 처리](./docs/spring-kafka/01-04.Batch%20Listener%EC%99%80%20%EB%B6%80%EB%B6%84%20%EC%8B%A4%ED%8C%A8%20%EC%B2%98%EB%A6%AC.md) | |
| 다중 직렬화 컨슈머 · ContainerFactory 빈 분리 · 어노테이션 프로퍼티 오버라이드 · 런타임 생성 — Avro·JSON 동시 소비 | 추천 | [다중 직렬화 컨슈머 구성 3방식](./docs/spring-kafka/01-05.%EB%8B%A4%EC%A4%91%20%EC%A7%81%EB%A0%AC%ED%99%94%20%EC%BB%A8%EC%8A%88%EB%A8%B8%20%EA%B5%AC%EC%84%B1%203%EB%B0%A9%EC%8B%9D.md) | |
| Avro Consumer 수신 패턴 · SpecificRecord 직접 수신 vs 외부 JSON byte[] 수동 파싱 · 토픽 분리 원칙 | 추천 | [Avro Consumer 수신 패턴](./docs/spring-kafka/01-06.Avro%20Consumer%20%EC%88%98%EC%8B%A0%20%ED%8C%A8%ED%84%B4.md) | |
| 토픽 파이프라인 · @SendTo · Fan-out · Fan-in · ReplyingKafkaTemplate — 다단계 처리와 Request-Reply 패턴 | 추천 | [토픽 파이프라인](./docs/spring-kafka/01-07.%ED%86%A0%ED%94%BD%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8.md) | [Spring Kafka @SendTo](https://docs.spring.io/spring-kafka/reference/kafka/receiving-messages/annotation-send-to.html) · [ReplyingKafkaTemplate](https://docs.spring.io/spring-kafka/reference/kafka/sending-messages/replying-template.html) |
| 공통 정책 설정 모듈 5종 구조 · EnvironmentPostProcessor · ErrorConfig · RetryTemplateConfig · HeaderMapperConfig | 선택 | [공통 정책 설정 5개 클래스 종합](./docs/spring-kafka/02-01.message-lib%20config%205%EA%B0%9C%20%ED%81%B4%EB%9E%98%EC%8A%A4%20%EC%A2%85%ED%95%A9.md) | [Spring Kafka Reference](https://docs.spring.io/spring-kafka/reference/html/) · [Confluent Schema Registry](https://docs.confluent.io/platform/current/schema-registry/) |
| 공통 정책 설정 모듈 학습 검증 · 기동 순서·책임 검증 Q&A 및 실습 점검 | 선택 | [공통 정책 설정 학습 검증](./docs/spring-kafka/02-02.message-lib%20config%20%ED%95%99%EC%8A%B5%20%EA%B2%80%EC%A6%9D.md) | [Spring Kafka Reference](https://docs.spring.io/spring-kafka/reference/html/) |
| 공통 정책 설정 모듈 운영 이식 · 신규 서비스 도입·PR 리뷰·운영 모니터링 체크리스트 | 선택 | [공통 정책 설정 운영 이식 가이드](./docs/spring-kafka/02-03.message-lib%20config%20%EC%9A%B4%EC%98%81%20%EC%9D%B4%EC%8B%9D%20%EA%B0%80%EC%9D%B4%EB%93%9C.md) | [Redpanda Docs](https://docs.redpanda.com/current/) · [Confluent Schema Registry](https://docs.confluent.io/platform/current/schema-registry/) |
| Spring Kafka DLT · DefaultErrorHandler · DeadLetterPublishingRecoverer · DLT Producer 설정 — 전역 DLT와 @RetryableTopic 공존 | 필수 | [Spring Kafka DLT와 Producer Config](./docs/error-handling/01-01.Spring%20Kafka%20DLT%EC%99%80%20Producer%20Config.md) | |
| Kafka 예외 처리 통합 파이프라인 · @Retryable · @RetryableTopic · @DltHandler · Outbox 상태머신 연계 | 필수 | [Kafka 예외 처리 통합](./docs/error-handling/01-02.Kafka%20%EC%98%88%EC%99%B8%20%EC%B2%98%EB%A6%AC%20%ED%86%B5%ED%95%A9.md) | |
| DLT 헤더 폭증 · 무한 루프 사고 회고 — DeadLetterPublishingRecoverer 헤더 누적과 이중 경로 차단 | 추천 | [DLT 헤더 폭증 사고 회고](./docs/error-handling/01-03.KafkaErrorConfig%20DLT%20%ED%97%A4%EB%8D%94%20%ED%8F%AD%EC%A6%9D%20%EC%82%AC%EA%B3%A0.md) | |
| Backoff 전략 · FixedBackOff · ExponentialBackOff · ExponentialBackOffWithMaxRetries · Jitter — 재시도 간격과 Head-of-Line Blocking 균형 | 필수 | [Backoff 전략 비교와 선택](./docs/error-handling/01-04.Backoff%20%EC%A0%84%EB%9E%B5%20%EB%B9%84%EA%B5%90%EC%99%80%20%EC%84%A0%ED%83%9D.md) | |
| Poison Message · Poison Pill · 격리 큐(Quarantine Queue) — 역직렬화·영구 오류 분류와 DLT 흡수 한계 대응 | 필수 | [Poison Message 처리](./docs/error-handling/02-01.Poison%20Message%20%EC%B2%98%EB%A6%AC%20%E2%80%94%20DLT%20%ED%9D%A1%EC%88%98%EC%9D%98%20%ED%95%9C%EA%B3%84%EC%99%80%20%EA%B2%A9%EB%A6%AC%20%ED%81%90.md) | [Spring Kafka Reference](https://docs.spring.io/spring-kafka/reference/) · [Kafka Docs](https://kafka.apache.org/documentation/) |
| Retry Storm 방지 · Backoff Jitter · 동시성 제한 · 컨슈머 Circuit Breaker — 다운스트림 복구 방해 차단 3축 | 필수 | [Retry Storm 방지](./docs/error-handling/02-02.Retry%20Storm%20%EB%B0%A9%EC%A7%80%20%E2%80%94%20%EB%B0%B1%EC%98%A4%ED%94%84%20jitter%C2%B7%EB%8F%99%EC%8B%9C%EC%84%B1%20%EC%A0%9C%ED%95%9C%C2%B7%EC%84%9C%ED%82%B7.md) | [Spring Kafka Reference](https://docs.spring.io/spring-kafka/reference/) · [Kafka Docs](https://kafka.apache.org/documentation/) |



## 5단계 · 커넥터와 Redpanda

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Event Source · Event Sink · 커넥터 프레임워크 — 브로커 토픽을 허브로 잇는 대칭 입출력 모델 | 필수 | [Source와 Sink](./docs/connect/01-01.SourceSink.md) | |
| 커넥터 vs 커스텀 코드 · 도입 의사결정 프레임워크 — 연동 개발·운영 비용 절감과 한계 | 추천 | [커넥터가 필요한 이유와 실전 사례](./docs/connect/01-02.%EC%BB%A4%EB%84%A5%ED%84%B0%EA%B0%80%20%ED%95%84%EC%9A%94%ED%95%9C%20%EC%9D%B4%EC%9C%A0%EC%99%80%20%EC%8B%A4%EC%A0%84%20%EC%82%AC%EB%A1%80.md) | |
| Kafka Connect · Worker · Task · Distributed vs Standalone Mode — 커넥터 분산 실행과 장애 복원 | 필수 | [Kafka Connect 아키텍처와 운영 모드](./docs/connect/02-01.Kafka%20Connect%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%EC%99%80%20%EC%9A%B4%EC%98%81%20%EB%AA%A8%EB%93%9C.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch11 · [Kafka Connect](https://kafka.apache.org/documentation/#connect) |
| Kafka Connect REST API · Converter · SMT(Single Message Transformations) · errors.tolerance — 커넥터 CRUD와 경량 변환 체인 | 필수 | [Kafka Connect REST API·worker 설정·SMT](./docs/connect/02-02.Kafka%20Connect%20REST%20API%C2%B7worker%20%EC%84%A4%EC%A0%95%C2%B7SMT.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch11 · [Connect REST API](https://kafka.apache.org/documentation/#connect_rest) |
| JDBC Source Connector vs Debezium CDC — incrementing·timestamp·bulk 폴링 한계와 로그 기반 CDC 비교 | 필수 | [JDBC Source vs Debezium CDC 실전](./docs/connect/02-03.JDBC%20Source%20vs%20Debezium%20CDC%20%EC%8B%A4%EC%A0%84.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch11 · [Debezium Documentation](https://debezium.io/documentation/) |
| Redpanda 아키텍처 · 단일 바이너리 · Seastar · Thread-per-Core · Raft per Partition · Tiered Storage — Kafka API 호환 브로커 구현 | 필수 | [Redpanda 아키텍처](./docs/redpanda/01-01.Redpanda%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md) | [Redpanda Architecture](https://docs.redpanda.com/current/get-started/architecture/) · [Seastar](https://seastar.io/) |
| Redpanda Console 인증 게이트 · Ingress Basic Auth · OAuth2 Proxy · Istio RequestAuthentication — 무료 라이선스 환경의 관리 UI 보호 | 추천 | [Redpanda Console 인증](./docs/redpanda/01-02.Redpanda%20Console%20%EC%9D%B8%EC%A6%9D.md) | |
| Redpanda Connect · Input · Buffer · Pipeline · Output · Stream 모드 — Go 단일 바이너리 YAML 선언형 데이터 파이프라인 | 추천 | [Redpanda Connect 개념](./docs/redpanda/02-01.Redpanda%20Connect%20%EA%B0%9C%EB%85%90.md) | |
| Bloblang · Mapping Processor · 내장 함수 — Redpanda Connect 선언형 데이터 변환 스크립팅 | 추천 | [Redpanda Connect 문법](./docs/redpanda/02-02.Redpanda%20Connect%20%EB%AC%B8%EB%B2%95.md) | |
| Redpanda Connect 실전 파이프라인 · Webhook 수집 · 토픽 변환 · Outbox 폴링 · CDC 연계 시나리오 | 선택 | [Redpanda Connect 실습 시나리오](./docs/redpanda/02-03.Redpanda%20Connect%20%EC%8B%A4%EC%8A%B5%20%EC%8B%9C%EB%82%98%EB%A6%AC%EC%98%A4.md) | |
| Redpanda Connect 에러 핸들링 · errored() · error() · Output 재시도 · Loki 구조화 로그 수집 | 추천 | [에러 핸들링과 로그 수집](./docs/redpanda/03-01.%EC%97%90%EB%9F%AC%20%ED%95%B8%EB%93%A4%EB%A7%81%EA%B3%BC%20%EB%A1%9C%EA%B7%B8%20%EC%88%98%EC%A7%91.md) | |
| Redpanda Connect 장애 복구 · 고가용성(HA) · dedupe at-least-once 파괴 경고 · Webhook 신뢰성 | 추천 | [장애 복구와 고가용성](./docs/redpanda/03-02.%EC%9E%A5%EC%95%A0%20%EB%B3%B5%EA%B5%AC%EC%99%80%20%EA%B3%A0%EA%B0%80%EC%9A%A9%EC%84%B1.md) | |



## 6단계 · 보안·관측과 트래픽 격리

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| SASL 인증 · SCRAM · PLAIN · OAUTHBEARER · JAAS · ACL · SASL_SSL — 브로커 본체 인증·인가와 전송 암호화 | 필수 | [Kafka·Redpanda SASL 인증](./docs/kafka/05-01.Kafka%C2%B7Redpanda%20SASL%20%EC%9D%B8%EC%A6%9D.md) | [Kafka SASL Security](https://kafka.apache.org/documentation/#security_sasl) · [Confluent SASL](https://docs.confluent.io/platform/current/kafka/authentication_sasl/index.html) · [Redpanda Auth](https://docs.redpanda.com/current/manage/security/authentication/) |
| Quota · Throttling · Produce·Consume·Request Quota · 동적 설정 — 폭주 클라이언트 격리와 TimeoutException 대응 | 추천 | [Quota와 Throttling](./docs/kafka/05-02.Quota%EC%99%80%20Throttling.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch3 · [Kafka Quotas](https://kafka.apache.org/documentation/#design_quotas) |
| Kafka 4대 보장 · VerifiableProducer · VerifiableConsumer · Trogdor · Burrow · JMX — 설정·장애 주입·운영 3계층 신뢰성 검증 | 필수 | [신뢰성 검증과 모니터링](./docs/kafka/05-03.%EC%8B%A0%EB%A2%B0%EC%84%B1%20%EA%B2%80%EC%A6%9D%EA%B3%BC%20%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch7 · [Kafka Monitoring](https://kafka.apache.org/documentation/#monitoring) |
| Kafka Infra·Broker 메트릭 · JMX MBean · UnderReplicatedPartitions · UnderMinIsr · ActiveControllerCount · NetworkProcessorAvgIdle | 필수 | [Kafka 메트릭 카탈로그 — Infra·Broker](./docs/kafka/05-04.Kafka%20%EB%A9%94%ED%8A%B8%EB%A6%AD%20%EC%B9%B4%ED%83%88%EB%A1%9C%EA%B7%B8%20%E2%80%94%20Infra%C2%B7Broker.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch15 · [Kafka Monitoring](https://kafka.apache.org/documentation/#monitoring) |
| Kafka Client·Streams 메트릭 · Consumer Lag · Lead · Connect·Streams 지표 · 알림 연동 · 배포 환경별 모니터링 | 필수 | [Kafka 클라이언트·운영 모니터링](./docs/kafka/05-05.Kafka%20%ED%81%B4%EB%9D%BC%EC%9D%B4%EC%96%B8%ED%8A%B8%C2%B7%EC%9A%B4%EC%98%81%20%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%E2%80%94%20Client%C2%B7Streams%C2%B7%EB%B0%B0%ED%8F%AC%ED%99%98%EA%B2%BD.md) | *Kafka: The Definitive Guide 2nd Ed.* Ch15 · [Kafka Monitoring](https://kafka.apache.org/documentation/#monitoring) |
| Envoy Kafka 프로토콜 한계 · 비동기 Canary · Swimlane 격리 · RecordFilterStrategy · Baseline Fallback — 헤더·그룹 기반 비동기 트래픽 격리 | 추천 | [Envoy Kafka 한계와 비동기 Canary·Swimlane 격리](./docs/kafka/06-01.Envoy%20Kafka%20%ED%95%9C%EA%B3%84%EC%99%80%20%EB%B9%84%EB%8F%99%EA%B8%B0%20Canary%C2%B7Swimlane%20%EA%B2%A9%EB%A6%AC.md) | [Envoy Kafka Broker Filter](https://www.envoyproxy.io/docs/envoy/latest/configuration/listeners/network_filters/kafka_broker_filter) · [Spring Kafka Filtering](https://docs.spring.io/spring-kafka/reference/kafka/receiving-messages/filtering.html) |



## 7단계 · 스트림·CQRS·워크플로우

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Kafka Streams · Topology · Sub-topology · Task · KStream · KTable · State Store · Stream-Table Join — 앱 내장 실시간 스트림 처리 | 필수 | [Kafka Streams](./docs/stream-processing/01-01.Kafka%20Streams.md) | [Kafka Streams](https://kafka.apache.org/documentation/streams/) · [Confluent Streams](https://docs.confluent.io/platform/current/streams/index.html) |
| Kafka Streams Spring Boot 통합 · @EnableKafkaStreams · StreamsBuilder · SpecificAvroSerde · Stateless vs Stateful 처리 | 추천 | [Kafka Streams Spring Boot](./docs/stream-processing/01-02.Kafka%20Streams%20Spring%20Boot.md) | [Spring Kafka Streams](https://docs.spring.io/spring-kafka/reference/streams.html) · [Streams Developer Guide](https://kafka.apache.org/documentation/streams/developer-guide/) |
| 스트림 처리 진화 · Consumer 루프 · Kafka Streams · ksqlDB · Apache Flink · IVM 스트림 DB(Materialize · RisingWave) 비교 | 추천 | [스트림 처리 진화](./docs/stream-processing/01-03.%EC%8A%A4%ED%8A%B8%EB%A6%BC%20%EC%B2%98%EB%A6%AC%20%EC%A7%84%ED%99%94.md) | |
| Apache Flink SQL · Table API · Kafka SQL Connector · Windowing TVF · Joins — 연속 SQL 질의와 동적 테이블 (예정 5편) | 추천 | [Flink 읽기 지도](./docs/flink/README.md) | [Flink 2.3 SQL Overview](https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/sql/overview/) · [Windowing TVFs](https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/sql/reference/queries/window-tvf/) |
| Apache Flink 배포 · Standalone · Native Kubernetes · Kubernetes HA Services — JobManager 고가용성과 클러스터 운영 (예정 3편) | 선택 | [Flink 읽기 지도](./docs/flink/README.md) | [Flink 2.3 Deployment](https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/deployment/overview/) · [Native Kubernetes](https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/deployment/resource-providers/native_kubernetes/) |
| Apache Flink 운영 · Checkpoints · Savepoints · State Backends · Task Failure Recovery · Back Pressure · 잡 업그레이드 (예정 5편) | 추천 | [Flink 읽기 지도](./docs/flink/README.md) | [Flink 2.3 Checkpoints](https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/ops/state/checkpoints/) · [State Backends](https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/ops/state/state_backends/) |
| Kafka CQRS · 읽기·쓰기 모델 분리 · Projection 컨슈머 · Materialized View — 독립 스케일링과 최종 일관성 트레이드오프 | 필수 | [Kafka CQRS](./docs/cqrs-event-sourcing/01-01.Kafka%20CQRS.md) | [Martin Fowler CQRS](https://martinfowler.com/bliki/CQRS.html) · [Microservices.io CQRS](https://microservices.io/patterns/data/cqrs.html) |
| Event Sourcing · Event Store · Event Replay · Snapshot — 상태 대신 과거 시제 이벤트 시퀀스를 진실의 출처로 두기 | 추천 | [Event Sourcing](./docs/cqrs-event-sourcing/01-02.Event%20Sourcing.md) | [Martin Fowler Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html) · [Microservices.io Event Sourcing](https://microservices.io/patterns/data/event-sourcing.html) |
| Workflow 오케스트레이션 · 코드 기반 상태 머신 · 장기 실행 흐름 · 폭증 트래픽 부하 흡수 — EDA 컨슈머·손코딩 Saga의 한계 극복 | 추천 | [Workflow 오케스트레이션의 필요성](./docs/temporal/01-01.Workflow%20%EC%98%A4%EC%BC%80%EC%8A%A4%ED%8A%B8%EB%A0%88%EC%9D%B4%EC%85%98%EC%9D%98%20%ED%95%84%EC%9A%94%EC%84%B1.md) | [Temporal Why](https://docs.temporal.io/temporal#why-do-i-need-temporal) · [What is a Workflow](https://temporal.io/blog/what-is-a-workflow) |
| Temporal 핵심 개념 · Workflow 결정성 · Activity · Worker · Task Queue · Event History · Replay · Signal · Query · Timer | 추천 | [Temporal 핵심 개념 — Workflow와 Activity](./docs/temporal/01-02.Temporal%20%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90%20-%20Workflow%EC%99%80%20Activity.md) | [Temporal Workflows](https://docs.temporal.io/concepts/workflows) · [Temporal Activities](https://docs.temporal.io/concepts/activities) · [Temporal Workers](https://docs.temporal.io/concepts/workers) |
| Temporal Spring Boot 통합 · WorkflowServiceStubs · WorkflowClient · WorkerFactory · Workflow ID 멱등성 · Local Activity | 추천 | [Temporal Spring Boot 통합](./docs/temporal/01-03.Temporal%20Spring%20Boot%20%ED%86%B5%ED%95%A9.md) | [Temporal Java SDK](https://docs.temporal.io/dev-guide/java) · [Spring Kafka @KafkaListener](https://docs.spring.io/spring-kafka/reference/kafka/receiving-messages/listener-annotation.html) |
| EDA + CDC + Temporal 통합 · Debezium→Kafka→Temporal 파이프라인 · Start vs Signal · 3계층 재시도 · Task Queue 백프레셔 | 선택 | [EDA + CDC + Temporal 통합 아키텍처](./docs/temporal/02-01.EDA%20%2B%20CDC%20%2B%20Temporal%20%ED%86%B5%ED%95%A9%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md) | [Temporal & Kafka](https://temporal.io/blog/temporal-and-kafka) · [Debezium Architecture](https://debezium.io/documentation/reference/stable/architecture.html) |



## 넣지 않은 것

> 다른 문서가 정본이거나 이 로드맵의 축과 다른 항목입니다.

| 대상 | 이유 |
|---|---|
| EDA 원칙 · 단일 작성자 · 토폴로지 설계 이론 | [EDA 아키텍처](../03_architecture/05_edd/README.md)가 정본입니다. 여기는 브로커·클라이언트·운영 구현 축을 다룹니다 |
| 분산 시스템 일반 이론 — CAP · 합의 · 복제 · 스트림 일반론 | [데이터 로드맵](../05_data/data-keywords.md) 5~9단계가 맡습니다. 여기는 Kafka·Redpanda·Debezium·Flink 구현에 집중합니다 |
| Spring `@Transactional` · `@Async` · Resilience4j 일반론 · 테스트 도구 | [Spring 로드맵](../09_spring/spring-keywords.md) 4·6·7·9단계가 맡습니다. 4단계는 Spring Kafka 통합과 예외·DLT 운영까지입니다 |
| Prometheus · Grafana · Loki · Tempo · Alertmanager 플랫폼 구축 | [관측 가능성 로드맵](../06_observability/observability-keywords.md)이 맡습니다. 6단계는 Kafka MBean·클라이언트 지표 수집 대상까지입니다 |
| Envoy · Istio 서비스 메시 L4/L7 트래픽 제어 일반론 | [네트워크 로드맵](../02_os/network-keywords.md)이 맡습니다. 6단계는 비동기 메시징 경계의 Envoy 한계와 격리 패턴만 봅니다 |
