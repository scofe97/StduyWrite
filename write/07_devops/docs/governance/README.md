---
title: 07_devops/docs/governance — 운영 거버넌스
tags: [moc, devops, governance, audit, change-management]
status: draft
related:
  - ../../README.md
  - ../../devops-keywords.md
  - ../gitops/README.md
  - ../../../06_observability/docs/incident-management/README.md
  - ../../../08_cloud/docs/public-cloud/README.md
  - ../../../02_os/docs/identity-access/README.md
updated: 2026-12-15
---

# 07_devops/docs/governance — 운영 거버넌스

---

> 변경을 승인하고 증적(통제를 실제로 지켰음을 보이는 기록)을 남기는 일을 배울 자리입니다. 본문 문서는 아직 없고, 지금은 쓸 주제만 정해 두었습니다.

## 범위와 경계

> 이 폴더는 보안 인증 통제와 감사 증적, 그리고 변경·패치와 권한의 주기 점검을 맡습니다. 인접 주제는 아래 표의 자리에 둡니다.

클라우드 권한과 감사 로그에 관해서는 무엇을 검토하고 어떤 증적을 남길지까지 다룹니다.

| 맡지 않는 것 | 맡는 자리 |
|---|---|
| 장애의 탐지·대응·복구·회고 | [06_observability 의 `docs/incident-management/`](../../../06_observability/docs/incident-management/README.md) 가 맡습니다. 변경 관리는 이 폴더에 둡니다 |
| 롤백 수단과 자동 판정 설정 | [`docs/gitops/`](../gitops/README.md) 가 정본이라 다시 쓰지 않습니다 |
| 장애 주입 도구(Istio·Chaos Mesh) | [`08_cloud/docs/`](../../../08_cloud/docs/README.md) 가 맡습니다 |
| 클라우드 공급자의 권한·감사 로그 설정 | [08_cloud 의 `docs/public-cloud/`](../../../08_cloud/docs/public-cloud/README.md) 에 둡니다 |
| 계정 생성·회수(SSO·SCIM) | [02_os/docs/identity-access/](../../../02_os/docs/identity-access/README.md) 가 맡습니다 |



## 쓸 문서

> 다섯 편 모두 아직 파일이 없습니다. 근거 열은 각 주제가 나온 채용공고 조사의 갈래입니다.

| 파일명(아직 없음) | 다루는 질문 | 근거가 된 채용공고 갈래 |
|---|---|---|
| `ISMS·ISMS-P·ISO 27001 통제와 인프라 증적.md` | 각 인증의 통제 항목마다 인프라에서 어떤 기록을 증적으로 내는가 | 서비스 인프라 운영, AWS 인프라·보안 |
| `감사 증적.md` | 접근 기록·변경 이력·백업 복구 검증 기록을 평소에 어떻게 쌓고, 제출할 때 어떻게 뽑는가 | 서비스 인프라 운영, AWS 인프라·보안 |
| `변경 관리.md` | 변경 요청에서 영향 분석·승인·롤백 계획·사후 확인까지를 어떻게 한 흐름으로 묶는가 | AWS 인프라·보안 |
| `패치·취약점 위험도.md` | 어떤 취약점을 언제 패치하고, 미루는 예외는 어떻게 승인하고 만료시키는가 | AWS 인프라·보안, 퍼블릭 클라우드 |
| `접근 권한 정기 검토.md` | 이미 준 권한을 어떤 주기로 다시 승인하고, 쓰지 않는 권한은 어떻게 회수하는가 | 보안 거버넌스 묶음으로 함께 분류. 「정기 검토」를 직접 적은 공고 항목은 확인하지 못했습니다 |



## 읽는 순서

> 다섯 편은 골라 읽는 단독 편입니다.

읽는 순서를 정하지 않으며 파일명에 번호를 붙이지 않습니다.



## 관련 문서

> 상위 지도와 키워드 표입니다.

- [07_devops MOC](../../README.md) — 이 폴더의 계획과 첫 편 후보
- [devops-keywords.md](../../devops-keywords.md) — 「10단계 · 운영 거버넌스」의 다섯 개념과 먼저 읽을 수 있는 기존 노트
