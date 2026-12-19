---
title: "Actuator"
tags: [moc, spring-boot, actuator, micrometer, prometheus]
status: draft
source:
  - https://docs.spring.io/spring-boot/3.5/reference/actuator/endpoints.html
  - https://docs.spring.io/spring-boot/3.5/reference/actuator/observability.html
  - https://docs.micrometer.io/micrometer/reference/concepts/registry.html
related:
  - ../../README.md
  - ../../spring-keywords.md
  - ../spring-security/README.md
  - ../../../06_observability/README.md
  - ../../../06_observability/docs/opentelemetry/README.md
updated: 2026-12-19
review:
  status: pending
---

# Actuator
---

> Spring Boot 3.4·3.5 기준 Actuator 엔드포인트 보안 격리와 Micrometer·Prometheus 메트릭 계측, 카디널리티 설계를 번호 묶음으로 모읍니다. 애플리케이션 내부에서 운영 신호를 안전하게 노출하는 경계를 다룹니다.

## 번호별 주제

> 현재 파일이 있는 `01` 묶음은 운영 엔드포인트 노출·보안과 메트릭 계측·수집 경계를 순서대로 다룹니다.

- `01` 엔드포인트·보안: 접근 제어·노출 분리, 3단 보안 격리, K8s 프로브와 우아한 종료를 다룹니다([01-01](./01-01.Spring%20Boot%20Actuator%20%EC%97%94%EB%93%9C%ED%8F%AC%EC%9D%B8%ED%8A%B8%EC%99%80%20%ED%94%84%EB%A1%9C%EB%8D%95%EC%85%98%20%EB%B3%B4%EC%95%88.md)).
- `01` 메트릭·카디널리티: `MeterRegistry`·Observation API, 히스토그램, PromQL 4종, `MeterFilter` 상한을 다룹니다([01-02](./01-02.Micrometer%C2%B7Prometheus%20%EB%A9%94%ED%8A%B8%EB%A6%AD%20%EA%B3%84%EC%B8%A1%EA%B3%BC%20%EC%B9%B4%EB%94%94%EB%84%90%EB%A6%AC%ED%8B%B0%20%EC%84%A4%EA%B3%84.md)).



## 다른 문서와의 경계

> 같은 주제를 중복 설명하지 않도록 수집기·저장소·알림 설계와 서블릿 보안 필터 내부 동작은 이웃 폴더로 넘깁니다.

- **관측 스택·수집·알림**: LGTM·SLO·알림은 [06_observability](../../../06_observability/README.md)가 정본입니다. OTel 수집은 [opentelemetry](../../../06_observability/docs/opentelemetry/README.md), PromQL 기초는 [mastering_prometheus](../../../06_observability/book/mastering_prometheus/README.md)가 맡습니다. 이 폴더는 앱이 신호를 내보내는 쪽만 다룹니다.
- **필터 체인·인증·세션**: `FilterChainProxy`·세션·CSRF 동작은 [spring-security](../spring-security/README.md)가 정본입니다. `01-01` 편은 Actuator 전용 필터 체인 분리 경계만 다룹니다.



## 관련 문서

- [09_spring 통합 MOC](../../README.md)
- [Spring 개발 키워드](../../spring-keywords.md)
- [spring-security 시리즈](../spring-security/README.md)
- [06_observability MOC](../../../06_observability/README.md)
