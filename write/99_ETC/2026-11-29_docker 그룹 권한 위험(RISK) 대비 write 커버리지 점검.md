---
title: docker 그룹 권한 위험(RISK) 대비 write 커버리지 점검
tags: [reference, container, docker, rootless, podman, security, gap-analysis]
status: draft
related:
  - ../07_devops/README.md
  - ../08_cloud/README.md
  - ../02_os/README.md
updated: 2026-11-29
---

# docker 그룹 권한 위험(RISK) 대비 write 커버리지 점검
---
> 「docker 그룹에 이름을 올리면 안 되는 진짜 이유」 영상 분석 글에서 뽑은 36개 항목을 `write/` 와 대조했습니다. 처음 판정은 다룸 14·일부 13·없음 9 였고, 다섯 창이 보강한 뒤 다시 세니 31건은 정식 노트에서 다루고, 2건은 일부만 다루며, 3건은 빠져 있습니다.



## 1. 점검 기준과 방법

> 대조 대상은 2026-11-29 기준 `write/` 전체이며, 주제어마다 깊이 제한 없이 `grep` 한 뒤 가장 가까운 문서를 열어 줄 번호를 확인했습니다. `_company/` 는 읽기만 했고 판정 근거로 쓰지 않았습니다.

입력은 다른 AI 가 영상 대본을 요약한 글이라서 연도·기간·수치는 그대로 믿지 않았습니다. 판정은 write 에 무엇이 있는지만 가리고, 입력 속 사실이 맞는지는 5.2절에서 따로 나눴습니다.

- 다룸: 정식 학습 노트나 참조 시트에서 원리·절차·실습을 줄 번호와 함께 찾았습니다.
- 일부: 연관 개념은 있으나 실습·구성요소·운영 절차 가운데 하나 이상이 빠졌습니다.
- 없음: 해당 개념이 없거나 다른 맥락의 우연한 일치뿐입니다.

표의 「키워드·README」 열은 `os-keywords.md`·`devops-keywords.md`·`k8s-keywords.md` 와 폴더 README 에 그 개념의 행이나 링크가 있는지 적었습니다.



## 2. 커버리지 요약과 공백 목록

> 보강 뒤 다시 센 결과는 36건 가운데 다룸 31·일부 2·없음 3 입니다. 남은 없음은 Arch 사건, 신뢰 경계·횡적 이동 서술, 『Podman in Action』 정독 노트입니다.

`docker` 그룹 위험·회수·감사, cgroup 위임, rootless Docker 설치, Podman 소켓과 CI 사전 검사까지 본문이 생겼습니다. 일부로 남은 것은 변경 경보 자동화와 Packer 골든 이미지입니다.

| 소절 | 항목 | 다룸 | 일부 | 없음 |
|---|---:|---:|---:|---:|
| 3.1 소켓과 dockerd 권한 모델 | 8 | 6 | 0 | 2 |
| 3.2 rootless Docker와 사용자 매핑 | 7 | 7 | 0 | 0 |
| 3.3 Podman과 cgroup v2 위임 | 4 | 4 | 0 | 0 |
| 3.4 CI/CD와 운영 통제 | 9 | 7 | 2 | 0 |
| 3.5 실습 과제와 학습 자료 | 8 | 7 | 0 | 1 |
| 합계 | 36 | 31 | 2 | 3 |

처음 점검의 집계는 3.1 다룸 3·일부 1·없음 4, 3.2 다룸 4·일부 3, 3.3 다룸 1·일부 2·없음 1, 3.4 다룸 4·일부 4·없음 1, 3.5 다룸 2·일부 3·없음 3 으로 합계 14·13·9 였습니다.

### 남은 없음·일부 항목

- Arch Linux 도커 패키지 사건과 secure by default(없음): 입력 자료의 주장이고 1차 자료를 확인하지 못해 보강하지 않았습니다. 근거 확인 과정은 5.2절에 있습니다
- 신뢰 경계 붕괴와 횡적 이동(없음): 공유 서버·Jenkins 에이전트로 복사된 설정이 권한 경계를 넘는 서술은 어느 보강 창도 쓰지 않았습니다
- 서적 『Podman in Action』(없음): 정독 노트가 없고 같은 주제는 podman 시트가 맡음
- `docker` 그룹 변경 경보(일부): 허용 목록 비교는 실측했으나 cron·웹훅 경보는 외부 전송이라 실행하지 않고 명령 꼴만 적음
- 사내 골든 이미지(Packer)·Ansible(일부): 도구 소개만 있고 비특권 실행을 기본값으로 박는 맥락은 이번 보강 범위 밖

### 키워드·README 행

> 보강 창이 쓴 본문으로 가는 길잡이를 이번에 더했습니다. 아래 둘은 아직 행이 없습니다.

- 새로 더한 행: [os-keywords](../02_os/os-keywords.md) 에 cgroup 위임(75행)과 `docker` 그룹·소켓 권한(82행), [devops-keywords](../07_devops/devops-keywords.md) 에 `docker` 그룹·rootless Docker·Podman 데몬리스(174–176행)
- 링크만 보탠 행: os-keywords 의 user namespace·rootless(83행)에 rootless 빌드의 조건, devops-keywords 의 runner 종류(54행)에 일회용 러너 절
- README: [cmd README](../08_cloud/docs/cmd/README.md) 50행에 새 시트를 더했고, [kernel README](../02_os/docs/kernel/README.md) 와 [artifact README](../07_devops/docs/artifact/README.md) 에는 01-04 행이 이미 있습니다
- 아직 행이 없음: 사용자 매핑 실측, 특권 포트 제한, Pod Security Standards 로 DooD·DinD 차단. 첫 점검이 짚었지만 이번 요청 범위 밖이라 더하지 않았습니다



## 3. 항목별 대조표

> 입력 글의 네 영역(구조·권한, rootless, Podman·cgroup, CI/CD)과 실습·자료를 다섯 소절로 나눴습니다. 근거 경로는 저장소 상대 링크이고 `:줄` 은 확인한 줄입니다.

### 3.1 소켓과 dockerd 권한 모델

다룸 6건, 일부 0건, 없음 2건입니다.

| 항목 | 판정 | 근거 | 키워드·README | 빠진 것·비고 |
|---|:---:|---|---|---|
| Docker CLI 는 전달자이고 root `dockerd` 가 실행 | 다룸 | [01-04](../07_devops/docs/artifact/container/01-04.%EB%8D%B0%EB%AA%AC%20%EC%97%86%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EB%93%B1%EC%9E%A5%20%EB%B0%B0%EA%B2%BD.md):95, [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):33·40, [01-01](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md):297 | README 행 있음([artifact README](../07_devops/docs/artifact/README.md):17) | — |
| `/var/run/docker.sock` 의 소유자 `root`·그룹 `docker`·`rw` 권한 | 다룸 | [npg 07-01](../02_os/book/npg_network-programming-with-go/07-01.Unix%20%EB%8F%84%EB%A9%94%EC%9D%B8%20%EC%86%8C%EC%BC%93%EC%9D%80%20%ED%8C%8C%EC%9D%BC%20%EA%B2%BD%EB%A1%9C%EB%A1%9C%20%EB%AC%B6%EC%9D%B4%EA%B3%A0%20%EC%84%B8%20%EA%B0%80%EC%A7%80%20%ED%83%80%EC%9E%85%EC%9D%B4%20%EA%B2%BD%EA%B3%84%EB%A5%BC%20%EB%8B%A4%EB%A5%B4%EA%B2%8C%20%EB%8B%A4%EB%A3%AC%EB%8B%A4.md):202–206, [npg 07-02](../02_os/book/npg_network-programming-with-go/07-02.%ED%94%BC%EC%96%B4%20%EC%9E%90%EA%B2%A9%20%EC%A6%9D%EB%AA%85%EC%9C%BC%EB%A1%9C%20%EC%A0%91%EC%86%8D%ED%95%9C%20%ED%94%84%EB%A1%9C%EC%84%B8%EC%8A%A4%EB%A5%BC%20%EC%9D%B8%EC%A6%9D%ED%95%98%EB%8A%94%20%EC%84%9C%EB%B9%84%EC%8A%A4.md):478 | 행 없음 | 컨테이너 보안 맥락이 아니라 Unix 도메인 소켓 장의 예시로만 있음 |
| 소켓 접근과 `docker` 그룹은 호스트 root 와 동급 | 다룸 | [01-01](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md):90–96·297, [container-security 09-01](../08_cloud/book/container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md):128·224 | 행 없음 | — |
| 호스트 `/` 를 마운트해 호스트 파일 장악(`-v /:/host`) | 다룸 | [09-01](../08_cloud/book/container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md):128, [kubernetes-in-action 09-02](../08_cloud/book/kubernetes-in-action/09-02.image%C2%B7hostPath%20%EB%B3%BC%EB%A5%A8.md):119·230, [docker 그룹 시트](../08_cloud/docs/cmd/container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md):128–177 | 행 있음([os-keywords](../02_os/os-keywords.md):82) | `/etc/shadow` 변조·`authorized_keys` 주입은 실행하지 않고 읽기·쓰기 권한 증명(빈 파일 생성 뒤 삭제)까지 실측 |
| `usermod -aG docker` 가 `NOPASSWD: ALL` 급 위임이라는 위험 등급 | 다룸 | [docker 그룹 시트](../08_cloud/docs/cmd/container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md):25–34·114–127 | 행 있음([os-keywords](../02_os/os-keywords.md):82, [devops-keywords](../07_devops/devops-keywords.md):174) | 시트 개요가 공식 문서의 root-level 경고를 인용. 입력의 `NOPASSWD: ALL` 비교 문구는 쓰지 않음 |
| 그룹 회수 `gpasswd -d` 와 재로그인 검증 | 다룸 | [docker 그룹 시트](../08_cloud/docs/cmd/container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md):178–219 | 행 있음([os-keywords](../02_os/os-keywords.md):82) | 회수 전 세션은 `docker` 가 계속 통하고 새 로그인은 거절됨을 실측 |
| Arch Linux 도커 패키지 사건과 secure by default | 없음 | 미발견(`Arch Linux` 는 [learning-modern-linux 01-01](../02_os/book/learning-modern-linux/01-01.%ED%95%98%EB%93%9C%EC%9B%A8%EC%96%B4%EB%A5%BC%20%EA%B0%80%EB%A6%AC%EA%B3%A0%20%EB%82%98%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%B4%20%EB%B3%B4%EC%9D%BC%EC%A7%80%EB%A5%BC%20%EC%A0%95%ED%95%B4%EC%95%BC%20%ED%95%9C%EB%8B%A4.md):144 의 배포판 추천일 뿐) | 행 없음 | 사례 자체와 기본값 원칙. 입력 속 연도·기간은 5.2절에서 미확인으로 분리 |
| 신뢰 경계 붕괴와 횡적 이동(공유 서버·Jenkins 에이전트로 복사된 설정) | 없음 | 미발견(보강 창이 입력의 횡적 이동 서술을 근거 없이 넣지 않음) | 행 없음 | 컨테이너·호스트 권한 경계 맥락의 설명은 여전히 없음. 시트 332행은 대책만 말함 |

### 3.2 rootless Docker와 사용자 매핑

다룸 7건, 일부 0건, 없음 0건입니다.

| 항목 | 판정 | 근거 | 키워드·README | 빠진 것·비고 |
|---|:---:|---|---|---|
| rootless Docker 설치(`dockerd-rootless-setuptool.sh`·`DOCKER_HOST`) | 다룸 | [09-01](../08_cloud/book/container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md):287·382, [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md):205–303 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):175) | 임시 머신 실측: `DOCKER_HOST` 와 `uid_map` 확인까지 |
| User Namespace 의 `/etc/subuid`·`/etc/subgid` 매핑과 `newuidmap` | 다룸 | [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md):74–78, [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):257–272 | 행 있음([os-keywords](../02_os/os-keywords.md):83) | — |
| `uidmap`·`dbus-user-session` 같은 사전 패키지 | 다룸 | [buildah 시트](../07_devops/docs/cmd/image/buildah.md):121(`uidmap` 설치 한 줄), [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md):211–232 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):175) | `dbus-user-session` 오류는 이미 설치돼 있어 재현하지 못하고 문서 인용으로만 적음 |
| Docker `userns-remap` 으로 컨테이너 root 를 비특권 UID 에 대응 | 다룸 | [networking-and-kubernetes 03-01](../08_cloud/book/networking-and-kubernetes/03-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%EC%9D%98%20%ED%83%84%EC%83%9D%20%E2%80%94%20%EC%95%B1%20%EC%8B%A4%ED%96%89%EC%9D%98%20%EC%A7%84%ED%99%94%EC%99%80%20%EA%B2%A9%EB%A6%AC%20%ED%94%84%EB%A6%AC%EB%AF%B8%ED%8B%B0%EB%B8%8C.md):305 | 행 없음 | 입력에는 없는 항목이라 참고로만 적음 |
| 1024 미만 특권 포트와 `net.ipv4.ip_unprivileged_port_start` | 다룸 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):560–577, [sysctl 시트](../02_os/docs/cmd/sysinfo/sysctl.md), [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md):293 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):175) | rootless Docker 쪽 `-p 80:80` 거부와 `ip_unprivileged_port_start` 변경 실측 추가 |
| 사용자 공간 네트워크 `slirp4netns`·`pasta` 와 오버헤드 | 다룸 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):574–576(`pasta` 오류 출력 한 줄), [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):589 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):176) | 구조와 주소 차이는 실측. 처리량 수치는 재지 않았고 공식 문서의 정성 서술만 인용 |
| rootless 의 OverlayFS 권한 오류·`fuse-overlayfs`·속도 | 다룸 | [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md):107–109·353 | 행 없음 | 입력은 권한 오류가 남는다고 적었으나 write 는 커널 5.11 부터 풀렸다고 적음(4절) |

### 3.3 Podman과 cgroup v2 위임

다룸 4건, 일부 0건, 없음 0건입니다.

| 항목 | 판정 | 근거 | 키워드·README | 빠진 것·비고 |
|---|:---:|---|---|---|
| 데몬리스 구조와 `conmon` | 다룸 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):33·40·287–294 | 행 있음([cmd README](../08_cloud/docs/cmd/README.md):50) | — |
| `alias docker=podman` 호환 | 다룸 | [09-01](../08_cloud/book/container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md):132, [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):649 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):176) | `podman swarm` 없음 등 맞지 않는 범위를 실측 |
| 사용자 단위 `podman.socket` 과 `DOCKER_HOST`·compose 호환 | 다룸 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):709–734·747–767, [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):686 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):176) | `systemctl --user` 와 docker compose 로 만든 컨테이너가 양쪽 CLI 에 보임을 실측 |
| cgroup v2 위임(`Delegate=`)으로 비특권 사용자 자원 쿼터 | 다룸 | [01-04 위임](../02_os/docs/kernel/01-04.cgroup%20v2%20%EC%9C%84%EC%9E%84%C2%B7rootless%20%EC%9E%90%EC%9B%90%20%EC%A0%9C%ED%95%9C.md):83–204 | 행 있음([os-keywords](../02_os/os-keywords.md):75) | 위임 두 방식·`Delegate=`·rootless 컨테이너 한도가 통하는 경로를 실측과 함께 다룸 |

### 3.4 CI/CD와 운영 통제

다룸 7건, 일부 2건, 없음 0건입니다.

| 항목 | 판정 | 근거 | 키워드·README | 빠진 것·비고 |
|---|:---:|---|---|---|
| DooD(소켓 마운트) 위험 | 다룸 | [01-01](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md):27·36·297 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):173) | — |
| DinD 와 `--privileged` 요구 | 다룸 | [01-01](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md):37, [01-04](../07_devops/docs/artifact/container/01-04.%EB%8D%B0%EB%AA%AC%20%EC%97%86%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EB%93%B1%EC%9E%A5%20%EB%B0%B0%EA%B2%BD.md):132 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):173) | — |
| Pod Security Standards 로 두 방식 차단 | 다룸 | [01-01](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md):27·163 | 행 없음 | — |
| Kaniko·Buildah·rootless BuildKit 같은 데몬리스 빌드 | 다룸 | [01-03](../07_devops/docs/artifact/container/01-03.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%8D%94%20%EC%A2%85%EB%A5%98%C2%B7%EC%84%A0%ED%83%9D.md):82–90, [01-04](../07_devops/docs/artifact/container/01-04.%EB%8D%B0%EB%AA%AC%20%EC%97%86%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EB%93%B1%EC%9E%A5%20%EB%B0%B0%EA%B2%BD.md):168–211 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):77) | — |
| 일회용 러너(Ephemeral Runner) 표준화 | 다룸 | [01-04](../07_devops/docs/artifact/container/01-04.%EB%8D%B0%EB%AA%AC%20%EC%97%86%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EB%93%B1%EC%9E%A5%20%EB%B0%B0%EA%B2%BD.md):132(CI 에이전트가 Pod 로 동적 생성), [01-04](../07_devops/docs/artifact/container/01-04.%EB%8D%B0%EB%AA%AC%20%EC%97%86%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EB%93%B1%EC%9E%A5%20%EB%B0%B0%EA%B2%BD.md):144–167 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):54) | DooD·DinD 위험과의 관계 표. 오른쪽 열은 인용에서 이끌어 낸 추론이라고 본문에 밝힘 |
| `docker` 그룹 멤버십 감사와 변경 경보(`getent group`·cron·웹훅) | 일부 | [docker 그룹 시트](../08_cloud/docs/cmd/container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md):220–284 | 행 있음([os-keywords](../02_os/os-keywords.md):82) | `getent group` 허용 목록 비교는 실측. 경보는 외부 전송이라 실행하지 않고 `./audit.sh || <알림 명령>` 꼴(254행)만 적음 |
| CI YAML 의 `docker.sock` 마운트·`--privileged` 사전 탐지(OPA·Conftest·grep) | 다룸 | [cks 05-01](../08_cloud/book/cks-study-guide/05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md):240–342(클러스터 입장 단계의 Gatekeeper·Kyverno), [cks 05-01](../08_cloud/book/cks-study-guide/05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md):343 | 행 없음 | Conftest v0.71.1 실행으로 위반 `2 failures`·통과 `2 passed` 확인. Jenkins·GitLab 설정 예는 없음 |
| CIS Docker Benchmark | 다룸 | [container-security 14-01](../08_cloud/book/container-security/14-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%EC%99%80%20OWASP%20Top%2010%20%E2%80%94%20%EC%9B%B9%20%EB%A6%AC%EC%8A%A4%ED%81%AC%EB%A5%BC%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%8C%80%EC%9D%91%EC%9C%BC%EB%A1%9C%20%EC%9E%87%EB%8B%A4.md):96, [14-01](../08_cloud/book/container-security/14-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%EC%99%80%20OWASP%20Top%2010%20%E2%80%94%20%EC%9B%B9%20%EB%A6%AC%EC%8A%A4%ED%81%AC%EB%A5%BC%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%8C%80%EC%9D%91%EC%9C%BC%EB%A1%9C%20%EC%9E%87%EB%8B%A4.md):102–125 | 행 있음(kube-bench 중심, [k8s-keywords](../08_cloud/k8s-keywords.md):152) | 영역 일곱과 `docker-bench-security` 한 줄 실행을 추가. 항목 번호는 스크립트가 따르는 1.6.0 판 기준(최신 v1.9.0 PDF 는 열지 못함) |
| 사내 골든 이미지(Packer)·Ansible 로 비특권 기본값 고정 | 일부 | [fdsd 02-01](../07_devops/book/fdsd_fundamentals-devops/02-01.How%20to%20Manage%20Your%20Infrastructure%20as%20Code.md):56·72 | 행 없음 | Packer 도구 소개만 있고 비특권 실행을 기본값으로 박는 맥락이 없음 |

### 3.5 실습 과제와 학습 자료

다룸 7건, 일부 0건, 없음 1건입니다.

| 항목 | 판정 | 근거 | 키워드·README | 빠진 것·비고 |
|---|:---:|---|---|---|
| 실습 1: `docker` 그룹 계정으로 호스트 root 탈취 재현과 회수 | 다룸 | [docker 그룹 시트](../08_cloud/docs/cmd/container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md):74–219 | 행 있음([cmd README](../08_cloud/docs/cmd/README.md):50) | 테스트 계정으로 호스트 root 파일 읽기 재현과 회수까지 실측하고 계정·컨테이너를 모두 지움 |
| 실습 2: rootless Docker 설치와 `/etc/subuid` 확인, 80 포트 실패 | 다룸 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):257–272·560–577, [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md):205–303, [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):257–272·560–577 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):175) | rootless Docker 설치·`uid_map`·80 포트 거부를 실측 |
| 실습 3: Podman 데몬리스 전환과 소켓 호환 | 다룸 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):287–294·709–767, [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):287–294·686 | 행 있음([cmd README](../08_cloud/docs/cmd/README.md):50) | `conmon` 확인과 사용자 단위 소켓·docker compose 연동 검증을 갖춤 |
| 실습 4: 서버 `docker` 그룹 감사와 CI YAML 보안 스캔 | 다룸 | [docker 그룹 시트](../08_cloud/docs/cmd/container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md):220–284, [cks 05-01](../08_cloud/book/cks-study-guide/05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md):343 | 행 있음([cmd README](../08_cloud/docs/cmd/README.md):50) | 서버 그룹 감사는 시트, CI YAML 스캔은 Conftest 단락이 맡음 |
| 서적 『컨테이너 보안』 | 다룸 | [container-security README](../08_cloud/book/container-security/README.md):19 | 행 있음 | — |
| 서적 『Podman in Action』 | 없음 | 미발견 | 행 없음 | 정독 노트 없음. 같은 주제는 podman 시트가 맡음 |
| 공식 문서 Docker daemon attack surface | 다룸 | [01-01](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md):90·323 | 행 없음 | — |
| 공식 문서 Rootless mode·Rootless Podman·Podman Socket | 다룸 | [09-01](../08_cloud/book/container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md):287·382, [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):709–767, [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md):205–303, [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):589·686 | 행 있음([devops-keywords](../07_devops/devops-keywords.md):175–176) | Rootless Podman 튜토리얼·`pasta`·소켓 문서를 podman 시트가 인용 |



## 4. 찾은 노트 간 어긋남

> write 노트끼리 결론이 부딪히는 곳은 찾지 못했고, 입력 글과 write 사이의 차이 두 곳을 찾았습니다.

### 입력 글과 write 의 차이

입력은 rootless 에서 OverlayFS 권한 오류와 빌드 속도 저하가 발생한다고 적습니다. [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md):107–109 은 커널 5.11 부터 user namespace 안에서 overlayfs 를 마운트할 수 있어 제약이 풀렸고, 이전 커널에서만 `fuse-overlayfs` 로 내려가 느려진다고 적습니다. 입력의 서술은 커널 버전 조건이 빠진 일반화입니다.

입력은 Docker 의 rootless 모드를 전제하지만 [06-01](../08_cloud/book/container-security/06-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%ED%95%B4%EB%B6%80%20%E2%80%94%20%EB%91%90%20%EB%B6%80%EB%B6%84%EA%B3%BC%20%EC%B8%B5%EA%B3%BC%20%EC%8B%9D%EB%B3%84%EC%9E%90.md):111 은 원서 시점의 「실험적」 서술을 그대로 옮기고 시점 주의 표지를 달았습니다. [09-01](../08_cloud/book/container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md):287 이 20.10 에서 실험 딱지를 뗐다고 바로잡으므로 write 안에서는 정정이 이미 되어 있습니다.



## 5. 보강 후보

> 새 문서는 둘만 제안하고 나머지는 기존 문서 흡수나 키워드 행 추가로 처리했습니다. Arch 행만 근거를 찾지 못해 보강하지 않았습니다.

사용자 승인 뒤 다른 창이 보강을 마쳤고, 아래 표는 그때 정한 자리를 남긴 것입니다.

### 5.1 보강 후보 표

| 항목 | 방식 | 들어갈 자리 | 이유 |
|---|---|---|---|
| `docker` 그룹 = root 동급, 호스트 `/` 마운트 탈취 재현, `gpasswd` 회수, 그룹 감사·경보, `/etc/shadow`·`authorized_keys` 주입 | 새로 작성 | `08_cloud/docs/cmd/container/01-03.docker 그룹·소켓 권한 감사.md` (cmd 시트 관행, `01-01.docker.md` 와 같은 폴더) | 없음 6건(그룹 위험·회수·감사·실습 1·4 등)이 한 문서에 모이고, 이 폴더가 `docker`·`podman` 시트를 이미 둠 |
| cgroup v2 위임(`Delegate=`)과 rootless 컨테이너 자원 제한 | 새로 작성 | `02_os/docs/kernel/01-04.cgroup v2 위임·rootless 자원 제한.md` (01-03 은 SELinux 가 쓰고 있어 번호를 한 칸 뒤로 받음) | [01-01](../02_os/docs/kernel/01-01.cgroup%20v2.md) 은 위임을 다루지 않고, 같은 폴더에 cgroup v2 시트가 있음 |
| Arch 사건·secure by default 원칙 | 기존 문서에 흡수 | [01-01 §1](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md) 끝의 짧은 사례 절 | 입력 자료의 주장, 1차 자료 미확인으로 보강하지 않음 |
| rootless Docker 설치(`dockerd-rootless-setuptool.sh`·`DOCKER_HOST`)와 `dbus-user-session` | 기존 문서에 흡수 | [01-02](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md) 에 rootless Docker 실습 절 추가 | 같은 문서가 subuid·newuidmap 을 이미 설명함 |
| `slirp4netns`·`pasta` 구조와 오버헤드, `alias docker=podman` 호환 범위 | 기존 문서에 흡수 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md) 의 포트 절과 소켓 절 | 포트 실패 출력과 소켓 호환이 이미 같은 시트에 있음 |
| 사용자 단위 `podman.socket`·docker-compose 호환 검증 | 기존 문서에 흡수 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md):627 이후 | 시스템 단위 소켓만 있음 |
| 일회용 러너(Ephemeral Runner) | 기존 문서에 흡수 | [01-04](../07_devops/docs/artifact/container/01-04.%EB%8D%B0%EB%AA%AC%20%EC%97%86%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EB%93%B1%EC%9E%A5%20%EB%B0%B0%EA%B2%BD.md):132 주변 | 동적 Pod 에이전트 서술과 이어짐 |
| CI YAML 사전 검사(Conftest)와 CIS Docker Benchmark·`docker-bench-security` | 기존 문서에 흡수 | [cks 05-01](../08_cloud/book/cks-study-guide/05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md) 와 [14-01](../08_cloud/book/container-security/14-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%EC%99%80%20OWASP%20Top%2010%20%E2%80%94%20%EC%9B%B9%20%EB%A6%AC%EC%8A%A4%ED%81%AC%EB%A5%BC%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%8C%80%EC%9D%91%EC%9C%BC%EB%A1%9C%20%EC%9E%87%EB%8B%A4.md) 에 연결 단락 | 클러스터 입장 단계 정책은 있고 CI 단계가 빠짐 |
| 키워드 행: `docker` 그룹·소켓 권한, Podman 데몬리스, rootless Docker, cgroup v2 위임, Ephemeral Runner | 키워드·README 행만 | [os-keywords](../02_os/os-keywords.md)·[devops-keywords](../07_devops/devops-keywords.md) | 본문이 있는 항목도 길잡이가 없음 |
| README 행: 새 문서 두 편, 01-04 행 | 키워드·README 행만 | [cmd README](../08_cloud/docs/cmd/README.md):50 뒤, [artifact README](../07_devops/docs/artifact/README.md):50 뒤 | 새 문서가 목록에 보여야 함 |
| 『Podman in Action』 | 제안 보류 | — | 정독 노트 없음. podman 시트가 대신하므로 책을 읽을 때만 만듦 |

### 5.2 입력 사실의 확인 상태

> 보강 문서에 넣기 전에 1차 자료로 확인한 것과 확인하지 못한 것을 나눴습니다.

- 확인함: Docker 공식 문서의 `docker` 그룹과 데몬 공격 표면 경고는 [01-01](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md):90–96·323 에 원문 인용과 각주가 있습니다. 소켓 권한 `srw-rw---- root docker` 는 [npg 07-01](../02_os/book/npg_network-programming-with-go/07-01.Unix%20%EB%8F%84%EB%A9%94%EC%9D%B8%20%EC%86%8C%EC%BC%93%EC%9D%80%20%ED%8C%8C%EC%9D%BC%20%EA%B2%BD%EB%A1%9C%EB%A1%9C%20%EB%AC%B6%EC%9D%B4%EA%B3%A0%20%EC%84%B8%20%EA%B0%80%EC%A7%80%20%ED%83%80%EC%9E%85%EC%9D%B4%20%EA%B2%BD%EA%B3%84%EB%A5%BC%20%EB%8B%A4%EB%A5%B4%EA%B2%8C%20%EB%8B%A4%EB%A3%AC%EB%8B%A4.md):202–206 의 실측 출력입니다.
- 일부 확인함: Arch Linux 의 docker 패키지는 2017년 1월에 install 스크립트를 없애고 sysusers 로 `docker` 그룹을 만들게 바꿨습니다([arch-commits 2017-01](https://lists.archlinux.org/pipermail/arch-commits/2017-January/371520.html), [FS#38025](https://bugs.archlinux.org/task/38025)). 이 변경은 그룹 생성에 관한 것입니다.
- 확인하지 못함: 사용자를 `docker` 그룹에 자동으로 넣었다가 되돌렸다는 서술, 「2017년 말」, 「14개월」은 검색에서 근거를 찾지 못했습니다. 보강 창이 Arch 의 docker 패키징 저장소 이력 231건을 복제해 `usermod`·`gpasswd`·`SUDO_USER` 를 추가하거나 지운 커밋을 찾았으나 0건이었습니다. 입력 자료의 주장이고 1차 자료를 확인하지 못해 보강하지 않았습니다.
- 일부 확인함: rootless Podman 의 cgroup v2 위임은 `user@.service` 에 `Delegate=cpu cpuset io memory pids` 드롭인을 두고 재로그인하는 방법이 널리 보고됩니다. 다만 출처가 주로 블로그이고 Fedora 포럼·Red Hat 버그에는 IO 제한이 안 먹는 사례가 함께 있습니다([Red Hat bug 1897579](https://bugzilla.redhat.com/show_bug.cgi?id=1897579), [Fedora 포럼](https://discussion.fedoraproject.org/t/io-resource-limits-not-supported-in-rootless-containers/80669)). 보강 때 커널·systemd·Docker·Podman 공식 문서와 임시 머신 실측으로 확인해 [01-04 위임](../02_os/docs/kernel/01-04.cgroup%20v2%20%EC%9C%84%EC%9E%84%C2%B7rootless%20%EC%9E%90%EC%9B%90%20%EC%A0%9C%ED%95%9C.md)에 반영했습니다.
- 확인하지 못함: 「1초」 탈취 시간, `slirp4netns` 와 `pasta` 의 성능 우열, 입력이 든 도구 버전은 확인하지 않았습니다.



## 참고 자료

- [07_devops MOC](../07_devops/README.md): 컨테이너 이미지·빌드 문서 목록을 확인합니다.
- [08_cloud MOC](../08_cloud/README.md): 컨테이너 보안·명령어 시트 목록을 확인합니다.
- [02_os MOC](../02_os/README.md): 커널·cgroup 문서 목록을 확인합니다.
- [컨테이너 보안 정독 안내](../08_cloud/book/container-security/README.md): 격리·rootless·Docker 소켓 장을 봅니다.
- [EP6 대비 점검](./2026-11-28_%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%EB%8A%94%20%EC%96%B4%EB%96%BB%EA%B2%8C%20%EB%A7%8C%EB%93%A4%EC%96%B4%EC%A7%80%EB%82%98%28EP6%29%20%EB%8C%80%EB%B9%84%20write%20%EC%BB%A4%EB%B2%84%EB%A6%AC%EC%A7%80%20%EC%A0%90%EA%B2%80.md): 같은 꼴의 앞선 점검입니다.
