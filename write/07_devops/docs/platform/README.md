---
title: 07_devops/docs/platform — 플랫폼 엔지니어링·자동화
tags: [moc, devops, platform-engineering, idp, toil, automation, argo-events, argo-workflows]
status: draft
related:
  - ../README.md
  - ../../devops-keywords.md
  - ../../../06_observability/observability-keywords.md
updated: 2026-12-19
---

# 플랫폼 엔지니어링·자동화

---

> 내부 개발자 플랫폼(IDP, Internal Developer Platform)의 역할 경계와 제품 운영 기준, Toil 관리, 이벤트 기반 운영 자동화를 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다. 02 묶음은 `project/idp-lab/` 실습을 마친 뒤 Backstage 편을 채울 자리로 비워 두었습니다.

- 01 플랫폼·IDP·Toil
  - [01-01 DevOps·SRE·플랫폼 엔지니어링](01-01.DevOps·SRE·플랫폼%20엔지니어링.md) — 네 개념의 층위, Team Topologies 상호작용, 역할 혼동 안티패턴
  - [01-02 IDP·셀프서비스·Golden Path](01-02.IDP·셀프서비스·Golden%20Path.md) — Platform as a Product, IDP 5대 Plane, 탈출구와 SLA 경계
  - [01-03 플랫폼 성과 지표·MVP](01-03.플랫폼%20성과%20지표·MVP.md) — DORA·SPACE·DevEx 조합, TVP 4단계 MVP, 지표 오용 방지
  - [01-04 Toil 측정·상한·자동화 기준](01-04.Toil%20측정·상한·자동화%20기준.md) — Toil 50% 상한과 3단계 처치 기준([observability-keywords.md](../../../06_observability/observability-keywords.md) 교차 주제)
- 02 Backstage (예정)
  - `project/idp-lab/` 에서 직접 띄워 본 뒤 Software Catalog·Templates·TechDocs·권한 편을 추가합니다.
- 03 운영 자동화
  - [03-01 API·Event 기반 운영 자동화 패턴](03-01.API·Event%20기반%20운영%20자동화%20패턴.md) — Webhook 비동기 수신, 세 가지 실행 패턴, 5대 안전장치
  - [03-02 Argo Events·Argo Workflows](03-02.Argo%20Events·Argo%20Workflows.md) — EventSource·EventBus·Sensor 흐름과 DAG 컨테이너 워크플로
