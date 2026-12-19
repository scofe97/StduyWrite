---
title: 03_architecture/docs/tradeoff — 아키텍처 트레이드오프
tags: [moc, architecture, tradeoff, availability, scalability, performance, cost]
status: draft
related:
  - ../../README.md
  - ../../architecture-keywords.md
  - ../../01_foundation/01-03.아키텍트의%20관점과%20품질%20속성%20트레이드오프.md
  - ../../../08_cloud/docs/public-cloud/README.md
  - ../../../06_observability/README.md
updated: 2026-12-19
---

# 아키텍처 트레이드오프

---

> 운영 인프라와 분산 시스템 설계에서 가용성·확장성·성능·비용이 서로 충돌하는 구조와 정량 의사결정 절차를 다룹니다. 소프트웨어 모듈의 품질 속성 기초와 클라우드 공급자별 구현 절차는 인접 폴더로 나눕니다.

## 번호별 주제

> 01장 한 묶음에서 4축 충돌 원리, 5대 인프라 설계 선택의 득실, 정량 의사결정 절차와 실무 안티패턴을 다룹니다.

- 01 4축 트레이드오프 (1편) — [가용성·확장성·성능·비용 4축 트레이드오프](./01-01.가용성·확장성·성능·비용%204축%20트레이드오프.md): 5대 인프라 선택의 득실 매트릭스, 정량 ADR 결정 절차, 4대 안티패턴



## 경계 기준

> 운영 인프라의 4축 의사결정 원리만 이 폴더가 맡고, 코드 구조·분산 합의 이론·공급자별 설정은 각 정본 폴더에 위임합니다.

- 변경 용이성·결합도 같은 소프트웨어 모듈의 품질 속성 기초는 [아키텍트의 관점과 품질 속성 트레이드오프](../../01_foundation/01-03.아키텍트의%20관점과%20품질%20속성%20트레이드오프.md)가 맡습니다.
- AWS DR 토폴로지·비용 최적화·K8s FinOps 구현 절차는 [08_cloud/docs/public-cloud](../../../08_cloud/docs/public-cloud/README.md)에 둡니다.
- 합의 알고리즘·복제 이론 원리는 [합의 알고리즘 — Raft·Paxos·리더 선출과 쿼럼](../../../05_data/docs/distributed/01-01.합의%20알고리즘%20—%20Raft·Paxos·리더%20선출과%20쿼럼.md)이 맡습니다.
- SLO·Error Budget 계산과 알림은 [SLO와 알림](../../../06_observability/01_Foundations/01-04.SLO와%20알림%20—%20Error%20Budget%2C%20Burn%20Rate.md)에서, 부하 측정 게이트는 [k6 부하 테스트·성능 회귀 게이트](../../../07_devops/docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md)에서 다룹니다.



## 관련 문서

- [03_architecture MOC](../../README.md) — 아키텍처 카테고리 전체 지도와 하위 폴더 안내
- [아키텍처 개발 키워드](../../architecture-keywords.md) — 1단계 트레이드오프·ADR·품질 속성 키워드 표
- [01-03 아키텍트의 관점과 품질 속성 트레이드오프](../../01_foundation/01-03.아키텍트의%20관점과%20품질%20속성%20트레이드오프.md) — 소프트웨어 모듈 수준의 품질 속성 우선순위
- [01-04 ADR과 Spring Boot 아키텍처 의사결정](../../01_foundation/01-04.ADR과%20Spring%20Boot%20아키텍처%20의사결정.md) — 양보한 축과 근거를 남기는 ADR 기본 형식
- [08_cloud/docs/public-cloud](../../../08_cloud/docs/public-cloud/README.md) — AWS DR·비용 최적화·K8s FinOps 운영 절차
