---
title: kubelet 기초 — 노드에서 파드를 실행하는 주체와 api-server 주소
tags: [kubelet, kubeconfig, static-pod, k8s, infra-learning]
source: 쿠버네티스 공식 문서(kubelet·kubeadm·nodes·static pod·kubeconfig) + 라이브 실측(kubectl get 읽기 전용, 2026-11-09)
updated: 2026-12-05
---

# kubelet 기초

---

> kubelet 은 노드에서 파드를 실제로 실행하는 에이전트이고, 시작할 때 읽는 kubeconfig 의 `server:` 칸이 api-server 주소를 정합니다. 이 칸에 무엇을 적느냐가 [프록시 02-01편](../../../../02_os/docs/proxy/02-01.api-loadbalancer.md#api-주소-한-칸과-세-가지-해결)의 세 해결로 갈라집니다.

## 노드에서 파드를 실행하는 주체

> api-server 는 파드 정의를 저장할 뿐이라서, 노드마다 그 정의를 실제 컨테이너로 바꾸는 프로세스가 따로 있어야 합니다. 그 프로세스가 kubelet 이고, 파드가 아니라 systemd 유닛으로 먼저 뜹니다.

### 컨테이너를 띄우는 에이전트

api-server 는 파드 정의를 저장하는 곳이고, 컨테이너를 직접 실행하지 않습니다. 스케줄러도 파드를 어느 노드에서 돌릴지 정할 뿐입니다. 정해진 노드에서 컨테이너를 띄우고 계속 살아 있게 하는 일은 그 노드의 프로세스가 맡아야 합니다.

그 프로세스가 kubelet 입니다. 공식 문서는 kubelet 을 각 노드에서 도는 주된 "node agent" 라고 부릅니다.[^kubelet-ref] kubelet 은 PodSpec 묶음을 받아 그 안의 컨테이너가 실행 중이고 건강한지 확인합니다. PodSpec 은 주로 api-server 에서 오고, 노드의 파일이나 HTTP 엔드포인트에서도 올 수 있습니다. 쿠버네티스가 만들지 않은 컨테이너는 관리하지 않습니다.

### 파드 밖의 systemd 유닛인 이유

노드마다 하나씩 도는 프로그램이니 DaemonSet 으로 배포하면 편해 보입니다. 그런데 kube-proxy 는 DaemonSet 이어도 kubelet 은 systemd 유닛으로 돕니다. 원인은 순환 의존입니다. kubelet 파드를 띄우려면 파드를 실행하는 주체가 먼저 있어야 하고, 그 주체가 바로 kubelet 입니다.

해결은 kubelet 을 파드 밖의 systemd 유닛으로 먼저 띄우고, 나머지 모든 파드를 그 위에 올리는 것입니다.

> 더 깊게: [kubelet은 왜 DaemonSet이 아닌가 (kubernetes-in-action 17-01)](../../../book/kubernetes-in-action/17-01.DaemonSet%20기초%20—%20노드마다%20하나·node%20selector·업데이트.md#kubelet은-왜-daemonset이-아닌가)



## kubelet 의 입력과 출력

> kubelet 은 시작할 때 파일 세 곳을 읽고, 일하면서 api-server 와 컨테이너 런타임에 말을 겁니다.

### 접속 정보와 설정이 흩어진 문제

kubelet 은 시작하는 순간 세 가지를 알아야 합니다. 어느 api-server 에 어떤 자격으로 접속할지, 어떻게 동작할지, api-server 없이 먼저 띄울 파드가 있는지입니다. 세 가지가 서로 다른 곳에 있어서 한 파일로 합치지 못합니다. 아래 경로는 kubeadm 으로 설치한 노드 기준입니다.[^kubeadm-kubelet]

| 읽는 곳 | 경로 | 담긴 것 |
|------|------|--------|
| kubeconfig | `/etc/kubernetes/kubelet.conf` | api-server 주소(`server:`)와 kubelet 의 클라이언트 인증서 |
| 동작 설정 | `/var/lib/kubelet/config.yaml` | KubeletConfiguration, 곧 동작 방식 |
| static pod 매니페스트 | `/etc/kubernetes/manifests` | api-server 없이 kubelet 이 직접 띄우는 파드 정의 |

kubelet.conf 는 kubeadm 이 쓰는 kubeconfig 파일입니다. systemd 유닛이 `--kubeconfig=/etc/kubernetes/kubelet.conf` 로 이 파일을 지정합니다. 파일이 클라이언트 인증서를 가리키므로 kubelet 은 그 인증서로 api-server 와 통신합니다.

처음 설치할 때는 `bootstrap-kubelet.conf` 의 토큰으로 TLS 부트스트랩을 합니다. 부트스트랩이 끝나면 kubeadm 이 그 파일을 지웁니다.[^kubeadm-kubelet]

config.yaml 은 `kubeadm init` 이 디스크에 쓰는 KubeletConfiguration 입니다. 같은 내용이 `kube-system` 네임스페이스의 `kubelet-config` ConfigMap 으로도 올라갑니다. 노드를 새로 붙일 때는 이 ConfigMap 을 내려받아 씁니다.[^kubeadm-kubelet]

manifests 디렉터리는 설정의 `staticPodPath` 필드가 가리킵니다. kubelet 은 이 디렉터리의 매니페스트를 감시하다가 파드를 띄웁니다.[^static-pod]

환경 Y master-1 의 kubelet 설정을 `kubectl get --raw` 로 읽었습니다. `staticPodPath` 는 `/etc/kubernetes/manifests` 였고, 감시 주기 `fileCheckFrequency` 는 `20s` 였습니다.

### 입력 셋과 출력 둘

kubelet 은 입력을 읽은 뒤 두 곳에 말을 겁니다. 하나는 api-server 입니다. kubelet.conf 의 `server:` 칸이 가리키는 주소로 접속해 노드와 파드의 상태를 보고하고, api-server 가 내려주는 파드 정의를 받습니다. 다른 하나는 컨테이너 런타임입니다. 환경 Y master-1 의 kubelet 은 `containerd` 소켓으로 파드를 실행시킵니다. 소켓 경로는 `unix:///var/run/containerd/containerd.sock` 입니다.

![kubelet 이 읽는 세 곳과 말을 거는 두 곳](_assets/kubelet%20기초.inputs-outputs.svg)



## 노드 등록과 api-server 연결

> kubelet 은 api-server 에 자기를 Node 오브젝트로 등록하고, 그 뒤로 상태를 보고하며 파드를 받습니다. static pod 는 api-server 가 없어도 뜨고, api-server 에는 그림자 파드로 보입니다.

### 등록과 상태 보고

`--register-node` 플래그가 기본값 true 이면 kubelet 은 api-server 에 자기를 등록하려고 시도합니다.[^nodes] 등록되면 api-server 안에 Node 오브젝트가 생기고, 이 노드가 그 클러스터에 속하게 됩니다. 소속이 생기는 순서는 [노드와 클러스터의 소속 §3](노드·클러스터%20소속.md#3-kubelet-은-자기를-api-서버-하나에-등록합니다)에 정리돼 있습니다.

등록 뒤에는 두 종류의 heartbeat 로 살아 있음을 알립니다. Node 의 `.status` 를 갱신하는 방식과 Node 마다 하나씩 있는 Lease 오브젝트를 갱신하는 방식입니다.[^nodes] 환경 Y master-1 의 `nodeStatusUpdateFrequency` 는 `10s` 였습니다.

파드는 api-server 쪽에서 내려옵니다. 스케줄러가 파드를 이 노드에 배정하면 kubelet 이 그 PodSpec 을 받아 실행합니다. 공식 kubelet 문서는 PodSpec 이 "주로 api-server 를 통해" 온다고만 적습니다. 접속을 열어 둔 채 자기 노드에 배정된 파드의 변화를 받는다는 watch 방식은 이 노트의 일반 지식이고 직접 확인하지 않았습니다.

### static pod 와 mirror pod

api-server 에 연결할 수 없는 동안에도 kubelet 은 manifests 디렉터리의 파드를 띄웁니다. kubeadm 은 컨트롤 플레인 구성 요소의 static pod 매니페스트를 만들어 둡니다.[^static-pod] api-server 자신을 api-server 가 띄울 수는 없으니, 이 방식이 맞는 선택입니다.

kubelet 은 static pod 를 띄운 뒤 api-server 에 mirror Pod 를 하나 만듭니다. 그래서 static pod 도 `kubectl get pods` 에 보입니다.[^static-pod] `kubectl` 로 mirror Pod 를 지워도 kubelet 은 static pod 를 지우지 않습니다.

프록시 02-01편에서 haproxy·keepalived 가 `kubectl get pods` 에 보인 것도 이 mirror Pod 덕분입니다. 두 파드는 `openshift-openstack-infra` 네임스페이스에 있습니다.



## kubeconfig server 칸

> kubelet 이 api-server 를 찾는 곳은 kubeconfig 의 `server:` 한 칸입니다.

마스터가 셋이어도 kubeconfig `clusters` 항목의 `server:` 칸에는 주소가 하나만 들어갑니다.[^kubeconfig] 그 주소 뒤에 무엇을 두는지는 프록시 02-01편 [API 주소 한 칸과 세 가지 해결](../../../../02_os/docs/proxy/02-01.api-loadbalancer.md#api-주소-한-칸과-세-가지-해결)에 정리돼 있습니다.



## 확인하지 않은 것

> 이 노트의 경로는 kubeadm 설치 기준이고, 노드 위 파일은 대부분 직접 열지 않았습니다.

- 노드 위 kubelet 이 systemd 유닛으로 도는지는 확인하지 않았습니다. 17-01 노트와 공식 문서의 설명을 따랐습니다.
- `/etc/kubernetes/kubelet.conf` 의 `server:` 값은 환경 Y 만 이전 세션에서 SSH 읽기 전용으로 확인했습니다. 이 노트에서 확인한 값은 그 한 줄뿐입니다.
- 환경 Z(OpenShift) 노드의 kubelet 설정 경로와 `server:` 값은 확인하지 않았습니다. 경로가 이 노트와 같은지도 알지 못합니다.
- `staticPodPath`·`fileCheckFrequency`·`nodeStatusUpdateFrequency`·컨테이너 런타임 소켓은 환경 Y master-1 에서만 읽었습니다. 읽은 방법은 `kubectl get --raw "/api/v1/nodes/<노드>/proxy/configz"` 입니다. 다른 노드와 다른 클러스터는 읽지 않았습니다.



## 관련 문서

- [계층 1 — API 로드밸런서, API 주소 한 칸과 세 가지 해결](../../../../02_os/docs/proxy/02-01.api-loadbalancer.md#api-주소-한-칸과-세-가지-해결)
- [노드와 클러스터의 소속, §3 kubelet 은 자기를 API 서버 하나에 등록합니다](노드·클러스터%20소속.md#3-kubelet-은-자기를-api-서버-하나에-등록합니다)
- [kubelet은 왜 DaemonSet이 아닌가 (kubernetes-in-action 17-01)](../../../book/kubernetes-in-action/17-01.DaemonSet%20기초%20—%20노드마다%20하나·node%20selector·업데이트.md#kubelet은-왜-daemonset이-아닌가)

[^kubelet-ref]: [kubelet 명령 참조](https://kubernetes.io/docs/reference/command-line-tools-reference/kubelet/) 의 설명입니다. kubelet 은 각 노드에서 도는 주된 "node agent" 이고, PodSpec 을 받아 컨테이너가 돌고 건강한지 확인합니다.
[^kubeadm-kubelet]: [Configuring each kubelet in your cluster using kubeadm](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/kubelet-integration/) 에서 확인한 경로 `/etc/kubernetes/kubelet.conf`·`/var/lib/kubelet/config.yaml`·`kubelet-config` ConfigMap·`bootstrap-kubelet.conf`.
[^static-pod]: [Create static Pods](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/) — `staticPodPath`, 감시, mirror Pod, kubeadm 의 컨트롤 플레인 static pod 매니페스트.
[^nodes]: [Nodes](https://kubernetes.io/docs/concepts/architecture/nodes/) — `--register-node` 자가 등록과 Node heartbeat(`.status` 와 Lease).
[^kubeconfig]: [Organizing Cluster Access Using kubeconfig Files](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/) — clusters·users·contexts 와 `current-context`.
