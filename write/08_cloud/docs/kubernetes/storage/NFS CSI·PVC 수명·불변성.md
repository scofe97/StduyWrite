---
title: NFS CSI·PVC 수명·불변성
tags: [kubernetes, storage, nfs-csi, storageclass, pvc, statefulset, reclaimpolicy]
status: draft
source:
  - https://kubernetes.io/docs/concepts/storage/storage-classes/
  - https://kubernetes.io/docs/concepts/storage/persistent-volumes/
  - https://github.com/kubernetes-csi/csi-driver-nfs/blob/master/docs/driver-parameters.md
  - https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/
related:
  - ../README.md
  - ./PVC%20장애%20진단.md
  - ../workloads/%ED%8C%8C%EB%93%9C%20%ED%85%9C%ED%94%8C%EB%A6%BF%20%EB%B3%80%EA%B2%BD%EA%B3%BC%20%EC%9E%AC%EA%B8%B0%EB%8F%99.md
  - ../../../book/kubernetes-in-action/10-01.PV%C2%B7PVC%C2%B7StorageClass%EC%99%80%20%EB%8F%99%EC%A0%81%20%ED%94%84%EB%A1%9C%EB%B9%84%EC%A0%80%EB%8B%9D.md
  - ../../../book/kubernetes-in-action/16-02.StatefulSet%20%EB%8F%99%EC%9E%91%20%E2%80%94%20%EB%AF%B8%EC%8B%B1%20%ED%8C%8C%EB%93%9C%C2%B7%EB%85%B8%EB%93%9C%20%EC%9E%A5%EC%95%A0%C2%B7%EC%8A%A4%EC%BC%80%EC%9D%BC%C2%B7retention.md
  - ../../../../07_devops/docs/helm/03-04.Helmfile.md
updated: 2026-12-04
---

# NFS CSI·PVC 수명·불변성

---

> 온프레미스 NFS CSI 환경에서 `reclaimPolicy` 와 드라이버 `onDelete` 파라미터가 데이터 삭제 여부를 어떻게 가르는지, 그리고 `PVC` spec 불변성이 Helm 업그레이드를 왜 막는지 정리합니다. PVC 장애 진단은 [PVC 장애 진단](PVC%20장애%20진단.md) 문서로 나눴습니다.

## 학습 목표와 범위

> NFS 기반 동적 프로비저닝 클러스터에서 네임스페이스 삭제와 차트 업그레이드 시 발생할 수 있는 스토리지 사고를 사전에 판별할 수 있습니다.

1. `StorageClass` 의 `reclaimPolicy: Delete` 와 NFS CSI 의 `onDelete` 파라미터 차이를 설명할 수 있습니다.
2. 네임스페이스 삭제나 `helmfile destroy` 실행 전에 백업과 `StorageClass` 파라미터를 확인해야 하는 이유를 설명할 수 있습니다.
3. `PVC` 와 `StatefulSet` `volumeClaimTemplates` 의 불변 필드가 Helm 업그레이드 실패로 이어지는 경로를 진단할 수 있습니다.

PV·PVC·StorageClass 의 기본 바인딩 모델은 [10-01 PV·PVC·StorageClass와 동적 프로비저닝](../../../book/kubernetes-in-action/10-01.PV%C2%B7PVC%C2%B7StorageClass%EC%99%80%20%EB%8F%99%EC%A0%81%20%ED%94%84%EB%A1%9C%EB%B9%84%EC%A0%80%EB%8B%9D.md)이 정본입니다. 이 문서는 공식 문서와 `csi-driver-nfs` 드라이버 파라미터 명세를 바탕으로 삭제 정책과 불변성 장애를 다룹니다. PVC 가 Pending·Multi-Attach·용량 가득으로 막힐 때의 진단과 복구는 [PVC 장애 진단](PVC%20장애%20진단.md)으로 나눴습니다.



## 1. Delete 와 onDelete

> `StorageClass` 의 `reclaimPolicy` 가 `Delete` 이면 PVC 삭제 시 NFS 디렉터리도 함께 지워지지만, NFS CSI 의 `onDelete` 파라미터가 최종 파일 보존 여부를 덮어쓸 수 있습니다.

`kubectl delete namespace` 로 스택을 내렸다가 Git 저장소, 레지스트리 이미지, DB 파일이 NFS 에서 통째로 사라지는 사고가 흔합니다. 네임스페이스가 지워지면 그 안의 PVC 도 함께 삭제되기 때문입니다.

Kubernetes `StorageClass` 의 반환 정책(`reclaimPolicy`) 기본값은 `Delete` 입니다[^k8s-sc]. PVC 가 삭제되면 컨트롤러가 바인딩된 PV 를 해제하고 CSI 드라이버의 `DeleteVolume` RPC 를 호출합니다.

`csi-driver-nfs` 드라이버는 이때 `parameters.onDelete` (삭제 시 디렉터리 처리 옵션) 값을 읽어 실제 동작을 결정합니다[^nfs-csi].

| 반환 정책 | `onDelete` 옵션 | PVC 삭제 후 PV 상태 | NFS 서버 디렉터리 결과 |
|---|---|---|---|
| `Delete` | 미지정 또는 `delete` | PV 자동 삭제 | 하위 디렉터리와 데이터 완전 삭제 |
| `Delete` | `retain` | PV 자동 삭제 | NFS 디렉터리는 그대로 남음 |
| `Delete` | `archive` | PV 자동 삭제 | `archived-<이름>` 으로 이름만 바꿔 보존 |
| `Retain` | 무관 (`DeleteVolume` 미호출) | `Released` 상태로 남음 | NFS 디렉터리는 그대로 남음 |

따라서 삭제 명령을 돌리기 전에는 `reclaimPolicy` 만 보지 말고 `parameters` 까지 함께 조회해야 합니다.

```bash
# StorageClass 의 reclaimPolicy 와 NFS CSI parameters 를 함께 확인합니다
kubectl get sc nfs-csi -o jsonpath='reclaim={.reclaimPolicy} params={.parameters}{"\n"}'
```

NFS 디렉터리가 실수로 지워지지 않게 하려면 `reclaimPolicy: Retain` 으로 둡니다. `Delete` 를 유지해야 한다면 `onDelete: archive` 를 명시해 영구 삭제를 막습니다.



## 2. PVC spec 불변성

> 이미 생성된 PVC 의 `storageClassName` 이나 접근 모드는 바꿀 수 없으므로, Helm 업그레이드 시 values 누락으로 spec 이 달라지면 API 서버가 변경을 거부합니다.

Helm 업그레이드 중 `PersistentVolumeClaim "<이름>" is invalid: spec: Forbidden` 오류가 나면 배포가 `failed` 로 끝납니다.

Kubernetes API 서버는 PVC 가 생성된 뒤 `spec` 의 대부분 필드를 불변(immutable)으로 잠급니다[^k8s-pv]. `allowVolumeExpansion: true` 가 켜져 있을 때만 `spec.resources.requests.storage` 확장이 예외로 허용됩니다.

### Helmfile 환경에서 자주 생기는 원인

이 오류는 실제 스토리지 스펙을 바꾸려다 생기기보다 배포 도구의 값 누락으로 발생하는 경우가 많습니다.

1. 환경별 values 파일에 `storageClass: nfs-csi` 를 두고 `helmfile` 로 배포했습니다.
2. 나중에 운영자가 `helm upgrade -f values-base.yaml` 을 직접 실행해 환경별 values 가 빠졌습니다.
3. 차트 기본값으로 `storageClassName` 이 비거나 다른 이름으로 렌더되어 기존 PVC spec 과 충돌합니다.
4. `StatefulSet` 의 `volumeClaimTemplates` 역시 생성 후 수정이 막혀 있어 같은 오류로 실패합니다[^k8s-sts].

특히 주의할 점은 부분 적용입니다. Helm 업그레이드 도중 `StatefulSet` 이 먼저 바뀐 뒤 PVC 단계에서 실패할 수 있습니다. 그러면 릴리스 상태는 `failed` 인데 파드는 이미 잘못된 이미지로 재생성됩니다.

업그레이드 전 `helmfile diff` 출력에 PVC 나 `volumeClaimTemplates` 변경이 보이면 즉시 멈춥니다. 적용을 건너뛰고 values 파일 병합 순서부터 확인합니다.



## 3. NFS 공유 스토리지의 권한과 한계

> NFS CSI 는 여러 파드가 동시에 붙는 `ReadWriteMany` 를 손쉽게 제공하지만, 파일 소유권(UID) 충돌과 단일 장애점·성능 편차 한계를 함께 가집니다.

컨테이너가 `non-root`(예: UID `1000`)로 돌 때 NFS 디렉터리 소유권이 맞지 않으면 기동 오류가 납니다. 데이터베이스나 검색 엔진 차트가 `volumePermissions` init 컨테이너로 `chown` 을 수행하는 이유가 여기에 있습니다.

또한 NFS 서버가 배포 서버 한 대에 올라가 있으면 그 서버의 장애가 클러스터 전체의 상태 저장 워크로드를 멈춥니다. Elasticsearch 같은 검색 엔진이나 고성능 DB 는 로컬 SSD 나 복제 스토리지(Ceph, Longhorn)와 구분해 씁니다.



## 4. 관련 실습

> StorageClass 조회와 `helmfile diff` 사전 점검으로 정책과 불변성을 검증합니다.

이 문서는 개념 노트입니다. PVC 장애를 재현한 시험 기록은 [PVC 장애 진단](PVC%20장애%20진단.md)에 있고, 그 시험은 전용 네임스페이스에서만 합니다. 실제 클러스터에서는 `kubectl get sc <이름> -o yaml` 로 `reclaimPolicy` 와 `parameters.onDelete` 를 대조합니다. 업그레이드 전에는 `helmfile diff` 로 PVC spec 변경 여부를 먼저 확인합니다.



## 관련 문서

- [08_cloud/docs/kubernetes 인덱스](../README.md) — 쿠버네티스 공식문서 정독 지도
- [PV·PVC·StorageClass와 동적 프로비저닝](../../../book/kubernetes-in-action/10-01.PV%C2%B7PVC%C2%B7StorageClass%EC%99%80%20%EB%8F%99%EC%A0%81%20%ED%94%84%EB%A1%9C%EB%B9%84%EC%A0%80%EB%8B%9D.md) — 볼륨 바인딩과 동적 프로비저닝 기본 원리
- [StatefulSet 동작](../../../book/kubernetes-in-action/16-02.StatefulSet%20%EB%8F%99%EC%9E%91%20%E2%80%94%20%EB%AF%B8%EC%8B%B1%20%ED%8C%8C%EB%93%9C%C2%B7%EB%85%B8%EB%93%9C%20%EC%9E%A5%EC%95%A0%C2%B7%EC%8A%A4%EC%BC%80%EC%9D%BC%C2%B7retention.md) — `volumeClaimTemplates` 와 `persistentVolumeClaimRetentionPolicy`
- [Helmfile](../../../../07_devops/docs/helm/03-04.Helmfile.md) — `diff` 사전 확인과 `helm upgrade` 직접 실행 주의
- [PVC 장애 진단](PVC%20장애%20진단.md) — Pending·Multi-Attach·용량 가득의 진단과 복구



## 참고 자료

[^k8s-sc]: Kubernetes — Storage Classes. `reclaimPolicy` 의 기본값은 `Delete` 이며 `Retain` 으로 변경할 수 있습니다. <https://kubernetes.io/docs/concepts/storage/storage-classes/> (2026-12-04 조회)
[^k8s-pv]: Kubernetes — Persistent Volumes. 생성된 PVC 는 `allowVolumeExpansion` 에 따른 용량 확장을 제외하면 spec 이 불변입니다. <https://kubernetes.io/docs/concepts/storage/persistent-volumes/> (2026-12-04 조회)
[^nfs-csi]: kubernetes-csi/csi-driver-nfs — Driver Parameters. `onDelete` 파라미터는 `delete`(기본), `retain`, `archive` 세 값을 지원합니다. <https://github.com/kubernetes-csi/csi-driver-nfs/blob/master/docs/driver-parameters.md> (2026-12-04 조회)
[^k8s-sts]: Kubernetes — StatefulSets. `volumeClaimTemplates` 는 StatefulSet 생성 이후 수정할 수 없습니다. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/> (2026-12-04 조회)
