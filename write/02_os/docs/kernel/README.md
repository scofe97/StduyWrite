---
title: 02_os/docs/kernel — 커널과 컨테이너
tags: [moc, linux, kernel, syscall, namespace, cgroup, proc, runtime]
status: final
related:
  - ../../os-keywords.md
  - ../../README.md
  - ../virtualization/README.md
  - ../../../08_cloud/book/networking-and-kubernetes/README.md
  - ../../../08_cloud/docs/kubernetes/README.md
updated: 2026-12-21
---

# 02_os/docs/kernel
---

> 리눅스 커널이 컨테이너와 운영 환경에서 맡는 메커니즘을 번호 묶음으로 정리합니다. 네트워크 데이터패스는 `08_cloud/book/networking-and-kubernetes/` 정독본이 맡고, 이 폴더는 그 외 커널 일반 메커니즘을 다룹니다.

## 번호별 주제

> 이미 파일이 있는 묶음만 장 번호를 붙이고, 아직 쓰지 않은 주제는 번호 없는 후보 묶음으로 둡니다.

- `01` 자원 제어 (`cgroup`)
  - [01-01.cgroup v2](./01-01.cgroup%20v2.md) — 단일 트리·컨트롤러·PSI·QoS 매핑과 throttling·OOM 분석
  - [01-02.cgroup v2 위임·rootless 자원 제한](./01-02.cgroup%20v2%20%EC%9C%84%EC%9E%84%C2%B7rootless%20%EC%9E%90%EC%9B%90%20%EC%A0%9C%ED%95%9C.md) — systemd `Delegate=` 위임과 rootless 한도
  - 확장 후보: `cgroup 경로와 컨테이너·Pod 신원 연결`, `blk-cgroup · io.max` (`cgroup namespace` 는 `04-01` 에 포함)
- `02` 마운트·VFS·컨테이너 스토리지
  - [02-01.mount propagation](./02-01.mount%20propagation.md) — 마운트 네임스페이스 전파 4종과 CSI·HostPath 사고
  - [02-02.OverlayFS·idmapped mount — Netflix 사례](./02-02.OverlayFS%C2%B7idmapped%20mount%20%E2%80%94%20Netflix%20%EC%82%AC%EB%A1%80.md) — idmapped mount 폭증과 전역 마운트 락 병목
  - [02-03.OverlayFS 구조·VFS 스태킹·커널 제약](./02-03.OverlayFS%20%EA%B5%AC%EC%A1%B0%C2%B7VFS%20%EC%8A%A4%ED%83%9C%ED%82%B9%C2%B7%EC%BB%A4%EB%84%90%20%EC%A0%9C%EC%95%BD.md) — VFS 스태킹·copy-up·metacopy·whiteout·userxattr
  - 확장 후보: `containerd 스냅샷터(erofs·devmapper·blockfile·페이지 캐시 중복)`
- `03` 커널 보안·접근 통제 (`LSM·MAC`)
  - [03-01.SELinux](./03-01.SELinux.md) — 타입 강제·MCS 컨테이너 격리·모드·AVC 거절 해결 순서
  - 확장 후보: `capabilities·seccomp-bpf`, `AppArmor`, `Landlock`, `mlock·swap·core dump 비밀 유출`
  - 확장 후보: `경로 순회·심볼릭 링크 탈출(openat2)·파일 접근 제한과 프로세스 격리의 갈림`
- `04` 프로세스 격리 (`namespace`)
  - [04-01.namespace 8종·구조·시스템 콜](./04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md) — `nsproxy`·`cred->user_ns`, 8종 연표, `clone`/`unshare`/`setns`, 개별 7종 경계와 실측
  - [04-02.user namespace·UID 매핑·rootless](./04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md) — `uid_map`·`/etc/subuid`·중첩 소유권, `ns_capable` 스코핑, `docker run` 대 `unshare` 실측과 K8s User NS
- `05` 커널 관측 인터페이스 (`/proc`·PSI)
  - [05-01.Linux PSI와 procfs 커널 관측 인터페이스](./05-01.Linux%20PSI%EC%99%80%20procfs%20%EC%BB%A4%EB%84%90%20%EA%B4%80%EC%B8%A1%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4.md) — PSI `some`·`full`과 `/proc`·소켓 역추적
  - 확장 후보: `kdump`·`core_pattern`, BPF map·`kernel.bpf_stats_enabled`·`/proc/PID/maps`
- 후보 — 실행 모델·메모리·I/O 심화
  - 메모리: `mmap`·공유 메모리·CoW·zero-fill, `hugetlbfs`·THP, TLB shootdown·page table
  - 실행·I/O: I/O 스케줄러(`mq-deadline`·BFQ·kyber), `io_uring`·VFS 구현·LSM 훅, `prctl`·`vfork`/`clone3`·IRQ affinity·`futex`



## 상위·이웃·활용처

> 이 폴더와 이어지는 로드맵, 상위 색인, 이웃 정본입니다.

- 통합 경로: [OS 학습 로드맵](../../os-keywords.md) — 프로세스·자원·격리·보안·관측의 읽기 순서
- 상위: [02_os/ MOC](../../README.md)
- 이웃: [02_os/docs/virtualization/](../virtualization/README.md) — VM·하드웨어 가상화·KVM/QEMU·microVM·샌드박스·가상화 관리 계층(ESXi·libvirt·OpenStack/KubeVirt)
- 이웃: [N&K 질문별 정본](../../../08_cloud/book/networking-and-kubernetes/README.md#%EC%A7%88%EB%AC%B8%EB%B3%84-%EC%A0%95%EB%B3%B8) — netns·veth·bridge·netfilter·conntrack·TC·eBPF 깊이
- 활용처: [08_cloud/docs/kubernetes/](../../../08_cloud/docs/kubernetes/README.md) — Pod·자원 관리·보안 운영
