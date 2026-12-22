# IaC·공급망 CI/CD·가드레일

> [상위 방향](../../goal.md)을 이직 역량 강화 중기 1순위인 IaC·공급망 CI/CD·실행 계층 가드레일에 적용한다. [security-pki-mtls](../security-pki-mtls/goal.md) 완주 뒤 Terraform·AWS 소규모 실증·GitHub Actions·공급망 보안·AI-Ops 가드레일 공백을 메운다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/cicd-iac-guardrails/` 으로 이동



## 최종 목표

- Terraform 계층 모듈·Remote State 잠금·드리프트 감지를 GCP 와 소규모 AWS 환경에서 직접 검증한다.
- ForceNew·In-Place 경계, Blast Radius 분리, State 평문 비밀 방어 기준을 3분 안에 말로 설명한다.
- GitHub Actions Reusable Workflows(OIDC)와 원격 캐시 벤치마크를 `k8s-practice-app`(앱 CI)과 `k8s-practice-manifest`(플랫폼·인프라)에서 E2E 로 증명한다.
- Trivy·Syft SBOM·Cosign 공급망 보안 게이트로 이미지 취약점·서명 검증을 자동화한다.
- 읽기 전용 RBAC·`fail-closed` 훅·OPA/`conftest` 실행 계층 물리 차단을 구현하고 차단율·오차단율을 계측한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | GCP 실습 인프라 모듈을 네트워크·컴퓨트 계층으로 분리한다. GCS Remote State 잠금, `terraform plan -detailed-exitcode` 드리프트 감지, `metadata_startup_script` 대 `metadata` ForceNew 경계를 실측하고 검증 직후 `destroy` 한다. 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다. |
| **G2** | 1주차 후반 (+8d) | - | AWS 소규모 Terraform PoC(VPC·서브넷·SG/NACL·최소 권한 IAM·S3 네이티브 잠금 `use_lockfile = true`)를 당일 `plan → apply → 드리프트 확인 → destroy` 로 1회 실측한다. GCP 와 1:1 매핑을 정리하고 경력 기재 제외 및 학습·PoC 방어선을 명시한다. 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다. |
| **G3** | 2주차 (+15d) | - | GitHub Actions Reusable Workflows(`workflow_call`·OIDC)와 Git SHA/digest 불변 태그 파이프라인을 구축한다. BuildKit 레지스트리 캐시 `mode=min` 대 `mode=max` 와 Gradle Remote Build Cache 콜드/웜 p50·p95·적중률을 정량 벤치마크한다. Trivy CVE/Misconfig·Syft SBOM·Cosign 서명 검증 공급망 게이트를 연동한다. 취약점 발견 → 베이스 이미지 `digest` 교체 → 재빌드·재배포 → 재검사를 한 번 완주한다. 서비스 유형별 `Jenkinsfile` 의 중복을 버전 고정 Shared Library 로 묶고, 컨트롤러 설정은 JCasC, 빌드는 동적 Pod 로 재현해 GitHub Actions 재사용 워크플로와 비교한다. 3분 구두 방어와 시나리오 발전 메모를 마친다. |
| **G4** | 3주차 (+21d) | - | AI 운영 에이전트·CI 파이프라인 실행 계층 물리 차단 PoC 를 구현한다. 읽기 전용 `ServiceAccount` RBAC(Secret 제외), 파괴 명령 차단 `PreToolUse` `fail-closed` exit 2 훅, 상태 갱신 원자 롤백 단위 테스트를 검증한다. OPA/`conftest` CI Policy-as-Code로 외부 이미지·`latest`·취약 설정 차단율과 오차단율을 계측하고 3분 구두 방어와 시나리오 발전 메모를 마친다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화·대조가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · GCP Terraform 계층 모듈·Remote State·드리프트 (G1)**
  - [iac/01-01](../../../07_devops/docs/iac/01-01.Terraform%20State·Module·비밀%20관리.md) — Terraform State 잠금·계층 모듈·비밀 방어
  - [iac/01-02](../../../07_devops/docs/iac/01-02.Atlantis·IaC%20PR%20GitOps와%20드리프트%20제어.md) — IaC PR GitOps 흐름과 드리프트 제어
  - [fdsd/02-01](../../../07_devops/book/fdsd_fundamentals-devops/02-01.How%20to%20Manage%20Your%20Infrastructure%20as%20Code.md) — IaC 설계 원칙과 상태 관리 기초
  - [fdsd/06-01](../../../07_devops/book/fdsd_fundamentals-devops/06-01.How%20to%20Work%20with%20Multiple%20Teams%20and%20Environments.md) — 환경 분리와 Blast Radius 경계
- **2단계 · AWS 소규모 Terraform PoC·GCP 1:1 매핑 (G2)**
  - [networking-and-kubernetes/06-01](../../../08_cloud/book/networking-and-kubernetes/06-01.AWS%20네트워킹과%20EKS%20—%20VPC%20부품으로%20조립하는%20클러스터.md) — AWS VPC·서브넷·SG/NACL 5가지 차이
  - [public-cloud/AWS 비용 최적화](../../../08_cloud/docs/public-cloud/AWS%20비용%20최적화·태깅.md) — 태깅·단일 PoC 비용 통제 기준
  - [public-cloud/GCP IAP·AWS SSM](../../../08_cloud/docs/public-cloud/GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.md) — GCP·AWS 접근 제어 1:1 대조
  - [fdsd/08-01](../../../07_devops/book/fdsd_fundamentals-devops/08-01.How%20to%20Secure%20Communication%20and%20Storage.md) — 최소 권한 IAM·전송/저장 보안
- **3단계 · GitHub Actions OIDC·원격 캐시·공급망 게이트·Jenkins 표준화 (G3)**
  - [secrets/01-01](../../../07_devops/docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md) — OIDC 단기 토큰과 CI/CD 자격증명 통합
  - [artifact/container/01-05](../../../07_devops/docs/artifact/container/01-05.빌드%20캐시·원격%20레지스트리·PV%20관리.md) — BuildKit 원격 레지스트리 캐시(`mode=min`/`max`)
  - [artifact/container/03-01](../../../07_devops/docs/artifact/container/03-01.이미지%20구조·digest.md) — 불변 digest 와 레이어 구조
  - [artifact/registry/01-02](../../../07_devops/docs/artifact/registry/01-02.같은%20digest%20로%20환경%20승격.md) — 같은 digest 기반 환경 승격
  - [gradle/04-02](../../../07_devops/docs/gradle/04-02.Build%20Cache%20심화.md) — Gradle Remote Build Cache 적중 조건·계측
  - [cmd/image/trivy](../../../07_devops/docs/cmd/image/trivy.md) — Trivy CVE·Misconfig 스캔 참조 시트
  - [cmd/image/cosign](../../../07_devops/docs/cmd/image/cosign.md) — Cosign 서명·검증 참조 시트
  - [fdsd/05-01](../../../07_devops/book/fdsd_fundamentals-devops/05-01.How%20to%20Set%20Up%20CI%20CD.md) — CI/CD 파이프라인 구성 원칙
  - [jenkins/05-02](../../../07_devops/docs/jenkins/05-02.Shared%20Library.md) — 공통 파이프라인 분리(`vars/`·`src/`·`resources/`), 버전 고정, Trusted/Sandbox 경계
  - [jenkins/07-01](../../../07_devops/docs/jenkins/07-01.K8s%20위%20Jenkins·동적%20Pod.md) — Helm 차트와 JCasC 경계, 동적 Pod 생성·연결 흐름, 캐시 볼륨·Agent 격리
  - [jenkins/07-02](../../../07_devops/docs/jenkins/07-02.설정을%20코드로%20관리하는%20JCasC.md) — 전역 설정의 YAML 코드화, reload·재기동 재적용, 외부 Secret 치환과 엄격 모드
- **4단계 · 실행 계층 물리 차단·Policy-as-Code 가드레일 (G4)**
  - [governance/OPA·conftest](../../../07_devops/docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md) — OPA/`conftest` CI 정책 게이트
  - [governance/패치·취약점 위험도](../../../07_devops/docs/governance/패치·취약점%20위험도.md) — 취약점 위험도 판정과 차단 기준
  - [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md) — 읽기 전용 `ServiceAccount` RBAC 최소 권한
  - [security/03-01](../../../08_cloud/docs/kubernetes/security/03-01.Kyverno·Admission%20파이프라인과%20정책%20강제.md) — Admission 단계 정책 강제 비교
  - [claude-code/04-01](../../../10_AI/docs/claude-code/04-01.Hooks.md) — `PreToolUse` `fail-closed` 훅 실행 경계

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1~2단계 보조 | [iac/03-01](../../../07_devops/docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md) · [cicd-patterns/10-01](../../../07_devops/book/cicd_cicd-patterns/10-01.Deployment%20Strategies%20Creational%20CICD%20with%20Cloud%20Providers.md) · [public-cloud/AWS VPC·Transit Gateway·PrivateLink](../../../08_cloud/docs/public-cloud/AWS%20VPC·Transit%20Gateway·PrivateLink.md) · [public-cloud/K8s FinOps](../../../08_cloud/docs/public-cloud/K8s%20FinOps·OpenCost·Right-sizing.md) | Terraform 대 Crossplane 비교, 클라우드별 IaC 패턴, 멀티 VPC·하이브리드 연결, 비용 산정 기준을 대조할 때 |
| 3단계 CI 패턴·Jenkins | [jenkins/06-01](../../../07_devops/docs/jenkins/06-01.인증·인가와%20시크릿.md) · [jenkins/06-02](../../../07_devops/docs/jenkins/06-02.빌드%20격리·공격%20표면.md) · [cicd-patterns/05-01](../../../07_devops/book/cicd_cicd-patterns/05-01.Exploring%20Structural%20CICD%20Design%20Patterns.md) · [cicd-patterns/13-01](../../../07_devops/book/cicd_cicd-patterns/13-01.Exploring%20Anti-Patterns%20for%20CICD%20Design%20Pattern%20Deployments.md) | Jenkins 인증·시크릿·빌드 격리, GitHub Actions Reusable Workflows 와 CI/CD 패턴·안티패턴을 비교할 때 |
| 3단계 캐시·공급망·시크릿 | [cmd/image/buildkit](../../../07_devops/docs/cmd/image/buildkit.md) · [cmd/image/buildx](../../../07_devops/docs/cmd/image/buildx.md) · [gradle/03-01](../../../07_devops/docs/gradle/03-01.저장소와%20캐시.md) · [secrets/01-02](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) · [secrets/01-03](../../../07_devops/docs/secrets/01-03.암호화%20키%20수명주기와%20회전·폐기%20정책.md) · [git/03-01](../../../07_devops/docs/git/03-01.pre-commit·Gitleaks·CI%20시크릿%20탐지.md) · [cks-study-guide/06-02](../../../08_cloud/book/cks-study-guide/06-02.믿을%20수%20있는%20이미지만%20들이기%20—%20서명·digest·레지스트리%20허용%20목록·Trivy.md) | BuildKit/Buildx 플래그, Gradle 캐시 기초, 시크릿 회전·탐지, 이미지 서명·허용 목록을 보강할 때 |
| 4단계 GitOps·거버넌스 | [gitops/01-02](../../../07_devops/docs/gitops/01-02.Argo%20CD·Argo%20Rollouts%20—%20동기화·점진적%20배포의%20역할%20나눔.md) · [gitops/01-04](../../../07_devops/docs/gitops/01-04.배포%20롤백%20정책·메커니즘.md) · [gitops/02-01](../../../07_devops/docs/gitops/02-01.환경%20승격과%20Kargo%20—%20저장소%20구조와%20승격의%20역할%20나눔.md) · [argocd/06-02](../../../07_devops/book/argocd-up-and-running/06-02.SSO%20연결과%20RBAC%20—%20Dex·직접%20OIDC·역할과%20정책.md) · [argocd/09-02](../../../07_devops/book/argocd-up-and-running/09-02.SSH%20인증과%20배포%20신뢰%20—%20자격%20증명%20템플릿·GPG%20서명%20검증·Sync%20Impersonation.md) · [governance/변경 관리](../../../07_devops/docs/governance/변경%20관리.md) · [cicd-patterns/11-01](../../../07_devops/book/cicd_cicd-patterns/11-01.Auditing%20and%20Assessment%20of%20Design%20Patterns.md) | GitOps 동기화·롤백·RBAC·서명 검증, 변경 관리 감사 기준을 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - HashiCorp Terraform Docs(State Locking·`gcs`/`s3` `use_lockfile`·Lifecycle/ForceNew)
  - Google Cloud Terraform Provider · AWS Terraform Provider Docs
  - GitHub Actions Docs(Reusable Workflows `workflow_call`·OIDC Federation)
  - Docker BuildKit Cache Spec · Gradle Build Cache User Manual
  - Aqua Trivy · Anchore Syft(SPDX/CycloneDX SBOM) · Sigstore Cosign Docs
  - Open Policy Agent(Rego) · `conftest` · Kubernetes RBAC Docs
- **실습 코드 저장소**
  - 앱 CI·빌드 캐시 워크플로우는 [`k8s-practice-app`](https://github.com/scofe97/k8s-practice-app)에서 관리한다. Terraform 모듈(`infra/`)·공급망 게이트·OPA(`platform/`·`scripts/`)·가드레일 훅 PoC(`labs/`)는 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)에 둔다.
- **제외 범위**
  - 대규모 AWS 상용 EKS·멀티 어카운트 구축
  - CSAP/ISMS-P 공식 심사 대응
  - 상용 유료 CSPM 도구
  - 분산 빌드 실행 엔진의 백엔드 구현(대기열 정원·DB 락·재시도 상태 머신)은 다루지 않는다.



## 공부 방식

읽고 끝내지 않는다. DevOps·SRE 핵심 공백 해소와 면접 추가 질문 공세 방어를 위해 아래 5단 흐름과 비용·저장소 원칙을 지킨다.

- 예측 먼저 → 구축·관측 → 깨뜨리기 실험 → 증상 역색인 → 사흘 뒤 블라인드 드릴
- 단계별 3분 면접 구두 방어 및 이력서 시나리오 발전 포인트 메모
- 실습 환경·비용: GCP 1모듈 직렬(`apply→완주→destroy`, `pd-standard`, 월 ₩50,000 상한)로 고정비를 최소화한다. AWS 소규모 PoC 는 당일 `apply→검증→destroy` 로 끝낸다.
- 포트폴리오 관리: 실전 수행 코드와 워크플로우는 `k8s-practice-app`(앱 소스·CI)과 `k8s-practice-manifest`(`infra/`, `platform/`, `labs/`, `scripts/`)로 나눠 관리한다. `write/` 에는 개념·검증 기록만 둔다.



## 진행 상태 정본

- `write/_growth/tracks/cicd-iac-guardrails/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/cicd-iac-guardrails/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
