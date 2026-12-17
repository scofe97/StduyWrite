---
title: npg-lab — 프로젝트 인덱스
tags: [moc, study-index, lab, networking, go, http, reverse-proxy]
status: draft
source:
  - ~/study/runners-lab/net/npg  # 책 Network Programming with Go 를 따라 만드는 실습 저장소, 8장부터 리버스 프록시 npgproxy
  - https://github.com/scofe97/StudyLab/tree/0873c0f/net/npg  # 옛 npg-lab main 0dbf86f·태그 v0.8.0 와 같은 커밋
  - docs/adr/0011-reverse-proxy-product.md@73fbcee  # 8장부터 리버스 프록시를 만드는 결정
  - docs/adr/0012-upstream-deadlines-and-pool.md@0dbf86f  # 업스트림 기한·연결 풀 결정
  - docs/adr/0013-upstream-retry-and-idempotency.md@0dbf86f  # 재시도·멱등성 결정
related:
  - ../../book/npg_network-programming-with-go/README.md
  - ../../docs/proxy/README.md
  - ../../../01_language/docs/go/net-http/README.md
  - ./01-01.기본값 리버스 프록시가 겪는 장애 - 느린 검색·포트 고갈·POST 502·회복 지연·중복 등록.md
updated: 2026-12-17
---

# npg-lab — 프로젝트 인덱스

---

> Network Programming with Go 실습을 바탕으로 리버스 프록시 npgproxy 를 구현하고 장애 리허설과 실측·ADR 을 정리하는 프로젝트 인덱스입니다. 실제 소스코드는 실습 저장소에 두고 언어 중립 이론과 Go 표준 라이브러리 동작은 정본 문서로 위임합니다.

## 이 폴더는 무엇인가

> 책 예제 코드를 따라 치는 실습과 분리하여 장애 리허설, 실측 수치, 설계 결정(ADR)을 정리하는 공간입니다. 언어 중립 프록시 이론은 `docs/proxy` 로, Go `net/http` 내부 동작은 `docs/go/net-http` 로 위임합니다.

실습 소스코드는 `~/study/runners-lab/net/npg`(GitHub 모노레포 `scofe97/StudyLab`)에 보관되어 있습니다. 설계 결정(ADR)도 실습 저장소의 `docs/adr/` 에 둡니다. 프로젝트는 전달 계층(`internal/proxy/`), 프록시 실행 진입점(`cmd/npgproxy`), 관측 화면(`cmd/npgwatch`), 장애 훈련용 가짜 백엔드(`cmd/fakeinv`), 부하 도구(`cmd/npgload`)로 구성됩니다.

`01-02`~`02-01` 에서는 랩의 장애 리허설·실측·ADR 과 Go·Caddy 특화 구현만 남깁니다. 언어 중립 이론과 표준 라이브러리 동작은 아래 정본으로 연결합니다.

- [docs/proxy](../../docs/proxy/README.md): [01-01 헤더 신뢰](../../docs/proxy/01-01.proxy_set_header·option%20forwardfor.md) · [01-02 기한·분류](../../docs/proxy/01-02.proxy_read_timeout·client_max_body_size·timeout%20server.md) · [01-03 건강·드레인](../../docs/proxy/01-03.Health%20Checks·max_fails.md) · [01-04 인증서](../../docs/proxy/01-04.SSL%20certificate%20chains·crt.md) · [01-07 keepalive](../../docs/proxy/01-07.upstream%20keepalive·http-reuse·idle%20timeout.md)
- [docs/go/net-http](../../../01_language/docs/go/net-http/README.md): [02-01 Client·Transport](../../../01_language/docs/go/net-http/02-01.Client·Transport.md) · [03-02 Server 타임아웃·Shutdown](../../../01_language/docs/go/net-http/03-02.Server%20타임아웃·Shutdown.md)
- [Network Programming with Go 책 인덱스](../../book/npg_network-programming-with-go/README.md): 책 정독 노트와 기초 규약



## 왜 리버스 프록시인가

> 책 8장의 HTTP 클라이언트를 백엔드로 요청을 중계하는 업스트림 계층으로 확장하여 실무 웹서버 구조로 구현합니다. 연결 풀 관리와 타임아웃, 실패 분류를 직접 다루며 Envoy나 Nginx의 업스트림 처리 원리를 체득합니다.

ADR 0011에 따라 8장부터 단순 클라이언트 작성을 넘어 실제 Envoy나 Nginx 같은 웹서버처럼 동작하는 리버스 프록시를 제작합니다. 책 8장에서 다루는 HTTP 클라이언트는 프록시에서 백엔드로 향하는 연결 풀을 관리하고 기한을 제어하는 업스트림 층의 핵심 동작과 일치합니다.

Envoy의 클러스터나 Nginx의 업스트림처럼 백엔드 전달 계층을 직접 구성해 봅니다. 8장은 프록시의 업스트림 전달 층을 구현하고 9장에서는 다운스트림 수신 층을 다루며 10장에서는 Caddy와 비교합니다. 기본값 리버스 프록시가 겪는 장애 분석과 세부 시나리오는 [01-01 학습 문서](./01-01.기본값%20리버스%20프록시가%20겪는%20장애%20-%20느린%20검색·포트%20고갈·POST%20502·회복%20지연·중복%20등록.md)에서 다룹니다.



## 장과 문서

> 각 장이 다루는 핵심 질문과 학습 문서 목록 및 진행 상태를 안내합니다. 신규 문서가 작성될 때마다 이 인덱스 표에 행을 추가합니다.

| 장 | 학습 질문 | 문서 | 상태 |
|---|---|---|---|
| 8 업스트림 층 | 기본값 그대로 낸 프록시에 실제 운영 장애가 나면 어떤 신호로 원인을 좁히고 무엇을 고치는가 | [01-01](./01-01.기본값%20리버스%20프록시가%20겪는%20장애%20-%20느린%20검색·포트%20고갈·POST%20502·회복%20지연·중복%20등록.md) · [01-02](./01-02.리버스%20프록시%20업스트림%20층%20—%20연결%20풀·기한·대기열·재시도와%20실패%20분류.md) | draft (I1·I2·I3 진단·고침, v0.8.0) |
| 9 다운스트림 층 | 느린 손님·응답 쓰기 지연·배포 중 끊김에 맞닥뜨렸을 때 손님 쪽 연결과 프로세스 종료를 어떻게 보호하는가 | [01-03](./01-03.리버스%20프록시%20다운스트림%20층%20—%20틈%20시계·최소%20속도·드레인.md) | draft (J1·J2·J4 리허설·고침, ADR 0014) |
| 10 앞단 층·운영 | 프록시 앞에 Caddy 를 두면 규칙 고르기·손님 주소 신뢰·건강 검사는 어떻게 정하고, 설정·인증서·모듈은 끊지 않고 어떻게 바꾸는가 | [01-04](./01-04.리버스%20프록시%20앞단%20층%20—%20규칙%20고르기·전달%20헤더%20신뢰·건강%20검사.md) · [02-01](./02-01.프록시%20운영%20—%20무중단%20설정%20교체·인증서%20사슬·모듈%20등록부.md) | draft (E1~E6·C1 리허설, ADR 0015~0019, v0.10.0) |



## 책 노트와 읽는 순서

> 프록시 실습 문서를 읽기 전에 필요한 HTTP 규약과 Go 클라이언트 기본기는 책 정독 노트를 먼저 확인합니다. 선행 지식을 갖춘 상태에서 프록시 구현 문서를 읽으면 세부 설계 의도를 명확하게 이해할 수 있습니다.

8장 실습 문서를 읽기 전에는 책 8장의 기본기를 다룬 [08-01 HTTP 기초](../../book/npg_network-programming-with-go/08-01.HTTP%20%EB%8A%94%20URL%20%EB%A1%9C%20%EC%9E%90%EC%9B%90%EC%9D%84%20%EA%B0%80%EB%A6%AC%ED%82%A4%EA%B3%A0%20%EB%A9%94%EC%84%9C%EB%93%9C%EB%A1%9C%20%EC%9A%94%EC%B2%AD%ED%95%98%EB%A9%B0%20%EC%83%81%ED%83%9C%20%EC%BD%94%EB%93%9C%EB%A1%9C%20%EB%8B%B5%ED%95%9C%EB%8B%A4.md)과 [08-02 Go HTTP 클라이언트](../../book/npg_network-programming-with-go/08-02.Go%20HTTP%20%ED%81%B4%EB%9D%BC%EC%9D%B4%EC%96%B8%ED%8A%B8%EB%8A%94%20%EC%9D%91%EB%8B%B5%20%EB%B3%B8%EB%AC%B8%EC%9D%84%20%EB%8B%AB%EC%95%84%EC%95%BC%20%EC%97%B0%EA%B2%B0%EC%9D%84%20%EC%9E%AC%EC%82%AC%EC%9A%A9%ED%95%98%EA%B3%A0%20context%20%EB%A1%9C%20%EC%9A%94%EC%B2%AD%EC%9D%84%20%EB%81%8A%EB%8A%94%EB%8B%A4.md)를 먼저 읽기를 권장합니다. 전체 책 정독 목록은 [Network Programming with Go 책 인덱스](../../book/npg_network-programming-with-go/README.md)에서 확인할 수 있습니다. 프록시 공통 메커니즘은 [docs/proxy](../../docs/proxy/README.md)에서, Go `net/http` 표준 동작은 [docs/go/net-http](../../../01_language/docs/go/net-http/README.md)에서 함께 봅니다.
