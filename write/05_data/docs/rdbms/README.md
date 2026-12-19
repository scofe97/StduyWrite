---
title: 05_data/docs/rdbms — 관계형 DB 구현과 내부 원리
tags: [moc, rdbms, postgresql, mysql, mariadb, transaction, mvcc, index, wal]
status: final
related:
  - ../README.md
  - ../../README.md
  - ../../book/designing-data-intensive-applications/README.md
updated: 2026-12-19
---

# 관계형 DB 구현과 내부 원리

---

> PostgreSQL·MySQL·MariaDB 같은 관계형 데이터베이스 구현의 동시성, 인덱스, 저장 엔진 원리를 묶는 제품군 폴더입니다.

## 문서 목록

> 01 동시성(MVCC·격리·락), 02 인덱스·실행 계획, 03 저장·WAL·체크포인트 세 묶음으로 나눕니다. 03-01 WAL 패턴 편은 특정 제품 공식 문서가 아니라 분산 시스템 패턴 구현 노트(Java 코드 포함)입니다.

| 번호 | 문서 | 다루는 내용 |
|---|---|---|
| 01-01 | [트랜잭션과 격리 수준](./01-01.%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98%EA%B3%BC%20%EA%B2%A9%EB%A6%AC%20%EC%88%98%EC%A4%80.md) | ACID, 격리 수준, PostgreSQL MVCC(`xmin`·`VACUUM`)와 선택 가이드 |
| 01-02 | [행 잠금·데드락 탐지와 동시성 경합 진단](./01-02.%ED%96%89%20%EC%9E%A0%EA%B8%88%C2%B7%EB%8D%B0%EB%93%9C%EB%9D%BD%20%ED%83%90%EC%A7%80%EC%99%80%20%EB%8F%99%EC%8B%9C%EC%84%B1%20%EA%B2%BD%ED%95%A9%20%EC%A7%84%EB%8B%A8.md) | InnoDB 4종 잠금·PG 튜플 락, `NOWAIT`·`SKIP LOCKED`, 데드락 탐지·차단 체인, MDL 연쇄 정체 예방 |
| 02-01 | [인덱스 이론](./02-01.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md) | 복합·커버링·부분·표현식 인덱스와 GIN·GiST·BRIN, EXPLAIN 읽기 |
| 02-02 | [슬로우쿼리 진단 — slow_query_log·EXPLAIN ANALYZE·실행 계획](./02-02.%EC%8A%AC%EB%A1%9C%EC%9A%B0%EC%BF%BC%EB%A6%AC%20%EC%A7%84%EB%8B%A8%20%E2%80%94%20slow_query_log%C2%B7EXPLAIN%20ANALYZE%C2%B7%EC%8B%A4%ED%96%89%20%EA%B3%84%ED%9A%8D.md) | 로그·정규화 집계 수집, `EXPLAIN (ANALYZE, BUFFERS)` 판독, 인덱스 미사용 5패턴, 무중단 인덱스 적용 |
| 03-01 | [WAL 패턴](./03-01.WAL%20%ED%8C%A8%ED%84%B4.md) | Write-Ahead Log 내구성·순차 쓰기·장애 복구 패턴 구현 노트 |



## 1판 요약을 걷어 낸 이유

> 이관해 온 `01-01` 편만 DDIA 1판 요약에서 남은 배경입니다.

이전 기초 폴더에는 DDIA 1판을 요약한 노트 14편이 있었습니다. 그중 13편은 같은 주제를 2판 정독 노트가 장별로 다루고 있어 2026-10-28 에 지웠고, 링크를 2판 노트로 옮겼습니다. `01-01.트랜잭션과 격리 수준.md` 는 2판 `08-02` 에 없는 PostgreSQL MVCC 구현 설명(`xmin`·`VACUUM`·long-running transaction)과 격리 수준 선택 가이드가 들어 있어 남겼습니다.



## 작성 후보

> 2026-11-29 Postgres 스토리지 점검에서 찾은 공백 가운데 이 폴더에 들어갈 문서이며, 아직 쓰지 않아 파일이 없습니다. 쓰기로 정하면 이 표의 행을 위 문서 목록 표로 옮깁니다.

| 예정 파일 | 다룰 범위 | 근거가 될 기존 노트 | 점검 |
|---|---|---|---|
| `03-02.PostgreSQL 쓰기 경로와 체크포인트.md` | 체크포인트가 더티 페이지를 몰아 쓰는 I/O 스파이크, `fsync = off` 의 위험, `shared_buffers`, WAL 동기 기록과 커밋 지연, 랜덤 쓰기를 순차 쓰기로 바꾸는 논거. 뒤쪽에 「어디서 보나」(`pg_stat_io`·대기 이벤트·`pg_stat_checkpointer`·`track_io_timing`)와 「설정」(`random_page_cost`·`effective_io_concurrency`·체크포인트 파라미터) 절을 둡니다. 버전별 컬럼명은 공식 문서 판본을 밝혀 대조합니다 | [DDIA 04-03](../../book/designing-data-intensive-applications/04-03.B-tree%EC%99%80%20LSM%20%EB%B9%84%EA%B5%90.md)·[WAL 패턴](./03-01.WAL%20%ED%8C%A8%ED%84%B4.md)·[트랜잭션과 격리 수준](./01-01.%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98%EA%B3%BC%20%EA%B2%A9%EB%A6%AC%20%EC%88%98%EC%A4%80.md)·[인덱스 이론](./02-01.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md)·[DB 덤프와 로컬 이관(심화)](../operations/01-02.DB%20%EB%8D%A4%ED%94%84%EC%99%80%20%EB%A1%9C%EC%BB%AC%20%EC%9D%B4%EA%B4%80%20(%EC%8B%AC%ED%99%94).md)·[디스크 개념](../../../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md) | [점검 §5](../../../99_ETC/2026-11-29_Postgres%20%EC%8A%A4%ED%86%A0%EB%A6%AC%EC%A7%80%20%EB%B3%91%EB%AA%A9%20%EB%8C%80%EB%B9%84%20write%20%EC%BB%A4%EB%B2%84%EB%A6%AC%EC%A7%80%20%EC%A0%90%EA%B2%80.md) |

`data-keywords.md` 의 빈 키워드에서 고른 추가 작성 후보입니다.

| 묶음 | 예정 제목(가제) | 키워드 행 | 1차 자료 후보 |
|---|---|---|---|
| 02 인덱스 | 페이지 스플릿과 인덱스 재구성 | 3단계 「페이지 스플릿 · 인덱스 프래그먼테이션 · 리빌드 · 리오가나이즈」 | PostgreSQL `REINDEX`, InnoDB 페이지 병합 문서 |
| 03 저장 | 버퍼 풀과 오토 배큠 | 3단계 「트랜잭션 로그 · 체크포인트 · 버퍼 풀 · 오토 배큠」 (체크포인트는 `03-02` 후보가 맡음) | PostgreSQL 매뉴얼 Routine Vacuuming |
| 04 복제 로그 | 바이너리 로그·GTID 와 복제 위치 | 5단계 「아카이브 로그 · 바이너리 로그 · 릴레이 로그 · GTID · 포지션 기반 복제」 | MySQL 8.4·MariaDB binlog·GTID 문서 |
| 05 스키마 기능 | 트리거와 소프트 삭제 유니크 제약 | 2단계 「DB 트리거」, 1단계 「소프트 삭제 유니크 제약 · 삭제 전파」 | PostgreSQL 부분 유니크 인덱스·트리거 문서 |



## 관련 문서

> 이 폴더와 이어지는 상위 지도와 이론 정본입니다.

- [docs MOC](../README.md) — 05_data/docs 폴더 규칙과 전체 목록
- [05_data MOC](../../README.md) — 데이터 카테고리 전체 지도
- [DDIA 2판 정독 노트](../../book/designing-data-intensive-applications/README.md) — 저장 엔진·트랜잭션의 일반 분산 이론 정본
