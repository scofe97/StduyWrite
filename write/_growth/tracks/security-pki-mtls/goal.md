# 인증서→폐쇄망 PKI→TLS·mTLS

> 이직 역량 강화 단기 2순위 트랙으로 [상위 방향](../../goal.md)(변하지 않는 근본)을 폐쇄망 PKI·Harbor·TLS·mTLS 에 적용한다. `k8s-cluster-gitops` 직후 같은 GCP `k8s-cluster` 3VM 을 `enable_airgap=true` 로 전환해 연속 수행한다.

## 일정

- **예상 기간**: 14~21d (2~3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/security-pki-mtls/` 으로 이동



## 최종 목표

- 사설 2계층 CA·폐쇄망 Harbor·CVE 실측부터 `kubeadm` 3VM Ingress TLS·`cert-manager` 까지 직접 세우고 깨뜨린다.
- 시크릿 외부화·`PodSecurity restricted`·Istio `STRICT` mTLS 를 실측하고 장애 계층을 짚는다.
- 면접 추가 질문 공세에 실측 근거로 3분 안에 답한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+4d) | - | `openssl` 2계층 사설 CA(`pathlen:0`)·CRL 을 만들고 OS(`update-ca-certificates`)·JVM(`keytool`)·`containerd` 신뢰 저장소 배포와 깨뜨리기 3종을 재현한다. 전사 Root CA 배포 전략을 포함해 3분 구두 방어와 시나리오 발전 메모를 마친다. |
| **G2** | 1주차 후반~2주차 전반 (+10d) | - | `k8s-cluster` 3VM 을 `enable_airgap=true` 폐쇄망(내부 DNS `bind9`·사설 HTTPS Harbor)으로 전환한다. OCI Distribution Auth JWT `scope`·`robot$` 최소 권한 분리·`private` 프로젝트 전환과 선언형 Retention + 스케줄 GC 를 구성한다. 실행 중인 파드와 매니페스트의 태그를 보호 목록으로 대조하고 `dry-run` 뒤 GC 를 돌려 `df` 로 물리 회수량을 실측한다. 외부망 없이 빌드되도록 Gradle 배포본(`distributionUrl`)·의존성·베이스 이미지를 내부 저장소로 중계한다. 자격증명을 바꾸기 전에 사용처(호출원) 목록을 점검하고 인증 실패 시 즉시 멈추는 스크립트로 교체한다. CVE 3단계 실측(bind mount `sed -i` vs `cat >` inode 차이·`openssl s_client -tls1_3`·`jcmd VM.flags`)을 재현하고 3분 구두 방어와 시나리오 발전 메모를 마친다. |
| **G3** | 2주차 후반 (+14d) | - | 폐쇄망 `kubeadm` 3VM 에서 Ingress TLS·무중단 Secret 교체·`cert-manager` Private CA Issuer 를 실측한다. 내부 Helm 차트 2단계로 `helm package` → 사설 Harbor OCI(`oci://…/charts/<name>:<semver>`) 발행 및 배포 참조 버전 핀 전환을 수행한다. 외부 시크릿(ESO 또는 Sealed Secrets `strict`) 전환과 `PodSecurity restricted`(비루트·RO rootfs·`capabilities.drop: [ALL]`·`seccompProfile`)를 검증한다. 이어서 3분 구두 방어와 시나리오 발전 메모를 마친다. |
| **G4** | 3주차 (+21d) | - | 폐쇄망 Istio Sidecar `STRICT` mTLS(`connection_security_policy="none"` 소거 확인·SPIFFE `principals`·인증서 자동 회전)를 관측한다. 앱·Ingress·Service Mesh 3계층 mTLS 선택 기준을 3분 구두 방어와 시나리오 발전 메모로 정리한 뒤 GCP `k8s-cluster` 3VM 을 즉시 `terraform destroy` 해 고정비 `$0` 으로 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본과 신규 문서를 먼저 소화하고 선택 문서는 막히거나 심화가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · PKI 바닥·사설 2계층 CA·신뢰 저장소 (G1)**
  - [paw/04-02](../../../02_os/book/paw_packet-analysis-wireshark/04-02.인증서와%20두%20서명.md) — 인증서와 두 서명 (§1~§3 기학습 복습)
  - [network/01-01](../../../02_os/docs/network/01-01.TLS%201.2·1.3%20비교.md) — TLS 1.2·1.3 핸드셰이크·서명 비교
  - [proxy/01-04](../../../02_os/docs/proxy/01-04.SSL%20certificate%20chains·crt.md) — 인증서 사슬 순서·OpenSSL 검증 (§1·§4)
  - [network/01-05](../../../02_os/docs/network/01-05.사설%20Root%20CA·신뢰%20저장소%20배포.md) — 사설 Root CA 와 OS·JVM·브라우저 신뢰 배포
  - `02_os/docs/network/01-06` (작성 예정) — OpenSSL X.509 확장·사설 2계층 CA(`pathlen:0`)·CRL
- **2단계 · 폐쇄망 Air-gap·Harbor·CVE 실측·수동 mTLS (G2)**
  - [network/02-01](../../../02_os/docs/network/02-01.bind9·Split%20DNS.md) — `bind9` 권한 영역과 Split DNS
  - [architecture/02-03](../../../08_cloud/docs/kubernetes/architecture/02-03.이미지%20pull·폐쇄망%20반입.md) — 사설 CA·미러·폐쇄망 이미지 반입 (§3·§5~§7)
  - [artifact/container/03-03](../../../07_devops/docs/artifact/container/03-03.레지스트리%20통신·오프라인%20반입.md) — 레지스트리 전송 설정·오프라인 반입 (§2~§4)
  - [governance/패치·취약점 위험도](../../../07_devops/docs/governance/패치·취약점%20위험도.md) — 버전 일치와 실제 발현 간극·CVE 판정 절차
  - [network/01-02](../../../02_os/docs/network/01-02.TLS%201.3%20끄기와%20그%20영향.md) — TLS 1.3 프로토콜 제어와 `openssl s_client` 확인
  - [jvm/01-02](../../../01_language/docs/jvm/01-02.JVM%20옵션을%20배포%20경로마다%20넣는%20법.md) — JVM 플래그 주입 경로와 `jcmd VM.flags` 실측
  - [npg/11-01](../../../02_os/book/npg_network-programming-with-go/11-01.TLS%20클라이언트는%20CA%20서명으로%20서버를%20확인하고%20서버는%20리스너를%20감싸며%20피닝은%20믿을%20인증서를%20좁힌다.md) — Go TLS 서버·클라이언트 검증 (§2~§4)
  - [npg/11-02](../../../02_os/book/npg_network-programming-with-go/11-02.상호%20TLS%20는%20직접%20만든%20인증서로%20클라이언트도%20검증하고%20서버는%20접속%20주소를%20인증서%20이름과%20맞춘다.md) — Go 수동 mTLS 와 이름 검증
  - [proxy/01-04 §3](../../../02_os/docs/proxy/01-04.SSL%20certificate%20chains·crt.md#3-haproxy-단일-pem-구성과-배포) — HAProxy 단일 PEM 구성·배포 (§3 재확인)
- **3단계 · 폐쇄망 `kubeadm` 3VM·Ingress TLS·mTLS·PSA (G3 전반)**
  - [kubernetes-in-action/12-02](../../../08_cloud/book/kubernetes-in-action/12-02.Ingress%20TLS·SNI.md) — Ingress TLS 종료와 SNI (기학습 복습)
  - [networking/01-01](../../../08_cloud/docs/kubernetes/networking/01-01.Ingress%20TLS·Secret%20갱신.md) — Ingress TLS·Secret 무중단 갱신·CA 교체 경계
  - [security/02-01](../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity·securityContext·PSA.md) — `PodSecurity restricted` 와 `securityContext` 강제
  - [openshift/01-01](../../../08_cloud/docs/openshift/01-01.Ingress·Route%20TLS%20인증서%20전파.md) — OpenShift Ingress·Route TLS 인증서 전파
  - [openshift/03-01](../../../08_cloud/docs/openshift/03-01.이미지%20레지스트리·insecureRegistries·additionalTrustedCA.md) — OpenShift 레지스트리·`additionalTrustedCA`
- **4단계 · `cert-manager` Private CA·시크릿 외부화 (G3 후반)**
  - `08_cloud/docs/kubernetes/networking/01-03` (작성 예정) — `cert-manager`·Private CA·갱신·충돌
  - [networking/01-01 §2](../../../08_cloud/docs/kubernetes/networking/01-01.Ingress%20TLS·Secret%20갱신.md#2-무중단-갱신과-gitops-경계) — 무중단 갱신·리프 vs CA 경계 (§2·§3 재확인)
  - [secrets/01-01](../../../07_devops/docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md) — CI/CD·GitOps 자격증명과 `robot$` 최소 권한 분리
  - [secrets/01-02](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) — ESO·Sealed Secrets `strict` 외부 시크릿 전환
  - `k8s-practice-manifest`(`infra/`·`platform/`·`charts/`·`apps/`, 구현 예정) — 1~5단계 통합 폐쇄망 PKI·Harbor·TLS·mTLS E2E 산출물(내부 Helm 2단계 Harbor OCI 발행 포함)
- **5단계 · 폐쇄망 Istio Sidecar STRICT mTLS·SPIFFE·3계층 비교 (G4)**
  - [istio-in-action/00-03](../../../08_cloud/book/istio-in-action/00-03.부록%20—%20신원%20문서를%20만드는%20네%20규격.md) — SPIFFE 신원 문서를 만드는 네 규격
  - [istio-in-action/09-01](../../../08_cloud/book/istio-in-action/09-01.거의%20안전한%20기본값을%20닫아%20가는%20순서.md) — `PeerAuthentication`·`STRICT` mTLS (§1~§3·§7)
  - [istio/01-01](../../../08_cloud/docs/istio/01-01.사이드카%20트래픽%20가로채기·iptables%20체인.md) — 사이드카 트래픽 가로채기·`iptables` 체인 (§1~§4)
  - [istio/03-02](../../../08_cloud/docs/istio/03-02.Gateway·TLS%20종료·ext-authz.md) — Gateway TLS 종료와 mTLS 포트 예외 (§1·§3)
  - [istio-in-action/10-01](../../../08_cloud/book/istio-in-action/10-01.프록시는%20다%20알고%20있고%20사람은%20못%20읽는다.md) — Envoy 디버깅·로그 판독 (§2~§6)
  - `08_cloud/docs/kubernetes/networking/01-04` (작성 예정) — 앱·Ingress·Mesh(SPIFFE) mTLS 비교

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1단계 보조 | [paw/04-05](../../../02_os/book/paw_packet-analysis-wireshark/04-05.암호화%20시작과%20Alert.md) · [paw/04-04](../../../02_os/book/paw_packet-analysis-wireshark/04-04.실습%20—%20TLS%20핸드셰이크를%20직접%20잡기.md) · [container-security/11-01](../../../08_cloud/book/container-security/11-01.TLS로%20컴포넌트%20안전하게%20연결하기%20—%20키·인증서·CA의%20역할.md) · [artifact/container/02-01](../../../07_devops/docs/artifact/container/02-01.JDK%20이미지가%20서로%20다른%20이유.md) · [jvm/02-01](../../../01_language/docs/jvm/02-01.JVM%20Truststore·Keystore·PKCS12.md) | TLS Alert(§2), 패킷 실습(묶음 A·C), 키·CA 기초, JDK `cacerts`·PKCS12 를 보강할 때 |
| 2단계 보조 | [learning-coredns/06-02](../../../08_cloud/book/learning-coredns/06-02.기본%20Corefile의%20줄마다%20이유가%20있다.md) · [proxy/02-03](../../../02_os/docs/proxy/02-03.outbound-isolation.md) · [artifact/registry/01-01](../../../07_devops/docs/artifact/registry/01-01.레지스트리%20복제·프록시%20캐시.md) · [artifact/registry/01-02](../../../07_devops/docs/artifact/registry/01-02.같은%20digest%20로%20환경%20승격.md) · [network/01-04](../../../02_os/docs/network/01-04.nginx%20보안%20권고와%20TLS%201.3%20끄기.md) · [proxy/01-06](../../../02_os/docs/proxy/01-06.ssl_preread·inspect-delay·tls_inspector.md) · [network/03-04](../../../02_os/docs/network/03-04.신규%20서버%20네트워크%20ACL%20진단.md) · [cmd/net/curl](../../../02_os/docs/cmd/net/curl.md) · [cmd/net/tcpdump](../../../02_os/docs/cmd/net/tcpdump.md) | Corefile·아웃바운드 격리·레지스트리 캐시·digest 승격·nginx TLS 1.3 권고·TLS 사전 검사·ACL 진단·명령 옵션을 찾을 때 |
| 3단계 보조 | [kubernetes-in-action/12-03](../../../08_cloud/book/kubernetes-in-action/12-03.프록시%20설정·IngressClass.md) · [kubernetes-in-action/13-03](../../../08_cloud/book/kubernetes-in-action/13-03.TLS·기타%20프로토콜·크로스%20네임스페이스·mesh.md) · [cks-study-guide/05-01](../../../08_cloud/book/cks-study-guide/05-01.파드%20보안%20설정%20강제하기%20—%20securityContext·Pod%20Security%20Admission·Gatekeeper.md) · [networking/01-02](../../../08_cloud/docs/kubernetes/networking/01-02.Service·Ingress%20접속%20불가%20진단.md) · [proxy/02-02](../../../02_os/docs/proxy/02-02.ingress-reverse-proxy.md) · [security/01-01](../../../08_cloud/docs/kubernetes/security/01-01.TLS·API%20접근%20보안.md) · [웹 서비스 주소 찾기](../../../99_ETC/2026-11-26_클러스터에서%20웹%20서비스%20주소%20찾기%20—%20Ingress·Route·Service·DNS%20추적.md) | IngressClass·Gateway TLS·PSA 강제·접속 불가 진단·리버스 프록시·K8s API PKI·주소 추적을 확인할 때 |
| 4단계 보조 | [cilium/13-03](../../../08_cloud/book/cilium-up-and-running/13-03.HTTPS%20정책은%20TLS%20를%20끊어%20다시%20맺어야%20경로를%20볼%20수%20있다.md) · [kubernetes-in-action/09-03](../../../08_cloud/book/kubernetes-in-action/09-03.configMap%20볼륨과%20심볼릭%20링크%20갱신.md) · [kubernetes-in-action/09-04](../../../08_cloud/book/kubernetes-in-action/09-04.Secret·fsGroup·Downward%20API·projected%20볼륨.md) · [npg-lab/02-01](../../../02_os/project/npg-lab/02-01.프록시%20운영%20—%20무중단%20설정%20교체·인증서%20사슬·모듈%20등록부.md#인증서-사슬과-갱신) | TLS 종료 YAML 예시, 볼륨 심볼릭 링크·권한 갱신, 인증서 사슬 운영 사례를 대조할 때 |
| 5단계 보조 | [istio-in-action/00-01](../../../08_cloud/book/istio-in-action/00-01.부록%20—%20설치%20API%20와%20프로파일.md) · [istio-in-action/00-04](../../../08_cloud/book/istio-in-action/00-04.부록%20—%20포트%20열셋과%20디버그%20지도.md) · [networking-and-kubernetes/05-03](../../../08_cloud/book/networking-and-kubernetes/05-03.Ingress와%20Service%20Mesh%20—%20L7의%20두%20층.md) · [cilium/14-01](../../../08_cloud/book/cilium-up-and-running/14-01.Transparent%20Encryption%20은%20노드%20사이%20트래픽을%20WireGuard%20로%20감싼다.md) · [lampson-lab/02-01](../../../02_os/project/lampson-lab/02-01.신원은%20프로세스에서%20나온다.md) | Istio 설치·포트 지도, Ingress vs 메시, WireGuard 암호화 층, SPIRE 신원 발급을 비교할 때 |
| 5단계 후속 심화 | [lampson-lab/README](../../../02_os/project/lampson-lab/README.md) | 5단계 뒤 SPIRE·`step-ca`·OpenSSH 단기 인증서(6편 전체)로 넓힐 때 |
| 인접 장애·드릴 | [하위 서비스 전면 오류](../../../troubleshooting/02_os/2026-09-08_한%20하위%20서비스에서%20시작된%20전면%20오류.md) · [일부 Pod DNS 타임아웃](../../../troubleshooting/02_os/2026-09-22_저절로%20풀리지%20않는%20일부%20Pod%20의%20DNS%20타임아웃.md) · [배포마다 502](../../../troubleshooting/08_cloud/2026-09-12_배포할%20때마다%20잠깐%20나오는%20502.md) · [부하 시 섞이는 503](../../../troubleshooting/02_os/2026-09-07_트래픽이%20늘%20때만%20섞여%20나오는%20503.md) · [candidates](../../../troubleshooting/_drill/candidates.md) | 인접 DNS·프록시·Istio 장애와 사흘 뒤 드릴 출제 후보를 고를 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - RFC 5280(X.509·CRL) · RFC 8446(TLS 1.3) · RFC 7292(PKCS#12)
  - OCI Distribution Spec v1.1.1 · Harbor Docs · SPIFFE 규격
  - OpenSSL 3.x · `update-ca-certificates` · `update-ca-trust`
  - Oracle JDK 21 JSSE · `keytool` · `jcmd`
  - `bind9` · `containerd` · `skopeo` · `kubeadm` · HAProxy 2.8
  - Kubernetes(`PodSecurity`) · OpenShift · `cert-manager` · Istio Docs
  - External Secrets Operator · Sealed Secrets
- **실습 환경·저장소**
  - `k8s-cluster-gitops` 직후 같은 3VM(`pd-standard`)을 폐쇄망(`enable_airgap=true`)으로 전환해 쓴다.
  - G4 완료 즉시 `terraform destroy` 로 고정비 `$0` 에 복귀한다(월 ₩50,000 상한 내 1모듈 직렬 운영).
  - 실전 코드·매니페스트는 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`infra/`, `bootstrap/`, `charts/`, `apps/`, `platform/`, `scripts/`)에 둔다. 앱 소스는 [`k8s-practice-app`](https://github.com/scofe97/k8s-practice-app) 에 둔다.
  - 내부 Helm 2단계: Harbor 구축 후 `helm package` 로 사설 OCI(`oci://…/charts/<name>:<semver>`)에 발행한다. `k8s-practice-manifest` 에 차트 원본(`charts/`)은 보관하되 배포 참조만 Harbor OCI 버전 핀과 환경별 `values.yaml` 로 바꾼다.
- **보조 참조 랩 (`runners-lab`)**
  - `net/paw/04-tls` (`look-tls.sh`·pcap) · `net/npg` · `net/learning-coredns`
  - `k8s/k8s-in-action/{05-pods,12-ingress,13-gateway-api}`
- **제외 범위**
  - `step-ca`(5단계 이후 `lampson-lab` 후속 심화에서만 다룸)
  - `Cilium` Envoy Ingress · Istio Ambient(`ztunnel`/HBONE)·멀티 클러스터 메시 · `_digest/` 전량



## 공부 방식

읽고 끝내지 않는다. 기존 정본은 이어받고 빈 곳만 새 문서와 폐쇄망 E2E 실습으로 채우며 아래 여섯 단계를 매 단계 반복한다.

- 예측 먼저
- 구축·관측 (4-Phase)
- 깨뜨리기 실험
- 증상 역색인
- 사흘 뒤 블라인드 드릴
- 단계별 3분 면접 구두 방어 및 이력서 시나리오 발전 포인트 메모



## 진행 상태 정본

- `write/_growth/tracks/security-pki-mtls/STATE.md`



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/security-pki-mtls/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
