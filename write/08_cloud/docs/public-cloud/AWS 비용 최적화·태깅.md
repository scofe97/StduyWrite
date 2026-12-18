---
title: AWS 비용 최적화·태깅
tags: [aws, finops, cost-optimization, tagging, savings-plans, spot, egress, nat-gateway]
status: draft
source:
  - https://www.finops.org/framework/phases/
  - https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html
  - https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html
  - https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html
  - https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/custom-tags.html
  - https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies.html
  - https://docs.aws.amazon.com/IAM/latest/UserGuide/access_tags.html
  - https://docs.aws.amazon.com/cur/latest/userguide/what-is-cur.html
  - https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html
  - https://aws.amazon.com/ec2/pricing/on-demand/
  - https://aws.amazon.com/vpc/pricing/
  - https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html
  - https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html
  - https://aws.amazon.com/ebs/pricing/
  - https://aws.amazon.com/s3/storage-classes/
  - https://aws.amazon.com/s3/pricing/
  - https://aws.amazon.com/cloudfront/pricing/
  - https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html
  - https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html
  - https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html
  - https://docs.aws.amazon.com/solutions/latest/instance-scheduler-on-aws/solution-overview.html
related:
  - README.md
  - ./AWS%20VPC·Transit%20Gateway·PrivateLink.md
  - ./K8s%20FinOps·OpenCost·Right-sizing.md
  - ./AWS%20DR·Multi-Region·RDS%20PITR.md
  - ../kubernetes/operations/01-04.클러스터%20사양%20산정.md
  - ../kubernetes/operations/03-02.자원%20모니터링%20파이프라인.md
  - ../../book/production-kubernetes/02-01.Deployment%20Models%20—%20배포%20모델과%20고가용성%20인프라%20구축.md
  - ../../../02_os/book/systems-performance/11-01.클라우드%20컴퓨팅%20—%20배경.md
updated: 2026-12-19
---

# AWS 비용 최적화·태깅

---

> 클라우드 비용은 사용량이 늘어서가 아니라 소유자 불명, 정가 과다 약정, 숨은 전송비 때문에 통제를 벗어납니다. 이 문서는 AWS 계정과 인프라 계층에서 태깅 거버넌스, 컴퓨트 구매 모델 계층화, 스토리지·네트워크 절감, 운영 자동화를 FinOps 3단계로 묶어 다룹니다.

## 학습 목표

> 이 문서를 읽고 나면 AWS 청구 구조를 소유자 단위로 분리하고, 요금제와 네트워크 경로의 낭비를 수치로 판단할 수 있습니다. 쿠버네티스 클러스터 내부 파드 배분과 OpenCost 운영은 별도 편으로 분리하고, 여기서는 AWS 계정·인프라 계층에 집중합니다.

1. 종량제(OpEx) 클라우드에서 비용이 급증하는 네 가지 원인을 짚고 FinOps 3단계 순환 구조를 설명할 수 있습니다.
2. Tag Policies 와 SCP, Cost Allocation Tags 를 조합해 미태깅 리소스 차단과 단위 경제학 추적 체계를 설계할 수 있습니다.
3. Savings Plans, RI, On-Demand, Spot Instance 의 할인율과 중단 위험을 비교해 워크로드별 구매 계층을 고를 수 있습니다.
4. Cross-AZ, NAT Gateway, 이그레스, EBS·S3 의 숨은 과금 경로를 찾아 VPC Endpoint 와 수명 주기 규칙으로 절감할 수 있습니다.



## 1. 비용 폭증과 FinOps 3단계

> 설비 투자(CapEx)와 달리 클라우드 종량제(OpEx)에서는 API 호출 한 번이 곧바로 지출로 이어집니다. 비용 통제는 일회성 삭감이 아니라 가시화(Inform), 최적화(Optimize), 운영(Operate)의 반복 루프로 접근해야 합니다.

통제 장치가 없는 AWS 계정에서는 월말 청구서가 예상을 크게 넘는 비용 폭증 문제가 잦습니다. 온프레미스에서는 서버 구매 시점에 예산 승인이 걸려 물리 한도가 지출 상한이 됩니다. 클라우드에서는 이 물리적 제동 장치가 사라집니다.

### CapEx와 다른 OpEx 비용 폭증 원인

자본 지출인 **CapEx**(Capital Expenditure)는 초기 설비 구매 시점에 비용이 확정됩니다. 반면 운영 지출인 **OpEx**(Operating Expenditure) 기반 클라우드는 사용한 시간, 용량, 전송량만큼 매초 과금됩니다.

AWS Well-Architected 비용 최적화 원칙이 짚는 주요 낭비 지점은 네 가지입니다.[^wa-cost]

- 소유자 불명 리소스: 태그나 계정 분리가 없으면 청구서 합계만 보입니다. 어느 팀과 서비스가 지출을 만들었는지 가릴 수 없습니다.
- 과잉 프로비저닝: 장애를 피하려고 평상시 사용률이 낮은 대형 인스턴스를 띄워 두면 유휴 자원에 정가를 냅니다.
- 방치 자원: 테스트 뒤 남은 EC2 나 인스턴스 종료 후 남은 미연결 EBS(Elastic Block Store) 볼륨이 매달 과금됩니다. 오래된 스냅샷도 함께 쌓입니다.
- 숨은 전송비: 컴퓨트 단가만 보고 설계했다가 가용 영역 간 전송비가 커집니다. NAT(Network Address Translation) Gateway 처리비가 서버 비용을 넘기기도 합니다.

### FinOps 3단계 순환 구조

클라우드 재무 운영 체계인 **FinOps**(Cloud Financial Operations)는 엔지니어링·재무·비즈니스가 지출을 함께 결정합니다. FinOps Foundation 프레임워크는 이 활동을 세 단계의 연속 순환으로 정의합니다.[^finops]

| 단계 | 핵심 질문 | 주요 AWS 실행 수단 |
|---|---|---|
| Inform (가시화) | 누가 어디에 얼마를 쓰며 사업 성과 대비 단가는 얼마인가 | Cost Allocation Tags, CUR, Cost Explorer, 단위 경제학 |
| Optimize (최적화) | 사용량 낭비와 요금 단가를 어디서 낮출 수 있는가 | Savings Plans, RI, Spot, `gp3` 전환, VPC Endpoint |
| Operate (운영) | 개선 규칙을 일상 배포와 경보로 어떻게 유지하는가 | Budgets, Anomaly Detection, 스케줄러, Compute Optimizer |

세 단계는 한 번 끝내고 마치는 일회성 프로젝트가 아닙니다. 새 서비스가 올라오면 먼저 Inform 으로 소유자를 붙입니다. 사용 패턴이 굳으면 Optimize 로 약정과 경로를 손보고, 이어서 Operate 로 이탈을 감시하는 순환을 반복합니다.[^finops]

### 계정·인프라 계층과 K8s 비용 경계

AWS 청구서는 EC2 노드, EBS 볼륨, 로드밸런서 같은 인프라 리소스 단위로 요금을 집계합니다. 여러 팀의 서비스가 하나의 EKS(Elastic Kubernetes Service) 노드를 공유하면 AWS 태그만으로는 파드별 몫을 가르기 어렵습니다.

따라서 비용 관리는 두 층으로 나눠 다룹니다. 이 문서는 AWS 계정과 태깅, 구매 모델, VPC(Virtual Private Cloud)·스토리지 과금 같은 인프라 계층에 집중합니다. 클러스터 내부의 네임스페이스·파드 단위 비용 배분과 OpenCost, 파드 적정화(Right-sizing)는 별도 편인 [K8s FinOps·OpenCost·Right-sizing](./K8s%20FinOps·OpenCost·Right-sizing.md)에서 다룹니다.



## 2. 태깅 거버넌스와 비용 가시화

> 비용 절감의 첫 단계는 태그 스키마를 고정하고 미태깅 리소스 생성을 조직 정책으로 막는 것입니다. 태그가 Billing 콘솔에서 활성화되고 CUR(Cost and Usage Report)에 반영되어야 서비스별 단위 비용을 계산할 수 있습니다.

비용이 급증한 계정을 열어 보면 지출의 상당수가 `Untagged` 항목에 몰려 있는 경우가 많습니다. 소유자가 보이지 않으면 아무도 방치 리소스를 지우거나 사양을 줄이지 못합니다.

### 필수 태그 스키마 설계

비용 할당 태그는 팀 간 쇼백(Showback, 사용량 가시화)과 차지백(Chargeback, 부서별 정산)의 기준 키입니다. 키가 너무 많으면 개발자가 입력을 건너뜁니다. 필수 키는 네 개 안팎으로 좁혀 전사 표준으로 고정합니다.

| 태그 키 | 역할 | 허용 값 예시 |
|---|---|---|
| `env` | 운영과 비운영 환경 분리(자동 정지·약정 대상 구분) | `prod`, `stage`, `dev`, `sandbox` |
| `service` | 서비스·애플리케이션별 원가 집계 | `checkout-api`, `search-indexer` |
| `owner` | 방치 자원 정리와 경보 수신 담당 팀 식별 | `platform-team`, `billing-squad` |
| `cost-center` | 재무 회계 코드와 예산 단위 매핑 | `cc-1040`, `cc-2085` |

대소문자 표기가 `Env` 와 `env` 로 갈리면 Cost Explorer 에서 서로 다른 키로 쪼개집니다. 모든 키와 값은 소문자 케밥 케이스(kebab-case)처럼 단일 규칙으로 통일합니다.

### Tag Policies와 SCP 강제 경계

AWS Organizations 는 태그 규칙 표준화를 위해 **Tag Policies** 를 제공합니다.[^tag-policy] Tag Policies 는 태그 키의 대소문자와 허용 값 목록을 정의합니다. 리소스 유형별로 강제(enforce)를 켜 두면 규격에 어긋난 태그 부착 요청을 막습니다.[^tag-policy]

그러나 Tag Policies 만으로는 태그가 아예 없는 리소스 생성을 막지 못합니다. 공식 문서도 태그가 없는 리소스는 Tag Policies 준수 평가 대상이 아니라고 설명합니다.[^tag-policy] 사용자가 태그 키 자체를 생략하고 EC2 나 S3 버킷을 만들면 평가에서 빠져 그대로 통과합니다.

미태깅 리소스를 생성 시점에 차단하려면 **SCP**(Service Control Policy, 서비스 제어 정책)에서 `aws:RequestTag` 조건 키로 요청의 태그를 검사해야 합니다.[^iam-tags] 아래 예시는 EC2 생성 시 `env` 와 `owner` 태그가 비어 있으면 API 호출을 거부하는 SCP 구문입니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyRunInstancesWithoutRequiredTags",
      "Effect": "Deny",
      "Action": "ec2:RunInstances",
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": {
        "Null": {
          "aws:RequestTag/env": "true",
          "aws:RequestTag/owner": "true"
        }
      }
    }
  ]
}
```

`Condition` 블록에 조건 키를 여러 개 적으면 AND 로 평가됩니다. 위 예시는 두 태그가 모두 빠졌을 때만 호출을 거부합니다. 둘 중 하나라도 빠지면 막아야 하므로 실무에서는 태그 키마다 별도 `Deny` Statement 로 분리합니다.

### 비용 할당 태그 활성화와 소급 한계

리소스에 태그를 붙였다고 해서 청구서와 Cost Explorer 에 곧바로 나타나지는 않습니다. 관리 계정(Management Account)의 AWS Billing 콘솔에서 해당 키를 사용자 정의 비용 할당 태그로 활성화해야 합니다.[^cost-tags]

태그 키는 리소스에 적용된 뒤 최대 24시간 안에 콘솔 목록에 나타납니다. 활성화 뒤에도 보고서에 반영되기까지 최대 24시간이 걸립니다.[^custom-tags] 기본 동작은 활성화 시점 이후 사용량부터 비용 할당을 기록합니다.[^cost-tags]

과거 기간은 Billing 콘솔의 Backfill(소급 적용) 기능으로 최대 12개월 전까지 되돌려 반영할 수 있습니다. Backfill 요청은 24시간마다 한 번만 허용됩니다.[^custom-tags]

다만 Backfill 은 당시 이미 리소스에 붙어 있던 태그의 활성 상태만 되살립니다. 생성 시점에 태그가 없던 리소스의 과거 비용은 소급해 채울 수 없습니다. 따라서 계정 초기 단계에서 SCP 태깅 강제를 끝내 두어야 합니다.[^custom-tags]

### CUR·Cost Explorer와 단위 경제학

비용 가시화 도구는 분석 깊이에 따라 두 층으로 나눠 씁니다.

- AWS Cost Explorer: 웹 콘솔과 API 로 최근 13개월 지출 추이, 서비스·태그별 필터링, 단기 예측을 빠르게 확인합니다.
- **CUR**(Cost and Usage Report, Data Exports): 시간 단위 리소스 ID, 사용 유형(`UsageType`), 태그, 약정 적용 내역을 S3 에 Parquet 나 CSV 로 내보냅니다.[^cur] Amazon Athena 나 대시보드 도구로 연결해 정밀한 사내 정산에 씁니다.[^cur]

총액만 보면 트래픽이 2배 늘어 비용이 1.5배 오른 건강한 성장도 비용 폭증으로 오해합니다. 이를 가르는 지표가 단위 경제학(Unit Economics)입니다.[^finops] 월간 비용을 활성 사용자 수나 API 100만 요청 수 같은 사업 단위로 나눠 추적해야 효율 변화를 객관적으로 봅니다.



## 3. 컴퓨트 구매 모델 계층화

> 컴퓨트 비용은 단일 요금제로 줄이지 않고 워크로드의 예측 가능성과 중단 허용도에 따라 세 층으로 나눠 최적화합니다. 상시 베이스라인은 약정 할인을 깔고, 변동 피크는 On-Demand 로, 내결함성 배치는 Spot Instance 로 배치합니다.

모든 서버를 정가 On-Demand 로만 쓰면 지출이 과도해지고, 반대로 전부 약정하면 트래픽 감소 때 손실이 생깁니다. 아래 그림은 AWS 컴퓨트 구매 모델을 바닥층 Savings Plans·RI, 중간층 On-Demand, 상단층 Spot Instance 로 쌓은 구조입니다.

![AWS 컴퓨트 구매 모델 3계층 적층](./_assets/AWS%20비용%20최적화·태깅.pricing-layers.svg)

위쪽 층으로 갈수록 유연성과 중단 위험이 함께 올라갑니다. 반면 바닥층은 1~3년 약정으로 유연성을 일부 내주는 대신 가장 큰 비중의 상시 비용을 안정적으로 깎습니다.

### Savings Plans와 RI 비교·선택

**Savings Plans** 는 인스턴스 사양이 아니라 시간당 최소 사용 금액(`$/hour`)을 1년 또는 3년 약정하는 모델입니다.[^sp] **RI**(Reserved Instances, 예약 인스턴스)는 특정 인스턴스 패밀리나 가용 영역을 지정해 약정하는 기존 모델입니다.

| 비교 항목 | Compute Savings Plans | EC2 Instance Savings Plans | Standard RI | Convertible RI |
|---|---|---|---|---|
| 최대 할인율 (On-Demand 대비) | 최대 66% | 최대 72% | 최대 72% | 최대 66% |
| 적용 대상 서비스 | EC2, Fargate, Lambda | EC2 | EC2 | EC2 |
| 리전·패밀리 변경 유연성 | 리전·패밀리·크기·OS 무관 | 단일 리전·단일 패밀리 내 크기·OS 유연 | 제한적(마켓플레이스 매각 가능) | 다른 패밀리 교환 가능 |
| 용량 예약(Capacity Reservation) | 미포함 | 미포함 | Zonal RI 지정 시 포함 | Zonal RI 지정 시 포함 |

대부분의 워크로드에서는 Compute Savings Plans 가 기본 선택지입니다.[^sp] EC2 세대를 `m6i` 에서 `m7g`(Graviton)로 바꾸거나 Fargate·Lambda 로 옮겨도 할인이 자동 이어집니다.[^sp] 별도 교환 작업이 필요 없습니다.

특정 리전과 패밀리를 1년 이상 고정해 쓰는 대형 클러스터라면 EC2 Instance Savings Plans 로 할인율을 최대 72% 까지 높입니다.[^sp] 다만 Savings Plans 는 용량 예약을 포함하지 않습니다. 특정 AZ(Availability Zone, 가용 영역) 용량 확보가 필요할 때만 Zonal RI 나 ODCR(On-Demand Capacity Reservation)을 함께 검토합니다.[^sp]

### On-Demand 버퍼와 베이스라인 비중

On-Demand 는 약정 없이 초 단위(리눅스 기준, 최소 60초)로 쓴 만큼 정가를 내는 모델입니다.[^ec2-pricing] 할인율은 0% 지만 트래픽이 빠지면 즉시 인스턴스를 꺼 비용을 멈춥니다.

실무에서 약정 커버리지를 100% 까지 채우지 않고 상시 최저선 안쪽으로 맞추는 이유가 여기 있습니다. 보통 60~70% 를 출발점으로 삼지만 이는 AWS 공식 기준이 아니라 미사용 약정 손실을 줄이려는 경험칙입니다. 실제 비율은 Cost Explorer 의 Savings Plans 사용률·커버리지 리포트로 보며 조정합니다. 약정 금액은 실제 사용량이 줄어도 매시간 청구됩니다. 100% 에 가깝게 약정하면 사양 축소나 비운영 정지로 아낀 몫이 미사용 약정 손실로 상쇄됩니다.

따라서 신규 서비스 출시 초기와 예측이 어려운 이벤트 피크는 On-Demand 중간층에 둡니다. 사용량 곡선이 최소 1~3개월 안정된 뒤에야 바닥층 약정으로 편입합니다.

### Spot Instance와 2분 중단 대응

**Spot Instance** 는 AWS 유휴 EC2 용량을 On-Demand 대비 최대 90% 할인된 가격으로 빌려 쓰는 모델입니다.[^spot] AWS 가 용량을 회수해야 할 때는 2분 전 중단 알림(Interruption Notice)을 보냅니다. 알림 뒤 인스턴스는 종료, 중지, 또는 최대 절전 모드로 전환됩니다.[^spot]

중단 알림은 인스턴스 메타데이터 서비스(IMDS)와 Amazon EventBridge 이벤트로 전달됩니다.[^spot] 따라서 Spot 은 체크포인트가 가능한 배치 작업, CI 빌드 워커, 무상태 웹·API 파드에 적합합니다. 2분 안에 연결을 비우고 다른 노드로 넘길 수 있어야 합니다.[^spot]

중단 빈도를 낮추려면 Auto Scaling Group 이나 EC2 Fleet 에서 두 가지 원칙을 지킵니다.[^spot]

- 인스턴스 패밀리 다각화: `m6i.xlarge` 하나에 몰지 않습니다. `m6i`, `m6a`, `m7i`, `c6i` 등 같은 vCPU·메모리 비율의 여러 패밀리를 후보 풀에 넣습니다.
- 할당 전략 선택: AWS 기본 권장인 `price-capacity-optimized` 는 회수 위험이 낮은 풀 중 가격이 싼 곳을 고릅니다.[^spot] 재시작 비용이 큰 작업은 여유 용량이 가장 큰 풀을 고르는 `capacity-optimized` 를 씁니다.[^spot]



## 4. 스토리지·네트워크 숨은 비용

> 컴퓨트 할인을 다 마친 계정에서도 Cross-AZ 전송비, NAT Gateway 처리비, 이그레스, 옛 EBS 볼륨 때문에 지출이 조용히 새 나갑니다. 데이터 이동 경로를 AWS 내부 백본과 동일 AZ 로 정리하고 스토리지 세대와 수명 주기를 맞춰야 합니다.

프라이빗 서브넷에서 전송 경로를 따로 잡지 않으면 Cross-AZ 와 NAT Gateway 과금이 조용히 쌓이는 문제가 생깁니다. 아래 그림은 AWS `us-east-1` 대표 요금 기준으로 비효율 경로와 절감 경로의 과금 차이를 대조합니다.

![AWS us-east-1 기준 네트워크 전송 경로별 과금 대조](./_assets/AWS%20비용%20최적화·태깅.egress-paths.svg)

상단 경로는 프라이빗 서브넷의 앱이 다른 AZ 의 NAT Gateway 를 거칠 때마다 Cross-AZ 와 NAT 처리비가 이중으로 쌓입니다. 반면 가운데 경로는 Gateway VPC Endpoint 로 S3 트래픽을 `$0` 백본에 직결합니다. 하단 경로는 외부 응답을 CloudFront 엣지 캐시로 오프로드합니다.

### 이그레스·NAT·Cross-AZ 과금 구조

네트워크 단가는 리전별로 조금씩 다르지만 과금 구조는 `us-east-1`(미국 동부 버지니아) 요금표로 분명히 드러납니다.[^ec2-pricing][^vpc-pricing]

| 전송 구간 | `us-east-1` 대표 단가 | 주요 과금 특징 |
|---|---|---|
| 동일 AZ 내부(Private IP) | `$0` | 같은 VPC 와 같은 AZ 안의 인스턴스 간 통신은 무료 |
| Cross-AZ 전송(Inter-AZ) | `$0.01/GB` × 양방향(`$0.02/GB`) | 송신 AZ 와 수신 AZ 양쪽에 각각 계량(`DataTransfer-Regional-Bytes`) |
| NAT Gateway | 시간당 `$0.045` + 처리 `$0.045/GB` | 통과하는 모든 트래픽(동일 리전 S3 포함)에 GB 처리비 부과 |
| 인터넷 이그레스(Data Transfer Out) | 첫 10 TB/월 `$0.09/GB` | AWS 외부 인터넷으로 나가는 응답량 기준(인바운드 수신은 `$0`) |

이 표에는 리전 간(Inter-Region) 전송이 없습니다. Cross-Region 복제와 백업 복사는 리전 쌍마다 단가가 달라 가격 페이지에서 직접 확인해야 합니다. 이 비용이 DR 전략의 평시 비용을 좌우하는 이유는 [AWS DR·Multi-Region·RDS PITR](./AWS%20DR·Multi-Region·RDS%20PITR.md)에서 다룹니다.

실무에서 가장 잦은 함정은 동일 리전 S3 접근입니다. EC2 에서 같은 리전 S3 로 가는 기본 전송료는 `$0` 입니다. 그러나 Gateway Endpoint 없이 NAT Gateway 를 타면 GB 당 `$0.045` 처리비가 그대로 청구됩니다.[^vpc-pricing] NAT Gateway 가 다른 AZ 에 하나만 있으면 여기에 Cross-AZ `$0.01/GB` 양방향 요금까지 얹힙니다.

### Gateway Endpoint와 전송비 절감

숨은 네트워크 비용은 세 가지 경로 설계로 줄입니다.

1. **Gateway VPC Endpoint** 연결: Amazon S3 와 DynamoDB 는 Gateway 타입 엔드포인트를 지원합니다.[^gw-ep] Gateway 와 Interface 엔드포인트의 구조 차이는 [AWS VPC·Transit Gateway·PrivateLink](./AWS%20VPC·Transit%20Gateway·PrivateLink.md)의 3절에서 다룹니다. VPC 라우트 테이블에 타깃만 추가하면 트래픽이 AWS 내부 백본으로 직결됩니다. 시간당 요금과 GB 처리비가 모두 `$0` 입니다.[^gw-ep] 반면 ECR 이나 Secrets Manager 용 Interface VPC Endpoint(AWS PrivateLink)는 시간당·GB 당 요금이 따로 붙습니다. 전송량에 따라 NAT 비용과 손익을 따져 선택합니다.[^vpc-pricing]
2. 동일 AZ 토폴로지 인지 라우팅: 멀티 AZ 클러스터에서 앱 파드가 다른 AZ 의 백엔드를 무작위 호출하면 매 GB 마다 `$0.02` 가 누적됩니다. NAT Gateway 는 트래픽이 큰 AZ 마다 두어 지역 라우팅을 맞춥니다. 서비스 간 통신은 토폴로지 인지 라우팅(Topology Aware Routing)으로 같은 AZ 엔드포인트를 우선 호출합니다.
3. CloudFront 캐시 오프로드: 정적 파일이나 캐시 가능한 API 응답을 S3 나 ALB(Application Load Balancer)에서 직접 내보내면 `$0.09/GB` 가 듭니다.[^ec2-pricing] 앞단에 Amazon CloudFront 를 두면 AWS 오리진에서 CloudFront 로의 전송은 `$0` 입니다. 매월 1 TB 의 상시 무료 전송량과 북미·유럽 기준 `$0.085/GB` 시작 단가가 적용됩니다.[^cf-pricing] 캐시 히트율이 높을수록 오리진 부하와 전송비를 함께 낮춥니다.

### EBS gp3 전환과 방치 볼륨 정리

블록 스토리지에서는 세대 전환과 고아 볼륨 정리가 가장 확실한 절감 지점입니다. 범용 SSD 인 `gp2` 와 `gp3` 의 단가, IOPS(초당 입출력 횟수), 처리량 차이는 `us-east-1` 기준 아래와 같습니다.[^ebs-types][^ebs-pricing]

| 비교 기준 | `gp2` (구세대) | `gp3` (현행 기본) |
|---|---|---|
| 스토리지 단가 (`us-east-1`) | `$0.10/GB-월` | `$0.08/GB-월` (20% 절감) |
| 기본 제공 IOPS | 용량 GB 당 3 IOPS (최소 100, 최대 16,000) | 용량과 무관하게 3,000 IOPS 기본 포함 |
| 기본 제공 처리량 | 볼륨 크기에 종속(128~250 MB/s) | 용량과 무관하게 125 MB/s 기본 포함 |
| 추가 성능 과금 | IOPS 를 높이려면 디스크 용량까지 증설 필요 | 3,000 IOPS 초과 `$0.005/IOPS-월`, 125 MB/s 초과 `$0.040/MB/s-월` |

`gp2` 에서 3,000 IOPS 를 확보하려면 1 TB 볼륨을 만들어야 했습니다. 반면 `gp3` 는 100 GB 볼륨에도 3,000 IOPS 와 125 MB/s 를 기본 제공합니다.[^ebs-types] 기존 `gp2` 볼륨은 EC2 를 내리지 않고 온라인(`ModifyVolume`)으로 `gp3` 로 전환할 수 있습니다.

볼륨 타입과 함께 방치 자원도 정기적으로 정리합니다. EC2 종료 시 `DeleteOnTermination` 이 꺼져 있으면 `available` 상태의 미연결 EBS 볼륨이 계속 과금됩니다. 백업 정책 없이 쌓인 오래된 EBS 스냅샷도 증분 블록이 누적되므로 보관 기간을 정해 자동 삭제합니다.

### S3 스토리지 클래스와 수명 주기

Amazon S3 비용은 모든 객체를 기본 `S3 Standard` 에 무한정 쌓아 둘 때 커집니다. 접근 빈도에 따라 S3 Lifecycle(수명 주기) 규칙을 겁니다. 예를 들어 30일 뒤 `Standard-IA`, 90일 뒤 `Glacier Instant Retrieval` 이나 `Glacier Deep Archive` 로 자동 이관하고 만료 로그는 삭제합니다.[^s3-class]

실무에서 자주 빠뜨리는 설정은 미완료 멀티파트 업로드(Incomplete Multipart Upload) 만료 규칙입니다. 대용량 업로드가 중간에 끊기면 조각 객체가 콘솔 목록에 잘 보이지 않은 채 요금을 계속 먹습니다. 버킷 생성 시 7일 뒤 자동 중단 규칙을 기본으로 넣습니다.

접근 패턴을 예측하기 어려운 버킷에는 **S3 Intelligent-Tiering** 을 고려합니다.[^s3-class] 객체당 소액의 모니터링·자동화 수수료를 내면 30일 미접근 시 저비용 계층으로 자동 이동합니다.[^s3-pricing]

단, 자동 계층화 최소 객체 크기는 128 KB 입니다.[^s3-pricing] 128 KB 미만 객체는 모니터링 수수료가 붙지 않지만 자동 이관 대상에서도 빠져 항상 Frequent Access 요율로 과금됩니다. 소형 로그 파일이 대량인 버킷에는 Lifecycle 만료나 파일 병합(compaction)이 맞습니다.[^s3-pricing]



## 5. 비용 이상 탐지와 운영 자동화

> 한 번 줄여 둔 비용은 새 배포와 실험이 쌓이면서 몇 달 안에 다시 불어납니다. 경보(Budgets·Anomaly Detection), 비운영 자동 정지, 월간 크기 조정 루틴을 고정하고 가용성·성능 경계선을 함께 관리해야 합니다.

비용 점검을 분기별 수동 청소로만 운영하면 이상 지출을 월말 청구서가 나온 뒤에야 발견해 큰 누수가 생깁니다. Operate 단계의 목표는 이탈을 하루 안에 감지하고 반복 낭비를 자동으로 닫는 것입니다.

### AWS Budgets와 이상 탐지 경보

비용 경보는 정적 한도 감시와 동적 패턴 감시를 짝지어 운영합니다.

- **AWS Budgets**: 월간·분기별 예산 한도를 정합니다. 실제 지출과 예측 지출이 80%·100% 에 닿을 때 이메일이나 SNS(Simple Notification Service)로 알림을 보냅니다.[^budgets] Savings Plans·RI 사용률 하락 경보도 지원합니다. 한도 초과 시 Budget Actions 로 비운영 인스턴스를 정지할 수도 있습니다.[^budgets]
- **AWS Cost Anomaly Detection**: 머신러닝 모델로 과거 지출 패턴을 학습해 서비스·계정·태그 단위의 비정상 급증을 자동으로 탐지합니다.[^anomaly] 오설정된 NAT 루프나 급증한 로그 수집 같은 돌발 항목을 근본 원인(계정·서비스·리전·사용 유형)과 함께 알려 줍니다.[^anomaly]

### 비운영 자동 정지와 월간 크기 조정

개발(Dev)과 스테이징(Stage) 환경은 보통 평일 업무 시간인 주당 50시간 안팎만 씁니다. 일주일 전체인 168시간 동안 켜 두면 70% 가까운 시간 동안 유휴 비용을 내는 셈입니다.

AWS 공식 솔루션인 Instance Scheduler on AWS 를 쓰면 `env=dev` 같은 태그 기준으로 야간과 주말에 EC2·RDS 를 자동 중지합니다. 출근 전에는 다시 자동 기동합니다.[^scheduler] 같은 로직을 EventBridge Scheduler 와 Lambda 로 직접 구성할 수도 있습니다.

운영(Prod) 환경의 과잉 사양은 **AWS Compute Optimizer** 로 매달 점검합니다.[^optimizer] 이 서비스는 최근 14일 안에 최소 30시간 이상 쌓인 CloudWatch 지표를 분석합니다. EC2, Auto Scaling Group, EBS, Lambda, ECS Fargate 의 과잉·과소 프로비저닝 여부와 추천 사양을 제시합니다.[^optimizer]

한 가지 기본 제약을 반드시 확인해야 합니다. 기본 EC2 CloudWatch 지표에는 CPU·네트워크·디스크 I/O 가 있지만 OS 메모리 사용률은 빠져 있습니다. Compute Optimizer 는 CloudWatch Agent 가 설치된 인스턴스의 메모리만 분석합니다.[^optimizer] 에이전트가 없으면 추천에 메모리 여유가 반영되지 않으므로, 메모리가 빡빡한 인스턴스도 CPU 기준으로 축소하라는 추천을 받을 수 있습니다.[^optimizer]

### 비용 절감과 가용성·성능 경계

비용을 줄이는 조치는 거의 늘 가용성이나 지연 시간과 트레이드오프를 만듭니다. 아래 경계를 넘지 않도록 운영 기준을 문서화해 둡니다.

| 절감 조치 | 과도 적용 시 장애 위험 | 안전한 적용 경계 |
|---|---|---|
| Spot Instance 확대 | 용량 회수 시 동시 종료로 서비스 중단 | 무상태·다중 패밀리·`price-capacity-optimized`·On-Demand 최소 보장 병행 |
| 공격적 Right-sizing | 피크 트래픽 때 OOM(Out of Memory)·CPU 스로틀링 | 평균이 아니라 P99(99백분위) 피크와 메모리 지표 확인 후 단계 축소 |
| Cross-AZ·NAT 축소 | 단일 AZ 장애 시 외부 통신 두절(단일 장애점) | 프로덕션은 AZ 별 NAT 유지, 비운영만 단일 NAT 허용 |
| 공격적 3년 약정 | 아키텍처 전환·트래픽 감소 시 매몰 비용 고정 | 상시 최저선 안쪽(경험칙 60~70% 이하)만 1년 Compute SP 우선 약정 |

클라우드 사양 조정은 파드 수준 용량 계획과 맞물립니다. 쿠버네티스 워커 노드의 `Allocatable` 계산과 `requests`·실사용률 괴리 점검은 [클러스터 사양 산정](../kubernetes/operations/01-04.클러스터%20사양%20산정.md)에서 자세히 다룹니다.



## 자가 점검

> 아래 질문 5개에 먼저 스스로 답한 뒤 파일 끝 정답 절을 확인하세요.

1. 새 AWS 계정에 Organizations Tag Policy 로 `env` 태그 허용 값을 `prod`, `dev` 로 제한했습니다. 어제 태그 없이 생성된 EC2 20대에 오늘 `env=dev` 를 붙이고 Cost Allocation Tag 활성화 뒤 Backfill 을 요청했습니다. 왜 어제 미태깅 생성이 막히지 않았으며 어제 비용은 Backfill 로 분류되나요?
2. 상시 컴퓨트 워크로드의 절반 이상을 6개월 내 EC2 에서 Fargate 로 옮기고 남은 EC2 도 세대 교체할 예정입니다. 최대 할인율이 6%p 높은 EC2 Instance Savings Plans 대신 Compute Savings Plans 를 골라야 하는 이유와, Zonal Standard RI 가 필요한 조건은 무엇인가요?
3. `us-east-1` 의 Private Subnet(AZ-a)에서 도는 배치 작업이 같은 리전의 S3 버킷과 매달 50 TB 를 주고받습니다. 같은 리전 S3 전송료가 `$0` 인데도 청구서에 NAT Gateway 처리비와 Cross-AZ 전송비가 크게 나왔습니다. 원인과 이를 `$0` 으로 만드는 구성 변경은 무엇인가요?
4. 평균 크기 40 KB 인 JSON 로그 수억 개를 S3 Intelligent-Tiering 으로 바꿨지만 스토리지 비용이 줄지 않았습니다. 또 Compute Optimizer 추천대로 EC2 를 축소했더니 메모리 부족 장애가 났습니다. 두 기능에서 조용히 놓친 제약 조건은 각각 무엇인가요?
5. 비용을 줄이려고 결제 API 서버 전체를 단일 타입(`m6i.large`) Spot Instance 로 옮기고 `lowest-price` 전략을 적용했습니다. 이 설계가 장애로 이어지는 두 가지 구조적 원인과 Spot 을 안전하게 쓰는 조건은 무엇인가요?



## 정답 (자답 후 펼치기)

> 위 자가 점검 질문 5개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — Tag Policy 한계와 소급 불가

Tag Policy 는 태그가 달린 리소스의 키 표기와 값 규격만 검증합니다. 태그 자체를 생략한 리소스 생성은 막지 못하기 때문에 어제 20대가 그대로 통과했습니다. 미태깅 생성을 차단하려면 `aws:RequestTag` 의 `Null` 조건을 검사하는 SCP 를 함께 붙여야 합니다.

Cost Allocation Tag Backfill 도 과거 시점에 이미 리소스에 붙어 있던 태그의 활성 상태만 최대 12개월 소급 반영합니다. 어제 태그가 없었던 20대의 과거 비용은 `Untagged` 로 남습니다.

### 정답 2 — Compute SP 유연성과 용량 예약

Compute Savings Plans 는 최대 할인율이 66% 로 EC2 Instance Savings Plans(최대 72%)보다 6%p 낮습니다. 대신 리전·패밀리·크기 변경은 물론 EC2 에서 Fargate·Lambda 로 이전해도 할인이 자동 이어집니다. EC2 전용 플랜이나 Standard RI 를 고르면 Fargate 이전과 세대 교체 시 약정 금액이 매몰 비용으로 남기 때문입니다.

반대로 특정 가용 영역의 EC2 물리 용량을 반드시 보장받아야 하는 규제나 피크 요건이 있을 수 있습니다. 그때만 용량 예약 기능이 포함된 Zonal Standard RI 나 Compute SP + ODCR 조합을 검토합니다.

### 정답 3 — NAT 처리비와 S3 Endpoint

Private Subnet 의 라우트 테이블에 S3 용 Gateway VPC Endpoint 가 없어 트래픽이 다른 AZ 의 NAT Gateway 를 경유했기 때문입니다. 같은 리전 S3 의 기본 전송료는 `$0` 이지만 NAT Gateway 를 지나면 GB 당 `$0.045` 처리비가 붙습니다. 여기에 AZ 를 넘어가면 `$0.01/GB` 양방향 Cross-AZ 요금까지 누적됩니다.

프라이빗 서브넷의 라우트 테이블에 S3 용 Gateway VPC Endpoint 를 추가하면 트래픽이 AWS 내부 백본으로 직결됩니다. 결과적으로 시간당 요금, GB 처리비, Cross-AZ 전송비가 모두 `$0` 이 됩니다.

### 정답 4 — 128 KB 하한과 메모리 지표 누락

첫째, S3 Intelligent-Tiering 은 128 KB 미만 객체를 자동 계층화 대상에서 제외합니다. 40 KB 로그는 모니터링 수수료는 없지만 저비용 계층으로 이관되지 않고 항상 Frequent Access 단가로 과금됩니다. 소형 로그에는 수명 주기 만료 규칙이나 파일 병합이 필요합니다.

둘째, EC2 기본 CloudWatch 지표에는 OS 메모리 사용률이 포함되지 않습니다. CloudWatch Agent 로 메모리 지표를 수집하지 않으면 Compute Optimizer 추천에 메모리 여유가 반영되지 않아, CPU 기준 축소 추천을 그대로 적용했을 때 OOM 장애가 날 수 있습니다.

### 정답 5 — Spot 단일 풀과 결제 API 위험

첫째, `m6i.large` 단일 타입과 `lowest-price` 전략은 가장 싼 단일 용량 풀에 모든 인스턴스를 몰아넣습니다. 용량 회수가 일어나면 전체 노드가 동시에 2분 알림을 받고 내려갈 위험이 큽니다. 둘째, 결제 API 처럼 중단 허용도가 극도로 낮은 핵심 경로를 On-Demand 베이스라인 없이 100% Spot 에 두면 회수 시점의 용량 부족이 곧바로 매출 장애로 이어집니다.

Spot 은 무상태·배치·내결함성 워크로드에 써야 합니다. 여러 인스턴스 패밀리로 풀을 다각화하고 `price-capacity-optimized`(또는 `capacity-optimized`) 전략과 2분 중단 드레인 핸들러를 함께 적용합니다.



## 참고 자료

[^finops]: FinOps Foundation — FinOps Framework Phases (Inform, Optimize, Operate) (2026-12-19 확인). <https://www.finops.org/framework/phases/>
[^wa-cost]: AWS Well-Architected Framework — Cost Optimization Pillar (2026-12-19 확인). <https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html>
[^tag-policy]: AWS Organizations — Tag policies (2026-12-19 확인). <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies.html>
[^iam-tags]: AWS IAM — Controlling access to and for AWS resources using tags (`aws:RequestTag`, 2026-12-19 확인). <https://docs.aws.amazon.com/IAM/latest/UserGuide/access_tags.html>
[^cost-tags]: AWS Billing and Cost Management — Organizing and tracking costs using AWS cost allocation tags (2026-12-19 확인). <https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html>
[^custom-tags]: AWS Billing and Cost Management — User-defined cost allocation tags and backfilling (2026-12-19 확인). <https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/custom-tags.html>
[^cur]: AWS Cost and Usage Reports — What are AWS Cost and Usage Reports? (2026-12-19 확인). <https://docs.aws.amazon.com/cur/latest/userguide/what-is-cur.html>
[^sp]: AWS Savings Plans — What is Savings Plans? (2026-12-19 확인). <https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html>
[^ec2-pricing]: Amazon EC2 On-Demand Pricing & Data Transfer (us-east-1 기준, 2026-12-19 확인). <https://aws.amazon.com/ec2/pricing/on-demand/>
[^spot]: Amazon EC2 — Work with Spot Instances and allocation strategies (2026-12-19 확인). <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html>
[^vpc-pricing]: Amazon VPC Pricing — NAT Gateway and AWS PrivateLink (us-east-1 기준, 2026-12-19 확인). <https://aws.amazon.com/vpc/pricing/>
[^gw-ep]: Amazon VPC — Gateway endpoints for Amazon S3 and DynamoDB (2026-12-19 확인). <https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html>
[^cf-pricing]: Amazon CloudFront Pricing (2026-12-19 확인). <https://aws.amazon.com/cloudfront/pricing/>
[^ebs-types]: Amazon EBS — Amazon EBS volume types (2026-12-19 확인). <https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html>
[^ebs-pricing]: Amazon EBS Pricing (us-east-1 기준, 2026-12-19 확인). <https://aws.amazon.com/ebs/pricing/>
[^s3-class]: Amazon S3 Storage Classes (2026-12-19 확인). <https://aws.amazon.com/s3/storage-classes/>
[^s3-pricing]: Amazon S3 Pricing — S3 Intelligent-Tiering (2026-12-19 확인). <https://aws.amazon.com/s3/pricing/>
[^budgets]: AWS Cost Management — Managing your costs with AWS Budgets (2026-12-19 확인). <https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html>
[^anomaly]: AWS Cost Management — Detecting unusual spend with AWS Cost Anomaly Detection (2026-12-19 확인). <https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html>
[^optimizer]: AWS Compute Optimizer — What is AWS Compute Optimizer? (2026-12-19 확인). <https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html>
[^scheduler]: AWS Solutions — Instance Scheduler on AWS (2026-12-19 확인). <https://docs.aws.amazon.com/solutions/latest/instance-scheduler-on-aws/solution-overview.html>

- [K8s FinOps·OpenCost·Right-sizing](./K8s%20FinOps·OpenCost·Right-sizing.md) — 클러스터 내부 파드·네임스페이스 비용 배분과 적정화
- [AWS VPC·Transit Gateway·PrivateLink](./AWS%20VPC·Transit%20Gateway·PrivateLink.md) — Gateway·Interface 엔드포인트와 TGW 구조
- [클러스터 사양 산정](../kubernetes/operations/01-04.클러스터%20사양%20산정.md) — 노드 Allocatable 계산과 파드 `requests`·실사용률 괴리 점검
- [배포 모델과 고가용성 인프라 구축](../../book/production-kubernetes/02-01.Deployment%20Models%20—%20배포%20모델과%20고가용성%20인프라%20구축.md) — 멀티 AZ 배치 모델과 Cross-AZ 비용·가용성 트레이드오프 배경
- [클라우드 컴퓨팅 — 배경](../../../02_os/book/systems-performance/11-01.클라우드%20컴퓨팅%20—%20배경.md) — EBS `gp2`·`gp3`·`io2` 볼륨 특성과 클라우드 가상화 성능 맥락
