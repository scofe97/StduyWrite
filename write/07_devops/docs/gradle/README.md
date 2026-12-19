---
title: 07_devops/docs/gradle — Gradle 빌드·의존성·캐시·패키징
tags: [moc, devops, gradle, build, official-docs]
status: draft
related:
  - ../../README.md
  - ../README.md
  - ../artifact/README.md
  - ../../../01_language/docs/jvm/README.md
  - ../../03_Nexus/README.md
updated: 2026-12-20
---

# Gradle 빌드 노트

---

> Gradle 기반 JVM 프로젝트의 빌드 모델, 의존성 선언과 버전 해석, 저장소·캐시, 실행·Build Cache·소스셋, 패키징·CI 연동을 공식 문서 기준으로 정리한 14편입니다.

패키지·JAR·클래스패스와 WAR·실행 JAR 구조 정본은 [01_language/docs/jvm/](../../../01_language/docs/jvm/README.md) 에 둡니다. 여기서는 빌드 도구와 파이프라인 관점만 다룹니다.



## 번호별 주제

> 01장 빌드 도구 개요부터 06장 학습 로드맵까지 여섯 묶음, 모두 14편입니다.

- 01 — 빌드 도구 개요: [빌드 도구](01-01.%EB%B9%8C%EB%93%9C%20%EB%8F%84%EA%B5%AC.md) (Maven·Gradle 모델 비교와 태스크 기반 빌드)
- 02 — 의존성 관리: [Gradle 의존성 키워드](02-01.Gradle%20%EC%9D%98%EC%A1%B4%EC%84%B1%20%ED%82%A4%EC%9B%8C%EB%93%9C.md), [실습 — 의존성 키워드](02-01a.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%9D%98%EC%A1%B4%EC%84%B1%20%ED%82%A4%EC%9B%8C%EB%93%9C.md), [의존성 패턴 심화](02-02.%EC%9D%98%EC%A1%B4%EC%84%B1%20%ED%8C%A8%ED%84%B4%20%EC%8B%AC%ED%99%94.md), [의존성 해석과 버전 관리](02-03.%EC%9D%98%EC%A1%B4%EC%84%B1%20%ED%95%B4%EC%84%9D%EA%B3%BC%20%EB%B2%84%EC%A0%84%20%EA%B4%80%EB%A6%AC.md)
- 03 — 저장소와 의존성 캐시: [저장소와 캐시](03-01.%EC%A0%80%EC%9E%A5%EC%86%8C%EC%99%80%20%EC%BA%90%EC%8B%9C.md), [실습 — 저장소와 캐시](03-01a.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%EC%99%80%20%EC%BA%90%EC%8B%9C.md)
- 04 — 명령어·Build Cache·소스셋: [명령어와 Spring 운영](04-01.%EB%AA%85%EB%A0%B9%EC%96%B4%EC%99%80%20Spring%20%EC%9A%B4%EC%98%81.md), [실습 — 명령어와 Spring 운영](04-01a.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%EB%AA%85%EB%A0%B9%EC%96%B4%EC%99%80%20Spring%20%EC%9A%B4%EC%98%81.md), [Build Cache 심화](04-02.Build%20Cache%20%EC%8B%AC%ED%99%94.md), [소스셋과 커스텀 태스크 — 표준 밖 소스 다루기](04-03.%EC%86%8C%EC%8A%A4%EC%85%8B%EA%B3%BC%20%EC%BB%A4%EC%8A%A4%ED%85%80%20%ED%83%9C%EC%8A%A4%ED%81%AC%20%E2%80%94%20%ED%91%9C%EC%A4%80%20%EB%B0%96%20%EC%86%8C%EC%8A%A4%20%EB%8B%A4%EB%A3%A8%EA%B8%B0.md)
- 05 — 패키징·배포·CI: [패키징·배포·CI](05-01.%ED%8C%A8%ED%82%A4%EC%A7%95%C2%B7%EB%B0%B0%ED%8F%AC%C2%B7CI.md), [실습 — 패키징·배포·CI](05-01a.%EC%8B%A4%EC%8A%B5%20%E2%80%94%20%ED%8C%A8%ED%82%A4%EC%A7%95%C2%B7%EB%B0%B0%ED%8F%AC%C2%B7CI.md)
- 06 — 학습 로드맵: [학습 로드맵과 체크리스트](06-01.%ED%95%99%EC%8A%B5%20%EB%A1%9C%EB%93%9C%EB%A7%B5%EA%B3%BC%20%EC%B2%B4%ED%81%AC%EB%A6%AC%EC%8A%A4%ED%8A%B8.md)



## 관련 문서

> 이 폴더가 딛고 서거나 이어지는 이웃입니다.

- [07_devops MOC](../../README.md) — 대분류 지도와 로드맵 단계별 문서 수
- [docs/README.md](../README.md) — 공식 문서 기반 DevOps 노트 전체 지도
- [docs/artifact/README.md](../artifact/README.md) — 컨테이너 이미지 빌드·OCI 규격과 레지스트리 운영
- [01_language/docs/jvm/README.md](../../../01_language/docs/jvm/README.md) — 패키지·JAR·클래스패스, WAR·실행 JAR 구조 정본
- [03_Nexus/README.md](../../03_Nexus/README.md) — 사설 아티팩트 저장소 Nexus 운영
