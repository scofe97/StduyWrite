---
title: 07_devops/docs/helm — Helm 으로 쿠버네티스 매니페스트 관리
tags: [moc, iac, helm, official-docs]
status: final
related:
  - ../../README.md
  - ../../../_archive/08_cloud/kubernetes/README.md
updated: 2026-12-13
---

# 07_devops/docs/helm — Helm 으로 쿠버네티스 매니페스트 관리

---

> 인프라와 배포 설정을 코드로 적어 Git 에 두는 방식(IaC, Infrastructure as Code) 가운데 Helm 을 모으는 자리입니다. Helm 은 쿠버네티스 매니페스트를 코드로 다루는 도구입니다.

## 왜 코드로 적는가

> 환경마다 달라지는 값을 파일로 선언해 두어야 같은 결과를 다시 만들 수 있습니다.

손으로 `kubectl apply` 를 치거나 YAML 을 환경마다 복사해 고치면 무엇이 언제 바뀌었는지 남지 않고, 개발·운영 환경이 조금씩 어긋납니다. IaC 는 원하는 상태를 파일로 선언하고 Git 으로 검토·이력·재현을 맡기는 방식입니다. 같은 파일로 몇 번을 적용해도 같은 결과가 나와야 합니다.

쿠버네티스에서는 매니페스트(Deployment·Service 같은 리소스를 적은 YAML)가 그 선언입니다. 환경마다 이미지 태그·복제 수·도메인이 달라질 때 Helm 은 다음처럼 답합니다.

| 도구 | 환경 차이를 다루는 방법 | 결과물 |
|------|------------------------|--------|
| Helm | 템플릿에 빈칸을 두고 `values.yaml` 로 채운다 | 차트(버전이 붙은 패키지)와 릴리스 이력 |

Terraform 처럼 클라우드 자원(VPC·로드밸런서·DB)을 만드는 도구를 IaC 의 대표로 보는 쪽에서는 Helm·Kustomize 를 구성 관리 도구로 따로 부르기도 합니다.

다른 도구: 같은 문제를 템플릿 없이 푸는 방법은 [Kustomize](../kustomize/README.md) 에 있습니다.



## 문서 목록

> 번호 순서(01-01 → 04-03) 14편이 권장 읽기 순서입니다. 01장 입문·릴리스 → 02장 차트·검증 → 03장 고급·멀티 릴리스 → 04장 프로덕션 CRD·보안·마이그레이션 흐름으로 읽은 뒤 Kustomize 를 보면 두 길의 차이가 잘 보입니다.

| 문서 | 1차 자료 | 한 줄 소개 |
|------|----------|-----------|
| [Helm 아키텍처·도구 선택](01-01.Helm%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7%EB%8F%84%EA%B5%AC%20%EC%84%A0%ED%83%9D.md) | <https://helm.sh/docs/topics/architecture/> | Helm 의 6대 구성요소와 실행 흐름, 배포 도구 네 가지 비교, v2→v4 아키텍처 변화를 다룹니다. |
| [Helm 릴리스 운영](01-02.Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md) | <https://helm.sh/docs/> | Helm 릴리스와 리비전이 클러스터에 남는 모양을 이해하고, 배포가 막히거나 충돌할 때 원인을 찾아 풀 수 있습니다. |
| [Helm values와 렌더 검증](01-03.Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md) | <https://helm.sh/docs/chart_template_guide/values_files/> | values 병합 우선순위, client·server 렌더 검증, 배포된 값 조회와 업그레이드 플래그별 값 유지·초기화를 다룹니다. |
| [Helm values 스키마·Diff 검증](01-04.Helm%20values%20%EC%8A%A4%ED%82%A4%EB%A7%88%C2%B7Diff%20%EA%B2%80%EC%A6%9D.md) | <https://helm.sh/docs/topics/charts/#schema-files> | `values.schema.json` 으로 입력값 규칙 위반을 렌더 전에 차단하고, `helm template` 전후 출력을 `diff -u` 로 비교하는 절차를 다룹니다. |
| [Helm 차트 작성](02-01.Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9E%91%EC%84%B1.md) | <https://helm.sh/docs/chart_template_guide/> | 차트 폴더 구성부터 템플릿 언어, 헬퍼 재사용, ConfigMap 변경에 따른 파드 롤링, 변경 검증 순서까지 다룹니다. |
| [Helm 템플릿 값 검증](02-02.Helm%20%ED%85%9C%ED%94%8C%EB%A6%BF%20%EA%B0%92%20%EA%B2%80%EC%A6%9D.md) | <https://helm.sh/docs/howto/charts_tips_and_tricks/> | 잘못된 값을 렌더 단계에서 막는 `required`·`fail`, 헬퍼에 값을 여럿 넘기는 `dict`, 차트 파일을 읽는 `.Files` 의 동작과 함정을 다룹니다. |
| [Helm 렌더 테스트](02-03.Helm%20%EB%A0%8C%EB%8D%94%20%ED%85%8C%EC%8A%A4%ED%8A%B8.md) | <https://helm.sh/docs/helm/helm_template/> | 클러스터 없이 `helm template` 출력을 단언해 의도치 않은 매니페스트 변경을 막고, `helm lint`·`helm-unittest` 의 역할을 비교합니다. |
| [Helm Hook](03-01.Helm%20Hook.md) | <https://helm.sh/docs/topics/charts_hooks/> | 배포 작업의 순서 의존성을 Helm Hook 으로 제어하고 장애 상황에서 안전하게 복구하는 역량을 갖춥니다. |
| [Helm 차트 의존성과 저장소](03-02.Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9D%98%EC%A1%B4%EC%84%B1%EA%B3%BC%20%EC%A0%80%EC%9E%A5%EC%86%8C.md) | <https://helm.sh/docs/topics/charts/> | 원격 저장소 관리와 폐쇄망 차트 반입, OCI 배포 및 서브차트 의존성 제어 전 과정을 다룹니다. |
| [Helm 드리프트 진단·상태 비교](03-03.Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%C2%B7%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md) | <https://helm.sh/docs/helm/helm_get/> | 차트 수정과 클러스터 수동 변경을 명령 조합으로 갈라내고 어느 도구가 필드를 바꿨는지 근거를 모을 수 있습니다. |
| [Helmfile](03-04.Helmfile.md) | <https://helmfile.readthedocs.io/en/latest/> | 여러 릴리스를 묶은 `helmfile.yaml.gotmpl` 저장소를 읽고, 점검과 배포 명령을 안전하게 고를 수 있습니다. |
| [Helm CRD 생명주기 관리](04-01.Helm%20CRD%20%EC%83%9D%EB%AA%85%EC%A3%BC%EA%B8%B0%20%EA%B4%80%EB%A6%AC.md) | <https://helm.sh/docs/chart_best_practices/custom_resource_definitions/> | `crds/` 제약과 `templates/` 함정을 실측으로 확인하고, CR 데이터를 지키는 CRD 배포 4대 패턴과 스키마 버전 전환 절차를 다룹니다. |
| [Helm 보안·시크릿·차트 서명](04-02.Helm%20%EB%B3%B4%EC%95%88%C2%B7%EC%8B%9C%ED%81%AC%EB%A6%BF%C2%B7%EC%B0%A8%ED%8A%B8%20%EC%84%9C%EB%AA%85.md) | <https://helm.sh/docs/topics/provenance/> | 릴리스 Secret 이중 노출 경로를 진단하고, SOPS·외부 시크릿 경계, Provenance·Cosign 서명 검증, CI 최소 RBAC 설계를 다룹니다. |
| [Helm 리소스 편입·마이그레이션](04-03.Helm%20%EB%A6%AC%EC%86%8C%EC%8A%A4%20%ED%8E%B8%EC%9E%85%C2%B7%EB%A7%88%EC%9D%B4%EA%B7%B8%EB%A0%88%EC%9D%B4%EC%85%98.md) | <https://helm.sh/docs/helm/helm_install/> | 기존 `kubectl` 리소스의 무중단 편입(`--take-ownership`)과 불변 필드·폐기 API(`helm-mapkubeapis`)·1MiB 한계 복구 절차를 다룹니다. |

각 본문 끝의 `면접 질문` 과 `정답` 절로 스스로 점검합니다.

### 역할별 읽기 순서

- 차트 소비자: `01-01` → `01-02` → `01-03` → `03-03` (외부 차트 설치·업그레이드·드리프트 진단)
- 차트 제작자: 위 흐름 뒤 `02-01` → `02-02` → `02-03` → `03-01` → `03-02` (공통 차트 설계·단위 테스트·서브차트 의존성)
- 플랫폼·보안 담당자: `03-04` 와 `04-01` → `04-02` → `04-03` (멀티 릴리스·CRD 보호·시크릿·서명·무중단 전환)



## 사전 지식과 환경 확인

> 쿠버네티스 기본 리소스와 RBAC 개념을 전제로 하며, 01-02 편부터 로컬 Helm v4 환경과 클러스터 출력을 함께 확인합니다.

쿠버네티스 기본 개념이나 로컬 Helm 버전을 확인하지 않고 시작하면 템플릿·권한·플래그 오류를 해석하기 어렵습니다. 먼저 아래 다섯 가지를 점검합니다.

- Pod·Deployment: 컨테이너 실행 단위, 롤링 업데이트, `spec.selector` 불변성
- Service·Ingress: 라벨 셀렉터 트래픽 연결과 `clusterIP` 불변성
- ConfigMap·Secret: 설정·비밀값 주입, Secret 1MiB 한계와 base64 인코딩(암호화 아님)
- Namespace: 리소스 격리 경계와 Helm 릴리스 이름의 네임스페이스 스코프
- RBAC (Role·ClusterRole·ServiceAccount): `kubeconfig` 주체별 API 서버 권한 검사

실습 전 로컬 바이너리 버전과 캐시·플러그인 경로를 아래 명령으로 확인합니다.

```bash
# 1) Helm 메이저 버전 확인 (이 시리즈는 v4.1.4 기준)
helm version --short

# 2) 현재 kubeconfig 컨텍스트와 클라이언트 버전 확인
kubectl config current-context
kubectl version --client

# 3) Helm 드라이버·캐시·플러그인·레지스트리 경로 확인
helm env
```

`helm env` 에서는 네 가지 환경 변수를 확인합니다.

- `HELM_DRIVER`: 릴리스 이력 저장 백엔드(비어 있으면 기본 `secret`)
- `HELM_PLUGINS`: `helm-unittest`·`helm-diff`·`postrenderer/v1` 플러그인 디렉터리
- `HELM_REPOSITORY_CACHE`: 저장소 인덱스 캐시 경로(폐쇄망·CI 캐시 구성)
- `HELM_REGISTRY_CONFIG`: `helm registry login` OCI 레지스트리 인증 파일



## 관련 문서

> 이 폴더가 딛고 서거나 이어지는 이웃과 경계입니다.

- [07_devops MOC](../../README.md) — 대분류 지도와 로드맵 단계별 문서 수
- [Kustomize](../kustomize/Kustomize.md) — 템플릿 없는 패치·오버레이. 이 시리즈는 Helm `post-renderer` 결합 경계만 다룹니다
- [Blue/Green 무중단 전환과 아키텍처 결정 기록](../../book/aic_ai-infra-claude/05-02.Blue-Green%20%EB%AC%B4%EC%A4%91%EB%8B%A8%20%EC%A0%84%ED%99%98%EA%B3%BC%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%20%EA%B2%B0%EC%A0%95%20%EA%B8%B0%EB%A1%9D.md) · [점진적 배포 Canary와 claude-context](../../book/aic_ai-infra-claude/06-02.%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%20Canary%EC%99%80%20claude-context.md) — 여기서 만든 매니페스트를 클러스터에 어떤 순서와 비율로 내보낼지
- [Application 관리하기](../../book/argocd-up-and-running/04-01.Application%20%EA%B4%80%EB%A6%AC%ED%95%98%EA%B8%B0%20%E2%80%94%20%EC%86%8C%EC%8A%A4%C2%B7%EB%8C%80%EC%83%81%C2%B7Helm%C2%B7Kustomize%20%EC%99%80%20%EC%82%AD%EC%A0%9C%C2%B7finalizer.md) — Argo CD 의 Helm·Kustomize 렌더 방식. 이 시리즈는 `helm template` 렌더로 릴리스 Secret 이 안 생기는 경계만 짚습니다. GitOps 정본은 `07_devops/docs/gitops/` 입니다
- 컨테이너 이미지 서명·레지스트리(`07_devops/docs/artifact/`, `07_devops/docs/cmd/image/`) — 이 시리즈는 Helm 차트 Provenance 와 OCI 차트 서명·다이제스트 고정에 집중합니다
- [kubernetes MOC](../../../_archive/08_cloud/kubernetes/README.md) — 전체 대주제 지도. 이 시리즈는 Helm 릴리스 Secret 이중 노출과 PVC 잔존 동작만 다룹니다. 일반 본문은 `08_cloud/docs/kubernetes/`, `08_cloud/book/` 에 있습니다
