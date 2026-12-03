---
title: Go 개발 키워드
tags: [keywords, go, concurrency, testing, network, cloud-native]
status: final
related:
  - ../README.md
  - ../02_os/os-keywords.md
  - ../02_os/network-keywords.md
updated: 2026-10-14
---

# Go 개발 키워드
---

> Go 개발 키워드 표. 문서를 쓸 때 참고합니다.



## 1단계 · 문법

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 개발 환경 · `go` 명령 · 모듈 초기화 | 필수 | [go 명령](../01_language/book/lgo_learning-go/01-01.go%20%EB%AA%85%EB%A0%B9%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%A7%8C%EB%93%A4%EA%B3%A0%20%EB%8B%A4%EB%93%AC%EA%B3%A0%20%EA%B2%80%EC%82%AC%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 1장 |
| 변수 · 상수 · 타입 선언 | 필수 | [var 와 짧은 선언](../01_language/book/lgo_learning-go/02-02.var%20%EC%99%80%20%EC%A7%A7%EC%9D%80%20%EC%84%A0%EC%96%B8%EC%9D%80%20%EC%9D%98%EB%8F%84%EB%A5%BC%20%EB%93%9C%EB%9F%AC%EB%82%B4%EB%8A%94%20%EC%84%A0%ED%83%9D%EC%9E%85%EB%8B%88%EB%8B%A4.md) | Learning Go 2장 |
| `const` 와 `iota` · 타입 변환 · 타입 추론 | 필수 | [타입과 리터럴](../01_language/book/lgo_learning-go/02-01.%ED%83%80%EC%9E%85%EC%9D%80%20%EC%9E%90%EB%8F%99%EC%9C%BC%EB%A1%9C%20%EC%84%9E%EC%9D%B4%EC%A7%80%20%EC%95%8A%EA%B3%A0%20%EB%A6%AC%ED%84%B0%EB%9F%B4%EB%A7%8C%20%EC%9C%A0%EC%97%B0%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [iota](../01_language/book/lgo_learning-go/07-02.%ED%83%80%EC%9E%85%20%EC%84%A0%EC%96%B8%EA%B3%BC%20%EC%9E%84%EB%B2%A0%EB%94%A9%EC%9D%80%20%EC%83%81%EC%86%8D%EC%9D%B4%20%EC%95%84%EB%8B%88%EB%9D%BC%20%EC%9D%B4%EB%A6%84%20%EB%B6%99%EC%9D%B4%EA%B8%B0%EC%99%80%20%EC%8A%B9%EA%B2%A9%EC%9E%85%EB%8B%88%EB%8B%A4.md) | Learning Go 2·7장 |
| array · slice · capacity · `append` | 필수 | [slice](../01_language/book/lgo_learning-go/03-01.slice%20%EB%8A%94%20%EB%B0%B0%EC%97%B4%EC%9D%84%20%EB%82%98%EB%88%A0%20%EC%93%B0%EB%8A%94%20%EC%B0%BD%EC%9E%85%EB%8B%88%EB%8B%A4.md) | Learning Go 3장 |
| map · struct · zero value | 필수 | [map](../01_language/book/lgo_learning-go/03-02.%EB%AC%B8%EC%9E%90%EC%97%B4%EC%9D%80%20%EB%B0%94%EC%9D%B4%ED%8A%B8%EC%9D%B4%EA%B3%A0%20map%20%EC%9D%80%20%EC%97%86%EB%8A%94%20%ED%82%A4%EC%97%90%20%EC%A0%9C%EB%A1%9C%20%EA%B0%92%EC%9D%84%20%EB%8F%8C%EB%A0%A4%EC%A4%8D%EB%8B%88%EB%8B%A4.md) · [struct](../01_language/book/lgo_learning-go/03-03.struct%20%EB%8A%94%20%ED%83%80%EC%9E%85%EC%9D%B4%20%EB%8B%A4%EB%A5%B8%20%EA%B0%92%EC%9D%84%20%EC%9D%B4%EB%A6%84%EC%9C%BC%EB%A1%9C%20%EB%AC%B6%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 3장 |
| 문자열 · byte · rune · raw string literal | 필수 | [리터럴](../01_language/book/lgo_learning-go/02-01.%ED%83%80%EC%9E%85%EC%9D%80%20%EC%9E%90%EB%8F%99%EC%9C%BC%EB%A1%9C%20%EC%84%9E%EC%9D%B4%EC%A7%80%20%EC%95%8A%EA%B3%A0%20%EB%A6%AC%ED%84%B0%EB%9F%B4%EB%A7%8C%20%EC%9C%A0%EC%97%B0%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [문자열](../01_language/book/lgo_learning-go/03-02.%EB%AC%B8%EC%9E%90%EC%97%B4%EC%9D%80%20%EB%B0%94%EC%9D%B4%ED%8A%B8%EC%9D%B4%EA%B3%A0%20map%20%EC%9D%80%20%EC%97%86%EB%8A%94%20%ED%82%A4%EC%97%90%20%EC%A0%9C%EB%A1%9C%20%EA%B0%92%EC%9D%84%20%EB%8F%8C%EB%A0%A4%EC%A4%8D%EB%8B%88%EB%8B%A4.md) | Learning Go 2·3장 |
| comma-ok 관용구 — map 조회 · type assertion · channel 수신 | 추천 | [map 조회](../01_language/book/lgo_learning-go/03-02.%EB%AC%B8%EC%9E%90%EC%97%B4%EC%9D%80%20%EB%B0%94%EC%9D%B4%ED%8A%B8%EC%9D%B4%EA%B3%A0%20map%20%EC%9D%80%20%EC%97%86%EB%8A%94%20%ED%82%A4%EC%97%90%20%EC%A0%9C%EB%A1%9C%20%EA%B0%92%EC%9D%84%20%EB%8F%8C%EB%A0%A4%EC%A4%8D%EB%8B%88%EB%8B%A4.md) · [타입 단언](../01_language/book/lgo_learning-go/07-04.%ED%83%80%EC%9E%85%20%EB%8B%A8%EC%96%B8%EC%9D%80%20%EC%95%84%EA%BB%B4%20%EC%93%B0%EA%B3%A0%20%EC%95%94%EB%AC%B5%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%EB%A1%9C%20%EC%9D%98%EC%A1%B4%EC%84%B1%EC%9D%84%20%EC%A3%BC%EC%9E%85%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [채널 수신](../01_language/book/lgo_learning-go/12-01.%EA%B3%A0%EB%A3%A8%ED%8B%B4%EC%9D%80%20%EB%9F%B0%ED%83%80%EC%9E%84%EC%9D%B4%20%EB%82%98%EB%88%A0%20%EB%8F%8C%EB%A6%AC%EB%8A%94%20%EA%B0%80%EB%B2%BC%EC%9A%B4%20%EC%8A%A4%EB%A0%88%EB%93%9C%EC%9D%B4%EA%B3%A0%20%EC%B1%84%EB%84%90%EB%A1%9C%20%EA%B0%92%EC%9D%84%20%EC%A3%BC%EA%B3%A0%EB%B0%9B%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 3·7·12장 |
| `if` · `for` · `switch` · 블록 · 섀도잉 | 필수 | [섀도잉](../01_language/book/lgo_learning-go/04-01.%EC%95%88%EC%AA%BD%20%EB%B8%94%EB%A1%9D%EC%9D%98%20%EA%B0%99%EC%9D%80%20%EC%9D%B4%EB%A6%84%EC%9D%80%20%EB%B0%94%EA%B9%A5%20%EB%B3%80%EC%88%98%EB%A5%BC%20%EA%B0%80%EB%A6%BD%EB%8B%88%EB%8B%A4.md) · [for](../01_language/book/lgo_learning-go/04-02.for%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%84%A4%20%EA%B0%80%EC%A7%80%20%EB%B0%98%EB%B3%B5%EC%9D%84%20%EC%94%81%EB%8B%88%EB%8B%A4.md) · [switch](../01_language/book/lgo_learning-go/04-03.switch%20%EB%8A%94%20%EA%B8%B0%EB%B3%B8%EC%9C%BC%EB%A1%9C%20%EB%B9%A0%EC%A0%B8%EB%82%98%EA%B0%80%EA%B3%A0%20break%20%EB%8A%94%20%EB%9D%BC%EB%B2%A8%EB%A1%9C%20%EA%B3%A0%EB%A6%85%EB%8B%88%EB%8B%A4.md) | Learning Go 4장 |
| 함수 · 다중 반환 · `defer` | 필수 | [다중 반환](../01_language/book/lgo_learning-go/05-01.Go%20%ED%95%A8%EC%88%98%EB%8A%94%20%EC%97%AC%EB%9F%AC%20%EA%B0%92%EC%9D%84%20%EB%8F%8C%EB%A0%A4%EC%A3%BC%EA%B3%A0%20%EC%98%A4%EB%A5%98%EB%8A%94%20%EB%A7%88%EC%A7%80%EB%A7%89%20%EA%B0%92%EC%9E%85%EB%8B%88%EB%8B%A4.md) · [defer](../01_language/book/lgo_learning-go/05-03.defer%20%EB%8A%94%20%ED%95%A8%EC%88%98%EA%B0%80%20%EB%81%9D%EB%82%A0%20%EB%95%8C%20%EC%A0%95%EB%A6%AC%ED%95%98%EA%B3%A0%20%EC%9D%B8%EC%9E%90%EB%8A%94%20%EB%8A%98%20%EB%B3%B5%EC%82%AC%EB%90%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 5장 |
| 익명 함수 · 클로저 · 가변 인자 · 함수를 값으로 | 필수 | [클로저](../01_language/book/lgo_learning-go/05-02.%ED%95%A8%EC%88%98%EB%8A%94%20%EA%B0%92%EC%9D%B4%EA%B3%A0%20%ED%81%B4%EB%A1%9C%EC%A0%80%EB%8A%94%20%EB%B0%94%EA%B9%A5%20%EB%B3%80%EC%88%98%EB%A5%BC%20%EB%B6%99%EC%9E%A1%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 5장 |
| 포인터와 값 의미론 — 무엇이 복사되는가 | 필수 | [포인터](../01_language/book/lgo_learning-go/06-01.%ED%8F%AC%EC%9D%B8%ED%84%B0%EB%8A%94%20%EA%B0%92%EC%9D%B4%20%EB%86%93%EC%9D%B8%20%EC%A3%BC%EC%86%8C%EB%A5%BC%20%EB%8B%B4%EA%B3%A0%20%EA%B0%9D%EC%B2%B4%20%EB%B3%80%EC%88%98%EB%8F%84%20%EC%82%AC%EC%8B%A4%20%ED%8F%AC%EC%9D%B8%ED%84%B0%EC%9E%85%EB%8B%88%EB%8B%A4.md) · [포인터 매개변수](../01_language/book/lgo_learning-go/06-02.%ED%8F%AC%EC%9D%B8%ED%84%B0%20%EB%A7%A4%EA%B0%9C%EB%B3%80%EC%88%98%EB%8A%94%20%EB%B0%94%EA%BF%94%EB%8F%84%20%EB%90%9C%EB%8B%A4%EB%8A%94%20%ED%91%9C%EC%8B%9C%EC%9D%B4%EA%B3%A0%20slice%20%EB%8A%94%20%EA%B8%B8%EC%9D%B4%EA%B9%8C%EC%A7%80%20%EB%B3%B5%EC%82%AC%EB%90%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 6장 |
| 작은 프로젝트로 손에 익히기 | 선택 | | Pocket-Sized Projects 2~5장 |



## 2단계 · 타입 설계

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 메서드 · receiver 선택 · method set | 필수 | [메서드](../01_language/book/lgo_learning-go/07-01.%EB%A9%94%EC%84%9C%EB%93%9C%EB%8A%94%20%EB%A6%AC%EC%8B%9C%EB%B2%84%EB%A1%9C%20%ED%83%80%EC%9E%85%EC%97%90%20%EB%B6%99%EA%B3%A0%20%ED%8F%AC%EC%9D%B8%ED%84%B0%20%EB%A6%AC%EC%8B%9C%EB%B2%84%EB%A7%8C%20%EC%9B%90%EB%B3%B8%EC%9D%84%20%EB%B0%94%EA%BF%89%EB%8B%88%EB%8B%A4.md) | Learning Go 7장 |
| 인터페이스 · 암묵 구현 · 쓰는 쪽에 두기 | 필수 | [인터페이스](../01_language/book/lgo_learning-go/07-03.%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%EB%8A%94%20%EC%95%94%EB%AC%B5%EC%A0%81%EC%9C%BC%EB%A1%9C%20%EB%A7%8C%EC%A1%B1%EB%90%98%EA%B3%A0%20nil%20%EC%9D%80%20%ED%83%80%EC%9E%85%EA%B3%BC%20%EA%B0%92%EC%9D%B4%20%EB%AA%A8%EB%91%90%20%EB%B9%84%EC%96%B4%EC%95%BC%20%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [의존성 주입](../01_language/book/lgo_learning-go/07-04.%ED%83%80%EC%9E%85%20%EB%8B%A8%EC%96%B8%EC%9D%80%20%EC%95%84%EA%BB%B4%20%EC%93%B0%EA%B3%A0%20%EC%95%94%EB%AC%B5%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%EB%A1%9C%20%EC%9D%98%EC%A1%B4%EC%84%B1%EC%9D%84%20%EC%A3%BC%EC%9E%85%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 7장 |
| embedding · 상속 대신 조합 | 필수 | [임베딩](../01_language/book/lgo_learning-go/07-02.%ED%83%80%EC%9E%85%20%EC%84%A0%EC%96%B8%EA%B3%BC%20%EC%9E%84%EB%B2%A0%EB%94%A9%EC%9D%80%20%EC%83%81%EC%86%8D%EC%9D%B4%20%EC%95%84%EB%8B%88%EB%9D%BC%20%EC%9D%B4%EB%A6%84%20%EB%B6%99%EC%9D%B4%EA%B8%B0%EC%99%80%20%EC%8A%B9%EA%B2%A9%EC%9E%85%EB%8B%88%EB%8B%A4.md) | Learning Go 7장 |
| type assertion · type switch | 추천 | [타입 단언](../01_language/book/lgo_learning-go/07-04.%ED%83%80%EC%9E%85%20%EB%8B%A8%EC%96%B8%EC%9D%80%20%EC%95%84%EA%BB%B4%20%EC%93%B0%EA%B3%A0%20%EC%95%94%EB%AC%B5%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%EB%A1%9C%20%EC%9D%98%EC%A1%B4%EC%84%B1%EC%9D%84%20%EC%A3%BC%EC%9E%85%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 7장 |
| error value · wrapping · sentinel error · `pkg/errors` 의 `Wrap` 과 표준 `%w` 의 갈림 | 필수 | [오류 값](../01_language/book/lgo_learning-go/09-01.Go%20%EC%98%A4%EB%A5%98%EB%8A%94%20%EB%A7%88%EC%A7%80%EB%A7%89%20%EB%B0%98%ED%99%98%20%EA%B0%92%EC%9D%B4%EA%B3%A0%20%EC%84%BC%ED%8B%B0%EB%84%90%EA%B3%BC%20%EC%82%AC%EC%9A%A9%EC%9E%90%20%EC%A0%95%EC%9D%98%20%ED%83%80%EC%9E%85%EC%9C%BC%EB%A1%9C%20%EB%9C%BB%EC%9D%84%20%EB%8B%B4%EC%8A%B5%EB%8B%88%EB%8B%A4.md) · [오류 감싸기](../01_language/book/lgo_learning-go/09-02.%EC%98%A4%EB%A5%98%EB%A5%BC%20%EA%B0%90%EC%8B%B8%EB%A9%B4%20%ED%8A%B8%EB%A6%AC%EA%B0%80%20%EB%90%98%EA%B3%A0%20errors.Is%20%EC%99%80%20As%20%EA%B0%80%20%EA%B7%B8%20%EC%95%88%EC%9D%84%20%EC%B0%BE%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 9장 |
| `errors.Is` · `errors.As` · 실패 맥락 보존 · 여러 에러 취합 · `errors.Join` · multierror | 필수 | [errors.Is·As](../01_language/book/lgo_learning-go/09-02.%EC%98%A4%EB%A5%98%EB%A5%BC%20%EA%B0%90%EC%8B%B8%EB%A9%B4%20%ED%8A%B8%EB%A6%AC%EA%B0%80%20%EB%90%98%EA%B3%A0%20errors.Is%20%EC%99%80%20As%20%EA%B0%80%20%EA%B7%B8%20%EC%95%88%EC%9D%84%20%EC%B0%BE%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 9장 |
| `panic` · `recover` — 언제 쓰고 언제 안 쓰는가 · stack trace | 추천 | [panic·recover](../01_language/book/lgo_learning-go/09-03.panic%20%EC%9D%80%20%EB%B3%B5%EA%B5%AC%ED%95%A0%20%EC%88%98%20%EC%97%86%EC%9D%84%20%EB%95%8C%EB%A7%8C%20%EC%93%B0%EA%B3%A0%20recover%20%EB%8A%94%20API%20%EA%B2%BD%EA%B3%84%EC%97%90%EC%84%9C%20%EC%94%81%EB%8B%88%EB%8B%A4.md) | Learning Go 9장 |
| 제네릭 · 타입 파라미터 · 제약 · 제네릭 컬렉션 도우미 · samber/lo | 추천 | [제네릭](../01_language/book/lgo_learning-go/08-01.%EC%A0%9C%EB%84%A4%EB%A6%AD%EC%9D%80%20%ED%83%80%EC%9E%85%20%EB%A7%A4%EA%B0%9C%EB%B3%80%EC%88%98%EB%A1%9C%20%ED%95%9C%20%EB%B2%88%20%EC%93%B0%EA%B3%A0%20%EC%BB%B4%ED%8C%8C%EC%9D%BC%20%EC%8B%9C%EC%A0%90%EC%97%90%20%ED%83%80%EC%9E%85%EC%9D%84%20%EA%B2%80%EC%82%AC%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [타입 요소](../01_language/book/lgo_learning-go/08-02.%ED%83%80%EC%9E%85%20%EC%9A%94%EC%86%8C%EB%8A%94%20%EC%93%B8%20%EC%88%98%20%EC%9E%88%EB%8A%94%20%EC%97%B0%EC%82%B0%EC%9E%90%EB%A5%BC%20%EC%A0%95%ED%95%98%EA%B3%A0%20~%20%EB%8A%94%20%EB%B0%94%ED%83%95%20%ED%83%80%EC%9E%85%EA%B9%8C%EC%A7%80%20%EB%84%93%ED%9E%99%EB%8B%88%EB%8B%A4.md) · [제네릭의 한계](../01_language/book/lgo_learning-go/08-03.Go%20%EC%A0%9C%EB%84%A4%EB%A6%AD%EC%9D%80%20%EC%9D%BC%EB%B6%80%EB%9F%AC%20%EC%9E%91%EA%B2%8C%20%EB%A7%8C%EB%93%A4%EC%97%88%EA%B3%A0%20%EC%84%B1%EB%8A%A5%EC%9D%84%20%EC%9C%84%ED%95%B4%20%EB%B0%94%EA%BF%80%20%EB%8F%84%EA%B5%AC%EA%B0%80%20%EC%95%84%EB%8B%99%EB%8B%88%EB%8B%A4.md) | Learning Go 8장 |
| 제네릭으로 캐시 만들기 · LRU 축출 · 동시 접근 보호 · golang-lru | 선택 | | Pocket-Sized Projects 7장 |



## 3단계 · 관용구와 도구

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 패키지 경계 · 네이밍 · import 규약 | 필수 | [패키지](../01_language/book/lgo_learning-go/10-02.%ED%8C%A8%ED%82%A4%EC%A7%80%EB%8A%94%20%EB%8C%80%EB%AC%B8%EC%9E%90%EB%A1%9C%20%EB%82%B4%EB%B3%B4%EB%82%B4%EA%B3%A0%20%EC%9D%B4%EB%A6%84%EC%9C%BC%EB%A1%9C%20%EA%B8%B0%EB%8A%A5%EC%9D%84%20%EB%A7%90%ED%95%98%EB%A9%B0%20internal%20%EB%A1%9C%20%EA%B0%90%EC%B6%A5%EB%8B%88%EB%8B%A4.md) | Learning Go 10장 |
| 함수형 옵션 — 가변 인자로 받는 설정 · 기본값 · 호출부를 깨지 않는 확장 · 라이브러리의 `With…` 옵션 읽기 | 추천 | | |
| module · MVS · workspace | 필수 | [모듈](../01_language/book/lgo_learning-go/10-01.%EB%AA%A8%EB%93%88%EC%9D%80%20go.mod%20%EB%A1%9C%20%ED%95%9C%20%EB%8B%A8%EC%9C%84%EA%B0%80%20%EB%90%98%EA%B3%A0%20go%20%EC%A7%80%EC%8B%9C%EC%96%B4%EA%B0%80%20%EB%B9%8C%EB%93%9C%ED%95%A0%20Go%20%EB%B2%84%EC%A0%84%EC%9D%84%20%EC%A0%95%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [MVS](../01_language/book/lgo_learning-go/10-03.%EC%84%9C%EB%93%9C%ED%8C%8C%ED%8B%B0%20%EB%AA%A8%EB%93%88%EC%9D%80%20go%20get%20%EC%9C%BC%EB%A1%9C%20%EB%93%A4%EC%9D%B4%EA%B3%A0%20%EC%B5%9C%EC%86%8C%20%EB%B2%84%EC%A0%84%20%EC%84%A0%ED%83%9D%EC%9C%BC%EB%A1%9C%20%EB%B2%84%EC%A0%84%EC%9D%84%20%EA%B3%A0%EB%A6%85%EB%8B%88%EB%8B%A4.md) · [워크스페이스](../01_language/book/lgo_learning-go/10-04.%EB%AA%A8%EB%93%88%EC%9D%80%20%ED%83%9C%EA%B7%B8%EB%A1%9C%20%EA%B2%8C%EC%8B%9C%ED%95%98%EA%B3%A0%20%EC%9B%8C%ED%81%AC%EC%8A%A4%ED%8E%98%EC%9D%B4%EC%8A%A4%EC%99%80%20%ED%94%84%EB%A1%9D%EC%8B%9C%EB%A1%9C%20%EB%8B%A4%EB%A3%B9%EB%8B%88%EB%8B%A4.md) | Learning Go 10장 |
| `go build` · `go vet` · staticcheck · `gofmt` | 필수 | [go 명령](../01_language/book/lgo_learning-go/01-01.go%20%EB%AA%85%EB%A0%B9%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%A7%8C%EB%93%A4%EA%B3%A0%20%EB%8B%A4%EB%93%AC%EA%B3%A0%20%EA%B2%80%EC%82%AC%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [린터](../01_language/book/lgo_learning-go/11-02.%EB%A6%B0%ED%84%B0%EB%8A%94%20%EB%AF%BF%EB%90%98%20%ED%99%95%EC%9D%B8%ED%95%98%EB%A9%B0%20%EC%93%B0%EA%B3%A0%20govulncheck%20%EB%8A%94%20%EC%8B%A4%EC%A0%9C%EB%A1%9C%20%EB%B6%80%EB%A5%B4%EB%8A%94%20%EC%B7%A8%EC%95%BD%20%EC%BD%94%EB%93%9C%EB%A5%BC%20%EC%A7%9A%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 1·11장 |
| `go mod tidy` · vendor · 모듈 배포 · semver · retract | 추천 | [서드파티 모듈](../01_language/book/lgo_learning-go/10-03.%EC%84%9C%EB%93%9C%ED%8C%8C%ED%8B%B0%20%EB%AA%A8%EB%93%88%EC%9D%80%20go%20get%20%EC%9C%BC%EB%A1%9C%20%EB%93%A4%EC%9D%B4%EA%B3%A0%20%EC%B5%9C%EC%86%8C%20%EB%B2%84%EC%A0%84%20%EC%84%A0%ED%83%9D%EC%9C%BC%EB%A1%9C%20%EB%B2%84%EC%A0%84%EC%9D%84%20%EA%B3%A0%EB%A6%85%EB%8B%88%EB%8B%A4.md) · [모듈 게시](../01_language/book/lgo_learning-go/10-04.%EB%AA%A8%EB%93%88%EC%9D%80%20%ED%83%9C%EA%B7%B8%EB%A1%9C%20%EA%B2%8C%EC%8B%9C%ED%95%98%EA%B3%A0%20%EC%9B%8C%ED%81%AC%EC%8A%A4%ED%8E%98%EC%9D%B4%EC%8A%A4%EC%99%80%20%ED%94%84%EB%A1%9D%EC%8B%9C%EB%A1%9C%20%EB%8B%A4%EB%A3%B9%EB%8B%88%EB%8B%A4.md) | Learning Go 10장 |
| `go install` · goimports · golangci-lint · revive · govulncheck | 추천 | [go install](../01_language/book/lgo_learning-go/11-01.go%20run%20%EC%9D%80%20%EC%9E%84%EC%8B%9C%EB%A1%9C%20%EB%B9%8C%EB%93%9C%ED%95%B4%20%EB%B0%94%EB%A1%9C%20%EC%8B%A4%ED%96%89%ED%95%98%EA%B3%A0%20go%20install%20%EC%9D%80%20%40%EB%B2%84%EC%A0%84%EC%9C%BC%EB%A1%9C%20%EB%8F%84%EA%B5%AC%EB%A5%BC%20%EC%84%A4%EC%B9%98%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [린터·govulncheck](../01_language/book/lgo_learning-go/11-02.%EB%A6%B0%ED%84%B0%EB%8A%94%20%EB%AF%BF%EB%90%98%20%ED%99%95%EC%9D%B8%ED%95%98%EB%A9%B0%20%EC%93%B0%EA%B3%A0%20govulncheck%20%EB%8A%94%20%EC%8B%A4%EC%A0%9C%EB%A1%9C%20%EB%B6%80%EB%A5%B4%EB%8A%94%20%EC%B7%A8%EC%95%BD%20%EC%BD%94%EB%93%9C%EB%A5%BC%20%EC%A7%9A%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 11장 |
| build tag · 크로스 컴파일 `GOOS` · `GOARCH` · `-ldflags` | 추천 | [빌드 대상](../01_language/book/lgo_learning-go/11-04.Go%20%EB%B0%94%EC%9D%B4%EB%84%88%EB%A6%AC%EB%8A%94%20%EB%B9%8C%EB%93%9C%20%EC%A0%95%EB%B3%B4%EB%A5%BC%20%ED%92%88%EA%B3%A0%20GOOS%C2%B7GOARCH%20%EC%99%80%20%EB%B9%8C%EB%93%9C%20%ED%83%9C%EA%B7%B8%EB%A1%9C%20%EB%8C%80%EC%83%81%EC%9D%84%20%EA%B0%80%EB%A6%BD%EB%8B%88%EB%8B%A4.md) | Learning Go 11장 · Pocket-Sized Projects 12장 |
| `context` — 취소 · 값 전달 · deadline | 필수 | [context](../01_language/book/lgo_learning-go/14-01.context%20%EB%8A%94%20%EC%B2%AB%20%EB%A7%A4%EA%B0%9C%EB%B3%80%EC%88%98%EB%A1%9C%20%EB%84%98%EA%B8%B0%EA%B3%A0%20%EA%B0%92%EC%9D%80%20%EB%82%B4%EB%B3%B4%EB%82%B4%EC%A7%80%20%EC%95%8A%EC%9D%80%20%ED%82%A4%EB%A1%9C%20%EB%8B%B4%EC%8A%B5%EB%8B%88%EB%8B%A4.md) · [취소](../01_language/book/lgo_learning-go/14-02.%EC%B7%A8%EC%86%8C%ED%95%A0%20%EC%88%98%20%EC%9E%88%EB%8A%94%20context%20%EB%8A%94%20cancel%20%EC%9D%84%20%EA%BC%AD%20%EB%B6%80%EB%A5%B4%EA%B3%A0%20Done%20%EC%B1%84%EB%84%90%EB%A1%9C%20%EB%A9%88%EC%B6%94%EB%A9%B0%20Cause%20%EB%A1%9C%20%EC%9D%B4%EC%9C%A0%EB%A5%BC%20%EB%82%A8%EA%B9%81%EB%8B%88%EB%8B%A4.md) · [타임아웃](../01_language/book/lgo_learning-go/14-03.WithTimeout%20%EC%9D%80%20%EC%9A%94%EC%B2%AD%20%EC%8B%9C%EA%B0%84%EC%9D%84%20%EC%A0%9C%ED%95%9C%ED%95%98%EA%B3%A0%20%EC%9E%90%EC%8B%9D%EC%9D%80%20%EB%B6%80%EB%AA%A8%20%EA%B8%B0%ED%95%9C%EC%9D%84%20%EB%84%98%EC%A7%80%20%EB%AA%BB%ED%95%98%EB%A9%B0%20%EA%B8%B4%20%EA%B3%84%EC%82%B0%EC%9D%80%20%EC%8A%A4%EC%8A%A4%EB%A1%9C%20%EC%B7%A8%EC%86%8C%EB%A5%BC%20%ED%99%95%EC%9D%B8%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 14장 |
| 표준 라이브러리 지도 | 추천 | [io](../01_language/book/lgo_learning-go/13-01.io.Reader%20%EB%8A%94%20%EB%B2%84%ED%8D%BC%EB%A5%BC%20%EB%B0%9B%EC%95%84%20%EC%B1%84%EC%9A%B0%EA%B3%A0%20%EC%9E%91%EC%9D%80%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%EB%A5%BC%20%EA%B2%B9%EC%B3%90%20%EA%B8%B0%EB%8A%A5%EC%9D%84%20%EB%8D%94%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 13장 |
| `io.Reader` · `bufio` · `time` · `encoding/json` · struct tag | 필수 | [io](../01_language/book/lgo_learning-go/13-01.io.Reader%20%EB%8A%94%20%EB%B2%84%ED%8D%BC%EB%A5%BC%20%EB%B0%9B%EC%95%84%20%EC%B1%84%EC%9A%B0%EA%B3%A0%20%EC%9E%91%EC%9D%80%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%EB%A5%BC%20%EA%B2%B9%EC%B3%90%20%EA%B8%B0%EB%8A%A5%EC%9D%84%20%EB%8D%94%ED%95%A9%EB%8B%88%EB%8B%A4.md) · [time](../01_language/book/lgo_learning-go/13-02.time%20%EC%9D%80%20Duration%20%EA%B3%BC%20Time%20%EB%91%90%20%ED%83%80%EC%9E%85%EC%9D%B4%EA%B3%A0%20%ED%98%95%EC%8B%9D%EC%9D%80%202006%EB%85%84%201%EC%9B%94%202%EC%9D%BC%20%EA%B8%B0%EC%A4%80%20%EC%8B%9C%EA%B0%81%EC%9C%BC%EB%A1%9C%20%EC%94%81%EB%8B%88%EB%8B%A4.md) · [JSON](../01_language/book/lgo_learning-go/13-03.encoding-json%20%EC%9D%80%20%EA%B5%AC%EC%A1%B0%EC%B2%B4%20%ED%83%9C%EA%B7%B8%EB%A1%9C%20%EC%9D%B4%EB%A6%84%EC%9D%84%20%EC%A0%95%ED%95%98%EA%B3%A0%20Decoder%20%EC%99%80%20Encoder%20%EB%A1%9C%20%EC%8A%A4%ED%8A%B8%EB%A6%BC%EC%9D%84%20%EB%8B%A4%EB%A3%B9%EB%8B%88%EB%8B%A4.md) | Learning Go 13장 |
| slice aliasing · interface nil | 추천 | [slice 공유](../01_language/book/lgo_learning-go/03-01.slice%20%EB%8A%94%20%EB%B0%B0%EC%97%B4%EC%9D%84%20%EB%82%98%EB%88%A0%20%EC%93%B0%EB%8A%94%20%EC%B0%BD%EC%9E%85%EB%8B%88%EB%8B%A4.md) · [slice 복사](../01_language/book/lgo_learning-go/06-02.%ED%8F%AC%EC%9D%B8%ED%84%B0%20%EB%A7%A4%EA%B0%9C%EB%B3%80%EC%88%98%EB%8A%94%20%EB%B0%94%EA%BF%94%EB%8F%84%20%EB%90%9C%EB%8B%A4%EB%8A%94%20%ED%91%9C%EC%8B%9C%EC%9D%B4%EA%B3%A0%20slice%20%EB%8A%94%20%EA%B8%B8%EC%9D%B4%EA%B9%8C%EC%A7%80%20%EB%B3%B5%EC%82%AC%EB%90%A9%EB%8B%88%EB%8B%A4.md) · [interface nil](../01_language/book/lgo_learning-go/07-03.%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%EB%8A%94%20%EC%95%94%EB%AC%B5%EC%A0%81%EC%9C%BC%EB%A1%9C%20%EB%A7%8C%EC%A1%B1%EB%90%98%EA%B3%A0%20nil%20%EC%9D%80%20%ED%83%80%EC%9E%85%EA%B3%BC%20%EA%B0%92%EC%9D%B4%20%EB%AA%A8%EB%91%90%20%EB%B9%84%EC%96%B4%EC%95%BC%20%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 3·6·7장 |
| goroutine leak · loop variable · context 오용 | 추천 | [루프 변수](../01_language/book/lgo_learning-go/04-02.for%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%84%A4%20%EA%B0%80%EC%A7%80%20%EB%B0%98%EB%B3%B5%EC%9D%84%20%EC%94%81%EB%8B%88%EB%8B%A4.md) · [고루틴 종료](../01_language/book/lgo_learning-go/12-02.select%20%EB%8A%94%20%EC%A4%80%EB%B9%84%EB%90%9C%20case%20%EB%A5%BC%20%EB%AC%B4%EC%9E%91%EC%9C%84%EB%A1%9C%20%EA%B3%A0%EB%A5%B4%EA%B3%A0%20%EA%B3%A0%EB%A3%A8%ED%8B%B4%EC%9D%80%20%EB%B0%98%EB%93%9C%EC%8B%9C%20%EB%81%9D%EB%82%98%EA%B2%8C%20%EB%A7%8C%EB%93%AD%EB%8B%88%EB%8B%A4.md) · [context](../01_language/book/lgo_learning-go/14-01.context%20%EB%8A%94%20%EC%B2%AB%20%EB%A7%A4%EA%B0%9C%EB%B3%80%EC%88%98%EB%A1%9C%20%EB%84%98%EA%B8%B0%EA%B3%A0%20%EA%B0%92%EC%9D%80%20%EB%82%B4%EB%B3%B4%EB%82%B4%EC%A7%80%20%EC%95%8A%EC%9D%80%20%ED%82%A4%EB%A1%9C%20%EB%8B%B4%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 4·12·14장 |
| reflect · unsafe · cgo | 선택 | [리플렉션](../01_language/book/lgo_learning-go/16-01.%EB%A6%AC%ED%94%8C%EB%A0%89%EC%85%98%EC%9D%80%20%EC%8B%A4%ED%96%89%20%EC%A4%91%EC%97%90%20%ED%83%80%EC%9E%85%EA%B3%BC%20%EA%B0%92%EC%9D%84%20%EB%8B%A4%EB%A3%A8%EA%B3%A0%20Kind%20%EC%97%90%20%EB%A7%9E%EC%A7%80%20%EC%95%8A%EB%8A%94%20%EB%A9%94%EC%84%9C%EB%93%9C%EB%8A%94%20%ED%8C%A8%EB%8B%89%EC%9D%84%20%EB%83%85%EB%8B%88%EB%8B%A4.md) · [unsafe](../01_language/book/lgo_learning-go/16-03.unsafe%20%EB%8A%94%20%EB%A9%94%EB%AA%A8%EB%A6%AC%20%EB%B0%B0%EC%B9%98%EB%A5%BC%20%EB%93%9C%EB%9F%AC%EB%82%B4%20%EB%B0%94%EC%9D%B4%ED%8A%B8%EC%99%80%20%EA%B5%AC%EC%A1%B0%EC%B2%B4%EB%A5%BC%20%EA%B3%A7%EB%B0%94%EB%A1%9C%20%EB%B0%94%EA%BE%B8%EA%B3%A0%20checkptr%20%EC%9D%B4%20%EC%98%A4%EC%9A%A9%EC%9D%84%20%EC%9E%A1%EC%8A%B5%EB%8B%88%EB%8B%A4.md) · [cgo](../01_language/book/lgo_learning-go/16-04.cgo%20%EB%8A%94%20C%20%EB%9D%BC%EC%9D%B4%EB%B8%8C%EB%9F%AC%EB%A6%AC%EB%A5%BC%20%EC%9E%87%EB%8A%94%20%EB%8B%A4%EB%A6%AC%EC%9D%B4%EC%A7%80%20%EC%84%B1%EB%8A%A5%EC%9D%84%20%EC%96%BB%EB%8A%94%20%EB%8F%84%EA%B5%AC%EA%B0%80%20%EC%95%84%EB%8B%99%EB%8B%88%EB%8B%A4.md) | Learning Go 16장 |
| cgo 경계의 메모리 소유권 — ABI · FFI · 누가 free 하는가 | 선택 | [cgo](../01_language/book/lgo_learning-go/16-04.cgo%20%EB%8A%94%20C%20%EB%9D%BC%EC%9D%B4%EB%B8%8C%EB%9F%AC%EB%A6%AC%EB%A5%BC%20%EC%9E%87%EB%8A%94%20%EB%8B%A4%EB%A6%AC%EC%9D%B4%EC%A7%80%20%EC%84%B1%EB%8A%A5%EC%9D%84%20%EC%96%BB%EB%8A%94%20%EB%8F%84%EA%B5%AC%EA%B0%80%20%EC%95%84%EB%8B%99%EB%8B%88%EB%8B%A4.md) | Learning Go 16장 |
| `go generate` 와 코드 생성 — proto · OpenAPI 스키마에서 코드로 · 인터페이스에서 mock 생성 · mockgen · 코드 주석에서 OpenAPI 명세 생성 · swag | 선택 | [embed·go generate](../01_language/book/lgo_learning-go/11-03.embed%20%EC%A7%80%EC%8B%9C%EC%96%B4%EB%8A%94%20%ED%8C%8C%EC%9D%BC%EC%9D%84%20%EB%B0%94%EC%9D%B4%EB%84%88%EB%A6%AC%EC%97%90%20%EB%84%A3%EA%B3%A0%20go%20generate%20%EB%8A%94%20%EC%BD%94%EB%93%9C%EB%A5%BC%20%EB%A7%8C%EB%93%A4%EC%96%B4%20%EB%83%85%EB%8B%88%EB%8B%A4.md) | Learning Go 11장 |
| 순수 Go 빌드 — `CGO_ENABLED=0` · C 라이브러리에 기대지 않는 단일 바이너리 | 추천 | | |



## 4단계 · 동시성

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| goroutine · `GOMAXPROCS` · 스케줄러 | 필수 | [고루틴](../01_language/book/lgo_learning-go/12-01.%EA%B3%A0%EB%A3%A8%ED%8B%B4%EC%9D%80%20%EB%9F%B0%ED%83%80%EC%9E%84%EC%9D%B4%20%EB%82%98%EB%88%A0%20%EB%8F%8C%EB%A6%AC%EB%8A%94%20%EA%B0%80%EB%B2%BC%EC%9A%B4%20%EC%8A%A4%EB%A0%88%EB%93%9C%EC%9D%B4%EA%B3%A0%20%EC%B1%84%EB%84%90%EB%A1%9C%20%EA%B0%92%EC%9D%84%20%EC%A3%BC%EA%B3%A0%EB%B0%9B%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learn Concurrent Programming with Go 1·2장 |
| 메모리 공유와 경쟁 상태 | 필수 | | Learn Concurrent Programming with Go 3장 |
| mutex · RWMutex | 필수 | [뮤텍스](../01_language/book/lgo_learning-go/12-04.%EC%B1%84%EB%84%90%EB%A1%9C%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8%EC%9D%84%20%EC%A7%9C%EA%B3%A0%20%EA%B3%B5%EC%9C%A0%20%ED%95%84%EB%93%9C%EB%8A%94%20%EB%AE%A4%ED%85%8D%EC%8A%A4%EB%A1%9C%20%EC%A7%80%ED%82%B5%EB%8B%88%EB%8B%A4.md) | Learn Concurrent Programming with Go 4장 |
| WaitGroup · barrier | 필수 | [WaitGroup](../01_language/book/lgo_learning-go/12-03.%EB%B2%84%ED%8D%BC%20%EC%B1%84%EB%84%90%EC%9D%80%20%EA%B0%9C%EC%88%98%EB%A5%BC%20%EC%95%8C%20%EB%95%8C%20%EC%93%B0%EA%B3%A0%20WaitGroup%20%EA%B3%BC%20Once%20%EA%B0%80%20%EA%B8%B0%EB%8B%A4%EB%A6%BC%EA%B3%BC%20%ED%95%9C%20%EB%B2%88%20%EC%8B%A4%ED%96%89%EC%9D%84%20%EB%A7%A1%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learn Concurrent Programming with Go 6장 |
| channel · buffered channel · `select` | 필수 | [채널](../01_language/book/lgo_learning-go/12-01.%EA%B3%A0%EB%A3%A8%ED%8B%B4%EC%9D%80%20%EB%9F%B0%ED%83%80%EC%9E%84%EC%9D%B4%20%EB%82%98%EB%88%A0%20%EB%8F%8C%EB%A6%AC%EB%8A%94%20%EA%B0%80%EB%B2%BC%EC%9A%B4%20%EC%8A%A4%EB%A0%88%EB%93%9C%EC%9D%B4%EA%B3%A0%20%EC%B1%84%EB%84%90%EB%A1%9C%20%EA%B0%92%EC%9D%84%20%EC%A3%BC%EA%B3%A0%EB%B0%9B%EC%8A%B5%EB%8B%88%EB%8B%A4.md) · [select](../01_language/book/lgo_learning-go/12-02.select%20%EB%8A%94%20%EC%A4%80%EB%B9%84%EB%90%9C%20case%20%EB%A5%BC%20%EB%AC%B4%EC%9E%91%EC%9C%84%EB%A1%9C%20%EA%B3%A0%EB%A5%B4%EA%B3%A0%20%EA%B3%A0%EB%A3%A8%ED%8B%B4%EC%9D%80%20%EB%B0%98%EB%93%9C%EC%8B%9C%20%EB%81%9D%EB%82%98%EA%B2%8C%20%EB%A7%8C%EB%93%AD%EB%8B%88%EB%8B%A4.md) · [버퍼 채널](../01_language/book/lgo_learning-go/12-03.%EB%B2%84%ED%8D%BC%20%EC%B1%84%EB%84%90%EC%9D%80%20%EA%B0%9C%EC%88%98%EB%A5%BC%20%EC%95%8C%20%EB%95%8C%20%EC%93%B0%EA%B3%A0%20WaitGroup%20%EA%B3%BC%20Once%20%EA%B0%80%20%EA%B8%B0%EB%8B%A4%EB%A6%BC%EA%B3%BC%20%ED%95%9C%20%EB%B2%88%20%EC%8B%A4%ED%96%89%EC%9D%84%20%EB%A7%A1%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 12장 · Learn Concurrent Programming with Go 8장 |
| message passing · 채널 프로그래밍 | 필수 | | Learn Concurrent Programming with Go 7·9장 |
| 최신값만 전달 — 버퍼 1 채널 · `select` 의 `default` 로 옛 값 버리기(drop-oldest) | 추천 | [최신값만 전달하는 채널·drop-oldest](docs/go/concurrency/01-01.%EC%B5%9C%EC%8B%A0%EA%B0%92%EB%A7%8C%20%EC%A0%84%EB%8B%AC%ED%95%98%EB%8A%94%20%EC%B1%84%EB%84%90%C2%B7drop-oldest.md) | Learning Go 12장 |
| `time.Ticker` 루프 · 취소 가능한 sleep — `select` 에 `ctx.Done()` 과 타이머를 함께 | 추천 | [time](../01_language/book/lgo_learning-go/13-02.time%20%EC%9D%80%20Duration%20%EA%B3%BC%20Time%20%EB%91%90%20%ED%83%80%EC%9E%85%EC%9D%B4%EA%B3%A0%20%ED%98%95%EC%8B%9D%EC%9D%80%202006%EB%85%84%201%EC%9B%94%202%EC%9D%BC%20%EA%B8%B0%EC%A4%80%20%EC%8B%9C%EA%B0%81%EC%9C%BC%EB%A1%9C%20%EC%94%81%EB%8B%88%EB%8B%A4.md) | Cloud Native Go 4·7장 |
| happens-before · `go test -race` | 필수 | | [The Go Memory Model](https://go.dev/ref/mem) |
| 조건 변수 · 세마포어 | 추천 | | Learn Concurrent Programming with Go 5장 |
| pipeline · fan-in · fan-out · errgroup | 추천 | [파이프라인](../01_language/book/lgo_learning-go/12-04.%EC%B1%84%EB%84%90%EB%A1%9C%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8%EC%9D%84%20%EC%A7%9C%EA%B3%A0%20%EA%B3%B5%EC%9C%A0%20%ED%95%84%EB%93%9C%EB%8A%94%20%EB%AE%A4%ED%85%8D%EC%8A%A4%EB%A1%9C%20%EC%A7%80%ED%82%B5%EB%8B%88%EB%8B%A4.md) | Learn Concurrent Programming with Go 10장 |
| worker pool — goroutine 수에 상한 두기 · 풀 크기 · 대기열 상한 · 비차단 제출 · ants | 추천 | | Learn Concurrent Programming with Go 10장 |
| goroutine 안 panic 격리 — 다른 goroutine 의 panic 은 호출자의 `recover` 가 못 잡는다 · goroutine 마다 `recover` · 에러 취합 | 추천 | | |
| deadlock 회피 | 추천 | | Learn Concurrent Programming with Go 11장 |
| 채널 소유권 — 닫기는 한 곳에서만 | 필수 | | Learn Concurrent Programming with Go 7장 |
| `sync.Once` — 중복 close 막기 | 추천 | [Once](../01_language/book/lgo_learning-go/12-03.%EB%B2%84%ED%8D%BC%20%EC%B1%84%EB%84%90%EC%9D%80%20%EA%B0%9C%EC%88%98%EB%A5%BC%20%EC%95%8C%20%EB%95%8C%20%EC%93%B0%EA%B3%A0%20WaitGroup%20%EA%B3%BC%20Once%20%EA%B0%80%20%EA%B8%B0%EB%8B%A4%EB%A6%BC%EA%B3%BC%20%ED%95%9C%20%EB%B2%88%20%EC%8B%A4%ED%96%89%EC%9D%84%20%EB%A7%A1%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 12장 |
| `sync.Map` · `sync.Pool` — 언제 map 과 mutex 보다 나은가 | 선택 | | [sync](https://pkg.go.dev/sync) |
| atomic · spin lock · futex | 추천 | | Learn Concurrent Programming with Go 12장 |
| netpoller — 블로킹처럼 쓰는 I/O 가 epoll 위에서 도는 법 | 추천 | [OS 로드맵](../02_os/os-keywords.md) | |



## 5단계 · 테스트와 성능

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| table-driven test · test double | 필수 | [go test](../01_language/book/lgo_learning-go/15-01.go%20test%20%EB%8A%94%20%EA%B0%99%EC%9D%80%20%ED%8C%A8%ED%82%A4%EC%A7%80%EC%9D%98%20_test.go%20%EB%A5%BC%20%EB%8F%8C%EB%A6%AC%EA%B3%A0%20Cleanup%20%EA%B3%BC%20go-cmp%20%EA%B0%80%20%EC%A0%95%EB%A6%AC%EC%99%80%20%EB%B9%84%EA%B5%90%EB%A5%BC%20%EB%8F%95%EC%8A%B5%EB%8B%88%EB%8B%A4.md) · [테이블 테스트](../01_language/book/lgo_learning-go/15-02.%ED%85%8C%EC%9D%B4%EB%B8%94%20%ED%85%8C%EC%8A%A4%ED%8A%B8%EB%8A%94%20t.Run%20%EC%9C%BC%EB%A1%9C%20%ED%95%98%EC%9C%84%20%ED%85%8C%EC%8A%A4%ED%8A%B8%EB%A5%BC%20%EB%82%98%EB%88%84%EA%B3%A0%20%EC%BB%A4%EB%B2%84%EB%A6%AC%EC%A7%80%EB%A5%BC%20%EB%8B%A4%20%EC%B1%84%EC%9B%8C%EB%8F%84%20%EB%B2%84%EA%B7%B8%EB%8A%94%20%EB%82%A8%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 15장 |
| `httptest` · mock 과 stub · gomock · testify · go-cmp | 추천 | [스텁·httptest](../01_language/book/lgo_learning-go/15-04.%EC%9D%98%EC%A1%B4%EC%84%B1%EC%9D%80%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%20%EC%8A%A4%ED%85%81%EC%9C%BC%EB%A1%9C%20%EB%B0%94%EA%BE%B8%EA%B3%A0%20httptest%20%EC%99%80%20%EB%B9%8C%EB%93%9C%20%ED%83%9C%EA%B7%B8%EC%99%80%20-race%20%EB%A1%9C%20%EA%B2%BD%EA%B3%84%EC%99%80%20%EB%8F%99%EC%8B%9C%EC%84%B1%EC%9D%84%20%EC%8B%9C%ED%97%98%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 15장 |
| 시간 주입(clock 인터페이스) · client-go fake clientset · miniredis · franz-go `kfake` — 외부 의존의 대역 | 추천 | [스텁·httptest](../01_language/book/lgo_learning-go/15-04.%EC%9D%98%EC%A1%B4%EC%84%B1%EC%9D%80%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%20%EC%8A%A4%ED%85%81%EC%9C%BC%EB%A1%9C%20%EB%B0%94%EA%BE%B8%EA%B3%A0%20httptest%20%EC%99%80%20%EB%B9%8C%EB%93%9C%20%ED%83%9C%EA%B7%B8%EC%99%80%20-race%20%EB%A1%9C%20%EA%B2%BD%EA%B3%84%EC%99%80%20%EB%8F%99%EC%8B%9C%EC%84%B1%EC%9D%84%20%EC%8B%9C%ED%97%98%ED%95%A9%EB%8B%88%EB%8B%A4.md) | [client-go fake](https://pkg.go.dev/k8s.io/client-go/kubernetes/fake) · [miniredis](https://pkg.go.dev/github.com/alicebob/miniredis/v2) · [kfake](https://pkg.go.dev/github.com/twmb/franz-go/pkg/kfake) |
| coverage · golden file | 추천 | [커버리지](../01_language/book/lgo_learning-go/15-02.%ED%85%8C%EC%9D%B4%EB%B8%94%20%ED%85%8C%EC%8A%A4%ED%8A%B8%EB%8A%94%20t.Run%20%EC%9C%BC%EB%A1%9C%20%ED%95%98%EC%9C%84%20%ED%85%8C%EC%8A%A4%ED%8A%B8%EB%A5%BC%20%EB%82%98%EB%88%84%EA%B3%A0%20%EC%BB%A4%EB%B2%84%EB%A6%AC%EC%A7%80%EB%A5%BC%20%EB%8B%A4%20%EC%B1%84%EC%9B%8C%EB%8F%84%20%EB%B2%84%EA%B7%B8%EB%8A%94%20%EB%82%A8%EC%8A%B5%EB%8B%88%EB%8B%A4.md) | Learning Go 15장 |
| benchmark · fuzzing | 추천 | [퍼징·벤치마크](../01_language/book/lgo_learning-go/15-03.%ED%8D%BC%EC%A7%95%EC%9D%80%20%EC%8B%9C%EB%93%9C%EB%A5%BC%20%EB%B9%84%ED%8B%80%EC%96%B4%20%EB%86%93%EC%B9%9C%20%EC%9E%85%EB%A0%A5%EC%9D%84%20%EC%B0%BE%EA%B3%A0%20%EB%B2%A4%EC%B9%98%EB%A7%88%ED%81%AC%EB%8A%94%20b.Loop%20%EB%A1%9C%20%ED%95%9C%20%EB%B2%88%EC%9D%98%20%EB%B9%84%EC%9A%A9%EC%9D%84%20%EC%9E%BD%EB%8B%88%EB%8B%A4.md) | Learning Go 15장 · Pocket-Sized Projects 부록 D·F |
| pprof — CPU · heap · block · mutex profile | 필수 | | [Go Diagnostics](https://go.dev/doc/diagnostics) |
| goroutine profile 로 leak 찾기 — `runtime.NumGoroutine` · `/debug/pprof/goroutine` | 추천 | | [Go Diagnostics](https://go.dev/doc/diagnostics) |
| `runtime/trace` · 스케줄러 추적 | 추천 | | [Go Diagnostics](https://go.dev/doc/diagnostics) |
| escape analysis · 할당 줄이기 | 추천 | [스택과 힙](../01_language/book/lgo_learning-go/06-03.%EA%B0%92%EC%9D%84%20%EC%8A%A4%ED%83%9D%EC%97%90%20%EB%91%90%EB%A9%B4%20%EA%B0%80%EB%B9%84%EC%A7%80%EA%B0%80%20%EC%A4%84%EA%B3%A0%20GOGC%20%EC%99%80%20GOMEMLIMIT%20%EA%B0%80%20%ED%9E%99%EC%9D%84%20%EC%A1%B0%EC%A0%88%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 6장 |
| GC · `GOGC` · `GOMEMLIMIT` | 추천 | [GOGC·GOMEMLIMIT](../01_language/book/lgo_learning-go/06-03.%EA%B0%92%EC%9D%84%20%EC%8A%A4%ED%83%9D%EC%97%90%20%EB%91%90%EB%A9%B4%20%EA%B0%80%EB%B9%84%EC%A7%80%EA%B0%80%20%EC%A4%84%EA%B3%A0%20GOGC%20%EC%99%80%20GOMEMLIMIT%20%EA%B0%80%20%ED%9E%99%EC%9D%84%20%EC%A1%B0%EC%A0%88%ED%95%A9%EB%8B%88%EB%8B%A4.md) | Learning Go 6장 · [Go GC Guide](https://go.dev/doc/gc-guide) |
| 컨테이너 CPU 한도와 `GOMAXPROCS` — 1.25 이전은 논리 CPU 수 · 1.25 부터 cgroup 한도 반영 · automaxprocs | 추천 | [OS 로드맵](../02_os/os-keywords.md) | [Go 1.25 릴리스 노트](https://go.dev/doc/go1.25) |
| 디버거 — Delve (`dlv`) · goroutine 별 stack | 선택 | | [Delve](https://github.com/go-delve/delve/tree/master/Documentation) |
| 측정의 함정 — 워밍업 · noisy neighbor | 추천 | [OS 로드맵](../02_os/os-keywords.md) | |



## 6단계 · 서비스

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 네트워크 개요 · 주소 해석 · 라우팅 | 필수 | [네트워크 로드맵](../02_os/network-keywords.md) | Network Programming with Go 1·2장 |
| TCP 스트림 · 데이터 전송 · half-close | 필수 | [net](../01_language/docs/go/net/README.md) | Network Programming with Go 3·4장 |
| HTTP 클라이언트 · 타임아웃 · 재시도 경계 · resty | 필수 | [net/http](../01_language/book/lgo_learning-go/13-04.net-http%20%EB%8A%94%20%ED%83%80%EC%9E%84%EC%95%84%EC%9B%83%EC%9D%84%20%EC%A7%81%EC%A0%91%20%EC%A0%95%ED%95%98%EA%B3%A0%20%EB%AF%B8%EB%93%A4%EC%9B%A8%EC%96%B4%EB%8A%94%20Handler%20%EB%A5%BC%20%EA%B0%90%EC%8B%B8%EB%A9%B0%20slog%20%EB%A1%9C%20%EA%B5%AC%EC%A1%B0%ED%99%94%20%EB%A1%9C%EA%B7%B8%EB%A5%BC%20%EB%82%A8%EA%B9%81%EB%8B%88%EB%8B%A4.md) · [net/http 클라이언트](../01_language/docs/go/net-http/02-01.Client%C2%B7Transport.md) | Network Programming with Go 8장 |
| 재시도 구현 — 지수 백오프 · 지터 · 재시도 불가 오류 구분 · context 취소와 결합 · 최대 경과 시간 · backoff 라이브러리 | 추천 | [네트워크 로드맵](../02_os/network-keywords.md) | |
| HTTP 서비스 · 라우팅 · graceful shutdown · 종료 신호 `signal.Notify` · 컴포넌트별 종료 순서 | 필수 | [net/http](../01_language/book/lgo_learning-go/13-04.net-http%20%EB%8A%94%20%ED%83%80%EC%9E%84%EC%95%84%EC%9B%83%EC%9D%84%20%EC%A7%81%EC%A0%91%20%EC%A0%95%ED%95%98%EA%B3%A0%20%EB%AF%B8%EB%93%A4%EC%9B%A8%EC%96%B4%EB%8A%94%20Handler%20%EB%A5%BC%20%EA%B0%90%EC%8B%B8%EB%A9%B0%20slog%20%EB%A1%9C%20%EA%B5%AC%EC%A1%B0%ED%99%94%20%EB%A1%9C%EA%B7%B8%EB%A5%BC%20%EB%82%A8%EA%B9%81%EB%8B%88%EB%8B%A4.md) · [net/http 서버](../01_language/docs/go/net-http/03-01.Server%C2%B7ServeMux%C2%B7Handler.md) | Network Programming with Go 9장 |
| 종료 신호를 요청까지 전파 — `signal.NotifyContext` · `http.Server.BaseContext` · `RegisterOnShutdown` | 추천 | [Server 타임아웃·Shutdown](docs/go/net-http/03-02.Server%20%ED%83%80%EC%9E%84%EC%95%84%EC%9B%83%C2%B7Shutdown.md#3-%EC%A2%85%EB%A3%8C-%EC%8B%A0%ED%98%B8-%EC%A0%84%ED%8C%8C%EC%99%80-basecontext) | Cloud Native Go 9장 · [NotifyContext](https://pkg.go.dev/os/signal#NotifyContext) · [http.Server](https://pkg.go.dev/net/http#Server) |
| 요청 본문 크기 제한 — `http.MaxBytesReader` · `http.MaxBytesHandler` | 추천 | [MaxBytesReader·MaxBytesHandler](docs/go/net-http/03-03.MaxBytesReader%C2%B7MaxBytesHandler.md) | [MaxBytesReader](https://pkg.go.dev/net/http#MaxBytesReader) |
| HMAC 서명 쿠키 세션 — `crypto/hmac` | 선택 | [Cookie·SameSite·HMAC 서명](docs/go/net-http/03-05.Cookie%C2%B7SameSite%C2%B7HMAC%20%EC%84%9C%EB%AA%85.md) | [crypto/hmac](https://pkg.go.dev/crypto/hmac) |
| 표준 `net/http` 와 웹 프레임워크 — chi · Gin · Echo · Fiber | 선택 | | Cloud Native Go 5장 |
| DB 접근 — `database/sql` · 커넥션 풀 · pgx · sqlc · GORM · 트랜잭션 클로저 · upsert | 추천 | | Pocket-Sized Projects 부록 G · [database/sql](https://go.dev/doc/database/) |
| WebSocket — 양방향 실시간 연결 | 선택 | | [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455) |
| UDP · 신뢰성 보강 — 순서 번호 · ACK · 재전송 타이머 · 세션 만료 | 추천 | [UDPConn](../01_language/docs/go/net/04-02.UDPConn%C2%B7ListenPacket.md) | Network Programming with Go 5·6장 |
| TLS 로 통신 지키기 | 추천 | | Network Programming with Go 11장 |
| 직렬화 · `log/slog` · 지표 · Counter · Gauge · Histogram · `/metrics` 노출 | 추천 | [JSON](../01_language/book/lgo_learning-go/13-03.encoding-json%20%EC%9D%80%20%EA%B5%AC%EC%A1%B0%EC%B2%B4%20%ED%83%9C%EA%B7%B8%EB%A1%9C%20%EC%9D%B4%EB%A6%84%EC%9D%84%20%EC%A0%95%ED%95%98%EA%B3%A0%20Decoder%20%EC%99%80%20Encoder%20%EB%A1%9C%20%EC%8A%A4%ED%8A%B8%EB%A6%BC%EC%9D%84%20%EB%8B%A4%EB%A3%B9%EB%8B%88%EB%8B%A4.md) · [slog](../01_language/book/lgo_learning-go/13-04.net-http%20%EB%8A%94%20%ED%83%80%EC%9E%84%EC%95%84%EC%9B%83%EC%9D%84%20%EC%A7%81%EC%A0%91%20%EC%A0%95%ED%95%98%EA%B3%A0%20%EB%AF%B8%EB%93%A4%EC%9B%A8%EC%96%B4%EB%8A%94%20Handler%20%EB%A5%BC%20%EA%B0%90%EC%8B%B8%EB%A9%B0%20slog%20%EB%A1%9C%20%EA%B5%AC%EC%A1%B0%ED%99%94%20%EB%A1%9C%EA%B7%B8%EB%A5%BC%20%EB%82%A8%EA%B9%81%EB%8B%88%EB%8B%A4.md) | Network Programming with Go 12·13장 |
| 구조화 로깅 라이브러리 — zap · zerolog 와 slog 의 갈림 | 선택 | | [slog](https://pkg.go.dev/log/slog) |
| 로그 파일 회전 — 크기 · 보관 개수 · 보관 기간 · 압축 · 파일과 stdout 동시 기록 · lumberjack | 선택 | | |
| 관측 SDK 구성 — TracerProvider · MeterProvider · OTLP exporter 의 gRPC 와 HTTP 갈림 · propagator 설정 · 클라이언트 라이브러리 계측 훅 · OpenTelemetry Go | 선택 | [관측 가능성 로드맵](../06_observability/observability-keywords.md) | |
| 바이트 파싱 — `[]byte` · `encoding/binary` · 엔디언 · 경계 검사 · `io.ReadFull` 부분 읽기 | 추천 | | |
| 와이어 프로토콜 설계 — framing · 메시지 타입 · 핸드셰이크 · 버전 협상 · 상태 머신 | 추천 | | |
| framing 의 갈림 — 구분자 대 길이 접두 · 체크섬 · 잘못된 메시지 거절 | 추천 | | |
| 애플리케이션 heartbeat — 클라이언트가 정한 주기로 보내는 타이머 | 추천 | | |
| 명세 없는 프로토콜 복원 — 참조 구현에 요청을 보내 보며 기록하기 | 선택 | | |
| SSE — 서버가 미는 스트리밍 HTTP · `text/event-stream` · `http.Flusher` · ping(keepalive) · `r.Context().Done()` · WriteTimeout 을 두지 않는 이유 | 추천 | [SSE·Flusher·ResponseController](docs/go/net-http/03-04.SSE%C2%B7Flusher%C2%B7ResponseController.md) | High Performance Browser Networking 16장 · [http.Flusher](https://pkg.go.dev/net/http#Flusher) |
| 폴링과 이벤트 구동의 갈림 | 추천 | | |
| Kafka 클라이언트 — 폴링 루프 · 처리 성공 뒤 오프셋 마킹 · 소비 종료 · franz-go | 선택 | [poll 루프와 종료](../04_messaging/04_BrokerArchitecture/01-06.Consumer%20poll%20%EB%A3%A8%ED%94%84%EC%99%80%20%EC%A2%85%EB%A3%8C.md) · [오프셋 커밋](../04_messaging/04_BrokerArchitecture/01-05.%EC%98%A4%ED%94%84%EC%85%8B%20%EC%BB%A4%EB%B0%8B%20API.md) | |
| franz-go `kgo` 로 소비 · `kadm` 으로 consumer lag 조회 | 선택 | [kgo·kadm](../04_messaging/docs/franz-go/kgo%C2%B7kadm.md) | Kafka for Architects 4장 · [kadm](https://pkg.go.dev/github.com/twmb/franz-go/pkg/kadm) |
| 프로세스 안 주기 실행 — cron 표현식 · 초 단위 필드 · 시간대 고정 · 작업 panic 복구 · 같은 ID 재등록 · robfig/cron | 선택 | | |
| 복원력 · 느슨한 결합 · 확장성 | 추천 | | Cloud Native Go 7~9장 |
| 관리성 · 관측성 · 보안 · 분산 상태 | 추천 | | Cloud Native Go 10~13장 |
| 의존성 주입 — 생성자 주입과 컨테이너의 갈림 · 수명 주기 훅 · 시작과 종료 순서 · fx | 선택 | | |
| Unix domain socket | 선택 | | Network Programming with Go 7장 |
| go:embed — 정적 자원을 바이너리에 품기 | 추천 | [embed](../01_language/book/lgo_learning-go/11-03.embed%20%EC%A7%80%EC%8B%9C%EC%96%B4%EB%8A%94%20%ED%8C%8C%EC%9D%BC%EC%9D%84%20%EB%B0%94%EC%9D%B4%EB%84%88%EB%A6%AC%EC%97%90%20%EB%84%A3%EA%B3%A0%20go%20generate%20%EB%8A%94%20%EC%BD%94%EB%93%9C%EB%A5%BC%20%EB%A7%8C%EB%93%A4%EC%96%B4%20%EB%83%85%EB%8B%88%EB%8B%A4.md) | Cloud Native Go 10장 |
| distroless · 멀티스테이지 이미지 · 모듈·빌드 캐시 마운트 · `GOWORK=off` | 추천 | | |
| Dockerfile `$BUILDPLATFORM` · `TARGETARCH` — 빌더는 네이티브로 두고 Go 만 크로스 컴파일 | 추천 | [docker buildx 참조 시트](../07_devops/docs/cmd/image/buildx.md) | [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/) |
| syscall/js — Wasm 이라는 경계 | 선택 | | |
| gRPC 서비스 만들기 | 선택 | | Pocket-Sized Projects 10·11장 |
| CLI 만들기 — `flag` · cobra · urfave/cli · 설정 우선순위 · viper · 환경 변수 접두사 · `.env` | 추천 | | Pocket-Sized Projects 6장 · [cobra](https://cobra.dev/) |
| 외부 프로세스 실행 — `os/exec` · context 로 취소 · 작업 디렉터리와 환경 변수 지정 | 추천 | | |
| 프로세스 간 파일 잠금 — flock · 같은 프로그램의 중복 실행 막기 · gofrs/flock | 선택 | | |



## 7단계 · 터미널과 세션

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| SSH 3계층 — 전송 · 사용자 인증 · 연결 | 필수 | | |
| `pty-req` 와 `window-change` | 필수 | | |
| 세션 채널과 애플리케이션의 경계 | 필수 | | |
| ANSI CSI 로 화면 직접 그리기 | 추천 | | |
| 터미널 에뮬레이터 — 받은 바이트를 해석해 셀 격자로 그리는 쪽 · 브라우저 안 터미널 | 선택 | | [XTerm Control Sequences](https://invisible-island.net/xterm/ctlseqs/ctlseqs.html) · [xterm.js](https://github.com/xtermjs/xterm.js) |
| TUI 프레임워크 — Bubble Tea 의 Elm 아키텍처 | 선택 | | [Bubble Tea](https://github.com/charmbracelet/bubbletea) |
| rune 과 grapheme 과 터미널 셀 폭 | 필수 | | |
| 논블로킹 알림과 신호 병합 | 필수 | | Learn Concurrent Programming with Go 7장 |
| 인증과 인가는 다른 문제다 | 필수 | | Cloud Native Go 12장 |
| 슬라이딩 윈도우 속도 제한 | 추천 | | |
| 세션 정리와 자원 상한 | 추천 | | |



## 넣지 않은 것

> 다른 문서가 정본이거나 이 로드맵의 축과 다른 것들입니다.

| 대상 | 이유 |
|---|---|
| TCP · TLS · HTTP 의 프로토콜 동작 | [네트워크 로드맵](../02_os/network-keywords.md) 1단계가 맡습니다. 여기는 Go 로 다루는 법입니다 |
| epoll · 스케줄러 · 프로파일 방법론 | [OS 로드맵](../02_os/os-keywords.md) 2·4단계가 맡습니다 |
| Cloud Native Go 1~3장 | 클라우드 네이티브 개론과 Go 소개입니다. 순서에 넣을 축이 아닙니다 |
| P2P · 익명 오버레이 구현 | [네트워크 로드맵](../02_os/network-keywords.md) 8·9단계가 개념을 맡습니다 |
| lexer · parser · AST 로 DSL 만들기 | 컴파일러 축입니다. 코드 생성은 3단계 `go generate` 까지만 봅니다 |
| plugin 동적 로딩 · `goto` | 쓸 자리가 드뭅니다. `plugin` 은 플랫폼 제약이 커서 별도 프로세스와 RPC 로 대신합니다 |
| Beego · Centrifugo · Melody 같은 개별 프레임워크 | 제품 사용법입니다. 6단계는 `net/http` 와 프레임워크의 갈림까지 봅니다 |
