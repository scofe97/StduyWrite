---
title: 01_language MOC
tags: [moc, language]
status: final
related: []
updated: 2026-12-20
---

# 01_language

> 언어별 문법·관용구·표준 라이브러리·빌드 도구를 모으고 JVM 관련 런타임 지식을 다룹니다.

## 경계 기준

Spring Boot 설정, Spring Kafka 같이 프레임워크 의존적인 내용은 `spring/` 하위로 따로 둘 예정입니다. 이 카테고리는 "언어 레퍼런스에 나오는 내용"에 가까운 최종본만 둡니다.

Kotlin·Scala 문서가 5개 이상 쌓이는 시점에 `02_runtime/`을 다시 살려 JVM 공통분을 분리합니다. 그 전까지는 "JVM은 Java와 함께"가 실사용 흐름에 맞습니다.



## 키워드

### go-keywords.md

키워드 파일: [go-keywords.md](go-keywords.md)

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · 문법 | 17편 | — |
| 2단계 · 타입 설계 | 10편 | — |
| 3단계 · 관용구와 도구 | 23편 | — |
| 4단계 · 동시성 | 5편 | 메모리 공유와 경쟁 상태 · message passing · 채널 프로그래밍 · happens-before · `go test -race` · 채널 소유권 — 닫기는 한 곳에서만 |
| 5단계 · 테스트와 성능 | 5편 | pprof — CPU · heap · block · mutex profile |
| 6단계 · 서비스 | 7편 | — |
| 7단계 · 터미널과 세션 | 0편 | SSH 3계층 — 전송 · 사용자 인증 · 연결 · `pty-req` 와 `window-change` · 세션 채널과 애플리케이션의 경계 · rune 과 grapheme 과 터미널 셀 폭 · 논블로킹 알림과 신호 병합 · 인증과 인가는 다른 문제다 |

### jvm-keywords.md

키워드 파일: [jvm-keywords.md](jvm-keywords.md)

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · 실행 모델 | 7편 | — |
| 2단계 · 클래스 로딩 | 14편 | — |
| 3단계 · 실행 엔진과 컴파일 | 14편 | — |
| 4단계 · 가비지 컬렉션 | 17편 | — |
| 5단계 · 동시성 | 17편 | — |
| 6단계 · 성능 측정과 튜닝 | 23편 | — |
| 7단계 · 장애 진단 | 27편 | — |



## 하위 폴더·문서 목록

- [java/](java/) — Java 언어·표준 라이브러리·JVM·빌드
  - [book/five-lines-of-code/](book/five-lines-of-code/) — 언어중립 코드 작성·리팩토링 원칙(클린 코드·Five Lines of Code)
  - [book/sicp_structure-and-interpretation-of-computer-programs/](book/sicp_structure-and-interpretation-of-computer-programs/) — 언어중립 프로그래밍 원리서(SICP JavaScript판) — 추상화·인터프리터·레지스터 머신·GC
  - [book/ci_crafting-interpreters/](book/ci_crafting-interpreters/README.md) — 언어 구현서(Crafting Interpreters, 웹판 무료) — 스캐너·파서·AST·resolver·바이트코드 VM, DI 코드 생성 학습 동기
  - `01_Core`, `02_TypeSystem`, `03_Collections`, `04_Lambda`, `05_Concurrency`, `06_Modern`
  - `07_DesignPatterns`, `08_Testing`, **`09_jvm`** (JVM·GC·바이트코드), `10_IO` (패키지·JAR·실행 JAR 정본은 [docs/jvm/](docs/jvm/README.md), Gradle 빌드는 [07_devops/docs/gradle/](../07_devops/docs/gradle/README.md))
- Go
  - [book/lgo_learning-go/](book/lgo_learning-go/README.md) — Go 문법 정독(Learning Go 2판) — 타입·slice·인터페이스·에러·제네릭·모듈·동시성·테스트
  - [book/waiig_writing-an-interpreter-in-go/](book/waiig_writing-an-interpreter-in-go/README.md) — Go 로 짜는 인터프리터(Writing An Interpreter In Go) — 렉서·Pratt 파서·AST·트리 워킹 평가기
  - [book/wacig_writing-a-compiler-in-go/](book/wacig_writing-a-compiler-in-go/README.md) — 후속작(Writing A Compiler In Go) — 바이트코드 컴파일러·스택 VM·심볼 테이블·클로저
  - [docs/go/](docs/README.md) — Go 표준 라이브러리 공식문서 정독(pkg.go.dev + go1.25.1 소스) — net · net/http · 동시성 패턴

## 보강 후보 — troubleshooting 사례에서 온 개념

> troubleshooting 사례를 정리하다 나왔지만 이 폴더에 아직 설명이 없는 개념입니다. 문서를 쓰면 행을 지우고 사례 쪽에서 그 문서로 링크합니다.

| 개념 | 나온 사례 | 들어갈 자리 | 상태 |
|---|---|---|---|
| pinning 이 캐리어 풀을 비워 교착까지 가는 기전(스케줄러 병렬도·maxPoolSize) | [CPU 는 노는데 응답이 끊긴 서비스](../troubleshooting/01_language/2026-09-10_CPU%20%EB%8A%94%20%EB%85%B8%EB%8A%94%EB%8D%B0%20%EC%9D%91%EB%8B%B5%EC%9D%B4%20%EB%81%8A%EA%B8%B4%20%EC%84%9C%EB%B9%84%EC%8A%A4.md) | 가상 스레드 문서에 교착·스케줄러 병렬도 절 보강 | 일부 — 교착, `jdk.virtualThreadScheduler.*` |
| 가상 스레드 덤프 — jcmd Thread.dump_to_file (jstack 에 안 보임) | [CPU 는 노는데 응답이 끊긴 서비스](../troubleshooting/01_language/2026-09-10_CPU%20%EB%8A%94%20%EB%85%B8%EB%8A%94%EB%8D%B0%20%EC%9D%91%EB%8B%B5%EC%9D%B4%20%EB%81%8A%EA%B8%B4%20%EC%84%9C%EB%B9%84%EC%8A%A4.md) | 가상 스레드 관측(스레드 덤프) 문서 | 없음 |
| glibc malloc arena — 스레드가 늘면 arena 도 늘고(코어 수에서 유도된 상한), 해제해도 RSS 가 안 줄어듦 | [힙은 평평한데 몇 시간마다 죽는 컨테이너](../troubleshooting/01_language/2026-09-14_%ED%9E%99%EC%9D%80%20%ED%8F%89%ED%8F%89%ED%95%9C%EB%8D%B0%20%EB%AA%87%20%EC%8B%9C%EA%B0%84%EB%A7%88%EB%8B%A4%20%EC%A3%BD%EB%8A%94%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88.md) | 네이티브 메모리 문서에 arena 절 보강 | 일부 — arena 가 쌓이는 단계, 상한이 코어 수에서 유도되는 계산, 지연과 메모리 교환 |
| JVM 은 cgroup 을 읽고 C 라이브러리(glibc)는 기계의 코어 수를 읽는다 — 환경 값을 누가 읽느냐 | [힙은 평평한데 몇 시간마다 죽는 컨테이너](../troubleshooting/01_language/2026-09-14_%ED%9E%99%EC%9D%80%20%ED%8F%89%ED%8F%89%ED%95%9C%EB%8D%B0%20%EB%AA%87%20%EC%8B%9C%EA%B0%84%EB%A7%88%EB%8B%A4%20%EC%A3%BD%EB%8A%94%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88.md) | 네이티브 메모리 문서 | 일부 — C 라이브러리 쪽이 cgroup 을 읽지 않는다는 점 |
| DNS 캐시는 런타임마다 다르다(JVM 은 오래 붙들고 Node.js 는 안 함) | [한 하위 서비스에서 시작된 전면 오류](../troubleshooting/02_os/2026-09-08_%ED%95%9C%20%ED%95%98%EC%9C%84%20%EC%84%9C%EB%B9%84%EC%8A%A4%EC%97%90%EC%84%9C%20%EC%8B%9C%EC%9E%91%EB%90%9C%20%EC%A0%84%EB%A9%B4%20%EC%98%A4%EB%A5%98.md) | JVM 네트워킹(`networkaddress.cache.ttl`) 문서 | 일부 — 런타임마다 정책이 갈린다는 대비(JVM 쪽은 `02_os` 07-02·`08_cloud` 07-01 에 단락이 있음) |
