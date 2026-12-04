---
title: PVC 장애 진단 — Pending·Multi-Attach·용량 가득
tags: [kubernetes, storage, pvc, storageclass, troubleshooting, multi-attach, volume-expansion]
status: draft
source:
  - https://kubernetes.io/docs/concepts/storage/storage-classes/
  - https://kubernetes.io/docs/concepts/storage/persistent-volumes/
  - https://docs.redhat.com/en/documentation/openshift_container_platform/4.20/html/storage/expanding-persistent-volumes
related:
  - ./NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md
  - ../README.md
  - ../../../book/kubernetes-in-action/10-01.PV%C2%B7PVC%C2%B7StorageClass%EC%99%80%20%EB%8F%99%EC%A0%81%20%ED%94%84%EB%A1%9C%EB%B9%84%EC%A0%80%EB%8B%9D.md
  - ../../../book/kubernetes-in-action/10-03.PV%20%EA%B4%80%EB%A6%AC%20%E2%80%94%20%EB%A6%AC%EC%82%AC%EC%9D%B4%EC%A6%88%C2%B7%EC%8A%A4%EB%83%85%EC%83%B7%C2%B7ephemeral.md
  - ../scheduling/%EB%85%B8%EB%93%9C%20%EC%95%95%EB%B0%95%20%EC%B6%95%EC%B6%9C%C2%B7%EB%94%94%EC%8A%A4%ED%81%AC%20%EA%B4%80%EB%A6%AC.md
updated: 2026-12-04
---

# PVC 장애 진단

---

> PVC 가 Pending·Multi-Attach·용량 가득으로 막힐 때 이벤트 한 줄로 원인 층을 가르고 복구하는 절차를, 클러스터에서 직접 재현한 출력으로 보입니다. [NFS CSI·PVC 수명·불변성](NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md)에서 나눈 문서이며, 삭제 정책과 PVC spec 불변성 같은 개념은 그 문서가 맡습니다.

## 학습 목표와 범위

> 이 문서는 NFS CSI·PVC 수명·불변성 문서의 §4~§7 을 옮긴 것이라 절 번호를 그대로 둡니다. §1~§3 은 그 문서에 있고, §8 은 이 문서에서 새로 썼습니다.

1. PVC 가 `Pending` 일 때 `describe` 이벤트로 StorageClass 누락과 정상 바인딩 대기를 구분하고 복구할 수 있습니다.
2. RWO 볼륨이 다른 노드의 파드에 걸릴 때 나는 Multi-Attach 오류를 읽고 복구할 수 있습니다.
3. 볼륨이 가득 찼을 때 PVC 를 확장해 복구하고, 확장이 안 되는 조건과 대안을 말할 수 있습니다.

PV·PVC·StorageClass 의 기본 바인딩 모델은 [10-01 PV·PVC·StorageClass와 동적 프로비저닝](../../../book/kubernetes-in-action/10-01.PV%C2%B7PVC%C2%B7StorageClass%EC%99%80%20%EB%8F%99%EC%A0%81%20%ED%94%84%EB%A1%9C%EB%B9%84%EC%A0%80%EB%8B%9D.md)이 정본입니다.

실무에서 겪은 사례입니다. 표에는 증상만 적었고, 원인은 오른쪽 절을 읽으면 풀립니다. 사내 폴더라 로컬 사본에서만 열립니다.

| 사례 | 겪은 증상 | 답하는 절 |
|---|---|---|
| [지운 볼륨을 다시 만들면 원래 크기가 돌아오지 않습니다](../../../../_company/task/2026-09-03_storage_pv-recreate-capacity-shortfall/README.md) | PVC 를 다시 만들자 `ProvisioningFailed` 가 나고 요청 8GiB 에 백엔드 잔여가 7.4GiB 여서 할당이 실패함 | [§8 스토리지 백엔드 용량 부족](#8-스토리지-백엔드-용량-부족) |
| [RWO 볼륨이 RollingUpdate 를 막아 배포가 멈췄습니다](../../../../_company/task/2026-08-31_storage_rwo-volume-rollout-deadlock/README.md) | 이미지 태그를 바꾼 뒤 새 파드가 18분간 `ContainerCreating` 에 머물고 이벤트에 `Multi-Attach error` 가 찍힘 | [§6 RWO 볼륨 Multi-Attach](#6-rwo-볼륨-multi-attach) |
| [PVC 사용률은 그 PVC 의 사용량이 아니었습니다](../../../../_company/task/2026-06-11_storage_alert-target-not-culprit/README.md) | PVC 가 86% 찼다는 알람이 왔는데 파드 안에서 재 보니 50Mi 만 쓰고 있음 | [§7 용량 가득과 볼륨 확장](#7-용량-가득과-볼륨-확장) |



## 4. PVC 장애 진단 순서

> PVC 가 막히면 명령을 바꾸기 전에 `describe` 이벤트의 Reason 한 줄부터 읽습니다. 그 한 줄이 장애가 어느 층에서 났는지 가르기 때문입니다.

스토리지 장애는 세 층에서 납니다. 클레임을 만들고 묶는 층(StorageClass 와 바인딩), 볼륨을 노드에 연결하는 attach 층, 노드가 마운트해 쓰는 mount·파일시스템 층입니다. 층마다 이벤트를 남기는 컴포넌트가 달라 Reason 도 다릅니다.

| 보이는 증상 | 이벤트 Reason 과 문구 | 원인 층 | 다루는 곳 |
|---|---|---|---|
| PVC 와 파드가 `Pending` | `ProvisioningFailed` `storageclass ... not found` | 없는 StorageClass | §5 |
| PVC 가 `Pending`, 파드는 아직 없음 | `WaitForFirstConsumer` `waiting for first consumer` | 정상 대기 (바인딩 모드) | §5 |
| 파드가 `ContainerCreating` 에서 멈춤 | `FailedAttachVolume` `Multi-Attach error` | attach: RWO 볼륨이 다른 노드에 붙어 있음 | §6 |
| 파드는 `Running`, 앱의 쓰기만 실패 | 앱 로그 `No space left on device` | 파일시스템: 용량 가득 | §7 |
| PVC 가 `Pending`, 클래스는 있음 | `ProvisioningFailed` 백엔드 용량 부족 취지의 오류 | 백엔드 잔여 용량이 요청보다 작음 | §8 |
| 파드가 `ContainerCreating`, 마운트 단계 실패 | `FailedMount` | mount: 권한·마운트 옵션·서버 | [NFS CSI 문서 §3](NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md#3-nfs-공유-스토리지의-권한과-한계) |

`FailedMount` 이벤트의 예는 [05-03 멀티 컨테이너·init·네이티브 사이드카와 삭제](../../../book/kubernetes-in-action/05-03.%EB%A9%80%ED%8B%B0%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%C2%B7init%C2%B7%EB%84%A4%EC%9D%B4%ED%8B%B0%EB%B8%8C%20%EC%82%AC%EC%9D%B4%EB%93%9C%EC%B9%B4%EC%99%80%20%EC%82%AD%EC%A0%9C.md)에 있고, 이 문서는 마운트 단계 실패를 재현하지 않았습니다.

### 시험 환경과 첫 조회 명령

이어지는 출력은 2026-12-04 에 OpenShift 4.20(Kubernetes v1.33.5) 의 시험 네임스페이스에서 직접 실행한 결과입니다. 노드 이름과 IP 는 `node-1`·`10.0.0.x` 로 바꿨습니다. 명령은 모두 `kubectl` 로 실행했고, 이 절들에서 OpenShift 에만 있는 동작은 만나지 않았습니다. 볼륨 백엔드는 OpenStack Cinder CSI 라서 NFS CSI 와 확장 방식이 다를 수 있습니다.

```bash
# 파드와 PVC 상태를 한 번에 봅니다
kubectl -n fault-lab-u6 get pvc,pod

# PVC 이벤트에서 프로비저닝 실패를 찾습니다
kubectl -n fault-lab-u6 describe pvc data-missing-sc

# 파드 이벤트에서 스케줄링·attach·mount 실패를 찾습니다
kubectl -n fault-lab-u6 describe pod app-missing-sc | sed -n '/^Events:/,$p'

# StorageClass 의 바인딩 모드와 확장 허용 여부를 봅니다
kubectl get sc
```

시험 클러스터의 StorageClass 는 둘입니다.

```bash
# 결과 (시험 클러스터)
NAME                               PROVISIONER                RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
standard-csi                       cinder.csi.openstack.org   Delete          WaitForFirstConsumer   true                   142d
standard-csi-immediate (default)   cinder.csi.openstack.org   Retain          Immediate              true                   142d
```

`standard-csi` 는 `WaitForFirstConsumer` 와 `Delete` 입니다. 기본 클래스 `standard-csi-immediate` 는 `Immediate` 와 `Retain` 입니다. PVC 가 `storageClassName` 을 생략하면 기본 클래스가 붙습니다[^k8s-default]. 이 클러스터에서는 `Retain` 이 적용되어 PVC 를 지워도 PV 와 백엔드 볼륨이 남습니다([NFS CSI 문서 §1](NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md#1-delete-와-ondelete)의 `Retain` 행). 이 절들의 시험은 모두 `standard-csi` 를 지정했습니다.



## 5. StorageClass 누락

> 없는 StorageClass 이름을 쓴 PVC 는 `Pending` 에서 움직이지 않고, `storageClassName` 은 불변이라 PVC 를 지우고 다시 만들어야 풀립니다.

다른 클러스터에서 가져온 매니페스트의 `fast-ssd` 같은 클래스 이름이 이 클러스터에 없으면 PVC 는 만들어지지만 볼륨이 생기지 않습니다. 아래 매니페스트가 그 상황입니다. 파드는 PVC 를 `/data` 에 마운트합니다.

```yaml
# PVC: 이 클러스터에 없는 클래스 이름을 지정합니다
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data-missing-sc
  namespace: fault-lab-u6
spec:
  storageClassName: fast-ssd
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 1Gi
```

### Pending 이벤트로 원인 찾기

적용 15초 뒤에 PVC 와 파드를 조회합니다. 둘 다 `Pending` 입니다.

```bash
# PVC 와 파드 상태를 봅니다
kubectl -n fault-lab-u6 get pvc,pod
```

```bash
# 결과
NAME                                    STATUS    VOLUME   CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
persistentvolumeclaim/data-missing-sc   Pending                                      fast-ssd       <unset>                 15s

NAME                 READY   STATUS    RESTARTS   AGE
pod/app-missing-sc   0/1     Pending   0          15s
```

원인은 PVC 이벤트에 있습니다. 파드 이벤트는 PVC 가 묶이지 않았다는 결과만 알려 줍니다.

```bash
# PVC 의 이벤트를 봅니다
kubectl -n fault-lab-u6 describe pvc data-missing-sc
```

```bash
# 결과
Name:          data-missing-sc
Namespace:     fault-lab-u6
StorageClass:  fast-ssd
Status:        Pending
Volume:        
Labels:        <none>
Annotations:   <none>
Finalizers:    [kubernetes.io/pvc-protection]
Capacity:      
Access Modes:  
VolumeMode:    Filesystem
Used By:       app-missing-sc
Events:
  Type     Reason              Age               From                         Message
  ----     ------              ----              ----                         -------
  Warning  ProvisioningFailed  6s (x2 over 16s)  persistentvolume-controller  storageclass.storage.k8s.io "fast-ssd" not found
```

```bash
# 파드의 이벤트를 봅니다
kubectl -n fault-lab-u6 describe pod app-missing-sc | sed -n '/^Events:/,$p'
```

```bash
# 결과
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  15s   default-scheduler  0/6 nodes are available: pod has unbound immediate PersistentVolumeClaims. preemption: 0/6 nodes are available: 6 Preemption is not helpful for scheduling.
```

원인은 PVC 이벤트의 `storageclass.storage.k8s.io "fast-ssd" not found` 입니다. 파드의 `FailedScheduling` 은 그 결과입니다.

### 지우고 다시 만들어 복구

`storageClassName` 은 PVC 생성 뒤 바꿀 수 없으므로([NFS CSI 문서 §2](NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md#2-pvc-spec-불변성)) 파드와 PVC 를 지우고 존재하는 클래스로 다시 만듭니다. PVC 는 파드가 쓰는 동안 삭제 보호 finalizer 에 막히므로 파드를 먼저 지웁니다.

```bash
# 파드를 먼저, PVC 를 그다음에 지웁니다
kubectl -n fault-lab-u6 delete pod app-missing-sc
kubectl -n fault-lab-u6 delete pvc data-missing-sc

# 클래스 이름만 standard-csi 로 바꿔 다시 만듭니다
kubectl apply -f s1-fixed.yaml
```

46초 뒤 PVC 는 `Bound`, 파드는 `Running` 입니다.

```bash
# 결과
NAME                                    STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
persistentvolumeclaim/data-missing-sc   Bound    pvc-85d15796-d606-4391-a8b7-756bd57a5402   1Gi        RWO            standard-csi   <unset>                 46s

NAME                 READY   STATUS    RESTARTS   AGE
pod/app-missing-sc   1/1     Running   0          46s
```

복구 중 이벤트에 `waiting for first consumer to be created before binding` 이 한 번 나옵니다. Reason 은 `WaitForFirstConsumer` 입니다. `standard-csi` 가 이 바인딩 모드이기 때문이며, 이 클래스의 PVC 는 파드가 생기기 전까지 `Pending` 이 정상입니다[^k8s-bind]. 이벤트가 `not found` 이면 장애이고 `waiting for first consumer` 이면 정상 대기입니다.



## 6. RWO 볼륨 Multi-Attach

> ReadWriteOnce 볼륨은 한 노드에만 붙으므로, 같은 PVC 를 다른 노드의 파드가 쓰려 하면 attach 단계에서 막혀 파드가 `ContainerCreating` 에 머뭅니다.

`ReadWriteOnce` 는 한 노드가 읽고 쓸 수 있다는 뜻입니다. 같은 노드의 파드 여럿은 함께 쓸 수 있지만 다른 노드의 파드는 쓰지 못합니다[^k8s-access]. 블록 볼륨은 한 노드에 attach(볼륨을 노드에 연결하는 일)되고, 그 기록이 `VolumeAttachment` 리소스입니다. 롤링 업데이트에서 새 파드가 다른 노드에 놓이거나 노드를 비울 때 이 조건에 걸립니다.

시험은 §5 에서 복구한 파드 `app-missing-sc` 가 쓰는 PVC 에 다른 노드의 파드를 하나 더 붙이는 방식입니다. 먼저 이 파드가 어느 노드에 있는지 봅니다.

```bash
# 첫 파드의 노드를 확인합니다
kubectl -n fault-lab-u6 get pod app-missing-sc -o wide
```

```bash
# 결과
NAME             READY   STATUS    RESTARTS   AGE   IP             NODE                         NOMINATED NODE   READINESS GATES
app-missing-sc   1/1     Running   0          52s   10.0.0.11      node-1                       <none>           <none>
```

두 번째 파드는 같은 PVC 를 마운트하되 `nodeName` 으로 다른 노드에 고정합니다. 스케줄러를 거치지 않으므로 시험 조건을 확실히 만듭니다.

```yaml
# 두 번째 파드: 첫 파드와 다른 노드(node-2)에 고정합니다
apiVersion: v1
kind: Pod
metadata:
  name: app-other-node
  namespace: fault-lab-u6
spec:
  nodeName: node-2
  containers:
  - name: app
    image: registry.access.redhat.com/ubi9/ubi-minimal:latest
    command: ["sleep","3600"]
    volumeMounts:
    - {name: data, mountPath: /data}
  volumes:
  - name: data
    persistentVolumeClaim:
      claimName: data-missing-sc
```

### Multi-Attach 이벤트 읽기

적용 75초 뒤 두 번째 파드는 `ContainerCreating` 입니다. 노드에는 배정됐지만 볼륨이 붙지 않아 컨테이너가 시작되지 않습니다.

```bash
# 두 파드의 상태를 봅니다
kubectl -n fault-lab-u6 get pod -o wide
```

```bash
# 결과
NAME             READY   STATUS              RESTARTS   AGE    IP             NODE                         NOMINATED NODE   READINESS GATES
app-missing-sc   1/1     Running             0          2m8s   10.0.0.11      node-1                       <none>           <none>
app-other-node   0/1     ContainerCreating   0          75s    <none>         node-2                       <none>           <none>
```

```bash
# 두 번째 파드의 이벤트를 봅니다
kubectl -n fault-lab-u6 describe pod app-other-node | sed -n '/^Events:/,$p'
```

```bash
# 결과
Events:
  Type     Reason              Age   From                     Message
  ----     ------              ----  ----                     -------
  Warning  FailedAttachVolume  75s   attachdetach-controller  Multi-Attach error for volume "pvc-85d15796-d606-4391-a8b7-756bd57a5402" Volume is already used by pod(s) app-missing-sc
```

이벤트를 낸 쪽은 kubelet 이 아니라 `attachdetach-controller` 입니다. Reason 은 `FailedAttachVolume` 입니다. 메시지 끝의 `Volume is already used by pod(s) app-missing-sc` 가 볼륨을 쥔 파드의 이름을 알려 줍니다. `VolumeAttachment` 를 보면 볼륨이 첫 노드에 붙어 있습니다.

```bash
# 볼륨이 붙은 노드를 확인합니다
kubectl get volumeattachment | grep -E 'NAME|pvc-85d15796'
```

```bash
# 결과
NAME                                                                   ATTACHER                   PV                                         NODE                         ATTACHED   AGE
csi-25ded317fdfd30669b581044a99af878d5ea2e898456a88213ca480201880a66   cinder.csi.openstack.org   pvc-85d15796-d606-4391-a8b7-756bd57a5402   node-1                       true       2m6s
```

4분 36초가 지나도 이벤트는 이 한 줄뿐이었고 `FailedMount` 는 나오지 않았습니다. attach 단계에서 막히면 마운트 단계까지 가지 못하기 때문입니다.

```bash
# 4분 36초 뒤 이벤트를 다시 봅니다
kubectl -n fault-lab-u6 describe pod app-other-node | sed -n '/^Events:/,$p'
```

```bash
# 결과
Events:
  Type     Reason              Age    From                     Message
  ----     ------              ----   ----                     -------
  Warning  FailedAttachVolume  4m36s  attachdetach-controller  Multi-Attach error for volume "pvc-85d15796-d606-4391-a8b7-756bd57a5402" Volume is already used by pod(s) app-missing-sc
```

### 볼륨을 쥔 파드를 지워 복구

볼륨을 쥔 파드를 지우면 `VolumeAttachment` 가 첫 노드에서 풀리고 두 번째 노드에 새로 붙습니다. 이 PVC 를 쓰는 앱이 하나뿐일 때만 지웁니다. 지우면 그 앱이 멈추기 때문입니다.

```bash
# 볼륨을 쥔 첫 파드를 지웁니다
kubectl -n fault-lab-u6 delete pod app-missing-sc

# 1분 안에 두 번째 파드가 Running 이 됩니다
kubectl -n fault-lab-u6 get pod -o wide
```

```bash
# 결과
NAME             READY   STATUS    RESTARTS   AGE     IP             NODE                         NOMINATED NODE   READINESS GATES
app-other-node   1/1     Running   0          6m11s   10.0.0.12      node-2                       <none>           <none>
```

두 번째 파드의 이벤트에는 첫 줄의 `FailedAttachVolume` 아래로 `SuccessfulAttachVolume` 이 이어집니다.

```bash
# 두 번째 파드의 이벤트를 봅니다
kubectl -n fault-lab-u6 describe pod app-other-node | sed -n '/^Events:/,$p'
```

```bash
# 결과
Events:
  Type     Reason                  Age    From                     Message
  ----     ------                  ----   ----                     -------
  Warning  FailedAttachVolume      6m11s  attachdetach-controller  Multi-Attach error for volume "pvc-85d15796-d606-4391-a8b7-756bd57a5402" Volume is already used by pod(s) app-missing-sc
  Normal   SuccessfulAttachVolume  52s    attachdetach-controller  AttachVolume.Attach succeeded for volume "pvc-85d15796-d606-4391-a8b7-756bd57a5402"
  Normal   AddedInterface          51s    multus                   Add eth0 [10.0.0.12   /23] from ovn-kubernetes
  Normal   Pulling                 51s    kubelet                  Pulling image "registry.access.redhat.com/ubi9/ubi-minimal:latest"
  Normal   Pulled                  44s    kubelet                  Successfully pulled image "registry.access.redhat.com/ubi9/ubi-minimal:latest" in 6.496s (6.496s including waiting). Image size: 108662719 bytes.
  Normal   Created                 44s    kubelet                  Created container: app
  Normal   Started                 44s    kubelet                  Started container app
```

`VolumeAttachment` 도 두 번째 노드로 바뀌었습니다.

```bash
# 볼륨이 붙은 노드를 다시 확인합니다
kubectl get volumeattachment | grep -E 'NAME|pvc-85d15796'
```

```bash
# 결과
NAME                                                                   ATTACHER                   PV                                         NODE                         ATTACHED   AGE
csi-5c39c122a572f258915a72397503b1e66a4dc71509ad3cd6c938c4f437062536   cinder.csi.openstack.org   pvc-85d15796-d606-4391-a8b7-756bd57a5402   node-2                       true       53s
```

### 재현하지 않은 경우

노드가 죽어서 옛 파드가 `Terminating` 에서 멈추는 경우는 재현하지 않았습니다. 이 시험은 노드 설정을 바꾸지 않는 범위에서 했습니다. Deployment 의 기본 롤링 업데이트는 새 파드를 먼저 띄우므로 새 파드가 다른 노드에 놓이면 같은 조건이 되지만, 이 조합도 시험하지 않았습니다. 피하려면 `strategy: Recreate` 를 검토합니다.



## 7. 용량 가득과 볼륨 확장

> 볼륨이 가득 차면 파드는 `Running` 인 채 앱의 쓰기만 실패합니다. StorageClass 가 확장을 허용하면 PVC 요청 크기를 키워 복구하되, 파일시스템 확장은 파드를 다시 띄워야 끝납니다.

### 가득 찬 볼륨의 증상

1Gi PVC 를 `/data` 에 마운트한 파드 `app-full` 로 시험합니다. 매니페스트는 §5 와 같은 모양이고 PVC 이름과 클래스만 다릅니다(`data-full`, `standard-csi`).

```bash
# PVC 와 파드를 만들고 파드가 Ready 가 될 때까지 기다립니다
kubectl apply -f s3.yaml
kubectl -n fault-lab-u6 wait --for=condition=Ready pod/app-full --timeout=120s

# PVC 상태를 봅니다
kubectl -n fault-lab-u6 get pvc data-full
```

```bash
# 결과
persistentvolumeclaim/data-full created
pod/app-full created
pod/app-full condition met
NAME        STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
data-full   Bound    pvc-37b2d77b-69b6-47c7-a8a9-b6d657cc970d   1Gi        RWO            standard-csi   <unset>                 17s
```

채우기 전에 마운트 지점의 용량을 봅니다.

```bash
# 마운트 지점의 용량을 봅니다
kubectl -n fault-lab-u6 exec app-full -- df -h /data
```

```bash
# 결과
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdf        974M   24K  958M   1% /data
```

`dd` 로 볼륨을 끝까지 채웁니다. 이 방법은 시험에서만 쓰고 운영 볼륨에는 쓰지 않습니다.

```bash
# 0 으로 채운 파일을 용량이 다할 때까지 씁니다
kubectl -n fault-lab-u6 exec app-full -- sh -c 'dd if=/dev/zero of=/data/fill.bin bs=1M 2>&1; echo "dd exit=$?"'
```

```bash
# 결과
dd: error writing '/data/fill.bin': No space left on device
958+0 records in
957+0 records out
1003896832 bytes (1.0 GB, 957 MiB) copied, 1.56895 s, 640 MB/s
dd exit=1
```

`Avail` 이 0 이 되고 앱의 쓰기도 실패합니다.

```bash
# 채운 뒤 용량을 봅니다
kubectl -n fault-lab-u6 exec app-full -- df -h /data
```

```bash
# 결과
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdf        974M  958M     0 100% /data
```

```bash
# 앱이 쓰는 것처럼 파일을 하나 씁니다
kubectl -n fault-lab-u6 exec app-full -- sh -c 'echo hello > /data/app.log; echo "write exit=$?"'
```

```bash
# 결과
sh: line 1: echo: write error: No space left on device
write exit=1
```

파드는 `Running` 이고 `READY 1/1` 이므로 `get pods` 만 보면 정상입니다. 앱 로그나 `df` 에서만 장애가 보입니다.

### 확장 요청과 파일시스템 확장

확장은 StorageClass 의 `allowVolumeExpansion` 이 `true` 일 때만 됩니다[^k8s-expand]. 먼저 확인하고 PVC 의 요청 크기를 2Gi 로 올립니다.

```bash
# 클래스가 확장을 허용하는지 확인합니다
kubectl get sc standard-csi -o jsonpath='expand={.allowVolumeExpansion}{"\n"}'
```

```bash
# 결과
expand=true
```

```bash
# 요청 크기를 1Gi 에서 2Gi 로 올립니다
kubectl -n fault-lab-u6 patch pvc data-full --type merge -p '{"spec":{"resources":{"requests":{"storage":"2Gi"}}}}'

# PVC 조건과 용량을 봅니다
kubectl -n fault-lab-u6 get pvc data-full -o jsonpath='{range .status.conditions[*]}{.type}={.status} {.message}{"\n"}{end}capacity={.status.capacity.storage}{"\n"}'
```

```bash
# 결과
persistentvolumeclaim/data-full patched
Resizing=True 
FileSystemResizePending=True Waiting for user to (re-)start a pod to finish file system resize of volume on node.
capacity=1Gi
```

`FileSystemResizePending` 조건의 메시지가 다음 행동을 알려 줍니다. 파드를 다시 시작해야 파일시스템 확장이 끝납니다. 40초 뒤에도 PVC 용량은 1Gi 이고 `df` 는 그대로 가득 차 있습니다.

```bash
# 확장 요청 뒤 PVC 와 마운트 지점을 봅니다
kubectl -n fault-lab-u6 get pvc data-full
kubectl -n fault-lab-u6 exec app-full -- df -h /data
```

```bash
# 결과
NAME        STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
data-full   Bound    pvc-37b2d77b-69b6-47c7-a8a9-b6d657cc970d   1Gi        RWO            standard-csi   <unset>                 71s
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdf        974M  958M     0 100% /data
```

이벤트도 볼륨 확장은 끝났고 파일시스템 확장을 기다린다고 보여 줍니다.

```bash
# PVC 이벤트를 봅니다
kubectl -n fault-lab-u6 get events --field-selector involvedObject.name=data-full --sort-by=.lastTimestamp | tail -6
```

```bash
# 결과
71s         Normal   ExternalProvisioning       persistentvolumeclaim/data-full   Waiting for a volume to be created either by the external provisioner 'cinder.csi.openstack.org' or manually by the system administrator. If volume creation is delayed, please verify that the provisioner is running and correctly registered.
71s         Normal   Provisioning               persistentvolumeclaim/data-full   External provisioner is provisioning volume for claim "fault-lab-u6/data-full"
71s         Normal   ProvisioningSucceeded      persistentvolumeclaim/data-full   Successfully provisioned volume pvc-37b2d77b-69b6-47c7-a8a9-b6d657cc970d
46s         Normal   ExternalExpanding          persistentvolumeclaim/data-full   waiting for an external controller to expand this PVC
45s         Normal   Resizing                   persistentvolumeclaim/data-full   External resizer is resizing volume pvc-37b2d77b-69b6-47c7-a8a9-b6d657cc970d
44s         Normal   FileSystemResizeRequired   persistentvolumeclaim/data-full   Require file system resize of volume on node
```

앱의 쓰기도 계속 실패합니다. `app.log` 의 크기가 0 인 것은 파일 이름만 만들어지고 데이터는 한 바이트도 쓰지 못했다는 뜻입니다.

```bash
# 앱의 쓰기를 다시 시도합니다
kubectl -n fault-lab-u6 exec app-full -- sh -c 'echo hello > /data/app.log; echo "write exit=$?"; ls -l /data'
```

```bash
# 결과
sh: line 1: echo: write error: No space left on device
write exit=1
total 980388
-rw-r--r--. 1 root root          0 Dec  4 03:45 app.log
-rw-r--r--. 1 root root 1003896832 Dec  4 03:44 fill.bin
drwx------. 2 root root      16384 Dec  4 03:44 lost+found
```

Cinder 처럼 파일시스템 확장이 필요한 볼륨은 두 단계로 늘어납니다. 클라우드 쪽 볼륨을 먼저 키웁니다. 그다음 새 파드가 뜰 때 노드가 파일시스템을 키웁니다[^ocp-expand]. 이 시험에서는 볼륨 확장(`Resizing`)이 끝난 뒤 `FileSystemResizePending` 에서 멈췄습니다.

### 파드 재시작으로 확장 마무리

파드를 지우고 같은 매니페스트로 다시 만듭니다. 두 번째 줄 `apply` 는 PVC 부분에서 오류를 냅니다. 이유는 아래에서 설명합니다.

```bash
# 파드를 지우고 같은 매니페스트로 다시 만듭니다
kubectl -n fault-lab-u6 delete pod app-full
kubectl apply -f s3.yaml
kubectl -n fault-lab-u6 wait --for=condition=Ready pod/app-full --timeout=180s
```

```bash
# 결과
pod "app-full" deleted
pod/app-full created
The PersistentVolumeClaim "data-full" is invalid: spec.resources.requests.storage: Forbidden: field can not be less than status.capacity
pod/app-full condition met
```

파드가 다시 뜨면 PVC 용량이 2Gi 가 되고 `FileSystemResizePending` 조건이 사라집니다. `df` 의 `Size` 도 2.0G 가 되어 `Avail` 이 1008M 입니다.

```bash
# 재시작 뒤 PVC, 마운트 지점, 조건을 봅니다
kubectl -n fault-lab-u6 get pvc data-full
kubectl -n fault-lab-u6 exec app-full -- df -h /data
kubectl -n fault-lab-u6 get pvc data-full -o jsonpath='conditions={.status.conditions}{"\n"}'
```

```bash
# 결과
NAME        STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
data-full   Bound    pvc-37b2d77b-69b6-47c7-a8a9-b6d657cc970d   2Gi        RWO            standard-csi   <unset>                 2m5s
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdf        2.0G  958M 1008M  49% /data
conditions=
```

앱의 쓰기도 성공합니다.

```bash
# 앱의 쓰기를 다시 시도합니다
kubectl -n fault-lab-u6 exec app-full -- sh -c 'echo hello > /data/app.log; echo "write exit=$?"; ls -l /data'
```

```bash
# 결과
write exit=0
total 980392
-rw-r--r--. 1 root root          6 Dec  4 03:46 app.log
-rw-r--r--. 1 root root 1003896832 Dec  4 03:45 fill.bin
drwx------. 2 root root      16384 Dec  4 03:44 lost+found
```

이벤트에는 `FileSystemResizeSuccessful` 이 새로 찍힙니다.

```bash
# PVC 이벤트를 봅니다
kubectl -n fault-lab-u6 get events --field-selector involvedObject.name=data-full --sort-by=.lastTimestamp | tail -3
```

```bash
# 결과
100s        Normal   Resizing                     persistentvolumeclaim/data-full   External resizer is resizing volume pvc-37b2d77b-69b6-47c7-a8a9-b6d657cc970d
99s         Normal   FileSystemResizeRequired     persistentvolumeclaim/data-full   Require file system resize of volume on node
5s          Normal   FileSystemResizeSuccessful   persistentvolumeclaim/data-full   MountVolume.NodeExpandVolume succeeded for volume "pvc-37b2d77b-69b6-47c7-a8a9-b6d657cc970d" node-3                    
```

### 줄일 수 없는 조건과 확장이 안 될 때

앞 절의 `kubectl apply -f s3.yaml` 오류는 매니페스트가 아직 `1Gi` 를 요청하기 때문입니다. PVC 는 줄일 수 없고 새 값은 `status.capacity` 보다 커야 합니다[^k8s-expand]. 확장한 뒤에는 Git 의 매니페스트와 Helm values 도 새 크기로 고칩니다. 그러지 않으면 다음 배포가 같은 오류로 막힙니다.

클래스의 `allowVolumeExpansion` 이 없거나 `false` 이면 확장이 거부됩니다[^k8s-expand]. 시험 클러스터의 두 클래스는 모두 `true` 라서 이 경우는 재현하지 못했습니다. 대안은 둘입니다.

- 공간 비우기: 앱이 쌓은 로그와 임시 파일을 지워 당장의 쓰기를 살립니다.
- 더 큰 PVC 로 옮기기: 새 PVC 를 만들고 두 PVC 를 함께 마운트한 파드로 데이터를 복사한 뒤 앱을 새 PVC 로 바꿉니다.

두 번째 대안은 시험하지 않았습니다. 복사가 끝나고 검증하기 전에는 옛 PVC 를 지우지 않습니다. 옛 PVC 가 `Delete` 클래스이면 지우는 순간 데이터가 사라집니다([NFS CSI 문서 §1](NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md#1-delete-와-ondelete)).



## 8. 스토리지 백엔드 용량 부족

> PVC 가 `Pending` 이고 이벤트에 `ProvisioningFailed` 가 찍히는데 StorageClass 가 멀쩡하면, 백엔드에 남은 공간이 요청 크기보다 작은지 먼저 봅니다. 풀려면 요청을 백엔드 잔여 용량 안으로 줄이거나 백엔드 용량을 늘립니다.

이 절은 시험 클러스터에서 재현하지 않았습니다. 사내 고객사 사례의 기록(위 실무 사례 표 첫 행)에서 사실만 옮겼습니다. 아래에는 이벤트 원문이나 명령 출력을 싣지 않습니다.

### 증상

동적 프로비저닝은 PVC 가 들어온 순간 백엔드에 공간이 있는지를 묻습니다. 이 방식은 PVC 를 만들면 StorageClass 가 가리키는 스토리지에 볼륨을 그때 만들어 붙입니다.

사례에서는 손상된 Redis 볼륨의 PVC 와 PV 를 지우고 같은 크기로 다시 만들려 하자 PVC 는 만들어졌지만 볼륨이 할당되지 않았습니다. `kubectl describe pvc` 로 보니 스토리지 쪽 용량 부족으로 `ProvisioningFailed` 였고, 요청은 8GiB 인데 백엔드 가용은 7.4GiB 였습니다.

### §5 와 가르는 법

겉모습은 §5 와 같습니다. PVC 는 `Pending` 이고 이벤트 Reason 은 `ProvisioningFailed` 입니다. 갈리는 곳은 원인입니다.

| 구분 | §5 StorageClass 누락 | §8 백엔드 용량 부족 |
|---|---|---|
| StorageClass | 클러스터에 없음 (`storageclass ... not found`) | 있고 백엔드와 이어져 있음 |
| 막힌 지점 | 클래스 이름을 찾는 단계 | 백엔드에 볼륨을 만드는 단계 |
| 이벤트 문구 | §5 에서 재현한 `not found` 문구 | 용량 부족이라는 취지의 백엔드 오류. 정확한 문구는 확인하지 못함 |

`kubectl get storageclass` 로 PVC 가 지정한 클래스가 있는지부터 봅니다. 있으면 §5 가 아니라 이 절로 옵니다.

### 원인 확인

원인은 백엔드 잔여 용량이 요청 크기보다 작은 것입니다. 사례에서는 7.4GiB < 8GiB 였습니다. 같은 8GiB 로 잘 돌던 볼륨이었다는 사실은 판정에 들어가지 않습니다. 볼륨을 지우고 다시 만드는 일은 복구가 아니라 새 할당이라서, 크기가 그 순간 남은 공간에 묶이기 때문입니다.

확인은 두 숫자를 맞댑니다. `kubectl describe pvc` 이벤트의 요청 크기와 스토리지 관리 화면의 가용 용량입니다. 요청이 더 크면 이 절의 원인입니다.

사례 기록에는 지운 볼륨의 공간이 왜 돌아오지 않았는지가 적혀 있지 않습니다. PV 의 `reclaimPolicy` 가 `Retain` 이면 PV 가 사라져도 백엔드 볼륨은 남을 수 있습니다. 공간을 비우려고 볼륨을 지웠다면 클래스의 `reclaimPolicy` 와 백엔드 쪽 실물을 함께 확인합니다.

### 조치

사례의 조치는 두 가지였습니다.

- 요청 크기 줄이기: StatefulSet 을 0 으로 두고 지운 PVC 와 같은 이름의 PVC 를 2Gi 로 직접 만들었습니다. 그다음 StatefulSet 을 1 로 올렸습니다. StatefulSet 은 같은 이름의 PVC 가 이미 있으면 새로 만들지 않고 그대로 쓰므로 템플릿의 8Gi 는 쓰이지 않았습니다.
- 백엔드 용량 늘리기: 이후 스토리지 담당자를 통해 용량을 미리 늘리라고 권고했습니다.

첫 번째 방법은 StatefulSet 정의를 두고 크기만 바꾸므로 템플릿에는 여전히 8Gi 가 남습니다. 백엔드 용량이 그대로인 채 누군가 PVC 를 다시 지우면 같은 실패가 되풀이됩니다. 용량을 줄여도 되는지는 앱의 실제 사용량을 보고 정해야 하는데, 사례 기록에는 그 근거가 없습니다.



## 관련 문서

- [NFS CSI·PVC 수명·불변성](./NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md) — `reclaimPolicy`·`onDelete` 삭제 정책과 PVC spec 불변성, 이 문서의 원래 자리
- [08_cloud/docs/kubernetes 인덱스](../README.md) — 쿠버네티스 공식문서 정독 지도
- [PV 관리 — 리사이즈·스냅샷·ephemeral](../../../book/kubernetes-in-action/10-03.PV%20%EA%B4%80%EB%A6%AC%20%E2%80%94%20%EB%A6%AC%EC%82%AC%EC%9D%B4%EC%A6%88%C2%B7%EC%8A%A4%EB%83%85%EC%83%B7%C2%B7ephemeral.md) — 볼륨 확장의 일반 원리
- [노드 압박 축출과 디스크 관리](../scheduling/%EB%85%B8%EB%93%9C%20%EC%95%95%EB%B0%95%20%EC%B6%95%EC%B6%9C%C2%B7%EB%94%94%EC%8A%A4%ED%81%AC%20%EA%B4%80%EB%A6%AC.md) — 볼륨이 아니라 노드 디스크가 찰 때의 `DiskPressure`



## 참고 자료

[^k8s-default]: Kubernetes — Storage Classes, Default StorageClass. PVC 가 `storageClassName` 을 지정하지 않으면 기본 StorageClass 가 쓰입니다. <https://kubernetes.io/docs/concepts/storage/storage-classes/> (2026-12-04 조회)
[^k8s-bind]: Kubernetes — Storage Classes, Volume binding mode. `WaitForFirstConsumer` 는 PVC 를 쓰는 파드가 만들어질 때까지 바인딩과 프로비저닝을 미룹니다. <https://kubernetes.io/docs/concepts/storage/storage-classes/> (2026-12-04 조회)
[^k8s-access]: Kubernetes — Persistent Volumes, Access Modes. `ReadWriteOnce` 볼륨은 한 노드에서 읽고 쓸 수 있고, 같은 노드에서 도는 여러 파드는 함께 접근할 수 있습니다. <https://kubernetes.io/docs/concepts/storage/persistent-volumes/> (2026-12-04 조회)
[^k8s-expand]: Kubernetes — Persistent Volumes, Expanding Persistent Volumes Claims. StorageClass 의 `allowVolumeExpansion` 이 `true` 일 때만 PVC 를 확장할 수 있고, 현재 크기보다 작게 줄이는 것은 지원하지 않습니다. <https://kubernetes.io/docs/concepts/storage/persistent-volumes/> (2026-12-04 조회)
[^ocp-expand]: OpenShift Container Platform 4.20 — Expanding persistent volumes. Cinder 처럼 파일시스템 확장이 필요한 유형은 클라우드 볼륨 확장과 노드의 파일시스템 확장 두 단계이고, 노드 확장은 볼륨을 쓰는 새 파드가 시작될 때 일어납니다. <https://docs.redhat.com/en/documentation/openshift_container_platform/4.20/html/storage/expanding-persistent-volumes> (2026-12-04 조회)
