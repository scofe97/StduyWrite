---
title: 07_devops/docs — 공식 문서 기반 노트
tags: [moc, devops, jenkins, gitlab, sonarqube, helm, kustomize, gitops, container, official-docs]
status: draft
source:
  - https://www.jenkins.io/doc/
  - https://docs.sonarsource.com/sonarqube-server/2026.1/
  - https://helm.sh/docs/
  - https://argo-rollouts.readthedocs.io/en/stable/
  - https://github.com/opencontainers/image-spec/tree/v1.1.1
related:
  - ../README.md
  - ../devops-keywords.md
review:
  status: pending
updated: 2026-12-17
---

# 공식 문서 기반 DevOps 노트
---
> CI 서버가 빌드를 받아 실행하는 길, 빌드가 만든 산출물의 구조, 산출물을 환경에 올려 점진적으로 배포하고 되돌리는 길을 공식 문서와 소스 기준으로 풀어 쓴 폴더 열 개의 지도입니다. 폴더마다 README 가 있어 자세한 순서는 거기서 봅니다.

## 번호별 주제

> 폴더 이름이 곧 주제 묶음이고, 번호는 폴더 안의 읽기 순서입니다. 편 수는 디스크에서 센 값입니다.

- [jenkins/](jenkins/README.md) 26편. Jenkins 를 원리 중심으로 다룹니다.
  - 01 구조: Controller·Agent·Executor 와 `JENKINS_HOME`, Agent 연결·기동과 JVM 두 겹, Executor·Agent JVM 의 일 나누기, 정적·동적 Agent 와 Label
  - 02 요청이 실행되기까지: Stapler 라우팅, Queue 상태 전이, Executor 배정과 동적 Pod, `podRetention`·GC
  - 03 Pipeline: Pipeline as Code 와 Declarative 평가 규칙, 병렬·승인·재시도, `sh` step 이 실패를 삼키는 이유, GitLab 연동·이미지 등록 파이프라인 설계
  - 04 내구성: 재기동을 견디는 Pipeline
  - 05 Groovy 확장: Groovy 가 도는 위치, Shared Library, 전역 Hook·Listener·Extension Point
  - 06 보안: 인증·인가와 시크릿, 빌드 격리와 공격 표면
  - 07 운영: Kubernetes 에 올리기, JCasC, 용량 산정과 모니터링
  - 08 API: REST API 로 빌드 호출·추적, `wfapi` 로 stage 상태·로그 읽기
- [sonarqube/](sonarqube/README.md) 19편. 2026.1 LTA 기준입니다.
  - 01 입문: 정적 분석이 푸는 결함, 서버 구성과 분석 흐름, Clean as You Code·MQR
  - 02 분석 파이프라인: Scanner 선택, 분석 한 번의 흐름, Rule·Quality Profile, Quality Gate
  - 03 결과 모델: Issue 라이프사이클, Security Hotspot, Coverage·Duplication
  - 04 CI 통합: Jenkins 연계, Web API, 인증·토큰, Webhook
  - 05 운영: 설치·용량 산정, 업그레이드·LTA 정책, 모니터링·트러블슈팅
  - 06 에디션과 확장: 에디션 경계, Advanced Security·AI 기능
- [artifact/](artifact/README.md) 컨테이너 14편, 레지스트리 1편. 빌드 산출물과 보관소를 다룹니다.
  - container 01 컨테이너 안 빌드: 문제가 되는 이유, rootless 조건, 빌더 선택, 데몬 없는 빌드의 등장 배경, 빌드 캐시·원격 레지스트리·PV 관리
  - container 02 JDK 이미지: 이미지마다 JDK 모양이 다른 이유, JDK 배포판이 여럿인 이유
  - container 03 OCI 이미지: 구조와 digest, layer 변경분, 레지스트리 통신과 오프라인 반입, 번들과 생애 주기, docker 와 nerdctl 의 차이
  - container 04 조립과 격리: rootfs·namespace·`pivot_root`, cgroup v2 자원 제한
  - registry 01 레지스트리 운영: 복제와 프록시 캐시
- [helm/](helm/README.md) 14편.
  - 01 아키텍처·도구 선택, 릴리스 운영, values·렌더·스키마·Diff 검증
  - 02 차트 작성, 템플릿 값 검증, 렌더 테스트
  - 03 Hook, 차트 의존성과 저장소, 드리프트 진단, Helmfile
  - 04 CRD 생명주기 관리, 보안·시크릿·차트 서명, 리소스 편입·마이그레이션
- [kustomize/](kustomize/README.md) 1편. 번호 없는 단독 편입니다. base·overlay·patch 와 Helm 과의 관계를 다룹니다.
- [gitops/](gitops/README.md) 7편.
  - 01-01 배포 전략 비교, 01-02 Argo CD·Argo Rollouts 의 역할 나눔, 01-03 배포 검증과 자동 롤백, 01-04 롤백 정책과 메커니즘, 01-05 배포 순서·Sync Wave·Health 경계
  - 02-01 환경 승격과 Kargo 의 역할 나눔, 02-02 Warehouse·Freight·Stage 와 승격 뒤 검증
- [git/](git/README.md) 2편.
  - 01-01 git 덮어쓰기와 복구: `push --mirror` 와 `--all` 의 차이, `reset --hard` 와 `revert`, detached HEAD, `--force-with-lease`, 보호 브랜치
  - 03-01 pre-commit·Gitleaks·CI 시크릿 탐지: 로컬 훅, Push Protection, CI 재검사, 폐기·`git-filter-repo`
- [gitlab/](gitlab/README.md) 1편. 19.8 공식 문서 기준입니다.
  - 01 구조: GitLab 구성 요소와 요청 경로
- [secrets/](secrets/README.md) 3편.
  - 01-01 CI-CD·GitOps 자격증명 통합, 01-02 GitOps 시크릿 관리 패턴 비교, 01-03 암호화 키 수명주기와 회전·폐기 정책
- [cmd/](cmd/README.md) 시트 6편. `image/` 에 buildkit·buildx·buildah·crane·trivy·cosign 이 있습니다. 나머지 분류는 후보 명령만 있습니다.
- [governance/](governance/README.md) 1편. [패치·취약점 위험도](governance/패치·취약점%20위험도.md)가 있으며, 나머지 네 편은 아래 「아직 안 쓴 주제」에 있습니다.



## 아직 안 쓴 주제

> [devops-keywords.md](../devops-keywords.md) 의 행과 각 폴더 README 의 계획에서 뽑은 후보입니다. 앞 열두 개는 기존 계획, 열세 번째는 구성 자동화 주제, 그다음 세 개는 키워드 행 대조에서 필수인데 정본이 없던 것, 그 뒤 세 개는 [git/](git/README.md) 번호 묶음에서 뽑은 것, 마지막 네 개는 운영에서 자주 나는 문제를 일반화해 뽑은 것입니다.

- `artifact/container/01-06` 멀티 플랫폼 이미지 빌드
- `artifact/registry/01-02` 같은 digest 로 환경 승격(Build Once, Deploy Many). 환경마다 다른 값을 이미지에 굽지 않고 배포 단계에서 주입하는 방법도 함께 다룹니다.
- `artifact/registry/01-03` Harbor 프로젝트 격리와 접근 제어. 프로젝트 단위 CVE Allowlist 가 시스템 전체 목록과 어떻게 다르게 적용되는지, 스캔 게이트가 기대대로 막지 않거나 막는 이유도 함께 다룹니다.
- `artifact/registry/01-04` Artifactory 와 build-info 추적. Xray 게이트도 함께 다룹니다.
- `artifact/registry/01-05` 객체 스토리지(MinIO) 산출물 보관
- `gitops/` Flux 편. 기존 Argo CD 시리즈 뒤에 이어 붙입니다.
- `crossplane/` Provider·XRD·Composition·v2 변경점과 Terraform·kro 비교
- `policy/` conftest·OPA 로 정책 검사, 변경 영향 분석과 위험 등급 게이트, GitHub Checks API
- `platform/` 개념 세 편과 Backstage 두 편입니다. Backstage 편은 `project/idp-lab/` 에서 직접 띄워 본 뒤에 씁니다.
  - 01-01 DevOps·SRE·플랫폼 엔지니어링의 역할 나눔과 IDP 와의 관계
  - 01-02 Platform as a Product, IDP 구성 요소와 배포 흐름, 셀프서비스, Golden Path
  - 01-03 성과 지표, MVP
  - 02-01 Backstage Software Catalog·Software Templates
  - 02-02 Backstage TechDocs·플러그인(Kubernetes 포함)·Permission Framework
- `governance/` ISMS 통제와 감사 증적, 변경 관리, 접근 권한 정기 검토 네 편
- `load-test/` k6 시나리오·threshold·CI 게이트
- `ansible/` 구성 자동화 (작성 예정)
  - 01 구조와 변수: inventory·group_vars·host_vars, 변수 우선순위, playbook·role·task·handler
  - 02 안전한 실행: 멱등성과 command·shell 모듈의 위험, Vault 로 민감한 값 다루기, `serial` 로 노드를 한 대씩 고치는 롤링
- `git/02-02` 머지 게이트(branch protection·required status checks)
- `gitops/01-06` 배포 후 검증. smoke·E2E 를 게이트로 거는 법
- `git/01-02` cherry-pick 이 diff 를 적용하는 원리
- `git/02-01` trunk-based development·GitHub Flow
- `jenkins/06-03` plugin 보안 업데이트 절차. 권고가 요구하는 core 최소 버전 확인, core 를 먼저 올리는 순서, Script Security·Groovy plugin 업데이트 뒤 Sandbox 승인 확인
- `jenkins/01-05` inbound agent 연결 끊김 진단. JNLP(TCP 포트)와 WebSocket 연결의 차이, 끊길 때 Controller·Agent 양쪽에서 볼 곳
- `artifact/container/03-06` 서드파티 이미지 안 소프트웨어(nginx·JDK)의 CVE 대상 판단과 베이스 이미지 패치 흐름
- `governance/` EOL 제품의 다단계 업그레이드: EOL(공식 패치·지원 종료)의 뜻, 수정 버전까지 거쳐야 하는 중간 정지 버전, 그동안의 임시 완화와 예외 만료 관리. GitLab·Harbor 구버전 같은 제품이 대상입니다.
- `helm/01-03` 보강: JVM 옵션처럼 한 줄 문자열 값을 values 에 적으면 차트 기본값에 덧붙지 않고 통째로 대체됩니다. 기존 `-Xms`·`-Xmx` 와 보안 옵션을 한 줄에 합쳐 적어야 하는 이유를 리스트 통째 대체와 함께 다룹니다.
- `terraform/` 선언형 IaC. state 파일·backend·lock, module 분리, 비밀 관리, PR 에서 `plan` 결과를 리뷰하고 승인 뒤 `apply` 를 실행하는 흐름(Atlantis)을 다룹니다. Crossplane 과의 비교는 `crossplane/` 편이 맡습니다.



## 다른 곳에 정본이 있는 주제

> 같은 주제를 다른 폴더가 이미 깊게 다루면 여기서 다시 쓰지 않고 링크만 둡니다.

- Argo CD 원리·Application·Sync·AppProject: [Argo CD: Up and Running 정독 노트](../book/argocd-up-and-running/README.md)
- 파이프라인 디자인 패턴과 안티패턴: [CI/CD 패턴 정독 노트](../book/cicd_cicd-patterns/)
- IaC 개념과 OIDC 임시 자격 증명: [Fundamentals of DevOps 정독 노트](../book/fdsd_fundamentals-devops/)
- 아티팩트 저장소 Nexus: [03_Nexus](../03_Nexus/)
- 취약점 스캔 원리·SBOM·서명: [Container Security 정독 노트](../../08_cloud/book/container-security/)
- 컨테이너 실행 명령·Podman·docker 그룹: [08_cloud 명령어 시트](../../08_cloud/docs/cmd/README.md), [nerdctl 시트](../../08_cloud/docs/cmd/container/03-01.nerdctl.md)
- 트래픽 미러링·A/B·피처 플래그: [Istio in Action 정독 노트](../../08_cloud/book/istio-in-action/)
- Java 빌드와 패키징(Gradle·Maven): [06_Build](../../01_language/java/06_Build/)



## 1차 자료

> 공식 문서와 명세입니다. 폴더마다 쓴 판은 그 폴더 README 와 노트의 `source` 에 있습니다.

- [Jenkins 문서](https://www.jenkins.io/doc/)
- [SonarQube Server 2026.1 문서](https://docs.sonarsource.com/sonarqube-server/2026.1/)
- [Helm 문서](https://helm.sh/docs/)
- [Argo Rollouts 문서](https://argo-rollouts.readthedocs.io/en/stable/)
- [OCI image-spec v1.1.1](https://github.com/opencontainers/image-spec/tree/v1.1.1), [distribution-spec v1.1.1](https://github.com/opencontainers/distribution-spec/blob/v1.1.1/spec.md), [runtime-spec v1.3.0](https://github.com/opencontainers/runtime-spec/tree/v1.3.0)



## 관련 문서

- [07_devops MOC](../README.md) — 대분류 지도
- [DevOps 개발 키워드](../devops-keywords.md) — 단계별 키워드와 노트 연결 표
