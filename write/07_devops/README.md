---
title: 07_devops MOC
tags: [moc, devops, jenkins, nexus]
status: final
related:
  - ./devops-keywords.md
  - ./docs/README.md
updated: 2026-12-20
---

# 07_devops

> CI/CD, 아티팩트 저장소, 정적 분석, 패키징·GitOps, IaC·시크릿·플랫폼 엔지니어링·운영 거버넌스 문서를 모읍니다.



## 경계 기준

Jenkins 파이프라인 그루비 작성법은 여기로 배치합니다. 반면 Jenkins가 만들어 낸 메트릭을 해석하는 대시보드 구성은 [`06_observability/`](../06_observability/)로 분류합니다.



## 키워드

### devops-keywords.md

키워드 파일: [devops-keywords.md](devops-keywords.md)

총 177개 가운데 필수 39·추천 99·선택 39개이며, 152개에 고유 문서 133편이 연결됐고 빈 필수 키워드는 1건입니다. `roadmap-coverage.mjs --roadmap devops` 는 낱말 454개를 집계했습니다(덮임 5 · 후보 71 · 없음 378).

| 묶음 | 키워드 (필수/추천/선택) | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|---|
| 1단계 · 전달 모델 | 12 (5/4/3) | 14편 | — |
| 2단계 · CI 파이프라인 | 26 (10/10/6) | 25편 | — |
| 3단계 · 산출물 | 15 (6/7/2) | 18편 | — |
| 4단계 · 패키징 | 17 (2/13/2) | 15편 | — |
| 5단계 · GitOps | 15 (4/9/2) | 18편 | — |
| 6단계 · 점진 배포 | 15 (6/5/4) | 15편 | — |
| 7단계 · 인프라를 코드로 | 14 (0/9/5) | 8편 | — |
| 8단계 · 파이프라인 보안 | 35 (6/20/9) | 22편 | 취약점 스캔 게이트 — JFrog Xray 의존성·이미지 CVE 차단 |
| 9단계 · 플랫폼 엔지니어링 | 17 (0/13/4) | 9편 | — |
| 10단계 · 운영 거버넌스 | 11 (0/9/2) | 13편 | — |



## 하위 폴더·문서 목록

- [`03_Nexus/`](03_Nexus/README.md) — 아티팩트 저장소 17편 (본문 12편 · 점검 5편)
- [`book/`](book/) — 단행본 정독 노트 4권 총 59편
  - [`aic_ai-infra-claude/`](book/aic_ai-infra-claude/README.md) — 《AI 인프라 — Claude로》 정독 노트 18편 (1~9장 완독, `roadmap.md` 별도)
  - [`argocd-up-and-running/`](book/argocd-up-and-running/README.md) — 《Argo CD: Up and Running》 정독 노트 16편 (1~14장 완독, 5단계 GitOps)
  - [`cicd_cicd-patterns/`](book/cicd_cicd-patterns/README.md) — 《CI/CD Design Patterns》 정독 노트 14편 (1~14장 완독)
  - [`fdsd_fundamentals-devops/`](book/fdsd_fundamentals-devops/README.md) — 《Fundamentals of DevOps and Software Delivery》 11편 (전권)
- [`docs/`](docs/README.md) — 공식 문서 기반 노트 14개 폴더 총 127편 (세부 지도: [docs/README.md](docs/README.md))
  - [`artifact/`](docs/artifact/README.md) — 16편 (`container/` 14 · `registry/` 2). 이미지 빌드·OCI 규격과 레지스트리 승격
  - [`cmd/`](docs/cmd/README.md) — 6편 (`image/` 6편). 컨테이너·K8s 명령은 [08_cloud 시트](../08_cloud/docs/cmd/README.md)
  - [`git/`](docs/git/README.md) — 3편. 덮어쓰기·복구, TBD·GitHub Flow, pre-commit·Gitleaks 시크릿 탐지
  - [`gitlab/`](docs/gitlab/README.md) — 1편. GitLab 구성 요소와 요청 경로 (19.8 공식 문서 기준)
  - [`gitops/`](docs/gitops/README.md) — 10편. 배포 전략·Argo Rollouts·smoke/E2E·k6, Kargo, Flux v2·Flagger
  - [`governance/`](docs/governance/README.md) — 3편. [패치·취약점 위험도](docs/governance/패치·취약점%20위험도.md), [변경 관리](docs/governance/변경%20관리.md), [OPA·conftest·PR 위험 등급 게이트](docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md)
  - [`gradle/`](docs/gradle/README.md) — 14편. 빌드 모델, 의존성·버전 해석, 저장소·캐시, Build Cache·소스셋, 패키징·CI
  - [`helm/`](docs/helm/README.md) — 14편. 릴리스·차트 작성·렌더 테스트·Hook·Helmfile·CRD·보안·리소스 편입
  - [`iac/`](docs/iac/README.md) — 5편. Terraform·Atlantis, Ansible·Role·Vault, Crossplane·Composition
  - [`jenkins/`](docs/jenkins/README.md) — 26편. Controller·Agent·Queue·Pipeline·Groovy·보안·운영·REST API·`wfapi`
  - [`kustomize/`](docs/kustomize/README.md) — 1편. base·overlay·patch 와 Helm 비교 ([Kustomize](docs/kustomize/Kustomize.md))
  - [`platform/`](docs/platform/README.md) — 6편. DevOps·SRE·IDP·Golden Path·Toil, API·Event·Argo Events·Workflows
  - [`secrets/`](docs/secrets/README.md) — 3편. CI-CD·GitOps 자격증명 통합, 시크릿 관리 패턴 비교, 암호화 키 수명주기
  - [`sonarqube/`](docs/sonarqube/README.md) — 19편. 정적 분석, Quality Gate, Issue·Hotspot, CI·Web API, 운영 (2026.1 LTA)



## 예정 주제 — 플랫폼 엔지니어링

> 플랫폼·IDP 개념(`docs/platform/` `01-xx`·`03-xx`), Crossplane(`docs/iac/03-01`), Flux v2(`docs/gitops/03-01`), OPA·conftest 정책 게이트(`docs/governance/OPA·conftest·PR 위험 등급 게이트.md`)는 작성 완료되었습니다. 아래는 남은 Backstage·정독·실습 자리입니다.

| 자리 | 넣을 문서 | 키워드 |
|---|---|---|
| [`docs/platform/`](docs/platform/README.md) (`01-xx`·`03-xx` 작성됨) | `02-xx` Backstage 공식 문서 정독 2편(`02-01.Backstage Software Catalog·Software Templates.md`, `02-02.Backstage TechDocs·플러그인·Permission Framework.md`). `project/idp-lab/` 에서 직접 띄워 본 뒤에 씁니다 | 9단계 Backstage 네 행 |
| `book/{슬러그}/` | 《Team Topologies》나 《Platform Engineering on Kubernetes》를 정독하면 책마다 한 폴더 | 9단계 플랫폼 팀 |
| `project/idp-lab/` | Backstage 템플릿 → 저장소 생성 → CI → Harbor → Argo CD → Crossplane → OpenTelemetry 를 한 흐름으로 잇는 실습 기록. 코드는 `runners-lab` 저장소에 두고 도메인과 이름은 `study-lab` 스킬로 정합니다 | 9단계 "버튼 하나로 서비스 만들기" |

포털만 띄우면 IDP 가 되지 않습니다. `project/idp-lab/` 은 카탈로그 등록에서 리소스 생성까지 한 요청으로 잇는 것을 끝 조건으로 둡니다. Backstage `02-xx` 두 편은 이 랩에서 직접 띄워 본 뒤에 씁니다.

경계는 이렇습니다.

- Custom Controller·Operator 를 Go 로 직접 짜는 일: [`08_cloud/`](../08_cloud/README.md)
- 플랫폼이 내보내는 관측 신호: [`06_observability/`](../06_observability/README.md)
- AI 장애 분석 봇과 모델 서빙: [`10_AI/`](../10_AI/README.md)



## 예정 주제 — 운영 거버넌스·실습 랩

> `변경 관리`, `패치·취약점 위험도`, `OPA·conftest·PR 위험 등급 게이트`([`docs/governance/`](docs/governance/README.md))와 `k6 부하 테스트·성능 회귀 게이트`([`docs/gitops/01-07`](docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md))는 작성 완료되었습니다. 아래는 남은 인증·감사·권한 검토 문서와 롤백 실습 자리입니다.

| 자리 | 범위 | 남은 후보 |
|---|---|---|
| [`docs/governance/`](docs/governance/README.md) (3편 작성) | 보안 인증 통제와 감사 증적 | `ISMS·ISMS-P·ISO 27001 통제와 인프라 증적.md`, `감사 증적.md` |
| [`docs/governance/`](docs/governance/README.md) (3편 작성) | 권한의 주기 점검 | `접근 권한 정기 검토.md` |
| `project/rollback-lab/` | 부하와 장애 주입에서 자동 롤백까지 한 흐름으로 실측. 코드는 `runners-lab` 저장소에 둡니다 | `01-01.실습 - 부하와 장애 주입으로 자동 롤백.md` |

경계는 이렇습니다.

- 장애의 탐지·대응·복구·회고: [`06_observability/`](../06_observability/README.md) 의 [`docs/incident-management/`](../06_observability/docs/incident-management/README.md) 폴더가 맡습니다. 변경 관리는 [`docs/governance/`](docs/governance/README.md) 에 둡니다.
- 롤백 수단과 자동 판정 설정: 기존 [`docs/gitops/`](docs/gitops/README.md) 가 정본이라 다시 쓰지 않습니다.
- 장애 주입 도구(Istio·Chaos Mesh): [`08_cloud/docs/`](../08_cloud/docs/README.md) 가 맡습니다.
- 클라우드 공급자의 권한·감사 로그 설정: [`08_cloud/docs/public-cloud/`](../08_cloud/docs/public-cloud/README.md) 에 둡니다. `docs/governance/` 는 무엇을 검토하고 어떤 증적을 남길지까지 다룹니다.
- 계정 생성·회수(SSO·SCIM): [02_os/docs/identity-access/](../02_os/docs/identity-access/README.md) 가 맡습니다.
