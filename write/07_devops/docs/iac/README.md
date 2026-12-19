---
title: 07_devops/docs/iac — 인프라 코드화·구성 자동화
tags: [moc, devops, iac, terraform, atlantis, ansible, crossplane, kro]
status: draft
related:
  - ../README.md
  - ../../devops-keywords.md
updated: 2026-12-19
---

# 인프라 코드화·구성 자동화

---

> 선언형 프로비저닝(Terraform·PR GitOps), 서버 구성 자동화(Ansible), 쿠버네티스 제어 평면 기반 플랫폼 API(Crossplane)를 다룹니다.

## 번호별 주제

> 앞 번호는 도구·접근법 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다. 불변 인프라와 IaC 기초는 [인프라를 코드로 관리하는 방법](../../book/fdsd_fundamentals-devops/02-01.How%20to%20Manage%20Your%20Infrastructure%20as%20Code.md)이 정본입니다.

- 01 Terraform·PR GitOps
  - [01-01 Terraform State·Module·비밀 관리](01-01.Terraform%20State·Module·비밀%20관리.md) — Remote State 잠금·분할, 모듈 합성, 평문 비밀 차단
  - [01-02 Atlantis·IaC PR GitOps와 드리프트 제어](01-02.Atlantis·IaC%20PR%20GitOps와%20드리프트%20제어.md) — PR 단위 `plan`·Lock·정책 게이트와 드리프트 탐지
- 02 Ansible 구성 자동화
  - [02-01 Ansible 아키텍처·Inventory·멱등성](02-01.Ansible%20아키텍처·Inventory·멱등성.md) — Agentless 푸시 실행, 22단계 변수 우선순위, 멱등성 방어
  - [02-02 Ansible Role·Vault·대규모 운영 패턴](02-02.Ansible%20Role·Vault·대규모%20운영%20패턴.md) — Role·Handlers·Vault 기밀 통제와 `serial` 롤링 배포
- 03 Crossplane 플랫폼 API
  - [03-01 Crossplane 아키텍처·Composition·Terraform 비교](03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md) — Provider·XRD·v2 전환, Terraform·kro 경계
