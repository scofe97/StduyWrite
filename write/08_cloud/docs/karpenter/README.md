---
title: 08_cloud/docs/karpenter — Karpenter 공식문서 정독
tags: [moc, cloud, kubernetes, karpenter, autoscaling, aws, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../keda/README.md
  - ../kubernetes/README.md
  - ../public-cloud/README.md
updated: 2026-12-19
---

# Karpenter 공식문서

---

> Karpenter 공식 문서를 1차 자료로 삼아 AWS EKS 노드 프로비저닝과 회수 운영을 정리하는 자리입니다. 현재 01장 두 편으로 아키텍처와 Disruption·PDB 운영을 다룹니다.

## 번호별 주제

> 문서 번호는 노드 생성 원리에서 회수 운영으로 이어지는 읽기 순서입니다. 01장에 프로비저닝과 회수 제어를 함께 묶었습니다.

- **01 노드 공급과 회수**: ASG 우회 원리와 `NodePool`·`EC2NodeClass`·`NodeClaim` 계층을 [01-01](01-01.Karpenter%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7NodePool%C2%B7EC2NodeClass.md)에서 다룹니다. Consolidation·Disruption 네 축과 PDB·Spot 중단 대응은 [01-02](01-02.Karpenter%20Consolidation%C2%B7Disruption%C2%B7PDB%20%EC%9A%B4%EC%98%81.md)에서 이어 갑니다.



## 폴더 경계

> 워커 노드 단위 오토스케일링과 인스턴스 회수만 이곳에서 다룹니다. 파드 수와 비용 배분, 기본 축출 원리는 이웃 폴더가 정본입니다.

- 외부 이벤트 기반 파드 확장과 Scale-to-Zero 는 [keda/](../keda/README.md)가 맡습니다.
- 노드 압박 축출, 디스크 관리, 클러스터 사양 산정, 기본 drain 절차는 [kubernetes/](../kubernetes/README.md)가 맡습니다.
- 공유 클러스터 비용 배분과 파드 `requests` 적정화는 [public-cloud/](../public-cloud/README.md)가 맡습니다.



## 키워드 판정

> [k8s-keywords.md](../../k8s-keywords.md) 전수 행에서 노드 오토스케일링과 회수 관련 행을 골라 분류했습니다. 현재 이 폴더에 남은 미작성 후보는 없습니다.

| 키워드 행 (단계) | 판정 | 근거 |
|---|---|---|
| 노드 오토스케일링 두 방식 — Cluster Autoscaler 와 Karpenter (4단계) | 이미 있음 | `01-01` §1 |
| CA 가 AZ 를 고르지 못하는 이유 — AZ 별 노드 그룹 · `--balance-similar-node-groups` (4단계) | 이미 있음 | `01-01` §1 |
| Karpenter NodePool · EC2NodeClass · weight · consolidation 정책 (4단계) | 이미 있음 | `01-01` §2 · `01-02` §2 |
| overprovisioning — 낮은 PriorityClass 의 자리 표시 Pod (4단계) | 이미 있음 | `01-01` §3 |
| 노드 회수를 막는 PDB · `maxSurge` 로 배포 중 노드 급증 제어 (7단계) | 이미 있음 | `01-02` §3 |
| 노드 추가·제거 — cordon · drain · PDB 와의 맞물림 (7단계) | 다른 곳 정본 | `kubernetes/operations/01-02` |
| 토폴로지 분산 · PodDisruptionBudget (4단계) | 다른 곳 정본 | `book/kubernetes-patterns/06-01`·`10-01` |
| HPA · VPA · Cluster Autoscaler · KEDA (4단계) | 다른 곳 정본 | `keda/01-01` · `book/kubernetes-patterns/29-01` |
| node pressure · eviction · NodeNotReady (7단계) | 다른 곳 정본 | `kubernetes/scheduling/01-01`·`operations/01-03` |
| FinOps · 리소스 태깅 · 코스트 할당 (7단계) | 다른 곳 정본 | `public-cloud/` |
| Kueue · MultiKueue · Gang Scheduling · TAS (4단계) | 범위 밖 | 배치 대기열 워크로드 스케줄링 |



## 관련 문서

- [08_cloud/docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [08_cloud MOC](../../README.md) — 대분류 지도와 경계 기준
- [k8s-keywords.md](../../k8s-keywords.md) — Kubernetes 키워드 연결표
- [keda/](../keda/README.md) — 이벤트 기반 파드 확장과 Scale-to-Zero
