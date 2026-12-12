---
title: Kustomize
tags: [kubernetes, kustomize, overlays, base, kubectl]
status: final
source:
  - https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
  - https://kubectl.docs.kubernetes.io/references/kustomize/
updated: 2026-07-11
---

# Kustomize

---

> Kustomize 는 템플릿 없이 순수 YAML 위에서 환경별 차이를 조합하는 도구입니다. Helm 이 패키지와 버전 관리에 강하다면, Kustomize 는 같은 매니페스트를 dev·staging·prod 로 안전하게 변형하는 데 강합니다.

## 학습 목표

> Helm 과 Kustomize 를 경쟁 도구가 아니라 다른 계층의 도구로 구분합니다.

이 장을 끝내면 다음에 답할 수 있습니다.

1. Kustomize 가 템플릿 없이 오브젝트를 조합하는 방식을 설명할 수 있습니다.
2. `base` 와 `overlay` 구조로 환경별 차이를 어떻게 관리하는지 설명할 수 있습니다.
3. `kubectl apply -k` 와 `kubectl kustomize` 미리보기 흐름을 설명할 수 있습니다.
4. generator 의 장점과 해시 주의점, Helm·ArgoCD 와의 조합을 설명할 수 있습니다.

## 사전 지식

> 이 장은 다음을 안다고 가정합니다.

1. Deployment·Service 매니페스트를 직접 작성·`apply` 해 본 경험이 있습니다.
2. [Helm values와 렌더 검증](../helm/01-03.Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md)의 템플릿·values 개념을 이해합니다.
3. dev/prod 처럼 환경별로 설정이 달라지는 상황을 겪어 봤습니다.



## 1. 왜 Kustomize인가

> 값 치환보다 "원본 유지 + 차이만 선언" 이 중요할 때 Kustomize 가 빛납니다.

Helm 은 강력하지만 템플릿 로직이 복잡해질수록 차트 읽기가 어려워집니다. 반대로 Kustomize 는 원본 매니페스트를 그대로 두고 이름 접두사·레이블·이미지 태그·패치만 덧씌웁니다. 그래서 "같은 앱을 dev 와 prod 에 배포하되 replica 수와 도메인만 다르다" 같은 문제에 특히 잘 맞습니다.

공식 문서 기준으로 Kustomize 는 `kubectl` 에 내장돼 있어 추가 설치 없이 `kubectl apply -k` 로 쓸 수 있습니다. CI/CD 와 GitOps 에서 별도 렌더링 서버 없이 바로 적용할 수 있다는 뜻입니다.



## 2. base와 overlay

> Kustomize 의 핵심 구조는 원본과 환경별 차이를 분리하는 것입니다.

```pseudocode
my-app/
├── base/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── kustomization.yaml
└── overlays/
    ├── dev/
    │   └── kustomization.yaml
    └── prod/
        └── kustomization.yaml
```

![base 매니페스트에 환경별 overlay 를 씌워 배포하는 흐름](_assets/Kustomize.base-overlay.svg)

`base` 는 공통 원본이고 `overlay` 는 환경별 차이입니다. 예를 들어 `prod` overlay 는 replica 수를 늘리고, 리소스 제한을 강화하고, Ingress 호스트를 교체할 수 있습니다.

```yaml
# overlays/prod/kustomization.yaml
resources:
  - ../../base

images:
  - name: my-app
    newTag: "1.2.3"

replicas:
  - name: my-app
    count: 3

commonLabels:
  env: prod
```



## 3. 자주 쓰는 기능

> 실제로 많이 쓰는 것은 이미지 교체·패치·공통 라벨·generator 네 가지입니다.

| 기능 | 용도 |
|------|------|
| `resources` | 다른 YAML 이나 base 포함 |
| `images` | 이미지 태그/레포지토리 치환 |
| `patches` | 특정 필드만 덮어쓰기 |
| `commonLabels` / `commonAnnotations` | 공통 메타데이터 주입 |
| `configMapGenerator` / `secretGenerator` | 외부 파일에서 설정 리소스 생성 |

```yaml
configMapGenerator:
  - name: my-app-config
    files:
      - application.properties
```

generator 는 편리하지만 이름에 해시가 붙을 수 있습니다. 이 해시는 설정이 바뀌면 새 이름이 되어 rollout 을 유도하는 데 유리하지만, 이름이 고정돼야 하는 참조 구조에서는 의도와 다를 수 있습니다. 그래서 팀마다 해시 사용 여부(`generatorOptions.disableNameSuffixHash`)를 먼저 정해 두는 편이 좋습니다.



## 4. Helm과의 관계

> Helm 과 Kustomize 는 대체재보다 조합 대상에 가깝습니다.

Helm 은 외부 애플리케이션을 패키지 단위로 설치하고 버전 이력을 관리하는 데 강하고, Kustomize 는 이미 존재하는 YAML 을 환경별로 조정하는 데 강합니다. 실무에서는 두 패턴이 같이 쓰입니다.

![Helm 과 Kustomize 의 역할 분리 및 Argo CD 연동](_assets/Kustomize.helm-kustomize-argo.svg)

- 외부 오픈소스 설치: Helm
- 우리 팀 앱의 환경별 배포 차이: Kustomize
- Git 상태를 계속 클러스터에 맞추기: ArgoCD

ArgoCD 는 Helm 소스와 Kustomize 소스를 모두 지원합니다. 그래서 "공용 플랫폼은 Helm, 애플리케이션 오버레이는 Kustomize" 같은 구조가 자연스럽습니다.

### Helm post-renderer 결합

서드파티 Helm 차트가 `values.yaml` 로 노출하지 않은 필드를 고쳐야 할 때가 있습니다. 조직 공통 어노테이션이나 사이드카 볼륨, 보안 컨텍스트 패치가 대표적입니다. 차트를 포크(fork)해 직접 수정하면 업스트림 버전이 올라갈 때마다 병합 부담이 쌓입니다.

**post-renderer** 는 차트를 포크하지 않고 렌더링 직후 단계에 Kustomize 패치를 덧씌우는 방식입니다. Helm 이 차트 템플릿을 YAML 로 렌더링해 표준 입력(`stdin`)으로 넘깁니다. post-renderer 는 Kustomize 패치를 씌운 결과를 표준 출력(`stdout`)으로 돌려줍니다. Helm 은 이 최종 매니페스트를 출력하거나 클러스터에 적용합니다.

| 구분 | Helm 3 | Helm 4 (v4.1.4 실측) |
|---|---|---|
| `--post-renderer` 인자 | 임의 실행 스크립트 경로 (`./kustomize.sh`) | `postrenderer/v1` 타입 플러그인 이름 |
| 스크립트 경로 직접 전달 | 동작함 | `plugin: {Name:... Type:postrenderer/v1} not found` 오류로 실패 |
| 플러그인 없이 로컬 결합 | `helm template > all.yaml && kubectl kustomize` | 동일하게 2단계 파이프라인으로 우회 가능 |

Helm v4.1.4 와 `kubectl` v1.33.9(내장 Kustomize v5.6.0)로 직접 실측했습니다. 어노테이션과 보안 컨텍스트 항목이 없는 최소 차트(`demo-chart`)를 사용했습니다. 먼저 `overlay/kustomization.yaml` 에 공통 어노테이션과 JSON 패치를 선언합니다.

```yaml
# overlay/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - all.yaml
commonAnnotations:
  company.example/owner: platform-team
patches:
  - target:
      kind: Deployment
      name: demo-web
    patch: |-
      - op: add
        path: /spec/template/spec/securityContext
        value:
          runAsNonRoot: true
```

Helm 4 에서 `--post-renderer` 로 이 패치를 붙이려면 `postrenderer/v1` 플러그인을 등록해야 합니다. 실행 스크립트는 `stdin` 을 `all.yaml` 에 저장한 뒤 `kubectl kustomize` 를 호출합니다.

```bash
#!/usr/bin/env bash
# overlay/kustomize.sh (chmod +x 필요)
set -euo pipefail
cat <&0 > ./overlay/all.yaml
kubectl kustomize ./overlay
```

```yaml
# plugins/kustpost/plugin.yaml
apiVersion: v1
type: postrenderer/v1
name: kustpost
version: 0.1.0
runtime: subprocess
runtimeConfig:
  protocolVersion: v1
  platformCommand:
    - command: ./overlay/kustomize.sh
```

```bash
# 1) Helm 4 에서 스크립트 경로를 직접 넘기면 postrenderer/v1 플러그인을 찾지 못해 실패합니다
helm template demo ./demo-chart --post-renderer ./overlay/kustomize.sh
# Error: invalid argument "./overlay/kustomize.sh" for "--post-renderer" flag:
#   plugin: {Name:./overlay/kustomize.sh Type:postrenderer/v1} not found

# 2) postrenderer/v1 플러그인으로 등록해 호출합니다
HELM_PLUGINS=./plugins helm template demo ./demo-chart --post-renderer kustpost

# 3) 플러그인 등록 없이 로컬 렌더·CI 파이프라인에서만 패치할 때는 2단계로 잇습니다
helm template demo ./demo-chart > ./overlay/all.yaml
kubectl kustomize ./overlay
```

2번과 3번 명령 모두 같은 Deployment YAML 을 출력합니다. 차트 원본에 없던 어노테이션과 `runAsNonRoot: true` 가 덧씌워졌습니다.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  annotations:
    company.example/owner: platform-team
  name: demo-web
spec:
  replicas: 1
  selector:
    matchLabels:
      app: demo-web
  template:
    metadata:
      annotations:
        company.example/owner: platform-team
      labels:
        app: demo-web
    spec:
      containers:
      - image: nginx:1.27
        name: web
      securityContext:
        runAsNonRoot: true
```

여러 릴리스에 이 후처리를 선언적으로 묶어 관리하는 방법은 [Helmfile](../helm/03-04.Helmfile.md#postrenderer-로-차트-후처리)에서 다룹니다.



## 5. 실습 기록

> 개인 GCP K8s 클러스터에서 base/overlay 를 만들어 dev·prod 차이를 확인합니다.

### 실습 1: 렌더링 미리보기 후 적용

```bash
# 항상 먼저 렌더링 결과를 본다 (템플릿이 없어도 실수는 생긴다)
kubectl kustomize overlays/dev

# 결과의 이름·라벨·이미지 태그를 확인한 뒤 적용
kubectl apply -k overlays/dev
```

**예상 결과(미리보기 일부):**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    env: dev
  name: my-app
spec:
  replicas: 1
  ...
```

**분석:** `kubectl kustomize` 로 먼저 렌더링하면 overlay 가 base 에 실제로 어떻게 합쳐졌는지(라벨 주입·이미지 태그·replica) 적용 전에 눈으로 확인할 수 있습니다. dev 와 prod 를 각각 렌더해 차이를 대조해 보는 것이 overlay 학습의 핵심입니다.



## 6. 점검 질문
> Kustomize를 단순 치환 도구가 아니라 환경별 구성 조합 도구로 다시 점검합니다.

### Q1. base와 overlay를 어디까지 나눠야 하는가?

`base`는 환경에 상관없이 유지되는 원본 매니페스트입니다. `overlay`는 환경별 차이만 가져가야 합니다. Replica 수, 도메인, 리소스 요청값, 이미지 태그처럼 "환경이 바뀌면 달라지는 값"만 overlay에 두는 편이 좋습니다.

심화 질문. dev와 prod가 너무 많이 달라져서 overlay가 사실상 새 매니페스트가 되면 어떻게 하는가? 그때는 base를 더 작은 단위로 쪼개거나, 아예 애플리케이션 구조를 다시 나누는 편이 낫습니다. Kustomize는 차이를 관리하는 도구지 완전히 다른 시스템 두 개를 같은 base에 우겨 넣는 도구가 아닙니다.

### Q2. patch는 strategic merge와 JSON patch 중 무엇을 써야 하는가?

일반적인 Deployment 수정은 strategic merge가 읽기 쉽습니다. 하지만 리스트 항목을 정확히 지정해 교체하거나 삭제할 때는 JSON patch가 더 명확합니다. 팀 규칙이 없다면 "읽기 쉬우면 strategic merge, 정밀 제어가 필요하면 JSON patch" 정도로 나누는 편이 실용적입니다.

```bash
kubectl kustomize overlays/prod
```

심화 질문. patch가 적용되지 않는 것처럼 보이면 무엇을 먼저 보는가? 대상 리소스의 `kind`, `name`, `namespace`가 정확히 맞는지, 그리고 실제 렌더링 결과를 `kubectl kustomize`로 먼저 확인합니다.

### Q3. generator 해시를 유지할지 끌지 어떻게 정하는가?

ConfigMap/Secret generator의 이름 해시는 설정 변경 시 rollout을 유도하는 장점이 있습니다. 반면 이름이 고정돼야 하는 외부 참조 구조에서는 불편할 수 있습니다. 애플리케이션이 설정 변경 때 자동 재배포돼야 하면 해시 유지가 유리하고, 외부 시스템이 이름을 직접 참조하면 팀 규칙을 더 신중히 잡아야 합니다.

### Q4. Helm과 Kustomize를 같이 쓸 때 충돌하지 않는가?

충돌보다 역할 분리가 더 중요합니다. 외부 플랫폼 설치는 Helm, 우리 앱 환경 차이는 Kustomize, 상태 동기화는 ArgoCD처럼 나누면 오히려 구조가 깔끔해집니다. 한 도구가 모든 문제를 푼다고 생각할 때 구조가 복잡해집니다.

### Q5. `kubectl apply -k`와 `kubectl kustomize`의 운영상 차이는?

`kubectl kustomize <overlay>`는 *렌더링만* 합니다. base와 overlay가 합성된 최종 매니페스트를 stdout으로 출력하고 클러스터에는 손대지 않습니다. PR 리뷰에서 "이 overlay를 적용하면 결과가 뭔가"를 보여 줄 때, 또는 CI에서 `diff`로 변경 영향을 비교할 때 이 명령이 쓰입니다.

`kubectl apply -k <overlay>`는 같은 렌더링 결과를 *클러스터에 적용*합니다. 실수로 prod overlay를 잘못 잡으면 즉시 반영되므로, 운영 흐름에서는 `kustomize`로 한 번 확인하고 `apply -k`로 적용하는 두 단계로 두는 편이 안전합니다. ArgoCD를 쓰는 환경이라면 `apply -k`를 거의 쓰지 않고 Git push가 적용 트리거가 됩니다.



## 7. 면접 대비 요약

### 한 줄 정의

Kustomize 는 템플릿 없이 base 원본에 overlay 로 환경별 차이만 덧씌우는 `kubectl` 내장 도구로, Helm 의 패키지 관리와 역할이 다릅니다.

### 핵심 포인트 3가지

1. base(공통) + overlay(환경 차이) 구조로 원본을 보존한 채 차이만 선언합니다.
2. `kubectl apply -k` 로 추가 도구 없이 적용, `kubectl kustomize` 로 미리보기합니다.
3. Helm=패키지 설치, Kustomize=환경 오버레이, ArgoCD=동기화로 역할이 갈립니다.

### 자주 묻는 질문

- **Q. Helm 과 Kustomize 중 무엇을 씁니까?** 대체재가 아니라 조합입니다. 외부 OSS 는 Helm, 우리 앱 환경 차이는 Kustomize.
- **Q. configMapGenerator 의 이름 해시는 왜 붙습니까?** 설정 변경 시 새 이름으로 rollout 을 유도하기 위함이며, 고정 참조가 필요하면 해시를 끕니다.
- **Q. 적용 전 무엇을 확인합니까?** `kubectl kustomize` 로 렌더링 결과(이름·라벨·이미지)를 먼저 봅니다.



## 관련 문서

> Helm 다음 단계와 GitOps 연결 지점을 함께 봅니다.

- [Helm 차트 작성](../helm/02-01.Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9E%91%EC%84%B1.md) — 템플릿 설계와 차트 작성
- [Application 관리하기 — 소스·대상·Helm·Kustomize 와 삭제·finalizer](../../book/argocd-up-and-running/04-01.Application%20%EA%B4%80%EB%A6%AC%ED%95%98%EA%B8%B0%20%E2%80%94%20%EC%86%8C%EC%8A%A4%C2%B7%EB%8C%80%EC%83%81%C2%B7Helm%C2%B7Kustomize%20%EC%99%80%20%EC%82%AD%EC%A0%9C%C2%B7finalizer.md) — Kustomize 소스를 GitOps 로 지속 반영
