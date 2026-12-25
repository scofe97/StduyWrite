---
title: 07_devops/docs/artifact — 빌드 산출물
tags: [moc, devops, build, artifact, container-image]
status: draft
related:
  - ../../README.md
  - ../jenkins/01-01.Controller·Agent·Executor 와 JENKINS_HOME.md
  - ../../../02_os/docs/virtualization/README.md
updated: 2026-12-25
---

# 빌드 산출물

---

> CI 가 소스를 받아 무엇을 만들어 내는지, 그 산출물을 어디서 어떤 도구로 굽고 저장·유통하는지를 다루는 자리입니다. Gradle 빌드 설정·의존성·캐시의 깊은 내용은 [gradle/](../gradle/README.md) 가, 언어 고유 컴파일·바이너리 규칙은 언어 폴더가 맡고, 여기서는 CI/CD 파이프라인과 레지스트리에서 보이는 모습만 봅니다.

먼저 읽기: [01-04 데몬 없는 이미지 빌드의 등장 배경](container/01-04.데몬%20없는%20이미지%20빌드의%20등장%20배경.md) — 프로세스 격리 계보와 OCI 표준 분리를 따라 데몬 없는 빌더의 등장 흐름을 보는 큰 그림

## 폴더 규칙

> 산출물 종류와 저장소 운영마다 폴더를 두고, 개념 편은 번호 또는 단독 편으로 둡니다. 도구별 명령어 시트는 [명령어 시트](../cmd/README.md)에 둡니다.

| 폴더 | 산출물 | 지금 상태 |
|------|--------|-----------|
| `container/` | 컨테이너 이미지 | 개념 편 17편 |
| `package/` | JAR·바이너리 같은 실행 패키지 | 아직 없음. 정본은 아래 「다른 폴더가 맡는 것」 |
| `vm/` | VM 이미지 | 폴더를 만들지 않았습니다. 아래 「다른 폴더가 맡는 것」 의 fdsd 두 절이 지금의 자리입니다 |
| `registry/` | 아티팩트·이미지 레지스트리 운영 | 개념 편 3편(01-01 복제·프록시 캐시, 01-02 같은 digest 로 환경 승격, 01-03 Harbor 프로젝트 격리와 접근 제어). 뒤이을 두 편은 「레지스트리 운영」 의 계획 표 |

개념 편은 `{장}-{절}.{제목}.md` 로 번호를 받습니다. 장 번호는 주제 묶음입니다. `container/` 의 1장은 빌드, 2장은 JDK 이미지, 3장은 OCI 이미지, 4장은 조립과 격리, 5장은 런타임 스토리지와 디스크 정리입니다. `registry/` 는 장 번호를 따로 매기며 1장이 레지스트리 운영입니다.

장끼리는 서로를 전제하지 않아 필요한 장만 골라 읽어도 됩니다. 한 장 안에서는 절 번호 순서로 읽습니다. 새 편은 맞는 장의 끝 번호로 더하고, 맞는 장이 없으면 장을 새로 엽니다. 여러 도구에 걸친 질문(왜 컨테이너 안 빌드가 어려운가, rootless 는 무엇을 요구하는가)을 장으로 묶어 두기 때문입니다.

도구별 CLI 시트는 `buildkit`·`buildah` 처럼 [명령어 시트](../cmd/README.md)가 맡습니다. 도식은 개념 편에만 둡니다.



## 문서 목록

> 장별 소절로 나눴고, 「언제」 열은 그 문서를 펼칠 상황입니다.

### 1장 빌드

컨테이너 안에서 이미지를 빌드할 때 부딪히는 제약과, 그 제약에 맞춰 빌더를 고르는 기준을 다룹니다.

| 문서 | 산출물 | 언제 |
|------|--------|------|
| [01-01 컨테이너 안 빌드가 문제가 되는 이유](container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md) | 컨테이너 이미지 | CI 에이전트를 VM 에서 Pod 로 옮겼더니 `docker build` 가 데몬을 못 찾을 때 |
| [01-02 rootless 빌드의 조건](container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md) | 컨테이너 이미지 | 특권 없이 빌드하려는데 RUN 단계가 권한 오류로 멈출 때 |
| [01-03 이미지 빌더 종류·선택](container/01-03.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%8D%94%20%EC%A2%85%EB%A5%98%C2%B7%EC%84%A0%ED%83%9D.md) | 컨테이너 이미지 | BuildKit·Buildah·Jib·Buildpacks 가운데 무엇을 쓸지 정할 때 |
| [01-04 데몬 없는 이미지 빌드의 등장 배경](container/01-04.%EB%8D%B0%EB%AA%AC%20%EC%97%86%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EB%93%B1%EC%9E%A5%20%EB%B0%B0%EA%B2%BD.md) | 컨테이너 이미지 | kaniko·Buildah 같은 데몬 없는 빌더가 왜 나왔는지, 러너를 빌드마다 지우는 일회용 러너가 DooD·DinD 위험을 어디까지 줄이는지 따질 때 |
| [01-05 빌드 캐시·원격 레지스트리·PV 관리](container/01-05.%EB%B9%8C%EB%93%9C%20%EC%BA%90%EC%8B%9C%C2%B7%EC%9B%90%EA%B2%A9%20%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%C2%B7PV%20%EA%B4%80%EB%A6%AC.md) | 컨테이너 이미지 | 일회성 CI 빌더에서 Buildx 원격 캐시를 붙이거나, Harbor·Nexus 호환성과 레지스트리·빌더 PV 소진을 다룰 때 |

### 2장 JDK 이미지

JDK 를 담은 이미지가 왜 제각각인지, JDK 배포판이 왜 여럿인지를 다룹니다.

| 문서 | 산출물 | 언제 |
|------|--------|------|
| [02-01 JDK 이미지가 서로 다른 이유](container/02-01.JDK%20%EC%9D%B4%EB%AF%B8%EC%A7%80%EA%B0%80%20%EC%84%9C%EB%A1%9C%20%EB%8B%A4%EB%A5%B8%20%EC%9D%B4%EC%9C%A0.md) | 컨테이너 이미지 | 보안 패치로 이미지의 JDK 만 바꾸려는데, 이미지마다 JDK 가 들어 있는 모양이 달라 어디를 봐야 할지 모를 때 |
| [02-02 JDK 배포판이 여럿인 이유](container/02-02.JDK%20%EB%B0%B0%ED%8F%AC%ED%8C%90%EC%9D%B4%20%EC%97%AC%EB%9F%BF%EC%9D%B8%20%EC%9D%B4%EC%9C%A0.md) | 컨테이너 이미지 | JDK 를 바꾸면 TLS 같은 동작이 달라질 수 있다는데, 배포판 차이인지 업데이트 판 차이인지 가려야 할 때 |

### 3장 OCI 이미지

이미지를 이루는 파일의 구조, 레지스트리와 주고받는 통신, layer 안의 변경분, docker 와 nerdctl 의 차이를 다룹니다.

| 문서 | 산출물 | 언제 |
|------|--------|------|
| [03-01 이미지 구조·digest](container/03-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B5%AC%EC%A1%B0%C2%B7digest.md) | 컨테이너 이미지 | 같은 이미지인데 머신마다 이미지 ID 가 다르거나, 레지스트리를 옮긴 뒤 digest 가 달라져 같은 이미지인지 가려야 할 때 |
| [03-02 layer 변경분·whiteout](container/03-02.layer%20%EB%B3%80%EA%B2%BD%EB%B6%84%C2%B7whiteout.md) | 컨테이너 이미지 | Dockerfile 뒤 단계에서 지운 파일 때문에 이미지 크기가 줄지 않거나, 지운 줄 알았던 파일이 tar 에서 꺼내질 때 |
| [03-03 레지스트리 통신·오프라인 반입](container/03-03.%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%20%ED%86%B5%EC%8B%A0%C2%B7%EC%98%A4%ED%94%84%EB%9D%BC%EC%9D%B8%20%EB%B0%98%EC%9E%85.md) | 컨테이너 이미지 | HTTP 사내 레지스트리에서 이미지를 받아 폐쇄망으로 옮겨 올리는데 로그인·pull·push 가 막힐 때 |
| [03-04 번들·컨테이너 생애 주기](container/03-04.%EB%B2%88%EB%93%A4%C2%B7%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%83%9D%EC%95%A0%20%EC%A3%BC%EA%B8%B0.md) | 번들·런타임 | runtime-spec 번들 구조(config.json + rootfs)와 컨테이너 생애 주기(created·running·stopped)를 파악할 때 |
| [03-05 docker 와 nerdctl 차이](container/03-05.docker%20%EC%99%80%20nerdctl%20%EC%9D%98%20%EC%B0%A8%EC%9D%B4.md) | 컨테이너 이미지 | `dockerd` 가 없는 서버에서 nerdctl 로 이미지를 올리는데 설정 파일·로그인·실행 계정이 docker 때와 달라 막힐 때 |

### 4장 조립과 격리

컨테이너를 런타임 없이 손으로 조립해 보며 rootfs·namespace 와 cgroup 상한이 하는 일을 다룹니다.

| 문서 | 산출물 | 언제 |
|------|--------|------|
| [04-01 rootfs·namespace·pivot_root 로 컨테이너 조립](container/04-01.rootfs%C2%B7namespace%C2%B7pivot_root%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%A1%B0%EB%A6%BD.md) | 컨테이너 런타임 | 컨테이너 안에서 `/`·PID·hostname 이 호스트와 다르게 보이는 이유를 조립 단계마다 확인할 때 |
| [04-02 cgroup v2 로 자원 직접 제한](container/04-02.cgroup%20v2%20%EB%A1%9C%20%EC%9E%90%EC%9B%90%20%EC%A7%81%EC%A0%91%20%EC%A0%9C%ED%95%9C.md) | 컨테이너 런타임 | 메모리·CPU 상한이 어떤 파일 값이고, 상한에 걸리면 어떤 흔적이 남는지 읽어야 할 때 |
| [04-03 veth·cgroup·OverlayFS 로 컨테이너 두 대 통합 조립](container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md) | 컨테이너 런타임 | netns·veth 직결·cgroup v2·다중 lowerdir OverlayFS·pivot_root 로 두 컨테이너를 한 번에 조립하고 통신·자원 상한을 검증할 때 |
| [04-04 Go 미니 런타임 참고 구현 읽기](container/04-04.Go%20%EB%AF%B8%EB%8B%88%20%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%B0%B8%EA%B3%A0%20%EA%B5%AC%ED%98%84%20%EC%9D%BD%EA%B8%B0.md) | 컨테이너 런타임 | Liz Rice Go 참고 구현의 `/proc/self/exe` 재실행·`Cloneflags`·`chroot` 한계와 cgroup 경로를 코드로 확인할 때 |

### 5장 런타임 스토리지와 디스크 정리

컨테이너 삭제 뒤에도 남는 `/var/lib/docker` 의 볼륨·이미지·빌드 캐시·로그 점유 구조와 안전한 정리·예방 기준을 다룹니다.

| 문서 | 산출물 | 언제 |
|------|--------|------|
| [05-01 Docker 디스크 점유 구조와 볼륨·로그·캐시 정리](container/05-01.Docker%20%EB%94%94%EC%8A%A4%ED%81%AC%20%EC%A0%90%EC%9C%A0%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EB%B3%BC%EB%A5%A8%C2%B7%EB%A1%9C%EA%B7%B8%C2%B7%EC%BA%90%EC%8B%9C%20%EC%A0%95%EB%A6%AC.md) | 컨테이너 런타임 | `docker rm` 과 `docker system prune` 뒤에도 호스트 디스크가 차오를 때 익명 볼륨·`json-file` 로그·`volume prune` 경계를 진단하고 예방할 때 |

### 레지스트리 운영

산출물을 보관하는 레지스트리의 복제·프록시 캐시·접근 제어와 선택 기준을 다룹니다.

| 문서 | 대상 | 언제 |
|------|------|------|
| [01-01 레지스트리 복제와 프록시 캐시](registry/01-01.%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%20%EB%B3%B5%EC%A0%9C%C2%B7%ED%94%84%EB%A1%9D%EC%8B%9C%20%EC%BA%90%EC%8B%9C.md) | 아티팩트·이미지 레지스트리 | Harbor Replication(Push·Pull) 과 Proxy Cache 중 무엇을 골라야 할 때 |
| [01-02 같은 digest 로 환경 승격](registry/01-02.%EA%B0%99%EC%9D%80%20digest%20%EB%A1%9C%20%ED%99%98%EA%B2%BD%20%EC%8A%B9%EA%B2%A9.md) | 아티팩트·이미지 레지스트리 | staging 에서 검증한 이미지를 다시 빌드하지 않고 같은 digest 로 prod 까지 승격하며 설정 분리·서명 검증을 묶을 때 |
| [01-03 Harbor 프로젝트 격리와 접근 제어](registry/01-03.Harbor%20%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8%20%EA%B2%A9%EB%A6%AC%EC%99%80%20%EC%A0%91%EA%B7%BC%20%EC%A0%9C%EC%96%B4.md) | 아티팩트·이미지 레지스트리 | 여러 팀과 파이프라인이 Harbor 를 공유할 때 프로젝트 격리·RBAC·Robot Account 와 Trivy 스캔 차단·CVE Allowlist 평가 경계를 잡을 때 |

아래 두 편은 계획이고 본문은 아직 없습니다. 근거는 [DevOps 키워드 표](../../devops-keywords.md)의 「3단계 · 산출물」 행입니다. 번호는 행의 우선순위(필수·추천·선택) 순서로 매겼고, 같은 선택끼리는 표에 나온 순서를 따랐습니다.

| 번호·제목(예정) | 다룰 질문 | 근거 키워드 행(우선순위) | 겹치지 않게 둘 경계 |
|------|------|------|------|
| `01-04.Artifactory 와 build-info 추적` | 저장된 산출물이 어느 빌드에서 어떤 입력으로 나왔는지 build-info 로 어디까지 되짚는가 | 「엔터프라이즈 산출물 관리 — Artifactory 와 build-info 추적」(선택) | 제품 선택 비교는 [Nexus 아티팩트 관리의 기초](../../03_Nexus/01-01.%EC%95%84%ED%8B%B0%ED%8C%A9%ED%8A%B8%20%EA%B4%80%EB%A6%AC%EC%9D%98%20%EA%B8%B0%EC%B4%88.md) 링크 |
| `01-05.객체 스토리지 산출물 보관` | MinIO 같은 객체 스토리지를 산출물 보관소로 쓰면 전용 레지스트리가 맡던 일 가운데 무엇을 따로 챙겨야 하는가 | 「객체 스토리지 산출물 보관 — MinIO 아티팩트 레지스트리」(선택) | Nexus 의 Blob Store 운영은 [03_Nexus](../../03_Nexus/README.md) 링크 |

같은 주제라도 이미 정본이 있는 행은 새 편을 만들지 않고 링크로 둡니다.

- hosted·proxy·group 과 Nexus Docker 레지스트리: [아티팩트 관리의 기초](../../03_Nexus/01-01.%EC%95%84%ED%8B%B0%ED%8C%A9%ED%8A%B8%20%EA%B4%80%EB%A6%AC%EC%9D%98%20%EA%B8%B0%EC%B4%88.md), [Docker Registry로서의 Nexus](../../03_Nexus/04-02.Docker%20Registry%EB%A1%9C%EC%84%9C%EC%9D%98%20Nexus.md)
- tag 와 digest: [03-01 이미지 구조·digest](container/03-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B5%AC%EC%A1%B0%C2%B7digest.md)
- 레지스트리 인증과 오프라인 반입: [03-03 레지스트리 통신·오프라인 반입](container/03-03.%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%20%ED%86%B5%EC%8B%A0%C2%B7%EC%98%A4%ED%94%84%EB%9D%BC%EC%9D%B8%20%EB%B0%98%EC%9E%85.md). 노드의 미러 설정은 [이미지 pull·폐쇄망 반입](../../../08_cloud/docs/kubernetes/architecture/02-03.%EC%9D%B4%EB%AF%B8%EC%A7%80%20pull%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EB%B0%98%EC%9E%85.md)
- 이미지 서명: [이미지 공급망 보안](../../../08_cloud/book/container-security/06-02.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B3%B5%EA%B8%89%EB%A7%9D%20%EB%B3%B4%EC%95%88%20%E2%80%94%20%EB%B9%8C%EB%93%9C%EB%B6%80%ED%84%B0%20%EB%B0%B0%ED%8F%AC%EA%B9%8C%EC%A7%80.md). SBOM 개념은 [이미지 속 소프트웨어 취약점](../../../08_cloud/book/container-security/07-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%86%8D%20%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4%20%EC%B7%A8%EC%95%BD%EC%A0%90%20%E2%80%94%20CVE%EB%B6%80%ED%84%B0%20%EC%8A%A4%EC%BA%94%20%EC%9A%B4%EC%98%81%EA%B9%8C%EC%A7%80.md), SBOM 같은 문서를 서명해 이미지에 붙이는 명령은 [cosign 시트](../cmd/image/cosign.md)
- 취약점 스캔의 원리: [이미지 속 소프트웨어 취약점](../../../08_cloud/book/container-security/07-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%86%8D%20%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4%20%EC%B7%A8%EC%95%BD%EC%A0%90%20%E2%80%94%20CVE%EB%B6%80%ED%84%B0%20%EC%8A%A4%EC%BA%94%20%EC%9A%B4%EC%98%81%EA%B9%8C%EC%A7%80.md). 도구 사용법은 [trivy 시트](../cmd/image/trivy.md)

보관 정책과 GC, OCI artifact 저장은 키워드 표에서 따로 선 행을 찾지 못해 후보에 넣지 않았습니다.



## 아직 안 쓴 것

> 쓸 순서대로 적었습니다. 이름이 정해진 파일은 그 이름으로 만듭니다.

- `container/` 도구 시트([cmd/image/](../cmd/README.md#image--이미지-빌드와-레지스트리)): `kaniko.md`(2025-06-03 보관 상태와 이전 경로 포함), `jib.md`, `buildpacks.md`
  - `buildkit` 은 [buildkit](../cmd/image/buildkit.md), `buildah` 는 [buildah](../cmd/image/buildah.md) 시트로 썼습니다
- `container/01-06.멀티 플랫폼 이미지 빌드.md`
- `container/04-05.capability·seccomp·읽기 전용 루트로 권한 축소.md` — 04-01~04-03 조립 시리즈에서 예고한 권한 축소 단계(명령 옵션은 [setpriv·capsh 시트](../../../02_os/docs/cmd/isolate/setpriv%C2%B7capsh.md))
- `package/01-01.빌드 산출물과 CI 빌드의 조건.md`
- `registry/` 의 01-04~01-05 두 편: 제목과 다룰 질문은 [레지스트리 운영](#레지스트리-운영)의 계획 표



## OCI 명세와 문서 후보 뽑기

> 컨테이너 표준 명세 세 편과, 원문에서 새 문서 후보를 고르는 기준을 둡니다.

OCI(Open Container Initiative)는 컨테이너 이미지 형식과 실행 규격을 정하는 표준 기구입니다. 명세는 이미지·배포·실행 세 편으로 나뉩니다. 이 폴더의 `container/` 문서는 그중 이미지 형식과 레지스트리 통신 두 편에 기대고 있습니다.

| 명세 | 정하는 것 | 원문 | 먼저 읽을 파일 | 지금 닿아 있는 문서 |
|------|-----------|------|----------------|---------------------|
| image-spec | 이미지를 이루는 파일(index·manifest·config·layer)의 형식과 digest | [v1.1.1 (2025-03-03)](https://github.com/opencontainers/image-spec/tree/v1.1.1) | `spec.md` 에서 시작해 `manifest.md`·`image-index.md`·`descriptor.md`·`config.md`·`layer.md`·`image-layout.md` | [03-01 이미지 구조·digest](container/03-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B5%AC%EC%A1%B0%C2%B7digest.md), [03-02 layer 변경분·whiteout](container/03-02.layer%20%EB%B3%80%EA%B2%BD%EB%B6%84%C2%B7whiteout.md) |
| distribution-spec | 레지스트리와 이미지를 주고받는 HTTP API | [v1.1.1 (2025-01-29)](https://github.com/opencontainers/distribution-spec/blob/v1.1.1/spec.md) | `spec.md` 한 편. 「Workflow Categories」 의 Pull·Push·Content Discovery·Content Management 네 갈래와 「Endpoints」·「Error Codes」 | [03-03 레지스트리 통신·오프라인 반입](container/03-03.%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%20%ED%86%B5%EC%8B%A0%C2%B7%EC%98%A4%ED%94%84%EB%9D%BC%EC%9D%B8%20%EB%B0%98%EC%9E%85.md) |
| runtime-spec | 풀어 놓은 이미지를 컨테이너로 실행하는 설정과 생명주기 | [v1.3.0 (2025-11-04)](https://github.com/opencontainers/runtime-spec/tree/v1.3.0) | `spec.md` 에서 시작해 `bundle.md`·`runtime.md`·`config.md`·`config-linux.md` | [번들·컨테이너 생애 주기](container/03-04.%EB%B2%88%EB%93%A4%C2%B7%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%83%9D%EC%95%A0%20%EC%A3%BC%EA%B8%B0.md). 함께 볼 문서는 [컨테이너 런타임 인터페이스·crictl](../../../08_cloud/docs/kubernetes/architecture/02-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%C2%B7crictl.md) |

사용자 결정(2026-11-27): OCI 세 명세를 한 흐름으로 읽도록 `container/03-04` 에 둔다. 원문 링크를 `main` 브랜치 대신 릴리스 태그로 건 까닭은 판마다 문장이 바뀌어 인용이 어긋나기 때문입니다.

1. 가장 새 릴리스 태그를 확인하고 원문을 그 태그로 받습니다.
2. 명세 파일마다 사실을 한 줄씩 뽑습니다. 사실은 독자가 알면 판단이 달라지는 규칙·구조·값입니다. 거버넌스·릴리스 절차·Go 타입 정의는 뽑지 않습니다.
3. 사실마다 이 폴더와 다른 폴더 문서에서 같은 말을 찾아 다섯으로 가릅니다. 분류는 다룸, 다른 문서가 다룸, 빈 곳, 어긋남, 일부러 뺌입니다. 절 제목만 보고 「다뤘다」고 하지 않습니다.
4. 어긋남은 후보보다 먼저 고칩니다.
5. 빈 곳 가운데 「모르면 실무에서 무엇을 틀리는가」를 한 문장으로 쓸 수 있는 것만 후보로 남깁니다.
6. 후보마다 있는 편에 몇 문단 더하기, 새 편, 링크만 중 둘 자리를 정합니다. 다른 폴더가 이미 다뤘으면 링크만 둡니다.
7. 맥북의 `docker`·`crane`·`jq`·`tar` 로 직접 확인할 수 있는 후보를 먼저 씁니다. 정해진 후보는 「아직 안 쓴 것」에 파일 이름으로 올립니다.



## 다른 폴더가 맡는 것

> 같은 주제를 다른 폴더가 이미 깊게 다루면 여기서 다시 쓰지 않고 링크만 둡니다.

- Java 빌드와 패키징: [패키징·배포·CI](../gradle/05-01.%ED%8C%A8%ED%82%A4%EC%A7%95%C2%B7%EB%B0%B0%ED%8F%AC%C2%B7CI.md) — 산출물 종류, Wrapper 로 맞추는 재현성, Jenkinsfile·GitHub Actions 예시
- Go 빌드: [Go 바이너리의 빌드 정보와 GOOS·GOARCH](../../../01_language/book/lgo_learning-go/11-04.Go%20%EB%B0%94%EC%9D%B4%EB%84%88%EB%A6%AC%EB%8A%94%20%EB%B9%8C%EB%93%9C%20%EC%A0%95%EB%B3%B4%EB%A5%BC%20%ED%92%88%EA%B3%A0%20GOOS%C2%B7GOARCH%20%EC%99%80%20%EB%B9%8C%EB%93%9C%20%ED%83%9C%EA%B7%B8%EB%A1%9C%20%EB%8C%80%EC%83%81%EC%9D%84%20%EA%B0%80%EB%A6%BD%EB%8B%88%EB%8B%A4.md)
- VM 이미지: [Server Templating Tools](../../book/fdsd_fundamentals-devops/02-01.How%20to%20Manage%20Your%20Infrastructure%20as%20Code.md#28-server-templating-tools)(Packer 로 굽는 이미지)와 [VM 오케스트레이션](../../book/fdsd_fundamentals-devops/03-01.How%20to%20Manage%20Your%20Apps.md#34-vm-오케스트레이션-vm-orchestration)
- 하드웨어 가상화·하이퍼바이저·KVM/QEMU·경계 기술: 정본은 [02_os/docs/virtualization/](../../../02_os/docs/virtualization/README.md) 가 맡습니다
- 이미지 보안(베이스 이미지 고르기, 공급망): `08_cloud/book/` 의 cks-study-guide 06-01, container-security 06-01·06-02
- 산출물이 저장되는 곳: 레지스트리 복제·프록시 캐시 등 운영 개념은 [registry](registry/01-01.%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%20%EB%B3%B5%EC%A0%9C%C2%B7%ED%94%84%EB%A1%9D%EC%8B%9C%20%EC%BA%90%EC%8B%9C.md) 에서 다루며, Nexus 설치·기존 문서는 [03_Nexus](../../03_Nexus/) 에 있습니다



## 관련 문서

- [07_devops MOC](../../README.md) — 대분류 지도
- [docs/jenkins](../jenkins/01-01.Controller%C2%B7Agent%C2%B7Executor%20%EC%99%80%20JENKINS_HOME.md) — 빌드를 돌리는 쪽. Agent 가 VM 인지 Pod 인지가 01-01 의 출발점입니다
- [DevOps 명령어 시트](../cmd/README.md) — `buildkit`·`buildah`·`crane`·`trivy`·`cosign` 시트 모음
