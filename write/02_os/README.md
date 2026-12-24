---
title: 02_os — OS 공통 기반
tags: [moc, os, linux, kernel, networking]
status: final
related:
  - ../README.md
  - os-keywords.md
  - ./network-keywords.md
  - ./docs/kernel/README.md
  - ./docs/performance/README.md
  - ./docs/virtualization/README.md
  - ./docs/filesystem/README.md
  - ./docs/cmd/README.md
  - ./docs/network/README.md
  - ./docs/proxy/README.md
  - ./docs/mail/README.md
  - ./docs/pacemaker/README.md
  - ./docs/identity-access/README.md
  - ./book/ostep_operating-systems-three-easy-pieces/README.md
  - ./book/learning-modern-linux/README.md
  - ./book/linux-kernel-programming/README.md
  - ./book/tlpi_the-linux-programming-interface/README.md
  - ./book/systems-performance/README.md
  - ./book/learning-ebpf/README.md
  - ./book/paw_packet-analysis-wireshark/README.md
  - ./book/cntd_computer-networking-top-down/README.md
  - ./book/tii_tcp-ip-illustrated/README.md
  - ./book/npg_network-programming-with-go/README.md
  - ./book/sshm_ssh-mastery/README.md
  - ./project/network-fundamentals-lab/README.md
  - ./project/npg-lab/README.md
  - ./project/portal-tunnel/README.md
  - ./project/lampson-lab/README.md
  - ../08_cloud/book/container-security/README.md
  - ../08_cloud/book/networking-and-kubernetes/README.md
  - ../08_cloud/book/learning-coredns/README.md
updated: 2026-12-25
---

# 02_os

> 언어가 아닌 실행 환경(OS·커널)에 해당하는 공통 기반을 모읍니다. `01_language`가 문법·생태계라면 이 카테고리는 그 아래 깔린 메커니즘입니다.



## 경계 기준

상위 카테고리(Kubernetes, 서비스 메시 등)에서 같은 OS 메커니즘이 반복 등장할 때 본 카테고리로 끌어 올려 한 곳에서만 정리합니다. `02_os` 대분류는 링크 안정성을 위해 하나로 유지하되, 내부는 세 영역으로 나눠 관리합니다.

- **OS·커널**: 리눅스 명령(`docs/cmd/`), 커널·컨테이너 기반(`docs/kernel/`), 파일시스템(`docs/filesystem/`), 가상화(`docs/virtualization/`), OS 원리·성능·eBPF 정독본과 실습.
- **네트워크·프록시·메일**: 프로토콜·TLS·DNS·진단(`docs/network/`), 리버스 프록시·로드밸런서(`docs/proxy/`), 인터넷 메일(`docs/mail/`), 네트워크 규격·패킷·소켓·SSH 정독본과 실습.
- **인프라 서비스(HA·계정)**: 리눅스 고가용성 클러스터(`docs/pacemaker/`), 디렉터리·계정·접근 제어(`docs/identity-access/`)와 관련 인증서 실습(`project/lampson-lab/`).

갈래와 인접 카테고리 경계는 아래와 같습니다.

- 출간된 책을 읽고 정리한 정독본은 `book/` 에 둡니다. 남의 랩 저장소를 따라 하거나 직접 만든 도구로 배운 기록은 책이 아니므로 `project/` 에 둡니다.
- GitHub 에 저장소가 있고 실제로 돌려 볼 수 있는 프로젝트는 남의 오픈소스여도 `project/` 입니다. 공식문서처럼 개념만 정리한 노트는 `docs/` 에 둡니다.
- 커널 네트워크 자료구조(netns, veth, conntrack, netfilter)는 `08_cloud/book/networking-and-kubernetes/` 정독본이 정본입니다. 질문을 그 편으로 보내는 라우팅표는 해당 README 의 「질문별 정본」 절에 있습니다. 커널 네트워크 메커니즘(netns·veth·conntrack·netfilter) 본문은 이 카테고리에 새로 쓰지 않습니다. TLS 같은 프로토콜 주제는 [`docs/network/`](docs/network/README.md) 가 정본입니다.
- 컨테이너 런타임 커널 격리·자원 제어(namespace·user namespace, cgroup v2, mount propagation, OverlayFS 기본 구조·사례)는 `docs/kernel/` 이 정본입니다. 보안 관점의 위협·격리 우회·seccomp 기초는 `container-security/` 에, 입문 보충은 `kubernetes-in-action/` 02-03 에 둡니다.
- 시스템 콜 인터페이스, /proc, VFS, 메모리 관리는 `learning-modern-linux/` (운영자 관점) 또는 `linux-kernel-programming/` (커널 모듈 작성자 관점)에 둡니다.
- 커널 모듈(LKM) 개발, 커널 소스 빌드, 메모리 할당 API, 스케줄러·동기화 내부는 `linux-kernel-programming/` 에 둡니다.
- 컨테이너 이미지 포맷·OCI 표준 같은 빌드 측면은 `07_devops/`에 둡니다. 런타임 측면이 아니므로 본 카테고리가 아닙니다.
- 컨테이너 보안(격리 메커니즘을 보안 관점에서 보기, 이미지·공급망·런타임 위협)은 `container-security/` 에 둡니다. namespace·cgroup v2·마운트 propagation 메커니즘 자체는 `docs/kernel/` 이 정본이며 상호 교차참조합니다.
- DNS 는 방향으로 가릅니다. 질의를 *보내는* 쪽(`/etc/resolv.conf`·ndots·search domain·glibc resolver)은 네트워크 개발 키워드 3단계 · 관측이 SSOT 입니다(본문은 N&K 04-03 §5). 질의를 *받는* 쪽(Corefile·플러그인·존 데이터)은 `learning-coredns/` 가 맡습니다.
- 증상에서 출발해 원인을 역추적하는 진단 문서는 최상위 [`troubleshooting/`](../troubleshooting/README.md)에 둡니다. 메커니즘을 설명하는 쪽은 N&K 정독본·`docs/kernel/`이 SSOT 이고, 진단 사례가 그것을 교차참조합니다.
- 패킷을 떠서 읽는 일(캡처 필터·디스플레이 필터, 프로토콜 해독, tcpdump·tshark)은 `paw_packet-analysis-wireshark/` 에 둡니다. N&K 정독본이 커널의 패킷 전달을 맡고, 이쪽은 패킷 분석을 맡습니다. 애플리케이션 메트릭·로그·트레이스는 `06_observability/` 소관입니다.
- 시스템 성능 분석(방법론·병목 진단, CPU·메모리·디스크·네트워크 성능, perf·Ftrace·BPF 추적)은 `systems-performance/` 에 둡니다. 커널 메커니즘 자체는 `linux-kernel-programming/`·`docs/kernel/`이 SSOT 이고, 앱·인프라 관측 운영은 `06_observability/` 소관입니다.
- 메커니즘을 고장 내서 증상으로 되짚는 실습·실측은 `network-fundamentals-lab/` 에 둡니다. 이론 정본은 `book/`·[`docs/network/`](docs/network/README.md)에 둡니다(커널 자료구조는 N&K). 직접 푼 진단 사례는 최상위 [`troubleshooting/`](../troubleshooting/README.md) 소관입니다.
- `docs/kernel/`과 `linux-kernel-programming/`은 둘 다 커널을 다루지만 시선이 다릅니다. 전자는 "Kubernetes가 cgroup 파일을 어떻게 쓰는가"(운영자), 후자는 "모듈에서 커널 메모리를 어떻게 할당하는가"(개발자) 관점입니다. 같은 메커니즘이 양쪽에 나오면 교차참조합니다.



## 키워드

### os-keywords.md

키워드 파일: [os-keywords.md](os-keywords.md)

아래 표의 `다룬 문서` 는 `os-keywords.md` 각 단계 `노트` 열에 연결된 고유 문서 수이고, `빈 필수 키워드` 는 `노트` 열이 비어 있는 필수 행입니다. `roadmap-coverage.mjs --roadmap os` 는 노트 키워드 표(`| 키워드 |`) 기준으로 낱말 375개를 집계했습니다(덮임 2 · 후보 40 · 없음 333).

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · Linux 사용 | 15편 | — |
| 2단계 · 실행 모델 | 20편 | 주소 공간 · heap · stack · 프로세스 메모리 배치 |
| 3단계 · 컨테이너 기반 | 18편 | — |
| 4단계 · 성능 분석 | 28편 | — |
| 5단계 · 관측과 보안 | 29편 | 비밀의 수명 — 생성·사용·파기 · zeroing · `explicit_bzero` · `OPENSSL_cleanse` |
| 6단계 · 커널 내부 | 18편 | — |

### network-keywords.md

키워드 파일: [network-keywords.md](network-keywords.md)

`roadmap-coverage.mjs --roadmap network` 는 노트 키워드 표(`| 키워드 |`) 기준으로 낱말 830개를 집계했습니다(덮임 72 · 후보 198 · 없음 560).

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · 연결 | 66편 | 4-tuple · 듣는 소켓과 연결 소켓의 구분 |
| 2단계 · Linux 경로 | 39편 | — |
| 3단계 · 관측 | 33편 | — |
| 4단계 · Kubernetes | 38편 | — |
| 5단계 · 클라우드 네트워크 | 11편 | — |
| 6단계 · 데이터패스와 정책 | 33편 | — |
| 7단계 · 운영 경계 | 36편 | identity 와 trust 의 차이 · 인증과 인가의 차이 |
| 8단계 · 오버레이와 신뢰 | 11편 | traffic correlation · metadata · timing side-channel · 암호화가 숨기는 것과 숨기지 않는 것 |
| 9단계 · 터널과 경로 | 4편 | 피어 발견 대 터널 구성 — 찾았다고 연결된 것은 아니다 · 멀티홉 — 홉 수가 지연 · 성공률 · 프라이버시에 미치는 값 · path selection · latency · 가용성 · 다양성 · 비용 함수 · 종단 성공 확률 — 단계별 실패가 곱으로 쌓인다 |



## 하위 폴더·문서 목록

### OS·커널

| 경로 | 범위 |
|------|------|
| [OS 로드맵](os-keywords.md) | 백엔드·Kubernetes 운영자가 OS 문제를 해석하는 학습 순서 |
| [docs/cmd/](./docs/cmd/README.md) | 리눅스 명령 사용법을 명령별로 모은 조회용 시트 — 15개 하위 폴더 72편(파일·네트워크·프로세스·리소스·격리·보안·서비스·텍스트·스토리지·커널 트레이싱 등). 책 노트가 원리를, 이 폴더가 옵션과 실행 예를 맡아 다른 리눅스 노트가 링크로 가져다 쓴다 (공식 매뉴얼 기반) |
| [docs/kernel/](./docs/kernel/README.md) | 커널·컨테이너 메커니즘 9편 — `01` 자원 제어(cgroup v2·위임), `02` 마운트·VFS·스토리지(mount propagation·OverlayFS 기본 구조·Netflix 사례), `03` 커널 보안(SELinux), `04` 프로세스 격리(namespace 8종·user namespace), `05` 커널 관측 인터페이스(PSI·procfs) |
| [docs/performance/](./docs/performance/README.md) | 성능 측정·꼬리 지연 1편 — `01` Coordinated Omission·Open-Loop·백분위수 합산·팬아웃 꼬리 증폭·HdrHistogram (공식 문서·논문 기반) |
| [docs/virtualization/](./docs/virtualization/README.md) | 가상화와 경계 기술 8편(`00~05` 구성) — `00` 가상화 개요·하이퍼바이저 유형·분류 지도(1편), `01` 하드웨어 가상화(CPU·메모리, 2편), `02` KVM·QEMU·I/O(2편), `03` 경계 기술(microVM·Kata/gVisor·macOS/WSL2, 3편), `04` 비교·관측, `05` 관리 계층·클라우드 가상화(ESXi·libvirt·OpenStack·KubeVirt) |
| [docs/filesystem/](./docs/filesystem/README.md) | 디렉터리 배치(FHS 두 축·`/opt` 번들·OSTree 불변 OS)와 파일시스템 구현(예정) — OverlayFS·mount propagation 은 `docs/kernel/` 이 정본 |
| [ostep_operating-systems-three-easy-pieces/](./book/ostep_operating-systems-three-easy-pieces/README.md) | OS 동작 원리(가상화·병행성·지속성·분산·보안)를 문제와 선택지 중심으로 푸는 정독본 12편 (『Operating Systems: Three Easy Pieces』 기반) |
| [learning-modern-linux/](./book/learning-modern-linux/README.md) | 클라우드 네이티브 환경을 전제로 리눅스를 한 바퀴 도는 개론 — 커널·셸·접근 제어·파일시스템·네트워크·관측 (책 기반) |
| [tlpi_the-linux-programming-interface/](./book/tlpi_the-linux-programming-interface/README.md) | 명령 아래의 시스템 콜 층 — 파일 I/O·파일 속성·ACL·시그널·세션·자원 제한·데몬·IPC·소켓을 시스템 콜과 glibc 함수로. `learning-modern-linux/` 가 명령, `linux-kernel-programming/` 이 커널 구현을 맡는다 (책 기반) |
| [linux-kernel-programming/](./book/linux-kernel-programming/README.md) | 커널 개발자 관점의 리눅스 내부 — LKM 모듈 개발, 커널 빌드, 메모리 관리, CPU 스케줄러, 동기화 (책 기반) |
| [systems-performance/](./book/systems-performance/README.md) | 성능 분석가 관점의 시스템 성능 — 방법론·CPU·메모리·디스크·네트워크·클라우드·고급 추적(perf·Ftrace·BPF) (책 기반) |
| [learning-ebpf/](./book/learning-ebpf/README.md) | eBPF 프로그램 자체의 구조 — 맵·헬퍼·`bpf()` 시스템 콜·verifier·BTF·CO-RE·부착 유형과 네트워킹·보안 활용. `systems-performance/` 가 도구로 쓰는 BCC·bpftrace 의 아래층 (책 기반) |
| [container-security/](../08_cloud/book/container-security/README.md) | 보안 관점의 컨테이너 — 커널 기초(namespace·cgroup·root 변경) 위의 이미지·공급망·런타임·통신 보안 (책 기반, `08_cloud` 소재) |

### 네트워크·프록시·메일

| 경로 | 범위 |
|------|------|
| [네트워크 로드맵](./network-keywords.md) | 연결·리눅스 경로·관측·프록시·오버레이까지 네트워크 문제를 해석하는 학습 순서 |
| [docs/network/](./docs/network/README.md) | 책 한 권에 묶이지 않는 네트워크 주제를 번호 묶음으로 — `01` TLS·PKI(5편), `02` DNS(1편), `03` 진단·관측(4편), `04` HTTP 파싱 경계(1편), `05` L2 스위칭·루프(1편), `06` 호스트 경로·라우팅(2편) 총 14편. TLS·프로토콜·운영 진단 이론은 이 폴더가 정본 (RFC·공식 문서 기반) |
| [docs/proxy/](./docs/proxy/README.md) | 리버스 프록시·L4/L7·TLS·Envoy 12편 — `01` Nginx·HAProxy·Envoy 공통 메커니즘(헤더 전달·타임아웃·헬스체크·드레인·TLS 체인·Server-First 교착·업스트림 keepalive·인증 위임), `02` 쿠버네티스 프록시 계층·Envoy 426 설계, `03` WebSocket 프로토콜 전환·스트리밍 (공식 문서·RFC 기반) |
| [docs/mail/](./docs/mail/README.md) | 인터넷 메일이 지금 모양이 된 이유를 RFC 로 따라가는 9편(역사·역할·배달·메일함·전송 보안·발신자 인증·대형 서비스·MTA·앱 발송) |
| [networking-and-kubernetes/](../08_cloud/book/networking-and-kubernetes/README.md) | 커널 네트워크 메커니즘의 정본 — netns·veth·bridge·netfilter·conntrack·TC·eBPF·kube-proxy·CNI (책 기반, `08_cloud` 소재) |
| [learning-coredns/](../08_cloud/book/learning-coredns/README.md) | 이름 해석의 *서버* 편 — Corefile·플러그인 체인·존 데이터·쿠버네티스 연동. resolver 클라이언트 측(네트워크 개발 키워드 3단계 · 관측 · N&K 04-03 §5)과 편을 나눠 가진다 (책 기반, `08_cloud` 소재) |
| [cntd_computer-networking-top-down/](./book/cntd_computer-networking-top-down/README.md) | 프로토콜을 위에서 아래로 훑는 규격 축 — 응용·트랜스포트·네트워크 계층의 원리와 라우팅·SDN·망 관리. `paw_` 가 캡처로 확인하는 것을 여기서 규격으로 배운다 (책 기반) |
| [tii_tcp-ip-illustrated/](./book/tii_tcp-ip-illustrated/README.md) | TCP 12~17장의 실제 구현과 패킷 동작 17편 — 연결 관리·옵션·상태·SYN 큐·RTO·재전송·창 관리·혼잡 제어·keepalive. `cntd_` 가 규격 원리를, 이 폴더가 Linux 구현과 tcpdump 실측을 맡는다 (책 기반) |
| [paw_packet-analysis-wireshark/](./book/paw_packet-analysis-wireshark/README.md) | 선 위의 프레임을 떠서 프로토콜별로 읽는 법 — Wireshark 캡처·필터·TCP·TLS·응용 프로토콜·WLAN·보안 분석 (책 기반) |
| [npg_network-programming-with-go/](./book/npg_network-programming-with-go/README.md) | 같은 네트워크 장치를 Go 표준 라이브러리로 짜는 애플리케이션 축 — TCP·UDP·Unix 소켓, HTTP 클라이언트·서비스, TLS, 직렬화·로깅. `cntd_`·`tii_` 가 규격과 패킷으로 보이는 것을 여기서 `net` 패키지 코드로 옮긴다 (책 기반) |
| [sshm_ssh-mastery/](./book/sshm_ssh-mastery/README.md) | OpenSSH 운영·설정·포트 포워딩(local·remote·dynamic)과 리버스 터널 최소 모형 정독본 1편 (『SSH Mastery』 기반) |
| [network-fundamentals-lab/](./project/network-fundamentals-lab/README.md) | 고장이 장전된 채로 뜨는 containerlab 토폴로지 18편 — 고장 재현·증상 진단·실측 훈련. 이론 정본은 `book/`·`docs/network/` 에 두고 여기서는 깨뜨려 확인한다 (랩 저장소 기반) |
| [npg-lab/](./project/npg-lab/README.md) | 『Network Programming with Go』 8~10장 바탕 리버스 프록시(`npgproxy`) 구현·장애 리허설(업스트림·다운스트림·앞단·운영)과 ADR 기록 (runners-lab `net/npg`) |
| [portal-tunnel/](./project/portal-tunnel/README.md) | 오픈소스 Go reverse tunnel 을 빌드해 띄우고 코드를 읽으며 기여까지 가는 시리즈 — 기초 개념·transport·TLS 신뢰 경계·identity 정책·SDK·코드 리뷰 (외부 저장소 기반) |

### 인프라 서비스 (HA·계정)

| 경로 | 범위 |
|------|------|
| [docs/pacemaker/](./docs/pacemaker/README.md) | 클러스터 HA·Pacemaker·Corosync 2편 — 멤버십·2노드 쿼럼·STONITH 펜싱·VIP 이동과 CIB 리소스 제약·장애 복구 (Pacemaker 2.1 공식 문서 기반) |
| [docs/identity-access/](./docs/identity-access/README.md) | 계정·신원과 접근 제어 1편(`00~05` 구성) — `00` 신원·신뢰·접근 통제 모델, `01` 디렉터리·중앙 인증(1편), `02` OAuth 2.0·OIDC·JWT·인증 서버, `03` 기업 SSO·SAML·SCIM, `04` VPN·ZTNA, `05` PAM·JIT·DB 접근 제어 |
| [lampson-lab/](./project/lampson-lab/README.md) | SSH 고정 키 없이 워크로드 신원(SPIRE)으로 5분짜리 SSH 인증서를 받아 호스트의 역할 계정에 들어가는 참조 구현 정독 6편 — 신원 발급·step-ca 매핑·sshd 호스트·거부 테스트·만료와 열린 연결 (외부 저장소 기반) |



## 확장 주제 — 계정·접근

> 사람이 로그인하고, 계정이 생기고 회수되며, 서버와 DB 접속이 통제되는 흐름을 다루는 자리입니다.

[docs/identity-access/](./docs/identity-access/README.md) 폴더를 열어 첫 편을 작성했고, 나머지 주제는 `{장}-{절}.` 번호를 붙여 확장합니다.

| 자리 | 범위 | 작성·후보 편 |
|---|---|---|
| [docs/identity-access/](./docs/identity-access/README.md) | `00` 신원·신뢰·접근 통제 모델, `01` 디렉터리·중앙 인증(OpenLDAP·Kerberos·SSSD), `02` OAuth 2.0·OIDC·JWT·인증 서버, `03` 기업 SSO·SAML·SCIM, `04` VPN·ZTNA, `05` PAM·JIT·DB 접근 제어 | `01-01.OpenLDAP·base DN 설계.md`(작성 완료), 나머지 `00`·`01`·`02`·`03`·`04`·`05` 장 번호 묶음 순차 확장 |

경계는 이렇습니다.

- 리눅스 계정·권한 명령: [docs/cmd/](./docs/cmd/README.md) 의 perm 분류에 둡니다.
- 단명 SSH 인증서 구현: [lampson-lab/](./project/lampson-lab/README.md) 정독 노트에 링크합니다.
- 권한의 정기 검토 절차와 증적: [`07_devops/docs/governance/`](../07_devops/docs/governance/README.md) 가 맡습니다.
- 클라우드 공급자의 IAM 설정: [`08_cloud/docs/public-cloud/`](../08_cloud/docs/public-cloud/README.md) 가 맡습니다.

## 보강 후보 — troubleshooting 사례에서 온 개념

> troubleshooting 사례를 정리하다 나왔지만 이 폴더에 아직 설명이 없는 개념입니다. 문서를 쓰면 행을 지우고 사례 쪽에서 그 문서로 링크합니다.

| 개념 | 나온 사례 | 들어갈 자리 | 상태 |
|---|---|---|---|
| 커널 stable page write·저널 커밋이 쓰기를 디스크 대기에 묶는 경로 | [수거량에 비해 지나치게 긴 멈춤](../troubleshooting/01_language/2026-09-08_%EC%88%98%EA%B1%B0%EB%9F%89%EC%97%90%20%EB%B9%84%ED%95%B4%20%EC%A7%80%EB%82%98%EC%B9%98%EA%B2%8C%20%EA%B8%B4%20%EB%A9%88%EC%B6%A4.md) | 파일시스템 쓰기 경로(writeback·stable page·저널) 문서 | 없음 |
| conntrack 한도의 기본값이 메모리(하드웨어)에서 유도됨, 범위는 노드 전체 | [아무것도 안 바꿨는데 늘어난 커넥션 리셋](../troubleshooting/02_os/2026-09-08_%EC%95%84%EB%AC%B4%EA%B2%83%EB%8F%84%20%EC%95%88%20%EB%B0%94%EA%BF%A8%EB%8A%94%EB%8D%B0%20%EB%8A%98%EC%96%B4%EB%82%9C%20%EC%BB%A4%EB%84%A5%EC%85%98%20%EB%A6%AC%EC%85%8B.md) | conntrack 한도 문서 | 일부 — 기본값 유도식·노드 전체 범위 |
| conntrack insert_failed — 같은 흐름 두 번 집기(SNAT 커널 경쟁)와 conntrack -C/-S 의 구분 | [정확히 1초씩 늦는 요청](../troubleshooting/02_os/2026-09-12_%EC%A0%95%ED%99%95%ED%9E%88%201%EC%B4%88%EC%94%A9%20%EB%8A%A6%EB%8A%94%20%EC%9A%94%EC%B2%AD.md) | [docs/network/03-02](./docs/network/03-02.%ED%8C%A8%ED%82%B7%EC%9D%B4%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EB%84%A4%20%EC%9E%90%EB%A6%AC.md#snat-%ED%8F%AC%ED%8A%B8-%EA%B3%A0%EA%B0%88%EA%B3%BC-insert_failed) | 보강 완료 — 사례 문서 역링크 연결은 별도 정리 |
| NAT 는 새 연결의 첫 패킷에서만 정해지고 기존 항목이 따른다 — UDP 항목은 질의가 이어지면 되살아나 새 규칙을 못 탐 | [저절로 풀리지 않는 일부 Pod 의 DNS 타임아웃](../troubleshooting/02_os/2026-09-22_%EC%A0%80%EC%A0%88%EB%A1%9C%20%ED%92%80%EB%A6%AC%EC%A7%80%20%EC%95%8A%EB%8A%94%20%EC%9D%BC%EB%B6%80%20Pod%20%EC%9D%98%20DNS%20%ED%83%80%EC%9E%84%EC%95%84%EC%9B%83.md) | conntrack 문서 | 일부 — 규칙이 바뀌어도 기존 항목은 옛 변환 유지, 항목 갱신, `conntrack -D` |
| NIC 링 버퍼 넘침 — rx_missed_errors 와 rx_dropped 의 구분, 컨테이너 안에서는 안 보임 | [초당 한 번 규칙적으로 늘어나는 드롭](../troubleshooting/02_os/2026-09-10_%EC%B4%88%EB%8B%B9%20%ED%95%9C%20%EB%B2%88%20%EA%B7%9C%EC%B9%99%EC%A0%81%EC%9C%BC%EB%A1%9C%20%EB%8A%98%EC%96%B4%EB%82%98%EB%8A%94%20%EB%93%9C%EB%A1%AD.md) | NIC 수신 경로(링 버퍼·카운터) 문서 | 일부 — 링 버퍼 한도, `rx_missed_errors` 정의 |
| ECMP — 다음 홉을 흐름 해시로 고정(5-tuple), 바깥 헤더만 해시 | [몇몇 사용자만 들어오지 못하는 사이트](../troubleshooting/02_os/2026-09-14_%EB%AA%87%EB%AA%87%20%EC%82%AC%EC%9A%A9%EC%9E%90%EB%A7%8C%20%EB%93%A4%EC%96%B4%EC%98%A4%EC%A7%80%20%EB%AA%BB%ED%95%98%EB%8A%94%20%EC%82%AC%EC%9D%B4%ED%8A%B8.md) | 라우팅(ECMP) 문서 | 일부 — 해시 키 구성, 조각·ICMP 오류가 다른 경로로 가는 문제 |
| IP 조각화 — 비선두 조각에는 포트가 없고 재조립 실패는 IpReasmFails 로 센다 | [긴 로그만 간헐적으로 사라지는 수집기](../troubleshooting/02_os/2026-09-21_%EA%B8%B4%20%EB%A1%9C%EA%B7%B8%EB%A7%8C%20%EA%B0%84%ED%97%90%EC%A0%81%EC%9C%BC%EB%A1%9C%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EC%88%98%EC%A7%91%EA%B8%B0.md) | IP 단편화 문서 | 일부 — 포트가 첫 조각에만 있음, 재조립 타임아웃·`IpReasm*` 카운터 |
| ICMP 오류는 원본 패킷 앞부분을 인용하고, 받는 호스트는 인용에서 흐름을 찾는다 | [몇몇 사용자만 들어오지 못하는 사이트](../troubleshooting/02_os/2026-09-14_%EB%AA%87%EB%AA%87%20%EC%82%AC%EC%9A%A9%EC%9E%90%EB%A7%8C%20%EB%93%A4%EC%96%B4%EC%98%A4%EC%A7%80%20%EB%AA%BB%ED%95%98%EB%8A%94%20%EC%82%AC%EC%9D%B4%ED%8A%B8.md) | ICMP 오류 메시지 문서 | 일부 — IPv6 PTB 인용(04-04)·traceroute 인용 길이(05-03)만 있고 ICMP 오류 일반의 인용 규칙 설명이 없음 |
| ICMPv6 Packet Too Big 이 소켓 조회로 가는 길(Icmp6InPktTooBigs)·RFC 7690 완화책 | [몇몇 사용자만 들어오지 못하는 사이트](../troubleshooting/02_os/2026-09-14_%EB%AA%87%EB%AA%87%20%EC%82%AC%EC%9A%A9%EC%9E%90%EB%A7%8C%20%EB%93%A4%EC%96%B4%EC%98%A4%EC%A7%80%20%EB%AA%BB%ED%95%98%EB%8A%94%20%EC%82%AC%EC%9D%B4%ED%8A%B8.md) | PMTUD 문서 | 일부 — 소켓 매칭 실패 시 카운터, RFC 7690 완화책 |
| systemd-networkd 는 자기 설정에 없는 경로를 지움(ManageForeignRoutes)·부팅과 재시작 순서 | [배포하지 않은 아침에 끊긴 리전 다섯 곳](../troubleshooting/02_os/2026-09-21_%EB%B0%B0%ED%8F%AC%ED%95%98%EC%A7%80%20%EC%95%8A%EC%9D%80%20%EC%95%84%EC%B9%A8%EC%97%90%20%EB%81%8A%EA%B8%B4%20%EB%A6%AC%EC%A0%84%20%EB%8B%A4%EC%84%AF%20%EA%B3%B3.md) | 네트워크 설정 데몬(systemd-networkd) 문서 | 없음 |
| 라우팅 표의 proto 칸이 줄의 소유자를 적고 여러 주체가 한 표에 쓴다 | [배포하지 않은 아침에 끊긴 리전 다섯 곳](../troubleshooting/02_os/2026-09-21_%EB%B0%B0%ED%8F%AC%ED%95%98%EC%A7%80%20%EC%95%8A%EC%9D%80%20%EC%95%84%EC%B9%A8%EC%97%90%20%EB%81%8A%EA%B8%B4%20%EB%A6%AC%EC%A0%84%20%EB%8B%A4%EC%84%AF%20%EA%B3%B3.md) | 라우팅 표 읽기 문서 | 일부 — `proto` 값과 소유 개념 |
| 자동 보안 업데이트(unattended-upgrades)와 systemd 타이머가 파이프라인 밖에서 노드를 바꿈 | [배포하지 않은 아침에 끊긴 리전 다섯 곳](../troubleshooting/02_os/2026-09-21_%EB%B0%B0%ED%8F%AC%ED%95%98%EC%A7%80%20%EC%95%8A%EC%9D%80%20%EC%95%84%EC%B9%A8%EC%97%90%20%EB%81%8A%EA%B8%B4%20%EB%A6%AC%EC%A0%84%20%EB%8B%A4%EC%84%AF%20%EA%B3%B3.md) | 패키지 자동 갱신 문서 | 일부 — unattended-upgrades·apt 타이머, 같은 이미지가 같은 창을 공유하는 이유 |

## 추천 읽기 경로

백엔드·Kubernetes 운영자는 [OS 로드맵](os-keywords.md)의 1~4단계를 먼저 따릅니다. OOMKilled·CPU throttling·namespace 격리는 `docs/kernel/`을 먼저 보고, 보안 관점의 컨테이너 격리 우회는 [container-security](../08_cloud/book/container-security/README.md)로 이어 갑니다. DNS·Service·NAT 문제는 [N&K 정독본](../08_cloud/book/networking-and-kubernetes/README.md), 성능 병목은 `book/systems-performance/`으로 확장합니다.

커널 모듈 작성이나 커널 소스 자체가 목적일 때만 `book/linux-kernel-programming/`을 별도 정독합니다. 컨테이너 보안 옵션과 공급망 위험을 판단하려면 1~2단계 뒤 `book/container-security/`으로 이동합니다.



## 관련 문서

- [OS 학습 로드맵](os-keywords.md) — OS 전체를 가로지르는 추천 순서
- [write/ MOC](../README.md) — 전체 카테고리 지도
- [08_cloud/docs/kubernetes/](../08_cloud/docs/kubernetes/README.md) — 본 카테고리의 활용처
