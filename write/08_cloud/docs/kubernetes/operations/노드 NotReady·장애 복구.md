---
title: 노드 NotReady·장애 복구
tags: [kubernetes, node, notready, lease, taint, eviction, statefulset, kubelet, cri-o]
status: draft
source:
  - https://kubernetes.io/docs/concepts/architecture/nodes/
  - https://kubernetes.io/docs/reference/node/node-status/
  - https://kubernetes.io/docs/concepts/architecture/leases/
  - https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/
  - https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/
  - https://kubernetes.io/docs/concepts/cluster-administration/node-shutdown/
  - https://kubernetes.io/docs/tasks/run-application/force-delete-stateful-set-pod/
  - https://docs.redhat.com/en/documentation/openshift_container_platform/4.20/html/scalability_and_performance/scaling-worker-latency-profiles
related:
  - 노드%20추가·제거.md
  - ../scheduling/노드%20압박%20축출·디스크%20관리.md
  - ../architecture/컨테이너%20런타임%20인터페이스·crictl.md
updated: 2026-12-04
---

# 노드 NotReady·장애 복구

---

> worker 노드가 멈추면 쿠버네티스는 하트비트가 끊긴 지 약 50초 뒤 노드를 NotReady 로 보고 taint 를 붙입니다. 파드는 기본 5분을 더 기다린 뒤 축출되고, Deployment 파드는 다른 노드에 새로 뜨지만 StatefulSet 파드는 노드가 돌아오거나 사람이 확인해 줄 때까지 새로 만들어지지 않습니다.

## 학습 목표

> 이 문서를 읽고 나면 노드가 NotReady 로 바뀌는 과정을 시간 순서로 설명하고, 장애 원인별 증상을 구분해 복구할 수 있습니다. 디스크·메모리 압박으로 생기는 NotReady 는 다루지 않습니다.

1. node lease 와 `node-monitor-grace-period` 로 노드가 NotReady 로 판정되기까지 걸리는 시간을 설명할 수 있습니다.
2. `not-ready`·`unreachable` taint 와 기본 `tolerationSeconds` 300 이 파드 축출 시점을 어떻게 정하는지 설명할 수 있습니다.
3. StatefulSet 파드가 장애 노드에서 자동으로 옮겨지지 않는 이유와, 사람이 개입하는 두 가지 방법을 설명할 수 있습니다.
4. kubelet 중지·컨테이너 런타임 중지·네트워크 단절의 증상 차이를 노드 컨디션과 노드 안 로그로 구분할 수 있습니다.

다루지 않는 범위가 있습니다. 디스크 Full·메모리 부족으로 kubelet 이 스스로 파드를 축출하는 경우는 [노드 압박 축출과 디스크 관리](../scheduling/노드%20압박%20축출·디스크%20관리.md)가 다룹니다. 계획된 정비에서 노드를 비우는 `cordon`·`drain` 은 [노드 추가와 제거](노드%20추가·제거.md)에 있습니다. 노드 안에서 컨테이너를 직접 보는 `crictl` 은 [컨테이너 런타임 인터페이스와 crictl](../architecture/컨테이너%20런타임%20인터페이스·crictl.md)이 설명합니다.

이 문서의 출력은 OpenShift 4.20 클러스터(쿠버네티스 v1.33.5, 컨테이너 런타임 CRI-O 1.33.4)에서 2026-12-04 에 잰 것입니다. master 3대와 worker 3대 가운데 worker 1대에 장애를 냈습니다. 노드 이름은 `node-1`(장애 노드)·`node-2`·`node-3` 으로, API 주소는 `api-int.example.com` 으로 바꿔 실었습니다. 본문은 일반 쿠버네티스 기준으로 쓰고, OpenShift 에서 다른 점은 그 자리에서 한 줄로 밝힙니다.



## 1. 멈춘 노드와 남은 파드

> 노드가 응답하지 않을 때 컨트롤 플레인은 노드가 죽었는지, 잠깐 끊겼는지 구분할 수 없습니다. 그래서 바로 파드를 옮기지 않고 정해진 시간을 기다립니다.

worker 노드 한 대가 멈췄다고 해 봅시다. `kubectl get nodes` 에서 그 노드가 `NotReady` 로 보이기까지 수십 초가 걸립니다. 그 노드에 있던 파드는 그 뒤로도 5분 동안 그 노드에 묶여 있습니다. 서비스는 그 사이 끊길 수 있지만, 파드는 다른 노드로 옮겨지지 않습니다.

기다리는 데는 이유가 있습니다. 컨트롤 플레인이 보는 것은 노드가 보낸 하트비트뿐입니다. 하트비트가 끊긴 원인은 노드 전원이 꺼졌을 수도 있고, 스위치 하나가 잠깐 흔들렸을 수도 있습니다. 뒤의 경우에 파드를 곧바로 다른 노드에 띄우면, 네트워크가 돌아왔을 때 같은 파드가 두 곳에서 돌게 됩니다.

그래서 노드 장애 대응은 세 질문으로 나뉩니다. §2 는 언제 NotReady 로 보는지를 다룹니다. §3 은 언제 파드를 옮기는지, §4 는 무엇을 옮기지 않는지를 다룹니다. 원인별 증상과 복구는 §5·§6 에 있습니다.



## 2. 하트비트와 NotReady 판정

> kubelet 은 10초마다 lease 를 갱신하고, 컨트롤러 매니저는 갱신이 끊긴 지 grace period 가 지나면 노드의 Ready 를 Unknown 으로 바꿉니다. 이 클러스터에서는 마지막 갱신 뒤 50~54초에 NotReady 가 됐습니다.

kubelet 은 하트비트를 lease 로 보내고, kube-controller-manager 안의 node controller 가 그 하트비트를 지켜봅니다. 아래 그림은 kubelet 을 멈춘 실측(§5 의 장애 A)을 시간축에 놓은 것입니다.

![kubelet 중지 뒤 NotReady 와 파드 축출 타임라인](_assets/노드 NotReady·장애 복구.timeline.svg)

맨 위 줄이 노드의 Ready 컨디션입니다. 빨간 구간이 시작되는 50초에 taint 가 붙고, 노란 선(86초)에서 시험 파드가 축출됩니다. 시험 파드는 toleration 을 30초로 줄여 두었습니다. 기본값 300초였다면 점선 자리(357초)까지 축출이 미뤄집니다.

### lease 갱신과 grace period

노드 하트비트는 두 가지입니다. 하나는 Node 객체의 `.status` 갱신이고, 다른 하나는 `kube-node-lease` 네임스페이스의 Lease 객체 갱신입니다.[^nodes] kubelet 은 Lease 의 `spec.renewTime` 을 기본 10초마다 고쳐 씁니다.[^nodestatus] `.status` 는 상태가 바뀌었을 때나 5분마다만 갱신해서, 평소 생존 신호는 lease 가 맡습니다.[^nodestatus]

```bash
# 노드 lease 의 갱신 시각과 유효 기간
kubectl -n kube-node-lease get lease node-2 -o yaml | grep -E 'holderIdentity|leaseDurationSeconds|renewTime'
```

```bash
  holderIdentity: node-2
  leaseDurationSeconds: 40
  renewTime: "2026-12-04T03:38:14.978614Z"
```

node controller 는 5초(`--node-monitor-period`)마다 노드를 살핍니다. 갱신이 `--node-monitor-grace-period` 보다 오래 끊기면 노드가 응답하지 않는다고 봅니다. 이 값의 기본은 쿠버네티스 v1.35 문서 기준 50초입니다.[^kcm] 

OpenShift 문서는 기본 worker latency 프로필을 40초로 적습니다.[^ocp] 그러나 쿠버네티스 v1.33.5 인 이 시험 클러스터는 프로필이 설정돼 있지 않고 controller-manager 설정에 이 플래그도 없어서, 실행 중인 바이너리의 기본값 50초가 그대로 적용됩니다. kubelet 의 `nodeStatusUpdateFrequency` 는 10초입니다. 실측에서 마지막 갱신부터 taint 까지 장애 A 에서 50초, 장애 C 에서 54초가 걸린 것은 이 50초에 감시 주기 5초 안쪽의 지연이 더해진 결과입니다.

### Ready Unknown 과 False

NotReady 는 한 가지 상태가 아닙니다. Ready 컨디션이 `Unknown` 이면 컨트롤 플레인이 노드 소식을 듣지 못한 것이고, `False` 면 kubelet 이 스스로 건강하지 않다고 보고한 것입니다.[^nodestatus] 앞의 경우에는 `node.kubernetes.io/unreachable` taint 가, 뒤의 경우에는 `node.kubernetes.io/not-ready` taint 가 붙습니다.[^taint]

kubelet 을 멈춘 뒤 50초가 지나자 노드는 아래처럼 바뀌었습니다. 10초 간격으로 노드와 lease 를 조회한 기록 가운데 한 시점입니다.

```bash
node-1   NotReady   worker   142d   v1.33.5
Ready=Unknown reason=NodeStatusUnknown msg=Kubelet stopped posting node status.
taints=[{"effect":"NoSchedule","key":"node.kubernetes.io/unreachable","timeAdded":"2026-12-04T04:10:08Z"},{"effect":"NoExecute","key":"node.kubernetes.io/unreachable","timeAdded":"2026-12-04T04:10:15Z"}]
lease.renewTime=2026-12-04T04:09:18.293896Z
```

lease 갱신은 04:09:18 에 멈췄습니다. 50초 뒤 `NoSchedule` taint 가 붙었고, 다시 7초 뒤 `NoExecute` taint 가 붙었습니다.

`NoSchedule` 은 새 파드를 이 노드에 배정하지 못하게 하고, `NoExecute` 는 이미 있는 파드를 내보내는 시계를 켭니다.



## 3. taint 와 300초 축출

> 쿠버네티스는 파드마다 `not-ready`·`unreachable` toleration 300초를 자동으로 붙입니다. 그래서 노드가 NotReady 가 된 뒤에도 파드는 5분 동안 그 노드에 묶여 있습니다.

### 두 taint 와 기본 toleration

`NoExecute` taint 가 붙은 노드의 파드는 그 taint 를 견디는 toleration 이 있어야 남을 수 있습니다. 파드 스펙에 이 둘을 적지 않으면 쿠버네티스가 `tolerationSeconds=300` 인 toleration 을 자동으로 넣습니다.[^taint] OpenShift 문서도 이 값을 `default-not-ready-toleration-seconds`·`default-unreachable-toleration-seconds` 300초로 적습니다.[^ocp]

DaemonSet 파드는 같은 두 taint 를 시간 제한 없이 견디도록 만들어집니다.[^taint] 노드마다 하나씩 도는 네트워크·로그 수집 파드가 장애 노드에서 쫓겨나지 않는 이유입니다.

축출을 앞당기거나 늦추려면 파드 스펙에 toleration 을 직접 적습니다. 시험 파드에는 아래 값을 넣어 30초 만에 축출되게 했습니다.

```yaml
tolerations:
- {key: node.kubernetes.io/not-ready, operator: Exists, effect: NoExecute, tolerationSeconds: 30}
- {key: node.kubernetes.io/unreachable, operator: Exists, effect: NoExecute, tolerationSeconds: 30}
```

### 축출 뒤 Deployment 파드

toleration 시간이 지나면 taint-eviction-controller 가 파드에 삭제 표시를 합니다. 쿠버네티스 1.29 이후 taint 기반 축출은 node lifecycle controller 에서 떨어져 나와 이 독립 컨트롤러가 맡습니다.[^taint] ReplicaSet 은 Running 파드가 모자란다고 보고 곧바로 새 파드를 만듭니다. 새 파드는 `NoSchedule` taint 가 붙은 장애 노드를 피해 다른 노드에 배정됩니다.

장애 A 에서 web 파드 2개는 축출 표시와 같은 시각에 대체 파드가 만들어졌습니다. 1초 안에 `node-2`·`node-3` 에서 컨테이너가 시작됐습니다(§2 그림의 둘째 줄).

장애 노드의 옛 파드는 삭제 표시만 된 채 남습니다. 노드가 응답하지 않으니 kubelet 이 컨테이너를 실제로 멈췄다고 확인해 줄 수 없기 때문입니다.[^taint] 그 사이 옛 컨테이너가 계속 돌 수 있습니다. Deployment 는 이것을 허용하고 새 파드를 먼저 띄웁니다. 그다음 절의 StatefulSet 은 허용하지 않습니다.



## 4. StatefulSet 파드 대기

> StatefulSet 은 같은 이름의 파드가 클러스터에 많아야 하나만 돌도록 보장합니다. 그래서 장애 노드의 옛 파드가 실제로 지워졌다는 확인 없이는 같은 이름의 새 파드를 만들지 않습니다.

### at most one 보장

StatefulSet 은 `db-0` 같은 순번 이름과 그 이름에 묶인 볼륨을 파드에 줍니다. 공식 문서는 같은 신원의 파드가 어느 순간에도 많아야 하나만 돈다는 성질을 "at most one" 이라 부릅니다.[^forcests] 장애 노드의 `db-0` 이 실제로는 계속 돌고 있을 수 있으니, 컨트롤러는 새 `db-0` 을 만들지 않고 기다립니다.

장애 B 에서 시험 네임스페이스의 이벤트를 시간순으로 보면 이 차이가 드러납니다.

```bash
# 시험 네임스페이스 이벤트를 시각·이유·대상만 뽑아 시간순으로 본다
kubectl -n fault-lab-u4 get events -o custom-columns=TIME:.lastTimestamp,REASON:.reason,OBJ:.involvedObject.name --sort-by=.lastTimestamp | grep -E 'NotReady|Taint|SuccessfulCreate|Killing' | tail -10
```

```bash
2026-12-04T04:15:52Z   NodeNotReady           db-0
2026-12-04T04:16:27Z   SuccessfulCreate       web-6bb5c9fdcd
2026-12-04T04:16:27Z   TaintManagerEviction   web-6bb5c9fdcd-94v7m
2026-12-04T04:16:27Z   SuccessfulCreate       web-6bb5c9fdcd
2026-12-04T04:16:27Z   TaintManagerEviction   web-6bb5c9fdcd-gn4dd
2026-12-04T04:16:27Z   TaintManagerEviction   db-0
2026-12-04T04:17:34Z   Killing                db-0
2026-12-04T04:17:34Z   Killing                web-6bb5c9fdcd-94v7m
2026-12-04T04:17:34Z   Killing                web-6bb5c9fdcd-gn4dd
2026-12-04T04:17:40Z   SuccessfulCreate       db
```

04:16:27 에 세 파드가 함께 축출 표시를 받았습니다. web 은 같은 초에 새 파드가 만들어졌지만 `db-0` 은 만들어지지 않았습니다. 04:17:34 에 노드가 돌아와 kubelet 이 옛 컨테이너를 멈추자(`Killing`), 6초 뒤에야 새 `db-0` 이 만들어졌습니다. 옛 컨테이너는 노드가 NotReady 인 동안 계속 돌고 있었습니다.

### 사람이 개입하는 두 방법

노드가 돌아오지 않으면 `db-0` 은 계속 Terminating 으로 남습니다. 노드가 정말 꺼졌다고 사람이 확인한 뒤에만 아래 둘 중 하나로 풀어 줍니다.

1. 파드 강제 삭제: `kubectl delete pod db-0 --grace-period=0 --force` 는 kubelet 의 확인 없이 API 에서 파드를 지웁니다. 노드가 살아 있으면 같은 신원의 파드가 둘이 되므로, 공식 문서는 노드가 꺼졌거나 클러스터와 영영 끊긴 것을 확인한 뒤에만 쓰라고 합니다.[^forcests]
2. `out-of-service` taint: 노드에 `node.kubernetes.io/out-of-service` taint 를 붙이면 그 노드의 파드가 강제로 지워지고 볼륨 분리도 바로 진행됩니다.[^shutdown] 볼륨을 가진 StatefulSet 이 다른 노드에서 다시 뜰 수 있게 됩니다. 노드를 되살린 뒤에는 이 taint 를 직접 지워야 합니다.[^shutdown]

```bash
# 노드가 꺼진 것을 확인한 뒤에만 실행한다
kubectl taint nodes node-1 node.kubernetes.io/out-of-service=nodeshutdown:NoExecute

# 노드를 되살린 뒤 taint 를 지운다
kubectl taint nodes node-1 node.kubernetes.io/out-of-service=nodeshutdown:NoExecute-
```

두 방법은 이 실측에서 돌리지 않았습니다. 시험 노드가 150초 뒤 스스로 돌아오도록 만들어 두었기 때문입니다.



## 5. 원인별 증상과 노드 로그

> 클러스터 밖에서 보면 세 장애 모두 Ready=Unknown 과 `unreachable` taint 로 같아 보입니다. 원인은 노드 안에서 `systemctl`·`journalctl` 로 kubelet 과 런타임 상태를 봐야 갈립니다.

세 장애를 같은 worker 에 하나씩 내고, 150초 뒤 스스로 돌아오도록 `systemd-run` 타이머를 먼저 걸었습니다. 결과는 아래 표와 같습니다.

| 항목 (이 클러스터 실측) | A. kubelet 중지 | B. 런타임(CRI-O) 중지 | C. API 서버로 가는 길 단절 |
|---|---|---|---|
| 낸 방법 | `systemctl stop kubelet` | `systemctl stop crio` | 노드에서 API 주소 6443 으로 나가는 패킷 버림 |
| kubelet | 멈춤 | 함께 멈춤 (OpenShift 의 의존성) | 살아 있음, lease 갱신 실패 로그 |
| 컨테이너 | 계속 돎 | 계속 돎 (conmon 91개 유지) | 계속 돎, HTTP 200 응답 |
| Ready 컨디션 | Unknown | Unknown | Unknown |
| taint | unreachable | unreachable | unreachable |
| NotReady 까지 | 50초 | 49초 | 54초 (마지막 갱신 기준) |

표의 값은 모두 이 클러스터에서 잰 값입니다. 공식 문서의 기본값(`node-monitor-grace-period` 는 쿠버네티스 50초, OpenShift 기본 프로필 40초)은 §2 에 따로 적었고 이 표와 섞지 않았습니다.

### kubelet 중지

kubelet 이 멈춰도 컨테이너는 런타임 아래에서 계속 돕니다. 그래서 장애 노드의 애플리케이션은 응답하는데 클러스터에서는 NotReady 로 보이는 상태가 됩니다. 노드 안에서는 kubelet 서비스 상태로 바로 확인됩니다. `journalctl` 의 필터 옵션은 [journalctl 시트](../../../../02_os/docs/cmd/service/journalctl.md)에 있습니다.

```bash
# 노드 안에서: 서비스 상태와 멈춘 시각
systemctl is-active kubelet crio
sudo journalctl -u kubelet --since "04:09:00" --until "04:12:30" --no-pager -o short-iso | grep -E 'Stopping|Stopped|Started|Starting|Deactivated|Consumed' | head
```

```bash
2026-12-04T04:09:18+0000 node-1.novalocal systemd[1]: Stopping Kubernetes Kubelet...
2026-12-04T04:09:18+0000 node-1.novalocal systemd[1]: kubelet.service: Deactivated successfully.
2026-12-04T04:09:18+0000 node-1.novalocal systemd[1]: Stopped Kubernetes Kubelet.
2026-12-04T04:09:18+0000 node-1.novalocal systemd[1]: kubelet.service: Consumed 2w 6d 23h 32min 26.544s CPU time.
```

`Deactivated successfully` 는 누군가 서비스를 멈췄다는 뜻입니다. kubelet 이 죽었다면 `Main process exited` 와 실패 상태가 남고, `Restart=always` 설정에 따라 systemd 가 다시 띄웁니다. 사람이 `systemctl stop` 으로 멈춘 서비스는 다시 띄우지 않습니다.

### 컨테이너 런타임 중지

일반 kubeadm 클러스터에서는 런타임만 멈추면 kubelet 이 살아서 Ready=False 를 보고하고 `not-ready` taint 가 붙을 것으로 봅니다. 공식 문서[^taint]가 뒷받침하는 것은 Ready=False 가 `not-ready` taint 에 대응한다는 데까지입니다. 런타임을 멈췄을 때 Ready=False 가 되는 동작은 이 문서에서 측정하지 않았습니다.

이 클러스터는 그렇게 되지 않았습니다. OpenShift 의 RHCOS 노드는 `kubelet.service` 에 `Requires=crio.service` 를 걸어 두어서, crio 를 멈추면 kubelet 도 함께 멈춥니다.

```bash
# 노드 안에서: crio 와 kubelet 이 멈추고 켜진 순서
sudo journalctl -u kubelet -u crio --since "04:14:55" --until "04:17:40" --no-pager -o short-iso | grep -E 'systemd\[1\]: (Stopp|Start)' | awk '{$2=""; print}'
```

```bash
2026-12-04T04:15:01+0000  systemd[1]: Stopping Kubernetes Kubelet...
2026-12-04T04:15:01+0000  systemd[1]: Stopped Kubernetes Kubelet.
2026-12-04T04:15:01+0000  systemd[1]: Stopping Container Runtime Interface for OCI (CRI-O)...
2026-12-04T04:15:01+0000  systemd[1]: Stopped Container Runtime Interface for OCI (CRI-O).
2026-12-04T04:17:31+0000  systemd[1]: Starting Container Runtime Interface for OCI (CRI-O)...
2026-12-04T04:17:33+0000  systemd[1]: Started Container Runtime Interface for OCI (CRI-O).
2026-12-04T04:17:33+0000  systemd[1]: Starting Kubernetes Kubelet...
2026-12-04T04:17:33+0000  systemd[1]: Started Kubernetes Kubelet.
```

런타임이 멈춰도 컨테이너는 죽지 않았습니다. CRI-O 는 컨테이너마다 conmon 이라는 감시 프로세스를 두고, conmon 은 crio 서비스와 다른 cgroup(`kubepods.slice` 아래)에 있습니다. 대신 `crictl` 은 소켓이 없어 아무것도 보지 못합니다. 이때의 진단은 [crictl 문서의 해당 절](../architecture/컨테이너%20런타임%20인터페이스·crictl.md#6-kubelet과-런타임-중지)이 다룹니다.

### 네트워크 단절

노드는 살아 있고 kubelet 도 도는데 API 서버에 닿지 못하는 경우입니다. 노드 안에서 API 서버 주소의 6443 포트로 나가는 패킷만 버리는 nftables 규칙으로 재현했습니다. 파드 사이 트래픽과 SSH 는 살려 둔 단절입니다.

```bash
# 노드 안에서: 150초 뒤 규칙을 지우는 타이머를 먼저 걸고 규칙을 넣는다
sudo systemd-run --unit=faultlab-c --on-active=150 --timer-property=AccuracySec=1s /usr/sbin/nft delete table inet faultlab
sudo nft add table inet faultlab
sudo nft add chain inet faultlab out '{ type filter hook output priority 0; }'
sudo nft add rule inet faultlab out ip daddr 10.0.0.10 tcp dport 6443 drop
```

이 경우 kubelet 로그에 lease 갱신 실패가 남습니다. kubelet 이 살아 있다는 점에서 A·B 와 가장 크게 갈립니다.

```bash
# 노드 안에서: lease 갱신 실패의 처음과 끝, 그리고 건수
sudo journalctl -u kubelet --since "04:41:45" --until "04:44:30" --no-pager -o short-iso | grep -E 'Failed to update lease' | awk '{print $1, $7, $8, $9, $10}' | sed -n '1p;$p'
sudo journalctl -u kubelet --since "04:41:45" --until "04:44:30" --no-pager -o short-iso | grep -c 'Failed to update lease'
```

```bash
2026-12-04T04:42:04+0000 controller.go:195] "Failed to update
2026-12-04T04:42:38+0000 controller.go:195] "Failed to update
5
```

단절 중에도 장애 노드의 `db-0` 컨테이너는 노드 안에서 HTTP 요청에 `db-0 http=200` 으로 답했습니다. 클러스터는 그 파드를 축출 대상으로 보는데 컨테이너는 돌고 있는 상태입니다. §4 의 at most one 보장이 막으려는 상황이 바로 이것입니다.

### 셧다운은 두 경우의 합

노드 전원이 꺼지면 kubelet 과 네트워크가 함께 사라집니다. 클러스터에서 보이는 증상은 A·C 와 같아서 Ready=Unknown, `unreachable` taint, 300초 뒤 축출로 이어집니다. 다른 점은 컨테이너도 함께 사라진다는 것입니다. 그래도 컨트롤 플레인은 그것을 알 수 없어서 StatefulSet 파드는 §4 처럼 남습니다.[^shutdown] 이 실측은 공용 클러스터라 전원을 끄지 않았습니다.



## 6. 복구와 복구 뒤 확인

> 원인을 없애면 kubelet 이 바로 Ready 를 보고하고 node controller 가 taint 를 지웁니다. 복구 뒤에는 노드, taint, 파드 재배치를 차례로 확인합니다.

kubelet 이나 런타임이 멈췄다면 서비스를 다시 켭니다. 런타임을 먼저 켜야 kubelet 이 컨테이너 상태를 다시 읽을 수 있습니다. 네트워크 단절이면 경로를 되살리는 것이 복구입니다.

```bash
# 노드 안에서: 런타임부터 켜고 kubelet 을 켠다
sudo systemctl start crio
sudo systemctl start kubelet
```

OpenShift 노드에는 SSH 대신 `oc debug node/<노드>` 로 들어갈 수도 있습니다. 다만 그 명령은 노드에 디버그 파드를 띄우는 것이라, kubelet 이 멈춘 노드에는 쓸 수 없습니다.

이 판단은 `oc debug node` 가 디버그 파드를 띄운다는 동작에서 끌어낸 것이고, kubelet 이 멈춘 노드에서 직접 시험하지는 않았습니다(측정하지 않음). 노드 설정 파일을 손으로 고치는 것도 피합니다. OpenShift 는 노드 설정을 MachineConfig 로 관리해서 손으로 고친 파일은 덮어써지거나 노드를 Degraded 로 만듭니다.

복구 뒤 노드 이벤트에는 kubelet 시작과 `NodeReady` 가 같은 초에 남습니다. 장애 B 때의 노드 이벤트입니다.

```bash
# 노드 이벤트를 시각·이유·메시지로 본다
kubectl get events -n default --field-selector involvedObject.name=node-1 -o custom-columns=TIME:.lastTimestamp,REASON:.reason,MSG:.message --sort-by=.lastTimestamp | tail -12
```

```bash
2026-12-04T04:12:14Z   NodeReady                 Node node-1 status is now: NodeReady
2026-12-04T04:12:14Z   NodeAllocatableEnforced   Updated Node Allocatable limit across pods
2026-12-04T04:12:14Z   NodeHasSufficientMemory   Node node-1 status is now: NodeHasSufficientMemory
2026-12-04T04:12:14Z   NodeHasNoDiskPressure     Node node-1 status is now: NodeHasNoDiskPressure
2026-12-04T04:12:14Z   NodeHasSufficientPID      Node node-1 status is now: NodeHasSufficientPID
2026-12-04T04:15:50Z   NodeNotReady              Node node-1 status is now: NodeNotReady
2026-12-04T04:17:33Z   Starting                  Starting kubelet.
2026-12-04T04:17:33Z   NodeAllocatableEnforced   Updated Node Allocatable limit across pods
2026-12-04T04:17:33Z   NodeReady                 Node node-1 status is now: NodeReady
2026-12-04T04:17:34Z   NodeHasSufficientMemory   Node node-1 status is now: NodeHasSufficientMemory
2026-12-04T04:17:34Z   NodeHasNoDiskPressure     Node node-1 status is now: NodeHasNoDiskPressure
2026-12-04T04:17:34Z   NodeHasSufficientPID      Node node-1 status is now: NodeHasSufficientPID
```

마지막으로 노드가 모두 Ready 인지와 파드가 어디서 돌고 있는지 봅니다. 아래는 세 장애를 모두 되돌린 뒤의 출력입니다.

```bash
kubectl get nodes
kubectl -n fault-lab-u4 get pods -o wide
```

```bash
NAME                         STATUS   ROLES                  AGE    VERSION
cp-1                         Ready    control-plane,master   142d   v1.33.5
cp-2                         Ready    control-plane,master   142d   v1.33.5
cp-3                         Ready    control-plane,master   142d   v1.33.5
node-3                       Ready    worker                 142d   v1.33.5
node-1                       Ready    worker                 142d   v1.33.5
node-2                       Ready    worker                 142d   v1.33.5
```

```bash
NAME                   READY   STATUS    RESTARTS   AGE     IP             NODE                         NOMINATED NODE   READINESS GATES
db-0                   1/1     Running   0          2m52s   10.131.1.143   node-1   <none>           <none>
web-5f7d64c8c9-4dfp9   1/1     Running   0          3m58s   10.129.2.228   node-3   <none>           <none>
web-5f7d64c8c9-h8vbh   1/1     Running   0          3m58s   10.128.3.163   node-2   <none>           <none>
```

web 파드는 축출 때 옮겨 간 `node-2`·`node-3` 에 그대로 남습니다. 노드가 돌아와도 쿠버네티스는 파드를 원래 노드로 되돌리지 않습니다. 부하를 다시 나누려면 `kubectl rollout restart` 로 파드를 다시 만듭니다. `db-0` 은 노드가 돌아온 뒤 새로 만들어졌고, 선호 노드(node affinity)를 따라 `node-1` 에 다시 배정됐습니다.



## 7. 관련 실습

> 재현은 시험 네임스페이스 하나와 worker 한 대로 했습니다. 장애마다 노드 안에 150초 자동 복구 타이머를 먼저 걸어, 관측 쪽 연결이 끊겨도 노드가 스스로 돌아오게 했습니다.

- 실습 코드: 시험 네임스페이스 `fault-lab-u4` 에 Deployment `web`(레플리카 2)과 StatefulSet `db`(레플리카 1, 볼륨 없음)를 두었습니다. 둘 다 장애 노드를 선호하는 node affinity 와 30초 toleration(§3)을 가집니다. 이미지는 `nginx-unprivileged:1.27-alpine` 입니다.
- 실행 명령: 장애 A 는 `systemctl stop kubelet`, B 는 `systemctl stop crio`, C 는 §5 의 nftables 규칙입니다. 장애 전 `systemd-run --on-active=150` 으로 되돌리는 명령을 예약했습니다.
- 실제 결과: 세 장애 모두 Ready=Unknown 과 `unreachable` taint 로 끝났고, 49~54초 뒤 NotReady 가 됐습니다. web 은 축출 즉시 다른 노드에 새로 떴고, `db-0` 은 매번 노드가 돌아온 뒤에야 새로 만들어졌습니다.
- 결과 분석: `systemd-run` 타이머의 기본 정확도(`AccuracySec`)는 1분입니다. 장애 A 의 150초 타이머는 175초 뒤에 돌았습니다. 복구 시각이 중요하면 `--timer-property=AccuracySec=1s` 를 붙입니다.

장애 중 관측은 10초 간격 반복 조회로 했습니다. 한 번은 관측하던 쪽의 VPN 이 끊겨 25분 동안 클러스터에 닿지 못했지만, 노드는 예약한 타이머로 제시각에 돌아왔습니다.



## 8. 점검 질문

> 아래 질문에 먼저 답해 본 뒤 정답 절과 맞춰 봅니다.

### Q1. NotReady 판정까지의 시간

kubelet 을 멈춘 뒤 `kubectl get nodes` 에 NotReady 가 보이기까지 어떤 두 설정이 시간을 정하나요?

### Q2. 5분 동안 남는 파드

노드가 NotReady 가 된 뒤에도 파드가 5분 동안 축출되지 않는 이유는 무엇인가요?

### Q3. StatefulSet 파드의 대기

노드가 꺼진 것이 확실할 때 Terminating 으로 남은 StatefulSet 파드를 다른 노드에 띄우려면 어떻게 하나요?

### Q4. 원인 구분

세 장애가 클러스터 밖에서 똑같이 Ready=Unknown 으로 보일 때 노드 안에서 무엇으로 원인을 가르나요?



## 정답 (자답 후 펼치기)

> 위 질문 4개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — NotReady 판정 시간

kubelet 의 lease 갱신 주기와 kube-controller-manager 의 `node-monitor-grace-period` 입니다. 갱신 주기의 기본은 10초입니다. grace period 의 기본은 쿠버네티스가 50초, OpenShift 가 40초입니다. 갱신이 grace period 보다 오래 끊기면 node controller 가 다음 감시 때 Ready 를 Unknown 으로 바꾸기 때문입니다.

### 정답 2 — 기본 toleration 300초

쿠버네티스가 파드마다 `not-ready`·`unreachable` NoExecute toleration 을 300초로 자동으로 넣기 때문입니다. 잠깐의 네트워크 흔들림에 파드를 옮겼다가 같은 파드가 두 곳에서 도는 일을 막으려는 기본값입니다.

### 정답 3 — 강제 삭제와 out-of-service

파드를 `--grace-period=0 --force` 로 강제 삭제하거나, 노드에 `node.kubernetes.io/out-of-service` taint 를 붙입니다. 둘 다 kubelet 의 확인 없이 파드를 지우므로, 노드가 정말 꺼졌다고 확인한 뒤에만 써야 같은 신원의 파드가 둘이 되지 않습니다.

### 정답 4 — 서비스 상태와 kubelet 로그

`systemctl is-active kubelet crio` 와 `journalctl -u kubelet -u crio` 로 가릅니다. 서비스가 멈췄으면 kubelet 이나 런타임 장애이고, kubelet 이 살아 있는데 `Failed to update lease` 가 쌓이면 API 서버로 가는 네트워크 문제입니다.



## 참고 자료

[^nodes]: Kubernetes, "Nodes — Node heartbeats". <https://kubernetes.io/docs/concepts/architecture/nodes/>
[^nodestatus]: Kubernetes, "Node Status". <https://kubernetes.io/docs/reference/node/node-status/>
[^kcm]: Kubernetes, "kube-controller-manager" (`--node-monitor-grace-period` Default: 50s). <https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/>
[^ocp]: Red Hat, "OpenShift Container Platform 4.20 — Improving cluster stability in high latency environments using worker latency profiles". <https://docs.redhat.com/en/documentation/openshift_container_platform/4.20/html/scalability_and_performance/scaling-worker-latency-profiles>
[^taint]: Kubernetes, "Taints and Tolerations — Taint based Evictions". <https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/>
[^forcests]: Kubernetes, "Force Delete StatefulSet Pods". <https://kubernetes.io/docs/tasks/run-application/force-delete-stateful-set-pod/>
[^shutdown]: Kubernetes, "Node Shutdowns — Non-graceful node shutdown handling". <https://kubernetes.io/docs/concepts/cluster-administration/node-shutdown/>

- [Leases](https://kubernetes.io/docs/concepts/architecture/leases/) — 노드 lease 가 `spec.renewTime` 으로 하트비트를 나르는 방식
- [노드 압박 축출과 디스크 관리](../scheduling/노드%20압박%20축출·디스크%20관리.md) — kubelet 이 스스로 파드를 내보내는 다른 종류의 축출
- [노드 추가와 제거](노드%20추가·제거.md) — 계획된 정비에서 노드를 비우는 `cordon`·`drain`
- [컨테이너 런타임 인터페이스와 crictl](../architecture/컨테이너%20런타임%20인터페이스·crictl.md) — 노드 안에서 컨테이너를 직접 보는 도구
