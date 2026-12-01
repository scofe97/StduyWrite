---
title: Helm 드리프트 진단과 상태 비교
tags: [kubernetes, helm, drift, diff, kubectl, managedfields, airgap]
status: draft
source:
  - https://helm.sh/docs/helm/helm_get/
  - https://helm.sh/docs/helm/helm_template/
  - https://github.com/helm/helm/tree/v3.18.4
  - https://github.com/helm/helm/tree/v4.1.4
  - https://kubernetes.io/docs/reference/kubectl/generated/kubectl_diff/
  - https://kubernetes.io/docs/reference/using-api/server-side-apply/
  - https://github.com/databus23/helm-diff/tree/v3.15.15
related:
  - Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md
  - Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md
  - Helm%20Hook.md
  - Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9D%98%EC%A1%B4%EC%84%B1%EA%B3%BC%20%EC%A0%80%EC%9E%A5%EC%86%8C.md
updated: 2026-12-01
---

# Helm 드리프트 진단과 상태 비교

---

> 폐쇄망에서 외부 플러그인 없이 차트 렌더, 릴리스 기록, 클러스터 라이브 상태의 차이를 분리하는 절차를 다룹니다. `kubectl diff` 와 정규화 비교로 수동 변경을 찾고 `managedFields` 와 리비전 이력으로 어느 도구가 바꿨는지 좁힙니다.

## 학습 목표와 범위

> 차트 수정과 클러스터 수동 변경을 명령 조합으로 갈라내고 어느 도구가 필드를 바꿨는지 근거를 모을 수 있습니다.

1. 차트 렌더, 릴리스 기록, 라이브 리소스 세 상태를 쌍으로 비교해 차이의 출처를 판별할 수 있습니다.
2. `helm get` 과 릴리스 Secret 디코딩으로 클러스터에 저장된 과거 배포 기록을 꺼내 확인할 수 있습니다.
3. `kubectl diff` 와 정규화 비교(`jq`, `jsonpath`)로 플러그인 없이 드리프트를 검출할 수 있습니다.
4. `managedFields` 와 ReplicaSet 이력으로 변경 단서를 좁히고 커스텀 리소스 패치 예외를 설명할 수 있습니다.

릴리스 Secret 의 저장 구조와 3-way 병합 원리, SSA(Server-Side Apply) 충돌 처리는 [Helm 릴리스 운영](Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md) 1절과 7절이 정본입니다. Values 우선순위와 `--reuse-values` 값 합성 규칙, 로컬 렌더 간 비교는 [Helm values와 렌더 검증](Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md) 5·6·8절로 넘깁니다. 이 문서는 이미 떠 있는 릴리스에서 무엇이 어긋났는지 진단하는 절차에만 집중합니다.

실습 출력은 로컬 OrbStack Kubernetes v1.36.5 단일 노드에서 Helm 4.1.4 와 kubectl v1.35.2 로 실행한 결과입니다. 고객사 현장에 많은 Helm 3(v3.18.x)과 동작이 다른 지점은 해당 자리에 함께 적었습니다. 실습 차트 `drift-demo` 는 Deployment, ConfigMap, Secret, Service 와 `test` 훅 파드로 구성했습니다. 릴리스 이름은 `myapp` 이고 네임스페이스는 `helm-drift-lab` 입니다.

2·3·4·5절 출력은 같은 구성의 차트를 임시 네임스페이스에서 다시 돌린 것입니다. 출력의 네임스페이스 이름, 파일 소유자·경로, 임시 경로를 바꾸거나 줄여 적었습니다. Helm 3 동작은 공식 v3.18.4 바이너리로 확인한 곳에 「실측」이라고 적었습니다.



## 1. 세 가지 상태와 쌍별 비교

> Helm 이 관리하는 앱은 로컬 차트 렌더, 클러스터 릴리스 기록, 실제 라이브 리소스 세 상태로 나뉩니다. 어느 쌍을 비교하느냐에 따라 차트 수정인지 수동 변경인지가 갈립니다.

장애 대응으로 `kubectl scale` 이나 `kubectl set image` 를 긴급 실행하면 Git 의 values 파일과 실행 중인 파드가 어긋납니다. 이때 `helm status` 는 기록과 라이브의 차이를 판정해 주지 않습니다. Helm 4.1.4 는 라이브 리소스 목록(`myapp 4/4`)까지 보여 주지만 기록과 맞대지는 않고 Helm 3.18.4 기본 출력에는 그 목록이 없습니다(실측). 반대로 로컬 차트를 바로 `kubectl diff` 에 넣으면 차트 수정분과 수동 변경이 섞여 나옵니다.

원인을 가르려면 상태를 세 지점으로 나누어 보아야 합니다. **드리프트**(drift)는 배포 도구가 기록한 의도 상태와 클러스터에 실제로 떠 있는 라이브 상태가 어긋난 현상입니다.

![세 가지 상태와 쌍별 비교 명령](_assets/Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%EA%B3%BC%20%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.three-states.svg)

위 그림은 세 상태의 위치와 쌍별 비교 명령을 보여 줍니다. 왼쪽은 작업 호스트의 차트와 값 파일입니다. 오른쪽 두 상자는 클러스터 네임스페이스 안에 함께 존재합니다. 아래 비교 카드는 어느 두 상자를 맞대는지 가리킵니다. 그림의 `64Mi` 는 4절에서 고친 차트 사본의 값입니다.

| 상태 | 저장 위치 | 꺼내는 명령 | 의미 |
|---|---|---|---|
| 차트 렌더 | 로컬 차트 디렉터리와 values 파일 | `helm template` | 지금 로컬 파일로 배포하면 나올 목표 매니페스트 |
| 릴리스 기록 | 클러스터 Secret (`sh.helm.release.v1.*`) | `helm get manifest` | 마지막 Helm 배포 시점에 저장된 매니페스트 스냅샷 |
| 라이브 리소스 | Kubernetes etcd (API 서버 조회) | `kubectl get -o yaml` | 현재 클러스터에서 실제로 동작 중인 리소스 상태 |

세 상태를 쌍으로 묶으면 비교 축이 셋으로 정리됩니다.

- 쌍 1 (차트 렌더 대 릴리스 기록): 배포 이후 로컬 차트 템플릿이나 values 파일이 바뀌었는지를 봅니다.
- 쌍 2 (릴리스 기록 대 라이브 리소스): Helm 밖에서 `kubectl` 이나 외부 컨트롤러가 리소스를 바꿨는지(드리프트)를 봅니다.
- 쌍 3 (차트 렌더 대 라이브 리소스): 지금 바로 업그레이드할 때 실제로 일어날 합산 변화를 봅니다.

쌍 3 은 이번 업그레이드에 쓸 릴리스 이름, 네임스페이스, values 파일을 그대로 넣어야 합니다. 쌍 2 는 3절, 쌍 1 은 4절에서 다룹니다.

```bash
# 쌍 3: 이번 업그레이드에 쓸 values(v.yaml)로 렌더해 라이브와 비교합니다
helm template myapp ./drift-demo -n helm-drift-lab -f v.yaml --skip-tests \
  | kubectl diff -n helm-drift-lab -f -
```

실습에서 `-f` 와 `--skip-tests` 를 빼자 차트 기본값 때문에 `replicas` 가 1, `LOG_LEVEL` 이 `INFO` 로 바뀐다고 나왔습니다. `myapp-test-connection` Pod 가 새 객체로 잡혔습니다. 쌍 3 도 `kubectl diff` 를 쓰므로 3절의 「kubectl diff 가 놓치는 추가 필드」 한계가 그대로 적용됩니다.

실제 현장에서는 쌍 2 와 쌍 1 을 분리해 점검해야 안전합니다. 쌍 3 만 보고 업그레이드하면 긴급 대응으로 올려 둔 `replicas` 나 패치된 이미지 태그가 의도치 않게 덮어쓰일 수 있습니다.



## 2. 릴리스 기록 꺼내 보기

> `helm history` 와 `helm get` 으로 리비전별 매니페스트, 값, 훅을 꺼내고 필요하면 릴리스 Secret 의 `.data.release` 를 직접 디코딩합니다. 꺼낸 출력에는 비밀값이 평문으로 들어 있으므로 파일 권한을 제한해야 합니다.

장애 조사에서 "직전 배포가 정확히 어떤 YAML 을 넣었는가"를 확인하려면 클러스터의 릴리스 기록을 보아야 합니다. 로컬 Git 은 그 근거가 되지 못합니다. 누군가 `--set` 으로 값을 넘겨 배포했거나 미커밋 상태에서 업그레이드했을 수 있기 때문입니다.

### helm history 와 helm get 하위 명령

먼저 `helm history` 로 리비전 흐름을 보고 `helm get` 의 하위 명령으로 필요한 조각만 꺼냅니다. 실습을 위해 `drift-demo` 차트를 리비전 1(`LOG_LEVEL=WARN`)로 설치한 뒤 리비전 2(`LOG_LEVEL=ERROR`)로 올린 상태입니다.

```bash
# 최근 리비전 5건의 상태와 설명을 봅니다
helm history myapp -n helm-drift-lab --max 5

# 리비전 1과 현재(리비전 2)의 사용자 입력 값을 비교합니다
helm get values myapp -n helm-drift-lab --revision 1
helm get values myapp -n helm-drift-lab

# 차트 기본값까지 합산한 최종 값과 훅, 메타데이터를 봅니다
helm get values myapp -n helm-drift-lab --all
helm get hooks myapp -n helm-drift-lab
helm get metadata myapp -n helm-drift-lab
```

```bash
# 결과
REVISION	UPDATED                 	STATUS    	CHART           	APP VERSION	DESCRIPTION     
1       	Tue Dec  1 22:27:07 2026	superseded	drift-demo-0.1.0	1.25.0     	Install complete
2       	Tue Dec  1 22:27:08 2026	deployed  	drift-demo-0.1.0	1.25.0     	Upgrade complete
USER-SUPPLIED VALUES:
config:
  logLevel: WARN
replicaCount: 2
USER-SUPPLIED VALUES:
config:
  logLevel: ERROR
replicaCount: 2
COMPUTED VALUES:
...
secret:
  apiToken: demo-secret-placeholder
...
---
# Source: drift-demo/templates/tests/test-connection.yaml
...
NAME: myapp
CHART: drift-demo
VERSION: 0.1.0
APP_VERSION: 1.25.0
ANNOTATIONS: 
LABELS: modifiedAt=1796131628,name=myapp,owner=helm,status=deployed,version=2
DEPENDENCIES: 
NAMESPACE: helm-drift-lab
REVISION: 2
STATUS: deployed
DEPLOYED_AT: 2026-12-01T22:27:08+09:00
APPLY_METHOD: server-side apply
```

`helm get manifest` 는 일반 리소스 매니페스트만 출력합니다. 훅 리소스는 `helm get hooks` 에 따로 담깁니다[^helm-get]. `helm get all` 은 values, hooks, manifest, notes 를 한꺼번에 출력해 터미널이 길어지고 비밀값이 화면에 노출됩니다. 두 리비전 사이에 매니페스트가 무엇이 바뀌었는지는 `--revision` 을 붙인 `diff -u` 로 확인합니다.

```bash
# 리비전 1과 2의 저장된 매니페스트 차이를 봅니다
diff -u \
  <(helm get manifest myapp -n helm-drift-lab --revision 1) \
  <(helm get manifest myapp -n helm-drift-lab --revision 2)
```

```bash
# 결과
--- /dev/fd/12	2026-12-01 22:27:57
+++ /dev/fd/13	2026-12-01 22:27:57
@@ -18,7 +18,7 @@
...
 data:
-  LOG_LEVEL: "WARN"
+  LOG_LEVEL: "ERROR"
...
@@ -58,7 +58,7 @@
...
           env:
             - name: LOG_LEVEL
-              value: "WARN"
+              value: "ERROR"
...
```

Helm 3(v3.18.4)에서는 `helm get metadata` 출력에 `APPLY_METHOD` 줄이 없습니다[^helm3-meta]. Helm 4 의 SSA(Server-Side Apply) 전환에 맞춰 추가된 항목이기 때문입니다.

### 릴리스 Secret 직접 디코딩과 비밀값 보호

작업 호스트에 `helm` 바이너리가 없는 상황이 있습니다. 또는 릴리스 객체의 전체 JSON 필드(`info`, `chart`, `config`, `manifest`, `hooks`)를 직접 검증해야 할 때도 있습니다. 릴리스가 `sh.helm.release.v1.<이름>.v<리비전>` Secret 에 저장되는 구조는 [Helm 릴리스 운영](Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md#1-릴리스와-리비전이-클러스터에-남는-모양) 1절에서 다뤘습니다.

여기서 `.data.release` 값을 꺼낼 때는 `base64 -d` 를 두 번 거친 뒤 `gunzip` 으로 풉니다. 첫 번째 base64 는 Kubernetes API 서버가 Secret 의 `.data` 맵 값을 직렬화하며 붙인 인코딩입니다. 두 번째 base64 는 Helm 의 `encodeRelease` 가 릴리스 JSON 을 gzip 압축한 뒤 문자열로 감싼 인코딩입니다[^helm-encode].

```bash
# 첫 번째 base64 -d 직후 앞 24바이트를 보면 gzip 의 base64 머리글(H4sI)이 보입니다
kubectl get secret sh.helm.release.v1.myapp.v2 -n helm-drift-lab \
  -o jsonpath='{.data.release}' | base64 -d | head -c 24; echo
```

실습 결과는 `H4sIAAAAAAAC/7RYb1OjOhf/` 였습니다. `H4sI` 는 gzip 매직 바이트(`0x1f 0x8b 0x08`)를 base64 로 인코딩한 첫 네 글자입니다. 파일로 저장하기 전에 반드시 서브셸에서 `umask 077` 을 걸어 본인 외 읽기 권한을 막습니다. 풀어낸 JSON 과 `helm get values`·`helm get manifest` 출력에는 비밀번호나 API 토큰이 평문이나 base64 로 들어 있습니다. 이 파일은 외부로 반출하지 않고 점검이 끝나면 삭제합니다.

```bash
# 본인만 읽을 수 있는 권한(0600)으로 릴리스 Secret 을 JSON 으로 풀어 둡니다
( umask 077
  kubectl get secret sh.helm.release.v1.myapp.v2 -n helm-drift-lab \
    -o jsonpath='{.data.release}' \
    | base64 -d | base64 -d | gunzip \
    > /tmp/helm-aug-helmdrift/release-v2.json
)

# 권한과 핵심 JSON 필드를 확인합니다
ls -l /tmp/helm-aug-helmdrift/release-v2.json
jq '{name, version, status: .info.status, apply_method, config, chart_secret: .chart.values.secret, hooks_count: (.hooks | length)}' \
  /tmp/helm-aug-helmdrift/release-v2.json
```

```bash
# 결과
-rw------- 1 user wheel 5153 Dec  1 22:27 /tmp/helm-aug-helmdrift/release-v2.json
{
  "name": "myapp",
  "version": 2,
  "status": "deployed",
  "apply_method": "ssa",
  "config": {
    "config": {
      "logLevel": "ERROR"
    },
    "replicaCount": 2
  },
  "chart_secret": {
    "apiToken": "demo-secret-placeholder"
  },
  "hooks_count": 1
}
```

`.chart.values.secret.apiToken` 이 평문 그대로 들어 있습니다. Helm 3 의 릴리스 JSON 에는 `apply_method` 키가 없습니다. 나머지 최상위 구조(`name`, `namespace`, `version`, `info`, `chart`, `config`, `manifest`, `hooks`)는 같습니다.



## 3. 릴리스 기록과 라이브 상태 비교

> `helm get manifest | kubectl diff -f -` 는 매니페스트가 정한 필드를 적용하면 무엇이 바뀌는지 보여 줍니다. 라이브에 추가만 한 필드는 `exit=0` 으로 지나가므로 `managedFields` 와 정규화 비교로 따로 찾습니다.

`helm get manifest` 와 `kubectl get -o yaml` 을 그대로 `diff` 하면 잡음이 쏟아져 실제 변경을 놓칩니다. 라이브 객체에는 `uid`, `resourceVersion`, `managedFields`, `status` 가 모두 들어 있습니다. 서버가 채운 기본값(`progressDeadlineSeconds`, `protocol: TCP`)도 함께 섞입니다.

### kubectl diff 의 동작과 종료 코드

`kubectl diff` 는 입력 매니페스트를 API 서버에 server-side dry-run 으로 적용해 봅니다[^k8s-declarative]. 그 결과(`MERGED`)와 현재 라이브 객체(`LIVE`)를 비교합니다[^kubectl-diff]. 서버 기본값과 mutating admission webhook 도 dry-run 단계에서 양쪽에 반영되므로 잡음이 거의 남지 않습니다[^k8s-dryrun].

종료 코드 규칙도 스크립트 판정에 유용합니다[^kubectl-diff].

- `0`: 입력을 적용해도 바뀔 것이 없습니다. 라이브가 기록과 완전히 같다는 뜻은 아닙니다.
- `1`: 하나 이상의 차이가 발견됐습니다.
- `2` 이상(`>1`): YAML 파싱 실패, 클러스터 접속 실패, 권한 부족 같은 오류가 발생했습니다.

드리프트가 없는 상태에서 먼저 실행해 기준선(`exit=0`)을 확인합니다. 그다음 `kubectl scale`, `kubectl set image`, `kubectl edit` 세 가지 수동 변경을 차례로 가하고 다시 비교합니다.

```bash
# 드리프트 전 기준선 확인 (차이 없음: exit=0)
helm get manifest myapp -n helm-drift-lab | kubectl diff -n helm-drift-lab -f -
echo "exit=$?"

# 수동 변경 세 가지를 가합니다 (replicas=4, 이미지 1.27, LOG_LEVEL=DEBUG)
kubectl scale deployment myapp -n helm-drift-lab --replicas=4
kubectl set image deployment/myapp -n helm-drift-lab app=nginx:1.27-alpine
kubectl edit deployment myapp -n helm-drift-lab   # LOG_LEVEL 을 ERROR 에서 DEBUG 로 수정

# 드리프트 후 다시 비교합니다 (차이 있음: exit=1)
helm get manifest myapp -n helm-drift-lab | kubectl diff -n helm-drift-lab -f -
echo "exit=$?"
```

```bash
# 결과
exit=0
...
--- /var/folders/.../T/LIVE-2067291379/apps.v1.Deployment.helm-drift-lab.myapp	2026-12-01 22:27:42
+++ /var/folders/.../T/MERGED-1838817648/apps.v1.Deployment.helm-drift-lab.myapp	2026-12-01 22:27:42
...
-  generation: 5
+  generation: 6
...
 spec:
   progressDeadlineSeconds: 600
-  replicas: 4
+  replicas: 2
...
       containers:
       - env:
         - name: LOG_LEVEL
-          value: DEBUG
-        image: nginx:1.27-alpine
+          value: ERROR
+        image: nginx:1.25-alpine
         imagePullPolicy: IfNotPresent
...
exit=1
```

부호 방향에 주의해야 합니다. `---` 가 현재 클러스터의 `LIVE` 상태이고 `+++` 가 `helm get manifest` 를 적용했을 때의 `MERGED` 상태입니다. 즉 `- replicas: 4` / `+ replicas: 2` 는 지금 클러스터가 4 이고 Helm 기록이 2 라는 뜻입니다. 잘못된 YAML 을 파이프로 넘기면 종료 코드 `2` 로 실패합니다.

출력 형식을 바꾸려면 환경 변수 `KUBECTL_EXTERNAL_DIFF` 에 원하는 diff 명령을 지정합니다[^kubectl-diff]. 기본값은 경로에 있는 `diff -u -N` 입니다.

```bash
# 문맥 줄을 1줄로 줄여서 비교합니다
KUBECTL_EXTERNAL_DIFF="diff -U 1 -N" \
  bash -c 'helm get manifest myapp -n helm-drift-lab | kubectl diff -n helm-drift-lab -f -'
```

실습에서는 출력 첫 줄에 `diff -U 1` 명령이 찍혔습니다. 위와 같은 `generation`, `replicas`, 환경 변수와 이미지 차이가 앞뒤 문맥 1줄씩만 달고 나왔습니다.

`kubectl diff` 는 API 서버에 dry-run `PATCH` 요청을 보냅니다. 읽기 전용(`get`·`list`) RBAC 계정에서는 `Forbidden` 오류(종료 코드 `>1`)로 막힐 수 있습니다. 그때는 아래 정규화 비교로 전환합니다.

### kubectl diff 가 놓치는 추가 필드

`exit=0` 을 「드리프트 없음」으로 읽으면 안 됩니다. 수동 변경을 `helm upgrade --force-conflicts` 로 되돌려 `exit=0` 을 확인한 뒤, 매니페스트에 없는 항목 셋을 추가하고 다시 비교했습니다.

```bash
kubectl set env deployment/myapp -n helm-drift-lab EXTRA=1
kubectl patch configmap myapp-config -n helm-drift-lab --type merge -p '{"data":{"ADDED_KEY":"x"}}'
kubectl patch deployment myapp -n helm-drift-lab --type merge \
  -p '{"spec":{"template":{"spec":{"nodeSelector":{"kubernetes.io/os":"linux"}}}}}'
helm get manifest myapp -n helm-drift-lab | kubectl diff -n helm-drift-lab -f -
echo "exit=$?"

# helm 이 아닌 manager 가 가진 항목을 모읍니다 (status 갱신은 제외)
kubectl get deploy,cm,svc,secret -n helm-drift-lab -l app.kubernetes.io/instance=myapp \
  -o json --show-managed-fields \
  | jq -r '.items[] | "\(.kind)/\(.metadata.name)" as $r | .metadata.managedFields[]
      | select(.manager!="helm" and .subresource!="status")
      | [$r, .manager, .operation, (.subresource // "-"), (.time // "-")] | @tsv'
```

```bash
# 결과 (diff 의 종료 코드, 이어서 helm 아닌 manager)
exit=0
Deployment/myapp	kubectl-patch	Update	-	2026-12-01T13:28:00Z
Deployment/myapp	kubectl-set	Update	-	2026-12-01T13:28:00Z
ConfigMap/myapp-config	kubectl-patch	Update	-	2026-12-01T13:28:00Z
```

세 항목은 모두 라이브에 남아 있었는데 `kubectl diff` 는 아무것도 출력하지 않았습니다. apply 방식의 비교는 매니페스트에 없고 이전에 적용한 적도 없는 라이브 필드를 지우지 않기 때문입니다[^k8s-declarative]. 그러면 `MERGED` 에도 그 필드가 남아 `LIVE` 와 같아집니다. Helm 3.18.4 로 설치한 릴리스에서도 추가한 필드는 보이지 않았습니다.

위 목록은 조사할 후보입니다. HPA 같은 컨트롤러의 정상 갱신도 섞입니다. 어느 필드인지는 각 항목의 `fieldsV1` 에서 확인합니다. 이 조회는 라벨이 붙은 네 종류만 보므로 다른 종류와 Helm 밖에서 새로 만든 객체는 따로 확인해야 합니다. 값까지 맞대려면 아래 정규화 비교에서 필드를 좁히지 말고 대상 블록 전체를 비교합니다.

### 정규화 비교와 폐쇄망 대안

dry-run 권한이 없거나 특정 필드만 추려 보고 싶을 때는 기록과 라이브를 같은 모양으로 바꿔 비교합니다. 설치된 도구에 따라 두 갈래로 나뉩니다. `yq` 로 서버 메타만 지우고 YAML 끼리 맞대면 키 순서와 들여쓰기, 따옴표 차이까지 잡히므로 JSON 으로 바꿔 키를 정렬합니다.

1. `jq` 사용: `kubectl create --dry-run=client -o json -f -` 로 멀티 YAML 을 JSON 으로 바꾼 뒤 `jq -S` 로 키를 정렬해 `diff -u` 합니다. `--dry-run=client` 는 객체를 만들지 않지만 API 서버에서 OpenAPI 스키마를 읽으므로 접속이 필요합니다. 빼면 객체를 실제로 만들려고 합니다.
2. `jq` 미설치 폐쇄망: `kubectl get -o jsonpath` 나 `-o go-template` 으로 필요한 값만 뽑아 기록과 대조합니다.

```bash
# 1) Deployment 의 replicas 와 컨테이너만 비교 (- 기록, + 라이브)
F='{replicas: .spec.replicas, containers: [.spec.template.spec.containers[] | {name, image, imagePullPolicy, env, ports, resources}]}'
diff -u \
  <(helm get manifest myapp -n helm-drift-lab | kubectl create --dry-run=client -o json -f - | jq -S "select(.kind==\"Deployment\") | $F") \
  <(kubectl get deploy myapp -n helm-drift-lab -o json | jq -S "$F")

# 2) jq 가 없을 때 핵심 값만 추출
kubectl get deploy myapp -n helm-drift-lab \
  -o jsonpath='replicas={.spec.replicas} image={.spec.template.spec.containers[0].image} env={.spec.template.spec.containers[0].env[0].value}{"\n"}'
kubectl get deploy myapp -n helm-drift-lab \
  -o go-template='{{range .spec.template.spec.containers}}{{.name}}={{.image}}{{range .env}} {{.name}}={{.value}}{{end}}{{"\n"}}{{end}}'
```

```bash
# 결과 (1번, 수동 변경 세 가지를 가한 직후)
...
-          "value": "ERROR"
+          "value": "DEBUG"
         }
       ],
-      "image": "nginx:1.25-alpine",
-      "imagePullPolicy": null,
+      "image": "nginx:1.27-alpine",
+      "imagePullPolicy": "IfNotPresent",
       "name": "app",
       "ports": [
         {
-          "containerPort": 80
+          "containerPort": 80,
+          "protocol": "TCP"
         }
       ],
...
-  "replicas": 2
+  "replicas": 4
 }

# 결과 (2번 jsonpath 및 go-template)
replicas=4 image=nginx:1.27-alpine env=DEBUG
app=nginx:1.27-alpine LOG_LEVEL=DEBUG
```

`imagePullPolicy` 와 `protocol: "TCP"` 는 API 서버가 채운 기본값이라 실제 드리프트가 아닙니다. `kubectl diff` 에서는 서버 dry-run 이 `MERGED` 에도 기본값을 채워 이런 가짜 차이가 사라집니다. 위 `F` 는 고른 필드만 보여 주므로 `nodeSelector` 같은 변경은 `F` 에 넣어야 보입니다.

다른 kind 는 `select` 만 바꾸면 안 됩니다. ConfigMap 에는 `.spec.template` 이 없어 `F` 를 쓰면 `Cannot iterate over null` 오류가 납니다. 필터와 라이브 조회 대상을 함께 바꿉니다. 아래는 위에서 키를 추가한 상태의 비교입니다.

```bash
diff -u \
  <(helm get manifest myapp -n helm-drift-lab | kubectl create --dry-run=client -o json -f - | jq -S 'select(.kind=="ConfigMap") | .data') \
  <(kubectl get cm myapp-config -n helm-drift-lab -o json | jq -S '.data')
```

결과에는 라이브(`+`) 쪽에 `"ADDED_KEY": "x"` 한 줄이 더해졌습니다. Secret 은 기록의 `stringData` 와 라이브의 `data`(base64)처럼 모양이 다를 수 있습니다. 비교하면 값이 화면에 찍히므로 터미널 기록과 저장 파일을 비밀값으로 다룹니다.



## 4. 차트 렌더와 릴리스 기록 비교

> 릴리스에 저장된 values 를 `helm template --skip-tests` 에 넣어 `helm get manifest` 와 비교하면, 값 변경과 무관하게 차트 파일 자체가 바뀌었는지를 가를 수 있습니다.

로컬 차트 디렉터리가 실제 배포된 버전과 어긋나 있으면 values 를 하나도 안 고쳐도 다음 업그레이드에서 예기치 않은 변경이 나갑니다. 같은 values 로 다시 렌더했을 때 릴리스 기록과 달라진다면 차트 템플릿이나 기본 `values.yaml` 이 수정된 것입니다.

로컬 `-f` 파일 렌더와 `get manifest` 의 비교는 [Helm values와 렌더 검증](Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md#5-배포된-릴리스의-values-확인) 5절에 있습니다. 새 값과 옛 값의 비교는 같은 문서 8절에 있습니다. 여기서는 **릴리스에 저장된 사용자 값 그대로** 차트를 재렌더해 차트 파일 변경만 분리합니다.

```bash
# 릴리스에 저장된 사용자 값을 제한된 권한으로 파일에 저장합니다
( umask 077; helm get values myapp -n helm-drift-lab -o yaml > /tmp/helm-aug-helmdrift/v.yaml )

# --skip-tests 없이 비교하면 test 훅 파드가 차이로 잡힙니다
diff -u \
  <(helm get manifest myapp -n helm-drift-lab) \
  <(helm template myapp ./drift-demo -n helm-drift-lab -f /tmp/helm-aug-helmdrift/v.yaml)

# --skip-tests 를 붙이면 테스트 훅이 제외됩니다
diff -u \
  <(helm get manifest myapp -n helm-drift-lab) \
  <(helm template myapp ./drift-demo -n helm-drift-lab -f /tmp/helm-aug-helmdrift/v.yaml --skip-tests)
```

```bash
# 결과 (--skip-tests 없음)
...
@@ -63,4 +63,17 @@
...
               memory: 16Mi
-
+---
+# Source: drift-demo/templates/tests/test-connection.yaml
...

# 결과 (--skip-tests 포함)
...
@@ -63,4 +63,3 @@
             requests:
               cpu: 10m
               memory: 16Mi
-
```

`--skip-tests` 를 빼면 `myapp-test-connection` 파드가 차이로 나타납니다. `helm get manifest` 는 모든 훅 리소스를 빼고 출력하고 훅은 `helm get hooks` 에 따로 보관하기 때문입니다[^helm-get]. `--skip-tests` 를 붙이면 `test` 훅이 빠져 끝의 빈 줄 하나(`diff -uB` 로 무시 가능)만 남습니다.

주의할 점이 하나 더 있습니다. `--skip-tests` 는 `"helm.sh/hook": test` 리소스만 건너뜁니다[^helm-template]. 차트에 `pre-upgrade` 나 `post-install` 같은 일반 훅이 있으면 `--skip-tests` 를 써도 `helm template` 에 남지만 `helm get manifest` 에는 없습니다.

그래서 일반 훅 리소스는 `helm get hooks` 출력과 차트의 훅 템플릿을 따로 대조해야 합니다. 실습에서 `pre-upgrade` ConfigMap 을 추가해 `helm template --skip-tests` 를 실행했을 때도 해당 훅이 출력됐습니다.

이제 차트 사본의 `templates/deployment.yaml` 에서 메모리 요청을 `16Mi` 에서 `64Mi` 로 바꾼 뒤 같은 명령을 실행합니다.

```bash
# 수정된 차트 디렉터리와 릴리스 기록을 비교합니다
diff -u \
  <(helm get manifest myapp -n helm-drift-lab) \
  <(helm template myapp ./drift-demo-modified -n helm-drift-lab -f /tmp/helm-aug-helmdrift/v.yaml --skip-tests)
```

```bash
# 결과
...
@@ -62,5 +62,4 @@
           resources:
             requests:
               cpu: 10m
-              memory: 16Mi
-
+              memory: 64Mi
```

로컬에서 `values` 를 고치지 않았는데도 메모리 요청 차이가 바로 드러났습니다. `--reuse-values` 를 쓸 계획이라면 새 차트 기본값이 빠지는 함정을 [Helm values와 렌더 검증](Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md#6-업그레이드-시-values-유지와-초기화) 6절에서 확인합니다.



## 5. 변경 주체 추적과 패치 예외

> 드리프트가 발견되면 `--show-managed-fields`, `rollout history`, ReplicaSet 생성 시각으로 어느 도구가 바꿨는지 단서를 모읍니다. 커스텀 리소스는 client-side apply 경로에서 3-way 병합을 쓰지 않아 라이브 변경이 업그레이드와 롤백 뒤에도 남을 수 있습니다.

차이를 찾은 뒤 바로 `helm upgrade` 로 덮어쓰면 안 됩니다. 장애 대응으로 임시 조정한 `replicas` 일 수 있습니다. 또는 Argo CD, CronJob, 외부 스크립트가 주기적으로 갱신하는 필드일 수도 있습니다.

### managedFields 와 롤아웃 이력으로 주체 추적

Kubernetes API 서버는 객체의 `.metadata.managedFields` 에 지금 각 필드를 어느 **manager** 가 소유하는지 남깁니다[^k8s-ssa]. 수정 이력을 쌓는 로그가 아닙니다. 다른 manager 가 값을 바꾸면 소유권이 넘어가 이전 항목에서 그 필드가 빠집니다. manager 이름은 사람이 아니라 도구나 작업 경로의 이름이므로 사람을 특정하려면 audit log 같은 별도 근거가 필요합니다.

기본 `kubectl get -o yaml` 은 `managedFields` 를 숨기므로 `--show-managed-fields` 를 명시해야 합니다. 항목에는 `manager`, 연산(`operation`), 하위 리소스(`subresource`), 시각(`time`)이 담깁니다[^k8s-mfe]. `time` 은 항목이 추가되거나 그 manager 가 항목 안의 필드를 바꾼 시각입니다. 필드마다 따로 남지는 않습니다. 아래 `scale` 항목처럼 비어 있을 수도 있습니다.

3절에서 `scale`, `set image`, `edit` 을 거친 Deployment `myapp` 의 이력을 확인합니다. 별도로 `kubectl apply` 를 실행한 ConfigMap `myapp-config` 도 함께 살핍니다.

```bash
# manager · operation · subresource · time 네 열만 탭으로 정리해 봅니다
kubectl get deploy myapp -n helm-drift-lab -o json --show-managed-fields \
  | jq -r '.metadata.managedFields[] | [.manager, .operation, (.subresource // "-"), .time] | @tsv'

# 어떤 필드를 소유하는지 YAML 로 상세 확인합니다
kubectl get deploy myapp -n helm-drift-lab -o yaml --show-managed-fields

# Deployment 롤아웃 이력과 ReplicaSet 생성 시각·이미지를 맞댑니다
kubectl rollout history deploy/myapp -n helm-drift-lab
kubectl get rs -n helm-drift-lab -l app.kubernetes.io/instance=myapp \
  --sort-by=.metadata.creationTimestamp \
  -o custom-columns='REV:.metadata.annotations.deployment\.kubernetes\.io/revision,CREATED:.metadata.creationTimestamp,REPLICAS:.spec.replicas,IMAGE:.spec.template.spec.containers[0].image'
```

```bash
# 결과 (managedFields 요약)
helm	Apply	-	2026-12-01T13:27:08Z
kubectl	Update	scale	
kubectl-set	Update	-	2026-12-01T13:27:24Z
kubectl-edit	Update	-	2026-12-01T13:27:27Z
k3s	Update	status	2026-12-01T13:27:31Z

# 결과 (ReplicaSet 시간순. rollout history 는 리비전 1~4 의 CHANGE-CAUSE 가 모두 <none>)
...
REV   CREATED                REPLICAS   IMAGE
1     2026-12-01T13:27:07Z   0          nginx:1.25-alpine
2     2026-12-01T13:27:08Z   0          nginx:1.25-alpine
3     2026-12-01T13:27:24Z   0          nginx:1.27-alpine
4     2026-12-01T13:27:27Z   4          nginx:1.27-alpine
```

YAML 출력에서 `kubectl`/`scale` 항목의 `fieldsV1` 에는 `f:spec` 아래 `f:replicas` 만 있었고 `time` 키가 없었습니다. 실측 결과에서는 도구마다 다른 관리자 이름이 찍혔습니다.

| 실측 관리자 | 연산과 하위 리소스 | 원인 작업 |
|---|---|---|
| `helm` | `Apply` (Helm 4 SSA) / `Update` (CSA) | `helm install` 또는 `helm upgrade` |
| `kubectl` | `Update` / `scale` | `kubectl scale` 로 `.spec.replicas` 수정 |
| `kubectl-set` | `Update` / `-` | `kubectl set image` 로 컨테이너 이미지 교체 |
| `kubectl-edit` | `Update` / `-` | `kubectl edit` 로 환경 변수 직접 편집 |
| `kubectl-client-side-apply` | `Update` / `-` | `kubectl apply` 실행 (`myapp-config` 별도 실측) |
| `k3s` | `Update` / `status` | 컨트롤러 상태 갱신 (표준 클러스터는 `kube-controller-manager`) |

같은 차트를 `--server-side=false` (클라이언트 측 적용)로 별도 설치했을 때는 `helm` 의 연산이 `Update` 로 기록됐습니다.

ReplicaSet 리비전 3 의 생성 시각(`13:27:24Z`)은 `kubectl-set` 의 시각과 일치합니다. 그래서 `set image` 가 Helm 리비전 2 적용(`13:27:08Z`) 뒤에 일어났다고 좁힐 수 있습니다. 다만 덮인 이전 변경은 `managedFields` 에 남지 않아 전체 순서를 복원하지는 못합니다. 실습에서도 `scale` 뒤에 다른 manager(`--field-manager=someone-else`)가 `replicas` 를 patch 하자 `kubectl`/`scale` 항목이 사라졌습니다.

### last-applied 와 다른 어노테이션 확인

어노테이션에는 외부 도구가 남긴 흔적이 있을 수 있습니다. 그중 `kubectl.kubernetes.io/last-applied-configuration` 은 `kubectl apply`(클라이언트 측)가 마지막으로 적용한 내용을 통째로 담아 길기 때문에 빼고 봅니다. Helm 밖에서 이 방식으로 만든 리소스는 `helm get manifest` 가 없으므로 이 어노테이션을 꺼내 라이브와 맞댑니다.

```bash
# last-applied 를 뺀 나머지 어노테이션을 봅니다
kubectl get deploy myapp -n helm-drift-lab -o json \
  | jq -r '(.metadata.annotations // {}) | to_entries[] | select(.key|test("last-applied")|not) | "\(.key)=\(.value)"'

# data.a=1 로 apply 한 뒤 patch 로 2 로 바꾼 ConfigMap 의 마지막 apply 내용을 봅니다
kubectl apply view-last-applied cm/plain -n helm-drift-lab
```

첫 명령은 `meta.helm.sh/release-name`, `meta.helm.sh/release-namespace`, `deployment.kubernetes.io/revision` 세 개를 출력했습니다. 라이브는 `a: "2"` 였지만 둘째 명령은 마지막으로 apply 한 `a: "1"` 이 든 YAML 을 보여 줬습니다.

Helm 4.1.4(SSA)와 Helm 3.18.4 로 설치한 ConfigMap 에는 이 어노테이션이 없었습니다. `kubectl apply --server-side` 로 새로 만든 ConfigMap 에도 없었습니다. 따라서 어노테이션이 없다고 수동 변경이 없었던 것은 아니며 `patch` 나 `scale` 은 여기에 반영되지 않습니다. Secret 의 last-applied 에는 적용한 비밀값이 들어갈 수 있으므로 출력을 비밀값으로 다룹니다.

외부 자동화 장치가 의심되면 클러스터의 Argo CD Application(`kubectl get applications.argoproj.io -A`)을 확인합니다. CronJob(`kubectl get cronjob -A`)과 배포 호스트의 cron·systemd 서비스도 함께 보아야 다음 동기화 때 값이 다시 덮이는 일을 막습니다.

### 커스텀 리소스의 JSON 병합 패치 예외

Deployment 같은 내장 리소스에서 수동 변경이 다음 업그레이드 때 어떻게 처리되는지는 [Helm 릴리스 운영](Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md#7-직접-고친-값과-upgrade-충돌) 7절에 있습니다. Helm 3 는 이전·새 매니페스트와 라이브 상태를 쓰는 3-way 전략적 병합 패치를 씁니다. Helm 4 는 SSA 를 기본으로 씁니다.

그러나 **커스텀 리소스**(Custom Resource, CR)는 예외입니다. CR 은 사용자가 등록한 종류의 객체라 전략적 병합에 필요한 Go 구조체 태그가 없습니다.

새 종류를 등록하는 객체가 **CRD**(CustomResourceDefinition)입니다. CRD 가운데 예외에 해당하는 것은 옛 `apiextensions.k8s.io/v1beta1` 타입뿐입니다.

`apiextensions.k8s.io/v1` CRD 는 Helm 의 내장 타입 목록(`pkg/kube/converter.go`)에 등록돼 3-way 로 처리됩니다[^helm3-patch]. Helm 3.18.4 실측에서도 템플릿에 둔 v1 CRD 의 라벨 `keep: chart` 를 라이브에서 `live` 로 바꾼 뒤 upgrade 하자 `chart` 로 돌아왔습니다. 차트의 [`crds/` 폴더에 둔 CRD](Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9E%91%EC%84%B1.md#helmignore-와-crds) 는 패치 방식과 상관없이 upgrade 대상이 아닙니다.

v3.18.4 `pkg/kube/client.go` 의 `createPatch` 에는 `isUnstructured || isCRD`(`v1beta1`) 분기가 있습니다. 여기서 `threeWayMergeForUnstructured` 가 `false` 면 2-way JSON 병합 패치(`jsonpatch.CreateMergePatch(oldData, newData)`)를 만듭니다. `upgrade` 가 부르는 `Client.Update` 는 `false` 를 넘깁니다[^helm3-patch]. 패치를 라이브 상태 없이 이전·새 매니페스트로만 계산하므로 결과가 이렇게 갈립니다.

- 두 매니페스트 사이에 값이 달라진 필드는 패치에 들어가 라이브 값을 덮습니다.
- 두 매니페스트에서 값이 같은 필드는 라이브에서 고쳐도 패치에 없어 남을 수 있습니다.
- 라이브에만 추가한 필드도 남을 수 있습니다.

Helm 4 에서도 Helm 3 로 설치된 릴리스를 기본값(`--server-side=auto`)으로 올리면 CSA 경로를 이어가므로 CR 예외가 적용됩니다.

### rollback 의 패치 규칙

`helm rollback` 은 라이브를 이전 리비전 상태로 통째로 되돌리지 않습니다. v3.18.4 `pkg/action/rollback.go` 는 upgrade 와 같은 `KubeClient.Update` 를 부릅니다[^helm3-patch]. Helm 3.18.4 에서 라이브를 고친 뒤 리비전 1로 되돌린 실측은 다음과 같습니다.

| 대상 | 라이브 수동 변경 | rollback 뒤 |
|---|---|---|
| CR (두 리비전의 `color` 는 다르고 `size: 1` 은 같음) | `color: green`, `size: 9`, `extra: live` | `color` 는 리비전 1의 `red` 로 복원, `size: 9` 와 `extra: live` 유지 |
| Deployment | `replicas` 를 4로 변경, `EXTRA` env 추가 | 매니페스트가 정한 `replicas` 는 2로 복원, `EXTRA` 유지 |

Helm 4.1.4 의 SSA 릴리스에서는 `kubectl scale` 이 `replicas` 를 소유한 상태로 `helm rollback myapp 1` 을 실행하자 conflict 로 실패했습니다. 이력에는 `failed` 리비전이 남았고 ConfigMap 은 이미 리비전 1 값으로 바뀌어 일부만 적용된 상태였습니다. `--force-conflicts` 를 붙이자 성공해 `replicas` 가 2로 돌아왔지만 앞에서 추가한 `EXTRA`, `nodeSelector`, `ADDED_KEY` 는 남았습니다. 그래서 롤백 전에도 라이브 비교와 추가 필드 확인이 필요합니다.



## 6. helm-diff 플러그인과 폐쇄망 반입

> `helm-diff` 플러그인이 있으면 `diff upgrade`, `diff revision`, `diff rollback` 으로 차이를 컬러 출력할 수 있습니다. 다만 기본값은 릴리스 기록과 비교하므로 차트가 선언한 필드의 드리프트까지 보려면 `--three-way-merge` 를 붙여야 합니다.

리소스가 수십 개인 차트마다 `helm get manifest` 와 `diff` 를 파이프로 엮으면 Secret 값이 그대로 노출되거나 비교 과정이 번거로워집니다. 플러그인을 쓸 수 있는 환경에서는 `helm-diff` 로 이 작업을 줄입니다. 먼저 작업 호스트에 플러그인이 깔려 있는지 확인합니다.

```bash
# 설치된 Helm 플러그인 목록을 확인합니다
helm plugin list
```

깨끗한 환경에서는 `NAME`, `VERSION`, `TYPE`, `APIVERSION`, `PROVENANCE`, `SOURCE` 열 헤더만 출력됐습니다. Helm 3 의 열 헤더는 `NAME`, `VERSION`, `DESCRIPTION` 셋입니다.

### 주요 명령과 라이브 비교 옵션

`helm-diff` 가 설치돼 있을 때 주로 쓰는 명령은 세 가지입니다[^helm-diff-readme]. 아래 명령은 로컬 실습에 플러그인을 깔지 않아 출력을 실측하지 않았습니다. 대신 `databus23/helm-diff` v3.15.15 공식 README 와 소스(`cmd/upgrade.go`)를 대조해 적었습니다.

```bash
# 업그레이드 미리보기 (기본은 저장된 릴리스 기록과 비교, Secret 값은 가림)
#   --suppress-secrets   Secret 리소스 내용을 출력에서 숨깁니다 (-q)
#   --context 2          바뀐 줄 앞뒤 2줄만 출력합니다
helm diff upgrade myapp ./drift-demo \
  -n helm-drift-lab \
  -f values-prod.yaml \
  --suppress-secrets \
  --context 2

# 클러스터 라이브 상태에서 차트가 선언한 필드의 드리프트를 함께 봅니다 (차트에 없는 추가 필드는 못 잡음)
#   --three-way-merge        마지막 릴리스 기록 대신 라이브 상태 기준으로 패치 결과를 비교합니다
#   --three-way-merge-mode   auto(기본) · server(dry-run 패치 권한 필요) · client(읽기 전용)
helm diff upgrade myapp ./drift-demo \
  -n helm-drift-lab \
  -f values-prod.yaml \
  --three-way-merge \
  --three-way-merge-mode client \
  --suppress-secrets

# 두 리비전 비교 및 롤백 미리보기
helm diff revision myapp 1 2 -n helm-drift-lab --suppress-secrets
helm diff rollback myapp 1 -n helm-drift-lab --suppress-secrets
```

가장 흔한 오해는 `helm diff upgrade` 가 클러스터의 라이브 리소스와 비교한다고 여기는 것입니다. 기본 `helm diff upgrade` 는 **마지막 배포된 릴리스 기록**과 새 렌더 결과만 비교합니다[^helm-diff-readme]. 수동 드리프트가 있더라도 기본 실행에는 나타나지 않습니다.

차트가 선언한 필드의 드리프트까지 보려면 `--three-way-merge` 를 켭니다[^helm-diff-readme]. `HELM_DIFF_THREE_WAY_MERGE=true` 도 같은 동작입니다. 다만 차트에 없는 추가 필드는 어느 모드에서도 잡지 못하므로 3절의 `managedFields` 와 정규화 비교로 확인합니다. `--three-way-merge-mode` 기본값 `auto` 는 서버 dry-run 을 시도하고 권한이 없으면 `client` 로 내려갑니다. `client` 는 읽기 전용에서도 돌지만 서버 기본값과 mutating webhook 은 반영하지 못합니다.

### 폐쇄망 오프라인 반입 절차

인터넷이 막힌 폐쇄망에서는 GitHub URL 로 `helm plugin install` 을 실행할 수 없습니다. 인터넷이 되는 환경에서 OS·아키텍처에 맞는 릴리스 아카이브(`.tgz`)를 내려받아 반입한 뒤 로컬 경로로 설치합니다[^helm-diff-readme]. Helm 3 와 Helm 4 의 반입 절차가 다릅니다.

```bash
# Helm 3 폐쇄망 반입: 아카이브를 풀면 diff/ 디렉터리가 나오며 그 경로를 설치합니다
tar xzf helm-diff-linux-amd64.tgz
helm plugin install ./diff

# Helm 4: 인터넷이 되는 호스트에서 메인테이너 공개키를 받아 반입합니다
curl -sL https://github.com/databus23.gpg -o pubkey.asc

# 작업 호스트: 키를 가져오고 지문을 확인합니다
gpg --import pubkey.asc
gpg --list-keys --with-fingerprint EA17A2A206AFF8CD   # C5645EF4 7482257A 1F806D2B EA17A2A2 06AFF8CD 여야 합니다

# 확인한 키를 Helm 이 읽는 바이너리 키링으로 내보냅니다
gpg --export EA17A2A206AFF8CD > databus23.gpg

# 같은 폴더에 .prov 를 두고 버전이 든 원래 파일명 그대로 설치합니다
helm plugin install diff-3.15.15-linux-amd64.tgz --keyring ./databus23.gpg
```

Helm 4.1.4 의 `helm plugin install ./diff` 는 폴더를 복사하지 않고 development mode symlink 로 연결합니다. 실측에서 원본 `diff/` 폴더를 옮기자 `helm plugin list` 가 비고 `helm diff` 가 `unknown command "diff"` 로 실패했습니다. 그래서 계속 둘 위치에 압축을 풉니다.

Helm 4 는 검증할 때 아카이브 파일명을 `.prov` 안에 기록된 체크섬 항목과 맞대므로 파일명을 바꾸면 안 됩니다. 플러그인 출처(provenance) 검증이 기본값입니다[^helm-diff-readme].

Helm 4.1.4 기준 `--keyring` 에는 바이너리 형식 키를 줍니다. 임시 키로 서명한 차트를 `helm verify` 로 확인했습니다. 바이너리 export 는 통과했고 ASCII armored 파일과 `pubring.kbx` 는 `failed to load keyring` 으로 실패했습니다. 공식 문서에 따르면 Helm 4.3.0+ 는 검증 때 armored 와 `pubring.kbx` 도 읽습니다[^helm-prov]. 반입이 막힌 망이라면 3절의 `kubectl diff` 와 추가 필드 확인, 4절의 `helm template --skip-tests` 로 진단합니다.



## 7. 폐쇄망 현장 점검 순서

> 고객사나 폐쇄망 클러스터에 들어가면 도구·컨텍스트 확인부터 변경 단서 수집까지 6단계 순서로 저장된 객체를 바꾸지 않고 상태를 먼저 고정합니다.

현장에서는 릴리스 하나를 보려다 잘못된 클러스터 컨텍스트에 붙거나 변경 전 기록 없이 업그레이드해 원인을 잃는 사고가 잦습니다. 아래 6단계는 객체를 저장하지 않습니다. 다만 4·5단계의 `kubectl diff` 는 서버 dry-run 요청이라 `patch` 권한(없는 객체는 `create`)이 필요하고[^k8s-declarative] admission 도 거칩니다. 예시는 대표 객체를 보므로 모든 차이를 잡아 주지는 않습니다.

1. 도구 버전과 컨텍스트 확인: Helm 버전, 현재 `kubectl` 컨텍스트, `helm-diff` 플러그인 유무를 확인합니다.
2. 릴리스 목록과 이력 확인: 대상 네임스페이스의 모든 릴리스 상태(`deployed`, `failed`, `pending-*`)와 최근 이력을 봅니다.
3. 릴리스 기록 백업: `umask 077` 로 권한을 잠근 디렉터리에 `values`, `manifest`, `hooks` 를 저장합니다.
4. 릴리스 기록 대 라이브 비교: `kubectl diff` 와 helm 아닌 manager 조회를 함께 돌리고 권한이 없으면 `jq -S` 나 `jsonpath` 로 대조합니다.
5. 차트 렌더 비교: 저장된 `values` 로 `helm template --skip-tests` 를 돌려 차트 변경을 분리합니다. 업그레이드 직전이면 그 렌더를 라이브와도 비교합니다(쌍 3).
6. 변경 단서 수집: 차이가 난 리소스의 `--show-managed-fields` 와 `rollout history` 를 기록합니다. ReplicaSet 생성 시각은 5절의 `get rs` 명령으로 확인합니다.

```bash
# 1단계: 버전, 플러그인, 컨텍스트 확인
helm version --short
kubectl version --client
kubectl config current-context
helm plugin list

# 2단계: 릴리스 목록과 이력 확인
helm list -n helm-drift-lab        # Helm 3 에서는 -a 를 붙입니다
helm history myapp -n helm-drift-lab --max 10

# 3단계: 릴리스 기록 백업 (비밀값 보호를 위해 umask 077 적용)
( umask 077
  mkdir -p /tmp/helm-check-myapp
  helm get values myapp -n helm-drift-lab -o yaml > /tmp/helm-check-myapp/v.yaml
  helm get manifest myapp -n helm-drift-lab > /tmp/helm-check-myapp/manifest.yaml
  helm get hooks myapp -n helm-drift-lab > /tmp/helm-check-myapp/hooks.yaml
)

# 4단계: 릴리스 기록 vs 라이브 비교
kubectl diff -n helm-drift-lab -f /tmp/helm-check-myapp/manifest.yaml

# 4단계: 추가만 한 필드의 후보 (diff 가 exit=0 이어도 확인합니다)
kubectl get deploy,cm,svc,secret -n helm-drift-lab -l app.kubernetes.io/instance=myapp \
  -o json --show-managed-fields \
  | jq -r '.items[] | "\(.kind)/\(.metadata.name)" as $r | .metadata.managedFields[]
      | select(.manager!="helm" and .subresource!="status") | [$r, .manager, (.time // "-")] | @tsv'
# 4단계 대안: patch 권한이 없으면 kind 별로 정규화해 비교합니다 (ConfigMap 예)
diff -u \
  <(kubectl create --dry-run=client -o json -f /tmp/helm-check-myapp/manifest.yaml | jq -S 'select(.kind=="ConfigMap") | .data') \
  <(kubectl get cm myapp-config -n helm-drift-lab -o json | jq -S '.data')

# 5단계: 차트 렌더 vs 릴리스 기록 비교
diff -u /tmp/helm-check-myapp/manifest.yaml \
  <(helm template myapp ./drift-demo -n helm-drift-lab -f /tmp/helm-check-myapp/v.yaml --skip-tests)

# 5단계: 쌍 3 (-f 에는 이번 업그레이드에 쓸 values 를 넣습니다)
helm template myapp ./drift-demo -n helm-drift-lab -f /tmp/helm-check-myapp/v.yaml --skip-tests \
  | kubectl diff -n helm-drift-lab -f -

# 6단계: 드리프트 변경 단서 수집 (ReplicaSet 생성 시각은 5절의 get rs 명령 사용)
kubectl get deploy myapp -n helm-drift-lab -o json --show-managed-fields \
  | jq -r '.metadata.managedFields[] | [.manager, .operation, (.subresource // "-"), .time] | @tsv'
kubectl rollout history deploy/myapp -n helm-drift-lab
```

점검을 마치면 `/tmp/helm-check-myapp` 백업 디렉터리는 작업 호스트 밖으로 옮기지 말고 즉시 삭제합니다. 2단계의 `helm list` 는 Helm 4 에서 모든 상태가 기본이고 `-a` 를 주면 `unknown shorthand flag` 오류가 납니다. Helm 3 에서는 `pending-*` 나 `uninstalled` 까지 보려고 `-a` 를 붙입니다.



## 결정 치트시트

> 확인하려는 대상과 환경 제약에 따라 고를 명령을 한 표로 묶었습니다.

| 상황 | 선택 | 이유 |
|---|---|---|
| 매니페스트가 정한 필드의 드리프트 검출 (3절) | `helm get manifest \| kubectl diff -f -` | 서버 dry-run 으로 기본값 잡음 없이 적용하면 바뀔 것만 출력 |
| 라이브에 추가만 한 필드 찾기 (3절) | `--show-managed-fields` 에서 helm 아닌 manager 조회 + 정규화 비교 | `kubectl diff` 는 `exit=0` 으로 지나감 |
| `kubectl diff` 가 권한 오류로 막힐 때 (3절) | `kubectl create --dry-run=client -o json` + `jq -S` | 읽기 전용 권한으로 핵심 스펙만 정렬 비교 |
| `jq` 가 없는 최소 폐쇄망 (3절) | `kubectl get -o jsonpath` 또는 `-o go-template` | `kubectl` 단독으로 이미지·레플리카·환경 변수 추출 |
| 로컬 차트 파일이 바뀌었는지 확인 (4절) | `helm get values` + `helm template --skip-tests` | 저장된 값으로 재렌더해 차트 변경과 값 변경을 분리 |
| `helm` 없이 릴리스 원본 JSON 확인 (2절) | `sh.helm.release.v1.*` Secret `base64 -d \| base64 -d \| gunzip` | K8s Secret 과 Helm 이중 base64·gzip 해제 |
| 드리프트를 만든 도구와 시각의 단서 (5절) | `--show-managed-fields` + `get rs --sort-by` | 현재 소유 `manager`·`time` 과 ReplicaSet 이력 교차 확인 |
| `helm-diff` 로 차트가 선언한 필드의 라이브 드리프트까지 미리보기 (6절) | `helm diff upgrade --three-way-merge --suppress-secrets` | 기본 `diff upgrade` 는 라이브가 아니라 릴리스 기록만 비교. 차트에 없는 추가 필드는 이 옵션으로도 못 잡음 |



## 실무 적용 포인트

> 변경 작업 전에 릴리스 기록과 라이브 상태의 차이를 먼저 갈라 두고 비밀값이 든 임시 출력은 권한을 잠근 뒤 정리합니다.

### 한 가지 실행

운영 릴리스를 업그레이드하거나 롤백하기 직전에 `helm get manifest <rel> -n <ns> | kubectl diff -n <ns> -f -` 를 표준 점검표에 고정합니다. `1` 이면 `--show-managed-fields` 로 어느 manager 가 바꿨는지부터 확인합니다. `0` 이어도 바로 진행하지 않고 helm 아닌 manager 가 추가한 필드를 확인합니다.

### 사용하는 상황

- 폐쇄망 고객사에서 `helm-diff` 플러그인 없이 배포 전 드리프트를 점검할 때
- 긴급 장애 대응으로 `kubectl scale`·`kubectl set image`·`kubectl edit` 을 실행한 뒤 정기 배포를 재개할 때
- 로컬 차트 저장소와 클러스터에 실제로 떠 있는 릴리스가 같은 버전인지 검증할 때

### 주의할 점

- `helm get values`, `helm get manifest`, 디코딩한 릴리스 JSON 에는 비밀번호와 토큰이 평문이나 base64 로 남습니다. 파일 저장 시 `umask 077` 을 쓰고 점검 직후 삭제하며 외부로 반출하지 않습니다.
- `helm diff upgrade` 는 `--three-way-merge` 를 주지 않으면 라이브 드리프트를 보여 주지 않습니다.
- `helm template --skip-tests` 는 `test` 훅만 빼고 `pre-upgrade` 같은 일반 훅은 출력합니다. 훅 차이는 `helm get hooks` 와 따로 맞댑니다.
- 커스텀 리소스(와 옛 `v1beta1` CRD)는 Helm 3 의 업그레이드와 롤백에서 2-way JSON 병합 패치를 쓰므로 라이브 변경이 남을 수 있습니다.



## 면접 질문

> 세 상태 비교와 릴리스 Secret 구조, `kubectl diff` 와 `helm-diff` 의 차이, `managedFields` 추적에 관한 질문입니다.

1. Helm 릴리스의 `.data.release` 를 `kubectl get secret` 으로 꺼낼 때 `base64 -d` 를 두 번 실행하는 이유는 무엇입니까?
2. `helm get manifest | kubectl diff -f -` 와 `kubectl get -o yaml` 단순 비교는 어떤 차이가 있으며 `kubectl diff` 의 종료 코드 `0`, `1`, `2` 는 각각 무엇을 뜻합니까?
3. `helm diff upgrade` 를 기본 옵션으로 실행했을 때 클러스터에서 수동으로 `kubectl scale` 한 드리프트가 보이지 않는 이유와 해결 옵션은 무엇입니까?
4. Helm 3 업그레이드에서 Deployment 와 커스텀 리소스(CR)의 라이브 수동 변경이 다르게 동작할 수 있는 이유는 무엇입니까?



## 정답 (자답 후 펼치기)

> 위 질문 4개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — 릴리스 Secret 이중 base64

Helm 은 릴리스 객체를 JSON 으로 직렬화하고 gzip 으로 압축한 뒤 `encodeRelease` 에서 한 번 base64 인코딩해 문자열로 만듭니다. 이 바이트를 Kubernetes Secret 의 `Data["release"]` 에 저장하면 API 서버가 `.data` 를 직렬화하며 다시 base64 인코딩합니다.

따라서 첫 번째 `base64 -d` 는 Kubernetes Secret 인코딩을 벗겨 `H4sI...` 문자열을 얻습니다. 두 번째 `base64 -d` 가 Helm 인코딩을 벗겨 `gunzip` 으로 풀 수 있는 gzip 스트림을 돌려줍니다.

### 정답 2 — kubectl diff 와 종료 코드

`kubectl get -o yaml` 출력에는 `uid`, `resourceVersion`, `managedFields`, `status` 가 포함됩니다. API 서버가 채운 기본값(`progressDeadlineSeconds`, `protocol: TCP`)도 섞여 단순 `diff` 는 잡음이 많습니다.

반면 `kubectl diff` 는 매니페스트를 server-side dry-run 으로 적용한 결과(`MERGED`)와 라이브 상태(`LIVE`)를 비교합니다. `MERGED` 에도 서버 기본값과 mutating webhook 이 반영돼 단순 비교의 잡음이 줄어듭니다. 다만 라이브에 추가만 한 필드는 `MERGED` 에도 남아 보이지 않습니다. 종료 코드는 `0` 이 적용할 변경 없음, `1` 이 차이 있음, `2` 이상(`>1`)이 오류입니다.

### 정답 3 — helm diff 라이브 비교 옵션

`helm diff upgrade` 는 기본적으로 마지막으로 배포된 릴리스 기록(Secret 의 매니페스트)과 새 렌더 결과만 비교합니다. 클러스터 라이브 리소스를 읽지 않으므로 Helm 밖에서 `kubectl scale` 로 바꾼 값은 출력에 나타나지 않습니다.

차트가 선언한 필드의 라이브 드리프트까지 비교하려면 `--three-way-merge` 옵션(또는 `HELM_DIFF_THREE_WAY_MERGE=true`)을 켭니다. 읽기 전용 권한만 있다면 `--three-way-merge-mode client` 를 함께 지정합니다. 다만 차트에 없는 필드를 라이브에 추가만 한 변경은 잡지 못하므로 `managedFields` 와 정규화 비교로 따로 확인합니다.

### 정답 4 — 커스텀 리소스 패치 예외

Deployment 같은 Kubernetes 내장 리소스는 Go 구조체 메타데이터로 이전·새 매니페스트와 라이브 상태를 함께 쓰는 3-way 전략적 병합 패치를 생성합니다.

반면 커스텀 리소스는 전략적 병합 패치가 지원되지 않습니다. 옛 `v1beta1` CRD 타입도 같은 분기를 타지만 `apiextensions.k8s.io/v1` CRD 는 3-way 입니다. Helm 3 의 `Client.Update` 는 `threeWayMergeForUnstructured` 에 `false` 를 넘겨 이전·새 매니페스트 둘만 비교하는 2-way JSON 병합 패치로 내려갑니다. 그 결과 두 매니페스트에서 값이 같은 필드는 패치에서 빠지므로 라이브에서 고치거나 추가한 값이 업그레이드 뒤에도 남을 수 있습니다.



## 참고 자료

[^helm-get]: Helm Documentation. "helm get". <https://helm.sh/docs/helm/helm_get/>. `manifest`, `values`, `hooks`, `metadata`, `all` 하위 명령 구분.
[^helm3-meta]: Helm v3.18.4 소스 `cmd/helm/get_metadata.go`. <https://github.com/helm/helm/blob/v3.18.4/cmd/helm/get_metadata.go>. Helm 3 메타데이터 출력에 `APPLY_METHOD` 항목이 없음을 확인.
[^helm-encode]: Helm v3.18.4 소스 `pkg/storage/driver/util.go` (`encodeRelease`) 및 `pkg/storage/driver/secrets.go` (`newSecretsObject`). <https://github.com/helm/helm/blob/v3.18.4/pkg/storage/driver/util.go> · <https://github.com/helm/helm/blob/v3.18.4/pkg/storage/driver/secrets.go>.
[^kubectl-diff]: Kubernetes Documentation. "kubectl diff". <https://kubernetes.io/docs/reference/kubectl/generated/kubectl_diff/>. `KUBECTL_EXTERNAL_DIFF`, 종료 코드 `0`/`1`/`>1` 규약.
[^helm-template]: Helm Documentation. "helm template". <https://helm.sh/docs/helm/helm_template/>. `--skip-tests` 는 테스트 훅만 렌더링에서 제외.
[^k8s-ssa]: Kubernetes Documentation. "Server-Side Apply". <https://kubernetes.io/docs/reference/using-api/server-side-apply/>. `.metadata.managedFields` 와 필드 소유권 이동, `last-applied-configuration` 과의 차이.
[^k8s-mfe]: Kubernetes API Reference. "ManagedFieldsEntry". <https://kubernetes.io/docs/reference/kubernetes-api/definitions/managed-fields-entry-v1-meta/>. `manager`, `operation`, `subresource`, `time` 필드의 뜻.
[^k8s-declarative]: Kubernetes Documentation. "Declarative Management of Kubernetes Objects Using Configuration Files". <https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/>. `diff` 의 server-side dry-run 과 필요 권한, apply 의 라이브 필드 유지 규칙.
[^k8s-dryrun]: Kubernetes Documentation. "Kubernetes API Concepts — Dry-run". <https://kubernetes.io/docs/reference/using-api/api-concepts/#dry-run>. `?dryRun=All` 이 admission controller·webhook, 기본값 채움, merge 를 거치고 저장은 생략함.
[^helm3-patch]: Helm v3.18.4 소스 `pkg/kube/client.go` 481~483행(`Client.Update` 가 `threeWayMerge=false` 전달)·640~693행(`createPatch`), `pkg/kube/converter.go`(`apiextensions/v1` 등록), `pkg/action/rollback.go` 191행. <https://github.com/helm/helm/blob/v3.18.4/pkg/kube/client.go> · <https://github.com/helm/helm/blob/v3.18.4/pkg/kube/converter.go> · <https://github.com/helm/helm/blob/v3.18.4/pkg/action/rollback.go>.
[^helm-prov]: Helm Documentation. "Helm Provenance and Integrity". <https://helm.sh/docs/topics/provenance/>. 기본 전제는 바이너리 PGP 키이며 Helm 4.3.0+ 는 검증 시 ASCII armored 공개키 링과 GnuPG keybox(`pubring.kbx`)도 변환 없이 읽음.
[^helm-diff-readme]: databus23/helm-diff v3.15.15 README 및 `cmd/upgrade.go`. <https://github.com/databus23/helm-diff/blob/v3.15.15/README.md> · <https://github.com/databus23/helm-diff/blob/v3.15.15/cmd/upgrade.go>. `--three-way-merge`, `--three-way-merge-mode`, `--suppress-secrets`, 오프라인 `.tgz`/`.prov` 설치 절차.

- [Helm 릴리스 운영](Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md) — 릴리스 Secret 저장 구조, 3-way 병합, Helm 4 SSA 충돌 처리
- [Helm values와 렌더 검증](Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md) — values 병합 우선순위, `--reuse-values` 합성 규칙, 로컬 렌더 비교
- [Helm Hook](Helm%20Hook.md) — 배포 전후 훅의 생명주기와 `helm get hooks` 동작
- [Helm 차트 의존성과 저장소](Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9D%98%EC%A1%B4%EC%84%B1%EA%B3%BC%20%EC%A0%80%EC%9E%A5%EC%86%8C.md) — 폐쇄망 차트 아카이브 보관과 반입 절차
