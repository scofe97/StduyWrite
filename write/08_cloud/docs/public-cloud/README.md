---
title: 08_cloud/docs/public-cloud — 클라우드 공급자 운영
tags: [moc, cloud, public-cloud, aws, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../../07_devops/README.md
  - ../../../02_os/README.md
  - ../../../02_os/docs/identity-access/README.md
updated: 2026-12-15
---

# 08_cloud/docs/public-cloud — 클라우드 공급자 운영

---

> 클라우드 공급자의 운영을 각 공급자 공식 문서를 1차 자료로 삼아 다루는 자리입니다. 지금은 쓸 주제만 정해 두었고 본문 문서는 아직 없습니다.

## 범위와 경계

> 퍼블릭 클라우드 운영(AWS·GCP·Azure 의 권한·감사 로그·관리형 DB·비용 등)을 맡습니다. AWS 를 먼저 쓰되 GCP(BigQuery·Cloud Composer 등)와 Azure 도 같은 폴더에 두며, 공급자별 폴더는 따로 두지 않습니다.

아래 주제는 다른 곳이 맡습니다.

| 맡지 않는 것 | 맡는 곳 |
|---|---|
| VPC Peering·Transit Gateway·Direct Connect | [network-keywords.md](../../../02_os/network-keywords.md) 쪽 주제 |
| 인증 심사에 낼 증적을 정하는 일, 무엇을 검토할지 정하는 일 | [07_devops 의 `docs/governance/`](../../../07_devops/docs/governance/README.md) |
| 계정 생성·회수(SSO·SCIM) | [02_os/docs/identity-access/](../../../02_os/docs/identity-access/README.md) |

공급자의 권한·감사 로그·IAM **설정**은 이 폴더가 맡습니다.



## 쓸 문서 목록

> 공급자 공통 개념인 IAM·감사 로그·관리형 DB·네트워크·비용을 축으로 놓고, 다섯 축에 들지 않는 편은 「그 밖」에 모읍니다. 표의 파일은 아직 하나도 없습니다.

「근거가 된 채용공고 갈래」는 그 주제가 키워드로 나온 공고의 종류입니다. 갈래는 네 가지이며 AWS·Azure 를 묻는 `퍼블릭 클라우드`, 시니어 직무인 `AWS 인프라·보안`, `EKS 플랫폼`, `플랫폼·SRE` 입니다.

| 개념 축 | 파일명(아직 없음) | 다루는 질문 | 근거가 된 채용공고 갈래 |
|---|---|---|---|
| IAM | `AWS IAM 정책·역할·STS.md` | 요청은 어떤 판정을 거쳐 허용되고, 임시 자격 증명은 어떻게 받는가 | 퍼블릭 클라우드 |
| 감사 로그 | `AWS CloudTrail.md` | 누가 무엇을 바꿨는지 어떻게 추적하는가 | 퍼블릭 클라우드 |
| 관리형 DB | `AWS RDS 백업·PITR·Multi-AZ.md` | 장애와 실수가 난 DB 를 어떻게 되살리는가 | 퍼블릭 클라우드, AWS 인프라·보안(백업·재해 복구), EKS 플랫폼 |
| 네트워크 | 후보 없음 | — | — |
| 비용 | `AWS 비용 최적화·태깅.md` | 비용을 소유자별로 어떻게 나누고 줄이는가 | 퍼블릭 클라우드, 플랫폼·SRE(FinOps·태깅) |
| 그 밖 — 저장소 | `AWS S3·EBS.md` | 저장소의 접근 정책과 데이터 보호를 어떻게 운영하는가 | 퍼블릭 클라우드 |
| 그 밖 — 관측 | `AWS CloudWatch.md` | 지표·로그·알람을 대응으로 어떻게 잇는가 | 퍼블릭 클라우드 |
| 그 밖 — 키·비밀 | `AWS KMS·Secrets Manager.md` | 키 권한은 어떻게 관리하고 비밀은 어떻게 교체하는가 | AWS 인프라·보안 |
| 그 밖 — 보안 탐지 | `AWS GuardDuty·Security Hub·Inspector·Config.md` | 탐지 결과를 어떻게 대응 흐름으로 보내는가 | AWS 인프라·보안 |
| 그 밖 — 캐시 | `AWS ElastiCache.md` (이 목록에서 마지막) | 관리형 캐시의 장애 조치와 용량을 어떻게 다루는가 | EKS 플랫폼 |
| 그 밖 — 자동화 | `AWS boto3 운영 자동화.md` | 점검 작업을 어떻게 안전한 스크립트로 만드는가 | AWS 인프라·보안 |



## 쓰는 순서와 파일 규칙

> 처음에는 IAM·STS → CloudTrail → RDS 순서로 씁니다.

- 파일 이름은 공급자 이름으로 시작합니다. 한 폴더에서 같은 개념의 편이 섞여도 가려집니다.
- 골라 읽는 단독 편이라 번호를 붙이지 않습니다.
- 지금 AWS 후보는 10편입니다. 이 폴더의 11편째를 쓸 때 묶음으로 나눕니다.



## 관련 문서

> 이 폴더의 계획을 정한 상위 문서와 이웃 폴더입니다.

- [08_cloud/docs MOC](../README.md) — 이 폴더의 개념 축과 첫 편 후보를 정한 상위 문서
- [08_cloud MOC](../../README.md) — 대분류 지도와 경계 기준
- [kubernetes/](../kubernetes/README.md) — 쿠버네티스 공식문서 정독
