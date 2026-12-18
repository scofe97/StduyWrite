---
title: 07_devops/docs/secrets — 시크릿과 자격증명 관리
tags: [moc, devops, secrets, gitops, kms]
status: draft
related:
  - ../README.md
  - ../../devops-keywords.md
  - ../git/03-01.pre-commit%C2%B7Gitleaks%C2%B7CI%20%EC%8B%9C%ED%81%AC%EB%A6%BF%20%ED%83%90%EC%A7%80.md
  - ../helm/04-02.Helm%20%EB%B3%B4%EC%95%88%C2%B7%EC%8B%9C%ED%81%AC%EB%A6%BF%C2%B7%EC%B0%A8%ED%8A%B8%20%EC%84%9C%EB%AA%85.md
  - ../../../08_cloud/book/cks-study-guide/05-02.%EB%8D%B0%EC%9D%B4%ED%84%B0%EC%99%80%20%EC%8B%A4%ED%96%89%20%EA%B2%BD%EA%B3%84%20%EC%A7%80%ED%82%A4%EA%B8%B0%20%E2%80%94%20etcd%20%EC%95%94%ED%98%B8%ED%99%94%C2%B7%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8A%A4%C2%B7mTLS.md
updated: 2026-12-17
---

# 시크릿과 자격증명 관리

---

> CI/CD 와 GitOps 파이프라인의 자격증명 통합, 클러스터 시크릿 전달 패턴, 암호화 키 수명주기 정책을 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다. 저장소 유출 차단은 [git/03-01](../git/03-01.pre-commit%C2%B7Gitleaks%C2%B7CI%20%EC%8B%9C%ED%81%AC%EB%A6%BF%20%ED%83%90%EC%A7%80.md), Helm 시크릿 노출은 [helm/04-02](../helm/04-02.Helm%20%EB%B3%B4%EC%95%88%C2%B7%EC%8B%9C%ED%81%AC%EB%A6%BF%C2%B7%EC%B0%A8%ED%8A%B8%20%EC%84%9C%EB%AA%85.md), etcd 정지 암호화는 [cks-study-guide 05-02](../../../08_cloud/book/cks-study-guide/05-02.%EB%8D%B0%EC%9D%B4%ED%84%B0%EC%99%80%20%EC%8B%A4%ED%96%89%20%EA%B2%BD%EA%B3%84%20%EC%A7%80%ED%82%A4%EA%B8%B0%20%E2%80%94%20etcd%20%EC%95%94%ED%98%B8%ED%99%94%C2%B7%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8A%A4%C2%B7mTLS.md)가 정본입니다.

- 01 CI/CD·GitOps 자격증명과 시크릿
  - [01-01 CI-CD·GitOps 자격증명 통합](01-01.CI-CD%C2%B7GitOps%20%EC%9E%90%EA%B2%A9%EC%A6%9D%EB%AA%85%20%ED%86%B5%ED%95%A9.md) — GitHub App·OIDC 연합, Argo CD `repo-creds` 분리, 이중 키 무중단 교체
  - [01-02 GitOps 시크릿 관리 패턴 비교](01-02.GitOps%20%EC%8B%9C%ED%81%AC%EB%A6%BF%20%EA%B4%80%EB%A6%AC%20%ED%8C%A8%ED%84%B4%20%EB%B9%84%EA%B5%90.md) — OpenBao+ESO·SOPS·Sealed Secrets 비교와 Argo CD 신뢰 경계
  - [01-03 암호화 키 수명주기와 회전·폐기 정책](01-03.%EC%95%94%ED%98%B8%ED%99%94%20%ED%82%A4%20%EC%88%98%EB%AA%85%EC%A3%BC%EA%B8%B0%EC%99%80%20%ED%9A%8C%EC%A0%84%C2%B7%ED%8F%90%EA%B8%B0%20%EC%A0%95%EC%B1%85.md) — 봉투 암호화 원리와 생성·감사·회전·폐기·복구 5단계 정책
