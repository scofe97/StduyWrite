# 가상화→컨테이너→직접 만든 런타임

> [상위 방향](../../../goal.md)(변하지 않는 근본)을 가상화·컨테이너에 적용한 트랙이다.

## 일정

- **계획 기간**: 2026-12-15 ~ 2027-02-22 (70d)
- **실제 진행**: 2026-12-15 ~ 2026-12-22 (G1 완료 뒤 보류)
- **보류 결정**: 2026-12-22 트랙 우선순위 재편에 따라 `03-03` Phase 2 완료로 G1 까지만 회수한다. G2~G4 는 후속 재개 시 진행한다.
- **보관 위치**: 2026-12-22 `write/_growth/tracks/archive/os-virtualization/` 으로 이동했다. 재개 후 완료 시 `completed/os-virtualization/` 으로 옮긴다.



## 최종 목표

- 「컨테이너가 무엇인가」를 CPU 가상화 지원(VT-x)부터 Go 코드 한 줄까지 끊김 없이 설명한다.
- 장애 증상을 보면 어느 계층(하이퍼바이저·VM·namespace·cgroup·rootfs)을 볼지 짚는다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 2026-12-28 | 2026-12-22 | 맥·윈도우에서 리눅스 컨테이너가 도는 원리를 3분 안에 말로 설명한다. |
| **G2** | 2027-01-11 | - | 도커 없이 셸 명령만으로 격리된 셸을 띄운다. |
| **G3** | 2027-01-25 | - | Go 미니 컨테이너 런타임(`runners-lab/os/minirun`)을 직접 짜서 돌린다. |
| **G4** | 2027-02-22 | - | 손으로 만든 멀티 아키텍처 OCI 이미지를 맥 VM 실행기(`runners-lab/os/minivm`)·gvx·gVisor 에서 돌려 비교한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 Phase 4 에서 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · VM 근본 (G1)**
  - [virtualization/00-01](../../../../02_os/docs/virtualization/00-01.가상화%20개요·하이퍼바이저%20유형·분류%20지도.md) — 가상화 개요·하이퍼바이저 유형·분류 지도
  - [virtualization/01-01](../../../../02_os/docs/virtualization/01-01.권한%20링·VT-x·AMD-V.md) — 권한 링·Trap-and-Emulate·VT-x·AMD-V
  - [virtualization/01-02](../../../../02_os/docs/virtualization/01-02.메모리%20가상화·EPT·NPT.md) — 메모리 가상화·EPT·NPT 2단계 주소 변환
  - [virtualization/02-01](../../../../02_os/docs/virtualization/02-01.KVM·QEMU%20구조와%20vCPU%20실행%20루프.md) — KVM·QEMU 구조와 vCPU 실행 루프
  - [virtualization/02-02](../../../../02_os/docs/virtualization/02-02.IO%20가상화·virtio·VFIO·SR-IOV.md) — I/O 가상화·virtio·VFIO·SR-IOV
  - [container-security/05-01](../../../../08_cloud/book/container-security/05-01.가상머신%20—%20왜%20VM%20격리가%20더%20강하다고%20하는가.md) — VM 격리가 더 강하다고 하는 이유
- **2단계 · 경계·타 OS (G1)**
  - [virtualization/03-01](../../../../02_os/docs/virtualization/03-01.Firecracker·Cloud%20Hypervisor와%20microVM.md) — Firecracker·Cloud Hypervisor와 microVM
  - [virtualization/03-02](../../../../02_os/docs/virtualization/03-02.Kata%20Containers·gVisor와%20컨테이너%20샌드박싱.md) — Kata Containers·gVisor와 컨테이너 샌드박싱
  - [virtualization/03-03](../../../../02_os/docs/virtualization/03-03.macOS%20HVF·VF와%20Windows%20WSL2%20컨테이너%20구동%20구조.md) — macOS HVF·VF와 Windows WSL2 컨테이너 구동 구조
  - [container-security/08-01](../../../../08_cloud/book/container-security/08-01.컨테이너%20격리%20강화%20—%20샌드박싱의%20세%20갈래.md) — 컨테이너 격리 강화·샌드박싱의 세 갈래
- **3단계 · 컨테이너 커널 재료 (G2)**
  - [kernel/04-01](../../../../02_os/docs/kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md) — namespace 8종·`nsproxy`·`clone`·`unshare`·`setns`·7종 경계
  - [kernel/04-02](../../../../02_os/docs/kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md) — user namespace·UID/GID 매핑·capability 스코핑·rootless
  - [kernel/01-01](../../../../02_os/docs/kernel/01-01.cgroup%20v2.md) — cgroup v2 구조와 자원 제어
  - [kernel/01-02](../../../../02_os/docs/kernel/01-02.cgroup%20v2%20위임·rootless%20자원%20제한.md) — cgroup v2 위임과 rootless 자원 제한
  - [kernel/02-01](../../../../02_os/docs/kernel/02-01.mount%20propagation.md) — mount propagation 전파 규칙
  - [kernel/02-03](../../../../02_os/docs/kernel/02-03.OverlayFS%20%EA%B5%AC%EC%A1%B0%C2%B7VFS%20%EC%8A%A4%ED%83%9C%ED%82%B9%C2%B7%EC%BB%A4%EB%84%90%20%EC%A0%9C%EC%95%BD.md) — OverlayFS 구조·VFS 스태킹·커널 제약
  - [kernel/02-02](../../../../02_os/docs/kernel/02-02.OverlayFS·idmapped%20mount%20—%20Netflix%20사례.md) — OverlayFS·idmapped mount (Netflix 사례)
  - [artifact/container/03-02](../../../../07_devops/docs/artifact/container/03-02.layer%20변경분·whiteout.md) — 이미지 layer 변경분과 whiteout
  - [artifact/container/01-02](../../../../07_devops/docs/artifact/container/01-02.rootless%20빌드의%20조건.md) — rootless 빌드의 조건
  - [container-security/02-01](../../../../08_cloud/book/container-security/02-01.Linux%20시스템%20콜·권한·capability%20—%20컨테이너%20보안의%20바닥.md) — 시스템 콜·권한·capability 기초
  - [container-security/03-01](../../../../08_cloud/book/container-security/03-01.Control%20Group%20—%20자원을%20제한해%20굶기기를%20막다.md) — cgroup 으로 자원 굶기기 막기
  - [container-security/04-01](../../../../08_cloud/book/container-security/04-01.namespace와%20루트%20디렉토리%20—%20격리를%20만드는%20두%20장치.md) — namespace 와 루트 디렉터리 격리
  - [container-security/04-02](../../../../08_cloud/book/container-security/04-02.나머지%20namespace와%20호스트에서%20본%20컨테이너.md) — 나머지 namespace 와 호스트 시야
- **4단계 · 명령으로 조립 (G2)**
  - [artifact/container/04-01](../../../../07_devops/docs/artifact/container/04-01.rootfs·namespace·pivot_root%20로%20컨테이너%20조립.md) — `rootfs`·`namespace`·`pivot_root` 로 컨테이너 조립
  - [artifact/container/04-02](../../../../07_devops/docs/artifact/container/04-02.cgroup%20v2%20로%20자원%20직접%20제한.md) — cgroup v2 로 자원 직접 제한
  - [artifact/container/04-03](../../../../07_devops/docs/artifact/container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md) — `veth`·`cgroup`·`OverlayFS` 로 컨테이너 두 대 통합 조립
  - [artifact/container/03-04](../../../../07_devops/docs/artifact/container/03-04.번들·컨테이너%20생애%20주기.md) — 번들·컨테이너 생애 주기 (`containerd-shim` 절 보강 예정)
- **5단계 · Go 미니 런타임 (G3)**
  - [artifact/container/04-04](../../../../07_devops/docs/artifact/container/04-04.Go%20%EB%AF%B8%EB%8B%88%20%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%B0%B8%EA%B3%A0%20%EA%B5%AC%ED%98%84%20%EC%9D%BD%EA%B8%B0.md) — Liz Rice `/proc/self/exe` re-exec 참고 구현 분석 (`04-01 §7` 분리 정본)
  - `07_devops/docs/artifact/container/04-06` (작성 예정) — Go 미니 런타임 원리 해설 (`04-05` 권한 축소 뒤 이어짐)
  - `runners-lab/os/minirun` (구현 예정) — Go 미니 컨테이너 런타임 코드·테스트
- **6단계 · 종합 비교·관측 (G3~G4)**
  - `02_os/docs/virtualization/04-xx` (작성 예정) — 격리 경계·공격 표면·`steal time` 비교·관측
  - [container-security/09-01](../../../../08_cloud/book/container-security/09-01.컨테이너%20격리%20깨뜨리기%20—%20설정%20하나로%20무너지는%20경계.md) — 설정 하나로 무너지는 컨테이너 격리 사례
- **G4 · OCI 이미지·미니 VM·비교 (G4)**
  - 멀티 아키텍처 OCI 이미지 수작업 — [artifact/container/03-01](../../../../07_devops/docs/artifact/container/03-01.이미지%20구조·digest.md) 구조·digest 참고
  - `runners-lab/os/minivm` (구현 예정) — macOS `Virtualization.framework` 기반 Go VM 실행기
  - `runc`·`runsc`·`gvx` 비교 실행 — 같은 OCI 번들의 시스템 콜 경로 대조

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1단계 보조 | [ostep/04-01](../../../../02_os/book/ostep_operating-systems-three-easy-pieces/04-01.CPU%20를%20직접%20쓰게%20하면서%20통제권을%20지키는%20법%20—%20제한된%20직접%20실행·trap·타이머%20인터럽트.md) · [systems-performance/11-02](../../../../02_os/book/systems-performance/11-02.클라우드%20컴퓨팅%20—%20하드웨어%20가상화.md) | 제한된 직접 실행·trap 기초나 하드웨어 가상화 성능 비용을 보강할 때 |
| 2단계 보조 | [kubernetes-in-action/02-01](../../../../08_cloud/book/kubernetes-in-action/02-01.컨테이너와%20가상머신.md#macoswindows-구동-원리) · [systems-performance/11-04](../../../../02_os/book/systems-performance/11-04.클라우드%20컴퓨팅%20—%20경량%20가상화·기타·비교.md) · [cks-study-guide/05-02](../../../../08_cloud/book/cks-study-guide/05-02.데이터와%20실행%20경계%20지키기%20—%20etcd%20암호화·런타임%20샌드박스·mTLS.md#2-런타임-샌드박스로-커널-나누기) | macOS·Windows 구동 요약, 경량 가상화 비교, 런타임 샌드박스를 다시 볼 때 |
| 2단계 OCI·CRI | [production-kubernetes/03-01](../../../../08_cloud/book/production-kubernetes/03-01.OCI·CRI%20명세와%20런타임%20선택.md) · [kubernetes/architecture/02-01](../../../../08_cloud/docs/kubernetes/architecture/02-01.컨테이너%20런타임%20인터페이스·crictl.md) | OCI·CRI 명세, `shim` 호출 순서, `crictl` 경계를 깊게 볼 때 |
| 3단계 네트워크 | [networking-and-kubernetes/02-01](../../../../08_cloud/book/networking-and-kubernetes/02-01.커널이%20패킷을%20주고받는%20자리%20—%20소켓·인터페이스·veth·브리지.md) | 소켓·`veth`·브리지 패킷 경로가 헷갈릴 때 |
| 4단계 심화 실습 | [networking-and-kubernetes/02-05](../../../../08_cloud/book/networking-and-kubernetes/02-05.커널%20네트워킹%20실습%20—%20veth·브리지·포워딩을%20손으로%20짓기.md) | `veth`·브리지·포워딩을 손으로 조립해 보고 싶을 때 |
| 6단계 관측·복습 | [systems-performance/11-03](../../../../02_os/book/systems-performance/11-03.클라우드%20컴퓨팅%20—%20OS%20가상화.md) · [cmd/resource/iostat](../../../../02_os/docs/cmd/resource/iostat.md) · [troubleshooting/힙은 평평한데 죽는 컨테이너](../../../../troubleshooting/01_language/2026-09-14_힙은%20평평한데%20몇%20시간마다%20죽는%20컨테이너.md) | OS 가상화 성능 특성, I/O 지연 확인, 컨테이너 메모리 장애 사례를 대조할 때 |
| 선행 기초 | [tlpi/06-02](../../../../02_os/book/tlpi_the-linux-programming-interface/06-02.프로세스%20메모리는%20세그먼트와%20페이지로%20나뉜다.md) · [lkp/07-01](../../../../02_os/book/linux-kernel-programming/07-01.메모리%20관리%20%281%29%20—%20VM%20split과%20주소%20변환.md) · [lml/02-01](../../../../02_os/book/learning-modern-linux/02-01.%EC%BB%A4%EB%84%90%EC%9D%80%20%EC%A0%84%EB%B6%80%EB%A5%BC%20%ED%95%98%EC%A7%80%EB%A7%8C%20%EC%9A%B4%EC%98%81%EC%B2%B4%EC%A0%9C%EB%8A%94%20%EC%95%84%EB%8B%88%EB%8B%A4.md) | 프로세스 메모리·페이지 테이블·MMU·커널 역할이 흔들릴 때 |
| 미검증 요약(`_digest`) | [2026-11-14_gvx](../../../../_digest/os/2026-11-14_gvx.md) · [2026-11-16_리눅스 네임스페이스](../../../../_digest/os/2026-11-16_리눅스_네임스페이스_컨테이너_격리의_바닥.md) · [2026-11-14_플레이북3 Pod 격리](../../../../_digest/k8s/2026-11-14_플레이북3_리눅스_네임스페이스와_쿠버네티스_Pod_격리.md) | 1차 검증 전 큰 그림만 빠르게 훑을 때(근거로 인용하지 않는다) |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Intel SDM Vol.3C · Red Hat Hypervisor/KVM · OASIS VIRTIO v1.2
  - Linux Kernel Docs(`virt/kvm/api.rst` · `driver-api/vfio.rst` · `cgroup v2`)
  - Firecracker·Kata·gVisor Docs · Apple `Hypervisor`·`Virtualization` · Microsoft WSL2
- **5단계·G4 1차 검증 대상**
  - `man 2 setns` · `man 2 unshare` · Go `syscall/exec_linux.go`
  - `gfire-sigs/gvx`(`hvf` 코드) · `runc` · `runsc`
- **제외 범위**: Windows 경량 VM 직접 구현(WHP) · gVisor Sentry 자체 이식 · 데스크톱 가상화(VDI) 제품 설계



## 공부 방식

읽고 끝내지 않는다. 「읽을 땐 이해했는데 장애 때 떠오르지 않는」 문제를 막기 위해 아래 네 가지를 반복한다.

- 예측 먼저
- 증상 역색인
- 깨뜨리기 실험
- 사흘 뒤 drill



## 진행 상태 정본

- [STATE.md](STATE.md) (`write/_growth/tracks/archive/os-virtualization/STATE.md`)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/os-virtualization/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
