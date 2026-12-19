---
title: 07_devops/docs/governance — 운영 거버넌스
tags: [moc, devops, governance, audit, change-management]
status: draft
related:
  - ../../README.md
  - ../../devops-keywords.md
  - ../gitops/README.md
  - ../../../02_os/docs/identity-access/README.md
  - ../../../06_observability/docs/incident-management/README.md
  - ../../../08_cloud/docs/public-cloud/README.md
updated: 2026-12-19
---

# 운영 거버넌스

---

> 변경을 승인하고 정책 게이트와 증적(통제를 실제로 지켰음을 보이는 기록)을 남기는 일을 배울 자리입니다. 현재 [패치·취약점 위험도](./%ED%8C%A8%EC%B9%98%C2%B7%EC%B7%A8%EC%95%BD%EC%A0%90%20%EC%9C%84%ED%97%98%EB%8F%84.md), [변경 관리](./%EB%B3%80%EA%B2%BD%20%EA%B4%80%EB%A6%AC.md), [OPA·conftest·PR 위험 등급 게이트](./OPA%C2%B7conftest%C2%B7PR%20%EC%9C%84%ED%97%98%20%EB%93%B1%EA%B8%89%20%EA%B2%8C%EC%9D%B4%ED%8A%B8.md) 세 편을 작성했고, 나머지 세 주제를 순서 없이 채웁니다.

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



## 문서 목록

> 여섯 주제 가운데 세 편을 작성했고, 나머지 세 편은 아직 파일이 없습니다. 근거 열은 각 주제가 나온 채용공고 조사 또는 키워드 표의 갈래입니다.

| 파일명 | 상태 | 다루는 질문 | 근거가 된 채용공고 갈래 |
|---|---|---|---|
| [패치·취약점 위험도.md](./%ED%8C%A8%EC%B9%98%C2%B7%EC%B7%A8%EC%95%BD%EC%A0%90%20%EC%9C%84%ED%97%98%EB%8F%84.md) | 작성됨 | 어떤 취약점이 실제 발현하는지 어떻게 가르고, 패치·임시 완화·예외 만료를 어떻게 관리하는가 | AWS 인프라·보안, 퍼블릭 클라우드 |
| [변경 관리.md](./%EB%B3%80%EA%B2%BD%20%EA%B4%80%EB%A6%AC.md) | 작성됨 | 변경 요청에서 영향 분석·승인·롤백 계획·사후 확인까지를 어떻게 한 흐름으로 묶는가 | AWS 인프라·보안 |
| [OPA·conftest·PR 위험 등급 게이트.md](./OPA%C2%B7conftest%C2%B7PR%20%EC%9C%84%ED%97%98%20%EB%93%B1%EA%B8%89%20%EA%B2%8C%EC%9D%B4%ED%8A%B8.md) | 작성됨 | 인프라·배포 설정 규칙을 OPA·conftest CI 검사, Admission 이중 방어, PR 위험 등급 게이트로 어떻게 강제하는가 | devops-keywords.md 8단계(Policy as Code) |
| `ISMS·ISMS-P·ISO 27001 통제와 인프라 증적.md` | 미작성 | 각 인증의 통제 항목마다 인프라에서 어떤 기록을 증적으로 내는가 | 서비스 인프라 운영, AWS 인프라·보안 |
| `감사 증적.md` | 미작성 | 접근 기록·변경 이력·백업 복구 검증 기록을 평소에 어떻게 쌓고, 제출할 때 어떻게 뽑는가 | 서비스 인프라 운영, AWS 인프라·보안 |
| `접근 권한 정기 검토.md` | 미작성 | 이미 준 권한을 어떤 주기로 다시 승인하고, 쓰지 않는 권한은 어떻게 회수하는가 | 보안 거버넌스 묶음으로 함께 분류. 「정기 검토」를 직접 적은 공고 항목은 확인하지 못했습니다 |



## 읽는 순서

> 여섯 편은 골라 읽는 단독 편입니다.

읽는 순서를 정하지 않으며 파일명에 번호를 붙이지 않습니다.



## 관련 문서

> 상위 지도와 키워드 표입니다.

- [07_devops MOC](../../README.md) — 이 폴더의 계획과 첫 편 후보
- [devops-keywords.md](../../devops-keywords.md) — 「10단계 · 운영 거버넌스」의 다섯 개념과 먼저 읽을 수 있는 기존 노트
