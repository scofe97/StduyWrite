---
title: 08_cloud MOC
tags: [moc, cloud, kubernetes, service-mesh]
status: final
related:
  - ../_archive/08_cloud/kubernetes/README.md
  - ./docs/README.md
  - ./docs/public-cloud/README.md
  - ./book/kubernetes-in-action/README.md
  - ./book/kubernetes-patterns/README.md
  - ./book/networking-and-kubernetes/README.md
  - ./book/kubernetes-up-and-running/README.md
  - ./book/container-security/README.md
  - ./book/learning-coredns/README.md
  - ./book/istio-in-action/README.md
  - ./book/cilium-up-and-running/README.md
  - ./book/cks-study-guide/README.md
  - ./book/production-kubernetes/README.md
  - ../02_os/docs/virtualization/README.md
updated: 2026-12-19
---

# 08_cloud

> 인프라 추상화와 오케스트레이션 관점에서 Kubernetes, Service Mesh 등 클러스터 내부 구조와 IaaS(오픈스택)를 다룹니다.



## 경계 기준

Kubernetes 를 어떤 순서로 읽을지는 [k8s-keywords.md](k8s-keywords.md) 가 정합니다. 네트워크 데이터패스는 [`network-keywords.md`](../02_os/network-keywords.md) 가 따로 다룹니다.

CI/CD 파이프라인 작성 자체는 [`07_devops/`](../07_devops/)로 갑니다. 반대로 K8s 매니페스트 설계, 네트워크 정책, 서비스 메시 사이드카처럼 "클러스터 내부에서 어떻게 돌아가는가"는 여기서 다룹니다.

Helm·Kustomize·Argo Rollouts·Argo CD 는 쿠버네티스 위에서 쓰지만 전달 절차에 속해서 [`07_devops/`](../07_devops/README.md)로 옮겼습니다. Argo CD 정독 노트는 [`07_devops/book/argocd-up-and-running/`](../07_devops/book/argocd-up-and-running/README.md)에 있습니다. 메시징 미들웨어(Kafka, Redpanda) 자체는 [`04_messaging/`](../04_messaging/)에 있고, 그것을 K8s 위에 올리는 Operator 패턴 관점은 [`book/kubernetes-patterns/28-01.Operator`](./book/kubernetes-patterns/28-01.Operator%20%E2%80%94%20CRD%EB%A1%9C%20%EB%8F%84%EB%A9%94%EC%9D%B8%20%EC%A7%80%EC%8B%9D%EC%9D%84%20%EC%9E%90%EB%8F%99%ED%99%94%ED%95%98%EA%B8%B0.md)에서 다룹니다.

층으로 보면 `openstack/` <!-- 링크 끊김(2026-08): ./openstack/README.md -->(IaaS)이 인프라를 만드는 아래층이고, `kubernetes/`·`service-mesh/`는 그 위에서 컨테이너를 굴리는 층입니다. 오픈스택은 컨테이너가 딛고 선 바닥이라, 서비스 내부 딥다이브가 아니라 개발자가 바닥을 조망하는 개요 범위로 둡니다.

하드웨어 가상화·하이퍼바이저·KVM/QEMU·관리 계층 원리 정본은 [02_os/docs/virtualization/](../02_os/docs/virtualization/README.md) 가 맡고, `08_cloud/` 는 제품 설정과 클러스터 운영에 집중합니다.

퍼블릭 클라우드 운영(AWS·GCP·Azure 의 권한·감사 로그·관리형 DB·네트워크·비용·재해 복구 등)은 `docs/public-cloud/` 에 두며 현재 본문 4편이 작성되어 있습니다. 전체 목록과 남은 후보는 [public-cloud README](./docs/public-cloud/README.md) 에, 폴더 규칙은 [docs README](./docs/README.md) 에 있습니다.



## 키워드

### k8s-keywords.md

키워드 파일: [k8s-keywords.md](k8s-keywords.md)

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · 오브젝트 | 33편 | kubectl 기본 조회 |
| 2단계 · 워크로드 | 29편 | — |
| 3단계 · 연결 | 15편 | — |
| 4단계 · 자원과 저장 | 21편 | — |
| 5단계 · 내부 구조 | 16편 | 조정 루프 · watch · informer · client-go · List·Watch 와 resourceVersion · 410 Gone · level-driven 과 edge-driven 의 차이 |
| 6단계 · 보안과 확장 | 35편 | — |
| 7단계 · 운영 | 35편 | — |



## 하위 폴더·문서 목록

| 서브카테고리 | 범위 | 문서 |
|--------------|------|------|
| [kubernetes/](../_archive/08_cloud/kubernetes/README.md) | 데브툴스 운영(Jenkins·SonarQube·Harbor) | 11_devtools (3편) |
| [docs/](./docs/README.md) | 공식 문서·제품 사이트 정독 — 공통 개념 정본(`kubernetes`·`istio`·`openshift`·`cncf-certification`·`public-cloud`)과 명령어 시트(`cmd`) | 52편 (`kubernetes` 32 · `istio` 7 · `cmd` 5 · `public-cloud` 4 · `openshift` 3 · `cncf-certification` 1) |
| [book/kubernetes-in-action/](./book/kubernetes-in-action/README.md) | 《Kubernetes in Action, 2nd Edition》(Marko Lukša, Manning) 정독 — Kiada 예제 앱으로 기초·파드·볼륨·네트워킹·컨트롤러·워크로드 오브젝트를 바닥부터 쌓아 올림 | 정독 노트 51편 (1~18장 완독) + 오답 노트 1편 |
| [book/kubernetes-patterns/](./book/kubernetes-patterns/README.md) | 《Kubernetes Patterns, 2nd Edition》(Ibryam·Huß, O'Reilly) 정독 — 기초·행위·구조·설정·보안·고급 6범주로 오브젝트 조합 패턴 카탈로그 정리 | 정독 노트 30편 (1~30장 완독) |
| [book/networking-and-kubernetes/](./book/networking-and-kubernetes/README.md) | 《Networking and Kubernetes》 정독 — OSI/TCP-IP, Linux 네트워킹, 컨테이너·K8s 네트워킹, Service 추상화, AWS/GCP/Azure | 정독 노트 23편 (1~6장) + 보조 문서 4편(용어집·결정 치트시트·선수 개념·오답 노트) |
| [book/kubernetes-up-and-running/](./book/kubernetes-up-and-running/README.md) | 《Kubernetes: Up and Running, 3rd Edition》(O'Reilly) 정독 — 서비스 디스커버리·Job·RBAC·메시·스토리지·확장·보안·정책·멀티클러스터의 운영자 최소 조작 경로와 실습 | 정독 노트 10편 (7·12·14~21장) |
| [book/container-security/](./book/container-security/README.md) | 《Container Security》(Liz Rice, 1판) 정독 — 위협 모델, syscall·capability·cgroup·namespace가 세우는 격리 경계, 이미지·공급망 보안, 취약점 스캐닝, 샌드박싱과 격리 파괴 | 정독 노트 17편 (본문 14/14 + 부록 완독) |
| [book/learning-coredns/](./book/learning-coredns/README.md) | 《Learning CoreDNS》(Belamaric·Liu) 정독 — 컨테이너 환경의 서비스 디스커버리를 떠받치는 DNS 서버 편. Corefile·플러그인 체인, 존 데이터, 쿠버네티스 연동, 완전 재귀를 포기한 교환 | 정독 노트 15편 / 9장 + 보조 문서 3편(총 18편) |
| [book/istio-in-action/](./book/istio-in-action/README.md) | 《Istio in Action》(Posta·Maloku, Manning) 정독 — Envoy 데이터 플레인과 `istiod` 컨트롤 플레인, 트래픽 제어·레질리언스·관측·mTLS·튜닝·멀티클러스터·VM·Wasm 확장 | 정독 노트 18편 (본편 14장 + 부록 4편 완독) |
| [book/cilium-up-and-running/](./book/cilium-up-and-running/README.md) | 《Cilium: Up and Running》(Vibert·Nikolic·Laverack) 정독 — eBPF 데이터패스로 CNI·서비스 부하 분산·정책·관측을 맡는 Cilium 의 설계와 구성 요소 | 정독 노트 24편 / 16장 |
| [book/cks-study-guide/](./book/cks-study-guide/README.md) | 《Certified Kubernetes Security Specialist (CKS) Study Guide》(Muschko, 1판) 정독 — CKS 시험 여섯 도메인 순서로 클러스터 설정·API 접근·호스트·Pod·공급망·런타임 하드닝 절차를 다룸 | 정독 노트 10편 / 7장 |
| [book/production-kubernetes/](./book/production-kubernetes/README.md) | 《Production Kubernetes》(Rosso 외) 정독 — 클러스터 배포 모델, etcd 토폴로지, 머신 부트스트랩, 무중단 업그레이드, OCI·CRI 런타임 등 프로덕션 플랫폼 구축과 운영 라이프사이클 | 정독 노트 3편 / 16장 (2~3장) |



## 예정 주제 — 플랫폼 확장

> 플랫폼 엔지니어링의 아래층입니다. 키워드는 [k8s-keywords.md](k8s-keywords.md) 4단계(GPU 노드, HPA 와 VPA 의 충돌)와 5·6단계(조정 루프, CRD, Controller)에 있습니다.

아래 폴더는 첫 문서를 쓸 때 만듭니다.

| 자리 | 넣을 문서 | 키워드 |
|---|---|---|
| `docs/kubernetes/scheduling/` (완료) | [GPU 노드·Device Plugin·Container Toolkit](./docs/kubernetes/scheduling/02-01.GPU%20%EB%85%B8%EB%93%9C%C2%B7Device%20Plugin%C2%B7Container%20Toolkit.md) — device plugin·Container Toolkit·GPU Operator·DRA·GPU 공유 (작성 완료) | 4단계 GPU 노드·DRA·GPU 노드 소프트웨어 층·GPU 공유 |
| `docs/kubernetes/scheduling/` (있음) | Kueue·Gang 편 — 「GPU 8개가 필요한데 4개뿐」 사례를 admission · gang scheduling · `waitForPodsReady` 로 나눠 설명 | 4단계 Kueue·Gang Scheduling |
| `book/programming-kubernetes/` | 《Programming Kubernetes》 정독. informer·client-go 에서 controller-runtime 까지. 5·6단계 책 열이 이미 이 책을 가리킵니다 | 5·6단계 |
| `project/namespace-operator/` | 팀 이름을 받으면 Namespace·RBAC·ResourceQuota 를 만드는 Operator 를 Go 로 짜며 남기는 기록. 코드는 `~/study/runners-lab/k8s/` 아래에 두고 이름은 `study-lab` 스킬로 정합니다 | 6단계 Controller · Operator |

경계: Crossplane·kro 처럼 Kubernetes API 로 외부 인프라를 요청하는 도구는 IaC 라서 [`07_devops/`](../07_devops/README.md) 로 갑니다. 여기서는 그 도구들이 기대는 CRD 와 조정 루프 자체를 다룹니다. GPU 위에서 모델을 서빙하는 일은 [`10_AI/`](../10_AI/README.md) 9단계가 맡습니다.
