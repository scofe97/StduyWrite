---
title: 08_cloud/docs/public-cloud — 클라우드 공급자 운영
tags: [moc, cloud, public-cloud, aws, gcp, finops, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../../07_devops/README.md
  - ../../../02_os/README.md
  - ../../../02_os/docs/network/README.md
  - ../../../02_os/docs/identity-access/README.md
updated: 2026-12-21
---

# 클라우드 공급자 운영

---

> 클라우드 공급자의 운영을 각 공급자 공식 문서를 1차 자료로 삼아 다루는 자리입니다. 현재 네트워크·보안 접속·비용·재해 복구 축의 본문 5편이 작성되어 있으며, 나머지 후보는 순차적으로 채웁니다.

## 범위와 경계

> 퍼블릭 클라우드 운영(AWS·GCP·Azure 의 권한·감사 로그·관리형 DB·네트워크·비용·재해 복구 등)을 맡습니다. AWS 를 먼저 쓰되 GCP(BigQuery·Cloud Composer 등)와 Azure 도 같은 폴더에 두며, 공급자별 폴더는 따로 두지 않습니다.

VPC Peering·Transit Gateway·PrivateLink·Direct Connect 의 AWS 설정·아키텍처는 이 폴더의 `네트워크` 축이 맡습니다. 공급자의 권한·감사 로그·IAM 설정도 여기에 둡니다. 아래 주제는 인접 폴더가 정본을 맡습니다.

| 맡지 않는 것 | 맡는 곳 |
|---|---|
| 온프레미스·커널·일반 네트워크 원리(VPC Peering·TGW·PrivateLink·Direct Connect 의 AWS 설정·아키텍처는 이 폴더의 `네트워크` 축이 맡으며 [`network-keywords.md`](../../../02_os/network-keywords.md) 에서 이 폴더의 편으로 링크합니다) | [02_os/docs/network/](../../../02_os/docs/network/README.md) |
| 인증 심사에 낼 증적을 정하는 일, 무엇을 검토할지 정하는 일 | [07_devops 의 `docs/governance/`](../../../07_devops/docs/governance/README.md) |
| 계정 생성·회수(SSO·SCIM) | [02_os/docs/identity-access/](../../../02_os/docs/identity-access/README.md) |



## 문서 목록

> 공급자 공통 개념인 IAM·감사 로그·관리형 DB·재해 복구·네트워크·비용을 축으로 놓고, 다섯 축에 들지 않는 편은 「그 밖」에 모읍니다. 본문 5편이 작성 완료되었고 미작성 후보 8편이 남아 있습니다.

아래 표의 「근거가 된 채용공고 갈래」는 각 주제가 핵심 요구사항으로 등장하는 직무 묶음입니다. AWS·Azure 를 묻는 `퍼블릭 클라우드` 와 시니어 직무인 `AWS 인프라·보안`, `EKS 플랫폼`, `플랫폼·SRE` 네 갈래로 나눕니다.

### 작성 완료 (5편)

| 개념 축 | 문서 | 다루는 질문 | 근거가 된 채용공고 갈래 |
|---|---|---|---|
| 네트워크 | [`AWS VPC·Transit Gateway·PrivateLink.md`](./AWS%20VPC·Transit%20Gateway·PrivateLink.md) | 멀티 VPC 와 온프레미스 하이브리드 망을 어떻게 사설로 잇고 격리하는가 | 퍼블릭 클라우드, AWS 인프라·보안, 플랫폼·SRE |
| 네트워크·보안 접속 | [`GCP IAP·AWS SSM 프록시 터널 접속.md`](./GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.md) | 퍼블릭 SSH 개방 없이 프라이빗·폐쇄망 VM 에 접속하고 비운영 비용을 어떻게 방어하는가 | 퍼블릭 클라우드, AWS 인프라·보안, 플랫폼·SRE |
| 비용 | [`AWS 비용 최적화·태깅.md`](./AWS%20비용%20최적화·태깅.md) | AWS 계정·인프라 비용을 소유자별로 어떻게 나누고 줄이는가 | 퍼블릭 클라우드, 플랫폼·SRE(FinOps·태깅) |
| 비용 | [`K8s FinOps·OpenCost·Right-sizing.md`](./K8s%20FinOps·OpenCost·Right-sizing.md) | 공유 쿠버네티스 클러스터 비용을 파드·팀 단위로 어떻게 배분하고 적정화하는가 | EKS 플랫폼, 플랫폼·SRE(FinOps·빌링) |
| 관리형 DB·재해 복구 | [`AWS DR·Multi-Region·RDS PITR.md`](./AWS%20DR·Multi-Region·RDS%20PITR.md) | 장애·논리 손상·리전 마비에서 서비스와 RDS 를 어떻게 되살리는가(기존 `AWS RDS 백업·PITR·Multi-AZ.md` 후보 통합 완성) | 퍼블릭 클라우드, AWS 인프라·보안(백업·재해 복구), EKS 플랫폼 |

### 미작성 후보 (8편)

| 개념 축 | 파일명(미작성) | 다루는 질문 | 근거가 된 채용공고 갈래 |
|---|---|---|---|
| IAM | `AWS IAM 정책·역할·STS.md` | 요청은 어떤 판정을 거쳐 허용되고, 임시 자격 증명은 어떻게 받는가 | 퍼블릭 클라우드 |
| 감사 로그 | `AWS CloudTrail.md` | 누가 무엇을 바꿨는지 어떻게 추적하는가 | 퍼블릭 클라우드 |
| 그 밖 — 저장소 | `AWS S3·EBS.md` | 저장소의 접근 정책과 데이터 보호를 어떻게 운영하는가 | 퍼블릭 클라우드 |
| 그 밖 — 관측 | `AWS CloudWatch.md` | 지표·로그·알람을 대응으로 어떻게 잇는가 | 퍼블릭 클라우드 |
| 그 밖 — 키·비밀 | `AWS KMS·Secrets Manager.md` | 키 권한은 어떻게 관리하고 비밀은 어떻게 교체하는가 | AWS 인프라·보안 |
| 그 밖 — 보안 탐지 | `AWS GuardDuty·Security Hub·Inspector·Config.md` | 탐지 결과를 어떻게 대응 흐름으로 보내는가 | AWS 인프라·보안 |
| 그 밖 — 캐시 | `AWS ElastiCache.md` (이 목록에서 마지막) | 관리형 캐시의 장애 조치와 용량을 어떻게 다루는가 | EKS 플랫폼 |
| 그 밖 — 자동화 | `AWS boto3 운영 자동화.md` | 점검 작업을 어떻게 안전한 스크립트로 만드는가 | AWS 인프라·보안 |



## 쓰는 순서와 파일 규칙

> 네트워크·보안 접속·비용·재해 복구 5편을 먼저 완성했고, 남은 후보는 IAM·STS → CloudTrail 순서로 채웁니다.

- 파일 이름은 공급자 또는 플랫폼 이름(`AWS …`, `GCP …`, `K8s …`)으로 시작합니다. 한 폴더에서 같은 개념의 편이 섞여도 가려집니다.
- 골라 읽는 단독 편이라 번호를 붙이지 않습니다.
- 현재 본문 5편과 미작성 후보 8편(총 13편)이며, 이 폴더의 11편째 본문을 쓸 때 묶음 폴더로 나눕니다.



## 관련 문서

> 이 폴더의 계획을 정한 상위 문서와 이웃 폴더입니다.

- [08_cloud/docs MOC](../README.md) — 이 폴더의 개념 축과 문서 목록을 둔 상위 문서
- [08_cloud MOC](../../README.md) — 대분류 지도와 경계 기준
- [kubernetes/](../kubernetes/README.md) — 쿠버네티스 공식문서 정독
- [네트워크 개발 키워드](../../../02_os/network-keywords.md) — VPC Peering·Transit Gateway·PrivateLink·Direct Connect 키워드 연결처
