---
title: 06_observability/docs/foundations — 관측 기초·시그널·SLO
tags: [moc, observability, foundations, signals, slo, error-budget, logback]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../observability-keywords.md
  - ../lgtm/README.md
  - ../../book/mastering_prometheus/13-01.SLO%20를%20Prometheus%20로%20정의하고%20알림하기%20—%20요청·윈도우%20기반과%20Sloth·Pyrra.md
updated: 2026-12-25
---

# 관측 기초·시그널·SLO

---

> 관측 스택의 신호 생산·수집·저장·시각화 4단계 계층과 Golden Signals·RED·USE 시그널 모델, SLO·Error Budget·Burn Rate 알림 설계, Java 애플리케이션 Logback 로깅 기초를 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 관측 아키텍처·시그널·SLO
  - [01-01.관측 기술스택](01-01.관측%20기술스택.md) — 신호 생산·수집·저장·시각화 4단계 계층과 LGTM·OTLP 역할 분리
  - [01-02.시그널 모델 — Golden Signals, RED, USE](01-02.시그널%20모델%20—%20Golden%20Signals,%20RED,%20USE.md) — 서비스·자원별 핵심 지표 선정과 카디널리티 경계
  - [01-03.SLO와 알림 — Error Budget, Burn Rate](01-03.SLO와%20알림%20—%20Error%20Budget,%20Burn%20Rate.md) — 증상 기반 SLI·SLO, 다중 창 Burn Rate 알림 룰 정본
- 02 애플리케이션 로깅
  - [02-01.Logback 기초](02-01.Logback%20기초.md) — SLF4J 관계, 4대 구성요소, 패턴·필터·MDC 기반 로그 생산 계층



## 관련 문서

- [관측 공식 문서 노트](../README.md) — docs 하위 주제 폴더 전체 지도
- [06_observability MOC](../../README.md) — 관측성 대분류 목차와 폴더 경계 기준
- [LGTM 스택](../lgtm/README.md) — Grafana·Alloy·Loki·Tempo·Mimir·Beyla 컴포넌트와 K8s 통합 배포
- [13-01.SLO 를 Prometheus 로 정의하고 알림하기](../../book/mastering_prometheus/13-01.SLO%20를%20Prometheus%20로%20정의하고%20알림하기%20—%20요청·윈도우%20기반과%20Sloth·Pyrra.md) — 요청·윈도우 기반 PromQL과 Sloth·Pyrra 자동 생성 정독 노트
- [장애 관리](../incident-management/README.md) — 알림 발화 이후 탐지·대응·런북·포스트모템 운영 절차
