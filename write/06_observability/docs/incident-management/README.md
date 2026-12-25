---
title: 06_observability/docs/incident-management — 장애 관리
tags: [moc, observability, incident-management, sop, runbook, postmortem, rca]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../observability-keywords.md
  - ../foundations/README.md
  - ../../../troubleshooting/README.md
updated: 2026-12-25
---

# 장애 관리

---

> 알림이 울린 뒤의 감지·대응·복구·회고 표준 절차와 일반 양식, TraceID 없는 인프라 장애에서의 메트릭·로그 상관 분석과 읽기 전용 AI 보조 RCA 기준을 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 장애 대응 절차·양식
  - [01-01.장애 대응 SOP](01-01.장애%20대응%20SOP.md) — 감지·영향 파악·원인 분석·복구·재발 방지 5단계 판단 기준과 보고 양식
  - [01-02.런북](01-02.런북.md) — 알림별 실행 절차 작성과 증상별 확인·조치 기준
  - [01-03.포스트모템](01-03.포스트모템.md) — 사고 검토 기록 작성과 후속 조치 마감
- 02 장애 조사·상관 분석과 AI RCA
  - [02-01.메트릭·로그 상관 분석과 AI 보조 RCA](02-01.메트릭·로그%20상관%20분석과%20AI%20보조%20RCA.md) — `node_exporter`·Loki 라벨 조인, 시간축 교차 조사, MCP 읽기 전용 AI 보조 RCA



## 관련 문서

- [관측 공식 문서 노트](../README.md) — docs 하위 주제 폴더 전체 지도
- [06_observability MOC](../../README.md) — 관측성 대분류 목차와 폴더 경계 기준
- [관측 기초·시그널·SLO](../foundations/README.md) — 알림 룰과 SLO·Burn Rate 이론 정본
- [07_devops/docs/governance](../../../07_devops/docs/governance/README.md) — 변경 관리(등급·승인·사후 확인) 절차
- [troubleshooting](../../../troubleshooting/README.md) — 개별 장애 사례 기록
