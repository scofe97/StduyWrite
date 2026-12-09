---
title: 01_language/docs/jvm — JVM 실행 엔진 보강
tags: [moc, jvm, hotspot, intrinsic]
status: draft
related:
  - ../README.md
  - ../../jvm-keywords.md
updated: 2026-12-08
---

# JVM 실행 엔진 보강

---

> 책 정독 노트가 다루지 않은 HotSpot 실행 엔진 주제를 OpenJDK 공지와 직접 확인한 동작으로 보강하는 섹션입니다.

## 문서 목록

> 파일 번호가 읽기 순서입니다.

- 01 컴파일러 가속과 옵션 주입
  - 01-01 [HotSpot intrinsic](01-01.HotSpot%20intrinsic.md) — JIT 가 메서드 본문 대신 CPU 전용 기계어를 넣는 장치와 Java4Shell 사례, 끄는 옵션
  - 01-02 [JVM 옵션을 배포 경로마다 넣는 법](01-02.JVM%20%EC%98%B5%EC%85%98%EC%9D%84%20%EB%B0%B0%ED%8F%AC%20%EA%B2%BD%EB%A1%9C%EB%A7%88%EB%8B%A4%20%EB%84%A3%EB%8A%94%20%EB%B2%95.md) — JVM 이 옵션을 읽는 입구와 우선순위, Helm·VM·Jenkins 노드·이미지 경로별로 넣고 확인하고 걷는 법



## 관련 문서

> 이 폴더가 딛고 서는 이웃입니다.

- [docs MOC](../README.md) — 언어 공식문서 정독 전체 목록
- [JVM 로드맵](../../jvm-keywords.md) — 3단계 「실행 엔진과 컴파일」
