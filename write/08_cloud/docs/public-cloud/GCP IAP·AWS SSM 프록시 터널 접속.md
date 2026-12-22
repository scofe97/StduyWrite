---
title: "GCP IAP·AWS SSM 프록시 터널 접속"
tags: [gcp, aws, iap, ssm, session-manager, bastion, proxycommand, air-gap, spot-vm, systemd-timer]
status: draft
source:
  - https://cloud.google.com/iap/docs/using-tcp-forwarding
  - https://cloud.google.com/iap/pricing
  - https://cloud.google.com/sdk/gcloud/reference/compute/start-iap-tunnel
  - https://cloud.google.com/sdk/gcloud/reference/compute/ssh
  - https://cloud.google.com/vpc/docs/firewalls
  - https://cloud.google.com/vpc/docs/configure-private-google-access
  - https://cloud.google.com/compute/docs/instances/spot
  - https://cloud.google.com/compute/docs/instances/create-use-spot
  - https://cloud.google.com/compute/docs/instances/stop-start-instance
  - https://cloud.google.com/compute/docs/instances/schedule-instance-start-stop
  - https://cloud.google.com/compute/docs/access/service-accounts
  - https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/billing-for-interrupted-spot-instances.html
  - https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html
  - https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html
  - https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html
  - https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-instance-permissions.html
  - https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-getting-started-enable-ssh-connections.html
  - https://aws.amazon.com/systems-manager/pricing/
  - https://man.openbsd.org/ssh.1
  - https://man7.org/linux/man-pages/man5/systemd.timer.5.html
allow:
  - "10.200.0.0/24 · 10.200.0.10 · 10.200.0.20 · 10.200.0.30"  # VPC·Air-gap 예시용 RFC 1918 사설 대역
  - "service-PROJECT_NUMBER@compute-system.iam.gserviceaccount.com"  # GCP Compute Engine 서비스 에이전트 공식 형식
related:
  - ./README.md
  - ./AWS%20VPC·Transit%20Gateway·PrivateLink.md
  - ./AWS%20비용%20최적화·태깅.md
  - ../../../02_os/docs/cmd/ssh/ssh.md
  - ../../../02_os/docs/proxy/02-03.outbound-isolation.md
  - ../../../02_os/docs/cmd/service/systemctl%20유닛%20설정·타이머.md
  - ../../../troubleshooting/_concepts/os-파이프라인-밖에서-노드를-바꾸는-장치.md
updated: 2026-12-21
---

# GCP IAP·AWS SSM 터널

---

> 퍼블릭 SSH(`0.0.0.0/0:22`) 개방 없이 프라이빗·폐쇄망(Air-gap) 클라우드 VM 에 접속하는 중계 구조와 비운영 비용 방어 패턴을 다룹니다. GCP IAP TCP 포워딩과 AWS SSM Session Manager 의 연결 방향 차이, Bastion `ProxyCommand` `-W %h:%p` 함정, Air-gap Egress 격리, Spot VM 보존과 `systemd` 자동 정지 경계를 공식 문서 기준으로 정리합니다.

## 학습 목표

> 이 문서를 읽고 나면 퍼블릭 IP 없이 클라우드 VM 과 폐쇄망 노드에 접근하는 경로를 설계할 수 있습니다. 일반 SSH 문법과 폐쇄망 내부 미러 구축은 각 정본 문서로 위임하며 여기서는 프록시 터널·Egress 경계·비용 방어에 집중합니다.

1. 퍼블릭 SSH 개방과 고정 IP 허용 목록의 운영 한계를 짚고 IAM 기반 중계 프록시 전환 원리를 설명할 수 있습니다.
2. GCP IAP TCP 포워딩과 AWS SSM Session Manager 의 연결 방향을 방화벽·IAM·과금 경계로 비교할 수 있습니다.
3. IAP 위 Bastion `ProxyCommand` 에서 `-W %h:%p` 누락 원인을 진단하고 `-L` 포워딩과 Egress 우선순위를 조합할 수 있습니다.
4. GCP Spot VM 의 `STOP` 보존·30초 선점을 AWS Spot 과 대조하고 하이퍼바이저 스케줄 대 `systemd` 타이머를 판단할 수 있습니다.



## 1. 퍼블릭 SSH 위험과 프록시 전환

> 관리용 22번 포트를 인터넷에 직접 열면 공격 표면이 늘고 고정 IP 허용 목록은 원격 근무 환경에서 유지하기 어렵습니다. 클라우드 IAM(Identity and Access Management) 검증을 거치는 관리형 프록시 터널로 전환하면 외부 IP 없이 사설 VM 에 접근할 수 있습니다.

클라우드 VM(가상 머신)을 처음 띄우면 SSH(Secure Shell) 22번 포트를 `0.0.0.0/0` 으로 열어 두는 경우가 흔합니다. 아래 그림은 직접 SSH 경로와 IAM 기반 중계인 GCP IAP·AWS SSM 의 트래픽 흐름을 나란히 대조합니다.
![직접 SSH 대 GCP IAP·AWS SSM 프록시 터널 흐름](./_assets/GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.tunnel-flow.svg)

세 경로 모두 로컬 PC 의 관리 접속 요청에서 시작합니다. 다만 인증 지점과 VM 방화벽 방향이 서로 다릅니다.

1. 기존 직접 SSH (`A1~A3`): 로컬 PC 가 IAM 검증 없이 인터넷을 거쳐 외부 IP VM 의 22번 포트로 직결합니다.
2. GCP IAP 중계 (`B1~B3`): `gcloud compute ssh` 가 Cloud IAM 을 통과하면 IAP(`35.235.240.0/20`)가 사설 VM 22번 인바운드로 중계합니다.
3. AWS SSM 세션 (`C1~C3`): 사설 EC2 의 SSM Agent 가 HTTPS 443 아웃바운드로 먼저 연결해 인바운드 22번 규칙을 0개로 둡니다.

### 공개 SSH 개방과 IP 허용 목록 한계

인터넷 전체(`0.0.0.0/0`)로 TCP 22번 포트를 개방하면 생성 몇 분 만에 자동화된 스캔과 무차별 대입 시도가 유입됩니다. 키 기반 인증만 남겨 두더라도 `sshd` 취약점이 공개되는 시점에 외부 IP 가 그대로 노출면이 됩니다.

이 위험을 줄이려고 사무실 공인 IP 만 방화벽에 넣는 고정 IP 허용 목록(allowlist)을 쓰기도 합니다. 그러나 재택근무·모바일 핫스팟·동적 ISP 대역이 섞이면 운영자가 접속할 때마다 보안 그룹이나 방화벽 규칙을 수동으로 수정해야 합니다.

수동으로 추가한 임시 IP 는 작업이 끝난 뒤 지워지지 않고 누적되기 쉽습니다. 더구나 네트워크 계층의 IP 주소는 출발지 기기의 위치를 뜻할 뿐 누가 접속했는지 신원을 증명하지 못합니다.

### IAM 기반 중계 프록시의 동작 원리

**IAM 기반 프록시 터널**은 VM 앞단에 클라우드 공급자가 운영하는 인증 중계 지점을 두는 구조입니다. 접속자는 먼저 클라우드 IAM 으로 신원과 권한을 검증받습니다.

검증을 통과한 요청만 암호화된 제어 채널을 통해 사설 VPC(Virtual Private Cloud) 안의 VM 으로 이어집니다. 결과적으로 VM 에 공인 IP 를 붙일 필요가 없고 감사 로그에 어떤 IAM 주체가 언제 접속했는지 기록됩니다.

권한 회수도 단순해집니다. 퇴사자의 공개 키를 서버마다 `authorized_keys` 에서 지울 필요가 없습니다. IAM 역할 바인딩 하나만 제거하면 즉시 터널 생성이 차단됩니다.



## 2. GCP IAP·AWS SSM 비교

> GCP IAP 는 프록시 대역(`35.235.240.0/20`)에서 VM 22번 인바운드로 진입합니다. 반면 AWS SSM 은 인스턴스 내부 에이전트가 443번 아웃바운드로 먼저 붙는 구조입니다.

외부 IP 를 떼어 낸 뒤에도 두 공급자는 사설 VM 에 도달하는 네트워크 방향을 반대로 설계했습니다. 이 차이를 모르면 방화벽 규칙이나 프라이빗 서브넷 구성을 잘못 짜서 접속이 막힙니다.

### GCP IAP TCP 포워딩·방화벽·과금

GCP **IAP(Identity-Aware Proxy) TCP 포워딩**은 외부 IP 없는 VM 으로 SSH·RDP 를 암호화해 중계합니다.[^gcp-iap-tcp] 클라이언트는 Google 인증을 거쳐 IAP 에 연결합니다. 이어서 IAP 가 VPC 내부 VM 으로 TCP 스트림을 전달합니다.[^gcp-iap-tcp]

작동 조건은 두 가지입니다. 첫째, 접속 주체에게 `roles/iap.tunnelResourceAccessor` 와 `roles/compute.instanceAdmin.v1` 을 부여합니다.[^gcp-iap-tcp] 서비스 계정 VM 은 `roles/iam.serviceAccountUser` 가 필요하며,[^gcp-iap-tcp] OS Login 환경은 `roles/compute.osLogin` 을 씁니다.

둘째, VPC 방화벽 인바운드 규칙에 IAP 전용 대역 `35.235.240.0/20` 을 허용합니다.[^gcp-iap-tcp] IPv6 환경은 `2600:2d00:1:7::/64` 를 쓰며 대상 포트는 `tcp:22` 등으로 지정합니다.[^gcp-iap-tcp] 실제 터널 데이터 경로 호스트는 `tunnel.cloudproxy.app`(HTTPS :443 WebSocket, gcloud SDK 기준)이며 `iap.googleapis.com` 은 IAP IAM 정책 조회·설정용 관리 API 호스트입니다.

```bash
# IAP 전용 소스 대역에서 SSH(22번) 인바운드만 허용하는 VPC 방화벽 규칙을 만듭니다
#   --network        규칙을 적용할 VPC 네트워크 이름(생략 시 default 네트워크에 생성)
#   --direction      트래픽 방향(INGRESS)
#   --action         일치 시 동작(allow)
#   --rules          허용 프로토콜과 포트(tcp:22)
#   --source-ranges  GCP IAP TCP 포워딩 공식 소스 IPv4 대역
#   --target-tags    이 규칙을 적용할 VM 네트워크 태그
gcloud compute firewall-rules create allow-ssh-ingress-from-iap \
  --network=VPC_NAME \
  --direction=INGRESS \
  --action=allow \
  --rules=tcp:22 \
  --source-ranges=35.235.240.0/20 \
  --target-tags=iap-ssh

# 외부 IP 가 있더라도 반드시 IAP 터널을 경유해 VM 에 SSH 접속합니다
#   --tunnel-through-iap  외부 IP 직결 대신 IAP TCP 터널 사용을 강제
gcloud compute ssh INSTANCE_NAME \
  --project=PROJECT_ID \
  --zone=ZONE \
  --tunnel-through-iap
```

외부 IP 가 붙은 VM 에 `gcloud compute ssh` 만 실행하면 기본적으로 외부 IP 로 직접 연결합니다.[^gcp-iap-tcp] `--tunnel-through-iap` 플래그를 명시해야 외부 IP 유무와 무관하게 IAP 터널을 강제합니다.[^gcp-iap-tcp][^gcloud-ssh] 반대로 VPC 내부에서 사설 IP 로 직결할 때는 `--internal-ip` 를 씁니다.[^gcp-iap-tcp]

`--network=VPC_NAME` 을 생략하면 규칙이 `default` 네트워크에 붙습니다. 커스텀 VPC 에서는 이 옵션을 지정하고, 대상 VM(아래 폐쇄망 예시의 Bastion)에는 `iap-ssh` 태그를 붙입니다.

과금 경계도 확인해야 합니다. 2026-12-21 공식 가격 정책 기준으로 GCP 호스팅 리소스 보호용 기본 IAP 는 무료입니다.[^gcp-iap-pricing]

비GCP 리소스 프록시나 기기 속성 기반 액세스 수준은 Chrome Enterprise Premium 유료 기능입니다.[^gcp-iap-pricing] HTTP(S) IAP 용 필수 로드밸런싱의 networking·compute 요금은 별도로 과금됩니다.[^gcp-iap-pricing]

### AWS SSM 아웃바운드·PrivateLink

AWS **SSM(Systems Manager) Session Manager** 는 인바운드 포트와 배스티온 없이 EC2 셸·포트포워딩을 제공합니다.[^aws-ssm] 인스턴스 안의 SSM Agent 가 AWS 서비스로 HTTPS(TCP 443) 아웃바운드 연결을 먼저 맺기 때문입니다.[^aws-ssm-vpc]

연결을 인스턴스 쪽에서 바깥으로 여므로 EC2 보안 그룹의 인바운드 규칙은 0개로 둘 수 있습니다.[^aws-ssm][^aws-ssm-vpc] 필수 조건은 에이전트, IAM 인스턴스 프로파일, 443 아웃바운드 경로 세 가지입니다.[^aws-ssm-prereq]

- SSM Agent: 기본 세션에는 최소 `2.3.68.0` 이상이 필요하며,[^aws-ssm-prereq] SSH 세션에는 `2.3.672.0` 이상이 설치되어 실행 중이어야 합니다.[^aws-ssm-ssh]
- IAM 인스턴스 프로파일: EC2 역할에 `AmazonSSMManagedInstanceCore` 정책을 붙입니다. 계정 단위 Default Host Management Configuration 으로도 대체할 수 있습니다.[^aws-ssm-iam][^aws-ssm-prereq]
- 엔드포인트 443 도달성: NAT(Network Address Translation)가 없는 프라이빗 서브넷은 **AWS PrivateLink** Interface VPC Endpoint 구성이 필요합니다.[^aws-ssm-vpc]

필요한 엔드포인트는 `com.amazonaws.<region>.ssm` 과 `ssmmessages` 및 `ec2messages` 입니다.[^aws-ssm-vpc] SSM Agent `3.3.40.0` 이상은 `ec2messages` 대신 `ssmmessages` 를 가능하면 우선 사용하며, `ec2messages` 는 구버전 에이전트 대비로 둡니다.[^aws-ssm-vpc] VPC DNS 해석과 호스트 이름을 켜야 합니다. 엔드포인트 보안 그룹은 인스턴스에서 오는 TCP 443 인바운드를 허용합니다.

PrivateLink 의 시간당·GB 당 과금 구조는 [AWS VPC·Transit Gateway·PrivateLink](./AWS%20VPC·Transit%20Gateway·PrivateLink.md)와 [AWS 비용 최적화·태깅](./AWS%20비용%20최적화·태깅.md)에 있습니다. Session Manager 자체는 Amazon EC2 에서 무료입니다(2026-12-21 확인).[^aws-ssm-pricing] 하이브리드·멀티클라우드 노드는 2026-09-30 부터 세션당 `$0.05` 가 청구됩니다.[^aws-ssm-pricing]

기존 OpenSSH 클라이언트나 `scp` 가 필요하면 `AWS-StartSSHSession` 을 `ProxyCommand` 에 연결합니다.[^aws-ssm-ssh] `aws ssm start-session` 은 로컬 Session Manager plugin 이 필요합니다.[^aws-ssm-prereq] SSH 경로는 plugin `1.1.23.0` 이상과 Agent `2.3.672.0` 이상이 조건입니다.[^aws-ssm-ssh]

S3·CloudWatch Logs 세션 기록은 별도 설정을 켜야 활성화됩니다.[^aws-ssm] 또한 SSH 나 포트포워딩으로 연결한 Session Manager 세션은 종단 간 암호화 터널로 동작해 입출력이 기록되지 않으므로, 명령 감사가 필요하면 일반 셸 세션을 써야 합니다.[^aws-ssm-ssh] 아래 설정은 22번 인바운드 없이 인스턴스 ID(`i-*`)로 SSH 스트림을 넘기는 공식 예시입니다.[^aws-ssm-ssh]

```bash
# ~/.ssh/config 일부 — AWS SSM Session Manager 로 SSH 스트림을 중계합니다
#   --target         대상 EC2 인스턴스 ID(%h 가 HostName 으로 치환)
#   --document-name  SSH 세션 중계용 AWS 관리형 문서
#   --parameters     대상 인스턴스 포트(%p 치환)
Host i-* mi-*
    User ec2-user
    ProxyCommand sh -c "aws ssm start-session --target %h --document-name AWS-StartSSHSession --parameters 'portNumber=%p'"
```

### GCP IAP 대 AWS SSM 핵심 비교표

두 서비스는 퍼블릭 SSH 제거라는 목표는 같지만 방화벽·에이전트·비용 구조가 갈립니다. 아래 표는 설계 시 확인해야 할 핵심 축을 정리한 결과입니다.

| 비교 축 | GCP IAP TCP 포워딩 | AWS SSM Session Manager |
|---|---|---|
| 네트워크 연결 방향 | IAP(`35.235.240.0/20`) → VM `:22` 인바운드 | EC2 SSM Agent → 엔드포인트 `:443` 아웃바운드 |
| VM 인바운드 22번 규칙 | `35.235.240.0/20` 대상 허용 필수 | 0개(인바운드 개방 불필요) |
| 게스트 에이전트 의존 | 터널 자체는 없음(키 사전 배포 시 `sshd` 만으로 동작, 메타데이터 키 배포·OS Login 활성화는 에이전트 의존) | SSM Agent 설치·실행 필수 |
| 필수 IAM 권한 | 사용자 `roles/iap.tunnelResourceAccessor` + SSH 권한 | 사용자 `ssm:StartSession`, EC2 `AmazonSSMManagedInstanceCore` |
| 인터넷 없는 사설망 요건 | 외부 IP 없이 IAP 로 직접 도달 | PrivateLink Interface Endpoint(`ssm`·`ssmmessages`, 구버전 에이전트 대비 `ec2messages`) |
| 세션 감사 로그 | Cloud Audit Logs(터널 생성·IAM 판정) | CloudTrail(API) + S3·CloudWatch Logs(설정 시. SSH·포트포워딩 세션은 입출력 미기록) |
| 기본 서비스 요금(2026-12-21) | GCP 리소스 무료(비GCP·기기 정책은 유료) | EC2 무료(PrivateLink 별도, 하이브리드 세션당 `$0.05`) |

게스트 에이전트가 죽었거나 커스텀 OS 이미지로 에이전트를 못 올리는 환경에서는 공개 키가 미리 배포돼 있다면 `sshd` 만으로 붙는 GCP IAP 가 단순합니다. 메타데이터 키는 게스트 에이전트가 `authorized_keys` 에 기록하므로 에이전트가 멈추면 새 키가 반영되지 않습니다.[^gcp-guest-agent]

OS Login 은 처음 활성화할 때 에이전트가 `sshd`·`nsswitch.conf`·PAM 을 설정합니다. 그 뒤에는 `sshd` 가 `AuthorizedKeysCommand`(`google_authorized_keys`)로 메타데이터 서버에서 키를 직접 조회합니다.[^gcp-guest-oslogin]

반대로 인바운드 방화벽 규칙 자체를 0으로 닫고 일반 셸 세션 입출력까지 S3 로 중앙 감사(설정 시 활성화, SSH·포트포워딩 세션은 미기록)해야 하는 AWS 환경에서는 SSM Session Manager 가 적합합니다.



## 3. Bastion·포트포워딩·폐쇄망

> Air-gap(폐쇄망) 노드는 외부 IP 와 IAP 인바운드를 모두 차단합니다. 따라서 IAP 를 받는 단일 Bastion(점프 호스트)에서 `-W %h:%p` 로 SSH 와 `-L` 포트포워딩을 중계하고 `private_ip_google_access = false` 와 Egress 우선순위 규칙을 함께 겁니다.

모든 사설 VM 에 IAP 인바운드를 열어 두면 폐쇄망 경계가 흐려집니다. 아래 그림은 진입과 반입을 Bastion(`10.200.0.10`)에 모으고 Air-gap 노드(`10.200.0.20`·`.30`)를 격리한 구조입니다.
![IAP 위 Bastion -W 중계와 Air-gap Egress 격리](./_assets/GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.airgap-bastion.svg)

로컬 브라우저의 `localhost:8080` 웹 UI 요청이 IAP 와 Bastion 을 거쳐 Air-gap 노드에 닿습니다. 동시에 Air-gap 노드의 외부 송신은 방화벽 우선순위로 막힙니다.

1. 로컬 브라우저 요청(`1 :8080`): 사용자가 `http://localhost:8080` 으로 접속하면 로컬 SSH `-L` 리스너가 트래픽을 받습니다.
2. IAP 제어 채널 진입(`2 :443`): 로컬 PC 의 `ProxyCommand` 가 Cloud IAM 인증을 거쳐 GCP IAP 엔드포인트로 연결합니다.
3. Bastion 인바운드 진입(`3 :22`): IAP(`35.235.240.0/20`)가 Bastion(`10.200.0.10`)의 22번 포트로 터널을 엽니다.
4. 내부 노드 중계(`4 -W %h:%p`): Bastion 의 `sshd` 가 노드 1(`10.200.0.20`) `:22` 로 스트림을 넘겨 SSH 와 `:80` 웹 UI 를 잇습니다.
5. 내부 미러·DNS 조회(`5 900 ALLOW`): 노드 2(`10.200.0.30`)는 우선순위 `900` 규칙으로 Bastion DNS(`:53`)·Registry(`:443`·`:5000`)만 호출합니다.
6. Bastion 업스트림 반입(`6 반입`): 외부 IP 를 가진 Bastion 만 외부 인터넷에서 이미지와 패키지를 받아 내부 미러에 채웁니다.
7. Air-gap 외부 차단(`7 1000 DENY`): 우선순위 `1000` Egress 차단이 기본 허용(`65535`)을 덮어 외부 직통을 막습니다.

### ProxyCommand -W %h:%p 함정

Air-gap 노드는 IAP 인바운드(`35.235.240.0/20`)를 열지 않으므로 Bastion 을 한 번 거쳐 들어가야 합니다. 이때 `start-iap-tunnel --listen-on-stdin` 을 잘못 넣으면 엉뚱한 서버에 접속되는 함정에 빠집니다.

`gcloud compute start-iap-tunnel` 의 `--listen-on-stdin` 은 공식 CLI reference 에 나오지 않는 숨은 옵션이며, 지정한 VM 포트를 표준 입출력에 직결합니다.[^gcp-iap-tcp] `Host airgap-01` 에 목적지 `10.200.0.20` 을 적더라도 프록시에 `bastion 22` 만 넘기면 `%h` 가 완전히 무시됩니다.

결과적으로 `ssh airgap-01` 을 쳐도 오류 없이 `bastion` 의 `sshd` 에 로그인됩니다. 호스트 프롬프트를 놓치면 Air-gap 노드라고 착각한 채 Bastion 에 설정을 덮어쓰는 사고로 이어집니다.

반대로 `start-iap-tunnel %h %p` 는 위치 인자가 `INSTANCE_NAME INSTANCE_PORT` 입니다.[^gcloud-iap-tunnel] 따라서 IP(`10.200.0.20`)만 주면 방화벽보다 앞서 인스턴스 조회에서 실패하며, IP 대상은 `--network`·`--region` 이 필수이며 대상 그룹은 `--dest-group` 으로 지정합니다.[^gcloud-iap-tunnel] 그 관문을 넘더라도 노드의 IAP 방화벽 인바운드가 닫혀 있어 거부되므로 Bastion `sshd` 와 `-W %h:%p` 를 결합해야 합니다.[^ssh-man]

OpenSSH `-W host:port` 는 원격 셸 없이 클라이언트 표준 입출력을 목적지 `host:port` 로 곧바로 포워딩합니다.[^ssh-man] 이 옵션은 `-N`, `-T`, `ExitOnForwardFailure`, `ClearAllForwardings` 를 자동으로 함께 켭니다.[^ssh-man]

```bash
# ~/.ssh/config 일부 — IAP 위 Bastion 을 -W %h:%p 점프 프록시로 사용합니다
#   HostName      Bastion 내부에서 도달할 Air-gap 노드의 사설 IP(%h 로 치환)
#   IdentityFile  gcloud compute ssh 가 생성·관리하는 기본 SSH 개인 키
#   ProxyCommand  gcloud compute ssh 로 Bastion 에 IAP 진입 후 -- 뒤 -W %h:%p 전달
Host airgap-01
    HostName 10.200.0.20
    User opsuser
    IdentityFile ~/.ssh/google_compute_engine
    IdentitiesOnly yes
    ProxyCommand gcloud compute ssh bastion \
      --project=PROJECT_ID \
      --zone=ZONE \
      --tunnel-through-iap \
      -- -W %h:%p
```

이 구성의 핵심은 두 가지입니다. 첫째, `gcloud compute ssh` 의 `--` 뒤에 `-W %h:%p` 를 넘깁니다.[^gcloud-ssh][^ssh-man] 그러면 Bastion `sshd` 가 `10.200.0.20:22` 로 내부 TCP 스트림을 엽니다.

둘째, 바깥 `ssh` 에 `IdentityFile ~/.ssh/google_compute_engine` 을 지정합니다.[^gcloud-ssh] 명령줄에서는 `-i ~/.ssh/google_compute_engine` 으로 넘깁니다. 로컬 PC 와 Air-gap 노드가 종단 간 키 인증을 직접 끝내므로 Bastion 디스크에 개인 키를 둘 필요가 없습니다. 다만 종단 간 인증이 성립하려면 Air-gap 노드의 `opsuser` 계정 `authorized_keys`(또는 메타데이터·OS Login)에 `google_compute_engine.pub` 공개키가 미리 등록돼 있어야 합니다.

### 로컬 포트포워딩으로 웹 UI 무노출 접속

내부 관리 웹 UI(Grafana, Argo CD, Harbor) 때문에 외부 80·443 포트를 열면 공격 표면이 즉시 넓어집니다. 앞선 IAP·Bastion 터널에 SSH 로컬 포트포워딩(`-L`)을 얹으면 외부 포트 개방 없이 브라우저로 접근할 수 있습니다.

일반 `-L`·`-R`·`-D` 문법과 포트 충돌 시 `ExitOnForwardFailure=yes` 처리는 [ssh 접속·config·포트 포워딩 참조 시트](../../../02_os/docs/cmd/ssh/ssh.md)에 있습니다. 여기서는 클라우드 IAP·Bastion 경로와 결합하는 패턴에 집중합니다.

```bash
# Bastion ProxyCommand 별칭(airgap-01)을 통해 Air-gap 노드의 80번 웹 UI 를 로컬 8080 으로 끌어옵니다
#   -N                      원격 셸을 열지 않고 포트 중계만 유지
#   -o ExitOnForwardFailure 로컬 8080 포트 충돌 시 경고만 찍지 않고 즉시 실패 종료
#   -L 8080:localhost:80    로컬 8080 을 원격지(airgap-01)의 localhost:80 으로 전달
ssh \
  -N \
  -o ExitOnForwardFailure=yes \
  -L 8080:localhost:80 \
  airgap-01

# 별도 config 없이 Bastion 이 내부 Air-gap 노드(10.200.0.20:80)로 직접 포워딩할 때의 gcloud 명령입니다
gcloud compute ssh bastion \
  --project=PROJECT_ID \
  --zone=ZONE \
  --tunnel-through-iap \
  -- -N -o ExitOnForwardFailure=yes -L 8080:10.200.0.20:80
```

첫 번째 명령은 로컬 PC 에서 Air-gap 노드까지 SSH 터널을 끝까지 유지합니다. 따라서 노드가 `127.0.0.1:80` 에만 바인딩한 관리 화면에도 닿습니다.

두 번째 명령은 Bastion 이 `10.200.0.20:80` 으로 TCP 연결을 대신 열어 줍니다. 이 방식은 `airgap-01` 에 SSH 로 들어가지 않지만 대상 서비스가 사설 NIC 에 열려 있어야 합니다.

### Air-gap Egress·PGA 격리 경계

폐쇄망 노드에서 외부 IP 만 제거했다고 외부 통신이 완전히 닫히지는 않습니다. GCP VPC 에는 두 가지 기본 동작이 남아 있기 때문입니다.

첫째, 모든 GCP VPC 는 우선순위 `65535` 에 **묵시적 Egress 허용** 규칙과 **묵시적 Ingress 차단** 규칙을 기본으로 갖습니다.[^gcp-firewalls] 두 규칙의 대상은 `0.0.0.0/0` 이며 방화벽은 숫자가 작을수록 우선순위가 높습니다.[^gcp-firewalls]

둘째, 서브넷에 **Private Google Access**(PGA)가 켜져 있으면 외부 IP 없는 VM 도 Google API 에 도달합니다.[^gcp-pga] 설정 키는 `private_ip_google_access` 입니다. 엄격한 폐쇄망 검증에서는 Google API 우회 경로도 차단 대상입니다.

따라서 방화벽으로 닫을 수 있는 범위의 Air-gap 격리는 세 계층을 함께 잠가야 합니다.

1. 외부 IP 제거: Air-gap 노드(`10.200.0.20`, `10.200.0.30`)에 공인 IP 를 할당하지 않습니다.
2. 서브넷 PGA 비활성화: 서브넷 `private_ip_google_access` 를 `false` 로 꺼 Google API 우회 경로를 닫습니다.[^gcp-pga]
3. Egress 우선순위 역전과 내부 Ingress 허용: `airgap` 태그에 `priority 1000` 전체 차단(`0.0.0.0/0`)으로 묵시적 `65535` 를 덮습니다. 그 위에 `priority 900` 으로 내부 서브넷(`10.200.0.0/24`) 송신만 허용합니다.[^gcp-firewalls] 커스텀 VPC 는 묵시적 Ingress 차단만 있습니다. 따라서 Bastion→노드(`tcp:22,tcp:80`)와 노드→Bastion(`tcp:53,udp:53,tcp:443,tcp:5000`) Ingress 규칙도 둡니다.

아래 예시는 Bastion VM 에 `iap-ssh`·`bastion` 태그를, Air-gap 노드 VM 에 `airgap` 태그를 붙인 커스텀 VPC(`VPC_NAME`)를 전제합니다. 모든 `firewall-rules create` 명령에 `--network=VPC_NAME` 을 명시해야 `default` 네트워크가 아닌 대상 VPC 에 규칙이 적용됩니다.

```bash
# Air-gap 서브넷에서 Private Google Access 를 꺼 Google API 우회 경로를 닫습니다
gcloud compute networks subnets update airgap-subnet \
  --region=REGION \
  --no-enable-private-ip-google-access

# priority 1000 으로 모든 외부 아웃바운드를 차단해 묵시적 허용(65535)을 덮어씁니다
gcloud compute firewall-rules create deny-airgap-egress-all \
  --network=VPC_NAME \
  --direction=EGRESS \
  --priority=1000 \
  --action=deny \
  --rules=all \
  --destination-ranges=0.0.0.0/0 \
  --target-tags=airgap

# priority 900 으로 내부 서브넷(Bastion DNS :53 · Registry :443/:5000 포함) 통신만 허용합니다
gcloud compute firewall-rules create allow-airgap-egress-internal \
  --network=VPC_NAME \
  --direction=EGRESS \
  --priority=900 \
  --action=allow \
  --rules=all \
  --destination-ranges=10.200.0.0/24 \
  --target-tags=airgap

# 커스텀 VPC 묵시적 Ingress 차단을 풀기 위해 Bastion → Air-gap 노드의 SSH·웹 UI 만 허용합니다
gcloud compute firewall-rules create allow-airgap-ingress-from-bastion \
  --network=VPC_NAME \
  --direction=INGRESS \
  --action=allow \
  --rules=tcp:22,tcp:80 \
  --source-ranges=10.200.0.10/32 \
  --target-tags=airgap

# Air-gap 서브넷에서 Bastion 의 DNS(:53)와 Registry(:443/:5000)로 들어오는 요청을 허용합니다
gcloud compute firewall-rules create allow-bastion-ingress-internal \
  --network=VPC_NAME \
  --direction=INGRESS \
  --action=allow \
  --rules=tcp:53,udp:53,tcp:443,tcp:5000 \
  --source-ranges=10.200.0.0/24 \
  --target-tags=bastion
```

한 가지 예외도 기억해야 합니다. GCP 메타데이터 서버(`169.254.169.254`, IPv6 `fd20:ce::254`)는 항상 허용 트래픽(Always allowed traffic)입니다. Egress `1000 DENY` 규칙과 무관하게 도달할 수 있습니다.[^gcp-firewalls] 이 서버는 VPC 이름 해석 순서에 따른 DNS 와 DHCP·NTP·메타데이터를 제공합니다. 위 규칙은 방화벽으로 닫을 수 있는 범위의 격리를 뜻합니다.[^gcp-firewalls]

폐쇄망 내부 레지스트리(Nexus·Harbor)와 런타임 미러 리다이렉션(`hosts.toml`·`registries.conf`)은 별도 편에서 다룹니다. forward proxy 대 내부 미러 트레이드오프도 [계층 3 — 아웃바운드 격리](../../../02_os/docs/proxy/02-03.outbound-isolation.md)에 있습니다.



## 4. Spot VM과 비운영 자동 정지

> 개발·검증용 클라우드 VM 은 Spot VM 으로 단가를 낮추고 비운영 자동 정지를 결합해 비용을 방어합니다. 다만 GCP Spot 의 30초 선점·디스크 상시 과금과 게스트 `systemd` 타이머의 `Persistent=false`·커널 패닉 한계를 반영해야 합니다.

비운영 실습 클러스터를 온디맨드 정가로 24시간 켜 두면 평일 낮 50시간 외 118시간이 유휴 요금으로 낭비됩니다. 단가 할인과 가동 시간 단축을 짝지어 적용하되 중단·재기동 시나리오를 먼저 점검해야 합니다.

### GCP Spot VM과 AWS Spot 대조

GCP **Spot VM** 은 Compute Engine 유휴 용량을 온디맨드 대비 최대 91% 할인된 가격으로 쓰는 모델입니다.[^gcp-spot] 할인율은 머신 유형과 리전에 따라 변동합니다(2026-12-21 공식 문서 확인). 기존 Preemptible VM 과 달리 24시간 수명 제한은 없으나 용량 회수 시 언제든 선점(preemption)됩니다.[^gcp-spot]

AWS Spot 의 2분 중단 알림과 `price-capacity-optimized` 할당 전략은 [AWS 비용 최적화·태깅](./AWS%20비용%20최적화·태깅.md)에 있습니다. GCP Spot VM 은 AWS 와 네 가지 지점에서 다르게 동작합니다.[^gcp-spot][^gcp-create-spot]

| 비교 항목 | GCP Spot VM | AWS Spot Instance |
|---|---|---|
| 최대 할인율(공식 문서) | 온디맨드 대비 최대 91%(머신·리전별 변동) | 온디맨드 대비 최대 90% |
| 기본 선점 종료 유예 | 최선 노력(best-effort) 최대 30초 후 ACPI 강제 종료 | 2분 전 중단 알림(IMDS·EventBridge) |
| 선점 시 기본 동작 | `STOP`(`TERMINATED` 전환·디스크 보존) 또는 `DELETE` 선택 | 기본 종료(`terminate`), 설정 시 `stop`·`hibernate` |
| 단기 선점 면제 | 생성 후 1분 미만 선점 시 VM 컴퓨트 미과금 | EC2 가 첫 1시간 안에 중단하면 미과금(직접 중지·종료하면 사용한 초만큼 과금, SUSE 제외)[^aws-spot-billing] |

GCP 에서는 `--provisioning-model=SPOT` 과 `--instance-termination-action=STOP` 으로 선점 시 상태를 보존합니다.[^gcp-create-spot] 기본 동작인 `STOP` 은 VM 을 `TERMINATED` 로 내려 컴퓨트 시간 과금을 멈춥니다.[^gcp-spot]

```bash
# 선점 시 삭제 대신 STOP(TERMINATED)으로 디스크와 설정을 보존하는 Spot VM 을 생성합니다
#   --provisioning-model          SPOT 프로비저닝 모델 지정
#   --instance-termination-action 선점 시 동작(STOP 기본, DELETE 선택 가능)
#   --no-address                  외부 IP 미할당(IAP·Bastion 경유 전용)
gcloud compute instances create dev-worker-01 \
  --zone=ZONE \
  --machine-type=e2-standard-4 \
  --provisioning-model=SPOT \
  --instance-termination-action=STOP \
  --no-address
```

선점 시 Compute Engine 은 기본 30초의 최선 노력 종료 유예를 줍니다. 시간이 지나도 내려가지 않으면 ACPI(전원 관리 규격) G3 강제 전원 차단 신호를 보냅니다.[^gcp-spot] 더 긴 정리가 필요하면 선택 옵션 `--preemption-notice-duration` 으로 선점 알림 기간을 120초로 지정할 수 있습니다(기본값 0초).[^gcp-spot][^gcp-create-spot]

주의할 과금 함정은 영구 디스크(Persistent Disk)입니다. `TERMINATED` 상태에서는 vCPU 와 메모리 요금만 멈춥니다. 붙어 있는 영구 디스크, 스냅샷, 고정 외부 IP 는 삭제할 때까지 스토리지·예약 요금이 계속 청구됩니다.[^gcp-spot][^gcp-stop]

### 하이퍼바이저 스케줄 대 systemd 타이머

평일 업무 시간(주당 약 50시간)만 쓰는 비운영 VM 을 야간과 주말에 자동으로 끄면 컴퓨트 요금을 약 70% 가까이 줄일 수 있습니다. 정지 주체를 클라우드 제어 평면에 둘지 게스트 OS 안에 둘지에 따라 구조와 실패 모드가 갈립니다.

하이퍼바이저 스케줄인 **GCP Instance Schedule**은 Compute Engine 리소스 정책으로 지정 시각에 시작과 정지를 실행합니다.[^gcp-schedule] 동작하려면 Compute Engine 서비스 에이전트에 `compute.instances.start` 와 `compute.instances.stop` 권한이 필요합니다.[^gcp-schedule]

서비스 에이전트 이메일은 `service-PROJECT_NUMBER@compute-system.iam.gserviceaccount.com` 형식입니다.[^gcp-sa] 보통 `roles/compute.instanceAdmin.v1` 역할을 부여합니다.[^gcp-schedule]

조직 정책이나 최소 권한 제약 때문에 프로젝트 수준 서비스 에이전트 IAM 을 건드릴 수 없는 환경도 있습니다. 이때는 VM 내부의 리눅스 **systemd 타이머**가 정해진 시각에 `systemctl poweroff` 를 실행하는 대안을 씁니다.

게스트 OS 안에서 `poweroff` 가 끝나면 Compute Engine 하이퍼바이저가 VM 을 `TERMINATED` 상태로 전환합니다.[^gcp-stop] 별도 클라우드 IAM 없이도 야간 컴퓨트 과금을 즉시 멈출 수 있습니다.

systemd 유닛 구조와 `OnCalendar` 표현식은 [systemctl 유닛 설정·타이머](../../../02_os/docs/cmd/service/systemctl%20유닛%20설정·타이머.md)에 있습니다. 자동 정지 타이머에서 반드시 지켜야 할 옵션은 `Persistent=false` 입니다.[^systemd-timer]

```bash
# /etc/systemd/system/auto-poweroff.service — 정지 작업을 수행하는 oneshot 서비스
[Unit]
Description=Nightly non-prod VM auto poweroff

[Service]
Type=oneshot
ExecStart=/usr/bin/systemctl poweroff
```

```bash
# /etc/systemd/system/auto-poweroff.timer — 매일 22:00 정지, 누락 회차 소급 금지
[Unit]
Description=Trigger nightly VM poweroff at 22:00

[Timer]
OnCalendar=*-*-* 22:00:00
Persistent=false

[Install]
WantedBy=timers.target
```

`systemd.timer(5)` 에서 `Persistent=true` 는 마지막 실행 시각을 디스크에 기록합니다. 타이머가 꺼져 있던 동안 `OnCalendar` 시각을 놓치면 다음 부팅 직후 즉시 서비스를 소급 실행합니다.[^systemd-timer] 보안 패치용 `apt-daily-upgrade.timer` 가 이 동작으로 비계획 변경을 부른 사례는 [파이프라인 밖에서 노드를 바꾸는 장치](../../../troubleshooting/_concepts/os-파이프라인-밖에서-노드를-바꾸는-장치.md)에 있습니다.

반면 자동 종료 타이머에 `Persistent=true` 를 넣으면 예약 시각(22:00)을 꺼진 채 지난 다음 첫 부팅마다 한 번 즉시 종료됩니다. 전날 19:00 에 VM 이 꺼진 뒤 다음 날 09:00 에 다시 켜면 systemd 가 놓친 22:00 회차를 감지합니다. 그 결과 부팅 직후 `systemctl poweroff` 가 한 번 소급 실행되고 마지막 실행 시각이 갱신되므로, 직후 다시 켜면 또 꺼지지는 않습니다.[^systemd-timer] 기본값이 `false` 더라도 의도를 고정하려면 `Persistent=false` 를 명시합니다.[^systemd-timer]

게스트 `systemd` 타이머는 두 가지 한계도 안고 있습니다. 첫째, 이미 `TERMINATED` 로 꺼진 VM 은 게스트 OS 가 돌지 않으므로 자동 기동(start)을 걸 수 없습니다. 둘째, 게스트 커널 패닉이나 메모리 고갈로 OS 가 멈추면 타이머가 발동하지 않아 VM 이 계속 과금됩니다.

| 비교 항목 | GCP Instance Schedule(하이퍼바이저) | 게스트 `systemd` 타이머(`poweroff`) |
|---|---|---|
| 실행 위치 | Compute Engine 제어 평면(VM 외부) | VM 게스트 OS 내부 |
| 필수 클라우드 IAM | 서비스 에이전트 `compute.instances.start`·`stop` | 없음(VM 내부 root 권한만 필요) |
| 자동 기동(Start) 지원 | 가능(출근 전 자동 기동·야간 정지 모두 가능) | 불가(정지 전용, 기동은 수동·외부 트리거) |
| 게스트 커널 패닉 시 정지 | 가능(외부 제어 평면이 강제 정지) | 불가(OS 정지 시 타이머 미동작·과금 지속) |
| 발동 시각 정밀도 | 예약 시각 기준 최대 15분 지연 가능[^gcp-schedule] | 게스트 시스템 시계 기준 초 단위 발동 |
| 누락 회차 소급 종료 위험 | 없음 | `Persistent=true` 오설정 시 22:00 을 꺼진 채 지난 다음 첫 부팅마다 한 번 즉시 종료 |



## 결정 치트시트

> 클라우드 사설 접속 경로, 폐쇄망 격리, 비운영 비용 방어 선택을 상황별 규칙으로 압축했습니다.

| 상황 | 선택 | 이유 |
|---|---|---|
| GCP 사설 VM 에 에이전트 없이 단순 SSH 접속 | GCP IAP TCP 포워딩(`--tunnel-through-iap`) | `35.235.240.0/20` 인바운드 1개와 IAM 만으로 외부 IP 없이 접속, 기본 무료 |
| AWS 사설 EC2 에 인바운드 22번 0개·명령 감사 필요 | AWS SSM Session Manager + PrivateLink | 에이전트 443 아웃바운드 모델로 인바운드 0개 유지, 일반 셸 세션 S3·CloudWatch 감사 지원(설정 시, SSH·포트포워딩 미기록) |
| IAP 를 닫은 GCP Air-gap 노드에 SSH·웹 UI 접속 | Bastion `ProxyCommand` `-- -W %h:%p` + `-L` | Bastion 에 키를 복사하지 않고 종단 간 인증과 무노출 웹 UI 중계 달성 |
| GCP Air-gap 노드의 외부·Google API 우회 차단 | 외부 IP 제거 + `PGA=false` + Egress `1000 DENY`/`900 ALLOW` + 내부 Ingress 허용 | 방화벽으로 닫을 수 있는 범위에서 묵시적 `65535` 허용과 PGA 우회 차단(메타데이터 `169.254.169.254` 항상 허용 예외) |
| 중단 허용 비운영·실습 VM 비용 최소화 | GCP Spot VM(`STOP`) + 하이퍼바이저 스케줄 | 최대 91% 할인과 데이터 보존, 커널 패닉 시에도 제어 평면이 정지 보장 |
| 프로젝트 서비스 에이전트 IAM 변경 불가 환경의 야간 정지 | 게스트 `systemd` 타이머(`poweroff`, `Persistent=false`) | 클라우드 IAM 없이 `TERMINATED` 전환, 다음 날 부팅 직후 즉시 재종료 방지 |



## 자가 점검

> 본문을 덮고 아래 질문 5개에 먼저 스스로 답한 뒤 파일 끝 정답 절과 대조하세요.

1. 사설 서브넷의 GCP VM 과 AWS EC2 에서 22번 인바운드 규칙을 전부 지웠습니다. GCP IAP 와 AWS SSM 중 어느 쪽이 깨지며 AWS 프라이빗 서브넷에 NAT 도 없다면 무엇이 더 필요한가요?
2. `10.200.0.20` 노드에 붙으려고 `ProxyCommand gcloud compute start-iap-tunnel bastion 22 --listen-on-stdin` 을 적었습니다. `ssh airgap-01` 이 오류 없이 Bastion 에 붙은 원인과 수정 방법은 무엇인가요?
3. Air-gap 노드에서 외부 IP 를 지우고 `Egress 1000 DENY` 만 걸자 내부 DNS(`10.200.0.10:53`)까지 끊겼습니다. 반대로 `Egress` 규칙 없이 외부 IP 만 지우자 Google API 로 패킷이 나갔습니다. 원인과 방화벽으로 닫을 수 있는 범위의 격리 조합은 무엇인가요?
4. GCP Spot VM 을 `--instance-termination-action=STOP` 으로 띄웠다가 선점되어 일주일간 `TERMINATED` 상태로 두었습니다. 컴퓨트 비용은 멈췄는데 청구서에 스토리지 요금이 남은 원인과 `DELETE` 와의 차이는 무엇인가요?
5. 야간 자동 정지용 게스트 `systemd` 타이머에 `OnCalendar=*-*-* 22:00:00` 과 `Persistent=true` 를 넣었습니다. 전날 19:00 에 끈 VM 을 다음 날 09:00 에 켜자 몇 초 만에 다시 꺼진 원인과 게스트 타이머의 한계는 무엇인가요?



## 정답 (자답 후 펼치기)

> 위 자가 점검 질문 5개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — IAP 방화벽과 SSM 아웃바운드

GCP IAP TCP 포워딩이 깨집니다. IAP 는 `35.235.240.0/20` 에서 VM 22번 포트로 들어오는 인바운드 모델이기 때문입니다.

반면 AWS SSM Session Manager 는 EC2 내부 SSM Agent 가 HTTPS 443 아웃바운드로 먼저 연결하므로 인바운드 22번 규칙이 0개여도 동작합니다. NAT 없는 프라이빗 서브넷에서는 `ssm`·`ssmmessages` 와 구버전 에이전트(`3.3.40.0` 미만) 대비용 `ec2messages` PrivateLink 엔드포인트가 추가로 필요합니다. 여기에 443 통신 허용과 `AmazonSSMManagedInstanceCore` IAM 권한을 함께 붙여야 합니다.

### 정답 2 — start-iap-tunnel과 -W 함정

`start-iap-tunnel bastion 22 --listen-on-stdin` 은 표준 입출력을 Bastion 22번 포트에 직결할 뿐 `%h`(`10.200.0.20`)를 전달하지 않습니다. 그래서 `ssh airgap-01` 이 오류 없이 Bastion 의 `sshd` 에 로그인됩니다.

이를 고치려면 `ProxyCommand` 에 `gcloud compute ssh bastion --project=PROJECT_ID --zone=ZONE --tunnel-through-iap -- -W %h:%p` 를 씁니다. 바깥 `ssh` 에 `IdentityFile ~/.ssh/google_compute_engine` 을 함께 지정합니다. 그러면 Bastion `sshd` 가 `10.200.0.20:22` 로 내부 TCP 스트림을 중계하고 로컬 PC 가 종단 간 키 인증을 직접 수행합니다.

### 정답 3 — Air-gap Egress와 PGA 경계

첫 번째 현상은 `priority 1000 DENY 0.0.0.0/0` 규칙이 묵시적 Egress 허용(`65535`)뿐 아니라 내부 서브넷 트래픽까지 막았기 때문입니다. Bastion(`10.200.0.10`)의 DNS·Registry 로 나가려면 더 높은 우선순위인 `priority 900 ALLOW 10.200.0.0/24` 를 먼저 배치해야 합니다.

두 번째 현상은 서브넷의 Private Google Access(`private_ip_google_access`)가 켜져 있어 외부 IP 없는 VM 도 Google API 에 닿았기 때문입니다. 방화벽으로 닫을 수 있는 격리는 외부 IP 제거, `private_ip_google_access = false`, Egress `1000 DENY`·`900 ALLOW` 를 함께 써야 합니다. 필요한 내부 Ingress 허용도 빠짐없이 둡니다(메타데이터 서버 `169.254.169.254` 는 항상 허용 예외).

### 정답 4 — Spot STOP 보존과 디스크 과금

`STOP` 동작은 선점 시 VM 을 `TERMINATED` 상태로 내려 vCPU·메모리 과금만 멈추고 영구 디스크는 데이터 보존을 위해 유지합니다. 영구 디스크와 스냅샷, 고정 외부 IP 는 VM 이 멈춰 있어도 삭제할 때까지 스토리지·예약 요금이 상시 청구됩니다.

`DELETE` 로 바꾸면 선점 시 VM 과 자동 삭제 영구 디스크가 함께 지워져 정지 중 스토리지 과금은 사라집니다. 대신 디스크 위 작업 데이터와 로그도 즉시 사라지므로 체크포인트가 외부에 저장되는 무상태 작업에만 써야 합니다.

### 정답 5 — Persistent=false와 커널 패닉

`Persistent=true` 는 타이머가 꺼져 있던 동안 놓친 `OnCalendar` 회차(전날 22:00)를 디스크 타임스탬프로 기억합니다. 다음 날 09:00 부팅 직후 타이머가 활성화되면 놓친 `systemctl poweroff` 를 즉시 소급 실행하므로 반드시 `Persistent=false` 를 명시해야 합니다.

또한 게스트 `systemd` 타이머는 OS 내부에서 동작하므로 커널 패닉이나 시스템 멈춤(hang)이 발생하면 실행되지 못해 과금이 이어집니다. 자동 기동(start)도 불가능하므로 제어 평면 강제 정지와 기동이 필요하면 GCP Instance Schedule 을 써야 합니다.



## 참고 자료

[^gcp-iap-tcp]: Google Cloud — Using IAP for TCP forwarding (`35.235.240.0/20`, `roles/iap.tunnelResourceAccessor`, `--tunnel-through-iap`, PuTTY 절 `--listen-on-stdin`, 2026-12-21 확인). <https://cloud.google.com/iap/docs/using-tcp-forwarding>
[^gcp-iap-pricing]: Google Cloud — Identity-Aware Proxy pricing (GCP 리소스 기본 무료·필수 로드밸런싱 networking/compute 과금·Chrome Enterprise Premium 유료 경계, 2026-12-21 확인). <https://cloud.google.com/iap/pricing>
[^gcloud-iap-tunnel]: Google Cloud CLI Reference — `gcloud compute start-iap-tunnel` (위치 인자 `INSTANCE_NAME INSTANCE_PORT`, 2026-12-21 확인). <https://cloud.google.com/sdk/gcloud/reference/compute/start-iap-tunnel>
[^gcloud-ssh]: Google Cloud CLI Reference — `gcloud compute ssh` (`--tunnel-through-iap`, `~/.ssh/google_compute_engine`, `-- SSH_ARGS`, 2026-12-21 확인). <https://cloud.google.com/sdk/gcloud/reference/compute/ssh>
[^gcp-firewalls]: Google Cloud — VPC firewall rules (묵시적 `65535` 규칙·우선순위·`169.254.169.254` 항상 허용과 DNS 해석, 2026-12-21 확인). <https://cloud.google.com/vpc/docs/firewalls>
[^gcp-pga]: Google Cloud — Configure Private Google Access (`private-ip-google-access`, 2026-12-21 확인). <https://cloud.google.com/vpc/docs/configure-private-google-access>
[^gcp-spot]: Google Cloud — Spot VMs (최대 91% 할인·30초 선점·`STOP`/`DELETE`·영구 디스크 과금, 2026-12-21 확인). <https://cloud.google.com/compute/docs/instances/spot>
[^gcp-create-spot]: Google Cloud — Create and use Spot VMs (`--provisioning-model=SPOT`, `--instance-termination-action`, 2026-12-21 확인). <https://cloud.google.com/compute/docs/instances/create-use-spot>
[^gcp-stop]: Google Cloud — Stop and start a compute instance (게스트 `poweroff` → `TERMINATED`·정지 중 디스크 과금, 2026-12-21 확인). <https://cloud.google.com/compute/docs/instances/stop-start-instance>
[^gcp-schedule]: Google Cloud — Schedule a VM instance to start and stop (서비스 에이전트 권한·최대 15분 지연, 2026-12-21 확인). <https://cloud.google.com/compute/docs/instances/schedule-instance-start-stop>
[^gcp-sa]: Google Cloud — Service accounts (Compute Engine 서비스 에이전트 형식, 2026-12-21 확인). <https://cloud.google.com/compute/docs/access/service-accounts>
[^gcp-guest-agent]: Google Cloud — Guest Agent README (비 OS Login 시 `authorized_keys` 관리·OS Login 활성화 시 `sshd`·`nsswitch.conf`·PAM 설정, 2026-12-22 확인). <https://github.com/GoogleCloudPlatform/guest-agent/blob/main/README.md>
[^gcp-guest-oslogin]: Google Cloud — Guest OS Login README (`sshd` `AuthorizedKeysCommand` `google_authorized_keys` 메타데이터 키 직접 조회, 2026-12-22 확인). <https://github.com/GoogleCloudPlatform/guest-oslogin/blob/master/README.md>
[^aws-spot-billing]: Amazon EC2 — Billing for interrupted Spot Instances (첫 1시간 내 EC2 중단 시 미과금·직접 중지/종료 시 초 단위 과금(SUSE 제외), 2026-12-21 확인). <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/billing-for-interrupted-spot-instances.html>
[^aws-ssm]: AWS Systems Manager — AWS Systems Manager Session Manager (인바운드 포트·배스티온 불필요·포트포워딩·로깅 활성화, 2026-12-21 확인). <https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html>
[^aws-ssm-prereq]: AWS Systems Manager — Prerequisites for Session Manager (SSM Agent 2.3.68.0+·Session Manager plugin·HTTPS 443 엔드포인트, 2026-12-21 확인). <https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html>
[^aws-ssm-vpc]: AWS Systems Manager — Create VPC endpoints for Systems Manager (`ssm`·`ssmmessages`·`ec2messages` PrivateLink, SSM Agent 3.3.40.0+ `ssmmessages` 우선 사용, 2026-12-21 확인). <https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html>
[^aws-ssm-iam]: AWS Systems Manager — Configure instance permissions (`AmazonSSMManagedInstanceCore`, 2026-12-21 확인). <https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-instance-permissions.html>
[^aws-ssm-ssh]: AWS Systems Manager — Enable SSH connections through Session Manager (`AWS-StartSSHSession` `ProxyCommand`, SSM Agent 2.3.672.0+, Session Manager plugin 1.1.23.0+, SSH·포트포워딩 입출력 미기록, 2026-12-21 확인). <https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-getting-started-enable-ssh-connections.html>
[^aws-ssm-pricing]: AWS Systems Manager Pricing (EC2 Session Manager 무료·하이브리드 `$0.05/session`, 2026-12-21 확인). <https://aws.amazon.com/systems-manager/pricing/>
[^ssh-man]: OpenBSD Manual Pages — `ssh(1)` (`-W host:port` stdio 포워딩, 2026-12-21 확인). <https://man.openbsd.org/ssh.1>
[^systemd-timer]: Linux manual page — `systemd.timer(5)` (`Persistent=` 기본 `false`·소급 실행 동작, 2026-12-21 확인). <https://man7.org/linux/man-pages/man5/systemd.timer.5.html>

- [AWS VPC·Transit Gateway·PrivateLink](./AWS%20VPC·Transit%20Gateway·PrivateLink.md) — AWS PrivateLink Interface VPC Endpoint 구조와 과금 경계
- [AWS 비용 최적화·태깅](./AWS%20비용%20최적화·태깅.md) — AWS Spot Instance 2분 중단 알림·할당 전략과 비운영 자동 정지
- [ssh 접속·config·포트 포워딩 참조 시트](../../../02_os/docs/cmd/ssh/ssh.md) — `-L`·`-R`·`-D` 문법, `ProxyJump`, `ExitOnForwardFailure` 실습
- [계층 3 — 아웃바운드 격리](../../../02_os/docs/proxy/02-03.outbound-isolation.md) — 폐쇄망 forward proxy 대 내부 미러(Nexus·Harbor)와 런타임 리다이렉션
- [파이프라인 밖에서 노드를 바꾸는 장치](../../../troubleshooting/_concepts/os-파이프라인-밖에서-노드를-바꾸는-장치.md) — `systemd` 타이머 `Persistent=true` 소급 발동과 비계획 변경 사례
