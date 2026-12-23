# K8s Day2·eBPF·FinOps

> Kubernetes Day-2 운영·Cilium eBPF·점진 배포·FinOps 트랙(이직 역량 강화 장기 1순위·시니어 차별화)으로, [상위 방향](../../goal.md)(변하지 않는 근본)을 이어 단기·중기 완주 후 eBPF 데이터플레인·부하 기반 자동 롤백·무중단 업그레이드·스토리지 복구·비용 최적화를 실증한다.

## 일정

- **예상 기간**: 28~35d (4~5주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-ops-advanced/` 으로 이동



## 최종 목표

- `kube-proxy`(`iptables`) 대비 Cilium eBPF·Hubble 과 `kubeProxyReplacement` 성능 차이를 실측해 설명한다.
- Cilium Gateway API·Falco eBPF 룰의 인가·보안 경계와 사이드카 제거 절감 효과를 실측한다.
- Argo Rollouts 카나리 자동 롤백(k6 부하)과 OpenCost Right-sizing FinOps 를 직접 구축해 정량 지표로 검증한다.
- 컨트롤 플레인 업그레이드·`etcd NOSPACE`·PDB/`drain` 교착·StatefulSet PVC 백업/롤백을 깨뜨리고 복구한다.
- 전 구간의 설계 선택과 장애·비용 트레이드오프를 실측 근거로 면접 꼬리질문에 3분 안에 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1~2주차 (+12d) | - | Cilium eBPF 랩에서 `kubeProxyReplacement: false` vs `true` 지연(p50/p99)·CPU·`hubble observe` 를 비교 실측한다. L2 ARP 충돌 재현, `CiliumEnvoyConfig`/Gateway API 인가 동등성·사이드카 제거 리소스 절감 실측, Falco eBPF 커스텀 룰 오탐/미탐 가드레일 검증과 3분 구두 방어·시나리오 발전 메모를 마친다. |
| **G2** | 3주차 (+20d) | - | Argo Rollouts + k6 부하 자동 롤백 랩에서 카나리 단계 승격과 오류율·지연 임계 초과 시 `AnalysisTemplate` 자동 롤백을 실증한다. 실제 롤백 소요 시간·TPS·p95 정량 계측과 3분 구두 방어·시나리오 발전 메모를 마친다. |
| **G3** | 4주차 (+28d) | - | Day-2 장애·업그레이드·스토리지 복구 랩에서 `kubeadm` 마이너 업그레이드, `etcd NOSPACE` 알람·압축·디프래그, `NotReady`·PDB/`drain` 교착을 실측한다. Jenkins 컨트롤러를 대표 대상으로 `StatefulSet` `replicas=0` → PVC 백업 → 코어 업그레이드 실패 주입 → PVC 롤백 리허설을 수행한다. `Retain` `Released` PV 탐지·정리와 3분 구두 방어·시나리오 발전 메모를 마친다. |
| **G4** | 5주차 (+35d) | - | K8s FinOps·Right-sizing 랩에서 OpenCost 설치·네임스페이스/워크로드 비용 배분·유휴 리소스 적정화를 실측하고 클라우드 컴퓨트·스토리지 비용 모델을 대조 정리한다. 3분 구두 방어·시나리오 발전 메모 완료 후 GCP 모듈을 즉시 `terraform destroy` 한다. |



## 학습 문서·자료

단기·중기 트랙 완주 뒤 시니어 차별화 영역을 장애·성능·비용 실증으로 소화한다. 단계별 필수 정본·표적 복습을 먼저 읽고 선택 문서는 막히거나 심화·비교가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본·복습)

- **1단계 · Cilium eBPF·Hubble·Gateway API·Falco (G1)**
  - 필수 정본
    - [cilium-up-and-running/01-01](../../../08_cloud/book/cilium-up-and-running/01-01.Cilium%20은%20eBPF%20데이터패스로%20iptables%20기반%20CNI%20의%20한계를%20넘는다.md) — eBPF 데이터패스 vs `iptables` CNI
    - [cilium-up-and-running/06-01](../../../08_cloud/book/cilium-up-and-running/06-01.Cilium%20은%20kube-proxy%20를%20eBPF%20로%20대신하고%20외부%20서비스에%20IP%20와%20경로를%20붙인다.md) — `kubeProxyReplacement`·서비스 라우팅
    - [cilium-up-and-running/07-02](../../../08_cloud/book/cilium-up-and-running/07-02.Gateway%20API%20는%20역할별%20객체로%20라우팅을%20나누고%20가중치·헤더·동서%20트래픽까지%20맡는다.md) — Cilium Gateway API·Envoy 라우팅
    - [cilium-up-and-running/10-01](../../../08_cloud/book/cilium-up-and-running/10-01.L2%20Announcements%20는%20ARP%20응답으로%20서비스%20IP%20를%20같은%20L2%20망에%20알린다.md) — L2 Announcements·ARP 충돌 원리
    - [cilium-up-and-running/15-01](../../../08_cloud/book/cilium-up-and-running/15-01.Hubble%20은%20노드마다%20흐름을%20모아%20Relay%20로%20묶고%20L7%20가시성과%20지표로%20내보낸다.md) — Hubble 흐름 관측·L7 지표
    - [cks-study-guide/07-01](../../../08_cloud/book/cks-study-guide/07-01.실행%20중인%20클러스터%20지켜보기%20—%20Falco·불변%20컨테이너·감사%20로그.md) — Falco eBPF 룰·런타임 보안 감시
  - 표적 복습
    - [cilium-up-and-running/13-01](../../../08_cloud/book/cilium-up-and-running/13-01.L7%20정책은%20Envoy%20로%20HTTP%20메서드와%20경로를%20검사한다.md) — Envoy L7 정책·사이드카 없는 L7 인가
    - [cilium-up-and-running/16-02](../../../08_cloud/book/cilium-up-and-running/16-02.Day%202%20장애는%20상태%20확인에서%20기능별%20점검%20순서로%20좁혀%20간다.md) — Cilium Day-2 기능별 점검 순서
    - [kubernetes/networking/03-01](../../../08_cloud/docs/kubernetes/networking/03-01.Ingress·Istio·Gateway%20API%20전환.md) — Gateway API 전환·인가 동등성
  - 실습 랩
    - `k8s-practice-manifest` `labs/`·`platform/` Cilium eBPF·Hubble·Gateway API·Falco 모듈 (구성 예정)
    - `runners-lab/k8s/gcp-lab-infra` (보조 참조)
- **2단계 · Argo Rollouts·k6 부하 자동 롤백 (G2)**
  - 필수 정본
    - [gitops/01-01](../../../07_devops/docs/gitops/01-01.배포%20전략%20비교%20—%20Rolling·Recreate·Blue-Green·Canary·A-B·Shadow.md) — 배포 전략 비교·카나리 경계
    - [gitops/01-02](../../../07_devops/docs/gitops/01-02.Argo%20CD·Argo%20Rollouts%20—%20동기화·점진적%20배포의%20역할%20나눔.md) — Argo CD·Argo Rollouts 역할 분리
    - [gitops/01-03](../../../07_devops/docs/gitops/01-03.배포%20검증·자동%20롤백%20—%20Health%20Check·Analysis.md) — `AnalysisTemplate`·자동 롤백 판정
    - [gitops/01-04](../../../07_devops/docs/gitops/01-04.배포%20롤백%20정책·메커니즘.md) — 롤백 메커니즘·Git 재일치 절차
    - [gitops/01-07](../../../07_devops/docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md) — k6 부하 모델·Thresholds 회귀 게이트
  - 표적 복습
    - [aic/05-01](../../../07_devops/book/aic_ai-infra-claude/05-01.Rolling%20Update의%20한계와%20Gateway%20API.md) — Rolling Update 한계·Gateway API 연동
    - [aic/06-02](../../../07_devops/book/aic_ai-infra-claude/06-02.점진적%20배포%20Canary와%20claude-context.md) — 카나리 점진 배포 실습 흐름
  - 실습 랩
    - `k8s-practice-manifest` `labs/`·`apps/` Argo Rollouts + k6 자동 롤백 모듈 (구성 예정)
- **3단계 · Day-2 장애·업그레이드·스토리지 복구 (G3)**
  - 필수 정본
    - [kubernetes/operations/02-02](../../../08_cloud/docs/kubernetes/operations/02-02.클러스터%20업그레이드·ETCD%20백업·복구.md) — `kubeadm` 업그레이드·`etcd` 스냅샷 복구
    - [kubernetes/operations/02-01](../../../08_cloud/docs/kubernetes/operations/02-01.etcd%20헬스·유지보수.md) — `etcd NOSPACE`·압축(compaction)·디프래그(defrag)
    - [kubernetes/operations/01-03](../../../08_cloud/docs/kubernetes/operations/01-03.노드%20NotReady·장애%20복구.md) — `NotReady`·taint·300초 축출·StatefulSet 대기
    - [kubernetes/operations/01-02](../../../08_cloud/docs/kubernetes/operations/01-02.노드%20추가·제거.md) — `cordon`/`drain`·PDB 교착과 퇴역 제약
    - [kubernetes/storage/01-01](../../../08_cloud/docs/kubernetes/storage/01-01.NFS%20CSI·PVC%20수명·불변성.md) — `Retain`/`Released` PV 정리·PVC 백업/복구
    - [kubernetes/storage/01-02](../../../08_cloud/docs/kubernetes/storage/01-02.PVC%20장애%20진단.md) — PVC Pending·Multi-Attach·용량 초과 진단
    - [jenkins/07-06](../../../07_devops/docs/jenkins/07-06.코어%20업그레이드·플러그인%20세트·롤백.md) — 코어 업그레이드(JVM 하한·분리 플러그인·JCasC)·`ref/plugins` 복사 규칙·복원 범위(`plugins/` vs `JENKINS_HOME`)
  - 표적 복습
    - [production-kubernetes/02-02](../../../08_cloud/book/production-kubernetes/02-02.Deployment%20Models%20—%20머신%20자동화와%20업그레이드.md) — 업그레이드 전략·애드온 호환성
    - [kubernetes/scheduling/01-01](../../../08_cloud/docs/kubernetes/scheduling/01-01.노드%20압박%20축출·디스크%20관리.md) — `DiskPressure`·노드 압박 축출
    - [kubernetes-up-and-running/16-01](../../../08_cloud/book/kubernetes-up-and-running/16-01.Integrating%20Storage%20—%20복제하지%20않는%20선택지와%20MySQL%20싱글턴%20랩.md) — Stateful 워크로드 스토리지 통합·복구 경계
  - 실습 랩
    - `k8s-practice-manifest` `labs/`·`infra/` Day-2 업그레이드·`etcd`·PVC 롤백 리허설 모듈 (구성 예정)
- **4단계 · K8s FinOps·Right-sizing (G4)**
  - 필수 정본
    - [public-cloud/K8s FinOps·OpenCost·Right-sizing](../../../08_cloud/docs/public-cloud/K8s%20FinOps·OpenCost·Right-sizing.md) — OpenCost 비용 배분·Request/Idle Slack·적정화
    - [public-cloud/AWS 비용 최적화·태깅](../../../08_cloud/docs/public-cloud/AWS%20비용%20최적화·태깅.md) — 클라우드 컴퓨트·스토리지 비용 모델 대조
    - [kubernetes/operations/01-04](../../../08_cloud/docs/kubernetes/operations/01-04.클러스터%20사양%20산정.md) — 노드 Allocatable·사양 산정 기준
  - 표적 복습
    - [kubernetes/operations/03-02](../../../08_cloud/docs/kubernetes/operations/03-02.자원%20모니터링%20파이프라인.md) — Prometheus 자원 메트릭·OpenCost 연동 기반
    - [karpenter/01-02](../../../08_cloud/docs/karpenter/01-02.Karpenter%20Consolidation·Disruption·PDB%20운영.md) — 노드 통합(Consolidation)·Disruption·PDB 균형
  - 실습 랩
    - `k8s-practice-manifest` `labs/`·`platform/` OpenCost·Right-sizing 모듈 (구성 예정 — 완료 즉시 GCP `terraform destroy`)

### 선택 문서 (막힐 때·심화·비교 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1단계 Cilium 심화 | [cilium-up-and-running/03-01](../../../08_cloud/book/cilium-up-and-running/03-01.Cilium%20은%20kind%20클러스터에%20Helm%20으로%20설치하고%20정책과%20Hubble%20로%20동작을%20확인한다.md) · [05-01](../../../08_cloud/book/cilium-up-and-running/05-01.Cilium%20데이터패스는%20같은%20노드는%20eBPF%20로%20바로%20넘기고%20다른%20노드는%20라우팅이나%20터널로%20잇는다.md) · [07-01](../../../08_cloud/book/cilium-up-and-running/07-01.Cilium%20Ingress%20는%20노드의%20Envoy%20로%20바깥%20HTTP%20를%20받고%20TLS%20를%20끝낸다.md) · [08-02](../../../08_cloud/book/cilium-up-and-running/08-02.DSR·Maglev·netkit%20은%20응답%20경로와%20백엔드%20선택과%20Pod%20연결의%20비용을%20줄인다.md) · [12-01](../../../08_cloud/book/cilium-up-and-running/12-01.Cilium%20정책은%20라벨에서%20만든%20identity%20로%20허용을%20판정하고%20정책이%20붙으면%20기본%20거부가%20된다.md) · [16-01](../../../08_cloud/book/cilium-up-and-running/16-01.Cilium%20운영은%20설치%20도구와%20업그레이드·CNI%20이전%20계획에서%20시작한다.md) | Cilium Helm 설치·데이터패스·DSR/Maglev·정책 identity·CNI 이전 계획을 보강할 때 |
| 1단계 보안·메시 경계 | [cks-study-guide/05-01](../../../08_cloud/book/cks-study-guide/05-01.파드%20보안%20설정%20강제하기%20—%20securityContext·Pod%20Security%20Admission·Gatekeeper.md) · [05-02](../../../08_cloud/book/cks-study-guide/05-02.데이터와%20실행%20경계%20지키기%20—%20etcd%20암호화·런타임%20샌드박스·mTLS.md) · [kubernetes-up-and-running/15-01](../../../08_cloud/book/kubernetes-up-and-running/15-01.Service%20Meshes%20—%20쓸%20것인가를%20먼저%20따진다.md) · [20-01](../../../08_cloud/book/kubernetes-up-and-running/20-01.Policy%20and%20Governance%20—%20Gatekeeper%20로%20만들기%20전에%20막고%20만든%20뒤에%20세는%20법.md) | 사이드카 메시 도입 판단, PSA·Gatekeeper·런타임 보안 경계를 대조할 때 |
| 2단계 점진 배포·카오스 | [gitops/01-05](../../../07_devops/docs/gitops/01-05.배포%20순서·Sync%20Wave·Health%20경계.md) · [01-06](../../../07_devops/docs/gitops/01-06.배포%20후%20검증·smoke·E2E%20게이트.md) · [03-01](../../../07_devops/docs/gitops/03-01.Flux%20v2·Argo%20CD%20비교·Flagger.md) · [aic/04-01](../../../07_devops/book/aic_ai-infra-claude/04-01.관측%20가능성과%20메트릭%20—%20프로메테우스·그라파나.md) · [05-02](../../../07_devops/book/aic_ai-infra-claude/05-02.Blue-Green%20무중단%20전환과%20아키텍처%20결정%20기록.md) · [chaos-mesh/01-01](../../../08_cloud/docs/chaos-mesh/01-01.Chaos%20Mesh%20아키텍처·장애%20주입·가드레일.md) | Sync Wave·스모크 게이트·Flagger 비교·Prometheus 연동·장애 주입 가드레일을 확인할 때 |
| 3단계 Day-2 진단·HA | [production-kubernetes/02-01](../../../08_cloud/book/production-kubernetes/02-01.Deployment%20Models%20—%20배포%20모델과%20고가용성%20인프라%20구축.md) · [kubernetes/operations/01-05](../../../08_cloud/docs/kubernetes/operations/01-05.API%20서버%20HA·로드밸런서.md) · [03-01](../../../08_cloud/docs/kubernetes/operations/03-01.모니터링%20개요·트러블슈팅%20루틴.md) · [03-03](../../../08_cloud/docs/kubernetes/operations/03-03.kubectl%20debug·ephemeral%20container·볼륨%20attach%20장애%20진단.md) · [cks-study-guide/03-02](../../../08_cloud/book/cks-study-guide/03-02.파드%20권한과%20클러스터%20업그레이드%20—%20ServiceAccount·kubeadm.md) | 컨트롤 플레인 HA·`kubectl debug`·볼륨 attach 정체·업그레이드 보안 체크리스트를 확인할 때 |
| 4단계 스케일링·클라우드 | [karpenter/01-01](../../../08_cloud/docs/karpenter/01-01.Karpenter%20아키텍처·NodePool·EC2NodeClass.md) · [keda/01-01](../../../08_cloud/docs/keda/01-01.KEDA%20아키텍처·ScaledObject·Scale-to-Zero.md) · [public-cloud/GCP IAP·AWS SSM 프록시 터널 접속](../../../08_cloud/docs/public-cloud/GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.md) · [aic/07-01](../../../07_devops/book/aic_ai-infra-claude/07-01.SMB%20구조의%20한계와%20멀티%20노드풀.md) | Scale-to-Zero·노드풀 분리·비용 최적화와 프록시 접속 패턴을 대조할 때 |
| 인접 장애 사례 | [업그레이드 2분 뒤 멈춘 클러스터](../../../troubleshooting/08_cloud/2026-09-14_업그레이드%202분%20뒤%20멈춘%20클러스터.md) · [아무도 안 죽었는데 다 죽은 클러스터](../../../troubleshooting/08_cloud/2026-09-09_아무도%20안%20죽었는데%20다%20죽은%20클러스터.md) · [롤아웃 중 일부 Pod 에만 몰린 쓰기](../../../troubleshooting/08_cloud/2026-09-22_롤아웃%20중%20일부%20Pod%20에만%20몰린%20쓰기.md) · [배포마다 502](../../../troubleshooting/08_cloud/2026-09-12_배포할%20때마다%20잠깐%20나오는%20502.md) | 업그레이드·컨트롤 플레인·롤아웃 장애 사례를 블라인드 드릴로 점검할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Cilium Docs(`kube-proxy` replacement · Hubble · L2 Announcements)
  - Cilium Gateway API · `CiliumEnvoyConfig` · Kubernetes Gateway API Spec
  - Falco Docs(Modern eBPF Driver · Custom Rules)
  - Argo Rollouts Docs(`AnalysisTemplate` · Canary) · Grafana k6 Docs
  - Kubernetes Docs(`kubeadm upgrade` · PDB · `StatefulSet` · PV Reclaim)
  - `etcd` Operations Guide · OpenCost Specification · FinOps Container Cost Allocation
- **실습 환경·저장소**
  - 실습 환경: GCP 1모듈 직렬(`apply→완주→destroy`, `pd-standard` 기본, 월 ₩50,000 상한)
  - 코드 관리: 실전 코드·매니페스트는 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`infra/`, `platform/`, `apps/`, `labs/`, `scripts/`)에 둔다. 샘플 앱·부하 대상은 [`k8s-practice-app`](https://github.com/scofe97/k8s-practice-app) 에 둔다(`runners-lab` 은 보조 참조).
- **제외 범위**
  - 멀티 클러스터 서비스 메시(ClusterMesh 대규모 상용) · AWS 상용 대규모 FinOps 정산 · GPU 클러스터 운영 · `_digest/` 전량



## 공부 방식

읽고 끝내지 않는다. 이직 기술역량 강화와 면접 꼬리질문 방어를 위해 실측·복구 주도 6단 흐름으로 돈다.

- 예측 먼저
- 구축·관측 (GCP 1모듈 직렬 `apply → 완주 → destroy`, `pd-standard` 기본)
- 깨뜨리기 실험·정량 계측
- 증상 역색인·정본 역참조
- 사흘 뒤 블라인드 드릴·사례 승격
- 단계별 3분 면접 구두 방어 및 이력서 시나리오 발전 포인트 메모



## 진행 상태 정본

- `write/_growth/tracks/k8s-ops-advanced/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-ops-advanced/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
