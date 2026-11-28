---
title: 05_data/06_operations — DB 운영·테스트 환경
tags: [moc, ops, dump, migration, test, embedded]
status: final
related:
  - ../README.md
  - ../roadmap.md
updated: 2026-07-15
---

# 05_data/06_operations — DB 운영·테스트 환경
---
> DB 덤프·로컬 이관·로컬 개발환경 운영 + 테스트용 임베디드 DB·트랜잭션 격리.

## 01번대 — 덤프와 이관

| # | 문서 |
|---|------|
| 01-01 | [DB 덤프와 로컬 이관](01-01.DB%20%EB%8D%A4%ED%94%84%EC%99%80%20%EB%A1%9C%EC%BB%AC%20%EC%9D%B4%EA%B4%80.md) |
| 01-02 | [DB 덤프와 로컬 이관 (심화)](01-02.DB%20%EB%8D%A4%ED%94%84%EC%99%80%20%EB%A1%9C%EC%BB%AC%20%EC%9D%B4%EA%B4%80%20(%EC%8B%AC%ED%99%94).md) |
| 01-03 | [로컬 개발환경 운영 모델](01-03.%EB%A1%9C%EC%BB%AC%20%EA%B0%9C%EB%B0%9C%ED%99%98%EA%B2%BD%20%EC%9A%B4%EC%98%81%20%EB%AA%A8%EB%8D%B8.md) |

## 02번대 — 테스트 인프라

| # | 문서 |
|---|------|
| 02-01 | [임베디드 DB 테스트](02-01.%EC%9E%84%EB%B2%A0%EB%94%94%EB%93%9C%20DB%20%ED%85%8C%EC%8A%A4%ED%8A%B8.md) |
| 02-02 | [테스트 트랜잭션](02-02.%ED%85%8C%EC%8A%A4%ED%8A%B8%20%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98.md) |



## 작성 후보

> 2026-11-29 Postgres 스토리지 점검에서 찾은 공백 가운데 이 폴더에 들어갈 실습으로, 아직 쓰지 않아 파일이 없습니다. 02번대가 테스트 인프라라서 성능 실습은 03번대로 잡았고, 쓰기로 정하면 03번대 표를 새로 만들어 옮깁니다.

| 예정 파일 | 다룰 범위 | 근거가 될 기존 노트 | 점검 |
|---|---|---|---|
| `03-01.pgbench 로 스토리지 병목 재현.md` | PostgreSQL 16 이상 컨테이너에서 pgbench 부하를 걸고 대기 이벤트 집계와 `pg_stat_io` 를 읽는 실습, `max_wal_size` 를 작게·크게 바꿔 체크포인트 스파이크를 비교하고 `iostat` 와 맞대는 실습, `track_io_timing` 과 EXPLAIN 으로 `random_page_cost` 를 바꿔 계획이 달라지는지 보는 실습 | [로컬 개발환경 운영 모델](01-03.%EB%A1%9C%EC%BB%AC%20%EA%B0%9C%EB%B0%9C%ED%99%98%EA%B2%BD%20%EC%9A%B4%EC%98%81%20%EB%AA%A8%EB%8D%B8.md)·[인덱스 이론](../01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md)·[디스크 관측 도구](../../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md)·[iostat 시트](../../02_os/docs/cmd/resource/iostat.md) | [점검 §5](../../99_ETC/2026-11-29_Postgres%20%EC%8A%A4%ED%86%A0%EB%A6%AC%EC%A7%80%20%EB%B3%91%EB%AA%A9%20%EB%8C%80%EB%B9%84%20write%20%EC%BB%A4%EB%B2%84%EB%A6%AC%EC%A7%80%20%EC%A0%90%EA%B2%80.md) |
