---
title: 클라우드 명령어 시트
tags: [moc, cloud, kubernetes, container, cli, cheatsheet, reference]
status: draft
related:
  - ../README.md
  - ../kubernetes/README.md
  - ../../../07_devops/docs/cmd/README.md
  - ../../../02_os/docs/cmd/README.md
updated: 2026-12-21
---

# 클라우드 명령어 시트

---

> 컨테이너와 쿠버네티스 클러스터를 다루는 도구의 사용법을 도구별로 모으는 조회용 시트 자리입니다. 개념 노트는 원리를 설명하고, 명령 옵션과 실행 예는 여기에 둔 뒤 링크로 가져다 씁니다.

## 이 폴더를 쓰는 법

> 도구 하나를 한 시트에 두고, 하는 일에 따라 아래 분류의 하위 폴더에 둡니다.

이 폴더 안에 쓴 시트는 [docker](container/01-01.docker.md)·[docker 컨테이너 실행·조회](container/01-02.docker%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%8B%A4%ED%96%89%C2%B7%EC%A1%B0%ED%9A%8C.md)·[docker 그룹·소켓 권한 감사](container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md)·[docker compose](container/01-04.docker%20compose.md)·[podman](container/02-01.podman.md)·[nerdctl](container/03-01.nerdctl.md) 여섯 편입니다. 나머지는 분류와 후보 명령만 정해 두었습니다. 시트를 쓰면 해당 분류의 표에 한 행을 더합니다.

- [container: 컨테이너 실행과 조회](#container--컨테이너-실행과-조회)
- [k8s: 클러스터 조작](#k8s--클러스터-조작)

시트의 절 순서와 코드 블록 안 `#` 줄의 뜻은 [리눅스 명령어 시트](../../../02_os/docs/cmd/README.md)의 「이 폴더를 쓰는 법」을 그대로 따릅니다. 개요, 핵심 문법, 종료 코드, 유스케이스, 주의사항과 동작 원리, 관련 문서 순서입니다. 실측한 환경과 도구 버전은 시트마다 개요에 적습니다.

다른 명령어 시트와 겹치는 도구는 한쪽에만 둡니다.

- [DevOps 명령어 시트](../../../07_devops/docs/cmd/README.md): 빌드와 배포 흐름에서 쓰는 도구(`helm`·`argocd`·`git`·`mvn`)
- DevOps 명령어 시트: 이미지 빌드와 레지스트리 전송 도구(`docker build`·`skopeo`·`trivy`)
- 리눅스 명령어 시트: 운영체제 기능을 직접 보는 명령(`ps`·`ss`·`systemctl`)

이미 다른 폴더에 있는 문서는 옮기지 않고 아래 표에서 링크로 가리킵니다.



## container — 컨테이너 실행과 조회

> 컨테이너를 띄우고, 안을 들여다보고, 로그와 상태를 읽는 도구입니다. 후보는 `docker`·`docker compose`·`podman`·`ctr`·`crictl` 입니다.

`crictl` 은 시트가 아니라 공식 문서 정독 노트가 명령과 진단 순서를 함께 담고 있어서 그 노트를 가리킵니다.

| 문서 | 다루는 명령 | 이런 때 찾습니다 |
|------|------------|----------------|
| [docker](container/01-01.docker.md) | `docker save` · `docker load` · `docker export` · `docker import` | 이미지를 tar 로 내보내 다른 호스트에 들이고, 태그를 되살려 저장소에 올릴 때. 실행·조회 명령은 아래 시트에 있습니다 |
| [docker 컨테이너 실행·조회](container/01-02.docker%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%8B%A4%ED%96%89%C2%B7%EC%A1%B0%ED%9A%8C.md) | `docker run` · `docker ps` · `docker logs` · `docker exec` · `docker inspect` · `docker stop` · `docker start` · `docker rm` | 컨테이너를 띄우고 목록·로그·상태를 읽고, 안에서 명령을 실행하고, 멈추고 지울 때. 종료 코드 125·126·127 과 `stop` 의 SIGTERM→SIGKILL 유예도 다룹니다 |
| [docker 그룹·소켓 권한 감사](container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md) | `getent group` | `docker` 그룹이 왜 호스트 root 와 같은 권한인지 재현하고, `gpasswd -d` 로 회수하고, 허용 목록과 멤버를 비교해 감사할 때 |
| [docker compose](container/01-04.docker%20compose.md) | `docker compose` | 여러 컨테이너 스택을 올리고 `up -d --no-deps` 단독 교체, `down` 과 `stop` 차이, `pull_policy`, 단일 파일 마운트 `inode` 를 다룰 때 |
| [podman](container/02-01.podman.md) | `podman` | 데몬 없이 rootless 컨테이너·pod 를 띄우고, UID 매핑·저장소 분리·short-name 해석·Kubernetes YAML 생성·Quadlet 등록을 다룰 때 |
| [nerdctl](container/03-01.nerdctl.md) | `nerdctl` | containerd 위의 컨테이너·이미지를 docker 문법으로 보고 실행하고, namespace 를 가르고, tar 로 반입한 이미지를 저장소에 올릴 때 |
| [컨테이너 런타임 인터페이스·crictl](../kubernetes/architecture/02-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%C2%B7crictl.md) | `crictl` | 워커 노드에서 `docker ps` 로 보이지 않는 Pod 컨테이너와 샌드박스를 CRI 소켓으로 볼 때 |



### 남은 작업

container 시트는 writing-method 기준으로 다시 쓰는 중입니다. `01-02.docker 컨테이너 실행·조회` 와 `01-04.docker compose` 편은 끝났고, 나머지 네 편이 남았습니다. 명령은 자리 표시(`<저장소>`, `<이미지>`, `<namespace>`)로 일반화해 적습니다.

- [docker](container/01-01.docker.md)
  - 재작성: writing-method 기준으로 다시 씁니다.
  - 보강할 명령: `docker info` (엔진 설정을 확인하는 절이 없습니다), `docker login <저장소>`·`docker logout` (로그인 절이 없습니다. 비밀 표준입력 옵션도 함께 적습니다), `docker manifest inspect <이미지>` (명령이 없습니다), `docker pull --platform <플랫폼> <이미지>` (플랫폼 옵션이 없습니다).
- [docker 그룹·소켓 권한 감사](container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md)
  - 재작성: writing-method 기준으로 다시 씁니다.
  - 보강할 명령: 없음. 재작성만 합니다.
- [podman](container/02-01.podman.md)
  - 재작성: writing-method 기준으로 다시 씁니다.
  - 보강할 명령: 없음. 재작성만 합니다.
- [nerdctl](container/03-01.nerdctl.md)
  - 재작성: writing-method 기준으로 다시 씁니다.
  - 보강할 명령:
    - `nerdctl -n <namespace> …` (전역 옵션): docker 에 없는 옵션입니다. 뜻을 한 문단으로 요약합니다.
    - `nerdctl load -i <파일>`, `nerdctl tag`, `nerdctl push --quiet`, `nerdctl images`: docker 대응은 있으나 `-n` 같은 옵션 차이가 빠졌습니다.
    - `nerdctl inspect`: `-n` 에 따라 컨테이너와 이미지를 찾는 차이가 빠졌습니다.
    - `nerdctl rmi`: 사용 중 이미지의 rmi 거부 절이 이미 있습니다. 확인만 합니다.
    - `nerdctl namespace ls`: 없음. 이 편의 namespace 절이 이미 설명하는지 확인합니다.
    - `nerdctl login <저장소>`: 없음. docker login 절과 함께 적습니다.
    - `nerdctl -n <namespace> version`: 없음. 전용 확인 용법이 이 편에 있는지 확인합니다.
- 이 밖에 둘 명령: `docker build -t <이름:태그> .` 는 이미지 빌드 도구라 [DevOps 명령어 시트](../../../07_devops/docs/cmd/README.md)의 image 분류 후보로 둡니다. `docker compose` 는 [01-04.docker compose](container/01-04.docker%20compose.md) 편으로 작성을 마쳤습니다.



## k8s — 클러스터 조작

> 클러스터의 리소스를 보고, 고치고, 파드 안에서 원인을 찾는 도구입니다. 후보는 `kubectl`·`kubectl debug`·`oc`·`kubectx`·`kubens`·`stern` 입니다.

리소스가 어떻게 동작하는지는 [docs/kubernetes](../kubernetes/README.md)의 노트와 책 정독 노트가 맡습니다. 아래 세 편은 시트 형식은 아니지만 `kubectl` 사용법을 주제로 삼은 노트라서 함께 가리킵니다.

| 문서 | 다루는 명령 | 이런 때 찾습니다 |
|------|------------|----------------|
| [kubectl 출력 형식](../kubernetes/api/02-01.kubectl%20%EC%B6%9C%EB%A0%A5%20%ED%98%95%EC%8B%9D.md) | `kubectl get -o` | 기본 표·`-o wide`·`-o yaml`·`-o json` 가운데 목적에 맞는 출력 형식을 고를 때 |
| [JSONPath·kubectl 고급 조회](../kubernetes/api/02-02.JSONPath%C2%B7kubectl%20%EA%B3%A0%EA%B8%89%20%EC%A1%B0%ED%9A%8C.md) | `kubectl get -o jsonpath` | 필요한 필드만 뽑아 점검 루틴이나 스크립트에 넣을 때 |
| [kubeconfig·여러 클러스터 접근](../kubernetes/api/01-01.kubeconfig%C2%B7%EC%97%AC%EB%9F%AC%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%A0%91%EA%B7%BC.md) | `kubectl config` | context 를 바꾸거나 kubeconfig 파일 여럿을 합쳐 쓸 때. `kubectx`·`kubens` 도 여기서 다룹니다 |



## 관련 문서

- [08_cloud/docs](../README.md) — 공식 문서 정독 노트의 지도
- [DevOps 명령어 시트](../../../07_devops/docs/cmd/README.md) — 이미지 빌드, 매니페스트, GitOps, CI 도구의 시트
- [리눅스 명령어 시트](../../../02_os/docs/cmd/README.md) — 운영체제 명령의 시트와 시트 작성 형식
- [쿠버네티스 로드맵](../../k8s-keywords.md) — kubectl 기본 조회·고급 조회·`kubectl debug` 가 놓인 단계
