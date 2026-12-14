---
title: "02_os/docs/network — 네트워크"
tags: [moc, network, tls]
status: draft
source:
  - https://www.rfc-editor.org/rfc/rfc9846
related:
  - ../../README.md
  - ../../network-keywords.md
  - ../proxy/README.md
updated: 2026-12-14
review:
  status: pending
---

# 네트워크
---

> 책 한 권에 묶이지 않는 네트워크 주제를 번호 묶음으로 모읍니다. 프로토콜의 동작, 설정이 바꾸는 것, 운영에서 확인하는 방법을 다룹니다.

## 번호별 주제

- `01` TLS: 1.2 와 1.3 비교, 1.3 을 끌 때의 영향, 최소 버전 1.2, 적용 사례. [01-01 부터 읽습니다](./01-01.TLS%201.2%C2%B71.3%20%EB%B9%84%EA%B5%90.md).
- `02` 사내 DNS 와 Split DNS: bind9 권한 서버 구성, macOS·Linux Split DNS, CoreDNS 스텁 도메인 연동과 확인 명령. [02-01 부터 읽습니다](./02-01.bind9%C2%B7Split%20DNS.md).



## 1차 자료

> RFC 와 구현체의 공식 문서를 기준으로 삼습니다.

- [RFC 9846 — TLS 1.3](https://www.rfc-editor.org/rfc/rfc9846)
- [RFC 9325 — TLS 사용 권고](https://www.rfc-editor.org/rfc/rfc9325)
- [nginx ngx_http_ssl_module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html)



## 관련 문서

- [02_os 카테고리](../../README.md)
- [네트워크 개발 키워드](../../network-keywords.md)
- [프록시 문서](../proxy/README.md)
