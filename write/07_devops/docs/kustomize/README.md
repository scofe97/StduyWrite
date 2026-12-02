---
title: 07_devops/docs/kustomize — Kustomize 로 쿠버네티스 매니페스트 관리
tags: [moc, iac, kustomize, official-docs]
status: final
related:
  - ../../README.md
  - ../helm/README.md
updated: 2026-12-02
---

# 07_devops/docs/kustomize — Kustomize 로 쿠버네티스 매니페스트 관리

---

> 인프라와 배포 설정을 코드로 적어 Git 에 두는 방식(IaC, Infrastructure as Code) 가운데 Kustomize 를 모으는 자리입니다. Kustomize 는 쿠버네티스 매니페스트를 코드로 다루는 도구입니다.

## 환경 차이를 다루는 방법

> 환경마다 이미지 태그·복제 수·도메인이 달라집니다. Kustomize 는 이 차이를 템플릿 없이 다룹니다.

| 도구 | 환경 차이를 다루는 방법 | 결과물 |
|------|------------------------|--------|
| Kustomize | 공통 base 를 두고 환경별 overlay 에서 patch 로 덮는다 | 템플릿 없는 평범한 YAML |

템플릿의 빈칸을 값으로 채우는 방법은 [Helm](../helm/README.md) 에 있습니다.



## 문서 목록

> 한 편입니다.

| 문서 | 1차 자료 | 한 줄 소개 |
|------|----------|-----------|
| [Kustomize](Kustomize.md) | <https://kubectl.docs.kubernetes.io/references/kustomize/> | Helm 없이 환경별 차이를 patch 로 선언적으로 관리하는 길을 봅니다. |

본문 끝의 `면접 질문` 과 `정답` 절로 스스로 점검합니다.
