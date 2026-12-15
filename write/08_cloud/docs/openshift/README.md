---
title: 08_cloud/docs/openshift — OpenShift 공식 문서 정독
tags: [moc, openshift, official-docs]
status: draft
related:
  - ../README.md
  - ../kubernetes/README.md
  - ../../README.md
updated: 2026-12-14
---

# OpenShift 공식 문서 정독

---

> Red Hat OpenShift Container Platform 공식 문서(`docs.redhat.com`)와 OpenShift 컨트롤러 소스를 1차 자료로 삼아, 표준 쿠버네티스 위에 얹히는 OpenShift 고유 동작을 정리하는 자리입니다. 쿠버네티스 공통 원리는 [kubernetes/](../kubernetes/README.md)에 두고 여기서는 OpenShift 에서 갈라지는 지점만 짚습니다.

## 문서 목록

| 제목 | 한 줄 소개 |
|---|---|
| [01-01. OpenShift TLS 인증서 전파](01-01.Ingress%C2%B7Route%20TLS%20%EC%9D%B8%EC%A6%9D%EC%84%9C%20%EC%A0%84%ED%8C%8C.md) | `Ingress` TLS Secret 이 `route-controller-manager` 와 파생 `Route` 인라인 복사를 거쳐 HAProxy 로 전파되는 경로, `defaultCertificate`·`proxy/cluster` `trustedCA`, Route TLS 3종(`edge`·`passthrough`·`reencrypt`)과 HTTPS 전환 경계를 다룹니다. |
| [02-01. OpenShift SCC와 PSA](02-01.SCC%C2%B7%EC%9E%84%EC%9D%98%20UID%C2%B7PSA%20%EC%97%B0%EB%8F%99.md) | 기본 `restricted-v2` SCC 의 임의 UID·`fsGroup`·SELinux MCS·볼륨 제약, 내장 SCC 4종 비교, `podSecurityLabelSync` 와 PSA 레이블 연동, SA 단위 최소 바인딩과 적용·진단 절차를 다룹니다. |
| [03-01. OpenShift 레지스트리 설정](03-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%C2%B7insecureRegistries%C2%B7additionalTrustedCA.md) | `image.config.openshift.io/cluster` 의 `insecureRegistries`·`additionalTrustedCA` 선언이 MCO 를 거쳐 RHCOS 노드 CRI-O(`registries.conf`·`certs.d`)에 반영되는 구조와 `merge` 패치 주의점을 다룹니다. |



## 관련 문서

- [08_cloud/docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [kubernetes 공식 문서 정독](../kubernetes/README.md) — 표준 쿠버네티스 공통 정본
- [계층 2 — 진입 리버스 프록시](../../../02_os/docs/proxy/02-02.ingress-reverse-proxy.md) — OpenShift Router(`ingress-operator`·`Route`) 기본 구조
