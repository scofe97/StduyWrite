---
title: 06_observability/docs — 관측 공식 문서 노트
tags: [moc, observability, official-docs, audit, exporters, foundations, incident-management, lgtm, opentelemetry, platform]
status: draft
related:
  - ../README.md
  - ../observability-keywords.md
  - audit/README.md
  - exporters/README.md
  - foundations/README.md
  - incident-management/README.md
  - lgtm/README.md
  - opentelemetry/README.md
  - platform/README.md
updated: 2026-12-25
---

# 관측 공식 문서 노트

---

> 단행본 정독과 분리해 공식 문서와 1차 자료로 정리한 관측 운영 노트 21편의 지도입니다. 각 폴더의 읽기 순서와 상세 주제는 하위 README에서 확인합니다.

## 폴더별 주제

> 앞 번호는 폴더 안의 주제 묶음이고 뒤 번호는 읽기 순서입니다. 편 수는 디스크 기준 본문 수량입니다.

- [audit/](audit/README.md) 1편. 4대 감사 로그 소스의 수집·정규화, WORM 불변 보존, 이상 탐지 경보를 다룹니다.
  - 01 감사 로그 수집·불변 보존·이상 탐지 경보
- [exporters/](exporters/README.md) 2편. 데이터베이스·미들웨어 exporter 운영과 합성 모니터링 프로브를 다룹니다.
  - 01 데이터베이스·미들웨어 exporter / 02 합성 모니터링·프로브 exporter
- [foundations/](foundations/README.md) 4편. 관측 4단계 계층과 시그널 모델, SLO·Burn Rate 알림 설계, Logback 로그 생산 기초를 다룹니다.
  - 01 관측 아키텍처·시그널·SLO / 02 애플리케이션 로깅
- [incident-management/](incident-management/README.md) 4편. 장애 대응 절차와 메트릭·로그 상관 분석, AI 보조 RCA를 다룹니다.
  - 01 장애 대응 절차·양식 / 02 장애 조사·상관 분석과 AI RCA
- [lgtm/](lgtm/README.md) 7편. Grafana Alloy·Beyla·Loki·Tempo·Mimir·Core 컴포넌트 아키텍처와 Kubernetes 통합 배포를 다룹니다.
  - 01 수집·계측 / 02 저장 백엔드 / 03 시각화·통합 배포
- [opentelemetry/](opentelemetry/README.md) 1편. Kubernetes 환경의 OTel 자동계측과 Collector 샘플링·보호 가드를 다룹니다.
  - 01 자동계측과 Collector 운영
- [platform/](platform/README.md) 2편. 상용 통합 관측 SaaS와 오픈소스 스택 비교, 메타 모니터링·Dead Man's Switch와 관측 경로 분리를 다룹니다.
  - 01 통합 관측 플랫폼 비교 / 02 메타 모니터링



## 관련 문서

- [06_observability MOC](../README.md) — 관측성 대분류 전체 지도와 경계 기준
- [observability-keywords.md](../observability-keywords.md) — 단계별 개념 키워드와 정본 노트 연결 표
- [04_messaging/docs](../../04_messaging/docs/README.md) — 비동기 메시징 계층의 분산 추적·Baggage 헤더 전파 정본
- [07_devops/docs](../../07_devops/docs/README.md) — CI/CD·GitOps 시크릿 전달과 운영 거버넌스 공식 문서 노트
