---
title: 02_os/docs/virtualization — 가상화와 경계 기술
tags: [moc, os, virtualization, hypervisor, kvm, qemu, microvm, sandbox, libvirt]
status: draft
related:
  - ../../os-keywords.md
  - ../../README.md
  - ../kernel/README.md
  - ../../../07_devops/docs/artifact/README.md
  - ../../../08_cloud/README.md
updated: 2026-12-24
---

# docs/virtualization
---

> 하드웨어 가상화·하이퍼바이저·KVM/QEMU·경량 VM·컨테이너 샌드박싱·비교 관측과 가상화 관리·클라우드 가상화 원리를 번호 묶음으로 정리합니다. 공식 문서·1차 명세·아키텍처 도식을 중심으로 정리하며, 로컬 리눅스 VM에서 재현 가능한 항목은 실측을 함께 둡니다.

## 번호별 주제

> 장 번호별로 다루는 주제와 1차 공식 문서 축입니다.

- `00` 가상화 개요와 분류 — 1편 작성 완료
  - 가상화·하이퍼바이저(VMM) 정의, 서버 통합 배경
  - Bare-metal(Type 1) vs Hosted(Type 2) vs KVM 계층 배치와 드라이버·호환성·성능 트레이드오프
  - 가상화 유형 분류(하드웨어·OS 수준·NFV·VDI 경계)와 시리즈 읽기 순서
  - 1차 축: Red Hat Virtualization·Hypervisor·KVM, KVM Project, Xen Project, Microsoft Learn Hyper-V, Broadcom Compatibility Guide(HCL)
- `01` 하드웨어 가상화 원리 (CPU·메모리) — 2편 작성 완료
  - CPU 보호 링·Trap-and-Emulate·VT-x/AMD-V(VMX Root·Non-Root, VMCS, VM Entry/Exit)
  - 메모리 가상화(GVA·GPA·HPA 2단계 변환, Shadow Page Table 과 EPT/NPT, VPID)
  - 1차 축: Intel SDM Vol.3C, AMD APM Vol.2, Linux Kernel MM Docs
- `02` KVM·QEMU 와 I/O 가상화 — 2편 작성 완료
  - `/dev/kvm` ioctl 과 유저공간 VMM 역할 분리, vCPU 스레드·디바이스 모델
  - I/O 가상화(에뮬레이션·반가상화 `virtio`·하드웨어 패스스루 VFIO·SR-IOV)
  - 1차 축: Linux Kernel Docs(`virt/kvm/api.rst`, `driver-api/vfio.rst`), QEMU Docs, OASIS VIRTIO v1.2 Spec
- `03` 경계 기술 — 경량 VM·샌드박스·크로스 OS — 3편 작성 완료
  - Firecracker·Cloud Hypervisor microVM 과 미니멀 VMM 구조, `jailer`·`seccomp`·스냅샷 복원
  - Kata Containers·gVisor 컨테이너 샌드박싱, `RuntimeClass`·격리 경계
  - macOS `Hypervisor.framework`(저수준 VT-x 접근)와 `Virtualization.framework`(고수준 VM 구성)의 두 층 구분, Docker Desktop·OrbStack·Lima 구조, Windows WSL2 경량 리눅스 VM 구동 구조
  - 연계 문서: [Kubernetes in Action 02-01 §macOS·Windows 구동 원리](../../../08_cloud/book/kubernetes-in-action/02-01.컨테이너와%20가상머신.md#macoswindows-구동-원리), [container-security 05-01](../../../08_cloud/book/container-security/05-01.가상머신%20—%20왜%20VM%20격리가%20더%20강하다고%20하는가.md)·[08-01](../../../08_cloud/book/container-security/08-01.컨테이너%20격리%20강화%20—%20샌드박싱의%20세%20갈래.md)
  - 1차 축: Firecracker·Cloud Hypervisor Docs, Kata·gVisor Architecture Docs, Apple Developer `Hypervisor`·`Virtualization`, Microsoft Learn WSL2
- `04` 가상화·컨테이너 비교와 관측
  - 컨테이너 = OS 수준 가상화(호스트 커널 공유·격리된 user-space) 정의와 격리 경계·공격 표면·CPU/메모리/I/O 오버헤드 비교
  - 컨테이너 시대 VM 필요성 3축(강한 격리·보안, 이종 OS·특정 커널, 레거시 앱 지원)과 위협 모델별 선택 기준
  - `steal time`·`perf kvm stat`·호스트와 게스트 시야 차이
  - 컨테이너 내부 원리(`namespace`·`cgroup`·`pivot_root`)는 [02_os/docs/kernel/](../kernel/README.md)과 [07_devops/docs/artifact/container/04-01](../../../07_devops/docs/artifact/container/04-01.rootfs·namespace·pivot_root%20로%20컨테이너%20조립.md)·[04-02](../../../07_devops/docs/artifact/container/04-02.cgroup%20v2%20로%20자원%20직접%20제한.md)·[04-03](../../../07_devops/docs/artifact/container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md)·[04-04](../../../07_devops/docs/artifact/container/04-04.Go%20%EB%AF%B8%EB%8B%88%20%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%B0%B8%EA%B3%A0%20%EA%B5%AC%ED%98%84%20%EC%9D%BD%EA%B8%B0.md)가 정본이므로 여기서는 비교·관측만 다루고 링크로 이어받습니다.
  - 1차 축: `perf-kvm(1)`, Linux Kernel Docs(`virt/kvm/`)
- `05` 가상화 관리 계층과 클라우드 가상화 원리 — 1편 작성 완료 (`05-03`)
  - 베어메탈 하이퍼바이저와 관리 계층 — ESXi(VMkernel·VMX·멀티 VM/파드 실행 계층, 자체 드라이버 모델·HCL 호환성 제약 vs KVM 커널 드라이버 생태계)·Xen·`libvirt` 아키텍처
  - 가상 네트워크 — TAP/veth·Linux Bridge·OVS·vSwitch 패킷 경로(IaaS 가상 스위치와 NFV(미들박스 가상화) 층위 구분)
  - 가상 스토리지와 라이브 마이그레이션 — 가상 디스크(`qcow2`·VMDK·raw)·스냅샷(미작성), [05-03 라이브 마이그레이션과 쿠버네티스 노드](./05-03.%EB%9D%BC%EC%9D%B4%EB%B8%8C%20%EB%A7%88%EC%9D%B4%EA%B7%B8%EB%A0%88%EC%9D%B4%EC%85%98%EA%B3%BC%20%EC%BF%A0%EB%B2%84%EB%84%A4%ED%8B%B0%EC%8A%A4%20%EB%85%B8%EB%93%9C.md)(Pre-copy·Post-copy·쿠버네티스 노드·etcd 영향과 `drain` 비교, 작성 완료)
  - 클라우드 VM 오케스트레이션 원리 — OpenStack(Nova·Neutron·Cinder)과 KubeVirt가 제어 평면에서 `libvirt`/KVM·가상 NIC·볼륨을 제어해 VM(및 파드 안 VM)을 띄우는 종단 흐름을 다룹니다. 제품 설정·운영은 `08_cloud/docs/` 몫이며 하부 가상 자원 제어 원리에 집중합니다.
  - 1차 축: QEMU Migration Docs, libvirt Architecture/Driver, OpenStack Nova/Neutron, KubeVirt Architecture, VMware ESXi/vSphere, Xen Project Docs



## 상위·이웃·활용처

> 이 폴더와 이어지는 로드맵, 상위 색인, 이웃 정본입니다.

- 통합 경로: [OS 학습 로드맵](../../os-keywords.md) — OS·커널·가상화의 읽기 순서
- 상위: [02_os/ MOC](../../README.md)
- 이웃(컨테이너 커널 원리): [02_os/docs/kernel/](../kernel/README.md) — `cgroup`·마운트·OverlayFS·`SELinux`·`namespace` 커널 메커니즘 정본
- 이웃(OCI 명세·직접 조립 실습): [07_devops/docs/artifact/](../../../07_devops/docs/artifact/README.md) — OCI `runtime-spec`·`rootfs`·`namespace`·`cgroup` 직접 조립 실습
- 이웃(클러스터·IaaS 오케스트레이션): [08_cloud/ MOC](../../../08_cloud/README.md) — Kubernetes·Service Mesh·OpenStack 제품 설정과 클러스터 운영 경계
- 이웃(컨테이너 보안·샌드박싱): [container-security](../../../08_cloud/book/container-security/README.md) — VM 격리·컨테이너 샌드박싱 세 갈래
- 이웃(컨테이너·VM 대비): [Kubernetes in Action 02-01](../../../08_cloud/book/kubernetes-in-action/02-01.컨테이너와%20가상머신.md) — 컨테이너와 가상머신 차이 및 macOS·Windows 구동 원리
- 활용처(Go 미니 컨테이너 런타임 실습): runners-lab `os/` 도메인(예정, `~/study/runners-lab/os/minirun`)으로 이어집니다.
