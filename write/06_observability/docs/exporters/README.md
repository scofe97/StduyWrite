---
title: 06_observability/docs/exporters — Exporter 운영
tags: [moc, observability, prometheus, exporter, mysqld-exporter]
status: draft
related:
  - ../../README.md
  - ../../observability-keywords.md
  - ../../book/mastering_prometheus/08-01.Node%20Exporter%20—%20exporter%20의%20해부와%20collector.md
  - ../../01_Foundations/01-02.관측%20기술스택.md
updated: 2026-12-18
---

# Exporter 운영

---

> 데이터베이스와 미들웨어의 Prometheus exporter 수집 구조, 최소 권한 계정, 고카디널리티 차단과 스크레이프 부하 가드를 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 데이터베이스·미들웨어 exporter
  - [01-01.mysqld_exporter 수집 구조와 최소 권한](01-01.mysqld_exporter%20수집%20구조와%20최소%20권한.md) — 멀티 타깃 `/probe` 연동, 최소 권한 계정·`.my.cnf`, 기본·선택 수집기 카디널리티 경계, 스크레이프 운영 가드



## 관련 문서

- [06_observability MOC](../../README.md) — 관측성 상위 목차와 폴더 경계 기준
- [08-01.Node Exporter — exporter 의 해부와 collector](../../book/mastering_prometheus/08-01.Node%20Exporter%20—%20exporter%20의%20해부와%20collector.md) — exporter 세 부품과 collector 병렬 실행 원리
- [01-02.관측 기술스택](../../01_Foundations/01-02.관측%20기술스택.md) — 신호 생산·수집·저장·시각화 4단계 계층과 신호 흐름
- [01-02.GitOps 시크릿 관리 패턴 비교](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) — exporter 자격증명의 GitOps·시크릿 볼륨 전달 패턴
