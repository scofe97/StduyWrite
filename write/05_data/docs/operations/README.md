---
title: 05_data/docs/operations — DB 운영·테스트 환경
tags: [moc, ops, dump, migration, test, embedded, data-lifecycle]
status: final
related:
  - ../README.md
  - ../../README.md
  - ../../03_persistence/README.md
updated: 2026-12-13
---

# DB 운영·테스트 환경

---

> DB 덤프와 로컬 이관, 로컬 개발환경 운영, 테스트용 임베디드 DB와 트랜잭션 격리, 데이터 수명 관리까지 데이터베이스 운영 주제를 묶는 주제 폴더입니다.

## 문서 목록

> 01 덤프·로컬 이관, 02 테스트 DB 두 묶음의 완료·초안 문서를 둡니다. 03 데이터 수명과 04 성능 실습은 아래 작성 후보 표에서 관리합니다.

### 01 덤프·로컬 이관

| 번호 | 문서 | 다루는 내용 |
|---|---|---|
| 01-01 | [DB 덤프와 로컬 이관](./01-01.DB%20%EB%8D%A4%ED%94%84%EC%99%80%20%EB%A1%9C%EC%BB%AC%20%EC%9D%B4%EA%B4%80.md) | `mariadb-dump` 옵션, Docker Compose `initdb.d`, 공유 dev DB 의존을 끊는 단계별 정책 |
| 01-02 | [DB 덤프와 로컬 이관 (심화)](./01-02.DB%20%EB%8D%A4%ED%94%84%EC%99%80%20%EB%A1%9C%EC%BB%AC%20%EC%9D%B4%EA%B4%80%20%28%EC%8B%AC%ED%99%94%29.md) | DEFINER 사고, `initdb.d` 함정, healthcheck 동작, 대용량 복원 튜닝, 마스킹 정책 |
| 01-03 | [로컬 개발환경 운영 모델](./01-03.%EB%A1%9C%EC%BB%AC%20%EA%B0%9C%EB%B0%9C%ED%99%98%EA%B2%BD%20%EC%9A%B4%EC%98%81%20%EB%AA%A8%EB%8D%B8.md) | seed·덤프·마스킹·원격·stub 비교, Cloud Dev / Preview Environment 선택 기준 |

### 02 테스트 DB

| 번호 | 문서 | 다루는 내용 |
|---|---|---|
| 02-01 | [임베디드 DB 테스트](./02-01.%EC%9E%84%EB%B2%A0%EB%94%94%EB%93%9C%20DB%20%ED%85%8C%EC%8A%A4%ED%8A%B8.md) | H2·HSQLDB 임베디드 모드와 SQL 초기화 스크립트를 활용한 격리 테스트 |
| 02-02 | [테스트 트랜잭션](./02-02.%ED%85%8C%EC%8A%A4%ED%8A%B8%20%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98.md) | 테스트 트랜잭션 롤백과 격리 경계, 영속성 컨텍스트 flush·clear 패턴 |



## 작성 후보

> 아직 쓰지 않아 파일이 없는 문서 계획입니다. 쓰기로 정하면 위 문서 목록 표로 옮깁니다.

| 묶음 | 예정 제목(가제) | 키워드 행 | 1차 자료 후보 |
|---|---|---|---|
| 03 데이터 수명 | 만료와 삭제 — TTL·소프트 삭제·하드 삭제 | 1단계 「데이터 만료 · TTL 기반 삭제 · 소프트 삭제 · 하드 삭제」 | PostgreSQL 파티션 drop, Redis·DynamoDB TTL 문서 |
| 03 데이터 수명 | 삭제권과 보존 기간 — 백업까지 지워지는가 · crypto-shredding | 1단계 「삭제권과 보존 기간」·「crypto-shredding」 | GDPR 17조 원문, AWS KMS 문서 |
| 03 데이터 수명 | 저장 시 암호화 — DEK·KEK·envelope | 1단계 「저장 시 암호화 · DEK · KEK · envelope encryption」 | AWS KMS envelope encryption 문서 |
| 03 데이터 수명 | 데이터 검증과 엔드투엔드 체크섬 | 1단계 「데이터 검증 · 엔드투엔드 체크섬」 | PostgreSQL data checksums 문서 |

> 2026-11-29 Postgres 스토리지 점검에서 찾은 성능 실습 후보입니다. 03 번대를 데이터 수명으로 잡았으므로 성능 실습은 04 번대로 둡니다.

| 예정 파일 | 다룰 범위 | 근거가 될 기존 노트 | 점검 |
|---|---|---|---|
| `04-01.pgbench 로 스토리지 병목 재현.md` | PostgreSQL 16 이상 컨테이너에서 pgbench 부하를 걸고 대기 이벤트 집계와 `pg_stat_io` 를 읽는 실습, `max_wal_size` 를 작게·크게 바꿔 체크포인트 스파이크를 비교하고 `iostat` 와 맞대는 실습, `track_io_timing` 과 EXPLAIN 으로 `random_page_cost` 를 바꿔 계획이 달라지는지 보는 실습 | [로컬 개발환경 운영 모델](./01-03.%EB%A1%9C%EC%BB%AC%20%EA%B0%9C%EB%B0%9C%ED%99%98%EA%B2%BD%20%EC%9A%B4%EC%98%81%20%EB%AA%A8%EB%8D%B8.md)·[인덱스 이론](../rdbms/02-01.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md)·[디스크 관측 도구](../../../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md)·[iostat 시트](../../../02_os/docs/cmd/resource/iostat.md) | [점검 §5](../../../99_ETC/2026-11-29_Postgres%20%EC%8A%A4%ED%86%A0%EB%A6%AC%EC%A7%80%20%EB%B3%91%EB%AA%A9%20%EB%8C%80%EB%B9%84%20write%20%EC%BB%A4%EB%B2%84%EB%A6%AC%EC%A7%80%20%EC%A0%90%EA%B2%80.md) |



## 관련 문서

> 이 폴더와 이어지는 상위 지도와 인접 주제입니다.

- [docs MOC](../README.md) — 05_data/docs 폴더 규칙과 전체 목록
- [05_data MOC](../../README.md) — 데이터 카테고리 전체 지도
- [03_persistence](../../03_persistence/README.md) — Spring·JPA 영속성 계층과 테스트 트랜잭션 연계
- [rdbms](../rdbms/README.md) — 격리 수준·인덱스·WAL 등 관계형 DB 내부 원리
