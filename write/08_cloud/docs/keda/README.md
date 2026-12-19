---
title: 08_cloud/docs/keda — KEDA 공식문서 정독
tags: [moc, cloud, kubernetes, keda, autoscaling, scale-to-zero, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../karpenter/README.md
  - ../kubernetes/README.md
  - ../public-cloud/README.md
updated: 2026-12-19
---

# KEDA 공식문서

---

> KEDA 공식 문서를 1차 자료로 삼아 이벤트 기반 오토스케일링과 Scale-to-Zero 구조를 정리하는 자리입니다. 현재 01장 한 편이 작성되어 있습니다.

## 번호별 주제

> 문서 번호는 제어 구조의 핵심 개념에서 운영 안전장치로 이어지는 읽기 순서입니다.

- **01 이벤트 기반 확장**: [01-01](01-01.KEDA%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7ScaledObject%C2%B7Scale-to-Zero.md)에서 기본 HPA 한계와 KEDA 3컴포넌트, 주요 CRD 경계를 다룹니다. 0↔1↔N 제어와 수동 HPA 충돌, `fallback`, Argo CD 드리프트 방어도 함께 담았습니다.



## 폴더 경계

> 외부 이벤트 지표 기반의 파드 확장과 0↔1 활성화만 이곳에서 다룹니다. 노드 증설과 기본 HPA, 서버리스 실행 모델은 이웃 폴더가 정본입니다.

- `Pending` 파드에 맞춰 워커 노드를 띄우고 회수하는 일은 [karpenter/](../karpenter/README.md)가 맡습니다.
- 기본 HPA 계산식과 세 차원 확장 입문은 [Elastic Scale](../../book/kubernetes-patterns/29-01.Elastic%20Scale%20%E2%80%94%20%EB%B6%80%ED%95%98%EC%97%90%20%EB%A7%9E%EC%B6%B0%20%EC%84%B8%20%EC%B0%A8%EC%9B%90%EC%9C%BC%EB%A1%9C%20%EC%9E%90%EB%8F%99%20%ED%99%95%EC%9E%A5.md)이 맡습니다.
- Knative Serving·Eventing 같은 서버리스 실행 모델은 추후 `knative/` 폴더로 분리합니다.



## 키워드 판정

> [k8s-keywords.md](../../k8s-keywords.md) 전수 행에서 파드 오토스케일링과 Scale-to-Zero 관련 행을 판정했습니다. `HPA`·`VPA` 충돌이 별도 후보로 남습니다.

| 키워드 행 (단계) | 판정 | 근거 |
|---|---|---|
| HPA · VPA · Cluster Autoscaler · KEDA (4단계) | 이미 있음 | `01-01` (KEDA 0↔1·HPA 위임) |
| HPA 와 VPA 를 같은 지표에 걸 때 생기는 충돌 (4단계) | 후보 | KEDA 밖의 기본 오토스케일 주제(`kubernetes/` 검토) |
| 노드 오토스케일링 두 방식 — Cluster Autoscaler 와 Karpenter (4단계) | 다른 곳 정본 | `karpenter/01-01` |
| FinOps · 사용량 추적 · 이그레스 비용 (7단계) | 다른 곳 정본 | `public-cloud/` |
| 서버리스 · 콜드 스타트 · Knative Serving · Eventing · scale-to-zero (2단계) | 범위 밖 | 추후 `knative/` 및 `03_architecture/` |



## 관련 문서

- [08_cloud/docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [08_cloud MOC](../../README.md) — 대분류 지도와 경계 기준
- [k8s-keywords.md](../../k8s-keywords.md) — Kubernetes 키워드 연결표
- [karpenter/](../karpenter/README.md) — 노드 공급과 회수 오토스케일링
