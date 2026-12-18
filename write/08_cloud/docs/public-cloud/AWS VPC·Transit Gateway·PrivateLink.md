---
title: "AWS VPC·Transit Gateway·PrivateLink"
tags: [aws, vpc, vpc-peering, transit-gateway, privatelink, vpc-endpoint, direct-connect, route53-resolver, hybrid-network]
status: draft
source:
  - https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html
  - https://docs.aws.amazon.com/vpc/latest/peering/invalid-peering-configurations.html
  - https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html
  - https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html
  - https://docs.aws.amazon.com/vpc/latest/tgw/tgw-vpc-attachments.html
  - https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html
  - https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html
  - https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html
  - https://docs.aws.amazon.com/vpc/latest/privatelink/create-endpoint-service.html
  - https://docs.aws.amazon.com/directconnect/latest/UserGuide/WorkingWithVirtualInterfaces.html
  - https://docs.aws.amazon.com/directconnect/latest/UserGuide/direct-connect-gateways.html
  - https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNRoutingTypes.html
  - https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html
  - https://aws.amazon.com/transit-gateway/pricing/
  - https://aws.amazon.com/privatelink/pricing/
  - https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html
  - https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-forwarding-inbound-queries.html
  - https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-forwarding-outbound-queries.html
allow:
  - "10.10.0.0/16 · 10.20.0.0/16 · 10.30.0.0/16 · 192.168.0.0/16"  # VPC·온프레미스 예시용 RFC 1918 사설 대역
  - "169.254.0.0/16"  # AWS Direct Connect eBGP 피어링용 표준 링크 로컬 대역
related:
  - ../../book/networking-and-kubernetes/06-01.AWS%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%82%B9%EA%B3%BC%20EKS%20%E2%80%94%20VPC%20%EB%B6%80%ED%92%88%EC%9C%BC%EB%A1%9C%20%EC%A1%B0%EB%A6%BD%ED%95%98%EB%8A%94%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md
  - ../../../02_os/docs/network/02-01.bind9%C2%B7Split%20DNS.md
  - ../../../07_devops/book/fdsd_fundamentals-devops/07-01.How%20to%20Set%20Up%20Networking.md
  - ../../book/networking-and-kubernetes/02-02.%EC%BB%A4%EB%84%90%EC%9D%B4%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%ED%8C%90%EC%A0%95%ED%95%98%EB%8A%94%20%EC%B8%B5%20%E2%80%94%20Netfilter%C2%B7Conntrack%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85.md
  - ./AWS%20비용%20최적화·태깅.md
  - ./AWS%20DR·Multi-Region·RDS%20PITR.md
  - ./README.md
updated: 2026-12-19
---

# AWS VPC·하이브리드 망

---

> 단일 VPC(Virtual Private Cloud)를 넘어 여러 VPC 와 온프레미스 데이터센터를 사설로 이을 때 연결 방식이 갈립니다. 연결 수·CIDR 겹침·전이성·과금 축에 따라 VPC Peering, Transit Gateway, PrivateLink, Direct Connect 를 선택합니다.

## 학습 목표

> 멀티 VPC 와 하이브리드 망의 연결 패턴을 라우팅 경계와 비용 축으로 고르고 운영 함정을 진단할 수 있습니다. 단일 VPC 내부 부품인 서브넷·IGW·NAT·보안 그룹·NACL 자체의 세부 동작은 다루지 않습니다.

1. 멀티 VPC·하이브리드 확장 시 메시 폭발, CIDR 충돌, 이그레스 비용이 생기는 원인을 설명할 수 있습니다.
2. VPC Peering 의 비전이성 제약과 AWS Transit Gateway(TGW) 라우트 테이블 격리 구조를 비교해 설계할 수 있습니다.
3. Gateway Endpoint 와 Interface Endpoint(AWS PrivateLink)를 구분하고 중복 CIDR 단방향 노출 원리를 설명할 수 있습니다.
4. Direct Connect VIF 3종과 VPN 백업 우선순위, Route 53 Resolver 양방향 DNS 흐름을 추적할 수 있습니다.
5. 비대칭 라우팅, TGW 기본 전파 실수, PrivateLink AZ 불일치 함정의 원인과 예방 조치를 판단할 수 있습니다.



## 1. 멀티 VPC·하이브리드 확장 문제

> VPC 수가 늘고 온프레미스 데이터센터까지 엮이면 1:1 연결이 급증합니다. 주소 대역 충돌과 NAT 이그레스 비용도 함께 커집니다.

단일 VPC 안의 기본 부품인 서브넷·IGW·NAT 게이트웨이·보안 그룹·NACL 은 [AWS 네트워킹과 EKS — VPC 부품으로 조립하는 클러스터](../../book/networking-and-kubernetes/06-01.AWS%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%82%B9%EA%B3%BC%20EKS%20%E2%80%94%20VPC%20%EB%B6%80%ED%92%88%EC%9C%BC%EB%A1%9C%20%EC%A1%B0%EB%A6%BD%ED%95%98%EB%8A%94%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md)에서 다룹니다. 여기서는 VPC 가 여러 개로 늘고 사내 데이터센터와 이어질 때 터지는 세 가지 경계 문제를 봅니다.

### 메시 폭발과 라우팅 관리 한계

VPC 가 4개일 때는 모든 쌍을 잇는 1:1 연결이 6개뿐입니다. VPC 가 20개로 늘면 풀 메시(full mesh) 연결 수는 `N(N-1)/2` 공식에 따라 190개로 불어납니다.

새 VPC 하나를 붙일 때마다 기존 19개 VPC 의 서브넷 라우팅 테이블을 전부 고쳐야 합니다. 여기에 온프레미스 데이터센터까지 개별 VPN(Virtual Private Network)으로 물리면 경로 정책이 감당하기 어렵게 흩어집니다.

### CIDR 충돌과 주소 재설계 비용

IP 주소 대역을 프리픽스 길이(`/16` 등)로 나누는 할당 체계를 **CIDR**(Classless Inter-Domain Routing)이라 합니다. 초기에는 팀마다 관성적으로 `10.10.0.0/16` 같은 동일한 사설 대역으로 VPC 를 만들기 쉽습니다.

인수합병이나 외부 SaaS(Software as a Service) 연동 시점에는 주소가 이미 겹쳐 있는 경우가 흔합니다. L3(네트워크 계층) 라우팅 기반 연결은 목적지 주소가 겹치면 어느 VPC 로 패킷을 보낼지 결정하지 못합니다. 운영 중인 VPC 의 주소를 바꾸려면 사실상 새 VPC 로 마이그레이션해야 합니다.

### 인터넷 경유 보안 노출과 이그레스 비용

사설 연결 없이 공인 엔드포인트로 AWS API 나 타 계정 서비스를 호출하면 트래픽이 NAT 게이트웨이와 인터넷 게이트웨이를 지납니다. 공인 IP 구간을 거치므로 보안 감사에서 사설망 격리 요건을 충족하기 어렵습니다.

비용 부담도 큽니다. NAT 게이트웨이는 시간당 고정 요금과 별개로 처리 GB 당 비용이 붙습니다. 여기에 인터넷 방향 데이터 전송(egress) 요금까지 더해지면 S3 대량 백업이나 컨테이너 이미지 풀만으로 비용이 급증합니다. 단가와 전송 경로별 과금 구조는 [AWS 비용 최적화·태깅](./AWS%20비용%20최적화·태깅.md)에서 다룹니다.



## 2. VPC Peering·TGW 경계

> 소수 VPC 간 저지연·저비용 직결은 VPC Peering 이 맡습니다. 다수 VPC 와 온프레미스의 중앙 라우팅과 환경 격리는 AWS Transit Gateway(TGW)가 맡습니다.

VPC 수가 늘면 1:1 연결만으로는 경로 관리 한계에 부딪히므로 중앙 허브와의 경계를 갈라야 합니다. 아래 그림은 온프레미스(`192.168.0.0/16`)와 TGW 허브(`VPC-A`·`VPC-B`), 3절의 PrivateLink 단방향 경로를 대비한 구조입니다.
![Transit Gateway 격리와 PrivateLink 단방향 경로](_assets/AWS%20VPC%C2%B7Transit%20Gateway%C2%B7PrivateLink.vpc-topology.svg)

도식 위쪽 영역을 먼저 봅니다. 온프레미스 데이터센터가 Direct Connect(주 경로)와 Site-to-Site VPN(백업)을 거쳐 중앙의 Transit Gateway 로 모입니다. TGW 안의 `RT-Prod` 와 `RT-Dev` 가 서로 경로를 전파하지 않아 `VPC-A`(`10.10.0.0/16`)와 `VPC-B`(`10.20.0.0/16`)가 격리됩니다. 아래쪽 PrivateLink 경로는 3절에서 이어 다룹니다.

### VPC Peering 의 비전이성

두 VPC 사이를 AWS 사설 백본으로 1:1 직접 잇는 연결이 **VPC Peering**입니다[^vpc-peering-basics]. 중앙 게이트웨이를 거치지 않아 단일 장애 지점이 없고 대역폭 병목도 생기지 않습니다.

대신 엄격한 제약이 두 가지 있습니다[^vpc-peering-invalid]. 첫째는 **비전이적(non-transitive) 라우팅**입니다. VPC-A 가 VPC-B 와 연결되고 VPC-B 가 VPC-C 와 연결돼도 VPC-A 는 VPC-B 를 거쳐 VPC-C 로 패킷을 보낼 수 없습니다.

이 제약은 게이트웨이 경유에도 그대로 걸립니다[^vpc-peering-invalid]. VPC-A 에 인터넷 게이트웨이·NAT·Direct Connect·VPN 이 붙어 있어도 피어링된 VPC-B 는 그 게이트웨이를 빌려 밖으로 나가지 못합니다.

둘째는 CIDR 비중복 제약입니다[^vpc-peering-basics]. 두 VPC 의 주 CIDR 은 물론 보조 CIDR 중 하나라도 겹치면 피어링 연결을 만들 수 없습니다. 활성 피어링 연결 수도 VPC 당 기본 50개, 증설 시 최대 125개로 제한됩니다.

비용 면에서는 강점이 분명합니다. VPC Peering 은 시간당 연결 요금이 없고 같은 가용 영역(AZ, Availability Zone) 안의 전송은 무료입니다. 서로 다른 AZ 를 넘나드는 트래픽에만 표준 교차 AZ 데이터 전송 요금이 붙습니다.

### Transit Gateway 허브와 격리

리전 단위로 여러 VPC 와 온프레미스를 중앙 허브 하나에 묶는 관리형 L3 라우터가 **AWS Transit Gateway**입니다[^tgw-how]. 허브-앤-스포크(hub-and-spoke) 토폴로지를 쓰므로 VPC 가 `N` 개여도 연결(Attachment)은 `N` 개로 선형 유지됩니다.

TGW 가 단순 스위치가 아니라 보안 경계로 작동하는 이유는 TGW 라우트 테이블 분리 덕분입니다[^tgw-rt]. 라우팅 제어는 두 개념을 조합해 구성합니다.

- **연결(Association)**: TGW 에 붙은 각 Attachment 가 패킷을 보낼 때 참조할 라우트 테이블을 지정합니다. Attachment 하나는 정확히 하나의 라우트 테이블에만 연결됩니다[^tgw-rt].
- **전파(Propagation)**: 특정 Attachment 의 CIDR 경로를 하나 이상의 라우트 테이블에 자동으로 써 넣습니다. Attachment 하나가 여러 라우트 테이블로 경로를 전파할 수 있습니다[^tgw-rt].

이 두 축을 나누면 전통 네트워크의 VRF(Virtual Routing and Forwarding)처럼 망을 격리할 수 있습니다. Prod 와 Dev 를 막고 공통 Shared Services VPC 만 열어 두는 설계는 아래 표처럼 배치합니다.

| TGW 라우트 테이블 | Association (패킷 출발지) | Propagation (도달 허용 목적지) | 결과 |
|---|---|---|---|
| `RT-Prod` | Prod VPC 들 | Prod VPC, Shared VPC, 온프레미스 | Prod 와 공통망·온프레미스만 통신 |
| `RT-Dev` | Dev VPC 들 | Dev VPC, Shared VPC, 온프레미스 | Dev 와 공통망·온프레미스만 통신 |
| `RT-Shared` | Shared Services VPC | Prod VPC, Dev VPC, 온프레미스 | 모든 환경의 응답 회신 경로 보장 |

`RT-Prod` 에 Dev VPC 의 경로를 전파하지 않으면 Prod 에서 Dev 로 가는 경로 자체가 존재하지 않습니다. 특정 대역을 명시적으로 막아야 할 때는 대상이 없는 블랙홀(blackhole) 정적 경로를 넣어 패킷을 즉시 버립니다[^tgw-rt].

### TGW 과금 구조와 경계

Transit Gateway 는 명확한 두 과금 축을 가집니다[^tgw-pricing].

- **Attachment 시간당 요금**: TGW 에 연결한 VPC·VPN·Direct Connect Gateway 연결마다 시간당 고정 요금이 부과됩니다.
- **데이터 처리 요금**: TGW 를 통과하는 트래픽 GB 당 처리 요금이 추가로 붙습니다.

트래픽 규모가 큰 두 VPC 사이라면 TGW 를 거칠 때마다 GB 당 처리 요금이 누적됩니다. 이런 대용량 1:1 구간만 별도 VPC Peering 으로 우회하면 비용을 줄일 수 있습니다. 나머지 다수 VPC 의 관리와 격리만 TGW 에 맡기는 혼합 구성이 실무에서 자주 쓰입니다.

또한 TGW 도 기본은 L3 라우팅 허브입니다. 같은 TGW 라우트 테이블에 CIDR 이 겹치는 두 VPC 를 전파하면 경로 충돌이 일어납니다. 주소가 겹치는 외부 계정이나 SaaS 를 붙여야 한다면 3절의 PrivateLink 로 경계를 바꿔야 합니다.



## 3. PrivateLink 와 엔드포인트

> VPC Endpoint 는 인터넷과 NAT 없이 서비스로 사설 경로를 엽니다. AWS PrivateLink 는 CIDR 이 겹치는 VPC 사이에도 L4 단방향 연결을 제공합니다.

여러 사설 연결 방식 중 무엇을 고를지는 전이성·CIDR 겹침·방향·비용 축으로 갈립니다. 아래 격자는 VPC Peering·Transit Gateway·PrivateLink·Gateway Endpoint·Direct Connect 다섯 방식을 다섯 축으로 비교한 지도입니다.
![AWS 사설 연결 방식 5종 비교 격자](_assets/AWS%20VPC%C2%B7Transit%20Gateway%C2%B7PrivateLink.connect-matrix.svg)

표의 주황색 강조 칸(`PrivateLink × CIDR 겹침`)에 주목합니다. L3 라우팅 기반인 Peering·TGW·Direct Connect 는 주소 대역이 겹치면 연결하지 못합니다. 반면 PrivateLink 는 소비자 서브넷에 전용 ENI(Elastic Network Interface)를 만들어 매핑하므로 CIDR 이 같아도 통신합니다.

### Gateway vs Interface 비교

VPC 내부 자원이 공인 인터넷을 거치지 않고 지원 서비스에 사설로 닿게 해 주는 가상 장치가 **VPC Endpoint**입니다[^pl-what]. 구현 방식은 두 갈래로 나뉩니다.

| 비교 축 | Gateway Endpoint | Interface Endpoint (PrivateLink) |
|---|---|---|
| 동작 원리 | 서브넷 라우트 테이블에 AWS 관리형 Prefix List 경로 추가[^gw-ep] | 소비자 서브넷 안에 사설 IP 를 가진 ENI 생성[^pl-aws] |
| 지원 대상 | Amazon S3, Amazon DynamoDB 두 서비스만 지원[^gw-ep] | 대부분 AWS 서비스, Marketplace SaaS, 자체 Endpoint Service |
| 보안 통제 | 엔드포인트 정책(IAM 리소스 정책) | 보안 그룹(SG) + 엔드포인트 정책 |
| 온프레미스·타 VPC 경유 | 불가(해당 VPC 내부 자원만 사용 가능) | 가능(DX·VPN·TGW 경유해 ENI 사설 IP 호출 가능) |
| 요금 | 무료(시간당·GB 처리 요금 없음) | AZ 당 ENI 시간 요금 + 처리 GB 요금[^pl-pricing] |

S3 와 DynamoDB 를 같은 VPC 안에서만 호출한다면 Gateway Endpoint 가 기본 선택입니다. 추가 비용이 0원이고 라우트 테이블 경로 한 줄로 NAT 게이트웨이를 완전히 우회하기 때문입니다.

반면 온프레미스 서버가 Direct Connect 를 타고 S3 에 사설로 접근해야 한다면 Gateway Endpoint 는 쓸 수 없습니다. 라우트 테이블 항목은 VPC 밖으로 전파되지 않기 때문입니다. 이때는 사설 IP 를 부여받는 S3 용 Interface Endpoint 를 배치해야 합니다.

### CIDR 중복 허용과 단방향 노출

Interface Endpoint 를 받치는 기반 기술이 **AWS PrivateLink**입니다[^pl-what]. 자체 서비스나 SaaS 를 타 계정·타 VPC 에 사설로 공개할 때는 제공자(Provider)와 소비자(Consumer)로 역할이 갈립니다.

앞선 2절 도식의 아래쪽 영역이 이 흐름을 보여 줍니다. 제공자 VPC 는 백엔드 대상 앞에 L4 로드밸런서인 NLB(Network Load Balancer)를 세웁니다. 이어 이 NLB 를 **VPC Endpoint Service** 로 등록합니다[^pl-svc]. 소비자 VPC 는 그 서비스 이름으로 Interface Endpoint 를 만들어 자기 서브넷 안에 ENI 를 배치합니다.

이 구조가 두 가지 핵심 특성을 만들어 냅니다.

1. **CIDR 겹침 허용**: 소비자 앱은 상대방 VPC 의 IP 가 아니라 자기 서브넷에 생긴 ENI 의 사설 IP 로 패킷을 보냅니다. AWS 내부 전송 평면(Hyperplane)이 트래픽을 제공자 NLB 로 매핑합니다. 덕분에 소비자와 제공자 VPC 가 둘 다 `10.10.0.0/16` 을 써도 라우팅 충돌이 생기지 않습니다.
2. **L4 단방향 연결 시작**: 연결은 오직 소비자에서 제공자 방향으로만 시작할 수 있습니다[^pl-what]. 제공자 백엔드에서 소비자 VPC 의 인스턴스로 먼저 TCP·UDP 세션을 여는 것은 구조적으로 막혀 있습니다. 따라서 신뢰 경계가 다른 계정에 내 VPC 전체를 피어링으로 열지 않고 특정 포트만 노출할 수 있습니다.

여기에 Private DNS 옵션을 켜면 AWS 가 소비자 VPC 에 관리형 Route 53 프라이빗 호스팅 영역을 자동 연결합니다[^pl-aws]. 앱이 기존 공인 도메인(`sqs.ap-northeast-2.amazonaws.com` 등)을 그대로 호출해도 DNS 질의가 ENI 사설 IP 로 풀립니다. 코드나 설정의 엔드포인트 주소를 바꾸지 않고 사설 경로로 전환할 수 있습니다.

### NAT·이그레스 비용 절감

프라이빗 서브넷 노드가 ECR 이미지를 받거나 CloudWatch 로그·S3 를 자주 호출할 때 엔드포인트가 없으면 요청이 NAT 게이트웨이를 지납니다.

S3 와 DynamoDB 는 Gateway Endpoint 로 전환하는 즉시 NAT 처리 요금이 0원으로 떨어집니다. 다른 AWS 서비스도 Interface Endpoint 의 GB 당 처리 요금이 NAT 게이트웨이보다 낮습니다. 트래픽이 일정량을 넘으면 AZ 당 시간 요금을 상쇄하고도 전체 비용이 줄어듭니다.

반대로 트래픽이 거의 없는 개발 계정에 Interface Endpoint 를 수십 개씩 깔아 두면 AZ 당 시간 고정비만 쌓입니다. 따라서 배포 전 트래픽 규모를 먼저 재야 합니다. NAT 처리비와 교차 AZ 요금을 합친 손익 계산은 [AWS 비용 최적화·태깅](./AWS%20비용%20최적화·태깅.md)의 이그레스 절에서 이어서 봅니다.



## 4. Direct Connect·DNS

> 온프레미스와 AWS 를 일관된 대역폭과 낮은 지연으로 잇는 전용선이 AWS Direct Connect 입니다. 양쪽 사설 도메인을 서로 풀려면 Route 53 Resolver 엔드포인트로 조건부 전달을 묶어야 합니다.

### Direct Connect 와 VIF 3종

공용 인터넷을 거치지 않고 온프레미스 데이터센터와 AWS 리전을 물리 전용 회선으로 연결하는 서비스가 **AWS Direct Connect**(DX)입니다.

고객사 라우터와 AWS 장비는 Direct Connect Location(전용선 연동 거점)에서 광케이블로 만납니다. 두 장비는 그 위에서 eBGP(External Border Gateway Protocol)로 경로를 주고받습니다.

물리 회선 하나 위에는 목적에 따라 논리적인 **VIF**(Virtual Interface, 가상 인터페이스)를 올려 트래픽을 분리합니다[^dx-vif].

| VIF 종류 | 연결 대상 | 주소 체계 | 주 용도 |
|---|---|---|---|
| Private VIF | 단일 VPC 의 VGW 또는 Direct Connect Gateway | 사설 IP (RFC 1918) | 특정 VPC 사설망 직결 |
| Public VIF | AWS 리전·글로벌 공인 서비스 엔드포인트(S3 등) | 고객 소유 공인 IP | 전용선으로 AWS 공인 API 접근 |
| Transit VIF | Direct Connect Gateway 를 거쳐 하나 이상의 TGW | 사설 IP (RFC 1918) | 멀티 VPC·멀티 계정 허브 연동 |

여기서 Direct Connect Gateway(DXGW)는 여러 리전의 VGW 나 TGW 를 한 회선에 묶어 주는 글로벌 리소스입니다[^dx-gw]. DXGW 를 끼우면 서울 거점 회선 하나로 다른 상용 리전의 VPC 나 TGW 까지 사설로 도달할 수 있습니다.

Private VIF 와 Transit VIF 의 BGP 피어링 구간에는 고객이 지정한 점대점 IP 를 쓸 수 있습니다. 별도 지정이 없으면 AWS 가 자동 할당하는 링크 로컬 대역(`169.254.0.0/16` 안의 `/29`)을 사용합니다. Public VIF 는 고객이 소유한 공인 IP 로 피어링합니다.

### Site-to-Site VPN 백업 이중화

물리 전용선도 거점 장비 점검이나 광케이블 단선으로 끊길 수 있습니다. 그래서 실무에서는 Direct Connect 를 주 경로로 두고 인터넷 기반 IPsec 터널인 Site-to-Site VPN 을 백업으로 붙입니다. 회선이 아니라 리전 전체가 멈추는 경우의 복구 전략은 [AWS DR·Multi-Region·RDS PITR](./AWS%20DR·Multi-Region·RDS%20PITR.md)에서 다룹니다.

Direct Connect 는 기본 회선 자체가 암호화되지 않습니다. 회선 구간 암호화가 필수라면 전용 10G·100G 포트에서 MACsec 을 켜거나 Public VIF 위에 IPsec VPN 터널을 얹어 씁니다.

두 경로가 같은 온프레미스 CIDR(`192.168.0.0/16`)을 광고할 때 AWS 쪽 경로 선택은 다음 순서를 따릅니다[^vpc-route-priority].

1. **최장 프리픽스 일치(Longest Prefix Match)**: `/24` 처럼 더 구체적인 프리픽스가 `/16` 보다 연결 종류와 무관하게 무조건 이깁니다.
2. **동일 프리픽스 길이일 때 연결 종류별 우선순위**: 경로를 받는 라우트 테이블이 어디인지에 따라 순서가 다릅니다.
   - VGW 경로를 전파받는 VPC 라우트 테이블: Direct Connect BGP 경로, Site-to-Site VPN 정적 경로, VPN BGP 경로 순입니다[^vpc-route-priority][^vpn-routing].
   - TGW 라우트 테이블: 정적 경로(VPN 정적 경로 포함)가 먼저입니다. 이어서 VPC 전파 경로, Direct Connect Gateway 전파 경로 순이고 Site-to-Site VPN 전파 경로는 그 뒤입니다[^tgw-how].

어느 쪽이든 정적 경로를 섞지 않고 둘 다 BGP 로 광고하면 Direct Connect 가 VPN 을 이깁니다[^vpc-route-priority][^tgw-how]. TGW 에서 VPN 정적 경로를 쓰면 Direct Connect 전파 경로보다 앞서므로 백업 VPN 은 BGP 로 구성하는 편이 안전합니다.

이 우선순위는 AWS → 온프레미스 방향에만 적용됩니다. 반대 방향(온프레미스 → AWS)은 사내 라우터가 결정합니다. 따라서 사내 라우터에서도 Direct Connect BGP 세션에 더 높은 Local Preference 값을 주어야 합니다. 대안으로 VPN 쪽에 AS_PATH Prepending 을 걸어 양방향 경로를 일치시킵니다.

### Route 53 Resolver 양방향

전용선과 TGW 로 IP 패킷이 통해도 도메인 이름이 풀리지 않으면 앱이 접속하지 못합니다. AWS VPC 의 기본 DNS 리졸버(VPC CIDR 의 `.2` 주소)는 VPC 밖에서 직접 질의할 수 없습니다. 반대로 AWS Private Hosted Zone 은 사내 DNS 서버가 알지 못합니다.

온프레미스 클라이언트와 사내 DNS(bind9)의 조건부 전달 원리는 [bind9·Split DNS](../../../02_os/docs/network/02-01.bind9%C2%B7Split%20DNS.md)에서 다룹니다. AWS 쪽에서 이 Split DNS 경계를 잇는 구성요소가 **Amazon Route 53 Resolver** 의 두 엔드포인트입니다[^r53-resolver]. 최근 공식 문서는 이 서비스를 Route 53 VPC Resolver 라는 이름으로도 부릅니다.

- **Inbound Endpoint(온프레미스 → AWS)**: 지정한 VPC 서브넷에 ENI 와 사설 IP 를 만듭니다[^r53-in]. 온프레미스 DNS 서버에 `aws.internal` 도메인의 조건부 포워더로 이 ENI IP 를 등록합니다. 그러면 사내 PC 질의가 전용선을 타고 Route 53 Private Hosted Zone 레코드를 풀어 갑니다.
- **Outbound Endpoint(AWS → 온프레미스)**: VPC 자원이 사내 도메인(`corp.internal`)을 질의하면 VPC 리졸버가 Forwarding Rule(전달 규칙)을 검사합니다[^r53-out]. 규칙과 일치한 도메인만 Outbound Endpoint ENI 를 통해 사내 DNS 서버 IP 로 넘깁니다.

고가용성을 위해 Inbound 와 Outbound 엔드포인트는 모두 서로 다른 2개 이상의 AZ 에 ENI 를 배치하는 편이 좋습니다[^r53-resolver]. 멀티 계정 환경에서는 공용 네트워크 VPC 한 곳에만 엔드포인트를 둡니다. 그리고 Forwarding Rule 을 AWS RAM(Resource Access Manager)으로 나머지 계정에 공유해 ENI 시간당 비용을 줄입니다.



## 5. 연결 패턴 선택 기준과 운영 함정

> 연결 방식은 VPC 수·CIDR 겹침·전이성·비용 네 축으로 고릅니다. 설계 뒤에는 비대칭 라우팅·TGW 자동 전파·PrivateLink AZ 정렬 세 함정을 반드시 점검해야 합니다.

### 연결 패턴 선택 기준 비교

앞선 절에서 살펴본 다섯 패턴을 실무 의사결정 질문으로 압축하면 아래 기준으로 정리됩니다.

| 상황·요구 조건 | 권장 선택 | 이유 |
|---|---|---|
| 2~5개 VPC 간 대용량·저지연 통신, CIDR 비중복 | VPC Peering | 시간당·GB 처리 요금 없이 동일 AZ 무료, 최저 지연 |
| 10개 이상 VPC 연결, Prod·Dev 격리, 온프레미스 허브 통합 | Transit Gateway | `N` 개 선형 연결 관리와 라우트 테이블 기반 중앙 격리 |
| CIDR 이 겹치는 타 계정·SaaS 에 특정 L4 서비스만 단방향 노출 | AWS PrivateLink | ENI 사설 매핑으로 CIDR 충돌 회피, 역방향 연결 원천 차단 |
| VPC 내부에서 Amazon S3·DynamoDB 대량 호출 | Gateway Endpoint | 추가 과금 없이 NAT 게이트웨이와 인터넷 경로 우회 |
| 예측 가능한 대역폭·저지연으로 대용량 온프레미스 연동 | Direct Connect + VPN | 전용 물리 회선 성능 확보 + IPsec VPN 자동 페일오버 |

단일 패턴만 고집할 필요는 없습니다. 실무의 표준 엔터프라이즈 망은 세 가지 패턴을 조합해 씁니다. TGW 를 중앙 허브로 세워 멀티 VPC 와 Direct Connect(Transit VIF)를 묶고, S3·DynamoDB 는 각 VPC 의 Gateway Endpoint 로 뺍니다. 타사 SaaS 나 CIDR 이 겹치는 파트너 망만 PrivateLink 로 따로 붙입니다.

### 비대칭 라우팅과 Appliance Mode

요청 패킷은 Direct Connect 나 AZ-1 방화벽을 통과했는데 응답이 VPN 이나 AZ-2 방화벽으로 돌아오면 상태 기반(stateful) 방화벽이 패킷을 드롭합니다. 요청 세션 기록이 없기 때문입니다. 커널의 `rp_filter` 와 conntrack 비대칭 드롭 원리는 [커널이 패킷을 판정하는 층 — Netfilter·Conntrack·라우팅](../../book/networking-and-kubernetes/02-02.%EC%BB%A4%EB%84%90%EC%9D%B4%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%ED%8C%90%EC%A0%95%ED%95%98%EB%8A%94%20%EC%B8%B5%20%E2%80%94%20Netfilter%C2%B7Conntrack%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85.md)에서 다룹니다.

TGW 뒤에 중앙 검사(Inspection) 방화벽 VPC 를 둘 때는 해당 VPC Attachment 에서 **Appliance Mode** 를 켜야 합니다[^tgw-attach]. 꺼져 있으면 TGW 가 송수신 트래픽을 서로 다른 AZ 의 방화벽 ENI 로 보내 비대칭 드롭이 생깁니다. Appliance Mode 가 올바르게 동작하려면 검사 VPC Attachment 의 TGW 라우트 테이블에 경로 전파도 켜 두어야 합니다[^tgw-attach].

### TGW 기본 자동 전파 실수

TGW 생성 시 기본값은 새 Attachment 를 기본 라우트 테이블에 자동 연결(`Default route table association`)하도록 켜져 있습니다[^tgw-how]. 동시에 기본 라우트 테이블로 경로를 자동 전파(`Default route table propagation`)하는 옵션도 함께 켜집니다.

이 설정을 끄지 않은 채 새 Dev VPC 나 외부 테스트 VPC 를 붙이면 격리 라우트 테이블을 적용하기 직전에 Prod VPC 와 경로가 열려 버립니다. 환경 격리가 필요한 TGW 는 생성 시점부터 기본 자동 연결과 자동 전파를 모두 꺼야 합니다. 그다음 코드(IaC)로 명시적 라우트 테이블을 지정하는 편이 안전합니다.

### PrivateLink AZ 불일치 과금

AWS 계정마다 논리적 AZ 이름(`ap-northeast-2a`)이 가리키는 물리 데이터센터가 다릅니다. 소비자와 제공자가 다른 계정일 때는 이름이 아니라 물리 **AZ ID**(예: `apne2-az1`)를 대조해 같은 물리 AZ 에 ENI 와 NLB 를 배치해야 합니다.

소비자 측에서도 과금 함정이 생깁니다. 멀티 AZ 워크로드가 Interface Endpoint ENI 를 일부 AZ 에만 두면 다른 AZ 인스턴스는 원격 ENI 를 호출합니다. 여러 AZ 에 ENI 를 두었더라도 Regional DNS(Private DNS)로 호출하면 Route 53 이 건강한 ENI 들로 라운드 로빈 응답을 돌려줍니다[^pl-aws]. 그 결과 AZ-a 인스턴스가 AZ-b ENI 로 트래픽을 보내 표준 EC2 교차 AZ 전송 요금이 쌓입니다.

트래픽이 큰 구간은 같은 AZ 의 ENI 만 가리키는 **Zonal DNS** 이름을 쓰도록 고정해야 합니다. 제공자 NLB 도 불필요한 Cross-Zone Load Balancing 을 켜 두어 지역 데이터 전송 요금이 발생하지 않는지 점검해야 합니다[^pl-svc].



## 자가 점검

> 아래 5개 문항에 먼저 스스로 답해 본 뒤, 바로 아래 정답 절에서 근거와 비교해 보세요.

1. VPC-A 가 VPC-B 와 Peering 으로 연결되고 VPC-B 가 Direct Connect 로 온프레미스와 연결돼 있습니다. VPC-A 의 인스턴스가 온프레미스 서버로 패킷을 보내면 왜 닿지 않으며, 어느 구조로 바꿔야 하나요?
2. 새 Dev VPC 를 기존 Transit Gateway 에 붙였더니 별도 경로를 넣지 않았는데도 Prod VPC 와 통신이 열렸습니다. 어떤 기본 동작 때문이며, Prod·Dev 를 격리하고 Shared Services VPC 만 열려면 Association 과 Propagation 을 어떻게 구성하나요?
3. 협력사 SaaS VPC 와 사내 VPC 가 모두 `10.10.0.0/16` 을 쓰고 있습니다. AWS PrivateLink 로 연결하면 CIDR 을 바꾸지 않고 호출할 수 있는 이유와, 반대로 협력사 백엔드가 사내 VPC 로 먼저 웹훅을 열면 실패하는 이유는 무엇인가요?
4. Direct Connect 와 Site-to-Site VPN 을 같은 `/16` 프리픽스로 이중화했습니다. AWS → 온프레미스는 Direct Connect 를 타는데 온프레미스 → AWS 는 VPN 을 타면서 방화벽 드롭이 납니다. 원인과 온프레미스 BGP 설정은 무엇인가요?
5. 멀티 AZ 서비스가 Interface Endpoint 를 AZ-a 한 곳에만 두고 Regional DNS 로 호출하거나, 타 계정 연동에서 논리적 AZ 이름만 맞춰 배치했습니다. 이때 생기는 교차 AZ 과금·장애 원인과 확인 기준(AZ ID·Zonal DNS)은 무엇인가요?



## 정답 (자답 후 펼치기)

> 위 자가 점검 5개 문항에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — Peering 비전이성과 TGW

VPC Peering 은 비전이적(non-transitive) 연결입니다. 따라서 피어 VPC 에 붙은 Direct Connect·VPN·NAT·IGW 를 경유하는 엣지-투-엣지(edge-to-edge) 라우팅을 지원하지 않습니다. VPC-A 는 VPC-B 의 Direct Connect 를 통해 온프레미스로 나갈 수 없습니다.

이 문제를 해결하려면 VPC-A 와 VPC-B 를 중앙의 AWS Transit Gateway 에 Attachment 로 연결해야 합니다. Direct Connect 도 Transit VIF 와 Direct Connect Gateway 를 통해 같은 TGW 에 붙여 허브-앤-스포크 전이 구조로 전환합니다.

### 정답 2 — TGW 기본 전파와 격리

TGW 생성 시 기본 옵션인 `Default route table association` 과 `Default route table propagation` 이 켜져 있기 때문입니다. 이 상태에서는 새로 붙는 모든 Attachment 가 기본 라우트 테이블에 자동 연결되고 경로가 상호 전파됩니다.

Prod 와 Dev 를 격리하고 공통망만 열려면 기본 자동 연결·전파를 끈 뒤 `RT-Prod`, `RT-Dev`, `RT-Shared` 세 라우트 테이블을 분리합니다. Prod VPC 는 `RT-Prod` 에, Dev VPC 는 `RT-Dev` 에, Shared VPC 는 `RT-Shared` 에 각각 Association 합니다. Propagation 은 `RT-Prod` 에 Prod·Shared(필요하면 온프레미스)만, `RT-Dev` 에 Dev·Shared(필요하면 온프레미스)만, `RT-Shared` 에 Prod·Dev 모두 전파하면 격리와 공통 회신이 동시에 성립합니다.

### 정답 3 — PrivateLink ENI 와 단방향

PrivateLink 는 소비자 VPC 서브넷 안에 소비자 대역의 사설 IP 를 가진 Interface Endpoint ENI 를 생성합니다. AWS 내부 전송 평면(Hyperplane)이 이 ENI 와 제공자 NLB 사이를 매핑하므로 소비자 라우팅 테이블에 제공자 VPC 의 `10.10.0.0/16` 경로를 넣을 필요가 없습니다. 그래서 CIDR 이 겹쳐도 충돌하지 않습니다.

반면 PrivateLink 는 L4 단방향 연결 시작 모델입니다. 오직 소비자에서 제공자 NLB 방향으로만 새 TCP·UDP 연결을 열 수 있습니다. 제공자 백엔드가 사내 VPC 로 먼저 웹훅 연결을 열어야 한다면 사내 쪽에도 별도 NLB 와 Endpoint Service 를 역방향으로 구축해야 합니다.

### 정답 4 — 비대칭 라우팅과 BGP 선호도

AWS 측에서는 같은 프리픽스 길이의 두 경로가 모두 BGP 로 들어오면 Direct Connect 경로를 Site-to-Site VPN 경로보다 우선합니다. 그래서 AWS → 온프레미스 패킷은 Direct Connect 로 내려갑니다. 그러나 온프레미스 → AWS 방향은 사내 라우터의 BGP 경로 선택을 따릅니다. 사내 라우터가 VPN 경로를 택하면 송신과 수신 경로가 갈리는 비대칭 라우팅이 생기고, 상태 기반 방화벽은 요청 세션 기록이 없는 응답 패킷을 드롭합니다.

이를 막으려면 온프레미스 라우터에서 Direct Connect BGP 세션 경로에 더 높은 Local Preference 를 부여해야 합니다. 대안으로 VPN 경로에 AS_PATH Prepending 을 적용해 양방향 모두 Direct Connect 를 주 경로로 일치시킵니다.

### 정답 5 — AZ ID 정렬과 Zonal DNS

소비자 인스턴스가 다른 AZ 의 Interface Endpoint ENI 로 트래픽을 보내면 VPC 내부에서 AZ 경계를 넘습니다. 이때 표준 EC2 교차 AZ 데이터 전송 요금이 붙습니다. 여러 AZ 에 ENI 를 두었더라도 Regional DNS 는 건강한 ENI 들로 라운드 로빈 응답하므로 교차 AZ 호출이 섞일 수 있습니다. 제공자 NLB 에서 Cross-Zone Load Balancing 을 켜 두면 제공자 측에서도 지역 데이터 전송 요금이 발생합니다.

타 계정 연동에서는 계정마다 논리적 AZ 이름(`ap-northeast-2a`)이 가리키는 물리 데이터센터가 다릅니다. 따라서 반드시 물리 AZ ID(예: `apne2-az1`)를 기준으로 양쪽 서브넷을 맞춰야 합니다. 대용량 트래픽 구간에서 소비자 측 교차 AZ 홉을 없애려면 각 AZ 에 ENI 를 두고 같은 AZ 만 가리키는 Zonal DNS 이름을 사용해야 합니다.



## 참고 자료

[^vpc-peering-basics]: AWS Documentation, "What is VPC peering?". <https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html>
[^vpc-peering-invalid]: AWS Documentation, "Unsupported VPC peering configurations". <https://docs.aws.amazon.com/vpc/latest/peering/invalid-peering-configurations.html>
[^tgw-how]: AWS Documentation, "How transit gateways work". <https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html>
[^tgw-rt]: AWS Documentation, "Route tables in AWS Transit Gateway". <https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html>
[^tgw-attach]: AWS Documentation, "Amazon VPC attachments in AWS Transit Gateway (Appliance mode)". <https://docs.aws.amazon.com/vpc/latest/tgw/tgw-vpc-attachments.html>
[^tgw-pricing]: AWS, "AWS Transit Gateway pricing". <https://aws.amazon.com/transit-gateway/pricing/>
[^pl-what]: AWS Documentation, "What is AWS PrivateLink?". <https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html>
[^gw-ep]: AWS Documentation, "Gateway endpoints". <https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html>
[^pl-aws]: AWS Documentation, "Access AWS services through AWS PrivateLink". <https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html>
[^pl-svc]: AWS Documentation, "Create an endpoint service". <https://docs.aws.amazon.com/vpc/latest/privatelink/create-endpoint-service.html>
[^pl-pricing]: AWS, "AWS PrivateLink pricing". <https://aws.amazon.com/privatelink/pricing/>
[^dx-vif]: AWS Documentation, "Direct Connect virtual interfaces and hosted virtual interfaces". <https://docs.aws.amazon.com/directconnect/latest/UserGuide/WorkingWithVirtualInterfaces.html>
[^dx-gw]: AWS Documentation, "Direct Connect gateways". <https://docs.aws.amazon.com/directconnect/latest/UserGuide/direct-connect-gateways.html>
[^vpn-routing]: AWS Documentation, "AWS Site-to-Site VPN routing options". <https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNRoutingTypes.html>
[^vpc-route-priority]: AWS Documentation, "How route priority works". <https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html>
[^r53-resolver]: AWS Documentation, "Resolving DNS queries between VPCs and your network". <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html>
[^r53-in]: AWS Documentation, "Forwarding inbound DNS queries to your VPCs". <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-forwarding-inbound-queries.html>
[^r53-out]: AWS Documentation, "Forwarding outbound DNS queries to your network". <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-forwarding-outbound-queries.html>

- [AWS 네트워킹과 EKS — VPC 부품으로 조립하는 클러스터](../../book/networking-and-kubernetes/06-01.AWS%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%82%B9%EA%B3%BC%20EKS%20%E2%80%94%20VPC%20%EB%B6%80%ED%92%88%EC%9C%BC%EB%A1%9C%20%EC%A1%B0%EB%A6%BD%ED%95%98%EB%8A%94%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md) — 단일 VPC 의 서브넷·IGW·NAT·보안 그룹·NACL 기본 부품 정본
- [bind9·Split DNS](../../../02_os/docs/network/02-01.bind9%C2%B7Split%20DNS.md) — 온프레미스 권한 DNS 서버와 조건부 포워딩·Split DNS 구성 원리
- [커널이 패킷을 판정하는 층 — Netfilter·Conntrack·라우팅](../../book/networking-and-kubernetes/02-02.%EC%BB%A4%EB%84%90%EC%9D%B4%20%ED%8C%A8%ED%82%B7%EC%9D%84%20%ED%8C%90%EC%A0%95%ED%95%98%EB%8A%94%20%EC%B8%B5%20%E2%80%94%20Netfilter%C2%B7Conntrack%C2%B7%EB%9D%BC%EC%9A%B0%ED%8C%85.md) — 비대칭 라우팅 시 `rp_filter` 와 상태 추적(conntrack) 드롭 원리
- [AWS 비용 최적화·태깅](./AWS%20비용%20최적화·태깅.md) — NAT·교차 AZ·Gateway Endpoint 단가와 이그레스 절감 손익 계산
- [08_cloud/docs/public-cloud MOC](./README.md) — 퍼블릭 클라우드 운영 문서 지도와 인접 주제 경계
