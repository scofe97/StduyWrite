---
title: 05_data/docs/caching — 캐싱 전략과 패턴
tags: [moc, caching, redis, cache-aside, write-through, stampede]
status: final
related:
  - ../README.md
  - ../../README.md
  - ../datastores/README.md
updated: 2026-12-13
---

# 캐싱 전략과 패턴

---

> 읽기·쓰기 캐싱 패턴과 무효화, 스탬피드 대응을 다루며 여러 캐시 제품과 계층을 나란히 비교하는 주제라 주제 폴더로 둡니다.

## 문서 목록

> 01 번대는 캐시 배치 전략, 일관성 유지, 만료 정책을 다룹니다.

| 번호 | 문서 | 다루는 내용 |
|---|---|---|
| 01-01 | [캐싱 전략](./01-01.%EC%BA%90%EC%8B%B1%20%EC%A0%84%EB%9E%B5.md) | Cache-Aside·Write-Through·Write-Behind, 무효화와 스탬피드 대응 |



## 작성 후보

> 아직 쓰지 않아 파일이 없는 문서 계획입니다. 쓰기로 정하면 위 문서 목록 표로 옮깁니다.

| 묶음 | 예정 제목(가제) | 키워드 행 | 1차 자료 후보 |
|---|---|---|---|
| 01 | TTL 지터 | 1단계 「썬더링 허드 · TTL 지터」 | Redis 문서, AWS 캐싱 모범 사례 |
| 02 HTTP 캐시 | Cache-Control·ETag·Vary 와 오리진 보호 | 1단계 「캐시 컨트롤 · 이태그 …」·「오리진 보호 · 오리진 접근 제어 · 핫링크 방지」 | RFC 9111, MDN HTTP caching, CloudFront OAC 문서 |
| 03 관리형 캐시 | ElastiCache 운영 — 복제·페일오버·샤딩·메모리 한도 | 1단계 「관리형 인메모리 캐시 운영 …」 | AWS ElastiCache 문서 |



## 관련 문서

> 이 폴더와 이어지는 상위 지도와 인접 주제입니다.

- [docs MOC](../README.md) — 05_data/docs 폴더 규칙과 전체 목록
- [05_data MOC](../../README.md) — 데이터 카테고리 전체 지도
- [datastores](../datastores/README.md) — Redis 등 비관계형 저장소 비교
- [rdbms](../rdbms/README.md) — 캐시 뒤 원본 DB의 트랜잭션과 인덱스
