---
title: 02_os/docs/performance — 성능 측정과 꼬리 지연
tags: [moc, performance, latency, coordinated-omission, open-loop, hdrhistogram]
status: draft
related:
  - ../../os-keywords.md
  - ../../README.md
  - ../kernel/README.md
  - ../cmd/README.md
  - ../../book/systems-performance/README.md
updated: 2026-12-19
---

# 성능 측정과 분석
---

> 부하 테스트와 지연 분포 해석에서 발생하는 측정 왜곡을 줄이고, 꼬리 지연을 올바르게 재고 집계하는 기준을 번호 묶음으로 정리합니다.

## 번호별 주제

> 파일이 있는 묶음만 장 번호를 붙이며, 번호 순서대로 읽으면 측정 오차의 원인과 보정 방법을 따라갈 수 있습니다.

- `01` 꼬리 지연·부하 측정
  - [01-01.Coordinated Omission과 꼬리 지연 측정](./01-01.Coordinated%20Omission%EA%B3%BC%20%EA%BC%AC%EB%A6%AC%20%EC%A7%80%EC%97%B0%20%EC%B8%A1%EC%A0%95.md) — 평균 착시·Open-Loop·백분위수 합산·HdrHistogram



## 경계

> 측정 방법론과 꼬리 지연 모델만 이 폴더가 맡으며, 커널 관측 원천·도구 옵션·CI 연동·SLO 정책은 이웃 정본으로 넘깁니다.

- 커널 압력 지표와 원천 파일(`/proc/pressure/*`·`/proc/*`): [docs/kernel/](../kernel/README.md) (`05-01`)
- 합성 부하·트레이싱 명령 옵션과 실측 예(`fio`, `strace`·`perf`·`bpftrace`, `iostat`): [docs/cmd/](../cmd/README.md)
- 시스템 성능 분석 방법론 전반: [systems-performance 정독본](../../book/systems-performance/README.md)
- Open-Loop k6 스크립트 작성과 GitOps 회귀 게이트: [01-07.k6 부하 테스트·성능 회귀 게이트](../../../07_devops/docs/gitops/01-07.k6%20%EB%B6%80%ED%95%98%20%ED%85%8C%EC%8A%A4%ED%8A%B8%C2%B7%EC%84%B1%EB%8A%A5%20%ED%9A%8C%EA%B7%80%20%EA%B2%8C%EC%9D%B4%ED%8A%B8.md)
- 지연 SLI·SLO·Error Budget 정책: [01-04.SLO와 알림](../../../06_observability/01_Foundations/01-04.SLO%EC%99%80%20%EC%95%8C%EB%A6%BC%20%E2%80%94%20Error%20Budget%2C%20Burn%20Rate.md)



## 관련 문서

- 통합 경로: [OS 학습 로드맵](../../os-keywords.md) — 4단계 성능 분석 진입점
- 상위: [02_os/ MOC](../../README.md)
- 이웃: [02_os/docs/kernel/](../kernel/README.md) — 커널 자원 제어·PSI·procfs 인터페이스
- 이웃: [02_os/docs/cmd/](../cmd/README.md) — `fio`·`iostat`·`strace`·`perf`·`bpftrace` 참조 시트
- 이론 정본: [systems-performance 정독본](../../book/systems-performance/README.md) — 방법론·자원별 성능·벤치마킹
