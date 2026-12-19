---
title: 08_cloud/docs/chaos-mesh — Chaos Mesh 공식문서 정독
tags: [moc, cloud, kubernetes, chaos-mesh, chaos-engineering, resilience, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../istio/README.md
  - ../public-cloud/README.md
  - ../../../06_observability/README.md
  - ../../../07_devops/README.md
updated: 2026-12-19
---

# Chaos Mesh 공식문서

---

> Chaos Mesh 공식 문서를 1차 자료로 삼아 쿠버네티스 장애 주입 실험과 가드레일을 정리하는 자리입니다. 현재 01장 한 편이 작성되어 있습니다.

## 번호별 주제

> 문서 번호는 실험 원리에서 장애 CRD 조합과 운영 안전장치로 이어지는 읽기 순서입니다.

- **01 장애 주입 실험**: 카오스 엔지니어링 4단계와 커널 네임스페이스 주입 원리를 [01-01](01-01.Chaos%20Mesh%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7%EC%9E%A5%EC%95%A0%20%EC%A3%BC%EC%9E%85%C2%B7%EA%B0%80%EB%93%9C%EB%A0%88%EC%9D%BC.md)에서 다룹니다. 5대 장애 CRD·`Workflow`·`StatusCheck` 조합과 폭발 반경 가드레일·GameDay 도 같은 편에 담았습니다.



## 폴더 경계

> 클러스터 내부 Pod·네트워크·자원 계층의 장애 주입 실험만 이곳에서 다룹니다. 메시 지연 주입과 광역 DR, SLO 설계는 이웃 폴더가 정본입니다.

- `VirtualService` 기반 HTTP `delay`·`abort` 장애 주입은 [istio/](../istio/README.md)가 맡습니다.
- 리전 전환과 관리형 DB 시점 복구(PITR) 훈련은 [public-cloud/](../public-cloud/README.md)가 맡습니다.
- SLO 와 Error Budget·Burn Rate 정책은 [06_observability/](../../../06_observability/README.md)가 맡습니다.
- 부하 테스트와 자동 롤백 실습은 [07_devops/](../../../07_devops/README.md)가 맡습니다.



## 키워드 판정

> [k8s-keywords.md](../../k8s-keywords.md) 전수 행에서 장애 실험·복구·회복탄력성 관련 행을 판정했습니다. `Chaos Mesh` 행을 `7단계 · 운영` 에 신설해 연결했습니다.

| 키워드 행 (단계) | 판정 | 근거 |
|---|---|---|
| Chaos Mesh — 카오스 엔지니어링 4단계 · 장애 CRD 5종 · Workflow·StatusCheck · 폭발 반경 가드레일·GameDay (7단계) | 이미 있음 | `01-01` (신설 행) |
| 재해 복구 · 전체 백업 · 증분 백업 · 스냅샷 복원 · PITR · 복구 검증 (7단계) | 다른 곳 정본 | `public-cloud/` · `kubernetes/operations/02-02` |
| 액티브-액티브 · 액티브-패시브 · 페일오버 (7단계) | 다른 곳 정본 | `public-cloud/` |
| node pressure · eviction · NodeNotReady (7단계) | 다른 곳 정본 | `kubernetes/scheduling/01-01`·`operations/01-03` |
| SIGTERM · PID 1 · PreStop · `terminationGracePeriodSeconds` (7단계) | 다른 곳 정본 | `troubleshooting/08_cloud/` |
| 서비스 메시를 쓸 것인가 (7단계) | 범위 밖 | Istio HTTP 장애 주입 후보(`istio/`) |



## 관련 문서

- [08_cloud/docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [08_cloud MOC](../../README.md) — 대분류 지도와 경계 기준
- [k8s-keywords.md](../../k8s-keywords.md) — Kubernetes 키워드 연결표
- [istio/](../istio/README.md) — 서비스 메시 계층 트래픽 제어와 장애 주입 후보
