---
title: 07_devops MOC
tags: [moc, devops, jenkins, nexus]
status: final
related: []
updated: 2026-12-15
---

# 07_devops

> CI/CD, 아티팩트 저장소, 정적 분석 도구의 운영·확장 문서를 모읍니다. Jenkins 중심입니다.



## 경계 기준

Jenkins 파이프라인 그루비 작성법은 여기로 배치합니다. 반면 Jenkins가 만들어 낸 메트릭을 해석하는 대시보드 구성은 [`06_observability/`](../06_observability/)로 분류합니다.



## 키워드

### devops-keywords.md

키워드 파일: [devops-keywords.md](devops-keywords.md)

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · 전달 모델 | 7편 | 브랜치 전략 · trunk-based development · 짧은 브랜치 수명 · GitHub Flow |
| 2단계 · CI 파이프라인 | 24편 | Docker with Pipeline — 컨테이너 기반 빌드 격리 · 머지 게이트 — branch protection · required status checks 로 실패한 PR 병합 차단 |
| 3단계 · 산출물 | 10편 | 빌드 도구 선택과 컨테이너화 — Gradle · Maven · npm · Build Once, Deploy Many — 같은 digest 를 staging 에서 prod 로 승격 · 환경마다 다른 값은 이미지에 굽지 않고 배포 단계에서 환경변수로 주입 |
| 4단계 · 패키징 | 12편 | — |
| 5단계 · GitOps | 14편 | 환경 승격 파이프라인 — 저장소 분리 · staging→prod 승격 |
| 6단계 · 점진 배포 | 9편 | 배포 후 검증 — smoke test · E2E(Playwright) · 배포 검증 게이트 · Expand and Contract — DB 스키마 변경과 버전 공존 · dual write · backfill |
| 7단계 · 인프라를 코드로 | 2편 | — |
| 8단계 · 파이프라인 보안 | 17편 | 취약점 스캔 게이트 — JFrog Xray 의존성·이미지 CVE 차단 |
| 9단계 · 플랫폼 엔지니어링 | 3편 | — |
| 10단계 · 운영 거버넌스 | 10편 | — |



## 하위 폴더·문서 목록

- [`03_Nexus/`](03_Nexus/) — 아티팩트 저장소
- [`book/`](book/) — 단행본 정독 노트
  - [`argocd-up-and-running/`](book/argocd-up-and-running/README.md) — 《Argo CD: Up and Running》 정독 노트 16편 (5단계 GitOps)
- [`docs/`](docs/) — 공식 문서 기반 노트
  - [`jenkins/`](docs/jenkins/README.md) — Jenkins 구조·엔진·Pipeline·Groovy 확장·보안·운영·REST API 를 원리 중심으로 다룬 22편
  - [`artifact/`](docs/artifact/README.md) — 빌드 산출물·OCI 명세(`container/`)와 레지스트리 복제·프록시 캐시(`registry/`) 운영 개념
  - [`sonarqube/`](docs/sonarqube/README.md) — 정적 분석, Quality Gate, CI 연계, Web API (2026.1 LTA 기준 19편)
  - [`helm/`](docs/helm/README.md) — Helm 개념 폴더. 주제별 여덟 편과 Helmfile (4단계 패키징·7단계 인프라를 코드로)
  - [`kustomize/`](docs/kustomize/README.md) — Kustomize 개념 폴더. 환경별 차이를 patch 로 관리하는 한 편 (4단계 패키징·7단계 인프라를 코드로)
  - [`gitops/`](docs/gitops/README.md) — GitOps·Argo Rollouts 배포 전략·검증·롤백 정책 시리즈 여섯 편. 01 묶음 네 편과 02 묶음(환경 승격·Kargo) 두 편
    - [01-01. 배포 전략 비교 — Rolling·Recreate·Blue-Green·Canary·A-B·Shadow](docs/gitops/01-01.%EB%B0%B0%ED%8F%AC%20%EC%A0%84%EB%9E%B5%20%EB%B9%84%EA%B5%90%20%E2%80%94%20Rolling%C2%B7Recreate%C2%B7Blue-Green%C2%B7Canary%C2%B7A-B%C2%B7Shadow.md)
    - [01-02. Argo CD·Argo Rollouts — 동기화·점진적 배포의 역할 나눔](docs/gitops/01-02.Argo%20CD%C2%B7Argo%20Rollouts%20%E2%80%94%20%EB%8F%99%EA%B8%B0%ED%99%94%C2%B7%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%EC%9D%98%20%EC%97%AD%ED%95%A0%20%EB%82%98%EB%88%94.md)
    - [01-03. 배포 검증·자동 롤백 — Health Check·Analysis](docs/gitops/01-03.%EB%B0%B0%ED%8F%AC%20%EA%B2%80%EC%A6%9D%C2%B7%EC%9E%90%EB%8F%99%20%EB%A1%A4%EB%B0%B1%20%E2%80%94%20Health%20Check%C2%B7Analysis.md)
    - [01-04. 배포 롤백 정책·메커니즘](docs/gitops/01-04.%EB%B0%B0%ED%8F%AC%20%EB%A1%A4%EB%B0%B1%20%EC%A0%95%EC%B1%85%C2%B7%EB%A9%94%EC%BB%A4%EB%8B%88%EC%A6%98.md)
    - [02-01. 환경 승격과 Kargo — 저장소 구조와 승격의 역할 나눔](docs/gitops/02-01.%ED%99%98%EA%B2%BD%20%EC%8A%B9%EA%B2%A9%EA%B3%BC%20Kargo%20%E2%80%94%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EC%8A%B9%EA%B2%A9%EC%9D%98%20%EC%97%AD%ED%95%A0%20%EB%82%98%EB%88%94.md)
    - [02-02. Kargo Warehouse·Freight·Stage — 소스 감시에서 승격 검증까지](docs/gitops/02-02.Kargo%20Warehouse%C2%B7Freight%C2%B7Stage%20%E2%80%94%20%EC%86%8C%EC%8A%A4%20%EA%B0%90%EC%8B%9C%EC%97%90%EC%84%9C%20%EC%8A%B9%EA%B2%A9%20%EA%B2%80%EC%A6%9D%EA%B9%8C%EC%A7%80.md)
  - [`governance/`](docs/governance/README.md) — 보안 인증 통제·감사 증적·변경·패치·권한 검토 ([패치·취약점 위험도](docs/governance/%ED%8C%A8%EC%B9%98%C2%B7%EC%B7%A8%EC%95%BD%EC%A0%90%20%EC%9C%84%ED%97%98%EB%8F%84.md) 1편 작성)
  - [`cmd/`](docs/cmd/README.md) — DevOps 명령어 시트. 도구별 분류와 후보 명령 (시트는 아직 없음). 컨테이너·쿠버네티스 명령은 [08_cloud 의 시트](../08_cloud/docs/cmd/README.md)



## 예정 주제 — 플랫폼 엔지니어링

> 개발자가 인프라팀에 요청하지 않고 서비스를 만들고 배포하게 해 주는 내부 플랫폼(IDP, Internal Developer Platform)을 배울 자리입니다. 키워드는 [devops-keywords.md](devops-keywords.md) 9단계와 5·7·8단계에 새로 넣은 행에 있습니다.

아래 폴더는 첫 문서를 쓸 때 만듭니다.

| 자리 | 넣을 문서 | 키워드 |
|---|---|---|
| `docs/platform/` | `01-xx` 는 DevOps·SRE·플랫폼 엔지니어링의 역할 나눔, IDP 구성 요소, 셀프서비스와 Golden Path, 플랫폼 성과 지표, MVP 로 시작하는 법을 여러 출처로 묶은 개념 노트입니다. `02-xx` 는 Backstage 공식 문서 정독으로, Software Catalog 와 Entity 관계, Software Templates 와 커스텀 action, TechDocs·플러그인·Permission Framework 순서입니다. `02-xx` 는 `project/idp-lab/` 에서 직접 띄워 본 뒤에 씁니다 | 1단계 역할 나눔 · 9단계(Backstage 네 행 포함) |
| `docs/crossplane/` | Crossplane 공식 문서 정독. Provider·Managed Resource → XRD·Composition·Function → v2 변경점 → Terraform·kro 와의 비교 순서 | 7단계 |
| `docs/gitops/` (있음) | Flux 편을 기존 Argo CD 시리즈 뒤에 이어 붙입니다 | 5단계 Flux |
| `docs/policy/` | conftest·OPA 로 CI 에서 정책 검사, 변경 영향 분석과 위험 등급 게이트, GitHub Checks API, AI 점수와 결정론적 정책의 분리 | 8단계 뒤쪽 다섯 행 |
| `book/{슬러그}/` | 《Team Topologies》나 《Platform Engineering on Kubernetes》를 정독하면 책마다 한 폴더 | 9단계 플랫폼 팀 |
| `project/idp-lab/` | Backstage 템플릿 → 저장소 생성 → CI → Harbor → Argo CD → Crossplane → OpenTelemetry 를 한 흐름으로 잇는 실습 기록. 코드는 `~/study/runners-lab/` 에 두고 도메인과 이름은 `study-lab` 스킬로 정합니다 | 9단계 "버튼 하나로 서비스 만들기" |

읽는 순서는 `docs/platform/` 의 `01-xx` 개념 편이 먼저입니다. 플랫폼이 풀 문제를 세운 뒤 Backstage 와 `docs/crossplane/` 로 포털과 인프라 추상화를 익힙니다. 마지막으로 `project/idp-lab/` 에서 둘을 잇습니다. Backstage 를 다루는 `02-xx` 편은 이 랩에서 직접 띄워 본 뒤에 씁니다. 포털만 띄우면 IDP 가 되지 않습니다. 그래서 랩은 카탈로그 등록에서 리소스 생성까지 한 요청으로 이어지는지를 끝 조건으로 둡니다.

경계는 이렇습니다.

- Custom Controller·Operator 를 Go 로 직접 짜는 일: [`08_cloud/`](../08_cloud/README.md)
- 플랫폼이 내보내는 관측 신호: [`06_observability/`](../06_observability/README.md)
- AI 장애 분석 봇과 모델 서빙: [`10_AI/`](../10_AI/README.md)



## 예정 주제 — 운영 거버넌스·부하 테스트·롤백

> 변경을 승인하고 증적을 남기는 일과, 부하·장애를 걸어 롤백 판정을 확인하는 일을 배울 자리입니다. 위 `docs/platform/` 의 첫 편 후보도 여기에 적습니다.

`docs/governance/` 는 폴더 README 만 먼저 두었고, 나머지 폴더는 첫 문서를 쓸 때 만듭니다. `docs/governance/` 는 골라 읽는 단독 편이라 번호를 붙이지 않습니다.

| 자리 | 범위 | 첫 편 후보 |
|---|---|---|
| [`docs/governance/`](docs/governance/README.md) (1편 작성) | 보안 인증 통제와 감사 증적 | `ISMS·ISMS-P·ISO 27001 통제와 인프라 증적.md`, `감사 증적.md` |
| [`docs/governance/`](docs/governance/README.md) (1편 작성) | 변경·패치와 권한의 주기 점검 | [패치·취약점 위험도.md](docs/governance/%ED%8C%A8%EC%B9%98%C2%B7%EC%B7%A8%EC%95%BD%EC%A0%90%20%EC%9C%84%ED%97%98%EB%8F%84.md) (작성됨), `변경 관리.md`, `접근 권한 정기 검토.md` |
| `docs/load-test/` | 부하 결과를 통과·실패 판정으로 바꾸기 | `k6 시나리오·threshold·CI 게이트.md` |
| `project/rollback-lab/` | 부하와 장애 주입에서 자동 롤백까지 한 흐름으로 실측. 코드는 `~/study/runners-lab/` 에 둡니다 | `01-01.실습 - 부하와 장애 주입으로 자동 롤백.md` |
| `docs/platform/` | 위 「플랫폼 엔지니어링」 표의 개념 노트를 `01-xx` 세 편 연재로 나누고, Backstage 두 편을 `02-xx` 로 둠. `02-xx` 는 `project/idp-lab/` 에서 직접 띄워 본 뒤에 씁니다 | `01-01.DevOps·SRE·플랫폼 엔지니어링.md` → `01-02.IDP·셀프서비스·Golden Path.md` → `01-03.플랫폼 성과 지표·MVP.md` → `02-01.Backstage Software Catalog·Software Templates.md` → `02-02.Backstage TechDocs·플러그인·Permission Framework.md` |

경계는 이렇습니다.

- 장애의 탐지·대응·복구·회고: [`06_observability/`](../06_observability/README.md) 의 [`docs/incident-management/`](../06_observability/docs/incident-management/README.md) 폴더가 맡습니다. 변경 관리는 [`docs/governance/`](docs/governance/README.md) 에 둡니다.
- 롤백 수단과 자동 판정 설정: 기존 [`docs/gitops/`](docs/gitops/README.md) 가 정본이라 다시 쓰지 않습니다.
- 장애 주입 도구(Istio·Chaos Mesh): [`08_cloud/docs/`](../08_cloud/docs/README.md) 가 맡습니다.
- 클라우드 공급자의 권한·감사 로그 설정: [`08_cloud/docs/public-cloud/`](../08_cloud/docs/public-cloud/README.md) 에 둡니다. `docs/governance/` 는 무엇을 검토하고 어떤 증적을 남길지까지 다룹니다.
- 계정 생성·회수(SSO·SCIM): [02_os/docs/identity-access/](../02_os/docs/identity-access/README.md) 가 맡습니다.
