---
title: "Tomcat"
tags: [moc, tomcat, servlet, spring-boot]
status: draft
source:
  - https://tomcat.apache.org/tomcat-10.1-doc/
  - https://jakarta.ee/specifications/servlet/6.0/jakarta-servlet-spec-6.0.html
  - https://docs.spring.io/spring-boot/3.5/how-to/webserver.html
related:
  - ../../README.md
  - ../../spring-keywords.md
  - ../spring-security/README.md
  - ../../01_core/02-02.%EB%82%B4%EC%9E%A5%20%ED%86%B0%EC%BA%A3%EA%B3%BC%20SpringApplication%20%E2%80%94%20JAR%EB%A1%9C%20WAS%EB%A5%BC%20%ED%92%88%EB%8B%A4.md
updated: 2026-12-18
review:
  status: pending
---

# Tomcat
---

> 내장 Tomcat과 Servlet 컨테이너의 비동기 요청 처리, 버전 상향, 보안 하드닝 호환성을 번호 묶음으로 모읍니다. 커넥터 동작과 런타임 경계를 다룹니다.

## 번호별 주제

> 이미 파일이 있는 묶음만 장 번호를 붙이고, 아직 쓰지 않은 주제는 번호 없는 후보 묶음으로 둡니다.

- `01` 요청 처리·런타임: Servlet `AsyncContext` 비동기 디스패치·비루트 `context-path` 보안 경계·`SseEmitter` 초기 헤더 플러시([01-01](./01-01.Servlet%20AsyncContext%C2%B7%EB%B9%84%EB%8F%99%EA%B8%B0%20%EB%94%94%EC%8A%A4%ED%8C%A8%EC%B9%98%C2%B7SseEmitter%20%ED%94%8C%EB%9F%AC%EC%8B%9C.md)).
- `02` 버전·호환성: BOM `tomcat.version` 오버라이드, `10.1.42`·`43` 멀티파트 상한, `TomcatConnectorCustomizer`, 전역 예외 마스킹, `RELAXED_*_CHARS`([02-01](./02-01.Tomcat%20%EB%B2%84%EC%A0%84%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%C2%B7%EB%B3%B4%EC%95%88%20%ED%95%98%EB%93%9C%EB%8B%9D%20%ED%98%B8%ED%99%98%EC%84%B1.md)).
- 후보 — 01-02 커넥터 세 상한과 커널 큐: maxThreads·maxConnections·acceptCount 와 커널 somaxconn/accept 큐 층위 관계



## 1차 자료

> Apache Tomcat 공식 문서와 서블릿·Spring Boot 문서를 기준으로 삼습니다.

- [Apache Tomcat 10.1 Documentation](https://tomcat.apache.org/tomcat-10.1-doc/)
- [Jakarta Servlet Specification 6.0](https://jakarta.ee/specifications/servlet/6.0/jakarta-servlet-spec-6.0.html)
- [Spring Boot 3.2 How-to — Embedded Web Servers](https://docs.spring.io/spring-boot/docs/3.2.3/reference/html/howto.html#howto.webserver)
- [Spring Boot 3.5 How-to — Embedded Web Servers](https://docs.spring.io/spring-boot/3.5/how-to/webserver.html)



## 관련 문서

- [09_spring 통합 MOC](../../README.md)
- [Spring 개발 키워드](../../spring-keywords.md)
- [Spring Security 시리즈](../spring-security/README.md)
- [내장 톰캣과 SpringApplication](../../01_core/02-02.%EB%82%B4%EC%9E%A5%20%ED%86%B0%EC%BA%A3%EA%B3%BC%20SpringApplication%20%E2%80%94%20JAR%EB%A1%9C%20WAS%EB%A5%BC%20%ED%92%88%EB%8B%A4.md)
