---
title: 06_observability/docs/audit — 감사 로그 관측
tags: [moc, observability, audit-log, worm, alerting]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../observability-keywords.md
  - ../../../08_cloud/docs/kubernetes/security/05-01.Audit%20Policy·감사%20로그와%20프록시·IAM%20추적%20경계.md
  - ../../book/dgos_opensearch/12-01.보안%20—%20인증·인가·FGAC·멀티테넌시.md
updated: 2026-12-21
---

# 감사 로그 관측

---

> 4대 감사 로그 소스의 수집·정규화, 검색 계층과 WORM 불변 보존 이중 적재, 고위험 이상 탐지 경보와 오탐 통제 기준을 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 감사 로그 관측 파이프라인
  - [01-01.감사 로그 수집·불변 보존·이상 탐지 경보 파이프라인](01-01.감사%20로그%20수집·불변%20보존·이상%20탐지%20경보%20파이프라인.md) — 4대 소스 정규화·마스킹, Loki·OpenSearch 핫 검색과 S3 Object Lock WORM 이중 적재, 5대 이상 경보와 자동화 예외



## 관련 문서

- [관측 공식 문서 노트](../README.md) — docs 하위 주제 폴더 전체 지도입니다.
- [06_observability MOC](../../README.md) — 관측성 대분류 목차와 폴더 경계 기준입니다.
- [05-01.Audit Policy·감사 로그와 프록시·IAM 추적 경계](../../../08_cloud/docs/kubernetes/security/05-01.Audit%20Policy·감사%20로그와%20프록시·IAM%20추적%20경계.md) — Kubernetes API 서버 감사 정책과 신원 추적 정본입니다.
- [12-01.보안 — 인증·인가·FGAC·멀티테넌시](../../book/dgos_opensearch/12-01.보안%20—%20인증·인가·FGAC·멀티테넌시.md) — OpenSearch 감사 로그 구조와 ISM 보존 정책을 다룹니다.
- [07-01.실행 중인 클러스터 지켜보기](../../../08_cloud/book/cks-study-guide/07-01.실행%20중인%20클러스터%20지켜보기%20—%20Falco·불변%20컨테이너·감사%20로그.md) — Falco 런타임 탐지와 K8s 감사 로그 실습 정본입니다.
