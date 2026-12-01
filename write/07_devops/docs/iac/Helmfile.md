---
title: Helmfile
tags: [kubernetes, helm, helmfile, iac, deployment]
status: draft
source:
  - https://helmfile.readthedocs.io/en/latest/
  - https://github.com/helmfile/helmfile/tree/v1.8.6
  - https://github.com/databus23/helm-diff
related:
  - Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md
  - Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md
  - Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9D%98%EC%A1%B4%EC%84%B1%EA%B3%BC%20%EC%A0%80%EC%9E%A5%EC%86%8C.md
  - Helm%20Hook.md
  - Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%EA%B3%BC%20%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md
  - Kustomize.md
updated: 2026-12-01
---

# Helmfile

---

> 여러 Helm 릴리스와 환경 구성을 선언 파일 하나로 묶어 관리하는 Helmfile 의 구조, 값 계층, 명령, hook 위험, 폐쇄망 운영을 다룹니다.

## 학습 목표와 범위

> 여러 릴리스를 묶은 `helmfile.yaml.gotmpl` 저장소를 읽고, 점검과 배포 명령을 안전하게 고를 수 있습니다.

1. `helmfile.yaml.gotmpl` 의 최상위 블록과 `.gotmpl` 렌더링 규칙을 보고 릴리스 구성을 해석할 수 있습니다.
2. 환경 파일, 공통 values, 앱별 values 가 합쳐져 `helm` 의 `-f` 인자로 넘어가는 순서를 추적할 수 있습니다.
3. `-l` 셀렉터와 `list`, `template`, `diff`, `apply`, `sync` 의 차이를 구분해 대상을 좁혀 실행할 수 있습니다.
4. 읽기 명령에서도 실행되는 hook 을 사전에 가려내고, 폐쇄망 환경의 제약과 `helmfile diff` 의 비교 범위를 설명할 수 있습니다.

기준은 Helmfile v1.8.6 이며 실행 출력 블록은 싣지 않았습니다. 2~5절의 YAML 예시와 4절의 명령, 7절의 비교 범위는 helm-diff 3.15.15 와 Helm v4.1.4 로 로컬 클러스터에서 실행해 확인했습니다.

실행할 때는 네임스페이스와 컨텍스트 이름을 실습용으로 바꾸고 예시가 가리키는 차트와 스크립트를 최소 형태로 만들었습니다. Helm 3 동작, OCI 로그인, 5절 이벤트 표의 일부 시점은 실행하지 않고 공식 문서와 Go 소스를 대조했습니다. Helmfile 은 내부에서 `helm` 바이너리를 호출해 동작하며 Helm 3 과 Helm 4 를 모두 지원합니다[^hf-run]. 버전마다 옵션이 갈리는 대목은 본문에서 함께 적습니다.



## 1. helmfile 이 푸는 문제

> 릴리스가 여럿이고 환경이 나뉘면 `helm upgrade` 명령을 셸 스크립트로 잇는 방식은 순서와 값 관리가 금방 어긋납니다.

서비스가 커지면 클러스터 하나에 앱과 미들웨어 Helm 릴리스가 십수 개씩 올라갑니다. 운영자가 `helm upgrade --install` 명령을 환경별로 복사해 두면 `-f` 파일 순서가 환경마다 조금씩 어긋납니다. 릴리스 사이의 의존 순서나 특정 릴리스만 골라 재배포하는 분기도 셸 스크립트에 계속 덧붙게 됩니다.

**Helmfile** 은 여러 Helm 릴리스의 차트, 버전, 환경별 values, 설치 순서를 선언 파일 하나에 묶는 도구입니다[^hf-index]. 실제 배포는 `helm` CLI 호출에 위임합니다. 선언 파일을 Git 으로 관리하므로 환경별 차이와 배포 대상이 코드 리뷰에 그대로 드러납니다.

| 비교 항목 | 수동 `helm` 스크립트 | Helmfile |
|---|---|---|
| 다중 릴리스 선언 | 명령줄을 셸 루프로 나열 | `releases` 목록에 선언적으로 기술 |
| 환경별 값 분기 | 환경마다 `-f` 경로를 직접 조립 | `-e <env>` 로 환경 값과 `.gotmpl` 자동 조합 |
| 릴리스 간 순서 | 스크립트 줄 순서에 의존 | `needs` 로 의존 그래프(DAG) 계산 후 병렬 실행 |
| 변경분만 선택 적용 | 매번 전체 `upgrade` 실행 | `apply` 가 `diff` 로 바뀐 릴리스만 `sync` |

Helmfile 은 Helm 을 대체하지 않고 `helm` 바이너리에 작업을 위임합니다[^hf-index]. 따라서 릴리스 Secret 저장 구조나 리비전 롤백 같은 릴리스 동작은 [Helm 릴리스 운영](Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md#1-릴리스와-리비전이-클러스터에-남는-모양)과 그대로 같습니다.



## 2. helmfile.yaml 구조

> Helmfile v1 은 `.gotmpl` 확장자 파일만 파일 전체를 Go 템플릿으로 먼저 렌더하고 `environments` 와 `releases` 블록을 `---` 로 나눕니다.

릴리스 수십 개를 파일 하나에 평면으로 늘여 놓으면 공통 설정이 반복되고 어느 환경에서 무엇이 켜지는지 읽기 어렵습니다. Helmfile 은 최상위 키로 저장소, 환경, 공통 조각, 릴리스 정의를 분리합니다.

### v1 의 .gotmpl 과 문서 분할 규칙

Helmfile v0 에서는 확장자가 `.yaml` 이어도 파일 안의 Go 템플릿 식을 자동으로 평가했습니다. 그래서 YAML 주석 안에 우연히 들어간 `{{ ... }}` 까지 렌더되어 파싱이 깨질 수 있었습니다[^hf-v1].

Helmfile v1 부터는 파일 이름이 `.gotmpl` 로 끝날 때만 YAML 파싱 전에 Go 템플릿으로 먼저 렌더합니다[^hf-loader]. 일반 `helmfile.yaml` 은 파일 전체를 Go 템플릿으로 먼저 렌더하지 않아 `range` 같은 블록 구문을 쓰면 파싱에 실패합니다. 다만 릴리스 필드 안의 템플릿 식은 이때도 평가될 수 있습니다. 예를 들어 라벨 값 `x{{ "y" | upper }}` 는 `list` 출력에서 `xY` 가 됩니다. 기존 v0 파일 이름을 바꾸지 않고 임시로 템플릿을 켜려면 환경 변수 `HELMFILE_RENDER_YAML=true` 를 줍니다[^hf-loader].

v1 에서는 같은 YAML 문서 조각 안에 `environments` 와 `releases` 를 함께 둘 수 없습니다. `.Values` 를 참조하지 않아도 오류가 납니다. 두 블록 사이를 `---` 구분선으로 나누어야 합니다[^hf-v1]. 그래야 먼저 `environments` 를 파싱해 `.Values` 를 채운 뒤 `releases` 를 렌더합니다.

### 주요 최상위 블록

아래 예시는 v1 규칙에 맞춰 최상위 블록 여섯 가지를 한 번에 보입니다. `bases`, `environments`, `repositories`, `templates`, `releases`, `helmfiles` 순서로 배치했습니다.

```yaml
# helmfile.yaml.gotmpl
# 공통 기본 설정을 외부 파일에서 먼저 불러옵니다
bases:
  - bases/defaults.yaml

# -e <환경> 으로 선택할 환경별 상태 값을 선언합니다
environments:
  staging:
    values:
      - values/environments/staging.yaml
  prod:
    values:
      - values/environments/prod.yaml
---
# 원격 차트 저장소 목록입니다 (로컬 차트만 쓰면 생략 가능)
repositories:
  - name: bitnami
    url: https://charts.bitnami.com/bitnami

# 여러 릴리스가 상속해 쓸 공통 템플릿입니다
templates:
  app-default:
    namespace: myapp
    values:
      - values/apps/{{ .Environment.Name }}/common.yaml.gotmpl
      - values/apps/{{ .Environment.Name }}/{{`{{ .Release.Name }}`}}.yaml.gotmpl

releases:
  - name: redis
    namespace: myapp
    chart: ./charts/redis
    version: 1.0.0
    installed: true

  - name: api
    chart: ./charts/api
    version: 2.1.0
    inherit:
      - template: app-default
    labels:
      tier: backend
    needs:
      - myapp/redis
    set:
      - name: image.pullPolicy
        value: IfNotPresent

# 팀이나 영역별로 쪼갠 하위 helmfile 을 묶어 실행합니다
helmfiles:
  - path: sub/monitoring/helmfile.yaml.gotmpl
```

`bases` 는 여러 helmfile 이 공유하는 `environments` 나 `helmDefaults` 를 먼저 합치는 블록입니다[^hf-values]. `templates` 는 반복되는 `namespace` 와 `values` 경로를 묶어 둡니다. 각 릴리스는 `inherit` 로 그 템플릿을 상속받습니다[^hf-writing]. `helmfiles` 는 저장소가 커졌을 때 하위 helmfile 여러 개를 한 진입점으로 엮는 용도입니다[^hf-releases].

`releases` 의 `needs` 는 설치와 삭제 순서를 정하는 의존 그래프(DAG)를 만듭니다. 위 예시에서 `api` 는 `myapp/redis` 가 먼저 설치된 뒤 배포되며 삭제할 때는 반대로 `api` 가 먼저 지워집니다[^hf-releases]. `installed: false` 로 둔 릴리스는 `apply` 나 `sync` 때 클러스터에 이미 있으면 제거합니다.

`templates` 안의 `{{ .Release.Name }}` 을 백틱으로 감싼 이유는 2단계 렌더링 때문입니다. 바깥 `helmfile.yaml.gotmpl` 을 렌더할 때 `.Environment.Name` 은 바로 치환됩니다. 반면 `.Release.Name` 은 각 릴리스가 템플릿을 상속하는 단계에서 평가됩니다[^hf-builtin].



## 3. 환경과 값 계층

> 환경 파일이 Helmfile 의 `.Values` 를 채우고, 각 `.gotmpl` 파일이 임시 YAML 로 렌더된 뒤 `helm` 의 `-f` 순서대로 덮어씁니다.

공통 파일과 앱별 파일이 합쳐지는 순서를 모르면 운영 환경의 `replicaCount` 가 의도하지 않은 값으로 덮입니다. 반대로 환경마다 설정 파일 전체를 복사해 두면 레지스트리 주소 같은 공통 값을 바꿀 때마다 누락이 생깁니다.

환경 파일이 주입한 상태 값이 공통·앱별 gotmpl 을 거쳐 임시 `-f` 파일로 Helm 에 넘어가는 흐름입니다.
![환경 값 주입과 -f 파일 순서에 따른 replicaCount 덮어쓰기 흐름](_assets/Helmfile.values-layers.svg)

위 도식은 세 레인이 값을 넘기는 과정을 보입니다. 맨 위 `ENV` 레인의 `prod.yaml` 이 `.Values` 에 `defaultReplicas: 2` 를 주입합니다. 가운데 `TMPL` 레인에서는 두 `.gotmpl` 파일이 임시 `-f #1` 과 `-f #2` 로 렌더됩니다. 맨 아래 `HELM` 레인의 `helm upgrade` 는 차트 기본값 `1` 위에 `-f #1` 과 `-f #2` 를 얹어 최종 `replicaCount: 3` 을 확정합니다.

### 환경 선택과 상태 값 객체

환경은 `-e <env>` (`--environment`) 플래그나 `HELMFILE_ENVIRONMENT` 환경 변수로 고릅니다. 생략하면 `default` 환경이 선택됩니다[^hf-env].

선택한 환경의 `environments.<env>.values` 에 적은 파일들은 Helmfile 의 **상태 값**(state values)으로 합쳐집니다. 템플릿 안에서 접근하는 내장 객체는 세 가지입니다[^hf-builtin].

- `.Environment.Name`: `-e` 로 고른 환경 이름 문자열입니다(예: `prod`).
- `.Values`: 선택한 환경의 상태 값 맵입니다.
- `.StateValues`: `.Values` 의 별칭입니다. 차트 템플릿의 Helm `.Values` 와 한 파일에 섞여 헷갈릴 때 구분용으로 씁니다[^hf-writing].

환경 파일에 키가 없을 때 `{{ .Values.defaultReplicas }}` 처럼 바로 읽으면 Helmfile 은 실수를 막으려고 렌더를 실패시킵니다. 기본값을 두려면 `{{ .Values | get "defaultReplicas" 1 }}` 처럼 `get` 함수를 씁니다[^hf-writing].

### 공통 파일과 앱별 파일이 합쳐지는 순서

환경 파일과 앱별 values 파일은 다음처럼 계층으로 나눌 수 있습니다.

```yaml
# values/environments/prod.yaml (환경 상태 값)
registry: registry.example.local
defaultReplicas: 2
```

```yaml
# values/apps/prod/common.yaml.gotmpl (공통 values -> -f #1)
image:
  registry: {{ .Values.registry }}
replicaCount: {{ .Values.defaultReplicas }}
```

```yaml
# values/apps/prod/api.yaml.gotmpl (앱별 values -> -f #2)
replicaCount: 3
image:
  repository: myapp/api
  tag: "1.4.0"
```

Helmfile 은 릴리스의 `values:` 목록을 위에서 아래로 읽습니다. `.gotmpl` 파일은 Go 템플릿으로 렌더해 임시 YAML 파일로 만듭니다. 일반 `.yaml` 파일은 내용을 렌더하지 않고 그대로 씁니다[^hf-tmpl]. 다만 이때도 `helm` 에 넘어가는 것은 원본 경로가 아니라 임시 파일 경로입니다[^hf-state-vals]. 이어서 이 파일들을 목록 순서대로 `helm` 명령의 `--values` (`-f`) 플래그에 넘깁니다[^hf-state-vals].

따라서 최종 우선순위는 낮은 쪽에서 높은 쪽으로 다음과 같습니다.

1. 차트 안의 기본 `values.yaml`
2. 릴리스 `values:` 목록의 앞 파일(예: `common.yaml.gotmpl`)
3. 릴리스 `values:` 목록의 뒤 파일(예: `api.yaml.gotmpl`)
4. 릴리스 `set:` 블록과 CLI 의 `--set`

목록에서 `common.yaml.gotmpl` 을 앱별 파일보다 뒤에 두면 공통 파일이 앱별 설정을 덮어쓰므로 배치 순서를 꼭 확인합니다. `helm` 에 넘어간 뒤 맵이 키 단위로 합쳐지고 리스트가 통째로 대체되는 규칙은 [Helm values와 렌더 검증](Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md#2-values-우선순위와-덮어쓰기-규칙)과 [환경별 파일 분리와 값 설계](Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md#3-환경별-파일-분리와-값-설계)를 따릅니다.



## 4. 고르기와 명령

> 운영 환경에서는 `-l` 셀렉터로 대상 릴리스를 좁힌 뒤 `list`, `diff`, `apply` 순으로 확인하고 적용합니다.

릴리스가 20개 들어 있는 저장소에서 셀렉터 없이 `helmfile apply` 를 치면 의도하지 않은 미들웨어까지 한꺼번에 변경될 수 있습니다. 특히 `apply` 와 `sync` 의 차이를 헷갈리면 변경이 없는 릴리스에도 불필요한 리비전이 쌓입니다.

### 셀렉터로 대상 좁히기

`-l` (`--selector`) 플래그는 라벨 조건에 맞는 릴리스만 고릅니다. 모든 릴리스는 별도 라벨을 적지 않아도 `name=<릴리스명>` 라벨을 자동으로 가집니다[^hf-cli].

- 쉼표(`,`)로 이은 조건은 AND 입니다(예: `-l tier=backend,name!=worker`).
- `-l` 플래그를 여러 번 주면 OR 로 합쳐집니다(예: `-l name=api -l name=web`).

`-l` 셀렉터를 쓰면 `needs` 에 적은 의존 릴리스는 기본으로 제외됩니다(`--skip-needs` 의 기본값이 `true`)[^hf-releases]. 의존 릴리스까지 함께 다루려면 `--include-needs` 나 전이 의존까지 포함하는 `--include-transitive-needs` 를 명시합니다.

### 핵심 하위 명령 비교

| 명령 | 내부 동작 | 클러스터 변경 | 쓰는 때 |
|---|---|---|---|
| `list` | 선언 파일의 릴리스 목록 출력 | 안 함 | `-l` 셀렉터가 의도한 대상만 고르는지 확인 |
| `template` | `helm template` 으로 매니페스트 렌더 | 안 함 | 클러스터 접속 없이 최종 YAML 검증 |
| `diff` | `helm diff upgrade` 로 변경분 미리보기 | 안 함 | 배포 전 바뀔 필드 검토 |
| `apply` | `diff` 실행 후 변경이 있는 릴리스만 `sync` | 변경분만 | 일반 운영 배포의 기본 명령 |
| `sync` | 변경 여부와 무관하게 `helm upgrade --install` | 전체 대상 | `helm-diff` 없이 강제 동기화할 때 |
| `destroy` | 대상 릴리스 전체 제거(`helm uninstall`) | 삭제 | 실습 환경이나 스택 통째 정리 |

`apply` 와 `sync` 의 가장 큰 차이는 `diff` 단계의 유무입니다. `apply` 는 `helm-diff` 로 차이가 잡힌 릴리스만 업그레이드합니다[^hf-cli]. 반면 `sync` 는 차이가 없어도 선택된 모든 릴리스에 `helm upgrade --install` 을 실행해 새 리비전을 올립니다.

```bash
# 셀렉터가 api 릴리스 1개만 고르는지 확인합니다
#   -e            대상 환경 이름
#   -l            라벨 셀렉터로 릴리스 범위 제한
#   --skip-charts 차트 준비와 전역 prepare hook 실행을 건너뜀
helmfile -e prod \
  -l name=api \
  list --skip-charts

# 클러스터에 접속하지 않고 최종 매니페스트를 로컬에서 렌더합니다
helmfile -e prod \
  -l name=api \
  template --skip-deps

# 바뀔 리소스를 Secret 본문 없이 앞뒤 2줄 문맥으로 미리 봅니다
#   --skip-deps        repo 갱신과 dependency build 생략
#   --suppress-secrets Secret 의 변경 본문을 통째로 숨김
#   --context          변경 줄 앞뒤 출력 줄 수
helmfile -e prod \
  -l name=api \
  diff \
  --skip-deps \
  --suppress-secrets \
  --context 2

# 변경이 있는 릴리스만 직렬(concurrency 1)로 적용합니다
#   --concurrency  동시에 실행할 helm 프로세스 상한 (기본 0=무제한)
helmfile -e prod \
  -l name=api \
  apply \
  --skip-deps \
  --suppress-secrets \
  --concurrency 1

# diff 없이 강제로 upgrade --install 을 실행합니다
helmfile -e prod \
  -l name=api \
  sync \
  --skip-deps \
  --kube-context prod-cluster

# 대상 릴리스를 삭제합니다(네임스페이스는 남습니다)
helmfile -e staging \
  -l name=api \
  destroy --interactive
```

### 운영에서 자주 쓰는 플래그와 Helm 버전 차이

`--concurrency` 의 기본값은 `0`(무제한)입니다[^hf-diff-flags]. 릴리스 여러 개를 한 번에 올릴 때 API 서버 부하나 로그 뒤섞임을 막으려면 `--concurrency 1` 로 직렬 실행합니다.

Secret 값은 옵션을 주지 않아도 `helm-diff` 가 `-------- # (7 bytes)` 같은 길이 표시로 가립니다[^helm-diff]. `--suppress-secrets` 의 기본값은 `false` 입니다[^hf-diff-flags]. 이 플래그를 붙이면 Secret 의 변경 본문이 통째로 숨습니다. 그 자리에는 `Changes suppressed on sensitive content of type Secret` 만 남습니다. 평문은 `helm-diff` 에 `--show-secrets` 를 넘길 때 찍히므로 터미널과 CI 에서는 이 옵션을 쓰지 않습니다.

`--kube-context` 는 현재 kubeconfig 의 기본 컨텍스트 대신 지정한 클러스터로 대상을 고정합니다.

Helmfile 은 내부에서 `helm` 을 호출하므로 릴리스 옵션이 설치된 Helm 버전과 맞물립니다. Helm 3 에서는 실패 시 자동 롤백에 `atomic: true`(`--atomic`)를 씁니다. Helm 4 에서는 `--atomic` 이 deprecated 되어 `--rollback-on-failure` 로 바뀌었습니다.

기존 설정은 고치지 않아도 됩니다. Helm 4 에서 `atomic: true` 를 두면 Helmfile 이 `--rollback-on-failure` 를 대신 넘깁니다[^hf-atomic]. 새 키 `rollbackOnFailure: true` 는 Helm 4 전용이며 `atomic: true` 와 함께 켜면 오류가 납니다[^hf-atomic].

Helmfile v1.8.6 의 `apply`·`sync`·`diff` 에는 Helm 4 전용 `--server-side` 플래그도 추가돼 있습니다[^hf-apply-flags]. 값은 `true`, `false`, `auto` 중 하나입니다.



## 5. hooks 와 events

> 전역 `prepare`·`cleanup` 과 릴리스별 `prepare`·`cleanup` hook 은 `diff` 나 `template` 같은 읽기 명령에서도 실행됩니다.

읽기 전용이라 생각한 `helmfile diff` 를 돌렸는데 hook 의 셸 스크립트가 파일이나 클러스터 상태를 바꿀 수 있습니다. Helmfile hook 은 클러스터 안에서 파드로 도는 [Helm Hook](Helm%20Hook.md#1-배포-앞뒤에-먼저-끝나야-하는-일이-있을-때)과 다릅니다. Helmfile 을 실행하는 **로컬 호스트**에서 `command` 와 `args` 또는 `kubectlApply` 를 직접 실행합니다[^hf-hooks].

### 이벤트 종류와 실행 시점

| 이벤트 | 범위 | 실행 시점 | 읽기 명령(`diff`·`template`) 실행 여부 |
|---|---|---|---|
| `prepare` | 전역·릴리스 | 전역은 명령 시작 직후, 릴리스는 차트 준비 시점 | 실행됨 (`list` 는 전역만 실행) |
| `preapply` | 릴리스 | `apply` 에서 변경이 잡혀 반영하기 직전 | 안 됨 |
| `presync` | 릴리스 | `sync`·`apply` 로 릴리스를 설치·업그레이드하기 직전 | 안 됨 |
| `preuninstall` | 릴리스 | 릴리스 제거 직전(`apply`·`sync`·`destroy`) | 안 됨 |
| `postuninstall` | 릴리스 | 릴리스 제거 성공 직후 | 안 됨 |
| `postsync` | 릴리스 | `sync`·`apply` 직후(실패해도 실행, `.Event.Error` 전달) | 안 됨 |
| `cleanup` | 전역·릴리스 | `prepare` 가 돈 뒤 처리 종료 시점 | 실행됨 (`list` 는 전역만 실행) |

소스에서 확인한 전역 hook 경로는 다음과 같습니다. `diff`, `template`, `lint`, `list`, `apply`, `sync`, `destroy` 는 모두 `WithPreparedCharts` 를 탑니다[^hf-app-hooks]. 이 함수는 시작 시 `TriggerGlobalPrepareEvent` 를, 종료 시 `TriggerGlobalCleanupEvent` 를 부릅니다[^hf-run-hooks].

따라서 최상위 전역 `prepare`·`cleanup` hook 은 `helmfile list` 에서도 돕니다. 단 `helmfile list --skip-charts` 는 `WithPreparedCharts` 를 건너뛰어 전역 hook 을 실행하지 않습니다[^hf-app-hooks].

릴리스별 `prepare` hook 은 `prepareChartForRelease` 안에서 실행됩니다[^hf-state-prepare]. `list` 와 `write-values` 는 `commandsSkipChartPrep` 목록에 있어 차트 준비와 릴리스 `prepare` 를 건너뜁니다[^hf-run-hooks]. 반면 `diff`, `template`, `lint` 는 차트를 준비합니다. 그래서 셀렉터에 걸린 릴리스의 `prepare` 와 `cleanup` hook 이 모두 실행됩니다.

### 실행 전 점검과 차단 방법

```yaml
# helmfile.yaml.gotmpl 안의 전역 hook 과 릴리스 hook 예시
hooks:
  - events: ["prepare"]
    showlogs: true
    command: "./scripts/check-env.sh"
    args: ["{{ .Environment.Name }}", "{{`{{ .HelmfileCommand }}`}}"]

releases:
  - name: api
    namespace: myapp
    chart: ./charts/api
    hooks:
      - events: ["presync"]
        showlogs: true
        command: "./scripts/pre-migrate.sh"
        args: ["{{`{{ .Release.Namespace }}`}}"]
```

`.HelmfileCommand` 와 `.Release.Namespace` 는 파일을 처음 렌더할 때는 값이 없습니다. 그래서 백틱으로 감싸 hook 실행 시점까지 평가를 미룹니다[^hf-hooks]. 감싸지 않으면 `can't evaluate field HelmfileCommand` 같은 파싱 오류로 명령이 시작되지 않습니다.

처음 보는 저장소에서 hook 을 읽지 않고 `list` 나 `diff` 를 치면 등록된 명령이 그대로 실행될 수 있습니다. 그래서 선언 파일과 하위 파일의 hook 부터 읽습니다.

```bash
# 선언 파일에서 hook 과 하위 포함 파일 위치를 찾습니다
grep -nE '^[[:space:]]*(-[[:space:]]+)?(hooks|events|command|kubectlApply|bases|helmfiles):' helmfile.yaml.gotmpl

# hook 이 걸리면 실행하지 않고 명령을 실패시킵니다(건너뛰는 옵션이 아닙니다)
HELMFILE_DISABLE_HOOKS=true helmfile -e prod -l name=api list
```

`bases` 나 `helmfiles` 로 불러오는 파일에 hook 이 숨어 있을 수 있으므로 포함 경로를 따라가며 함께 읽습니다. hook 이 호출하는 외부 스크립트 파일 본문까지 확인해 클러스터나 작업 호스트 상태를 바꾸는지 판정합니다.

환경 변수 `HELMFILE_DISABLE_HOOKS=true` 는 hook 만 빼고 명령을 이어 가는 옵션이 아닙니다. 실행하려던 자리에 hook 설정이 있으면 `HELMFILE_DISABLE_HOOKS is active, hooks are disabled` 오류로 명령이 실패합니다[^hf-bus]. 어느 이벤트에 등록했는지는 가리지 않습니다. 릴리스에 `presync` 하나만 있어도 평소 이 hook 을 실행하지 않는 `diff` 와 `template` 이 실패합니다. 같은 조건에서 `list` 는 통과했습니다.

따라서 이 변수는 hook 이 몰래 실행되지 않게 하는 안전장치입니다. hook 이 있는 저장소의 변경분을 확인하는 수단으로는 쓸 수 없습니다. 

한편 `.gotmpl` 파일 안의 `exec` 와 `envExec` 템플릿 함수는 hook 과 별개로 YAML 렌더링 시점에 셸 명령을 실행합니다. 이를 막으려면 `HELMFILE_DISABLE_INSECURE_TEMPLATE_FUNCTIONS=true` 를 씁니다[^hf-tmpl].



## 6. 폐쇄망에서 helmfile 쓰기

> 폐쇄망에서는 `helmfile` 바이너리와 `helm-diff` 플러그인을 오프라인으로 반입하고 로컬 차트 경로에 `--skip-deps` 를 붙여 외부 통신을 끊습니다.

인터넷이 막힌 호스트에서 `helmfile diff` 나 `apply` 를 그대로 치면 외부 통신을 시도하다 타임아웃으로 실패합니다. 시작 단계의 `helm repo update` 나 원격 차트 다운로드가 막히기 때문입니다. `helm-diff` 플러그인이 빠져 있으면 `diff` 와 `apply` 자체가 실행되지 않습니다.

### 바이너리와 helm-diff 플러그인 반입

폐쇄망 작업 호스트에는 세 가지 도구가 짝으로 들어가 있어야 합니다. `helm`, `helmfile`, 그리고 `helm-diff` 플러그인입니다.

`helm-diff` 의 반입 절차는 Helm 3 와 Helm 4 가 다릅니다. 명령은 [드리프트 진단 편의 폐쇄망 오프라인 반입 절차](Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%EA%B3%BC%20%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md#폐쇄망-오프라인-반입-절차)를 따릅니다. Helm 3 에서는 압축을 푼 `diff/` 폴더를 설치합니다. Helm 4 에서는 버전이 붙은 `.tgz` 와 `.prov` 파일, 공개키 링으로 서명을 검증해 설치합니다[^helm-diff].

Helm 4 에서도 `helm plugin install ./diff` 는 성공하지만 개발 모드로 설치됩니다. 플러그인 폴더에는 풀어 둔 `diff/` 를 가리키는 symlink 만 생깁니다. 그 폴더를 옮기자 `helm diff` 가 `unknown command "diff"` 로 실패했습니다. 이 방식으로 설치했다면 풀어 둔 폴더를 지우거나 옮기지 않습니다.

```bash
# 작업 호스트의 도구 버전과 diff 플러그인 등록 여부를 확인합니다
helm version --short
helmfile --version
helm plugin list
```

차트 아카이브(`.tgz`)와 컨테이너 이미지를 폐쇄망에 반입하는 절차는 [Helm 차트 의존성과 저장소](Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9D%98%EC%A1%B4%EC%84%B1%EA%B3%BC%20%EC%A0%80%EC%9E%A5%EC%86%8C.md#3-폐쇄망-환경-차트와-이미지-반입)에서 다룹니다.

### 로컬 차트 경로와 --skip-deps

폐쇄망용 `helmfile.yaml.gotmpl` 에서는 원격 `repositories:` 항목을 뺍니다. 대신 릴리스의 `chart:` 를 `./charts/api` 같은 로컬 디렉터리나 `.tgz` 경로로 지정합니다. 로컬 차트의 서브차트도 `charts/` 아래에 미리 내려받아 둡니다.

실행할 때는 `--skip-deps` 를 붙입니다. 이 플래그는 `helm repo update` 와 `helm dependency build` 를 모두 건너뛰게 합니다[^hf-run-hooks]. 다만 OCI 레지스트리 자격증명이 설정돼 있으면 차트 준비 단계에서 OCI 로그인을 시도할 수 있습니다[^hf-run-hooks]. 순수 폐쇄망에서는 로컬 경로를 쓰는 편이 안전합니다.

### 배포 래퍼 스크립트 먼저 읽기

저장소에 따라서는 `helmfile` 명령을 직접 치지 않고 루트의 `deploy.sh` 같은 래퍼 스크립트로 감싸 쓸 수 있습니다. 래퍼는 인자를 잘못 넘겨도 확인 질문 없이 전체 릴리스에 `apply` 를 돌려 버릴 수 있으므로 실행 전에 반드시 본문을 읽습니다.

```bash
# 래퍼 스크립트 본문에서 helmfile 호출 줄과 플래그를 확인합니다
cat deploy.sh
```

래퍼를 읽을 때는 네 가지를 확인합니다.

- 셀렉터 전달: 두 번째 인자 등이 실제로 `-l` 플래그로 넘어가는지, 빈 인자일 때 전체 배포로 번지지 않는지 봅니다.
- 동시성 제한: `--concurrency 1` 처럼 직렬 실행을 강제하는지, 기본 무제한(`0`)으로 두는지 확인합니다.
- 오프라인과 비밀값 플래그: `--skip-deps` 가 있는지, `--show-secrets` 가 섞여 있지 않은지 봅니다.
- 환경 변수 덮어쓰기: 스크립트 안에서 `KUBECONFIG`, `HELMFILE_ENVIRONMENT`, `HELM_BINARY` 를 따로 바꾸는지 확인합니다.

래퍼 동작이 불분명하거나 확인 없이 `apply` 를 호출하면 래퍼를 쓰지 않습니다. 대신 `helmfile -e <env> -l name=<앱> diff --skip-deps --suppress-secrets` 를 직접 실행해 결과를 먼저 확인합니다.



## 7. 이미 배포된 것과 선언 비교하기

> 기본 옵션의 `helmfile diff` 는 새 렌더 결과를 Helm 릴리스 Secret 기록과 비교하므로 클러스터 라이브 리소스의 수동 변경은 잡지 못합니다.

`helmfile diff` 를 기본 옵션으로 돌렸을 때 변경 없음이 나왔다고 해서 실제 파드의 이미지나 복제본 수가 선언 파일과 같다는 보장은 없습니다. 누군가 `kubectl scale` 이나 `kubectl set image` 로 클러스터를 직접 고쳤다면 Helm 릴리스 기록은 바뀌지 않았기 때문입니다.

### list 와 diff 가 실제로 보는 대상

`helmfile list` 는 **선언 파일에 정의된 릴리스 목록**을 출력합니다[^hf-cli]. 클러스터 설치 상태는 이 출력의 대상이 아니므로 `helm list -A` 로 따로 봅니다. Helm 4 의 `helm list` 는 기본으로 모든 상태의 릴리스를 보여 주며 `-a` 를 주면 `unknown shorthand flag` 오류가 납니다. Helm 3 에서는 모든 상태를 보려고 `-a` 를 붙입니다.

`helmfile diff` 는 내부에서 `helm diff upgrade --allow-unreleased` 를 실행합니다[^hf-exec-diff]. `helm-diff` 플러그인은 새 렌더 결과를 최신 `deployed` 릴리스 Secret(`sh.helm.release.v1.*`)의 매니페스트와 비교합니다[^helm-diff].

| 비교 축 | `helmfile list` | `helmfile diff` |
|---|---|---|
| 왼쪽 기준 | 선언 파일(`helmfile.yaml.gotmpl`) | 최신 `deployed` 릴리스 Secret 기록 |
| 오른쪽 기준 | 없음(목록 출력) | 현재 선언 파일의 `helm template` 결과 |
| 라이브 수동 변경 감지(기본값) | 못 함 | 못 함 |

따라서 `helmfile diff` 는 "지금 파일로 배포하면 이전 Helm 배포 기록 대비 무엇이 바뀌는가"를 보여 주는 도구입니다.

차트가 선언한 필드를 직접 고친 수동 변경(drift)까지 `diff` 에 넣으려면 `--diff-args '--three-way-merge'` 를 넘깁니다. ConfigMap 의 `replicaCount` 를 `"7"` 로 직접 patch 한 실습에서 기본 `diff` 는 `No affected releases` 였습니다. 이 옵션을 붙이자 `"7"` 이 `"3"` 으로 되돌아가는 차이가 나왔습니다. 옵션의 비교 방식은 [드리프트 진단 편의 라이브 비교 옵션](Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%EA%B3%BC%20%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md#주요-명령과-라이브-비교-옵션)에 있습니다.

다만 차트가 선언하지 않은 필드를 라이브에 추가만 한 변경은 이 옵션으로도 보이지 않습니다. 같은 ConfigMap 에 `manualOnly` 키를 추가했을 때 이 옵션을 붙여도 `No affected releases` 였습니다. 추가 전용 변경은 [드리프트 진단 편 3절](Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%EA%B3%BC%20%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md#kubectl-diff-가-놓치는-추가-필드)의 `managedFields` 와 정규화 비교로 따로 확인합니다.

선언 파일, 릴리스 기록, 클러스터 라이브 상태를 쌍으로 맞대어 확인하는 상세 절차는 [Helm 드리프트 진단과 상태 비교](Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%EA%B3%BC%20%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md#1-세-가지-상태와-쌍별-비교)에서 다룹니다.

```bash
# 선언 파일 렌더 결과와 최신 릴리스 기록의 차이를 확인합니다
helmfile -e prod \
  -l name=api \
  diff \
  --skip-deps \
  --suppress-secrets \
  --context 2
```

위 명령에서 `-` 와 `+` 로 찍히는 줄은 모두 설명할 수 있어야 합니다. `--suppress-secrets` 는 가려진 값까지 포함해 Secret 의 변경 본문을 통째로 숨깁니다. `--context 2` 는 변경 줄 앞뒤 2줄만 남겨 긴 매니페스트에서 핵심만 읽게 해 줍니다.



## 결정 치트시트

> 상황별로 고를 Helmfile 명령과 플래그를 모았습니다.

| 상황 | 선택 | 이유 (본문 절) |
|---|---|---|
| Go 템플릿을 쓰는 선언 파일 이름 | `helmfile.yaml.gotmpl` | v1 은 `.gotmpl` 파일만 파일 전체를 선렌더 (2절) |
| `environments` 와 `releases` 를 한 파일에 둘 때 | 사이에 `---` 구분선 배치 | v1 은 문서 분할 필수 (2절) |
| 대상 릴리스 1개만 골라 확인 | `-l name=<앱>` | 라벨 없이 실행하면 전체 릴리스에 영향 (4절) |
| 선택 릴리스의 `needs` 까지 함께 실행 | `--include-needs` | `-l` 사용 시 `--skip-needs` 기본이 `true` (4절) |
| 변경된 릴리스만 배포 | `helmfile apply` | `diff` 결과가 있는 릴리스만 `sync` (4절) |
| 변경 없어도 강제 재적용 | `helmfile sync` | `helm-diff` 없이 `upgrade --install` 실행 (4절) |
| hook 이 실행될 상황이면 명령 실패시키기 | `HELMFILE_DISABLE_HOOKS=true` | hook 을 건너뛰지 않으며 `presync` 만 있어도 `diff`·`template` 실패 (5절) |
| 전역 hook 없이 선언 목록만 조회 | `helmfile list --skip-charts` | `WithPreparedCharts` 를 건너뜀 (5절) |
| 폐쇄망에서 네트워크 호출 차단 | `--skip-deps` 와 로컬 차트 경로 | `repo update` 와 `dependency build` 생략 (6절) |
| 로그에 Secret 변경 본문도 남기지 않기 | `--suppress-secrets` | 기본도 값은 가림. 평문은 `--show-secrets` 때 출력 (4·7절) |



## 실무 적용 포인트

> 처음 접하는 Helmfile 저장소에서는 명령을 치기 전에 hook 과 래퍼를 먼저 읽고 `-l name=<앱>` 으로 대상을 1개씩 좁힙니다.

### 한 가지 실행

작업 호스트에 들어가면 `diff` 나 `apply` 를 바로 실행하지 않습니다. 먼저 `grep` 으로 `hooks`·`bases`·`helmfiles` 를 훑습니다. 이어서 `helmfile -e <env> -l name=<앱> list --skip-charts` 로 대상이 1개인지 확인하는 순서를 습관으로 둡니다.

### 사용하는 상황

- 여러 마이크로서비스와 미들웨어 Helm 차트를 개발·스테이징·운영 환경별로 일관되게 배포할 때
- 공통 values 와 앱별 values 를 환경 상태 값(`.Values`)으로 조합해 중복을 줄일 때
- 폐쇄망 고객사 배포 저장소의 구조를 읽고 특정 앱 1개만 안전하게 변경·검증할 때

### 주의할 점

- 라벨 셀렉터(`-l`) 없이 `helmfile apply` 나 `diff` 를 실행하지 않습니다. 조회라도 전역·릴리스별 `prepare` hook 이 돌 수 있습니다.
- `common.yaml.gotmpl` 과 앱별 파일의 순서를 뒤집으면 공통 값이 앱별 설정을 덮어씁니다.
- 기본 옵션의 `helmfile diff` 에 차이가 없다고 라이브 파드가 파일과 같다는 뜻은 아닙니다. 라이브 drift 는 클러스터 리소스와 따로 대조해야 합니다.
- 래퍼 스크립트(`deploy.sh`)를 본문 확인 없이 실행하지 않습니다. `-l` 전달 방식과 `--concurrency`·`--skip-deps` 설정을 먼저 읽습니다.



## 면접 질문

> 답은 아래 정답 절에 모았습니다. 먼저 자답한 뒤 확인합니다.

1. Helmfile v1 에서 `helmfile.yaml` 대신 `helmfile.yaml.gotmpl` 확장자를 쓰고 `environments` 와 `releases` 사이에 `---` 를 두는 이유는 무엇입니까?
2. `helmfile apply` 와 `helmfile sync` 는 내부 동작과 리비전 생성 관점에서 어떻게 다릅니까?
3. `helmfile diff` 나 `helmfile list` 같은 읽기 전용 명령을 실행할 때 주의해야 할 hook 위험과 예방 방법은 무엇입니까?
4. 기본 옵션의 `helmfile diff` 결과가 변경 없음으로 나왔는데도 실제 운영 파드의 이미지가 선언 파일과 다를 수 있는 이유는 무엇입니까?



## 정답 (자답 후 펼치기)

> 위 질문 4개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — v1 .gotmpl 과 문서 분할

Helmfile v0 에서는 일반 `.yaml` 파일도 모두 Go 템플릿으로 평가해 주석 안의 중괄호 표현식까지 렌더되어 오류가 날 수 있었습니다. 그래서 v1 부터는 `.gotmpl` 확장자가 붙은 파일만 파일 전체를 Go 템플릿으로 먼저 렌더합니다. 일반 `.yaml` 은 이 선렌더를 거치지 않지만 릴리스 필드의 템플릿 식은 평가될 수 있습니다. 또한 `environments` 와 `releases` 를 한 블록에 두면 상태 값을 먼저 읽고 다시 템플릿을 돌리는 이중 렌더링이 필요했으므로, `---` 로 두 문서를 나누어 환경 파싱과 릴리스 렌더링 순서를 명확히 갈랐습니다.

### 정답 2 — apply 와 sync 의 차이

`helmfile apply` 는 먼저 `helm-diff` 플러그인으로 각 릴리스의 변경 사항을 계산한 뒤 차이가 있는 릴리스에만 `helm upgrade --install` 을 실행합니다. 반면 `helmfile sync` 는 `diff` 단계를 거치지 않고 선택된 모든 릴리스에 무조건 `helm upgrade --install` 을 호출합니다. 따라서 변경이 없는 릴리스에도 불필요한 리비전이 쌓이는 것을 막으려면 일상 운영에서는 `apply` 를 쓰고, `helm-diff` 가 없거나 강제 재적용이 필요할 때만 `sync` 를 고릅니다.

### 정답 3 — 읽기 명령에서의 hook 실행 위험과 예방

Helmfile 의 전역 `prepare`·`cleanup` hook 은 `WithPreparedCharts` 경로를 타는 `list`, `template`, `diff` 에서도 실행됩니다. 릴리스별 `prepare`·`cleanup` hook 역시 차트 준비를 수행하는 `template` 과 `diff` 에서 실행됩니다.

따라서 점검 전에 `helmfile.yaml.gotmpl` 과 `bases`·`helmfiles` 에 선언된 hook 의 `command` 와 외부 스크립트를 먼저 읽어야 합니다. hook 이 실행되느니 명령이 실패하는 편이 낫다면 `HELMFILE_DISABLE_HOOKS=true` 를 켭니다. 이 변수는 hook 을 건너뛰지 않으므로 릴리스에 `presync` 만 있어도 `diff` 와 `template` 이 실패합니다. 전역 hook 없이 목록만 확인할 때는 `helmfile list --skip-charts` 를 씁니다.

### 정답 4 — helmfile diff 의 비교 한계

`helmfile diff` 는 내부에서 `helm diff upgrade --allow-unreleased` 를 호출합니다. 기본 옵션의 `helm-diff` 플러그인은 선언 파일의 새 렌더 결과를 최신 `deployed` Helm 릴리스 Secret(`sh.helm.release.v1.*`) 기록과 비교하며 클러스터의 라이브 리소스는 보지 않습니다.

누군가 `kubectl set image` 나 `kubectl scale` 로 클러스터를 직접 고치면 릴리스 Secret 은 바뀌지 않으므로 `helmfile diff` 는 변경이 없다고 보고합니다. 차트가 선언한 필드의 라이브 변경까지 비교하려면 `--diff-args '--three-way-merge'` 를 넘깁니다. 다만 차트에 없는 필드를 추가만 한 변경은 이 옵션으로도 잡히지 않으므로 `managedFields` 나 정규화 비교로 따로 확인합니다.



## 참고 자료

[^hf-index]: Helmfile Documentation. "About Helmfile". <https://helmfile.readthedocs.io/en/latest/>. 원문: "Helmfile is a declarative spec for deploying helm charts." "To avoid upgrades for each iteration of `helm`, the `helmfile` executable delegates to `helm`".
[^hf-v1]: Helmfile v1.8.6 문서 `docs/proposals/towards-1.0.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/proposals/towards-1.0.md>. 원문: "Forbid the use of `environments` and `releases` within a single helmfile.yaml.gotmpl part", "Force `.gotmpl` file extension for `helmfile.yaml`".
[^hf-loader]: Helmfile v1.8.6 소스 `pkg/app/desired_state_file_loader.go` 291줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/app/desired_state_file_loader.go#L291>. 원문: `shouldRender := filepath.Ext(filename) == ".gotmpl" || os.Getenv(envvar.RenderYaml) == "true"`.
[^hf-run]: Helmfile v1.8.6 소스 `pkg/app/run.go` 32줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/app/run.go#L32>. 원문: `if !helm.IsHelm3() && !helm.IsHelm4() { return nil, fmt.Errorf("helmfile requires helm 3.x or 4.x") }`.
[^hf-values]: Helmfile v1.8.6 문서 `docs/values-and-merging.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/values-and-merging.md>. `bases`, root `values`, environment `values`·`secrets`, CLI overrides 병합 순서를 정의합니다.
[^hf-writing]: Helmfile v1.8.6 문서 `docs/writing-helmfile.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/writing-helmfile.md>. `.StateValues` 별칭, `get` 기본값 처리, `templates` 와 `inherit` 패턴을 설명합니다.
[^hf-releases]: Helmfile v1.8.6 문서 `docs/releases.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/releases.md>. `needs` DAG 순서, `--skip-needs`(기본 `true`)·`--include-needs`·`--include-transitive-needs`, `helmfiles:` 합성을 다룹니다.
[^hf-builtin]: Helmfile v1.8.6 문서 `docs/builtin-objects.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/builtin-objects.md>. `.Environment.Name`, `.Values`, `.StateValues`, `.Release.Name` 등 내장 객체를 정의합니다.
[^hf-env]: Helmfile v1.8.6 문서 `docs/environments.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/environments.md>. 기본 환경 `default`, `-e`/`--environment`, `environments.<env>.values` 병합 규칙을 다룹니다.
[^hf-tmpl]: Helmfile v1.8.6 문서 `docs/templating.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/templating.md>. `.gotmpl` values 파일 렌더링, `HELMFILE_DISABLE_HOOKS`, `HELMFILE_DISABLE_INSECURE_TEMPLATE_FUNCTIONS`, `--skip-deps` 오프라인 실행을 설명합니다.
[^hf-state-vals]: Helmfile v1.8.6 소스 `pkg/state/state.go` 991·2672·3261줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/state/state.go>. `generateValuesFiles` 가 생성한 파일 목록을 순서대로 `--values` 플래그에 추가합니다.
[^hf-cli]: Helmfile v1.8.6 문서 `docs/cli.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/cli.md>. `-l`/`--selector` 규칙(`name=`, 쉼표 AND, 반복 OR), `apply`, `sync`, `list`, `destroy` 동작을 정의합니다.
[^hf-diff-flags]: Helmfile v1.8.6 소스 `cmd/bind_diff_flags.go` 27·38줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/cmd/bind_diff_flags.go>. `--concurrency` 기본값 `0`(무제한), `--suppress-secrets` 기본값 `false` 를 등록합니다.
[^hf-apply-flags]: Helmfile v1.8.6 소스 `cmd/apply.go` 62줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/cmd/apply.go#L62>. Helm 4 전용 `--server-side` (`true`, `false`, `auto`) 플래그를 정의합니다.
[^hf-atomic]: Helmfile v1.8.6 소스 `pkg/state/state.go` 4426~4448줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/state/state.go#L4426-L4448>. Helm 4 에서는 `atomic: true` 와 `rollbackOnFailure: true` 모두 `--rollback-on-failure` 를 내보내고, 둘을 함께 켜거나 Helm 3 에서 `rollbackOnFailure` 를 쓰면 오류를 반환합니다.
[^hf-hooks]: Helmfile v1.8.6 문서 `docs/hooks.md`. <https://github.com/helmfile/helmfile/blob/v1.8.6/docs/hooks.md>. 7개 이벤트(`prepare`, `preapply`, `presync`, `preuninstall`, `postuninstall`, `postsync`, `cleanup`), 전역 hook, `kubectlApply` 를 정의합니다.
[^hf-app-hooks]: Helmfile v1.8.6 소스 `pkg/app/app.go` 191·266·533·593·814줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/app/app.go>. `diff`, `template`, `sync`, `apply`, `list`(단 `!c.SkipCharts()` 조건)가 `WithPreparedCharts` 를 호출합니다.
[^hf-run-hooks]: Helmfile v1.8.6 소스 `pkg/app/run.go` 50·85·112·176줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/app/run.go>. `commandsSkipChartPrep` (`write-values`, `list`), `skipRepos` 판정, `TriggerGlobalPrepareEvent` 와 `TriggerGlobalCleanupEvent` 호출을 확인했습니다.
[^hf-state-prepare]: Helmfile v1.8.6 소스 `pkg/state/state.go` 2224·2717·3489줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/state/state.go>. `prepareChartForRelease` 의 `triggerPrepareEvent` 와 `template`·`diff` 의 `TriggerCleanupEvent` 호출을 확인했습니다.
[^hf-bus]: Helmfile v1.8.6 소스 `pkg/event/bus.go` 64·68줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/event/bus.go#L64-L70>. `HELMFILE_DISABLE_HOOKS=true` 일 때 hook 이 존재하면 실행하지 않고 오류를 반환합니다.
[^hf-exec-diff]: Helmfile v1.8.6 소스 `pkg/helmexec/exec.go` 1001줄. <https://github.com/helmfile/helmfile/blob/v1.8.6/pkg/helmexec/exec.go#L1001>. `DiffRelease` 가 `helm diff upgrade --allow-unreleased` 를 호출합니다.
[^helm-diff]: databus23/helm-diff README. <https://github.com/databus23/helm-diff/blob/master/README.md>. 원문: "It basically generates a diff between the latest deployed version of a release and a `helm template`-rendered manifest", "Secrets are redacted unless `--show-secrets` is given". 오프라인 설치는 Helm 3 의 압축 해제 방식과 Helm 4 의 `.tgz`·`.prov` 검증 방식을 나누어 안내합니다.

- [Helm 릴리스 운영](Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md) — Helmfile 이 위임하는 릴리스 Secret 저장 구조, 롤백, Helm 3·4 차이
- [Helm values와 렌더 검증](Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md) — `-f` 병합 우선순위(맵 병합·리스트 대체)와 `helm template` 사전 검증
- [Helm 차트 의존성과 저장소](Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9D%98%EC%A1%B4%EC%84%B1%EA%B3%BC%20%EC%A0%80%EC%9E%A5%EC%86%8C.md) — 폐쇄망 환경의 차트 아카이브와 이미지 반입 절차
- [Helm 드리프트 진단과 상태 비교](Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%EA%B3%BC%20%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md) — 라이브 상태까지의 비교와 `helm-diff` 오프라인 반입 절차
- [Helm Hook](Helm%20Hook.md) — 호스트 명령인 Helmfile hook 과 대비되는 클러스터 파드 기반 Helm Hook
- [Kustomize](Kustomize.md) — 템플릿 대신 오버레이 패치로 다중 환경을 구성하는 대안 도구
