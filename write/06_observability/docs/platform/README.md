---
title: 06_observability/docs/platform — 통합 관측 플랫폼
tags: [moc, observability, platform, datadog, lgtm, grafana, architecture]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../observability-keywords.md
  - ../../book/observability_with_grafana/11-01.플랫폼%20설계%20—%20데이터%20아키텍처·수집%20참조%20구조·RBAC.md
  - ../../02_LGTMStack/02-07.LGTM%20K8s%20통합%20배포.md
updated: 2026-12-19
---

# 통합 관측 플랫폼

---

> 상용 통합 관측 SaaS와 자가 운영 오픈소스 스택의 수집·상관 아키텍처, 과금 축, 비용 통제와 종속 완화 기준을 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 통합 관측 플랫폼 비교
  - [01-01.Datadog·LGTM 통합 관측 비교](01-01.Datadog·LGTM%20통합%20관측%20비교.md) — SaaS 자동 상관 대 LGTM 분리 백엔드, 과금 축·비용 통제, OTel 이중 전송



## 관련 문서

- [관측 공식 문서 노트](../README.md) — docs 하위 주제 폴더 전체 지도
- [06_observability MOC](../../README.md) — 관측성 대분류 목차와 폴더 경계 기준
- [11-01.플랫폼 설계](../../book/observability_with_grafana/11-01.플랫폼%20설계%20—%20데이터%20아키텍처·수집%20참조%20구조·RBAC.md) — 수집 참조 구조 4단계와 저장소 배포 모드·RBAC 정본
- [02-07.LGTM K8s 통합 배포](../../02_LGTMStack/02-07.LGTM%20K8s%20통합%20배포.md) — 쿠버네티스 환경 LGTM 백엔드·수집기 통합 배포 절차
- [01-01.OTel Operator 자동계측·Collector 샘플링](../opentelemetry/01-01.OTel%20Operator%20자동계측·Collector%20샘플링.md) — 벤더 종속 완화의 핵심인 Collector 파이프라인 운영
