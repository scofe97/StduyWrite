---
title: 08_cloud/docs/openshift — OpenShift 공식 문서 정독
tags: [moc, openshift, official-docs]
status: draft
related:
  - ../README.md
  - ../kubernetes/README.md
  - ../../README.md
updated: 2026-12-03
---

# OpenShift 공식 문서 정독

---

> Red Hat OpenShift Container Platform 공식 문서(`docs.redhat.com`)와 OpenShift 컨트롤러 소스를 1차 자료로 삼아, 표준 쿠버네티스 위에 얹히는 OpenShift 고유 동작을 정리하는 자리입니다. 쿠버네티스 공통 원리는 [kubernetes/](../kubernetes/README.md)에 두고 여기서는 OpenShift 에서 갈라지는 지점만 짚습니다.

## 문서 목록

| 제목 | 한 줄 소개 |
|---|---|
| [01-01. OpenShift TLS 인증서 전파](01-01.Ingress%C2%B7Route%20TLS%20%EC%9D%B8%EC%A6%9D%EC%84%9C%20%EC%A0%84%ED%8C%8C.md) | `Ingress` TLS Secret 이 `route-controller-manager` 와 파생 `Route` 인라인 복사를 거쳐 HAProxy 로 전파되는 경로, `defaultCertificate`·`proxy/cluster` `trustedCA` 경계, 재조정 시 `Route` 수동 어노테이션 덮어쓰기를 다룹니다. |



## 관련 문서

- [08_cloud/docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [kubernetes 공식 문서 정독](../kubernetes/README.md) — 표준 쿠버네티스 공통 정본
- [계층 2 — 진입 리버스 프록시](../../../02_os/docs/proxy/02-02.ingress-reverse-proxy.md) — OpenShift Router(`ingress-operator`·`Route`) 기본 구조
