---
title: 01_language/docs/jvm — JVM 실행 엔진·보안 보강
tags: [moc, jvm, hotspot, intrinsic, tls, truststore, pkcs12]
status: draft
related:
  - ../README.md
  - ../../jvm-keywords.md
updated: 2026-12-20
---

# JVM 실행 엔진·보안 보강

---

> 책 정독 노트가 다루지 않은 HotSpot 실행 엔진과 JVM 보안·신뢰 저장소 주제를 공식 문서와 직접 확인한 동작으로 보강하는 섹션입니다.

## 문서 목록

> 파일 번호가 읽기 순서입니다.

- 01 컴파일러 가속과 옵션 주입
  - 01-01 [HotSpot intrinsic](01-01.HotSpot%20intrinsic.md) — JIT 가 메서드 본문 대신 CPU 전용 기계어를 넣는 장치와 Java4Shell 사례, 끄는 옵션
  - 01-02 [JVM 옵션을 배포 경로마다 넣는 법](01-02.JVM%20%EC%98%B5%EC%85%98%EC%9D%84%20%EB%B0%B0%ED%8F%AC%20%EA%B2%BD%EB%A1%9C%EB%A7%88%EB%8B%A4%20%EB%84%A3%EB%8A%94%20%EB%B2%95.md) — JVM 이 옵션을 읽는 입구와 우선순위, Helm·VM·Jenkins 노드·이미지 경로별로 넣고 확인하고 걷는 법
- 02 TLS와 신뢰 저장소
  - 02-01 [JVM Truststore·Keystore·PKCS12](02-01.JVM%20Truststore%C2%B7Keystore%C2%B7PKCS12.md) — Keystore·Truststore 방향 차이, JSSE 탐색 순서와 override 함정, PKCS12·`keytool`·`openssl` 생성·검증
- 03 패키징·클래스패스와 실행 JAR
  - 03-01 [패키지·JAR·클래스패스](03-01.%ED%8C%A8%ED%82%A4%EC%A7%80%C2%B7JAR%C2%B7%ED%81%B4%EB%9E%98%EC%8A%A4%ED%8C%A8%EC%8A%A4.md) — 컴파일 출력 구조, JAR 레이아웃, `-cp` 와 `-jar` 실행 차이, 클래스패스 탐색과 오류 구분
  - 03-02 [웹 애플리케이션 빌드 — WAR와 실행 JAR](03-02.%EC%9B%B9%20%EC%95%A0%ED%94%8C%EB%A6%AC%EC%BC%80%EC%9D%B4%EC%85%98%20%EB%B9%8C%EB%93%9C%20%E2%80%94%20WAR%EC%99%80%20%EC%8B%A4%ED%96%89%20JAR.md) — `WEB-INF`·`BOOT-INF` 산출물 구조, 중첩 JAR 실행과 `JarLauncher`, 외부 WAR 와 provided 스코프



## 관련 문서

> 이 폴더가 딛고 서는 이웃입니다.

- [docs MOC](../README.md) — 언어 공식문서 정독 전체 목록
- [JVM 로드맵](../../jvm-keywords.md) — 3단계 「실행 엔진과 컴파일」 · 7단계 「장애 진단」
