---
title: "OPA·conftest·PR 위험 등급 게이트"
tags: [governance, devops, policy-as-code, opa, rego, conftest, gatekeeper, kyverno, vap, codeowners, github-checks]
status: draft
source:
  - "https://www.openpolicyagent.org/docs/latest/policy-language/"
  - "https://www.openpolicyagent.org/docs/latest/policy-testing/"
  - "https://www.openpolicyagent.org/docs/latest/v0-upgrade/"
  - "https://www.conftest.dev/"
  - "https://www.conftest.dev/options/"
  - "https://www.conftest.dev/exceptions/"
  - "https://www.conftest.dev/sharing/"
  - "https://open-policy-agent.github.io/gatekeeper/website/docs/violations/"
  - "https://open-policy-agent.github.io/gatekeeper/website/docs/gator/"
  - "https://kyverno.io/docs/writing-policies/exceptions/"
  - "https://kyverno.io/docs/policy-types/cluster-policy/validate/"
  - "https://kyverno.io/docs/policy-types/cleanup-policy/"
  - "https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/"
  - "https://docs.github.com/en/rest/checks/runs"
  - "https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners"
  - "https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/defining-the-mergeability-of-pull-requests/troubleshooting-required-status-checks"
related:
  - "./README.md"
  - "./%EB%B3%80%EA%B2%BD%20%EA%B4%80%EB%A6%AC.md"
  - "./%ED%8C%A8%EC%B9%98%C2%B7%EC%B7%A8%EC%95%BD%EC%A0%90%20%EC%9C%84%ED%97%98%EB%8F%84.md"
  - "../git/03-01.pre-commit%C2%B7Gitleaks%C2%B7CI%20%EC%8B%9C%ED%81%AC%EB%A6%BF%20%ED%83%90%EC%A7%80.md"
  - "../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity%C2%B7securityContext%C2%B7PSA.md"
  - "../../../08_cloud/book/cks-study-guide/05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md"
  - "../../../08_cloud/book/cks-study-guide/07-01.%EC%8B%A4%ED%96%89%20%EC%A4%91%EC%9D%B8%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%A7%80%EC%BC%9C%EB%B3%B4%EA%B8%B0%20%E2%80%94%20Falco%C2%B7%EB%B6%88%EB%B3%80%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%C2%B7%EA%B0%90%EC%82%AC%20%EB%A1%9C%EA%B7%B8.md"
updated: "2026-12-19"
---

# OPA·conftest 정책 게이트

---

> 수백 줄짜리 인프라 설정 PR 을 사람 눈으로만 검토하면 `runAsNonRoot` 누락이나 `0.0.0.0/0` 개방을 놓치기 쉽습니다. 이 문서는 OPA Rego·`conftest` 기반 CI 사전 검사부터 클러스터 Admission 이중 방어, PR 위험 등급 동적 게이트, 만료일 있는 예외 운영까지 정책 강제 체계를 정리합니다.

## 학습 목표

> 이 문서를 읽고 나면 인프라·배포 설정 규칙을 코드로 검증하고, CI·클러스터·PR 승인 게이트를 한 체계로 설계할 수 있습니다. 시크릿 스캔은 [Git 시크릿 유출 탐지와 차단](../git/03-01.pre-commit%C2%B7Gitleaks%C2%B7CI%20%EC%8B%9C%ED%81%AC%EB%A6%BF%20%ED%83%90%EC%A7%80.md)이, Kubernetes 파드 보안 표준 세부는 [PodSecurity와 PSA](../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity%C2%B7securityContext%C2%B7PSA.md)가 정본이라 중복 서술하지 않습니다.

1. 수동 코드 리뷰만으로 인프라 설정 실수와 보안 규칙 위반을 막지 못하는 구조적 한계를 설명할 수 있습니다.
2. OPA Rego v1 으로 `deny`·`warn` 규칙과 단위 테스트를 작성하고 `conftest` 로 CI 에서 검증할 수 있습니다.
3. 로컬·CI·Admission Controller·런타임 네 층의 보상 통제 역할과 도구별 차이를 비교해 배치할 수 있습니다.
4. 변경 경로·영향 반경·`CODEOWNERS`·GitHub Checks API 로 PR 위험 등급별 동적 게이트를 설계할 수 있습니다.
5. `warn` 선행 도입, 만료일 기반 예외, 버전 고정으로 정책 피로와 무기한 예외 위험을 통제할 수 있습니다.

이 문서의 정책 코드와 CLI·API 동작은 2026-12-19 확인한 각 도구의 공식 1차 문서를 기준으로 작성했습니다. 로컬 환경에 `opa` 와 `conftest` 바이너리가 없어 명령 실행 출력은 지어내지 않았습니다.



## 1. 사람 리뷰 한계와 코드 정책

> 수백 줄의 Terraform·Kubernetes YAML·Dockerfile 변경에서 사람이 보안 필드 누락과 위험 설정을 일관되게 걸러 내기는 어렵습니다. 규칙을 실행 가능한 코드로 옮기는 **Policy as Code** 가 자동 강제와 재현 가능한 검증의 출발점입니다.

### 수동 리뷰가 놓치는 세 가지 실수

인프라와 배포 저장소의 PR diff 는 자동 생성된 값과 반복 블록이 수백 줄씩 섞여 들어옵니다. 리뷰어는 비즈니스 의도를 보다가 아래 세 유형의 설정 결함을 놓치기 쉽습니다.

- 파드 보안 필드 누락: Deployment 에 `runAsNonRoot` 나 `allowPrivilegeEscalation: false` 가 빠져도 문법 오류는 나지 않습니다.
- 과도한 네트워크 개방: Terraform 보안 그룹에 `0.0.0.0/0` 과 포트 `22` 가 섞여도 diff 가 길면 눈에 띄지 않습니다.
- 프로덕션 파괴 변경: 식별자 한 줄 수정이 `terraform plan` 에서 기존 DB 삭제 후 재생성(`replace`)으로 이어집니다.

체크리스트 문서를 위키에 적어 두어도 리뷰어마다 숙련도와 피로도가 다릅니다. 같은 규칙이 어떤 PR 에서는 막히고 급한 핫픽스 PR 에서는 그대로 통과하는 편차가 생깁니다.

### Policy as Code 가 푸는 문제

코드형 정책(Policy as Code)은 보안·운영 규칙을 위키 문장 대신 선언적 코드로 작성해 저장소에서 관리합니다. 세 가지 운영 이점이 생깁니다.

1. 버전 관리와 리뷰: 규칙 추가와 예외 변경 자체가 Git PR 과 커밋 이력으로 남아 감사 증적이 됩니다.
2. 단위 테스트: 규칙을 배포하기 전에 통과 사례와 차단 사례를 자동 테스트로 검증해 오탐 회귀를 막습니다.
3. 결정적 자동 강제: 리뷰어 기억에 기대지 않고 CI 와 클러스터 입구에서 매 변경마다 동일한 기준으로 판정합니다.

평문 API 키나 토큰 유출 탐지는 규칙 성격이 달라 [Git 시크릿 유출 탐지와 차단](../git/03-01.pre-commit%C2%B7Gitleaks%C2%B7CI%20%EC%8B%9C%ED%81%AC%EB%A6%BF%20%ED%83%90%EC%A7%80.md)의 전용 스캐너가 맡습니다. Kubernetes 파드 격리 필드 자체의 명세는 [PodSecurity와 PSA](../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity%C2%B7securityContext%C2%B7PSA.md)를 정본으로 삼습니다. 이 문서는 두 영역 바깥의 조직 맞춤 인프라·매니페스트 규칙과 병합 통제를 다룹니다.



## 2. OPA Rego와 conftest

> **Open Policy Agent**(OPA)는 범용 정책 평가 엔진이며, **Rego** 는 JSON·YAML 입력을 선언적으로 질의하는 정책 언어입니다. **conftest** 는 OPA 엔진을 CLI 에 내장해 PR 과 CI 단계에서 설정 파일 결함을 배포 전에 차단합니다.

### Rego 규칙 구조와 opa test

Rego 는 "무엇을 허용하거나 금지하는가"를 조건식의 집합으로 선언합니다.[^opa-lang] 한 규칙 본문 안의 여러 줄은 모두 참일 때 성립하는 AND 조건입니다. 같은 이름의 규칙을 여러 개 두면 어느 하나만 성립해도 결과를 내는 OR 조건이 됩니다.

OPA v1.0 부터는 `contains` 와 `if` 키워드를 명시하는 Rego v1 문법이 기본값입니다.[^opa-v1] 이전 OPA 버전과 호환을 맞추려면 파일 상단에 `import rego.v1` 을 적습니다.

`conftest` 는 기본 `main` 패키지에서 세 종류의 규칙 이름을 인식합니다.[^conftest-home]

- `deny` 또는 `deny_<식별자>`: 위반 문자열 메시지를 모으고, 하나라도 있으면 실패로 종료합니다.
- `violation` 또는 `violation_<식별자>`: 문자열뿐 아니라 구조화 객체 오류를 반환할 때 씁니다.
- `warn` 또는 `warn_<식별자>`: 경고 메시지를 출력하지만 기본 모드에서는 종료 코드를 실패로 바꾸지 않습니다.

아래는 Rego v1 완전 정책 예제입니다(공식 문서 기준, 로컬 미실측). Deployment 의 `runAsNonRoot` 누락과 Terraform 플랜의 `0.0.0.0/0` SSH 개방을 막습니다.

```go
# policy/infra_guard.rego (Rego v1 문법)
package main

import rego.v1

# 1) Kubernetes Deployment 의 비루트 실행 누락 차단
deny_run_as_non_root contains msg if {
	input.kind == "Deployment"
	not input.spec.template.spec.securityContext.runAsNonRoot
	msg := sprintf("Deployment %s: spec.template.spec.securityContext.runAsNonRoot=true 필요", [input.metadata.name])
}

# 2) Terraform plan JSON 에서 0.0.0.0/0 대상 22번 포트 개방 차단
deny_ssh_open_world contains msg if {
	some rc in input.resource_changes
	rc.type == "aws_security_group"
	some rule in rc.change.after.ingress
	some cidr in rule.cidr_blocks
	cidr == "0.0.0.0/0"
	rule.from_port <= 22
	rule.to_port >= 22
	msg := sprintf("%s: 0.0.0.0/0 으로 SSH(22) 개방 금지", [rc.address])
}

# 3) Dockerfile 에 latest 태그 사용 시 경고
warn_latest_tag contains msg if {
	some step in input
	step.Cmd == "from"
	endswith(lower(step.Value[0]), ":latest")
	msg := sprintf("Dockerfile FROM %s: 고정 버전 태그 또는 digest 사용 권장", [step.Value[0]])
}
```

정책 코드도 버그가 생길 수 있으므로 `_test.rego` 파일에 단위 테스트를 짝지어 둡니다.[^opa-test] `with input as` 구문으로 가짜 입력을 주입해 차단 사례와 통과 사례를 함께 검증합니다.

```go
# policy/infra_guard_test.rego (Rego v1 단위 테스트)
package main

import rego.v1

test_deny_missing_run_as_non_root if {
	res := deny_run_as_non_root with input as {
		"kind": "Deployment",
		"metadata": {"name": "orders-api"},
		"spec": {"template": {"spec": {"securityContext": {}}}},
	}
	count(res) == 1
}

test_allow_valid_run_as_non_root if {
	res := deny_run_as_non_root with input as {
		"kind": "Deployment",
		"metadata": {"name": "orders-api"},
		"spec": {"template": {"spec": {"securityContext": {"runAsNonRoot": true}}}},
	}
	count(res) == 0
}
```

`deny_run_as_non_root` 처럼 규칙에 식별자 접미를 붙이면 단위 테스트에서 개별 규칙만 바로 호출할 수 있습니다.[^conftest-home] 특정 규칙만 예외로 열 때도 이 식별자를 그대로 씁니다.

### conftest 파싱과 CI 실행 흐름

`conftest` 는 YAML·JSON·HCL2·Dockerfile·TOML·INI 파일을 파싱해 Rego 의 `input` 트리로 넘깁니다.[^conftest-home] 정책은 기본 `policy/` 디렉터리에서 읽으며 `--policy`(`-p`) 플래그로 바꿀 수 있습니다.

Helm 차트는 템플릿 치환 전 파일에 Go 문법이 들어 있어 바로 검사할 수 없습니다. [Helm values와 렌더 검증](../helm/01-03.Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md)처럼 `helm template` 으로 최종 YAML 을 렌더링한 뒤 표준 입력(`-`)으로 파이프해 검사합니다.

Terraform HCL 소스만 검사하면 모듈 변수 치환 결과와 삭제 예정 리소스를 놓칩니다. `terraform plan -out=tfplan.bin` 뒤 `terraform show -json` 으로 변환해 넘겨야 실제 `resource_changes` 를 검증합니다.

아래는 정책 단위 테스트와 Helm·Terraform·Dockerfile 검사 명령입니다(공식 문서 기준, 로컬 미실측).[^conftest-opt]

```bash
# 정책 자체의 단위 테스트(_test.rego) 실행 — opa test 또는 conftest verify
opa test policy/ -v

conftest verify --policy policy/

# Helm 차트를 최종 YAML 로 렌더링해 표준 입력으로 검사
helm template orders ./charts/orders -f values-prod.yaml \
  | conftest test --policy policy/ -

# Terraform 플랜을 JSON 으로 변환한 뒤 정책 검사
terraform plan -out=tfplan.bin
terraform show -json tfplan.bin > tfplan.json
conftest test --policy policy/ tfplan.json

# Deployment 와 Service 처럼 파일 간 교차 검증이 필요할 때 --combine 사용
#   --combine       여러 파일을 [{path, contents}] 배열 하나로 묶어 전달
#   --fail-on-warn  경고만 있어도 종료 코드 1 반환(기본값은 경고 시 0)
#   --output        CI 연동 형식 지정(stdout, json, github, junit, sarif 등)
conftest test \
  --policy policy/ \
  --combine \
  --fail-on-warn \
  --output=github \
  k8s/deployment.yaml k8s/service.yaml
```

`--fail-on-warn` 옵션은 종료 코드 계약을 바꿉니다.[^conftest-opt] 기본 모드에서는 `deny` 나 `violation` 이 있을 때만 `1` 을 반환합니다. `--fail-on-warn` 을 켜면 경고와 실패가 없을 때 `0`, 실패 없이 경고만 있을 때 `1`, 실패가 하나라도 있을 때 `2` 를 반환합니다.

`--combine` 을 켜면 `input` 이 `path` 와 `contents` 키를 가진 배열로 바뀝니다.[^conftest-opt] 단일 파일 규칙과 호환되지 않으므로 교차 검증용 규칙은 별도 네임스페이스나 디렉터리로 분리합니다.



## 3. 다층 정책 강제 계층

> CI 단계의 `conftest` 는 수정 비용이 가장 낮은 **Shift-Left**(문제를 개발 초기 단계로 당겨 잡는 전략) 관문이지만, 클러스터에 직접 들어오는 우회 요청은 막지 못합니다. 로컬·Git CI·Admission Controller 세 사전 통제 층에 런타임 탐지 층을 겹쳐야 방어 구멍이 닫힙니다.

아래 계층도는 로컬, Git·CI, Admission Controller 세 사전 통제 층과 런타임 탐지 층이 앞 층의 우회 경로를 보완하는 구조를 보여 줍니다.
![다층 정책 강제와 보상 통제 계층](./_assets/OPA·conftest·PR%20위험%20등급%20게이트.policy-enforcement-layers.svg)

위에서 아래로 내려갈수록 피드백 속도는 느려지지만 강제력은 커집니다. 1층 로컬 `conftest` 는 개발자가 훅을 설치하지 않거나 `--no-verify` 로 건너뛸 수 있습니다. 2층 Git·CI 게이트는 브랜치 보호로 병합을 막습니다. 하지만 운영자의 직접 `kubectl apply` 나 클라우드 콘솔 수정 우회는 보지 못합니다.

주황색으로 강조한 3층 **Admission Controller** 가 모든 우회 배포를 막는 최종 사전 관문입니다. Kubernetes API 서버가 객체를 `etcd` 에 저장하기 직전에 검증·변이를 수행합니다. 다만 이미 기동한 파드 안의 파일 변조나 악성 프로세스 실행은 3층도 막지 못합니다. 그 잔여 위험은 4층 런타임 탐지(`Falco`·Kubernetes Audit Log)가 사후 경보와 격리로 받습니다.

### CI 검사만으로 부족한 우회 경로

CI 에 `conftest` 를 완벽히 붙여도 아래 네 경로에서는 위반 리소스가 클러스터에 들어올 수 있습니다.

- 긴급 직접 적용: 장애 대응 중 운영자가 PR 을 거치지 않고 `kubectl apply` 나 `kubectl edit` 로 매니페스트를 바로 수정합니다.
- 콘솔·API 수동 변경: 클라우드 웹 콘솔이나 외부 자동화 스크립트가 Terraform 상태를 거치지 않고 보안 그룹을 엽니다.
- 배포 시점 동적 변형: 클러스터 내부의 Mutating Webhook 이나 Operator 가 CI 이후 단계에서 사이드카나 볼륨을 덧붙입니다.
- 클러스터 전역 상태 검증 불가: 정적 파일 검사만으로는 다른 네임스페이스에 이미 등록된 Ingress 호스트 충돌 여부를 알기 어렵습니다.

따라서 CI 와 클러스터 입구는 선택지가 아니라 보상 통제 쌍입니다. CI 가 대부분의 정적 설정 실수를 몇 초 안에 돌려보내고, Admission Controller 가 우회 배포와 동적 변형을 차단합니다.

### Admission 도구 비교와 선택

클러스터 입구에서 정책을 강제하는 대표 도구는 실행 위치와 정책 언어, 기능 범위가 다릅니다. 아래 표는 CI 정적 검사와 세 Admission 도구의 차이를 정리한 것입니다.[^k8s-vap][^gk-violations][^kyverno-exc]

| 비교 축 | conftest (CI) | CEL VAP (내장) | OPA Gatekeeper | Kyverno |
|---|---|---|---|---|
| 실행 시점 | 로컬 · CI 파이프라인 | `kube-apiserver` 내장(v1.30 GA) | 외부 Admission Webhook | 외부 Admission Webhook |
| 정책 언어 | Rego | CEL 식 | Rego (`ConstraintTemplate`) | YAML 선언(신규 CEL 지원) |
| 적용 대상 | K8s · Terraform · Dockerfile | K8s API 리소스 | K8s API 리소스 | K8s API · 이미지 서명 |
| 변이·자동 생성 | 불가 | 검증 전용(변이는 MAP) | 검증 + 제한적 변이 | 검증 + 변이 + 리소스 생성 |
| 웹훅 장애 부담 | 없음 | 없음 | 웹훅 파드 HA·TLS 관리 | 웹훅 파드 HA·TLS 관리 |
| CI 정책 재사용 | 본래 CI 전용 | 테스트 CLI 제한적 | `gator` (`test`·`verify`) | `kyverno` (`apply`·`test`) |

도구 선택은 두 기준으로 좁힙니다. 첫째, Terraform·Dockerfile·Helm 등 Kubernetes 바깥 설정까지 한 언어로 묶어야 하는 경우가 있습니다. 이때는 CI 에 `conftest` 를 두고 클러스터에 OPA Gatekeeper 나 내장 ValidatingAdmissionPolicy(VAP)를 조합합니다. Gatekeeper 의 `ConstraintTemplate` 과 웹훅 `failurePolicy` 세부는 [파드 보안 설정 강제하기](../../../08_cloud/book/cks-study-guide/05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md)에서 다룹니다.

둘째, 별도 정책 언어를 배우지 않고 YAML 로 검증·기본값 주입·이미지 서명까지 한꺼번에 처리하려면 Kyverno 가 유리합니다. 웹훅 장애 위험 없이 단순 검증만 추가할 때는 `kube-apiserver` 내장 VAP 가 운영 부담이 가장 적습니다.[^k8s-vap]

CI 정책과 클러스터 정책을 따로 쓰면 규칙이 어긋나 CI 는 통과했는데 배포에서 깨지는 문제가 생깁니다. 이를 막으려면 클러스터 정책 원본을 CI 에서 그대로 실행하는 단일 원천화 패턴을 씁니다. Gatekeeper 는 `gator test`·`gator verify` 로 클러스터 없이 로컬과 CI 에서 정책을 검증합니다.[^gk-gator] Kyverno 역시 `kyverno apply`·`kyverno test` CLI 로 같은 정책 YAML 을 PR 단계에서 실행합니다.

사전 통제를 통과했거나 예외 승인을 받은 파드의 런타임 이상 행위 감시는 [실행 중인 클러스터 지켜보기](../../../08_cloud/book/cks-study-guide/07-01.%EC%8B%A4%ED%96%89%20%EC%A4%91%EC%9D%B8%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%A7%80%EC%BC%9C%EB%B3%B4%EA%B8%B0%20%E2%80%94%20Falco%C2%B7%EB%B6%88%EB%B3%80%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%C2%B7%EA%B0%90%EC%82%AC%20%EB%A1%9C%EA%B7%B8.md)의 Falco 와 Audit Log 계층이 담당합니다.



## 4. PR 위험 등급 게이트 설계

> 모든 PR 에 동일한 다중 승인을 걸면 문서 오타 수정까지 막혀 개발 속도가 무너지고, 반대로 1인 승인으로 통일하면 프로덕션 IAM·DB 변경이 일반 PR 사이에 묻힙니다. 변경 경로와 영향 반경, 정책 검사 결과에 따라 PR 을 위험 등급으로 자동 분류해 게이트 강도를 동적으로 갈라야 합니다.

아래 흐름도는 PR diff 경로와 변경 영향 범위(blast radius), `conftest` 결과를 입력받아 Low·Medium·High 게이트와 GitHub Checks API 결과로 갈라지는 과정을 보여 줍니다.
![PR 위험 등급 분류와 동적 게이트 분기](./_assets/OPA·conftest·PR%20위험%20등급%20게이트.pr-risk-gate.svg)

핵심 분기점은 주황색 마름모인 위험 등급 판정입니다. PR 이 열리면 자동화 워크플로가 바뀐 경로, 리소스 변경 유형, `conftest` 결과를 모아 **영향 반경**(blast radius)을 계산합니다. 영향 반경은 변경이 실패했을 때 피해를 입는 시스템 범위입니다. 어느 등급이든 `conftest` 의 `deny` 위반이 1건 이상 나오면 `failure` 로 마감되어 병합을 즉시 막습니다.

변경 요청 접수부터 배포 창구 승인, 롤백 계획, 사후 확인까지 이어지는 조직 차원의 변경 관리 절차 본문은 [운영 변경 관리](./%EB%B3%80%EA%B2%BD%20%EA%B4%80%EB%A6%AC.md)에서 따로 다룹니다. 여기서 쓰는 Low·Medium·High 는 병합 직전 PR 의 자동 분류라 그 편의 Standard·Normal·Emergency 유형과 일대일로 대응하지 않습니다. High 등급이 확인하는 변경 티켓은 그 편 1단계의 요청 단위에서 나옵니다. 이 절은 Git PR 병합 직전의 자동 위험 분류와 상태 체크 통제에 초점을 맞춥니다.

### 위험 등급 분류 기준과 CODEOWNERS

위험 등급은 "바뀐 줄 수"보다 "바뀐 대상의 피해 범위"를 우선 기준으로 나눕니다. 3줄짜리 IAM 정책이나 방화벽 규칙 변경이 300줄짜리 문서 수정보다 사고 위험이 훨씬 크기 때문입니다.

| 위험 등급 | 대표 변경 경로·대상 | 필수 자동 검사 | 리뷰·승인 요건 |
|---|---|---|---|
| Low | `docs/**`, 단위 테스트, 린트 설정 | CI 린트 · `conftest` | 자동 승인(Auto-merge) 또는 팀원 1인 |
| Medium | `src/**`, 앱 설정, 개발계 매니페스트 | CI 빌드·테스트 · `conftest` | 담당 팀원 1인 승인 |
| High | `terraform/prod/iam/**`, `db/migrations/**`, 운영 네트워크·K8s | CI · `conftest` · 변경 티켓 확인 | `CODEOWNERS` 보안·SRE 소유자 포함 2인 승인 |

경로별 담당자 지정에는 GitHub **CODEOWNERS** 파일을 씁니다.[^gh-codeowners] 탐색 순서는 `.github/CODEOWNERS`, 루트 `CODEOWNERS`, `docs/CODEOWNERS` 순이며 처음 찾은 파일 하나만 적용합니다.

CODEOWNERS 를 작성할 때는 세 가지 규칙과 함정을 반드시 지켜야 합니다.[^gh-codeowners]

- 마지막 일치 패턴 우선: GitHub 는 파일을 위에서 아래로 읽으며 마지막으로 일치한 패턴만 최종 소유자로 채택합니다. 광범위한 `* @dev-team` 을 맨 아래에 적으면 위에 적어 둔 프로덕션 보안 경로 규칙이 전부 덮어씌워집니다.
- 소유자의 쓰기 권한 필수: 지정된 개인이나 팀은 저장소에 명시적 `write` 권한을 가져야 합니다. 팀 소유자는 구성원 전원이 개인 권한을 갖고 있어도 팀 자체가 저장소에 `write` 권한이 있고 조직 내 공개(visible) 상태여야 동작합니다.
- Draft PR 미발동: Draft 상태의 PR 에는 코드 소유자 리뷰 요청이 자동으로 붙지 않습니다. Ready for review 로 전환하는 시점에 알림과 승인이 활성화됩니다.

아래는 기본 규칙을 맨 위에 두고 고위험 경로를 아래로 내려 우선순위를 지킨 `.github/CODEOWNERS` 예시입니다.[^gh-codeowners]

```ini
# .github/CODEOWNERS — 아래쪽 규칙일수록 높은 우선순위를 가집니다
*                                @org/app-developers

# Medium: 공통 배포 차트와 파이프라인 정의
/charts/                         @org/platform-team
/.github/workflows/              @org/platform-team

# High: 프로덕션 IAM·네트워크·DB 스키마(보안·SRE 공동 소유)
/terraform/prod/iam/             @org/security-team @org/sre-team
/terraform/prod/network/         @org/security-team @org/sre-team
/db/migrations/                  @org/dba-team @org/sre-team
/policy/                         @org/security-team
```

마지막 줄처럼 `policy/` 디렉터리도 보안팀 CODEOWNERS 로 묶어야 합니다. 그래야 개발자가 `deny` 규칙을 스스로 지우고 병합하는 자가 해제를 막습니다.

한 줄에 소유자를 여럿 적으면 그중 한 명의 승인만으로 코드 소유자 요건이 채워집니다. 두 팀의 승인을 모두 요구하는 뜻이 아닙니다.[^gh-codeowners] 그래서 High 등급의 2인 승인은 브랜치 보호나 Ruleset 의 필수 승인 수를 2 이상으로 함께 설정해야 성립합니다. 그래도 두 승인이 서로 다른 팀에서 나온다는 보장은 `CODEOWNERS` 만으로는 없습니다.

### Checks API와 필수 검사 함정

Terraform 플랜의 리소스 `delete` 여부나 PR 본문의 변경 티켓 ID 같은 동적 조건은 **GitHub Checks API** 로 판정합니다.[^gh-checks] 거버넌스 봇(GitHub App)이 `POST /repos/{owner}/{repo}/check-runs` 로 해당 커밋 SHA 에 결과를 보고합니다.

Checks API 는 쓰기 권한(`checks: write`)을 가진 GitHub App 만 생성할 수 있습니다.[^gh-checks] 일반 OAuth 앱이나 개인 액세스 토큰(classic PAT)으로는 Check Run 을 만들 수 없습니다.

GitHub Actions 의 `GITHUB_TOKEN` 으로 이 API 를 직접 호출해 Check Run 을 만드는 방식은 공식 문서가 권하지 않습니다. 필수 체크가 `Expected — Waiting for status to be reported` 로 남을 수 있기 때문입니다.[^gh-req-checks] 대안은 GitHub App 토큰으로 Check Run 을 만들거나, 커밋 상태(`statuses: write`)로 보고하거나, 검사 로직을 전용 잡에 넣고 그 잡의 체크를 필수로 거는 것입니다.

Check Run 의 `status` 가 `completed` 일 때는 반드시 `conclusion` 값을 넘겨야 합니다.[^gh-checks] 브랜치 보호와 Rulesets 의 Required Status Checks 를 설계할 때 자주 빠지는 함정이 둘입니다.

1. `neutral` 과 `skipped` 도 통과로 판정: 필수 상태 체크는 `success` 뿐 아니라 `neutral` 과 `skipped` 결론도 병합을 허용합니다.[^gh-checks] 고위험 PR 에서 변경 티켓이나 추가 승인이 비어 있을 때 `neutral` 로 끝내면 게이트가 조용히 열립니다. 차단을 유지하려면 반드시 `failure` 또는 `action_required` 로 마감해야 합니다.
2. 워크플로 `paths` 필터와 영구 대기: `on.pull_request.paths` 로 특정 폴더에만 돌게 제한한 잡을 필수 상태 체크로 걸면 사고가 납니다.[^gh-req-checks] 다른 폴더만 고친 PR 에서는 워크플로 자체가 실행되지 않아 상태 보고가 영원히 오지 않습니다. PR 은 `Expected — Waiting for status to be reported` 상태에서 멈춰 병합할 수 없게 됩니다.

영구 대기 함정을 피하려면 두 방법 중 하나를 씁니다.[^gh-req-checks] 첫째, 워크플로 수준의 `paths` 필터를 빼고 모든 PR 에서 실행되도록 둔 뒤 잡 내부 `if` 조건으로 무거운 검사만 건너뜁니다. 잡 수준에서 건너뛴 체크는 `skipped` 로 보고되어 필수 체크를 통과합니다.

둘째, 경로별 검사 잡은 선택적으로 두고 마지막에 `if: always()` 로 항상 도는 단일 관문 잡 하나만 필수 체크로 등록합니다. 이 관문 잡(예: `policy-risk-gate`)이 위험 등급, `conftest` 결과, 변경 티켓을 종합해 잡 자체의 성공·실패로 단일 체크를 남깁니다. 모든 PR 에 `success` 나 `failure` 가 떨어지므로 영구 대기에 빠지지 않습니다.



## 5. 정책 예외 관리와 운영 함정

> 정책을 한 번에 전면 차단으로 열면 오탐이 정상 배포를 막아 개발자가 우회 경로를 찾게 됩니다. 단계적 도입과 만료일 있는 예외, 고정 버전 관리 세 장치를 함께 운영해야 정책 피로 없이 통제를 유지할 수 있습니다.

### warn에서 deny로의 점진 도입

기존 저장소와 클러스터에 새 정책을 바로 차단 모드로 켜면 레거시 워크로드 수십 개가 한꺼번에 막힙니다. 도구가 달라도 도입 순서는 감사 → 경고 → 차단 3단계로 같습니다.

| 도구 | 1단계 관찰(비차단) | 2단계 피드백(경고) | 3단계 강제(차단) |
|---|---|---|---|
| `conftest` | `warn` 규칙 + CI 리포트 수집 | PR 주석·`--output=github` 경고 | `deny` 승격(또는 `--fail-on-warn`) |
| OPA Gatekeeper[^gk-violations] | `enforcementAction: dryrun` | `enforcementAction: warn` | `enforcementAction: deny` (기본값) |
| Kyverno[^kyverno-val] | `validate.failureAction: Audit` | `PolicyReport`·이벤트 공유 | `validate.failureAction: Enforce` |
| K8s VAP[^k8s-vap] | `validationActions: ["Audit"]` | `validationActions: ["Audit", "Warn"]` | `validationActions: ["Deny"]` |

Kyverno 의 `spec.validationFailureAction` 은 폐기 예정이라 규칙 안의 `validate.failureAction` 을 씁니다.[^kyverno-val] 1단계에서 수집한 기존 위반 목록을 팀별로 나누어 수정 기간을 정합니다. 신규 PR 위반이 0건으로 내려간 것을 확인한 뒤에만 3단계 차단으로 올립니다.

### 만료일 기반 예외와 무기한 예외 금지

긴급 장애 복구나 레거시 마이그레이션 때문에 특정 워크로드에 일시 예외를 열어야 할 때가 있습니다. [CVE 영향 판정·패치 위험도](./%ED%8C%A8%EC%B9%98%C2%B7%EC%B7%A8%EC%95%BD%EC%A0%90%20%EC%9C%84%ED%97%98%EB%8F%84.md)와 같이 정책 예외도 책임자 승인·보상 통제·**만료일**이 빠지면 영구 구멍으로 굳습니다.

`conftest` 는 Rego `exception` 규칙으로 `deny_<식별자>` 나 `violation_<식별자>` 를 선택 면제합니다.[^conftest-exc] `rules := [""]` 처럼 빈 문자열을 넣으면 접미사 없는 `deny`·`violation` 규칙 전부가 면제되므로 금지합니다. 공식 문서도 식별자를 붙인 규칙으로 좁혀 쓰라고 권합니다.

Rego 내장 시간 함수인 `time.now_ns()` 와 `time.parse_rfc3339_ns()` 를 조합하면 만료일을 코드로 강제할 수 있습니다.[^opa-lang] 기한이 지나는 순간 예외가 자동으로 꺼지고 다시 `deny` 로 돌아옵니다.

```go
# policy/exceptions.rego (Rego v1, 만료일이 지나면 예외가 자동 실효됨)
package main

import rego.v1

# 특정 레거시 Deployment 에 한해 지정 만료일까지만 run_as_non_root 규칙 면제
exception contains rules if {
	input.kind == "Deployment"
	input.metadata.name == "legacy-batch-worker"
	input.metadata.namespace == "batch-prod"
	# 만료 시각(RFC 3339) 이전일 때만 예외가 성립
	time.now_ns() < time.parse_rfc3339_ns("2027-01-31T00:00:00Z")
	rules := ["run_as_non_root"]
}
```

`conftest` 는 예외가 적용된 건을 통과로 숨기지 않고 요약 줄에 `1 exception` 처럼 별도 집계합니다.[^conftest-exc] 이 집계 숫자를 CI 대시보드에서 추적하면 예외 남용을 조기에 잡을 수 있습니다.

클러스터 Admission 계층의 Kyverno 는 `PolicyException` 리소스로 정책 본문 수정 없이 특정 대상만 면제합니다.[^kyverno-exc] 기본 비활성이라 `enablePolicyException=true` 와 전용 `exceptionNamespace` 격리를 함께 설정해야 임의 우회를 막습니다.

Kyverno 의 예약 라벨 `cleanup.kyverno.io/ttl` 은 라벨이 붙은 리소스를 정해 둔 시점에 삭제합니다.[^kyverno-ttl] 같은 라벨을 예외 리소스에 붙이면 만료 뒤 자동 삭제되는 예외를 만들 수 있다고 보지만, 예외 리소스에 쓴 예시는 공식 문서에서 찾지 못했으니 도입 전에 클러스터에서 확인합니다.

### 정책 버전 관리와 거짓 양성 대응

개발자가 정책 게이트를 끄고 싶게 만드는 **정책 피로**(Policy Fatigue)는 대개 세 원인에서 생깁니다.

1. 불명확한 차단 메시지: `"policy failed"` 한 줄만 찍히면 개발자는 무엇을 고쳐야 할지 몰라 시간을 버립니다. `deny` 메시지에는 위반 리소스 이름, 누락 필드, 사내 수정 가이드 링크를 함께 적어야 합니다.
2. 비고정 정책 번들 참조: CI 에서 `conftest pull oci://registry.example/policies:latest` 처럼 가변 태그를 쓰면 위험합니다.[^conftest-share] 정책 팀이 규칙을 올린 직후 무관한 앱 PR 전체가 예고 없이 깨지기 때문입니다. 정책 번들은 시맨틱 버전 태그나 불변 digest 로 고정하고 PR 로 버전을 올려야 합니다.
3. 거짓 양성(False Positive) 누적: 합법적인 인프라 구성이 반복 차단되면 팀은 예외를 넓게 열어 버립니다. 오탐이 보고되면 재현 입력을 `_test.rego` 회귀 테스트에 먼저 추가한 뒤 규칙 조건을 좁혀 수정합니다.

정책 저장소 CI 에서는 `opa test` 와 `conftest verify` 를 매 PR 마다 실행합니다. 대표 운영 매니페스트 샘플 회귀 검사까지 묶어야 정책 변경이 전사 빌드를 멈추는 사고를 막습니다.



## 자가 점검

> 아래 6개 질문에 먼저 자답한 뒤 정답 절에서 확인하세요. 1~4번은 상황형·조건 변형 질문이고, 5~6번은 조용한 실패와 제약을 묻는 질문입니다.

1. 팀이 CI 에서 `conftest` 로 모든 K8s YAML 의 `runAsNonRoot: true` 를 검사해 통과한 PR 만 병합합니다. 그런데 운영 클러스터에 루트 권한 파드가 기동됐습니다. 어떤 우회 경로가 가능하며 어느 계층을 보강해야 하나요?
2. `.github/CODEOWNERS` 첫 줄에 `/terraform/prod/iam/ @org/security-team` 을, 마지막 줄에 `* @org/app-developers` 를 적었습니다. `terraform/prod/iam/role.tf` 를 수정하는 PR 이 열리면 어느 팀이 코드 소유자로 지정되며 왜 그런가요?
3. GitHub Actions 에 `on.pull_request.paths: ["terraform/**"]` 를 걸고, 그 잡을 필수 상태 체크로 등록했습니다. `README.md` 만 고친 PR 이 병합되지 않고 계속 대기 상태에 멈춘 원인과 해결 방법은 무엇인가요?
4. 급한 배포를 통과시키려고 `conftest` 예외 규칙에 `rules := [""]` 를 넣고 만료일 조건을 뺐습니다. 이 설정이 만드는 두 가지 위험과 안전한 Rego 예외 패턴은 무엇인가요?
5. GitHub Checks API 로 고위험 PR 게이트 앱을 만들면서 보안팀 승인 대기 상태를 `conclusion: "neutral"` 로 보고했습니다. 또한 `conftest test` 에서 새 규칙을 `warn` 으로 추가하고 기본 옵션 그대로 실행했습니다. 두 경우 각각 어떤 조용한 통과가 일어나나요?
6. `conftest` 와 Admission Controller(Gatekeeper·Kyverno·VAP)를 모두 차단 모드로 켰습니다. 그래도 막지 못하는 위협 두 가지는 무엇이며 무엇으로 보완하나요?



## 정답 (자답 후 펼치기)

> 위 자가 점검 질문 6개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — CI 우회와 Admission 계층

CI 의 `conftest` 는 Git PR 경로로 들어오는 매니페스트만 검사합니다. 운영자가 장애 대응 중 클러스터에 직접 `kubectl apply` 를 실행하거나, 배포 후 클러스터 내부 컨트롤러·Mutating Webhook 이 스펙을 변형하면 CI 검사를 그대로 우회합니다. 이를 막으려면 클러스터 API 서버 입구에 OPA Gatekeeper·Kyverno·Kubernetes VAP 같은 Admission Controller 를 3층 강제 관문으로 두어 모든 요청을 최종 차단해야 합니다.

### 정답 2 — CODEOWNERS 마지막 규칙 우선

`@org/app-developers` 만 코드 소유자로 지정되고 보안팀 리뷰는 요구되지 않습니다. GitHub CODEOWNERS 는 패턴을 위에서 아래로 평가하며 마지막으로 일치한 패턴이 앞선 모든 규칙을 덮어쓰기 때문입니다. 광범위한 기본 패턴(`*`)을 맨 위에 두고, `/terraform/prod/iam/` 같은 좁고 민감한 경로를 파일 아래쪽에 배치해야 의도한 보안팀 소유권이 적용됩니다.

### 정답 3 — paths 필터와 필수 체크 대기

워크플로 수준 `on.pull_request.paths` 조건에 맞지 않는 PR 이 들어오면 GitHub Actions 가 워크플로 자체를 실행하지 않습니다. 필수 상태 체크로 등록된 잡이 아무 상태도 보고하지 못하므로 PR 은 `Expected — Waiting for status to be reported` 상태에서 영구 대기합니다. 해결하려면 워크플로 수준 `paths` 필터를 빼고 잡 내부 `if` 분기로 처리하거나, 모든 PR 에서 항상 실행돼 최종 결론을 보고하는 단일 관문 잡 하나만 필수 체크로 등록해야 합니다.

### 정답 4 — 전역 예외와 만료일 자동 만료

첫째, `rules := [""]` 는 지정한 규칙 하나가 아니라 접미사 없는 `deny`·`violation` 규칙 전부를 면제해 의도치 않은 보안 구멍을 만듭니다. 둘째, 만료일 조건이 없으면 임시 예외가 영구 예외로 굳습니다.

안전한 패턴은 `deny_<식별자>` 로 규칙을 명명해 `rules := ["<식별자>"]` 로 좁게 지정하는 것입니다. 여기에 `time.now_ns() < time.parse_rfc3339_ns("<RFC3339 시각>")` 조건을 함께 넣어 기한이 지나면 예외가 자동 실효되게 만듭니다.

### 정답 5 — neutral 통과와 warn 종료코드

GitHub Required Status Checks 는 `success` 뿐 아니라 `neutral` 과 `skipped` 결론도 병합 통과로 취급합니다. 따라서 승인 대기 상태를 `neutral` 로 보고하면 고위험 PR 이 승인 없이 그대로 병합될 수 있으므로 `action_required` 나 `failure` 로 보고해야 합니다. 또한 `conftest test` 는 기본 모드에서 `warn` 규칙이 걸려도 종료 코드 `0` 을 반환해 CI 게이트를 통과시킵니다. 경고로 빌드를 막아야 한다면 `deny` 로 승격하거나 `--fail-on-warn`(경고 시 종료 코드 `1`) 옵션을 명시해야 합니다.

### 정답 6 — 사전 통제 한계와 런타임 보완

첫째, 사전 통제 계층은 배포 시점의 선언적 설정만 검사하므로 이미 기동된 컨테이너 안에서 일어나는 악성 프로세스 실행·파일 변조·컨테이너 탈출은 막지 못합니다. 둘째, 기한부 예외 승인을 받아 통과한 워크로드의 이상 행위나 클라우드 콘솔의 비-Kubernetes 자원 변경도 클러스터 Admission 밖에서 일어납니다. 따라서 사전 통제 뒤에 Falco 기반 런타임 탐지와 Kubernetes·클라우드 Audit Log 감사를 4층 사후 방어선으로 함께 운영해야 합니다.



## 참고 자료

[^opa-lang]: Open Policy Agent 공식 문서 — Policy Language (Rego 문법·`time.now_ns`·`time.parse_rfc3339_ns`, 2026-12-19 확인). <https://www.openpolicyagent.org/docs/latest/policy-language/>
[^opa-v1]: Open Policy Agent 공식 문서 — Upgrading to v1.0 (Rego v1 `contains`·`if` 기본 문법, 2026-12-19 확인). <https://www.openpolicyagent.org/docs/latest/v0-upgrade/>
[^opa-test]: Open Policy Agent 공식 문서 — Policy Testing (`opa test`·`with input as`, 2026-12-19 확인). <https://www.openpolicyagent.org/docs/latest/policy-testing/>
[^conftest-home]: Conftest 공식 문서 — Usage (`deny`·`violation`·`warn` 규칙과 `conftest verify`, 2026-12-19 확인). <https://www.conftest.dev/>
[^conftest-opt]: Conftest 공식 문서 — Options (`--combine`·`--fail-on-warn` 종료 코드·`--output`, 2026-12-19 확인). <https://www.conftest.dev/options/>
[^conftest-exc]: Conftest 공식 문서 — Exceptions (`exception` 규칙과 식별자 매칭·집계, 2026-12-19 확인). <https://www.conftest.dev/exceptions/>
[^conftest-share]: Conftest 공식 문서 — Sharing Policies (OCI 레지스트리 번들 `pull`·`push`, 2026-12-19 확인). <https://www.conftest.dev/sharing/>
[^gk-violations]: OPA Gatekeeper 공식 문서 — Handling Constraint Violations (`deny`·`dryrun`·`warn`, 2026-12-19 확인). <https://open-policy-agent.github.io/gatekeeper/website/docs/violations/>
[^kyverno-val]: Kyverno 공식 문서 — Validate Rules (`validate.failureAction`, `spec.validationFailureAction` 폐기 예정, 2026-12-19 확인). <https://kyverno.io/docs/policy-types/cluster-policy/validate/>
[^kyverno-ttl]: Kyverno 공식 문서 — Cleanup Policies (`cleanup.kyverno.io/ttl` 라벨, 2026-12-19 확인). <https://kyverno.io/docs/policy-types/cleanup-policy/>
[^gk-gator]: OPA Gatekeeper 공식 문서 — Gator CLI (`gator test`·`gator verify`, 2026-12-19 확인). <https://open-policy-agent.github.io/gatekeeper/website/docs/gator/>
[^kyverno-exc]: Kyverno 공식 문서 — Policy Exceptions (`enablePolicyException`·`exceptionNamespace`, 2026-12-19 확인). <https://kyverno.io/docs/writing-policies/exceptions/>
[^k8s-vap]: Kubernetes 공식 문서 — Validating Admission Policy (CEL 내장 정책 v1.30 GA·`validationActions`, 2026-12-19 확인). <https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/>
[^gh-codeowners]: GitHub Docs — About code owners (탐색 순서·마지막 일치 우선·팀 권한·Draft PR, 2026-12-19 확인). <https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners>
[^gh-checks]: GitHub Docs — REST API endpoints for check runs (`POST /repos/{owner}/{repo}/check-runs`·`conclusion` 값·GitHub App 권한, 2026-12-19 확인). <https://docs.github.com/en/rest/checks/runs>
[^gh-req-checks]: GitHub Docs — Troubleshooting required status checks (`paths` 필터 영구 대기·우회 패턴, 2026-12-19 확인). <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/defining-the-mergeability-of-pull-requests/troubleshooting-required-status-checks>

- [운영 변경 관리](./%EB%B3%80%EA%B2%BD%20%EA%B4%80%EB%A6%AC.md) — 변경 유형 3종·5단계 수명주기와, 이 문서의 PR 위험 등급 판정을 승인·감사 증적 흐름에 잇는 방법
- [Git 시크릿 유출 탐지와 차단](../git/03-01.pre-commit%C2%B7Gitleaks%C2%B7CI%20%EC%8B%9C%ED%81%AC%EB%A6%BF%20%ED%83%90%EC%A7%80.md) — 평문 자격증명 탐지와 서버 푸시 보호 4중 방어선
- [PodSecurity와 PSA](../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity%C2%B7securityContext%C2%B7PSA.md) — `securityContext`·PSS 세 등급·내장 PSA 와 VAP 상세
- [파드 보안 설정 강제하기](../../../08_cloud/book/cks-study-guide/05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md) — OPA Gatekeeper `ConstraintTemplate`·웹훅 `failurePolicy` 운영
- [실행 중인 클러스터 지켜보기](../../../08_cloud/book/cks-study-guide/07-01.%EC%8B%A4%ED%96%89%20%EC%A4%91%EC%9D%B8%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%A7%80%EC%BC%9C%EB%B3%B4%EA%B8%B0%20%E2%80%94%20Falco%C2%B7%EB%B6%88%EB%B3%80%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%C2%B7%EA%B0%90%EC%82%AC%20%EB%A1%9C%EA%B7%B8.md) — 사전 통제 뒤 4층 런타임 탐지(Falco·Kubernetes Audit Log)
