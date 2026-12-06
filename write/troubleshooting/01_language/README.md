---
title: troubleshooting/01_language — 사례 3편
tags: [moc, troubleshooting, language]
status: draft
related:
  - ../README.md
  - ../_drill/sources.md
updated: 2026-12-07
---

# troubleshooting/01_language

---

> JVM 과 언어 런타임 안에서 생기는 일입니다. GC 정지와 가상 스레드 pinning 처럼 런타임이 스스로 만드는 멈춤이 여기 속합니다. 힙은 평평한데 RSS 만 오르는 `malloc` arena 처럼 JVM 이 세지 않는 네이티브 메모리도 JVM 프로세스 안의 일이라 여기 둡니다. 원인이 커널·호스트·네트워크에 있으면 [`02_os`](../02_os/README.md) 로 갑니다.

파일명이 증상입니다. 날짜순으로 쌓이니 훑으면 됩니다. 옛 계층 문자는 [`_drill/log.md`](../_drill/log.md) 의 과거 회차가 쓰던 이름이고, 대응표는 [troubleshooting 지도](../README.md) 의 계층 절에 있습니다.

## 사례

| 날짜 | 사례 | 옛 계층 |
|------|------|---------|
| 2026-09-08 | [수거량에 비해 지나치게 긴 멈춤](./2026-09-08_%EC%88%98%EA%B1%B0%EB%9F%89%EC%97%90%20%EB%B9%84%ED%95%B4%20%EC%A7%80%EB%82%98%EC%B9%98%EA%B2%8C%20%EA%B8%B4%20%EB%A9%88%EC%B6%A4.md) | E |
| 2026-09-10 | [CPU 는 노는데 응답이 끊긴 서비스](./2026-09-10_CPU%20%EB%8A%94%20%EB%85%B8%EB%8A%94%EB%8D%B0%20%EC%9D%91%EB%8B%B5%EC%9D%B4%20%EB%81%8A%EA%B8%B4%20%EC%84%9C%EB%B9%84%EC%8A%A4.md) | E |
| 2026-09-14 | [힙은 평평한데 몇 시간마다 죽는 컨테이너](./2026-09-14_%ED%9E%99%EC%9D%80%20%ED%8F%89%ED%8F%89%ED%95%9C%EB%8D%B0%20%EB%AA%87%20%EC%8B%9C%EA%B0%84%EB%A7%88%EB%8B%A4%20%EC%A3%BD%EB%8A%94%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88.md) | E |

## 관련 문서

- [troubleshooting 지도](../README.md) — 계층 표와 여는 절차
- [출제 소스](../_drill/sources.md) — 이 폴더의 근거 노트
