---
title: DevOps 개발 키워드
tags: [keywords, devops, ci-cd, jenkins, gitops, argocd, helm, kustomize, iac, terraform]
status: draft
source:
  - ../07_devops/README.md
related:
  - ../README.md
  - ../08_cloud/k8s-keywords.md
  - ../06_observability/observability-keywords.md
  - ../10_AI/ai-keywords.md
  - ../09_spring/spring-keywords.md
updated: 2026-12-22
---

# DevOps 개발 키워드
---

> DevOps 개발 키워드 표. 문서를 쓸 때 참고합니다.



## 1단계 · 전달 모델

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 배포 단위 · 서버 배포와 로컬의 한계 | 필수 | [앱 배포 방법](../07_devops/book/fdsd_fundamentals-devops/01-01.How%20to%20Deploy%20Your%20App.md) | Fundamentals of DevOps and Software Delivery 1장 |
| 버전 관리 · 변경 추적 · Git | 필수 | [코드 버전 관리와 빌드](../07_devops/book/fdsd_fundamentals-devops/04-01.How%20to%20Version%20Build%20and%20Test%20Your%20Code.md), [git 덮어쓰기와 복구](../07_devops/docs/git/01-01.git%20덮어쓰기와%20복구.md) | Fundamentals of DevOps and Software Delivery 4장 · DevOps Tools for Java Developers 2장 |
| 브랜치 전략 · trunk-based development · 짧은 브랜치 수명 · GitHub Flow | 필수 | [Trunk-Based Development·GitHub Flow](docs/git/02-01.Trunk-Based%20Development·GitHub%20Flow.md) | Software Engineering at Google 16장 |
| 다른 저장소 코드 끌어오기 — submodule 과 subtree 의 차이 | 선택 |  |  |
| 커밋 옮기기 — cherry-pick 이 diff 를 적용하는 원리와 충돌 | 선택 |  |  |
| 지속적 전달(CD) vs 지속적 배포 · 빌드 사이클 5단계 | 필수 | [CI/CD 기초 패턴](../07_devops/book/cicd_cicd-patterns/01-01.Foundations%20of%20CICD%20Design%20Patterns.md) | Software Engineering at Google 24장 |
| 배포 모델 — Push 모델 vs Pull 모델(GitOps) | 필수 | [CI/CD 기초 패턴](../07_devops/book/cicd_cicd-patterns/01-01.Foundations%20of%20CICD%20Design%20Patterns.md) | CI/CD Design Patterns 1장 |
| 배포 환경 분리 — dev · stage · prod 다중 환경 격리 | 추천 | [다중 환경과 분할](../07_devops/book/fdsd_fundamentals-devops/06-01.How%20to%20Work%20with%20Multiple%20Teams%20and%20Environments.md) | Fundamentals of DevOps and Software Delivery 6장 |
| SDLC(소프트웨어 전달 수명주기) — 단계별 품질·보안 게이트 통합 | 추천 | [Trunk-Based Development·GitHub Flow](docs/git/02-01.Trunk-Based%20Development·GitHub%20Flow.md) · [같은 digest 로 환경 승격](docs/artifact/registry/01-02.같은%20digest%20로%20환경%20승격.md) · [배포 후 검증·smoke·E2E 게이트](docs/gitops/01-06.배포%20후%20검증·smoke·E2E%20게이트.md) · [변경 관리](docs/governance/변경%20관리.md) | |
| DORA 4대 지표 — 배포 빈도 · 리드 타임 · 변경 실패율 · MTTR | 추천 | [플랫폼 성과 지표·MVP](docs/platform/01-03.플랫폼%20성과%20지표·MVP.md#dora-전달-속도와-안정성-지표) · [DORA와 비즈니스 정렬](../07_devops/book/cicd_cicd-patterns/04-01.Business%20Outcome%20Alignment%20with%20CICD.md) | CI/CD Design Patterns 4장 |
| DevOps · SRE · 플랫폼 엔지니어링의 역할 나눔 — 협업과 자동화 · 신뢰성 목표 · 개발자 생산성 | 추천 | [DevOps·SRE·플랫폼 엔지니어링](docs/platform/01-01.DevOps·SRE·플랫폼%20엔지니어링.md) | Site Reliability Engineering 1장 |
| 추상화의 진화 — 플랫폼 엔지니어링과 IDP | 선택 | [IDP·셀프서비스·Golden Path](docs/platform/01-02.IDP·셀프서비스·Golden%20Path.md) · [DevOps의 미래](../07_devops/book/fdsd_fundamentals-devops/11-01.The%20Future%20of%20DevOps%20and%20Software%20Delivery.md) | Fundamentals of DevOps and Software Delivery 11장 |



## 2단계 · CI 파이프라인

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| CI 파이프라인 원칙 · 빠른 피드백 루프 | 필수 | [Jenkins 제어 범위](../07_devops/docs/jenkins/01-01.Controller%C2%B7Agent%C2%B7Executor%20%EC%99%80%20JENKINS_HOME.md) · [CI/CD 설정](../07_devops/book/fdsd_fundamentals-devops/05-01.How%20to%20Set%20Up%20CI%20CD.md) | Learning Continuous Integration with Jenkins 1장 · Software Engineering at Google 23장 |
| 빌드 요청에서 실행까지 — 트리거 · 큐 · 익스큐터 배정 | 필수 | [Queue 상태 전이 — Executor 로 가는 길](../07_devops/docs/jenkins/02-02.Queue%20%EC%83%81%ED%83%9C%20%EC%A0%84%EC%9D%B4%20%E2%80%94%20Executor%20%EB%A1%9C%20%EA%B0%80%EB%8A%94%20%EA%B8%B8.md) | Learning Continuous Integration with Jenkins 2장 |
| 저장소 Webhook 연동 — GitLab 이 연속 네 번 전송에 실패한 webhook 을 자동으로 비활성화하는 조건과 다시 켜는 방법 · 한 번의 push 가 바꾸는 브랜치·태그가 한도(기본 3개)를 넘으면 webhook 이 호출되지 않는 경우 | 선택 | [Webhook 연동과 머지 게이트](./docs/jenkins/03-04.GitLab%20연동·이미지%20등록%20파이프라인%20설계.md) | [GitLab Webhooks](https://docs.gitlab.com/user/project/integrations/webhooks/) |
| 사설망 CI 트리거 `pollSCM` 과 동시 빌드 직렬화 `disableConcurrentBuilds` | 추천 | [REST API 로 빌드를 부르고 추적하기](docs/jenkins/08-01.REST%20API%20%EB%A1%9C%20%EB%B9%8C%EB%93%9C%EB%A5%BC%20%EB%B6%80%EB%A5%B4%EA%B3%A0%20%EC%B6%94%EC%A0%81%ED%95%98%EA%B8%B0.md) | |
| 코드로 파이프라인 정의하기 — Scripted vs Declarative | 필수 | [파이프라인 정의](../07_devops/docs/jenkins/03-01.Pipeline%20as%20Code%20%EC%99%80%20Declarative%20%ED%8F%89%EA%B0%80%20%EA%B7%9C%EC%B9%99.md) · [PaC 유형](../07_devops/book/cicd_cicd-patterns/02-01.Types%20of%20CICD%20Design%20Patterns%20and%20Components.md) | Learning Continuous Integration with Jenkins 6·8장 |
| Declarative Pipeline 핵심 구조 — pipeline · agent · stages · steps · post | 필수 | [Declarative Pipeline 핵심 구조](../07_devops/docs/jenkins/03-01.Pipeline%20as%20Code%20%EC%99%80%20Declarative%20%ED%8F%89%EA%B0%80%20%EA%B7%9C%EC%B9%99.md) | Learning Continuous Integration with Jenkins 9장 |
| 파이프라인 패턴 — 병렬 실행 · 조건부 실행(when) · 환경변수 | 필수 | [Pipeline 패턴](../07_devops/docs/jenkins/03-02.%EB%B3%91%EB%A0%AC%C2%B7%EC%8A%B9%EC%9D%B8%C2%B7%EC%9E%AC%EC%8B%9C%EB%8F%84%C2%B7%EC%8B%A4%ED%96%89%EA%B8%B0%20%EC%A0%90%EC%9C%A0.md) · [구조 패턴](../07_devops/book/cicd_cicd-patterns/05-01.Exploring%20Structural%20CICD%20Design%20Patterns.md) | Learning Continuous Integration with Jenkins 9장 |
| 실패 대응과 셸 실행 위생 — retry · timeout · sh step 위생 | 추천 | [병렬·승인·재시도·실행기 점유](../07_devops/docs/jenkins/03-02.%EB%B3%91%EB%A0%AC%C2%B7%EC%8A%B9%EC%9D%B8%C2%B7%EC%9E%AC%EC%8B%9C%EB%8F%84%C2%B7%EC%8B%A4%ED%96%89%EA%B8%B0%20%EC%A0%90%EC%9C%A0.md) · [sh step 이 실패를 삼키는 이유](../07_devops/docs/jenkins/03-03.sh%20step%20%EC%9D%B4%20%EC%8B%A4%ED%8C%A8%EB%A5%BC%20%EC%82%BC%ED%82%A4%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md) | Software Engineering at Google 18장 |
| 실행환경으로서의 Agent — 컨트롤러와 에이전트 분리 | 필수 | [실행환경 Agent](../07_devops/docs/jenkins/01-01.Controller%C2%B7Agent%C2%B7Executor%20%EC%99%80%20JENKINS_HOME.md) | Learning Continuous Integration with Jenkins 5장 |
| Docker with Pipeline — 컨테이너 기반 빌드 격리 | 필수 | [컨테이너 빌드와 이미지 등록](./docs/jenkins/03-04.GitLab%20연동·이미지%20등록%20파이프라인%20설계.md) | DevOps Tools for Java Developers 5장 |
| Kubernetes Jenkins — 동적 Pod 에이전트 프로비저닝 | 추천 | [K8s 위 Jenkins·동적 Pod](../07_devops/docs/jenkins/07-01.K8s%20%EC%9C%84%20Jenkins%C2%B7%EB%8F%99%EC%A0%81%20Pod.md) |  |
| inbound agent 연결 — JNLP(TCP 포트)와 WebSocket(HTTP(S)) 중 고르기 · 연결이 끊길 때 볼 곳 | 추천 | [Agent 연결 방식](docs/jenkins/01-02.Agent%20%EC%97%B0%EA%B2%B0%C2%B7%EA%B8%B0%EB%8F%99%EA%B3%BC%20JVM%20%EB%91%90%20%EA%B2%B9.md#1-agentcontroller-%EC%97%B0%EA%B2%B0) · [동적 Pod 의 Controller 역연결](docs/jenkins/07-01.K8s%20%EC%9C%84%20Jenkins%C2%B7%EB%8F%99%EC%A0%81%20Pod.md#3-%EB%8F%99%EC%A0%81-pod-agent-%EC%83%9D%EC%84%B1-%ED%9D%90%EB%A6%84) | [Managing Nodes](https://www.jenkins.io/doc/book/managing/nodes/) |
| GitHub Actions 와 runner 종류 — hosted · self-hosted · ephemeral | 선택 | [CI/CD 설정](../07_devops/book/fdsd_fundamentals-devops/05-01.How%20to%20Set%20Up%20CI%20CD.md) · [일회용 러너와 DooD·DinD 위험](../07_devops/docs/artifact/container/01-04.%EB%8D%B0%EB%AA%AC%20%EC%97%86%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EB%93%B1%EC%9E%A5%20%EB%B0%B0%EA%B2%BD.md) | Fundamentals of DevOps and Software Delivery 5장 |
| Pipeline 내구성과 재기동 — CpsFlowExecution 영속화 | 추천 | [Pipeline 내구성과 재기동](../07_devops/docs/jenkins/04-01.%EC%9E%AC%EA%B8%B0%EB%8F%99%EC%9D%84%20%EA%B2%AC%EB%94%94%EB%8A%94%20Pipeline.md) | Learning Continuous Integration with Jenkins 2장 |
| 공유 라이브러리(Shared Library) — vars 와 src 로 파이프라인 재사용 | 추천 | [공유 라이브러리](../07_devops/docs/jenkins/05-02.Shared%20Library.md) | Learning Continuous Integration with Jenkins 12장 |
| Multibranch Pipeline — branch-source 기반 PR 자동 빌드 | 추천 | [Multibranch 와 운영 비용](../07_devops/docs/jenkins/03-02.%EB%B3%91%EB%A0%AC%C2%B7%EC%8A%B9%EC%9D%B8%C2%B7%EC%9E%AC%EC%8B%9C%EB%8F%84%C2%B7%EC%8B%A4%ED%96%89%EA%B8%B0%20%EC%A0%90%EC%9C%A0.md#5-multibranch-%EC%99%80-%EC%9A%B4%EC%98%81-%EB%B9%84%EC%9A%A9) | Learning Continuous Integration with Jenkins 12장 |
| 머지 게이트 — branch protection · required status checks 로 실패한 PR 병합 차단 | 필수 | [Webhook 연동과 머지 게이트](./docs/jenkins/03-04.GitLab%20연동·이미지%20등록%20파이프라인%20설계.md) |  |
| 로컬 검사와 비밀정보 탐지 — pre-commit hook · Gitleaks · CI 재검사 | 추천 | [pre-commit·Gitleaks·CI 시크릿 탐지](docs/git/03-01.pre-commit·Gitleaks·CI%20시크릿%20탐지.md) | [Gitleaks](https://github.com/gitleaks/gitleaks) |
| 정적 분석과 결함 탐지 — 버그 · 취약점 · 코드 스멜 | 필수 | [정적 분석이 푸는 결함](../07_devops/docs/sonarqube/01-01.%EC%A0%95%EC%A0%81%20%EB%B6%84%EC%84%9D%EC%9D%B4%20%ED%91%B8%EB%8A%94%20%EA%B2%B0%ED%95%A8.md) | Software Engineering at Google 20장 |
| Clean as You Code — 신규 코드 중심 품질 관리 | 추천 | [Clean as You Code](../07_devops/docs/sonarqube/01-03.Clean%20as%20You%20Code%C2%B7MQR.md) |  |
| SonarQube Quality Gate — 임계치 판정과 빌드 게이트 | 필수 | [Quality Gate](../07_devops/docs/sonarqube/02-04.Quality%20Gate.md) · [Jenkins 연계](../07_devops/docs/sonarqube/04-01.Jenkins%20%EC%97%B0%EA%B3%84.md) | CI/CD Design Patterns 7장 |
| 정적 분석 결과와 커밋 해시 일치 — 분석이 읽은 브랜치·해시가 배포 대상과 다르면 결과가 어긋나는 경우 | 추천 | | |
| 클러스터 안 CI 도구 — Jenkins · SonarQube · Harbor | 선택 | [Jenkins on K8s](../_archive/08_cloud/kubernetes/11_devtools/11-01.Jenkins%20on%20K8s.md) · [Harbor](../_archive/08_cloud/kubernetes/11_devtools/11-04.Harbor.md) |  |
| 파이프라인 행위·생성 디자인 패턴 — Observer · Strategy · Builder | 선택 | [행위 디자인 패턴](../07_devops/book/cicd_cicd-patterns/07-01.Understanding%20Behavioral%20Design%20Patterns%20for%20CICD.md) · [생성 디자인 패턴](../07_devops/book/cicd_cicd-patterns/09-01.Applying%20Creational%20CICD%20Design%20Patterns.md) | CI/CD Design Patterns 7·9장 |
| Jenkins REST API — 빌드 트리거 · 큐 및 실행기 원격 제어 | 선택 | [Jenkins API](../07_devops/docs/jenkins/08-01.REST%20API%20로%20빌드를%20부르고%20추적하기.md) |  |
| Jenkins 내부 엔진 — Stapler 라우팅 · Queue 스케줄링 | 선택 | [Jenkins 엔진](../07_devops/docs/jenkins/README.md) |  |
| GitLab 내부 아키텍처 — NGINX·Workhorse·Puma·Sidekiq·Gitaly·GitLab Shell·PostgreSQL·Redis 요청 경로와 상태 저장 위치 | 추천 | [GitLab 구성 요소와 요청 경로](docs/gitlab/01-01.GitLab%20구성%20요소와%20요청%20경로.md) | [GitLab Architecture](https://docs.gitlab.com/development/architecture/) |
| GitLab Omnibus 설정·확장 서비스·HA 분리 — `gitlab.rb`·`reconfigure`·`runit` · Registry·Runner·Pages·KAS·MailRoom·Geo · Praefect·Patroni·PgBouncer·Consul·Exporter | 선택 | | [GitLab Reference Architectures](https://docs.gitlab.com/administration/reference_architectures/) |



## 3단계 · 산출물

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 컨테이너 실행과 점검 — `docker run` · `logs` · `exec` · `inspect` · 포트 · 볼륨 · 네트워크 · containerd 용 CLI 인 nerdctl | 필수 | [docker 와 nerdctl 차이](docs/artifact/container/03-05.docker%20%EC%99%80%20nerdctl%20%EC%9D%98%20%EC%B0%A8%EC%9D%B4.md), [nerdctl 시트](../08_cloud/docs/cmd/container/03-01.nerdctl.md) | DevOps Tools for Java Developers 3장 |
| Docker Compose — 여러 컨테이너를 한 파일로 띄우는 로컬 환경 | 추천 | [docker compose](../08_cloud/docs/cmd/container/01-04.docker%20compose.md) | [Compose 공식 문서](https://docs.docker.com/compose/) |
| 빌드 도구 선택과 컨테이너화 — Gradle · Maven · npm | 필수 | [빌드 도구](docs/gradle/01-01.%EB%B9%8C%EB%93%9C%20%EB%8F%84%EA%B5%AC.md) · [패키징·배포·CI](docs/gradle/05-01.%ED%8C%A8%ED%82%A4%EC%A7%95%C2%B7%EB%B0%B0%ED%8F%AC%C2%B7CI.md) · [Gradle 문서](docs/gradle/README.md) | DevOps Tools for Java Developers 6장 |
| 컨테이너 이미지 빌드 — multi-stage · BuildKit · Kaniko | 필수 | [이미지 빌더 종류·선택](../07_devops/docs/artifact/container/01-03.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%B9%8C%EB%8D%94%20%EC%A2%85%EB%A5%98%C2%B7%EC%84%A0%ED%83%9D.md) · [layer 변경분·whiteout](../07_devops/docs/artifact/container/03-02.layer%20%EB%B3%80%EA%B2%BD%EB%B6%84%C2%B7whiteout.md) | Container Security 6장 · DevOps Tools for Java Developers 3장 |
| 빌드 캐시 두 종류 — 의존성 캐시와 Docker 레이어 캐시 | 추천 | [빌드 캐시·원격 레지스트리·PV 관리](./docs/artifact/container/01-05.빌드%20캐시·원격%20레지스트리·PV%20관리.md) · [저장소와 캐시](docs/gradle/03-01.%EC%A0%80%EC%9E%A5%EC%86%8C%EC%99%80%20%EC%BA%90%EC%8B%9C.md) · [Build Cache 심화](docs/gradle/04-02.Build%20Cache%20%EC%8B%AC%ED%99%94.md) |  |
| 이미지 layer 재현성 — `COPY` 캐시 판정은 `mtime` 을 빼고 layer tar 는 `mtime` 을 담는다 · `SOURCE_DATE_EPOCH` · `rewrite-timestamp` | 추천 | [같은 파일을 다시 빌드할 때의 digest](../07_devops/docs/artifact/container/03-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B5%AC%EC%A1%B0%C2%B7digest.md#%EA%B0%99%EC%9D%80-%ED%8C%8C%EC%9D%BC%EC%9D%84-%EB%8B%A4%EC%8B%9C-%EB%B9%8C%EB%93%9C%ED%95%A0-%EB%95%8C%EC%9D%98-digest) | [BuildKit 재현 빌드](https://github.com/moby/buildkit/blob/v0.33.1/docs/build-repro.md) |
| tag 와 digest — 태그 가변성 한계와 sha256 불변 참조 | 필수 | [이미지 구조·digest](../07_devops/docs/artifact/container/03-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B5%AC%EC%A1%B0%C2%B7digest.md) | Container Security 6장 |
| Build Once, Deploy Many — 같은 digest 를 staging 에서 prod 로 승격 · 환경마다 다른 값은 이미지에 굽지 않고 배포 단계에서 환경변수로 주입 | 필수 | [같은 digest 로 환경 승격](docs/artifact/registry/01-02.같은%20digest%20로%20환경%20승격.md) | [The Twelve-Factor App — Config](https://12factor.net/config) |
| 아티팩트 관리 기초 — 바이너리 격리 · hosted · proxy · group | 필수 | [아티팩트 관리 기초](../07_devops/03_Nexus/01-01.%EC%95%84%ED%8B%B0%ED%8C%A9%ED%8A%B8%20%EA%B4%80%EB%A6%AC%EC%9D%98%20%EA%B8%B0%EC%B4%88.md) · [리포지토리 포맷](../07_devops/03_Nexus/02-01.%EB%A6%AC%ED%8F%AC%EC%A7%80%ED%86%A0%EB%A6%AC%20%ED%8F%AC%EB%A7%B7%EA%B3%BC%20%EA%B5%AC%EC%84%B1.md) | DevOps Tools for Java Developers 6장 |
| 사설 Docker 레지스트리 운영 — Nexus Docker Registry · `insecure-registries` · 사설 CA 등록 | 추천 | [레지스트리 통신·오프라인 반입](docs/artifact/container/03-03.%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%20%ED%86%B5%EC%8B%A0%C2%B7%EC%98%A4%ED%94%84%EB%9D%BC%EC%9D%B8%20%EB%B0%98%EC%9E%85.md) · [Docker Registry Nexus](../07_devops/03_Nexus/04-02.Docker%20Registry%EB%A1%9C%EC%84%9C%EC%9D%98%20Nexus.md) |  |
| 클라우드 네이티브 레지스트리 — Harbor 프로젝트 격리와 복제 · 클라우드 관리형인 AWS ECR | 추천 | [Harbor](../_archive/08_cloud/kubernetes/11_devtools/11-04.Harbor.md) |  |
| 엔터프라이즈 산출물 관리 — Artifactory 와 build-info 추적 | 선택 |  | DevOps Tools for Java Developers 6장 |
| 객체 스토리지 산출물 보관 — MinIO 아티팩트 레지스트리 | 선택 |  |  |
| 저장소 용량 소진과 보관 정책 — 디스크가 차서 artifact 저장이 막히기 전에 Nexus cleanup policy 와 blob store compact 로 정리하기 | 추천 | [정리 정책과 스토리지 관리](../07_devops/03_Nexus/05-01.%EC%A0%95%EB%A6%AC%20%EC%A0%95%EC%B1%85%EA%B3%BC%20%EC%8A%A4%ED%86%A0%EB%A6%AC%EC%A7%80%20%EA%B4%80%EB%A6%AC.md) · [디스크 90% 긴급 대응](../07_devops/03_Nexus/05-01.%EC%A0%95%EB%A6%AC%20%EC%A0%95%EC%B1%85%EA%B3%BC%20%EC%8A%A4%ED%86%A0%EB%A6%AC%EC%A7%80%20%EA%B4%80%EB%A6%AC.md#10-%EB%94%94%EC%8A%A4%ED%81%AC-90-%EA%B8%B4%EA%B8%89-%EB%8C%80%EC%9D%91) | [Nexus Cleanup Policies](https://help.sonatype.com/en/cleanup-policies.html) |
| 릴리스 파일 체크섬 — `SHA256SUMS` 로 내려받은 바이너리의 무결성 대조 | 추천 | | |



## 4단계 · 패키징

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Helm 차트 구조 · Chart.yaml · values.yaml · 환경별 `values` 계층 병합(`-f`) · 템플릿 렌더링 | 필수 | [Helm 차트 작성](docs/helm/02-01.Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9E%91%EC%84%B1.md) | [Helm 공식 문서](https://helm.sh/docs/) |
| Helm 릴리스 생애주기 · 롤백 · 의존성 관리 · 라이프사이클 훅 | 추천 | [Helm 릴리스 운영](docs/helm/01-02.Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md) · [Helm Hook](docs/helm/03-01.Helm%20Hook.md) | [Helm 공식 문서](https://helm.sh/docs/) |
| Helm 값 검증 — `required` · `fail` 로 렌더링 단계에서 실패시키기 | 추천 | [Helm 템플릿 값 검증](docs/helm/02-02.Helm%20%ED%85%9C%ED%94%8C%EB%A6%BF%20%EA%B0%92%20%EA%B2%80%EC%A6%9D.md#1-requiredfail-값-검증) | [Helm 차트 팁](https://helm.sh/docs/howto/charts_tips_and_tricks/) |
| Helm 설정 변경 시 파드 롤링 — Deployment 의 `checksum/config`·`checksum/secret` annotation · 저장소→소비자 의존 순서 재기동 | 추천 | [Helm 차트 작성](docs/helm/02-01.Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9E%91%EC%84%B1.md#6-configmap-변경과-파드-롤링) | Kubernetes Best Practices 4장 · [Helm 차트 팁](https://helm.sh/docs/howto/charts_tips_and_tricks/) |
| Helm `helm.sh/resource-policy: keep` — 삭제·롤백에서 리소스 남기기 | 선택 | [Helm 릴리스 운영](docs/helm/01-02.Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md#8-%EC%A7%80%EC%9A%B0%EA%B8%B0%EC%99%80-%EB%82%A8%EB%8A%94-%EA%B2%83) | [Helm 차트 팁](https://helm.sh/docs/howto/charts_tips_and_tricks/) |
| Helm `.Files.Get` — 차트 안 파일 읽기 | 선택 | [Helm 템플릿 값 검증](docs/helm/02-02.Helm%20%ED%85%9C%ED%94%8C%EB%A6%BF%20%EA%B0%92%20%EA%B2%80%EC%A6%9D.md#3-files-%EB%A1%9C-%EC%B0%A8%ED%8A%B8-%EC%95%88-%ED%8C%8C%EC%9D%BC-%EC%9D%BD%EA%B8%B0) | [Accessing Files](https://helm.sh/docs/chart_template_guide/accessing_files/) |
| `helm upgrade --reset-then-reuse-values` · `--reuse-values` 와의 갈림 | 추천 | [Helm values와 렌더 검증](docs/helm/01-03.Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md#6-%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C-values-%EC%9C%A0%EC%A7%80%EC%99%80-%EC%B4%88%EA%B8%B0%ED%99%94) | [helm upgrade](https://helm.sh/docs/helm/helm_upgrade/) |
| Helm 렌더 결과 테스트 — `helm template` + 셸·단위 테스트로 RBAC·매니페스트 고정 · helm-unittest | 추천 | [Helm 렌더 테스트](docs/helm/02-03.Helm%20%EB%A0%8C%EB%8D%94%20%ED%85%8C%EC%8A%A4%ED%8A%B8.md) | [helm template](https://helm.sh/docs/helm/helm_template/) · [helm-unittest](https://github.com/helm-unittest/helm-unittest) |
| Helm 드리프트 진단 — 차트 렌더 · 릴리스 기록 · 라이브 상태 비교 · `helm get manifest` · `kubectl diff` 가 놓치는 추가 필드 · `managedFields` | 추천 | [Helm 드리프트 진단·상태 비교](docs/helm/03-03.Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%C2%B7%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md) | [helm get](https://helm.sh/docs/helm/helm_get/) · [kubectl diff](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_diff/) |
| Kustomize 오버레이 · base 와 overlays · 리소스 패치 | 필수 | [Kustomize](docs/kustomize/Kustomize.md) | [Kustomize 공식 문서](https://kubectl.docs.kubernetes.io/) |
| Helm · Kustomize | 추천 | [Helm 아키텍처·도구 선택](docs/helm/01-01.Helm%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7%EB%8F%84%EA%B5%AC%20%EC%84%A0%ED%83%9D.md) · [Kustomize](docs/kustomize/Kustomize.md#4-helm과의-관계) |  |
| Helmfile — 여러 Helm 릴리스를 파일 하나로 선언 | 추천 | [Helmfile](../07_devops/docs/helm/03-04.Helmfile.md) | [Helmfile](https://helmfile.readthedocs.io/) |
| 배포된 Java 서비스에 JVM 옵션 주입 — `JAVA_TOOL_OPTIONS`·`JDK_JAVA_OPTIONS`·Helm values·배포 스크립트·Jenkins 노드·이미지 교체와 임시 완화 옵션 걷기 | 추천 | [JVM 옵션을 배포 경로마다 넣는 법](../01_language/docs/jvm/01-02.JVM%20%EC%98%B5%EC%85%98%EC%9D%84%20%EB%B0%B0%ED%8F%AC%20%EA%B2%BD%EB%A1%9C%EB%A7%88%EB%8B%A4%20%EB%84%A3%EB%8A%94%20%EB%B2%95.md) | [java 명령](https://docs.oracle.com/en/java/javase/21/docs/specs/man/java.html) · [JVM TI](https://docs.oracle.com/en/java/javase/21/docs/specs/jvmti.html) |
| Jenkins 플러그인 이미지 굽기 — `jenkins-plugin-manager` 해석 · `ref/plugins` 복사 규칙(PVC 의 기존 플러그인이 이김) | 추천 | [플러그인 세트를 이미지에 굽기](docs/jenkins/07-06.%EC%BD%94%EC%96%B4%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%C2%B7%ED%94%8C%EB%9F%AC%EA%B7%B8%EC%9D%B8%20%EC%84%B8%ED%8A%B8%C2%B7%EB%A1%A4%EB%B0%B1.md#2-%ED%94%8C%EB%9F%AC%EA%B7%B8%EC%9D%B8-%EC%84%B8%ED%8A%B8%EB%A5%BC-%EC%9D%B4%EB%AF%B8%EC%A7%80%EC%97%90-%EA%B5%BD%EA%B8%B0) | [Managing Plugins](https://www.jenkins.io/doc/book/managing/plugins/) |
| Helm CRD 생명주기 관리 — crds/ 제약 · templates/ 함정 · 4대 배포 패턴 · 스키마 버전 전환 | 추천 | [Helm CRD 생명주기 관리](docs/helm/04-01.Helm%20CRD%20%EC%83%9D%EB%AA%85%EC%A3%BC%EA%B8%B0%20%EA%B4%80%EB%A6%AC.md) | [Helm CRD 모범 사례](https://helm.sh/docs/chart_best_practices/custom_resource_definitions/) |
| Helm 보안·시크릿·차트 서명 — 릴리스 Secret 이중 노출 · SOPS/ESO 경계 · Provenance/Cosign · CI 최소 RBAC | 추천 | [Helm 보안·시크릿·차트 서명](docs/helm/04-02.Helm%20%EB%B3%B4%EC%95%88%C2%B7%EC%8B%9C%ED%81%AC%EB%A6%BF%C2%B7%EC%B0%A8%ED%8A%B8%20%EC%84%9C%EB%AA%85.md) | [Helm Provenance](https://helm.sh/docs/topics/provenance/) |
| Helm 리소스 편입·마이그레이션 — Adopt(--take-ownership) · 불변 필드 우회(--cascade=orphan) · helm-mapkubeapis · 1MiB 대응 | 추천 | [Helm 리소스 편입·마이그레이션](docs/helm/04-03.Helm%20%EB%A6%AC%EC%86%8C%EC%8A%A4%20%ED%8E%B8%EC%9E%85%C2%B7%EB%A7%88%EC%9D%B4%EA%B7%B8%EB%A0%88%EC%9D%B4%EC%85%98.md) | [Helm 공식 문서](https://helm.sh/docs/) |



## 5단계 · GitOps

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| GitOps 원칙과 아키텍처 — 선언적 상태 · 풀 기반 동기화 루프 | 필수 | [ArgoCD와 GitOps 기초](book/argocd-up-and-running/01-01.Argo%20CD%20%EA%B0%80%20%ED%91%B8%EB%8A%94%20%EB%AC%B8%EC%A0%9C%20%E2%80%94%20GitOps%20%EC%9B%90%EC%B9%99%EA%B3%BC%20Argo%20%EC%83%9D%ED%83%9C%EA%B3%84.md) · [ArgoCD 설치와 아키텍처](book/argocd-up-and-running/02-01.Argo%20CD%20%EC%84%A4%EC%B9%98%ED%95%98%EA%B8%B0%20%E2%80%94%20%EA%B5%AC%EC%84%B1%20%EC%9A%94%EC%86%8C%C2%B7%EC%84%A4%EC%B9%98%20%EC%9C%A0%ED%98%95%C2%B7%EB%A7%A4%EB%8B%88%ED%8E%98%EC%8A%A4%ED%8A%B8%EC%99%80%20Helm.md) | Kubernetes Best Practices 18장 |
| ArgoCD 접근과 선언적 설정 — GitOps 로 ArgoCD 자체 관리 | 추천 | [선언적 설정](book/argocd-up-and-running/03-01.Argo%20CD%20%EC%99%80%20%EC%83%81%ED%98%B8%EC%9E%91%EC%9A%A9%ED%95%98%EA%B8%B0%20%E2%80%94%20UI%C2%B7CLI%C2%B7REST%20API%20%EC%99%80%20%EC%84%A0%EC%96%B8%EC%A0%81%20%EA%B5%AC%EC%84%B1.md) | [ArgoCD 공식 문서](https://argo-cd.readthedocs.io/) |
| Application CRD — 배포 소스(Git)와 목적지(Cluster) 관리 | 필수 | [Application 관리](book/argocd-up-and-running/04-01.Application%20%EA%B4%80%EB%A6%AC%ED%95%98%EA%B8%B0%20%E2%80%94%20%EC%86%8C%EC%8A%A4%C2%B7%EB%8C%80%EC%83%81%C2%B7Helm%C2%B7Kustomize%20%EC%99%80%20%EC%82%AD%EC%A0%9C%C2%B7finalizer.md) | DevOps Tools for Java Developers 8장 |
| Sync 전략과 순서 제어 — automated sync · self-heal · prune · Sync Waves | 필수 | [Sync 전략](book/argocd-up-and-running/05-01.Application%20%EB%8F%99%EA%B8%B0%ED%99%94%20%E2%80%94%20%EC%9E%90%EB%8F%99%20%EB%8F%99%EA%B8%B0%ED%99%94%C2%B7Sync%20Option%C2%B7Hook%C2%B7Sync%20Wave%20%EC%99%80%20%EC%B0%A8%EC%9D%B4%20%EB%AC%B4%EC%8B%9C.md) | Kubernetes Best Practices 18장 |
| GitOps · ArgoCD · App of Apps · ApplicationSet | 추천 | [ArgoCD 노트](book/argocd-up-and-running/README.md) | Kubernetes Best Practices 18장 |
| 대규모 배포 패턴 — App of Apps 패턴 · ApplicationSet 생성기 | 추천 | [App of Apps와 ApplicationSet](book/argocd-up-and-running/10-01.Application%20%EC%97%AC%EB%9F%BF%EC%9D%84%20%EC%88%9C%EC%84%9C%EB%8C%80%EB%A1%9C%20%E2%80%94%20%ED%97%AC%EC%8A%A4%20%EC%B2%B4%ED%81%AC%C2%B7App-of-Apps%20sync%20wave%C2%B7Progressive%20Sync.md) · [App of Apps와 멀티테넌시](../07_devops/book/aic_ai-infra-claude/07-02.App%20of%20Apps%EC%99%80%20%EB%A9%80%ED%8B%B0%ED%85%8C%EB%84%8C%EC%8B%9C.md) | Kubernetes Best Practices 18장 |
| 멀티테넌시와 권한 격리 — AppProject · 리소스 화이트리스트 | 추천 | [SSO 연결과 RBAC](book/argocd-up-and-running/06-02.SSO%20%EC%97%B0%EA%B2%B0%EA%B3%BC%20RBAC%20%E2%80%94%20Dex%C2%B7%EC%A7%81%EC%A0%91%20OIDC%C2%B7%EC%97%AD%ED%95%A0%EA%B3%BC%20%EC%A0%95%EC%B1%85.md) · [멀티 테넌시](book/argocd-up-and-running/08-01.%EB%A9%80%ED%8B%B0%20%ED%85%8C%EB%84%8C%EC%8B%9C%20%E2%80%94%20%EC%84%A4%EC%B9%98%20%EB%AA%A8%EB%93%9C%EC%99%80%20AppProject%C2%B7%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8%20%EC%97%AD%ED%95%A0.md) | [ArgoCD 공식 문서](https://argo-cd.readthedocs.io/) |
| 멀티클러스터 관리 플랫폼과 GitOps 경계 — Rancher · Argo CD | 추천 | [멀티 클러스터 관리·Rancher·K9s·프록시 접근과 GitOps 전환](../08_cloud/docs/kubernetes/operations/04-01.%EB%A9%80%ED%8B%B0%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EA%B4%80%EB%A6%AC%C2%B7Rancher%C2%B7K9s%C2%B7%ED%94%84%EB%A1%9D%EC%8B%9C%20%EC%A0%91%EA%B7%BC%EA%B3%BC%20GitOps%20%EC%A0%84%ED%99%98.md) | |
| 환경 승격 파이프라인 — 저장소 분리 · staging→prod 승격 | 필수 | [환경 승격과 Kargo](docs/gitops/02-01.%ED%99%98%EA%B2%BD%20%EC%8A%B9%EA%B2%A9%EA%B3%BC%20Kargo%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EC%8A%B9%EA%B2%A9%EC%9D%98%20%EC%97%AD%ED%95%A0%20%EB%82%98%EB%88%94.md) · [이미지 반영 — CI Push vs Pull](docs/gitops/02-01.%ED%99%98%EA%B2%BD%20%EC%8A%B9%EA%B2%A9%EA%B3%BC%20Kargo%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EC%8A%B9%EA%B2%A9%EC%9D%98%20%EC%97%AD%ED%95%A0%20%EB%82%98%EB%88%94.md#%EC%9D%B4%EB%AF%B8%EC%A7%80-%EB%B0%98%EC%98%81--ci-push-vs-pull) | Learning Continuous Integration with Jenkins 10·11장 |
| CI-CD 파이프라인 통합 — values 갱신 · ArgoCD 헬스체크 게이트 | 추천 | [푸시 배포의 한계와 ArgoCD](../07_devops/book/aic_ai-infra-claude/03-01.%ED%91%B8%EC%8B%9C%20%EB%B0%B0%ED%8F%AC%EC%9D%98%20%ED%95%9C%EA%B3%84%EC%99%80%20ArgoCD%20GitOps%20%E2%80%94%20%EC%84%A4%EC%B9%98%C2%B7%EC%97%B0%EA%B2%B0%C2%B7%EB%A1%A4%EB%A7%81%C2%B7%EB%A1%A4%EB%B0%B1.md) · [이미지 반영 — CI Push vs Pull](docs/gitops/02-01.%ED%99%98%EA%B2%BD%20%EC%8A%B9%EA%B2%A9%EA%B3%BC%20Kargo%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EC%8A%B9%EA%B2%A9%EC%9D%98%20%EC%97%AD%ED%95%A0%20%EB%82%98%EB%88%94.md#%EC%9D%B4%EB%AF%B8%EC%A7%80-%EB%B0%98%EC%98%81--ci-push-vs-pull) | Learning Continuous Integration with Jenkins 11장 |
| Flux — source · kustomize · helm 컨트롤러와 Argo CD 와의 차이 | 선택 | [Flux v2·Argo CD 비교·Flagger](docs/gitops/03-01.Flux%20v2·Argo%20CD%20비교·Flagger.md) · [Argo CD 가 푸는 문제](book/argocd-up-and-running/01-01.Argo%20CD%20%EA%B0%80%20%ED%91%B8%EB%8A%94%20%EB%AC%B8%EC%A0%9C%20%E2%80%94%20GitOps%20%EC%9B%90%EC%B9%99%EA%B3%BC%20Argo%20%EC%83%9D%ED%83%9C%EA%B3%84.md) | [Flux 공식 문서](https://fluxcd.io/flux/) |
| Image Updater — 컨테이너 레지스트리 새 이미지 감지와 Git 자동 커밋 | 추천 | [Image Updater 설정과 write-back](book/argocd-up-and-running/14-01.GitOps%20%EB%8B%A4%EC%9D%8C%20%EA%B1%B8%EC%9D%8C%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EA%B5%AC%EC%A1%B0%C2%B7Rendered%20Manifests%C2%B7%EC%8A%B9%EA%B2%A9.md#image-updater-%EC%84%A4%EC%A0%95%EA%B3%BC-write-back) · [이미지 반영 — CI Push vs Pull](docs/gitops/02-01.%ED%99%98%EA%B2%BD%20%EC%8A%B9%EA%B2%A9%EA%B3%BC%20Kargo%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EC%8A%B9%EA%B2%A9%EC%9D%98%20%EC%97%AD%ED%95%A0%20%EB%82%98%EB%88%94.md#%EC%9D%B4%EB%AF%B8%EC%A7%80-%EB%B0%98%EC%98%81--ci-push-vs-pull) |  |
| Kargo — 환경 간 승격 오케스트레이션 · Argo CD 는 동기화, Kargo 는 어떤 버전을 언제 다음 환경으로 올릴지 | 추천 | [02-01](docs/gitops/02-01.%ED%99%98%EA%B2%BD%20%EC%8A%B9%EA%B2%A9%EA%B3%BC%20Kargo%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EC%8A%B9%EA%B2%A9%EC%9D%98%20%EC%97%AD%ED%95%A0%20%EB%82%98%EB%88%94.md) · [GitOps 다음 걸음](book/argocd-up-and-running/14-01.GitOps%20%EB%8B%A4%EC%9D%8C%20%EA%B1%B8%EC%9D%8C%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EA%B5%AC%EC%A1%B0%C2%B7Rendered%20Manifests%C2%B7%EC%8A%B9%EA%B2%A9.md) | Argo CD: Up and Running 14장 · [Kargo 공식 문서](https://docs.kargo.io/) |
| Kargo 핵심 개념 — Warehouse(이미지·Git·Helm 차트 소스 감시) · Freight(승격되는 아티팩트 묶음) · Stage(환경 단계와 Git 갱신) | 추천 | [02-02 §1](docs/gitops/02-02.Kargo%20Warehouse%C2%B7Freight%C2%B7Stage%20%E2%80%94%20%EC%86%8C%EC%8A%A4%20%EA%B0%90%EC%8B%9C%EC%97%90%EC%84%9C%20%EC%8A%B9%EA%B2%A9%20%EA%B2%80%EC%A6%9D%EA%B9%8C%EC%A7%80.md#1-warehouse--%EB%AC%B4%EC%97%87%EC%9D%84-%EC%A7%80%EC%BC%9C%EB%B3%B4%EB%82%98)~[§3](docs/gitops/02-02.Kargo%20Warehouse%C2%B7Freight%C2%B7Stage%20%E2%80%94%20%EC%86%8C%EC%8A%A4%20%EA%B0%90%EC%8B%9C%EC%97%90%EC%84%9C%20%EC%8A%B9%EA%B2%A9%20%EA%B2%80%EC%A6%9D%EA%B9%8C%EC%A7%80.md#3-stage--%ED%99%98%EA%B2%BD-%EB%8B%A8%EA%B3%84%EC%99%80-%EC%8A%B9%EA%B2%A9-%EB%8B%A8%EA%B3%84) | [Kargo 공식 문서](https://docs.kargo.io/) |
| Kargo Verification — 승격 뒤 AnalysisTemplate 으로 검증하고 통과하면 다음 Stage 로 넘기기 | 선택 | [02-02 §5](docs/gitops/02-02.Kargo%20Warehouse%C2%B7Freight%C2%B7Stage%20%E2%80%94%20%EC%86%8C%EC%8A%A4%20%EA%B0%90%EC%8B%9C%EC%97%90%EC%84%9C%20%EC%8A%B9%EA%B2%A9%20%EA%B2%80%EC%A6%9D%EA%B9%8C%EC%A7%80.md#5-%EC%8A%B9%EA%B2%A9-%EB%92%A4-verification) | [Kargo 공식 문서](https://docs.kargo.io/) |
| 폐쇄망(air-gapped) 배포 — 미러 레지스트리 · 차트·플러그인 버전 고정 · 업데이트 채널 차단 | 추천 | [폐쇄망 차트·이미지 반입](docs/helm/03-02.Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9D%98%EC%A1%B4%EC%84%B1%EA%B3%BC%20%EC%A0%80%EC%9E%A5%EC%86%8C.md#3-%ED%8F%90%EC%87%84%EB%A7%9D-%ED%99%98%EA%B2%BD-%EC%B0%A8%ED%8A%B8%EC%99%80-%EC%9D%B4%EB%AF%B8%EC%A7%80-%EB%B0%98%EC%9E%85) · [helm-diff 폐쇄망 반입](docs/helm/03-03.Helm%20%EB%93%9C%EB%A6%AC%ED%94%84%ED%8A%B8%20%EC%A7%84%EB%8B%A8%C2%B7%EC%83%81%ED%83%9C%20%EB%B9%84%EA%B5%90.md#6-helm-diff-%EC%99%80-%ED%8F%90%EC%87%84%EB%A7%9D-%EB%B0%98%EC%9E%85) · [폐쇄망에서 helmfile 쓰기](docs/helm/03-04.Helmfile.md#6-%ED%8F%90%EC%87%84%EB%A7%9D%EC%97%90%EC%84%9C-helmfile-%EC%93%B0%EA%B8%B0) | |



## 6단계 · 점진 배포

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| RollingUpdate 의 한계 — 트래픽 분기 불가와 버전 혼재 | 필수 | [Rolling Update의 한계](../07_devops/book/aic_ai-infra-claude/05-01.Rolling%20Update%EC%9D%98%20%ED%95%9C%EA%B3%84%EC%99%80%20Gateway%20API.md) | CI/CD Design Patterns 6장 |
| Blue-Green 배포 — Service / Gateway API 스위칭과 무중단 전환 | 필수 | [Blue-Green 무중단 전환](../07_devops/book/aic_ai-infra-claude/05-02.Blue-Green%20%EB%AC%B4%EC%A4%91%EB%8B%A8%20%EC%A0%84%ED%99%98%EA%B3%BC%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%20%EA%B2%B0%EC%A0%95%20%EA%B8%B0%EB%A1%9D.md) | CI/CD Design Patterns 6·10장 · DevOps Tools for Java Developers 10장 |
| Canary 배포 — 소량 트래픽 점진 이동과 위험 최소화 | 필수 | [점진적 배포 Canary](../07_devops/book/aic_ai-infra-claude/06-02.%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%20Canary%EC%99%80%20claude-context.md) | CI/CD Design Patterns 6·10장 |
| 부분 카나리 — 헤더·쿠키 선검증과 가중치 확대 | 추천 | [Argo CD·Argo Rollouts 역할 나눔](docs/gitops/01-02.Argo%20CD%C2%B7Argo%20Rollouts%20%E2%80%94%20%EB%8F%99%EA%B8%B0%ED%99%94%C2%B7%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%EC%9D%98%20%EC%97%AD%ED%95%A0%20%EB%82%98%EB%88%94.md) | |
| 점진 배포 — canary · blue-green · Argo Rollouts · progressive delivery | 추천 | [배포 전략 비교](docs/gitops/01-01.배포%20전략%20비교%20—%20Rolling·Recreate·Blue-Green·Canary·A-B·Shadow.md) · [Argo CD·Argo Rollouts 역할 나눔](docs/gitops/01-02.Argo%20CD·Argo%20Rollouts%20—%20동기화·점진적%20배포의%20역할%20나눔.md) · [Flagger 점진적 배포](docs/gitops/03-01.Flux%20v2·Argo%20CD%20비교·Flagger.md#4-flagger-점진적-배포-구조) | [Argo Rollouts](https://argo-rollouts.readthedocs.io/) |
| Argo Rollouts — Rollout CRD 와 트래픽 라우팅 연동 | 필수 | [Blue/Green 무중단 전환과 아키텍처 결정 기록](../07_devops/book/aic_ai-infra-claude/05-02.Blue-Green%20%EB%AC%B4%EC%A4%91%EB%8B%A8%20%EC%A0%84%ED%99%98%EA%B3%BC%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%20%EA%B2%B0%EC%A0%95%20%EA%B8%B0%EB%A1%9D.md) | [Argo Rollouts](https://argo-rollouts.readthedocs.io/) |
| AnalysisTemplate — 관측 지표 기반 자동 분석과 실패 시 자동 롤백 | 추천 | [점진적 배포 Canary와 claude-context](../07_devops/book/aic_ai-infra-claude/06-02.%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%20Canary%EC%99%80%20claude-context.md) · [배포 검증·자동 롤백 — Health Check·Analysis](docs/gitops/01-03.%EB%B0%B0%ED%8F%AC%20%EA%B2%80%EC%A6%9D%C2%B7%EC%9E%90%EB%8F%99%20%EB%A1%A4%EB%B0%B1%20%E2%80%94%20Health%20Check%C2%B7Analysis.md) | [Argo Rollouts](https://argo-rollouts.readthedocs.io/) |
| Progressive Delivery — 피처 플래그 · Dark Launch · 비즈니스 분리 | 추천 | [배포 전략 패턴](../07_devops/book/cicd_cicd-patterns/06-01.Deployment%20Strategies%20for%20Structural%20Patterns.md) | DevOps Tools for Java Developers 10장 |
| 배포 후 검증 — smoke test · E2E(Playwright) · 배포 검증 게이트 | 필수 | [배포 후 검증·smoke·E2E 게이트](docs/gitops/01-06.배포%20후%20검증·smoke·E2E%20게이트.md) |  |
| 부하 테스트와 성능 회귀 게이트 — k6 · Open-loop vs Closed-loop · Thresholds · CI/승격 차단 | 추천 | [k6 부하 테스트·성능 회귀 게이트](docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md) | [k6 공식 문서](https://grafana.com/docs/k6/latest/) |
| Expand and Contract — DB 스키마 변경과 버전 공존 · dual write · backfill | 필수 | [배포 순서·Sync Wave·Health 경계](./docs/gitops/01-05.배포%20순서·Sync%20Wave·Health%20경계.md) |  |
| 롤백 메커니즘 구분 — Argo 동기화 · ReplicaSet · Canary 중단 · Git revert · DB 비가역성 | 추천 | [배포 롤백 정책·메커니즘](docs/gitops/01-04.%EB%B0%B0%ED%8F%AC%20%EB%A1%A4%EB%B0%B1%20%EC%A0%95%EC%B1%85%C2%B7%EB%A9%94%EC%BB%A4%EB%8B%88%EC%A6%98.md) | [ArgoCD 공식 문서](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/) |
| 블루-그린 배포 · 카나리 배포 · 프로그레시브 딜리버리·롤아웃 · 트래픽 시프팅 · Traffic Splitting | 선택 | [블루-그린 배포](../07_devops/book/aic_ai-infra-claude/05-02.Blue-Green%20%EB%AC%B4%EC%A4%91%EB%8B%A8%20%EC%A0%84%ED%99%98%EA%B3%BC%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%20%EA%B2%B0%EC%A0%95%20%EA%B8%B0%EB%A1%9D.md) · [카나리 배포](../07_devops/book/aic_ai-infra-claude/06-02.%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%20Canary%EC%99%80%20claude-context.md) · [프로그레시브 딜리버리·롤아웃](../07_devops/book/aic_ai-infra-claude/06-02.%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%20Canary%EC%99%80%20claude-context.md) | |
| 카나리 분석 · 카나리 분석 자동화 · 트래픽 미러링 · 섀도 트래픽 · 트래픽 미러링 검증 · 다크 론치 · 섀도 론치 | 선택 | [배포 검증·자동 롤백 — Health Check·Analysis](docs/gitops/01-03.%EB%B0%B0%ED%8F%AC%20%EA%B2%80%EC%A6%9D%C2%B7%EC%9E%90%EB%8F%99%20%EB%A1%A4%EB%B0%B1%20%E2%80%94%20Health%20Check%C2%B7Analysis.md) · [배포 전략 비교](docs/gitops/01-01.%EB%B0%B0%ED%8F%AC%20%EC%A0%84%EB%9E%B5%20%EB%B9%84%EA%B5%90%20%E2%80%94%20Rolling%C2%B7Recreate%C2%B7Blue-Green%C2%B7Canary%C2%B7A-B%C2%B7Shadow.md) · [트래픽 미러링](../08_cloud/book/istio-in-action/05-01.%EC%9C%84%ED%97%98%EC%97%90%20%EB%85%B8%EC%B6%9C%EB%90%98%EB%8A%94%20%ED%8A%B8%EB%9E%98%ED%94%BD%EC%9D%84%20%EC%A4%84%EC%97%AC%20%EA%B0%80%EB%8A%94%20%EC%88%9C%EC%84%9C.md) | |
| 피처 플래그 기반 롤아웃 · A/B 테스트 인프라 · 실험 플랫폼 | 선택 | [A/B 테스트 인프라](../08_cloud/book/kubernetes-in-action/15-03.rollout%20%EC%A0%9C%EC%96%B4%EC%99%80%20%EB%B0%B0%ED%8F%AC%20%EC%A0%84%EB%9E%B5%20%E2%80%94%20pause%C2%B7faulty%C2%B7rollback%C2%B7%EC%A0%84%EB%9E%B5%205%EC%A2%85.md) | |
| 롤링 업데이트 | 선택 | [롤링 업데이트](../07_devops/book/aic_ai-infra-claude/03-01.%ED%91%B8%EC%8B%9C%20%EB%B0%B0%ED%8F%AC%EC%9D%98%20%ED%95%9C%EA%B3%84%EC%99%80%20ArgoCD%20GitOps%20%E2%80%94%20%EC%84%A4%EC%B9%98%C2%B7%EC%97%B0%EA%B2%B0%C2%B7%EB%A1%A4%EB%A7%81%C2%B7%EB%A1%A4%EB%B0%B1.md) | |



## 7단계 · 인프라를 코드로

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| IaC 와 Immutable Infrastructure — 고치지 않고 다시 만든다 | 추천 | [IaC 관리](../07_devops/book/fdsd_fundamentals-devops/02-01.How%20to%20Manage%20Your%20Infrastructure%20as%20Code.md) | Terraform Up and Running 1장 · Infrastructure as Code 11장 |
| 선언적 패키지 관리 — Nix Package Manager 로 같은 실행 환경 다시 만들기 | 선택 |  | [nix.dev](https://nix.dev/) |
| Terraform state · module · 비밀 관리 | 추천 | [Terraform State·Module·비밀 관리](docs/iac/01-01.Terraform%20State·Module·비밀%20관리.md) | Terraform Up and Running 3·4·6장 |
| IaC로 배포 파이프라인 프로비저닝 — Terraform · Helm · JCasC 연계 | 추천 | [Helm 차트와 JCasC 의 역할 분담](../07_devops/docs/jenkins/07-01.K8s%20%EC%9C%84%20Jenkins%C2%B7%EB%8F%99%EC%A0%81%20Pod.md) | Infrastructure as Code 1장 |
| IaC 의 PR 기반 GitOps — PR 에서 `plan` 결과를 리뷰하고 승인 뒤 `apply` 를 자동 실행(Atlantis) · 같은 state 를 노리는 PR 을 막는 lock · 일반 CI 파이프라인에서 돌리는 방식과의 갈림 | 추천 | [Atlantis·IaC PR GitOps와 드리프트 제어](docs/iac/01-02.Atlantis·IaC%20PR%20GitOps와%20드리프트%20제어.md) | |
| Ansible 구성 자동화 기초 — Agentless SSH · 정적/동적 Inventory · 변수 우선순위 · 멱등성 | 추천 | [Ansible 아키텍처·Inventory·멱등성](docs/iac/02-01.Ansible%20아키텍처·Inventory·멱등성.md) | [Ansible 공식 문서](https://docs.ansible.com/) |
| Ansible 대규모 운영 — Role·Collection · Handlers · block/rescue · Vault · `serial` 롤링 배치 | 추천 | [Ansible Role·Vault·대규모 운영 패턴](docs/iac/02-02.Ansible%20Role·Vault·대규모%20운영%20패턴.md) | [Ansible 공식 문서](https://docs.ansible.com/) |
| 클러스터를 오브젝트로 선언 — Cluster API · Crossplane | 선택 | [Crossplane 아키텍처·Composition·Terraform 비교](docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md#1-k8s-제어-평면과-인프라-관리) | Production Kubernetes 2장 · [Cluster API](https://cluster-api.sigs.k8s.io/) |
| IaC 정책 검사 — Security as Code | 선택 | [OPA·conftest·PR 위험 등급 게이트](docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md) | Policy as Code 11·12장 · Infrastructure as Code 21장 |
| Crossplane 구성 — Provider · Managed Resource · XRD · Composition · Composition Function | 추천 | [Crossplane 핵심 구성 요소](docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md#2-핵심-구성-요소와-동작-흐름) | [Crossplane 공식 문서](https://docs.crossplane.io/) |
| 플랫폼 API 로 인프라 요청 — XR 스키마로 RDS 같은 리소스를 셀프서비스로 내주기 | 추천 | [XRD와 플랫폼 API 스키마](docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md#xrd와-플랫폼-api-스키마) | [Crossplane 공식 문서](https://docs.crossplane.io/) |
| Crossplane v2 변경점 — 네임스페이스 범위 XR 과 Claim 의 자리 | 선택 | [Crossplane v2 변경점](docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md#네임스페이스-xr과-claim-폐지) | [Crossplane 공식 문서](https://docs.crossplane.io/) |
| Terraform 과 Crossplane — plan·apply 와 조정 루프 · state 파일과 API 상태 | 추천 | [State 파일 실행과 조정 루프 차이](docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md#state-파일-실행과-조정-루프-차이) | |
| kro — ResourceGraphDefinition 으로 리소스 묶기와 Crossplane 과의 차이 | 선택 | [kro RGD와 Crossplane 경계](docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md#kro-rgd와-crossplane-경계) | [kro 공식 문서](https://kro.run/) |



## 8단계 · 파이프라인 보안

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| Jenkins 인증과 인가 — Security Realm · Matrix / Role-Based 인가 | 필수 | [인증과 인가](../07_devops/docs/jenkins/06-01.%EC%9D%B8%EC%A6%9D%C2%B7%EC%9D%B8%EA%B0%80%EC%99%80%20%EC%8B%9C%ED%81%AC%EB%A6%BF.md) | Learning Continuous Integration with Jenkins 3장 |
| GitLab 인증과 OIDC 브로커 연동 — OmniAuth `openid_connect` 콜백·인증 브로커 경계·폐쇄망 사설 CA(`trusted-certs`)·다단 리버스 프록시 신뢰·세션 만료(Idle Timeout)·2FA·비상 로그인 | 추천 | | [GitLab OIDC](https://docs.gitlab.com/administration/auth/oidc/) |
| 시크릿 관리와 최소 권한 원칙 — Credentials 바인딩과 마스킹 | 필수 | [CI-CD·GitOps 자격증명 통합](docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md) · [GitOps 시크릿 관리 패턴 비교](docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) · [시크릿 관리와 최소 권한](../07_devops/docs/jenkins/06-01.%EC%9D%B8%EC%A6%9D%C2%B7%EC%9D%B8%EA%B0%80%EC%99%80%20%EC%8B%9C%ED%81%AC%EB%A6%BF.md) | Learning Continuous Integration with Jenkins 3장 · Fundamentals of DevOps and Software Delivery 8장 |
| CI 의 클라우드 접근 — OIDC 임시 자격 증명 · IAM Role Trust Policy · 최소 권한 | 필수 | [OIDC 워크로드 아이덴티티 연합](docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md#oidc-워크로드-아이덴티티-연합) · [CI/CD 설정](../07_devops/book/fdsd_fundamentals-devops/05-01.How%20to%20Set%20Up%20CI%20CD.md) | Fundamentals of DevOps and Software Delivery 5장 |
| 설정을 코드로 — JCasC(Jenkins Configuration as Code) | 추천 | [설정을 코드로 JCasC](../07_devops/docs/jenkins/07-02.%EC%84%A4%EC%A0%95%EC%9D%84%20%EC%BD%94%EB%93%9C%EB%A1%9C%20%EA%B4%80%EB%A6%AC%ED%95%98%EB%8A%94%20JCasC.md) |  |
| JCasC 운영과 GitOps — jenkins.yaml 버전 관리와 자동 반영 | 추천 | [JCasC 운영과 GitOps](../07_devops/docs/jenkins/07-02.%EC%84%A4%EC%A0%95%EC%9D%84%20%EC%BD%94%EB%93%9C%EB%A1%9C%20%EA%B4%80%EB%A6%AC%ED%95%98%EB%8A%94%20JCasC.md) |  |
| JCasC 시크릿과 실전 패턴 — 환경변수 치환과 Vault 연동 | 추천 | [JCasC 시크릿과 실전](../07_devops/docs/jenkins/07-02.%EC%84%A4%EC%A0%95%EC%9D%84%20%EC%BD%94%EB%93%9C%EB%A1%9C%20%EA%B4%80%EB%A6%AC%ED%95%98%EB%8A%94%20JCasC.md) |  |
| Jenkins 보안 권고 대응 — plugin 업데이트가 요구하는 core 최소 버전을 확인해 core 를 먼저 올린 뒤 plugin 을 올리는 순서 · Script Security·Groovy plugin 업데이트와 Sandbox 승인 | 추천 | [Sandbox 와 Script Approval](docs/jenkins/05-01.Groovy%20%EB%8A%94%20Jenkins%20%EC%96%B4%EB%94%94%EC%84%9C%20%EB%8F%84%EB%8A%94%EA%B0%80.md#2-sandbox-%EC%99%80-script-approval) | [Managing Plugins](https://www.jenkins.io/doc/book/managing/plugins/) · [Security Advisories](https://www.jenkins.io/security/advisories/) |
| Jenkins 코어 메이저 업그레이드 가이드 — Java 요구 상향(컨트롤러·에이전트 JVM) · 분리 플러그인 · JCasC 폐기 속성의 기동 실패 | 추천 | [코어 업그레이드가 깨는 것](docs/jenkins/07-06.%EC%BD%94%EC%96%B4%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%C2%B7%ED%94%8C%EB%9F%AC%EA%B7%B8%EC%9D%B8%20%EC%84%B8%ED%8A%B8%C2%B7%EB%A1%A4%EB%B0%B1.md#1-%EC%BD%94%EC%96%B4-%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%EA%B0%80-%EA%B9%A8%EB%8A%94-%EA%B2%83) · [릴리스 구성과 Java 지원 정책](docs/jenkins/07-04.%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EA%B5%AC%EC%84%B1%EA%B3%BC%20Java%20%EC%A7%80%EC%9B%90%20%EC%A0%95%EC%B1%85.md) · [LTS 라인별 변경과 업그레이드 주의점](docs/jenkins/07-05.LTS%20%EB%9D%BC%EC%9D%B8%EB%B3%84%20%EB%B3%80%EA%B2%BD%EA%B3%BC%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%20%EC%A3%BC%EC%9D%98%EC%A0%90.md) | [Jenkins Upgrade Guides](https://www.jenkins.io/doc/upgrade-guide/) |
| GitLab 다단계 업그레이드 경로 — 필수 정지점(Upgrade Path Stops)·Batched Background Migrations 완료 검증·번들 PostgreSQL 메이저 자동 업그레이드 | 추천 | [버전 업그레이드 경로와 롤백 전략](docs/gitlab/04-01.버전%20업그레이드%20경로·롤백%20전략.md) | [GitLab Upgrade Paths](https://docs.gitlab.com/update/upgrade_paths/) |
| CI/CD 자격증명 교체(credential rotation) — Jenkins credential · Argo CD repository secret · 시크릿 저장소(Vault) 값을 함께 바꿔 연결이 끊기지 않게 하기 | 추천 | [무중단 교체와 영향 점검표](docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md#4-무중단-교체와-영향-점검표) · [암호화 키 수명주기와 회전·폐기 정책](docs/secrets/01-03.암호화%20키%20수명주기와%20회전·폐기%20정책.md#3단계-무중단-회전과-듀얼-키-전환) · [Jenkins 시크릿 Scope·Domain](docs/jenkins/06-01.%EC%9D%B8%EC%A6%9D%C2%B7%EC%9D%B8%EA%B0%80%EC%99%80%20%EC%8B%9C%ED%81%AC%EB%A6%BF.md#3-%EC%8B%9C%ED%81%AC%EB%A6%BF%EC%9D%98-scope-%EC%99%80-domain) · [Argo CD 저장소 자격 증명](book/argocd-up-and-running/09-01.%EC%84%9C%EB%B2%84%EC%99%80%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EC%A0%91%EA%B7%BC%20%EB%B3%B4%EC%95%88%20%E2%80%94%20TLS%20%EC%9D%B8%EC%A6%9D%EC%84%9C%C2%B7%EC%A0%80%EC%9E%A5%EC%86%8C%20%EC%9D%B8%EC%A6%9D%EC%84%9C%C2%B7HTTPS%20%EC%9E%90%EA%B2%A9%20%EC%A6%9D%EB%AA%85.md#3-%EB%B3%B4%ED%98%B8%EB%90%9C-%EC%A0%80%EC%9E%A5%EC%86%8C%EC%9D%98-https-%EC%9E%90%EA%B2%A9-%EC%A6%9D%EB%AA%85) | [Jenkins Credentials](https://www.jenkins.io/doc/book/using/using-credentials/) · [Argo CD Declarative Setup](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/) |
| GitOps 시크릿 관리 패턴과 암호화 키 수명주기 — ESO · SOPS · Sealed Secrets · 봉투 암호화·회전 | 추천 | [GitOps 시크릿 관리 패턴 비교](docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) · [암호화 키 수명주기와 회전·폐기 정책](docs/secrets/01-03.암호화%20키%20수명주기와%20회전·폐기%20정책.md) | [External Secrets Operator](https://external-secrets.io/) · [SOPS](https://getsops.io/) |
| 빌드 환경 격리와 권한 최소화 — Rootless 에이전트와 DinD 위험 회피 | 추천 | [컨테이너 안 빌드가 문제가 되는 이유](../07_devops/docs/artifact/container/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%95%88%20%EB%B9%8C%EB%93%9C%EA%B0%80%20%EB%AC%B8%EC%A0%9C%EA%B0%80%20%EB%90%98%EB%8A%94%20%EC%9D%B4%EC%9C%A0.md) | DevOps Tools for Java Developers 7장 |
| `docker` 그룹과 소켓 권한 — 그룹 멤버는 호스트 root 와 같은 권한 · 회수 · 허용 목록 감사 | 필수 | [docker 그룹·소켓 권한 감사](../08_cloud/docs/cmd/container/01-03.docker%20%EA%B7%B8%EB%A3%B9%C2%B7%EC%86%8C%EC%BC%93%20%EA%B6%8C%ED%95%9C%20%EA%B0%90%EC%82%AC.md) | Docker 공식 문서 — Daemon attack surface |
| rootless Docker — `dockerd-rootless-setuptool.sh` · `DOCKER_HOST` · `uidmap` · 특권 포트 제한 | 추천 | [rootless 빌드의 조건](../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md) | Docker 공식 문서 — Rootless mode |
| Podman 데몬리스 — `conmon` · 사용자 단위 `podman.socket` · `alias docker=podman` 의 한계 · `pasta` | 추천 | [podman 시트](../08_cloud/docs/cmd/container/02-01.podman.md) | Podman 공식 문서 — Rootless tutorial |
| 취약점 스캔의 원리 — CVE 와 심각도 · 취약점 DB 출처(OS 배포판 피드 · GitHub Advisory) · OS 패키지와 언어 라이브러리 두 층 | 필수 | [이미지 속 소프트웨어 취약점](../08_cloud/book/container-security/07-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%86%8D%20%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4%20%EC%B7%A8%EC%95%BD%EC%A0%90%20%E2%80%94%20CVE%EB%B6%80%ED%84%B0%20%EC%8A%A4%EC%BA%94%20%EC%9A%B4%EC%98%81%EA%B9%8C%EC%A7%80.md) | Container Security 7장 |
| 취약점 스캔 게이트 — JFrog Xray 의존성·이미지 CVE 차단 | 필수 |  | Container Security 7장 · Policy as Code 14장 |
| Trivy 와 CI 게이트 — image · fs · repo 스캔 · `--severity` · `--exit-code` · `--ignore-unfixed` · `.trivyignore` | 추천 |  | [Trivy 공식 문서](https://trivy.dev/) |
| Harbor 프로젝트 CVE Allowlist 와 스캔 게이트 — 시스템 전체 목록과 프로젝트 목록의 적용 범위 · 기준 심각도 이상이 남으면 pull·배포 막기 | 추천 | | [Vulnerability Scanning](https://goharbor.io/docs/main/administration/vulnerability-scanning/) · [시스템 Allowlist](https://goharbor.io/docs/main/administration/vulnerability-scanning/configure-system-allowlist/) · [프로젝트 Allowlist](https://goharbor.io/docs/main/working-with-projects/project-configuration/configure-project-allowlist/) |
| 스캔 결과 조치 — 설치 버전과 수정 버전 · 베이스 이미지 교체와 패키지 업그레이드 · 재빌드가 곧 패치 | 추천 | [이미지 속 소프트웨어 취약점](../08_cloud/book/container-security/07-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%86%8D%20%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4%20%EC%B7%A8%EC%95%BD%EC%A0%90%20%E2%80%94%20CVE%EB%B6%80%ED%84%B0%20%EC%8A%A4%EC%BA%94%20%EC%9A%B4%EC%98%81%EA%B9%8C%EC%A7%80.md) | Container Security 7장 |
| 스캐너 비교 — Trivy · Grype · Docker Scout 와 스캐너마다 결과가 다른 이유 | 선택 | [이미지 속 소프트웨어 취약점](../08_cloud/book/container-security/07-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%86%8D%20%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4%20%EC%B7%A8%EC%95%BD%EC%A0%90%20%E2%80%94%20CVE%EB%B6%80%ED%84%B0%20%EC%8A%A4%EC%BA%94%20%EC%9A%B4%EC%98%81%EA%B9%8C%EC%A7%80.md) | Container Security 7장 |
| 공급망 보안 — SBOM(Software Bill of Materials) 생성과 이미지 서명 | 추천 | [이미지 공급망 보안](../08_cloud/book/container-security/06-02.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B3%B5%EA%B8%89%EB%A7%9D%20%EB%B3%B4%EC%95%88%20%E2%80%94%20%EB%B9%8C%EB%93%9C%EB%B6%80%ED%84%B0%20%EB%B0%B0%ED%8F%AC%EA%B9%8C%EC%A7%80.md) | Policy as Code 14장 |
| Provenance 와 Attestation — 빌드 출처 증명(SLSA)과 배포 전 검증 | 추천 | [이미지 공급망 보안](../08_cloud/book/container-security/06-02.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B3%B5%EA%B8%89%EB%A7%9D%20%EB%B3%B4%EC%95%88%20%E2%80%94%20%EB%B9%8C%EB%93%9C%EB%B6%80%ED%84%B0%20%EB%B0%B0%ED%8F%AC%EA%B9%8C%EC%A7%80.md) · [Helm 차트 서명](docs/helm/04-02.Helm%20%EB%B3%B4%EC%95%88%C2%B7%EC%8B%9C%ED%81%AC%EB%A6%BF%C2%B7%EC%B0%A8%ED%8A%B8%20%EC%84%9C%EB%AA%85.md#3-%EC%B0%A8%ED%8A%B8-%EC%84%9C%EB%AA%85%EA%B3%BC-%EB%AC%B4%EA%B2%B0%EC%84%B1-%EA%B2%80%EC%A6%9D) | Container Security 6장 |
| 규제 산업 준수 파이프라인 — 감사 추적과 정책 준수 | 선택 | [규제 준수 파이프라인](../07_devops/book/cicd_cicd-patterns/08-01.Domain%20Driven%20Design%20Patterns%20for%20Regulated%20Sectors.md) | CI/CD Design Patterns 8장 |
| Shift-Left 보안 감사 — 파이프라인 평가와 성숙도 모델 | 추천 | [감사와 평가](../07_devops/book/cicd_cicd-patterns/11-01.Auditing%20and%20Assessment%20of%20Design%20Patterns.md) | CI/CD Design Patterns 11장 |
| CI/CD 안티패턴 방지 — 보안 우회 · 비밀 노출 · 수동 개입 제거 | 추천 | [안티패턴 탐색](../07_devops/book/cicd_cicd-patterns/13-01.Exploring%20Anti-Patterns%20for%20CICD%20Design%20Pattern%20Deployments.md) | CI/CD Design Patterns 13장 |
| 운영 환경 노출면 줄이기 — Swagger UI·OpenAPI 명세 끄기 · 응답 헤더의 서버 제품명·버전 숨기기. 모의해킹 점검에서 자주 지적되는 항목 | 추천 | [응답 헤더 숨김과 error_page](../02_os/docs/proxy/01-11.Server%20%ED%97%A4%EB%8D%94%20%EC%A0%9C%EA%B1%B0%C2%B7%EB%8F%99%EC%A0%81%20%EB%AA%A8%EB%93%88%20ABI%C2%B7error_page.md) | [springdoc 엔드포인트 끄기](https://springdoc.org/#disabling-the-springdoc-openapi-endpoints) · [WSTG 웹 서버 지문 수집](https://owasp.org/www-project-web-security-testing-guide/v42/4-Web_Application_Security_Testing/01-Information_Gathering/02-Fingerprint_Web_Server) |
| 공급망 공격 · 의존성 혼란 · 타이포스쿼팅 · 의존성 피닝 · 패키지 서명 · 소프트웨어(코드) 서명 — 서명 키가 깨지면 위조 서명이 정상으로 검증된다 · 서명 검증 파이프라인 · SBOM 생성 | 선택 | [의존성 피닝](../07_devops/docs/jenkins/05-02.Shared%20Library.md) · [SBOM 생성](../08_cloud/book/container-security/07-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%86%8D%20%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4%20%EC%B7%A8%EC%95%BD%EC%A0%90%20%E2%80%94%20CVE%EB%B6%80%ED%84%B0%20%EC%8A%A4%EC%BA%94%20%EC%9A%B4%EC%98%81%EA%B9%8C%EC%A7%80.md) | |
| 의존성 취약점 스캔 · SAST · DAST · IAST | 선택 | [SAST](../07_devops/docs/sonarqube/06-02.Advanced%20Security%C2%B7AI%20%EA%B8%B0%EB%8A%A5.md) | |
| RASP | 선택 | | |
| SCA | 선택 |  | |
| CI 에서 정책 검사 — OPA · conftest 로 매니페스트와 Terraform plan 거르기 | 추천 | [OPA Rego와 conftest](docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md#2-opa-rego와-conftest) | Policy as Code 11·12장 · [conftest](https://www.conftest.dev/) |
| 변경 영향 분석 — PR diff 를 DB 스키마 · API 계약 · IAM/RBAC · K8s 설정 변경으로 나누기 | 선택 | [위험 등급 분류 기준과 CODEOWNERS](docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md#위험-등급-분류-기준과-codeowners) | |
| 위험 등급별 배포 게이트 — 낮음은 일반 CI · 중간은 추가 시험 · 높음은 승인과 배포 제한 | 선택 | [PR 위험 등급 게이트 설계](docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md#4-pr-위험-등급-게이트-설계) | |
| GitHub Checks API 로 위험 판정을 PR 에 걸기 | 선택 | [Checks API와 필수 검사 함정](docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md#checks-api와-필수-검사-함정) | [Checks API](https://docs.github.com/en/rest/checks) |
| AI 위험 점수와 결정론적 정책의 분리 — 점수는 참고, 차단은 정책 엔진 | 추천 | [OPA·conftest·PR 위험 등급 게이트](docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md) | |



## 9단계 · 플랫폼 엔지니어링

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 플랫폼 팀과 인지 부하 — 네 팀 유형 · 세 상호작용 모드 · X-as-a-Service | 추천 | [DevOps·SRE·플랫폼 엔지니어링](docs/platform/01-01.DevOps·SRE·플랫폼%20엔지니어링.md#3-플랫폼-팀과-상호작용-모드) · [구성 패턴 배포 전략](book/cicd_cicd-patterns/10-01.Deployment%20Strategies%20Creational%20CICD%20with%20Cloud%20Providers.md) | Team Topologies |
| Platform as a Product — 내부 개발자를 고객으로 보기 | 추천 | [플랫폼 제품화와 내부 고객](docs/platform/01-02.IDP·셀프서비스·Golden%20Path.md#1-플랫폼-제품화와-내부-고객) | [CNCF Platforms White Paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/) |
| IDP 구성 요소 — 포털 · 카탈로그 · 템플릿 · 프로비저닝 · 배포 · 정책 · 관측 | 추천 | [IDP 5대 Plane 과 포털](docs/platform/01-02.IDP·셀프서비스·Golden%20Path.md#2-idp-5대-plane-과-포털) · [DevOps의 미래](book/fdsd_fundamentals-devops/11-01.The%20Future%20of%20DevOps%20and%20Software%20Delivery.md) · [안티패턴 탐색](book/cicd_cicd-patterns/13-01.Exploring%20Anti-Patterns%20for%20CICD%20Design%20Pattern%20Deployments.md) | [CNCF Platforms White Paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/) |
| DevOps · 플랫폼 엔지니어링 · IDP 의 관계 — 협업 문화, 플랫폼을 만드는 활동, 그 결과물. Backstage 는 IDP 의 포털일 뿐 IDP 전체가 아니다 | 추천 | [DevOps·SRE·플랫폼 비교](docs/platform/01-01.DevOps·SRE·플랫폼%20엔지니어링.md#2-devopssre플랫폼-비교) | Fundamentals of DevOps 11장 · Infrastructure as Code 3판 3장 |
| IDP 배포 흐름 — 포털 요청 → CI 빌드 → 레지스트리 푸시 → Kargo 가 GitOps 저장소 갱신 → Argo CD 동기화 → 관측 | 추천 | [IDP 종단 배포 흐름](docs/platform/01-02.IDP·셀프서비스·Golden%20Path.md#3-idp-종단-배포-흐름) | |
| 셀프서비스 — 티켓 대기에서 API 요청으로 | 추천 | [셀프서비스와 Golden Path](docs/platform/01-02.IDP·셀프서비스·Golden%20Path.md#4-셀프서비스와-golden-path) | |
| Golden Path — 표준 경로와 벗어날 자유 | 추천 | [셀프서비스와 Golden Path](docs/platform/01-02.IDP·셀프서비스·Golden%20Path.md#4-셀프서비스와-golden-path) | Site Reliability Engineering 2판 17장 |
| Backstage Software Catalog — `catalog-info.yaml` · Component · API · Resource · System · Domain · 관계 | 추천 | | [Software Catalog](https://backstage.io/docs/features/software-catalog/) |
| Backstage Software Templates — Scaffolder · 커스텀 action | 추천 | | [Software Templates](https://backstage.io/docs/features/software-templates/) |
| TechDocs — Docs as Code | 선택 | | [TechDocs](https://backstage.io/docs/features/techdocs/) |
| Backstage 플러그인 · Permission Framework · Kubernetes 플러그인 | 선택 | | [Backstage 공식 문서](https://backstage.io/docs/) |
| 버튼 하나로 서비스 만들기 — 저장소 · CI · 네임스페이스 · 권한 · 대시보드를 잇는 순서 | 선택 | | |
| 플랫폼 성과 지표 — 채택률 · 첫 배포까지 걸린 시간 · 온보딩 시간 · 셀프서비스 완료율 · Developer NPS | 추천 | [플랫폼 성과 지표·MVP](docs/platform/01-03.플랫폼%20성과%20지표·MVP.md#2-세-측정-축과-플랫폼-제품-지표) | |
| 플랫폼 MVP — 개발자 인터뷰 · 문제 하나 고르기 · 피드백으로 넓히기 | 선택 | [TVP 기반 단계적 MVP 진화](docs/platform/01-03.플랫폼%20성과%20지표·MVP.md#3-tvp-기반-단계적-mvp-진화) | |
| Toil 측정과 50% 상한 — 제거·셀프서비스·자동화 우선순위와 ROI | 추천 | [Toil 측정·상한·자동화 기준](docs/platform/01-04.Toil%20측정·상한·자동화%20기준.md) | Site Reliability Engineering 5장 |
| API·Event 기반 운영 자동화 패턴 — Webhook HMAC·`202 Accepted` 비동기·멱등성·DLQ·안전장치 | 추천 | [API·Event 기반 운영 자동화 패턴](docs/platform/03-01.API·Event%20기반%20운영%20자동화%20패턴.md) | |
| 쿠버네티스 네이티브 이벤트 워크플로 — Argo Events(EventSource·EventBus·Sensor) · Argo Workflows DAG | 추천 | [Argo Events·Argo Workflows](docs/platform/03-02.Argo%20Events·Argo%20Workflows.md) | [Argo Events](https://argoproj.github.io/argo-events/) · [Argo Workflows](https://argo-workflows.readthedocs.io/) |



## 10단계 · 운영 거버넌스

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 정보보호 관리체계 인증 — ISMS · ISMS-P · ISO 27001 · SOC 2(감사 보고서) · HIPAA(미국 의료정보 법규, 인증 아님) · 통제 항목마다 어떤 인프라 증적을 내는지 잇기 | 추천 | | |
| 감사 증적 — 접근 기록 · 감사 로그 · 변경 이력 · 백업 복구 검증 기록을 통제 항목별로 모아 제출하기 (감사 로그 설정 → [k8s-keywords](../08_cloud/k8s-keywords.md) 6단계 · 불변 보존 → [os-keywords](../02_os/os-keywords.md) 5단계 · 복구 검증 → [k8s-keywords](../08_cloud/k8s-keywords.md) 7단계) | 추천 | [CI/CD 감사 프로세스](book/cicd_cicd-patterns/11-01.Auditing%20and%20Assessment%20of%20Design%20Patterns.md) · [감사와 컴플라이언스](../06_observability/book/dgos_opensearch/12-01.%EB%B3%B4%EC%95%88%20%E2%80%94%20%EC%9D%B8%EC%A6%9D%C2%B7%EC%9D%B8%EA%B0%80%C2%B7FGAC%C2%B7%EB%A9%80%ED%8B%B0%ED%85%8C%EB%84%8C%EC%8B%9C.md) · [쿠버네티스 감사 로그](../08_cloud/book/cks-study-guide/07-01.%EC%8B%A4%ED%96%89%20%EC%A4%91%EC%9D%B8%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%A7%80%EC%BC%9C%EB%B3%B4%EA%B8%B0%20%E2%80%94%20Falco%C2%B7%EB%B6%88%EB%B3%80%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%C2%B7%EA%B0%90%EC%82%AC%20%EB%A1%9C%EA%B7%B8.md) · [Nexus 복구 검증](03_Nexus/05-02.%EB%B0%B1%EC%97%85%20%EB%B3%B5%EA%B5%AC%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C.md) | |
| 배포 이력 감사 자료 — 배포 일시·파이프라인·요청자·소요 시간을 배포 도구 화면이 일괄 출력하지 못할 때 이력 저장소(DB)를 직접 조회해 뽑기 | 추천 | | |
| 변경 관리 — 변경 요청 · 영향 분석 · 승인 · 롤백 계획 · 사후 확인 (PR diff 영향 분석과 위험 등급 게이트 → 8단계) | 추천 | [변경 관리](docs/governance/변경%20관리.md) · [배포 롤백 정책](docs/gitops/01-04.%EB%B0%B0%ED%8F%AC%20%EB%A1%A4%EB%B0%B1%20%EC%A0%95%EC%B1%85%C2%B7%EB%A9%94%EC%BB%A4%EB%8B%88%EC%A6%98.md) · [파이프라인 input 승인](docs/jenkins/03-02.%EB%B3%91%EB%A0%AC%C2%B7%EC%8A%B9%EC%9D%B8%C2%B7%EC%9E%AC%EC%8B%9C%EB%8F%84%C2%B7%EC%8B%A4%ED%96%89%EA%B8%B0%20%EC%A0%90%EC%9C%A0.md) | |
| Jenkins 업그레이드 롤백 — 이미지만으로 불가 · `legacyIds` · JENKINS_HOME 백업·복원 범위 | 추천 | [업그레이드 롤백의 범위](docs/jenkins/07-06.%EC%BD%94%EC%96%B4%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%C2%B7%ED%94%8C%EB%9F%AC%EA%B7%B8%EC%9D%B8%20%EC%84%B8%ED%8A%B8%C2%B7%EB%A1%A4%EB%B0%B1.md#3-%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C-%EB%A1%A4%EB%B0%B1%EC%9D%98-%EB%B2%94%EC%9C%84) | |
| GitLab 업그레이드 롤백·백업·복원과 데이터 이관 — DB 스키마 비가역성과 서비스 정지 스냅샷·컷오버 롤백 창·forward-fix·`gitlab-backup` 과 `gitlab-secrets.json` 분리·Omnibus↔컨테이너 및 저장소·프로젝트 이관 | 추천 | [버전 업그레이드 경로와 롤백 전략](docs/gitlab/04-01.버전%20업그레이드%20경로·롤백%20전략.md) · [GitLab 백업과 복원](docs/gitlab/04-02.백업·복원.md) · [GitLab 데이터 이관](docs/gitlab/04-03.데이터%20이관.md) · [상태 데이터 저장 위치](docs/gitlab/01-01.GitLab%20구성%20요소와%20요청%20경로.md#6-상태-데이터-저장-위치) | [GitLab Backup and Restore](https://docs.gitlab.com/administration/backup_restore/) |
| 접근 권한 정기 검토 — 최소 권한 · 권한 재인증 · 쓰지 않는 계정과 권한 회수 (파이프라인 최소 권한 → 8단계 · 계정 수명주기 SCIM → [network-keywords](../02_os/network-keywords.md) 7단계 · 특권 접근 → [os-keywords](../02_os/os-keywords.md) 5단계) | 추천 | [최소 권한과 권한 회수](../02_os/book/ostep_operating-systems-three-easy-pieces/43-01.%EC%A0%91%EA%B7%BC%20%EC%9A%94%EC%B2%AD%20%ED%95%98%EB%82%98%EB%A5%BC%20%EC%98%88%C2%B7%EC%95%84%EB%8B%88%EC%98%A4%EB%A1%9C%20%EB%B0%94%EA%BE%B8%EB%8A%94%20%EB%B2%95%20%E2%80%94%20%EC%A3%BC%EC%B2%B4%C2%B7%EA%B0%9D%EC%B2%B4%C2%B7%EC%A0%91%EA%B7%BC%EA%B3%BC%20ACL%C2%B7capability.md) · [역할 기반 접근 통제](../02_os/book/ostep_operating-systems-three-easy-pieces/43-02.%EA%B6%8C%ED%95%9C%EC%9D%80%20%EB%88%84%EA%B0%80%20%EC%A0%95%ED%95%98%EB%8A%94%EA%B0%80%20%E2%80%94%20%EC%9E%84%EC%9D%98%C2%B7%EA%B0%95%EC%A0%9C%20%EC%A0%91%EA%B7%BC%20%ED%86%B5%EC%A0%9C%EC%99%80%20%EC%97%AD%ED%95%A0%20%EA%B8%B0%EB%B0%98%20%ED%86%B5%EC%A0%9C%2C%20setuid%20%EA%B6%8C%ED%95%9C%20%EC%83%81%EC%8A%B9.md) · [정기 접근 검토](../06_observability/book/dgos_opensearch/12-01.%EB%B3%B4%EC%95%88%20%E2%80%94%20%EC%9D%B8%EC%A6%9D%C2%B7%EC%9D%B8%EA%B0%80%C2%B7FGAC%C2%B7%EB%A9%80%ED%8B%B0%ED%85%8C%EB%84%8C%EC%8B%9C.md) | |
| 패치와 취약점 위험도 관리 — 패치 주기 · 발현 여부(Reachability) 판정 · 임시 완화 대 근본 패치 · OpenVEX · 예외 승인과 만료 · 폐쇄망·망분리 환경의 승인 기반 패치 반입 · CVSS · EPSS · KEV 로 우선순위 정하기 (이미지 스캔 결과 조치 → 8단계) | 추천 | [패치·취약점 위험도](docs/governance/%ED%8C%A8%EC%B9%98%C2%B7%EC%B7%A8%EC%95%BD%EC%A0%90%20%EC%9C%84%ED%97%98%EB%8F%84.md) · [취약점 공표와 KEV](../08_cloud/book/container-security/07-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%86%8D%20%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4%20%EC%B7%A8%EC%95%BD%EC%A0%90%20%E2%80%94%20CVE%EB%B6%80%ED%84%B0%20%EC%8A%A4%EC%BA%94%20%EC%9A%B4%EC%98%81%EA%B9%8C%EC%A7%80.md) · [노드 정기 패치 작업](../02_os/docs/pacemaker/01-02.Cluster%20Status%C2%B7Resource%20Constraints%C2%B7Failure%20Handling.md) | |
| 망분리·망연계 — 업무망과 인터넷망 분리 · 망연계 솔루션을 거친 자료 반입 · 외부 접속이 아예 없는 폐쇄망(air-gapped, 5단계)과 달리 통제된 반입·반출 경로를 운영 | 추천 | [아웃바운드 격리](../02_os/docs/proxy/02-03.outbound-isolation.md) · [Bastion·PAM·JIT 횡적 이동 방어](../02_os/docs/identity-access/05-01.Bastion%C2%B7PAM%C2%B7JIT%20%EC%99%80%20VPC%20%EB%A7%9D%20%EB%B6%84%EB%A6%AC%20%ED%9A%A1%EC%A0%81%20%EC%9D%B4%EB%8F%99%20%EB%B0%A9%EC%96%B4.md) | |
| 데이터 주권과 데이터 레지던시 — 데이터 주권(Data Sovereignty)은 데이터에 어느 나라 법의 관할이 미치는가, 데이터 레지던시(Data Residency)는 데이터를 어디에 보관·처리해야 하는가의 요건 · 온프레미스·국내 리전 배치는 둘을 함께 채우는 수단 | 추천 | | |
| 공급사-고객 운영 책임 분담 — 설치형(온프레미스) 제품에서 고객은 인프라·보안을 운영하고 공급사는 배포 패키지·업데이트·기술 지원을 맡는 경계 | 선택 | | |
| 하이브리드 도입 — 같은 제품을 데이터 민감도·규제 범위에 따라 SaaS 와 설치형(온프레미스)으로 나눠 운영 | 선택 | | |



## 넣지 않은 것

> 다른 문서가 정본이거나 이 로드맵의 축과 다른 것들입니다.

| 대상 | 이유 |
|---|---|
| 클러스터 오브젝트 · admission 정책 · 런타임 보안 | [Kubernetes 로드맵](../08_cloud/k8s-keywords.md) 6단계가 맡습니다 |
| Jenkins 메트릭 대시보드 · 관측 설정 코드화 | [관측 가능성 로드맵](../06_observability/observability-keywords.md) 7단계가 맡습니다 |
| GitAIOps — AI 와 함께 선언하고 배포하기 | [AI 로드맵](../10_AI/ai-keywords.md) 6단계가 맡습니다 |
| MLOps 의 모델 빌드·배포 수명주기 | [AI 로드맵](../10_AI/ai-keywords.md)이 맡습니다 |
| bootJar · Layered JAR 등 프레임워크 빌드 산출물 | [Spring 로드맵](../09_spring/spring-keywords.md) 9단계가 맡습니다 |
| cgroup · namespace 의 커널 격리 구현 | [OS 로드맵](../02_os/os-keywords.md) 3단계가 맡습니다 |
| Istio 및 서비스 메시 트래픽 관리 | [네트워크 로드맵](../02_os/network-keywords.md) 7단계가 맡습니다 |
