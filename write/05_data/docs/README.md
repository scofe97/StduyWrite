---
title: 05_data/docs MOC — 공식 문서·제품 사이트 정독
tags: [moc, data, official-docs, connection-pool]
status: draft
related:
  - ../README.md
  - caching/README.md
  - connection-pool/README.md
  - datastores/README.md
  - operations/README.md
  - rdbms/README.md
  - ../../08_cloud/docs/README.md
updated: 2026-12-13
---

# 공식 문서·제품 사이트 정독

---

> 소장한 책이 다루지 않는 데이터 주제를 공식 문서·소스·제품 사이트를 1차 자료로 삼아 한 편씩 쓰는 자리입니다. 책 한 권을 장 순서대로 따라가는 노트는 [book/](../book/designing-data-intensive-applications/README.md)이 맡습니다.

## 폴더 규칙

> 바로 아래에는 제품마다 폴더를 하나씩 둡니다. 다만 여러 제품을 나란히 비교해야 뜻이 서는 주제는 주제 이름의 폴더 하나로 묶습니다.

| 폴더 | 1차 자료 | 묶는 기준 |
|------|----------|----------|
| [caching/](caching/README.md) | Redis 공식 문서·AWS 캐싱 가이드 등 여러 캐시 제품과 계층의 전략 비교 | 주제 |
| [connection-pool/](connection-pool/README.md) | HikariCP·DBCP2·Go `database/sql`·PgBouncer 등의 공식 문서와 소스, DB 서버 매뉴얼 | 주제 |
| [datastores/](datastores/README.md) | MongoDB·Redis·Cassandra·Neo4j 등 비관계형 저장소(문서·키-값·시계열·벡터) 공식 문서 비교 | 주제 |
| [galera/](galera/README.md) | Galera Cluster 공식 문서(복제·쿼럼·상태 전송·상태 변수)와 MariaDB Galera 문서 | 제품 |
| [mariadb-operator/](mariadb-operator/README.md) | MariaDB Operator 공식 문서(Logical·Physical Backup, PITR, API Reference)와 MariaDB Galera 백업 문서 | 제품 |
| [operations/](operations/README.md) | MariaDB·PostgreSQL·Docker·H2 공식 문서와 로컬 운영·테스트·데이터 수명 가이드 | 주제 |
| [rdbms/](rdbms/README.md) | PostgreSQL·MySQL·MariaDB 등 관계형 DB 제품군 공식 문서와 분산 패턴 구현 노트 | 제품 |

제품 폴더를 기본으로 두는 까닭은 공식 문서를 다시 폈을 때 그 제품의 노트가 어디 있는지 고민하지 않게 하려는 것입니다. 이 규약은 [08_cloud/docs](../../08_cloud/docs/README.md)와 같습니다. 그런데 커넥션 풀처럼 같은 문제를 여러 제품이 다르게 푸는 주제는, 제품마다 쪼개면 비교가 흩어집니다. 그런 주제만 주제 폴더로 두고, 위 표의 「묶는 기준」 열에 `주제` 라고 적어 예외임을 밝힙니다.



## 문서 목록

> 각 폴더 README 에 예정 편과 읽기 순서가 있습니다.

| 폴더 | 상태 | 예정 편 |
|------|------|--------|
| [caching/](caching/README.md) | 완료 | 1편 (01-01 캐싱 전략) + 후보 3편 |
| [connection-pool/](connection-pool/README.md) | 초안 | 8편 중 2편 (01-02·01-03). 앱 안의 풀 5편, 서버 쪽 풀러·과부하·다른 런타임 3편 |
| [datastores/](datastores/README.md) | 완료 | 1편 (01-01 NoSQL 비교) + 후보 2편 |
| [galera/](galera/README.md) | 초안 | 3편 (01-01~01-03) |
| [mariadb-operator/](mariadb-operator/README.md) | 초안 | 1편 ([Backup·Restore](mariadb-operator/Backup·Restore.md)) |
| [operations/](operations/README.md) | 완료 | 5편 (01-01~01-03 덤프·로컬 운영, 02-01~02-02 테스트 DB) + 후보 5편 (03 데이터 수명 4편·04-01 pgbench) |
| [rdbms/](rdbms/README.md) | 완료 | 3편 (01-01 트랜잭션·02-01 인덱스·03-01 WAL) + 후보 7편 (03-02 체크포인트 외 6편) |



## 작성 후보

> `data-keywords.md` 의 빈 키워드 가운데 공식 문서·제품 매뉴얼을 1차 자료로 삼아 쓸 계획입니다. 아직 파일은 만들지 않았으며, 쓰기로 정하면 각 폴더 README 의 문서 목록으로 옮깁니다.

| 폴더 | 묶음 | 예정 제목(가제) | 키워드 행 | 1차 자료 후보 |
|---|---|---|---|---|
| [rdbms](rdbms/README.md) | 01 동시성 | 비관적 락과 작업 큐 — FOR UPDATE·SKIP LOCKED·NOWAIT | 6단계 「비관적 락 · FOR UPDATE · SKIP LOCKED · NOWAIT」 | PostgreSQL·MySQL 매뉴얼 잠금 절 |
| [rdbms](rdbms/README.md) | 01 동시성 | 데드락 탐지 | 6단계 「데드락 탐지」 (「갱신 손실」은 `rdbms/01-01` 이 이미 다룸) | PostgreSQL `deadlock_timeout`, InnoDB 데드락 문서 |
| [rdbms](rdbms/README.md) | 02 인덱스 | 페이지 스플릿과 인덱스 재구성 | 3단계 「페이지 스플릿 · 인덱스 프래그먼테이션 · 리빌드 · 리오가나이즈」 | PostgreSQL `REINDEX`, InnoDB 페이지 병합 문서 |
| [rdbms](rdbms/README.md) | 03 저장 | 버퍼 풀과 오토 배큠 | 3단계 「트랜잭션 로그 · 체크포인트 · 버퍼 풀 · 오토 배큠」 (체크포인트는 `03-02` 후보가 맡음) | PostgreSQL 매뉴얼 Routine Vacuuming |
| [rdbms](rdbms/README.md) | 04 복제 로그 | 바이너리 로그·GTID 와 복제 위치 | 5단계 「아카이브 로그 · 바이너리 로그 · 릴레이 로그 · GTID · 포지션 기반 복제」 | MySQL 8.4·MariaDB binlog·GTID 문서 |
| [rdbms](rdbms/README.md) | 05 스키마 기능 | 트리거와 소프트 삭제 유니크 제약 | 2단계 「DB 트리거」, 1단계 「소프트 삭제 유니크 제약 · 삭제 전파」 | PostgreSQL 부분 유니크 인덱스·트리거 문서 |
| [caching](caching/README.md) | 01 | TTL 지터 | 1단계 「썬더링 허드 · TTL 지터」 | Redis 문서, AWS 캐싱 모범 사례 |
| [caching](caching/README.md) | 02 HTTP 캐시 | Cache-Control·ETag·Vary 와 오리진 보호 | 1단계 「캐시 컨트롤 · 이태그 …」·「오리진 보호 · 오리진 접근 제어 · 핫링크 방지」 | RFC 9111, MDN HTTP caching, CloudFront OAC 문서 |
| [caching](caching/README.md) | 03 관리형 캐시 | ElastiCache 운영 — 복제·페일오버·샤딩·메모리 한도 | 1단계 「관리형 인메모리 캐시 운영 …」 | AWS ElastiCache 문서 |
| [datastores](datastores/README.md) | 02 | 벡터 DB 와 ANN 인덱스 — HNSW·IVF | 2단계 「벡터 데이터베이스」, 3단계 「벡터 유사도 … HNSW · IVF」 | pgvector README, FAISS 문서 |
| [datastores](datastores/README.md) | 03 | 시계열 데이터 모델 — 보존·다운샘플링 | 2단계 「시계열 데이터 모델 · 보존 정책 · 다운샘플링 · 쓰기 증폭」 | TimescaleDB·Prometheus 저장 문서 |
| [operations](operations/README.md) | 03 데이터 수명 | 만료와 삭제 — TTL·소프트 삭제·하드 삭제 | 1단계 「데이터 만료 · TTL 기반 삭제 · 소프트 삭제 · 하드 삭제」 | PostgreSQL 파티션 drop, Redis·DynamoDB TTL 문서 |
| [operations](operations/README.md) | 03 데이터 수명 | 삭제권과 보존 기간 — 백업까지 지워지는가 · crypto-shredding | 1단계 「삭제권과 보존 기간」·「crypto-shredding」 | GDPR 17조 원문, AWS KMS 문서 |
| [operations](operations/README.md) | 03 데이터 수명 | 저장 시 암호화 — DEK·KEK·envelope | 1단계 「저장 시 암호화 · DEK · KEK · envelope encryption」 | AWS KMS envelope encryption 문서 |
| [operations](operations/README.md) | 03 데이터 수명 | 데이터 검증과 엔드투엔드 체크섬 | 1단계 「데이터 검증 · 엔드투엔드 체크섬」 | PostgreSQL data checksums 문서 |

> 「쿼리 타임아웃」은 `connection-pool` 01-05 계획이 맡습니다.



## 관련 문서

> 이 폴더가 딛고 서거나 이어지는 이웃입니다.

- [05_data MOC](../README.md) — 데이터 카테고리 전체 지도
- [03_persistence](../03_persistence/README.md) — JDBC·JPA 영속성 계층. 풀 관련 옛 노트가 있는 이관 대상 폴더
- [08_cloud/docs](../../08_cloud/docs/README.md) — 같은 규약을 먼저 쓴 docs 폴더
