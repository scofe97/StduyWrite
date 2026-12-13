---
title: 05_data/docs/datastores — 비관계형 저장소 비교
tags: [moc, nosql, datastores, mongodb, redis, cassandra, neo4j]
status: final
related:
  - ../README.md
  - ../../README.md
  - ../caching/README.md
updated: 2026-12-13
---

# 비관계형 저장소 비교

---

> 문서·키-값·와이드 컬럼·그래프·시계열·벡터 같은 비관계형 저장소를 나란히 비교하는 주제라 주제 폴더로 둡니다.

## 문서 목록

> 01 번대는 비관계형 저장소 모델별 트레이드오프와 대표 제품 비교를 다룹니다.

| 번호 | 문서 | 다루는 내용 |
|---|---|---|
| 01-01 | [NoSQL 비교](./01-01.NoSQL%20%EB%B9%84%EA%B5%90.md) | MongoDB·Redis·Cassandra·Neo4j 모델 비교와 CAP 트레이드오프 |



## 작성 후보

> 아직 쓰지 않아 파일이 없는 문서 계획입니다. 쓰기로 정하면 위 문서 목록 표로 옮깁니다.

| 묶음 | 예정 제목(가제) | 키워드 행 | 1차 자료 후보 |
|---|---|---|---|
| 02 | 벡터 DB 와 ANN 인덱스 — HNSW·IVF | 2단계 「벡터 데이터베이스」, 3단계 「벡터 유사도 … HNSW · IVF」 | pgvector README, FAISS 문서 |
| 03 | 시계열 데이터 모델 — 보존·다운샘플링 | 2단계 「시계열 데이터 모델 · 보존 정책 · 다운샘플링 · 쓰기 증폭」 | TimescaleDB·Prometheus 저장 문서 |



## 관련 문서

> 이 폴더와 이어지는 상위 지도와 이론 정본입니다.

- [docs MOC](../README.md) — 05_data/docs 폴더 규칙과 전체 목록
- [05_data MOC](../../README.md) — 데이터 카테고리 전체 지도
- [caching](../caching/README.md) — Redis 를 캐시 계층으로 쓰는 전략
- [DDIA 03-01 관계형 vs 문서 모델](../../book/designing-data-intensive-applications/03-01.%EA%B4%80%EA%B3%84%ED%98%95%20vs%20%EB%AC%B8%EC%84%9C%20%EB%AA%A8%EB%8D%B8.md) — 데이터 모델 차원의 이론 비교
