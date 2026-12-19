---
title: 아키텍처 개발 키워드
tags: [keywords, architecture, tradeoff, clean-architecture, hexagonal, ddd, eda, system-design, micro-frontends]
status: draft
source:
  - ./README.md
  - ./docs/tradeoff/README.md
  - ./docs/system-design-course/README.md
  - ./book/system-design/README.md
  - ./book/bytebytego-system-design/README.md
  - ./book/bmf_building-micro-frontends/README.md
related:
  - ./README.md
  - ../README.md
  - ../04_messaging/messaging-keywords.md
  - ../05_data/data-keywords.md
  - ../06_observability/observability-keywords.md
  - ../07_devops/devops-keywords.md
  - ../08_cloud/k8s-keywords.md
  - ../09_spring/spring-keywords.md
updated: 2026-12-19
---

# 아키텍처 개발 키워드
---

> 소프트웨어·애플리케이션·분산 아키텍처와 DDD·EDA·시스템 설계·마이크로 프론트엔드의 핵심 개념과 노트를 단계별로 묶은 키워드 표입니다.



## 1단계 · 설계 원칙과 트레이드오프

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 소프트웨어 아키텍처와 품질 속성 — 변경 용이성 · 결합도 · 응집도 · 제약 설계 | 필수 | [소프트웨어 아키텍처와 품질 속성](./01_foundation/01-01.소프트웨어%20아키텍처와%20품질%20속성.md) · [좋은 소프트웨어 설계란](./06_clean-arch-book/01-01.책_CH01_좋은_소프트웨어_설계란.md) · [품질 속성 감상](./06_clean-arch-book/책%20감상/02.%20품질%20속성.md) | 클린 아키텍처 핵심 가이드 1·2장 |
| 객체지향과 설계 원칙 — SOLID · 캡슐화 · 다형성 · 불변성 · 의존성 역전 | 필수 | [객체지향과 설계 원칙](./01_foundation/01-02.객체지향과%20설계%20원칙.md) | 클린 아키텍처 핵심 가이드 3장 |
| 아키텍트의 관점과 품질 속성 트레이드오프 — 우선순위 결정 · 과잉 확장 경계 | 필수 | [아키텍트의 관점과 품질 속성 트레이드오프](./01_foundation/01-03.아키텍트의%20관점과%20품질%20속성%20트레이드오프.md) | |
| 가용성 · 확장성 · 성능 · 비용 4축 트레이드오프 — PACELC · 5대 인프라 선택 · 숨은 SPOF | 필수 | [4축 아키텍처 트레이드오프](./docs/tradeoff/01-01.가용성·확장성·성능·비용%204축%20트레이드오프.md) | [AWS Well-Architected](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) · [PACELC 논문](https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf) |
| ADR(Architecture Decision Record) — 맥락 · 결정 · 양보 축 · 재검토 조건 기록 | 필수 | [ADR과 아키텍처 의사결정](./01_foundation/01-04.ADR과%20Spring%20Boot%20아키텍처%20의사결정.md) · [4축 트레이드오프 ADR 예시](./docs/tradeoff/01-01.가용성·확장성·성능·비용%204축%20트레이드오프.md) | |
| C4 모델 · ADR · arc42 문서화 3축 — System Context · Container · Component · Code | 추천 | [그림은 C4, 근거는 ADR, 구조는 arc42](./book/the-c4-model/00.영상%20요약%20—%20그림은%20C4%2C%20근거는%20ADR%2C%20구조는%20arc42.md) | The C4 Model |
| SLO · Error Budget · RTO · RPO 하한과 단위 경제(Unit Economics) | 필수 | [4축 아키텍처 트레이드오프](./docs/tradeoff/01-01.가용성·확장성·성능·비용%204축%20트레이드오프.md) · [SLO와 알림](../06_observability/01_Foundations/01-04.SLO와%20알림%20—%20Error%20Budget%2C%20Burn%20Rate.md) | Google SRE Book 3·4장 |
| 재해 복구 토폴로지 — Backup & Restore · Pilot Light · Warm Standby · Active-Active | 추천 | [AWS DR·Multi-Region·RDS PITR](../08_cloud/docs/public-cloud/AWS%20DR·Multi-Region·RDS%20PITR.md) · [4축 아키텍처 트레이드오프](./docs/tradeoff/01-01.가용성·확장성·성능·비용%204축%20트레이드오프.md) | AWS Reliability Pillar |
| 클라우드 비용 최적화와 FinOps — 태깅 · Cross-AZ 전송비 · Right-sizing · Spot | 추천 | [AWS 비용 최적화·태깅](../08_cloud/docs/public-cloud/AWS%20비용%20최적화·태깅.md) · [K8s FinOps·OpenCost·Right-sizing](../08_cloud/docs/public-cloud/K8s%20FinOps·OpenCost·Right-sizing.md) | AWS Cost Optimization Pillar |
| 부하 프로파일 실측과 성능 회귀 게이트 — Open-loop · p95·p99 꼬리 지연 | 추천 | [k6 부하 테스트·성능 회귀 게이트](../07_devops/docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md) · [4축 아키텍처 트레이드오프](./docs/tradeoff/01-01.가용성·확장성·성능·비용%204축%20트레이드오프.md) | |
| Structurizr DSL과 arc42 12개 섹션 정본 — Diagrams as Code | 선택 | | The C4 Model · arc42 |



## 2단계 · 애플리케이션 내부 구조

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 레이어드 아키텍처와 도메인 우선 패키지 구조 — 계층 책임 · 서비스 비대화 경계 | 필수 | [레이어드 아키텍처와 패키지 구조](./02_application/01-01.Spring%20Boot%20레이어드%20아키텍처와%20패키지%20구조.md) | 클린 아키텍처 핵심 가이드 4장 |
| 클린 아키텍처와 의존성 규칙 — 안쪽 원 보호 · 경계 DTO · 유스케이스 분리 | 필수 | [클린 아키텍처](./02_application/01-02.클린%20아키텍처.md) · [좋은 소프트웨어 설계 감상](./06_clean-arch-book/책%20감상/01%20좋은소프트웨어%20설계란%20무엇이고%2C%20왜%20필요한가%3F.md) | 클린 아키텍처 핵심 가이드 5·6장 |
| 헥사고날 아키텍처 — Ports & Adapters · 인바운드·아웃바운드 포트 | 필수 | [헥사고날 아키텍처](./02_application/01-03.헥사고날%20아키텍처.md) | |
| 모듈러 모놀리스와 Spring Modulith — 패키지 경계 강제 · 모듈 내부 이벤트 | 필수 | [모듈러 모놀리스와 Spring Modulith](./02_application/01-04.모듈러%20모놀리스와%20Spring%20Modulith.md) · [Modular Monolith with DDD](./04_ddd/99_youtube/05.Modular%20Monolith%20with%20DDD%20—%20테스트로%20강제하는%20아키텍처.md) | |
| 계층 내부 의존성 룰 — sub-layer DAG · 순환 의존 방지 | 추천 | [계층 내부 의존성 룰 — sub-layer DAG](./02_application/01-05.계층%20내부%20의존성%20룰%20—%20사이클%20방지를%20위한%20sub-layer%20DAG.md) | |
| 도구 레이어 — Implement Layer · Reader/Writer 패턴의 책임 경계 | 추천 | [도구 레이어 — Implement Layer와 Reader Writer](./02_application/01-06.도구%20레이어%20—%20Implement%20Layer와%20Reader%20Writer%20패턴.md) | |
| 다중 엔티티 조회 API 설계 — API Composition · BFF · GraphQL 선택 | 필수 | [다중 엔티티 조회 API 설계](./02_application/01-07.다중%20엔티티%20조회%20API%20설계.md) | |
| 실용적 5계층 절충형 아키텍처 — 유스케이스 1급 계층화 | 추천 | [실용적 아키텍처 패턴 — 5계층 절충형](./02_application/01-08.실용적%20아키텍처%20패턴%20—%205계층%20절충형.md) | |
| 아키텍처 피트니스 함수와 ArchUnit — 테스트로 경계·의존성 자동 검증 | 추천 | [Modular Monolith with DDD](./04_ddd/99_youtube/05.Modular%20Monolith%20with%20DDD%20—%20테스트로%20강제하는%20아키텍처.md) · [피트니스 함수와 관측](./book/bmf_building-micro-frontends/06-06.피트니스%20함수와%20관측%20—%206장을%20닫으며.md) | Building Micro-Frontends 6장 |
| IoC · AOP · Convention over Configuration 설계 철학 | 선택 | | |



## 3단계 · 도메인 주도 설계(DDD)

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 유비쿼터스 언어와 도메인 모델 — 코드와 도메인 용어 일치 | 필수 | [유비쿼터스 언어와 도메인 모델](./04_ddd/01-01.유비쿼터스%20언어와%20도메인%20모델.md) | Domain-Driven Design |
| 전략적 설계와 세부 도메인 식별 — Core · Supporting · Generic Subdomain | 필수 | [전략적 설계와 전술적 패턴](./04_ddd/01-02.전략적%20설계와%20전술적%20패턴.md) · [도메인 책임 분리와 세부 도메인 식별](./04_ddd/01-03.도메인%20책임%20분리와%20세부%20도메인%20식별.md) · [핵심 도메인 식별](./04_ddd/03-02.혼돈에서%20벗어나기%20—%20핵심%20도메인%20식별.md) | Learning Domain-Driven Design |
| Bounded Context와 Context Map — ACL · OHS · Published Language · Conformist | 필수 | [Bounded Context 와 Context Map](./04_ddd/01-04.Bounded%20Context%20와%20Context%20Map.md) | Domain-Driven Design |
| Aggregate 설계 규칙 — Aggregate Root · 불변식 · 트랜잭션 경계 · ID 참조 | 필수 | [Aggregate 설계 규칙](./04_ddd/02-01.Aggregate%20설계%20규칙.md) | Implementing Domain-Driven Design |
| Entity와 Value Object — 식별자 동등성 · 값 불변성 · record·sealed 활용 | 필수 | [Entity 와 Value Object](./04_ddd/02-02.Entity%20와%20Value%20Object.md) | Implementing Domain-Driven Design |
| Domain Service · Factory · Repository — 도메인 객체 생성·조합·영속 경계 | 필수 | [Domain Service, Factory, Repository](./04_ddd/02-03.Domain%20Service%2C%20Factory%2C%20Repository.md) | Domain-Driven Design |
| 빈약한 도메인 모델(Anemic Domain Model)과 상태 전이 모델(State Machine) | 추천 | [빈약한 도메인 모델](./04_ddd/99_youtube/01.빈약한%20도메인%20모델%20—%20엔티티는%20왜%20DB%20테이블과%20같은가.md) · [상태 전이 모델](./04_ddd/99_youtube/02.상태%20전이%20모델%20—%20비즈니스%20룰을%20State%20Machine으로.md) | |
| 모델 재발견 리팩토링과 데이터베이스 리팩토링 — Expand–Contract · 무중단 전환 | 추천 | [리팩토링 원칙](./04_ddd/03-01.리팩토링%20원칙%20—%20행동하기%20전에%20이해하기.md) · [데이터베이스 리팩토링](./04_ddd/03-03.데이터베이스%20리팩토링.md) | |
| 모놀리스에서 마이크로서비스로 — 분리 기준과 점진적 DDD 도입 전략 | 필수 | [모놀리스에서 마이크로서비스로](./04_ddd/03-04.모놀리스에서%20마이크로서비스로%20—%20언제%2C%20왜.md) · [DDD 도입 전략](./04_ddd/99_youtube/04.DDD%20그거%20그렇게%20하는%20거%20아닌데%20—%20도입%20전략.md) | |
| 도메인 이벤트와 CQRS 통합 · Bounded Context 단위 CI/CD | 추천 | [이벤트와 CQRS 통합](./04_ddd/04-02.이벤트와%20CQRS%20통합.md) · [DDD 와 CI/CD](./04_ddd/04-03.DDD%20와%20CI_CD.md) | |
| AI 코딩 시대의 DDD — 구조화 프롬프팅과 역할 기반 유비쿼터스 언어 도출 | 선택 | [AI 코딩 시대의 DDD](./04_ddd/04-04.AI%20코딩%20시대의%20DDD.md) · [AI 에이전트로 DDD 설계하기](./04_ddd/99_youtube/03.AI%20에이전트로%20DDD%20설계하기%20—%20그릴미%20실전.md) | |



## 4단계 · 서비스 경계와 EDA

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 분산 아키텍처 기초 — 서비스 분리 기준 · 공유 DB 금지 · 부분 실패 | 필수 | [분산 아키텍처 기초](./03_distributed/01-01.분산%20아키텍처%20기초.md) | |
| 서비스 간 연동 방식과 프로토콜 선택 — REST · gRPC · Messaging · GraphQL | 필수 | [서비스 간 연동 방식 비교](./03_distributed/01-02.서비스%20간%20연동%20방식%20비교.md) · [REST, gRPC, Messaging 선택 기준](./03_distributed/01-03.REST%2C%20gRPC%2C%20Messaging%20선택%20기준.md) · [API 스타일과 접근 보안](./book/bytebytego-system-design/03-02.API%20는%20SOAP·REST·GraphQL·RPC%20로%20갈리고%20토큰·HMAC·SSO·솔트%20해시가%20접근과%20비밀번호를%20지킨다.md) | |
| 분산 트랜잭션 경계와 결과적 일관성 — 로컬 트랜잭션 우선 · 멱등성 | 필수 | [트랜잭션 경계와 데이터 일관성](./03_distributed/01-04.트랜잭션%20경계와%20데이터%20일관성.md) | |
| 프론트엔드와 백엔드의 책임 경계 — 단일 진실 공급원(SSOT) · 액션 기반 응답 | 추천 | [프론트엔드와 백엔드의 책임 경계](./03_distributed/01-05.프론트엔드와%20백엔드의%20책임%20경계.md) | |
| API Gateway와 회복탄력성 경계 — 인증 위임 · Circuit Breaker · Bulkhead · Retry | 추천 | [인증 위임·OAuth2 Proxy·API Gateway](../02_os/docs/proxy/01-10.인증%20위임·OAuth2%20Proxy·API%20Gateway.md) · [Resilience4j 개요](../09_spring/03_network/resilience/01-01.Resilience4j%20개요%20—%205가지%20모듈과%20도입%20결정.md) · [Circuit Breaker](../09_spring/03_network/resilience/01-02.Circuit%20Breaker%20상세%20—%20상태%20전이와%20Sliding%20Window.md) · [Bulkhead](../09_spring/03_network/resilience/01-04.Bulkhead%20—%20Semaphore%20vs%20ThreadPool%20격리.md) | |
| 이벤트 기반 아키텍처(EDA)와 단일 작성자 원칙 — 이벤트 스트림 · 토폴로지 | 필수 | [이벤트 기반 아키텍처](./05_edd/01-01.이벤트%20기반%20아키텍처.md) · [토폴로지와 단일 작성자 원칙](./05_edd/01-02.토폴로지와%20단일%20작성자%20원칙.md) · [EDA 기초](./05_edd/05-01.EDA%20기초.md) | Building Event-Driven Microservices 1·2장 |
| 데이터 계약 · 스키마 설계 원칙 · 이벤트 진화 — Explicit Schema · Breaking Change | 필수 | [데이터 계약과 스키마 설계 원칙](./05_edd/01-03.데이터%20계약과%20스키마%20설계%20원칙.md) · [이벤트 진화 다루기](./05_edd/02-05.이벤트%20진화%20다루기.md) | Building Event-Driven Microservices 3장 |
| 기존 시스템 통합 — Data Liberation · Outbox vs CDC vs Trigger 선택 | 필수 | [Data Liberation 과 CDC](./05_edd/01-04.기존%20시스템%20통합%20—%20Data%20Liberation%20과%20CDC.md) · [CDC 구현](../04_messaging/docs/consistency/04-01.CDC.md) | Building Event-Driven Microservices 4장 |
| CQRS와 이벤트 소싱 — 쓰기·읽기 모델 분리 · 이벤트 시퀀스 원천 | 필수 | [CQRS](./05_edd/02-01.CQRS.md) · [이벤트 소싱](./05_edd/02-02.이벤트%20소싱.md) · [Kafka CQRS](../04_messaging/docs/cqrs-event-sourcing/01-01.Kafka%20CQRS.md) · [Event Sourcing 구현](../04_messaging/docs/cqrs-event-sourcing/01-02.Event%20Sourcing.md) | Building Event-Driven Microservices |
| 결정적 스트림 처리와 상태 기반 스트리밍 — Event Time · 워터마크 · State Store | 추천 | [결정적 스트림 처리](./05_edd/02-03.결정적%20스트림%20처리%20—%20워터마크와%20스트림%20타임.md) · [상태 기반 스트리밍](./05_edd/02-04.상태%20기반%20스트리밍.md) | Building Event-Driven Microservices 6·7장 |
| Saga · Transactional Outbox · Choreography vs Orchestration | 필수 | [Saga, Outbox, Request-Response Bridge](./05_edd/03-01.Saga%2C%20Outbox%2C%20Request-Response%20Bridge.md) · [Choreography vs Orchestration](./05_edd/03-02.Choreography%20vs%20Orchestration.md) · [Outbox 구현](../04_messaging/docs/consistency/02-01.Outbox.md) · [Workflow 오케스트레이션](../04_messaging/docs/temporal/01-01.Workflow%20오케스트레이션의%20필요성.md) | Building Event-Driven Microservices 8장 |
| 요청-응답과 이벤트 통합 · 202 Accepted + Polling 패턴 | 추천 | [요청-응답과 이벤트 통합](./05_edd/03-03.요청-응답과%20이벤트%20통합.md) · [EDA 기반 요청응답 통합](./05_edd/05-02.EDA%20기반%20요청응답%20통합.md) · [202 Accepted + Polling](./05_edd/05-03.202%20Accepted%20%2B%20Polling%20패턴.md) | Building Event-Driven Microservices 13장 |
| EDA 운영 — 지원 도구 · 테스팅 전략 · 배포 패턴(Rolling · Blue-Green · Schema) | 추천 | [지원 도구](./05_edd/04-01.지원%20도구%20—%20스키마%20레지스트리·할당량·오프셋%20관리.md) · [EDA 테스팅](./05_edd/04-02.이벤트%20기반%20마이크로서비스%20테스팅.md) · [EDA 배포 패턴](./05_edd/04-03.이벤트%20기반%20마이크로서비스%20배포%20패턴.md) | Building Event-Driven Microservices 14~16장 |



## 5단계 · 시스템 설계 핵심 부품

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 대규모 시스템 확장 단계 — DB 분리 · 로드밸런서 · 무상태 웹 계층 · CDN · 샤딩 | 필수 | [단일 서버에서 첫 병목 넘기](./book/system-design/01-01.단일%20서버에서%20출발한%20시스템은%20DB%20분리·로드밸런서·DB%20복제로%20첫%20병목을%20넘는다.md) · [수백만 사용자까지 확장](./book/system-design/01-02.캐시·CDN·무상태%20웹%20계층·데이터%20센터·메시지%20큐·샤딩이%20수백만%20사용자까지%20규모를%20늘린다.md) · [System Design Primer 지도](./book/sdp_system-design-primer/README.md) | System Design Interview 1장 |
| 개략적 규모 추정과 시스템 설계 4단계 프레임워크 — 2의 거듭제곱 · 지연 수치 · QPS | 필수 | [개략적 규모 추정](./book/system-design/02-01.개략적%20규모%20추정은%202의%20거듭제곱·지연%20시간·가용성%20수치로%20QPS%20와%20저장%20용량을%20어림한다.md) · [시스템 설계 면접 4단계](./book/system-design/03-01.시스템%20설계%20면접은%20범위%20확정·개략%20설계·상세%20설계·마무리%20네%20단계로%20진행한다.md) | System Design Interview 2·3장 |
| 처리율 제한기(Rate Limiter) — 토큰 버킷 · 누출 버킷 · 고정·이동 윈도 · 분산 429 | 필수 | [처리율 제한 알고리즘](./book/system-design/04-01.처리율%20제한기는%20토큰%20버킷·누출%20버킷·고정%20윈도·이동%20윈도%20로그·이동%20윈도%20카운터로%20요청을%20센다.md) · [처리율 제한 미들웨어](./book/system-design/04-02.처리율%20제한%20미들웨어는%20규칙과%20Redis%20카운터로%20429%20를%20돌려주고%20분산%20환경의%20경쟁%20조건과%20동기화를%20푼다.md) | System Design Interview 4장 |
| 안정 해시(Consistent Hashing) — 해시 링 · 가상 노드 · 키 재배치 최소화 | 필수 | [안정 해시](./book/system-design/05-01.안정%20해시는%20해시%20링과%20가상%20노드로%20서버가%20늘고%20줄%20때%20옮길%20키를%20줄인다.md) | System Design Interview 5장 |
| 키-값 저장소 설계 — CAP · N·W·R 정족수 · 벡터 시계 · 가십 · 머클 트리 · SSTable | 필수 | [CAP과 N·W·R 정족수](./book/system-design/06-01.키-값%20저장소는%20CAP%20선택%20아래%20안정%20해시로%20나누고%20N·W·R%20정족수로%20복제%20일관성을%20고른다.md) · [충돌·장애와 SSTable](./book/system-design/06-02.벡터%20시계·가십·임시%20위탁·머클%20트리가%20충돌과%20장애를%20다루고%20쓰기와%20읽기는%20SSTable%20을%20지난다.md) | System Design Interview 6장 |
| 합의 알고리즘 — Raft · Paxos · 리더 선출 · 쿼럼과 Split-brain 방지 | 필수 | [합의 알고리즘 — Raft·Paxos](../05_data/docs/distributed/01-01.합의%20알고리즘%20—%20Raft·Paxos·리더%20선출과%20쿼럼.md) | DDIA 10장 |
| 분산 유일 ID 생성기 — Snowflake 64비트 · UUID · 티켓 서버 비교 | 필수 | [분산 유일 ID와 스노플레이크](./book/system-design/07-01.분산%20유일%20ID%20는%20UUID·티켓%20서버%20대신%20타임스탬프와%20일련번호를%20묶은%2064비트%20스노플레이크로%20만든다.md) · [파티셔닝과 전역 유일 ID](./book/bytebytego-system-design/01-02.파티셔닝과%20읽기%20복제본은%20데이터베이스를%20넓히고%20전역%20유일%20ID%20는%20나뉜%20데이터에%20순서를%20준다.md) | System Design Interview 7장 |
| 캐시 전략과 읽기·쓰기 경로 — Cache-Aside · Write-Through · Write-Behind · Redis | 필수 | [캐싱 전략](../05_data/docs/caching/01-01.캐싱%20전략.md) · [캐시 전략과 Redis](./book/bytebytego-system-design/02-01.캐시%20전략은%20읽기·쓰기%20경로에서%20캐시%20자리를%20정하고%20Redis%20는%20메모리와%20단일%20스레드%20이벤트%20루프로%20빠르다.md) | ByteByteGo System Design |
| 데이터베이스 동시성·파티셔닝·읽기 복제본 — 격리 수준 · 낙관적 잠금 · 행 잠금 | 필수 | [트랜잭션과 격리 수준](../05_data/docs/rdbms/01-01.트랜잭션과%20격리%20수준.md) · [행 잠금·데드락 진단](../05_data/docs/rdbms/01-02.행%20잠금·데드락%20탐지와%20동시성%20경합%20진단.md) · [격리 수준과 저장소 선택](./book/bytebytego-system-design/01-01.격리%20수준과%20낙관적%20잠금이%20동시%20쓰기의%20이상%20현상을%20막고%20데이터%20모양이%20데이터베이스%20종류를%20고른다.md) | ByteByteGo System Design |
| 블록·파일·객체 저장소와 이레이저 코딩 · 분할 업로드 | 추천 | [블록·파일·객체 저장소](./book/bytebytego-system-design/04-01.블록·파일·객체%20저장소는%20접근%20단위가%20다르고%20이레이저%20코딩과%20분할%20업로드가%20큰%20데이터를%20싸고%20안전하게%20담는다.md) | ByteByteGo System Design |
| 웹 요청 진입 경로 — DNS · TCP · TLS · HTTP · 브라우저 렌더링 · CDN | 추천 | [URL 요청 경로와 CDN](./book/bytebytego-system-design/03-01.URL%20을%20치면%20DNS·TCP·TLS·HTTP%20를%20거쳐%20브라우저가%20화면을%20그리고%20CDN%20이%20그%20길을%20줄인다.md) | ByteByteGo System Design |
| 클라우드 책임 경계와 배포·장애 대응 — IaaS·PaaS·SaaS · 서버리스 · 점진 배포 | 추천 | [배포 전략 비교](../07_devops/docs/gitops/01-01.배포%20전략%20비교%20—%20Rolling·Recreate·Blue-Green·Canary·A-B·Shadow.md) · [클라우드 모델과 서버리스](./book/bytebytego-system-design/06-01.IaaS·PaaS·SaaS%20와%20가상%20머신·컨테이너·서버리스는%20운영%20책임을%20어디까지%20넘기는지로%20갈린다.md) · [배포 전략과 장애 대응](./book/bytebytego-system-design/06-02.배포%20전략은%20새%20버전을%20얼마나%20조금씩%20내보낼지%20정하고%20장애%20대응은%20진단%20도구와%20사후%20검토로%20이어진다.md) | ByteByteGo System Design |
| 메시징 전달 보장과 데이터 처리 아키텍처 — 순차 IO · 제로 카피 · Lambda · Kappa | 추천 | [Kafka 전달 보장](./book/bytebytego-system-design/05-01.Kafka%20는%20순차%20IO%20와%20제로%20카피로%20빠르고%20전달%20보장은%20최대%20한%20번·최소%20한%20번·정확히%20한%20번으로%20갈린다.md) · [빅데이터 처리 진화](./book/bytebytego-system-design/05-02.빅데이터%20기술은%20GFS·MapReduce·BigTable%20에서%20출발해%20OLTP·OLAP·스트림%20처리%20갈래로%20앞%20세대의%20한계를%20하나씩%20풀었다.md) | ByteByteGo System Design |



## 6단계 · 대규모 시스템 설계 사례

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| URL 단축기 — 301·302 리디렉션 · Base62 변환 · 해시 충돌 해소 | 필수 | [URL 단축기](./book/system-design/08-01.URL%20단축기는%20301·302%20리디렉션과%20해시%20충돌%20해소%20또는%20base62%20변환으로%20짧은%20키를%20만든다.md) | System Design Interview 8장 |
| 웹 크롤러 — URL 프론티어 · 예의·우선순위 · BFS · 중복·함정 필터링 | 추천 | [웹 크롤러](./book/system-design/09-01.웹%20크롤러는%20URL%20프론티어가%20우선순위와%20예의를%20지키며%20BFS%20로%20내려받고%20중복과%20함정을%20걸러%20낸다.md) | System Design Interview 9장 |
| 알림 시스템 — 다중 채널 큐 · 재시도 · 중복 방지 · 알림 로그 | 추천 | [알림 시스템](./book/system-design/10-01.알림%20시스템은%20제3자%20푸시·SMS·이메일%20서비스%20앞에%20메시지%20큐와%20작업%20서버를%20두어%20재시도와%20중복을%20다룬다.md) | System Design Interview 10장 |
| 뉴스 피드 — 팬아웃 온 라이트 vs 팬아웃 온 리드 · 5계층 캐시 | 필수 | [뉴스 피드](./book/system-design/11-01.뉴스%20피드는%20쓸%20때%20밀어%20넣는%20팬아웃과%20읽을%20때%20당기는%20팬아웃을%20섞고%20캐시를%20다섯%20층으로%20나눈다.md) · [트위터·구글 독스·슬랙·블룸 필터](./book/bytebytego-system-design/08-01.트위터%20타임라인·구글%20독스%20동시%20편집·슬랙%20알림%20판정·크롤러%20중복%20제거는%20팬아웃·OT·흐름도·블룸%20필터로%20푼다.md) | System Design Interview 11장 |
| 실시간 채팅과 메시징 서버 장애 복원 — WebSocket · DB 수신함 · 로컬 로그 | 필수 | [메시징 서버 장애 복원](./docs/system-design-course/02-01.메시징%20서버는%20Redis%20가%20멈추면%20DB%20수신함으로%20Kafka%20가%20멈추면%20로컬%20로그로%20버텨%20메시지를%20잃지%20않는다.md) · [채팅 시스템](./book/system-design/12-01.채팅%20시스템은%20웹소켓%20연결을%20상태%20유지%20서버에%20두고%20키-값%20저장소와%20메시지%20ID%20로%20대화와%20접속%20상태를%20다룬다.md) | System Design Interview 12장 |
| 호텔 예약과 이중 예약 방지 — 날짜별 재고 행 · 오버부킹 · 행 잠금 · 조건부 갱신 | 필수 | [호텔 예약과 이중 예약 방지](./docs/system-design-course/01-01.호텔%20예약은%20방%20타입의%20날짜별%20재고%20행을%20팔고%20그%20행을%20잠가%20이중%20예약을%20막는다.md) | System Design Course |
| 검색어 자동완성 — 트라이(Trie) · 노드 상위 k 캐시 · 비동기 수집 경로 | 추천 | [검색어 자동완성](./book/system-design/13-01.검색어%20자동완성은%20트라이%20노드에%20상위%20k%20개를%20캐시하고%20수집%20경로가%20주기적으로%20트라이를%20다시%20만든다.md) | System Design Interview 13장 |
| 동영상 스트리밍(YouTube) — BLOB 저장소 · DAG 트랜스코딩 · 사전 서명 URL · CDN | 추천 | [YouTube 업로드와 스트리밍](./book/system-design/14-01.YouTube%20업로드는%20원본을%20BLOB%20저장소에%20두고%20DAG%20로%20쪼갠%20트랜스코딩을%20거쳐%20CDN%20으로%20스트리밍한다.md) · [트랜스코딩 파이프라인 상세](./book/system-design/14-02.트랜스코딩은%20전처리·DAG%20스케줄러·자원%20관리자·작업%20서버로%20나뉘고%20사전%20서명%20URL·CDN%20비용·오류%20처리로%20다듬는다.md) | System Design Interview 14장 |
| 파일 동기화(Google Drive) — 블록 분할 · 변경분 업로드 · 강한 일관성 메타데이터 · 롱 폴링 | 추천 | [Google Drive 파일 동기화](./book/system-design/15-01.Google%20Drive%20는%20파일을%20블록으로%20쪼개%20변경분만%20올리고%20강한%20일관성의%20메타데이터와%20롱%20폴링으로%20동기화한다.md) | System Design Interview 15장 |
| 결제 시스템과 플래시 세일 — 멱등 키 · 대사 · 복식 장부 · PSP · 비동기 재고 차감 | 필수 | [온라인 결제와 장부](./book/bytebytego-system-design/07-01.온라인%20결제는%20카드%20네트워크·SWIFT·외환%20경로로%20돈이%20움직이고%20지갑과%20장부가%20그%20흐름을%20기록한다.md) · [결제 정확성과 대사·토큰화](./book/bytebytego-system-design/07-02.결제%20정확성은%20멱등%20키로%20이중%20청구를%20막고%20대사로%20장부%20불일치를%20찾고%20토큰화로%20카드%20정보를%20지킨다.md) · [결제 시스템과 플래시 세일](./book/bytebytego-system-design/07-03.결제%20시스템은%20결제%20이벤트를%20결제%20주문으로%20나눠%20PSP%20에%20맡기고%20플래시%20세일은%20비동기%20큐와%20재고%20차감%20순서로%20과판매를%20막는다.md) | ByteByteGo System Design |
| 협업 편집(OT) · 메일(SMTP·IMAP) · 지도 타일 · 메트릭 모니터링 시스템 | 선택 | [트위터·구글 독스·슬랙·블룸 필터](./book/bytebytego-system-design/08-01.트위터%20타임라인·구글%20독스%20동시%20편집·슬랙%20알림%20판정·크롤러%20중복%20제거는%20팬아웃·OT·흐름도·블룸%20필터로%20푼다.md) · [Gmail과 Google Maps](./book/bytebytego-system-design/08-02.Gmail%20은%20SMTP%20로%20보내고%20IMAP·POP%20으로%20받으며%20Google%20Maps%20는%20타일을%20줌%20레벨별로%20미리%20그려%20내려준다.md) · [메트릭 모니터링 시스템](./book/bytebytego-system-design/08-03.메트릭%20모니터링은%20시계열%20데이터베이스에%20쓰기를%20몰아%20담고%20수집·질의·경보·시각화로%20나뉜다.md) | ByteByteGo System Design |
| 근접 검색(지오해시 · 쿼드트리)과 증권 거래소(호가창 · 시퀀서) | 선택 | [근접 검색](./book/bytebytego-system-design/09-01.근접%20검색은%20지오해시와%20쿼드트리로%20지도를%20격자로%20나누고%20색인이%20작으면%20샤딩%20대신%20읽기%20복제본으로%20넓힌다.md) · [증권 거래소](./book/bytebytego-system-design/09-02.증권%20거래소는%20호가창으로%20매수·매도를%20맞추고%20시퀀서로%20순서를%20고정하며%20임계%20경로를%20한%20서버의%20단일%20스레드로%20줄인다.md) | ByteByteGo System Design |



## 7단계 · 마이크로 프론트엔드

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 분산 프론트엔드 동기와 7대 원칙 — 팀 자율성 · 독립 배포 · 경계 소유권 | 필수 | [모놀리스에서 분산 프론트엔드까지](./book/bmf_building-micro-frontends/01-01.모놀리스에서%20분산%20프론트엔드까지.md) · [일곱 원칙과 프론트엔드로의 번역](./book/bmf_building-micro-frontends/01-02.일곱%20원칙과%20프론트엔드로의%20번역.md) | Building Micro-Frontends 1장 |
| 마이크로 프론트엔드 결정 프레임워크 네 기둥 — 정의 · 조합 · 라우팅 · 통신 | 필수 | [네 기둥과 첫 기둥](./book/bmf_building-micro-frontends/02-01.네%20기둥과%20첫%20기둥%20—%20무엇을%20하나로%20볼%20것인가.md) · [경계와 검증](./book/bmf_building-micro-frontends/02-02.경계를%20어디에%20긋고%20어떻게%20확인하는가.md) · [조합·라우팅·통신](./book/bmf_building-micro-frontends/02-03.합치고%20잇고%20주고받기.md) · [여덟 회사의 선택](./book/bmf_building-micro-frontends/02-04.여덟%20회사가%20고른%20길.md) | Building Micro-Frontends 2장 |
| 수직 분할 vs 수평 분할 — 페이지 소유권 · 디자인 시스템 · 팀 조율 비용 | 필수 | [프레임워크 실제 적용](./book/bmf_building-micro-frontends/03-01.프레임워크를%20실제%20선택에%20대다.md) · [수직 분할 다섯 기법](./book/bmf_building-micro-frontends/03-02.수직%20분할%20—%20앱%20셸과%20조각을%20잇는%20다섯%20기법.md) · [수직 분할 진화·성능](./book/bmf_building-micro-frontends/03-03.수직%20분할%20—%20진화와%20디자인%20시스템과%20성능.md) · [수평 분할의 값](./book/bmf_building-micro-frontends/03-04.수평%20분할%20—%20한%20화면을%20여럿이%20나눌%20때의%20값.md) | Building Micro-Frontends 3장 |
| 클라이언트 조합 기법 — Module Federation · iframe · Web Components · Web Fragments | 추천 | [Module Federation](./book/bmf_building-micro-frontends/03-05.Module%20Federation%20—%20호스트와%20리모트로%20잇는다.md) · [iframe 격리](./book/bmf_building-micro-frontends/03-06.iframe%20—%20가장%20강한%20격리를%20사는%20값.md) · [웹 컴포넌트와 Web Fragments](./book/bmf_building-micro-frontends/03-07.웹%20컴포넌트와%20Web%20Fragments%20—%20표준으로%20감싼다.md) | Building Micro-Frontends 3장 |
| CSR 애플리케이션 셸 — 호스트 역할 · 버전·라우팅·메타 셸 · 레거시 진화 | 추천 | [프로젝트 적용](./book/bmf_building-micro-frontends/04-01.결정%20프레임워크를%20실제%20프로젝트에%20넣는다.md) · [애플리케이션 셸](./book/bmf_building-micro-frontends/04-02.애플리케이션%20셸%20—%20호스트가%20하는%20일.md) · [버전·라우팅·메타 셸](./book/bmf_building-micro-frontends/04-03.세%20조각%20—%20버전과%20라우팅과%20메타%20셸.md) · [진화와 호스팅](./book/bmf_building-micro-frontends/04-04.진화와%20호스팅%20—%20레거시와%20장바구니와%20CDN.md) | Building Micro-Frontends 4장 |
| SSR 조합과 엣지 렌더링 — UI 컴포저 · URL 분할 · Next.js 멀티 존 · 계층 캐시 | 추천 | [서버 사이드 조합](./book/bmf_building-micro-frontends/03-08.서버%20사이드%20—%20조합을%20오리진으로%20옮긴다.md) · [모던 SSR과 엣지](./book/bmf_building-micro-frontends/03-09.모던%20SSR%20프레임워크와%20엣지%20—%203장을%20닫으며.md) · [SSR 선택 기준](./book/bmf_building-micro-frontends/05-01.언제%20서버에서%20그릴%20것인가.md) · [UI 컴포저](./book/bmf_building-micro-frontends/05-02.HTML%20조각%20—%20UI%20컴포저가%20꿰맨다.md) · [URL 분할](./book/bmf_building-micro-frontends/05-03.URL로%20나누기%20—%20F1이%20걸어간%20길.md) · [Next.js 멀티 존](./book/bmf_building-micro-frontends/05-04.Next.js%20멀티%20존%20—%20존을%20프록시로%20잇는다.md) · [API·캐시·성능](./book/bmf_building-micro-frontends/05-05.API와%20캐시와%20성능%20—%20BBC가%20견디는%20법.md) | Building Micro-Frontends 3·5장 |
| 마이크로 프론트엔드 자동화 — 개발자 경험 · 모노레포 vs 폴리레포 · E2E · 관측 | 추천 | [자동화 원칙](./book/bmf_building-micro-frontends/06-01.자동화%20원칙%20—%20빠른%20피드백이%20먼저다.md) · [개발자 경험](./book/bmf_building-micro-frontends/06-02.개발자%20경험%20—%20마찰을%20어디서%20없앨%20것인가.md) · [모노레포](./book/bmf_building-micro-frontends/06-03.모노레포%20—%20한%20저장소가%20주는%20것과%20받는%20값.md) · [폴리레포와 CI](./book/bmf_building-micro-frontends/06-04.폴리레포와%20CI%20—%20나눈%20뒤에%20누가%20소유하나.md) · [E2E 테스트](./book/bmf_building-micro-frontends/06-05.E2E%20테스트%20—%20경계를%20넘는%20시나리오는%20누구%20것인가.md) · [피트니스 함수와 관측](./book/bmf_building-micro-frontends/06-06.피트니스%20함수와%20관측%20—%206장을%20닫으며.md) | Building Micro-Frontends 6장 |
| 마이크로 프론트엔드 디스커버리 · 점진 배포 · BFF · 모놀리스 마이그레이션 | 선택 | | Building Micro-Frontends 7~13장 |



## 넣지 않은 것

> 다른 카테고리가 정본을 맡거나 구현 도구 계층에 속하는 항목입니다.

| 대상 | 이유 |
|---|---|
| Kafka · Redpanda · Avro · Spring Kafka · Temporal 브로커·클라이언트 구현 | [메시징 키워드](../04_messaging/messaging-keywords.md)가 정본입니다. 여기는 EDA 설계 원칙과 토폴로지 결정 기준을 다룹니다 |
| 저장 엔진(B-tree·LSM) · 복제·샤딩·트랜잭션 내부 이론 · SQL 튜닝 | [데이터 키워드](../05_data/data-keywords.md)가 정본입니다. 여기는 시스템 설계 의사결정에 쓰는 수준만 연결합니다 |
| Prometheus · OpenTelemetry · 로그·트레이스 플랫폼 구축 | [관측 가능성 키워드](../06_observability/observability-keywords.md)가 맡습니다. 여기는 SLO 하한과 단위 경제 의사결정 연계만 봅니다 |
| CI/CD 파이프라인 · GitOps · Argo CD · IaC 구현 | [DevOps 키워드](../07_devops/devops-keywords.md)가 맡습니다. 여기는 배포 전략과 성능 게이트의 아키텍처 트레이드오프만 연결합니다 |
| Kubernetes 내부 구조 · Service Mesh · 클라우드 공급자 제품 상세 설정 | [Kubernetes 키워드](../08_cloud/k8s-keywords.md)와 [public-cloud](../08_cloud/docs/public-cloud/README.md)가 맡습니다 |
| Spring 컨테이너 · AOP · `@Transactional` · WebFlux 프레임워크 구현 | [Spring 키워드](../09_spring/spring-keywords.md)가 정본입니다 |
