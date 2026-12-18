---
title: "AWS DR·Multi-Region·RDS PITR"
tags: [cloud, public-cloud, aws, dr, multi-region, rds, pitr, route53-arc, official-docs]
status: draft
source:
  - "https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html"
  - "https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/testing-disaster-recovery.html"
  - "https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html"
  - "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html"
  - "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html"
  - "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html"
  - "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html"
  - "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.Promote.html"
  - "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html"
  - "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html"
  - "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html"
  - "https://docs.aws.amazon.com/r53recovery/latest/dg/routing-control.html"
  - "https://docs.aws.amazon.com/r53recovery/latest/dg/routing-control.safety-rules.html"
  - "https://aws.amazon.com/rds/features/multi-az/"
related:
  - ./AWS%20비용%20최적화·태깅.md
  - ./AWS%20VPC·Transit%20Gateway·PrivateLink.md
  - ../kubernetes/operations/02-02.클러스터 업그레이드·ETCD 백업·복구.md
  - ../../../05_data/docs/mariadb-operator/Backup·Restore.md
  - ../../../06_observability/book/dgos_opensearch/13-01.모니터링·백업·복구 — 지표·admission control·DR.md
  - ../../../07_devops/docs/governance/README.md
  - ../../book/production-kubernetes/02-01.Deployment Models — 배포 모델과 고가용성 인프라 구축.md
updated: "2026-12-19"
---

# AWS DR·Multi-Region

---

> Multi-AZ 고가용성은 단일 가용 영역 장애를 막지만 리전 광역 장애와 논리적 데이터 손상은 막지 못합니다. RTO·RPO 목표에 맞춰 AWS 4대 DR 전략, RDS 복제·PITR 복원, Route 53 ARC 전환과 정기 복구 훈련 기준을 정리합니다.

## 학습 목표

> 이 문서를 읽고 나면 장애 반경에 따라 고가용성과 재해 복구 전략을 나누고 RDS 복구와 리전 전환을 설계할 수 있습니다.

1. 고가용성(HA)과 재해 복구(DR)의 장애 반경 차이를 설명하고 RTO·RPO와 비용 관계를 분석할 수 있습니다.
2. AWS 4대 DR 전략의 평시 구성, 승격 절차, RTO·RPO 범위와 Active-Active 충돌 난이도를 비교할 수 있습니다.
3. RDS Multi-AZ 배포 모드, Cross-Region Read Replica, PITR 복원 절차를 장애 유형별로 고를 수 있습니다.
4. Split-brain 방지, DNS TTL 한계, 페일백 재동기화 순서와 정기 복구 훈련(GameDay) 검증 항목을 설계할 수 있습니다.



## 1. HA·DR 경계와 RTO·RPO

> Multi-AZ 이중화만으로는 리전 광역 장애나 실수 `DROP TABLE` 사고를 복구할 수 없습니다. 고가용성과 재해 복구의 장애 반경을 분리하고 RTO·RPO 목표에 맞춰 비용과 복구 체계를 잡아야 합니다.

데이터베이스에 Multi-AZ를 켜 두면 어떤 장애에서도 안전하다고 오해하기 쉽습니다. 그러나 테이블을 실수로 삭제하거나 리전 전체 네트워크가 끊기면 스탠바이도 같은 순간 손상되거나 함께 멈춥니다.

### Multi-AZ 고가용성이 막지 못하는 장애

단일 리전 안의 여러 가용 영역(AZ)에 자원을 분산해 하드웨어 고장이나 AZ 단절을 흡수하는 설계가 **고가용성**(HA)입니다. 전력·냉각·네트워크가 분리된 AZ 하나가 내려가도 서비스는 자동으로 우회합니다.

반면 리전 마비나 대규모 설정 오류, 랜섬웨어 감염처럼 HA 범위를 넘는 사건에서 서비스와 데이터를 되살리는 체계가 **재해 복구**(DR)입니다[^aws-dr-opts]. `DROP TABLE`이나 `WHERE` 조건 없는 `DELETE`, 악성 암호화 같은 논리 손상은 동기 복제를 타고 스탠바이에도 즉시 퍼집니다[^aws-dr-opts].

AWS는 실시간 요청을 처리하는 **데이터 플레인**과 자원을 생성·변경하는 컨트롤 플레인으로 서비스를 나눕니다[^aws-dr-opts]. 리전 장애 시 컨트롤 플레인 API도 느려지거나 막힐 수 있습니다. 따라서 핵심 전환 경로는 데이터 플레인 동작에 기대도록 설계해야 합니다[^aws-dr-opts].

### RTO·RPO와 비용의 비선형 관계

DR 전략을 고르는 두 기준은 시간 축으로 정의하는 목표치입니다[^aws-dr-bcp].

- RTO(Recovery Time Objective): 재해 발생부터 서비스 정상 가동까지 허용하는 최대 중단 시간입니다.
- RPO(Recovery Point Objective): 재해 직전 마지막 복구 시점부터 허용하는 최대 데이터 손실 구간입니다.

RTO와 RPO를 0에 가깝게 줄일수록 비용은 선형이 아니라 가파르게 커집니다. RPO를 낮추려면 일간 스냅샷에서 지속 비동기 복제, 더 나아가 전역 양방향 복제로 올라가야 합니다. 그 과정에서 교차 리전 데이터 전송비가 계속 쌓입니다. 전송 구간별 과금 구조는 [AWS 비용 최적화·태깅](./AWS%20비용%20최적화·태깅.md)의 이그레스 절에서 다룹니다.

RTO를 낮추려면 보조 리전에 컴퓨트 자원을 미리 켜 두어야 합니다. Active-Active 단계에 이르면 데이터 충돌 해결과 분산 락까지 애플리케이션이 떠안아야 합니다.

### 인접 영역 백업·복구와의 경계

클라우드 인프라 밖 개별 플랫폼의 백업·복구 구현은 정본 문서가 따로 맡습니다.

- 쿠버네티스 컨트롤 플레인의 etcd 스냅샷과 다중 멤버 복구는 [클러스터 업그레이드·ETCD 백업·복구](../kubernetes/operations/02-02.클러스터%20업그레이드·ETCD%20백업·복구.md)에서 다룹니다.
- MariaDB Operator의 선언적 `Backup`·`Restore` CR과 바이너리 로그 PITR은 [Backup·Restore](../../../05_data/docs/mariadb-operator/Backup·Restore.md)에서 다룹니다.
- OpenSearch 스냅샷과 교차 클러스터 복제(CCR) 기반 검색 DR은 [모니터링·백업·복구 — 지표·admission control·DR](../../../06_observability/book/dgos_opensearch/13-01.모니터링·백업·복구%20—%20지표·admission%20control·DR.md)에서 다룹니다.
- 리전을 잇는 사설 연결과 Direct Connect·VPN 이중화는 [AWS VPC·Transit Gateway·PrivateLink](./AWS%20VPC·Transit%20Gateway·PrivateLink.md)에서 다룹니다.
- 쿠버네티스 클러스터의 AZ 분산과 장애 반경 설계는 [Deployment Models — 배포 모델과 고가용성 인프라 구축](../../book/production-kubernetes/02-01.Deployment%20Models%20—%20배포%20모델과%20고가용성%20인프라%20구축.md)에서 다룹니다.



## 2. AWS 4대 DR 전략

> AWS DR 전략은 보조 리전에 무엇을 평시 켜 두는지에 따라 Backup & Restore, Pilot Light, Warm Standby, Multi-Site Active-Active 네 단계로 나뉩니다. 복구 속도를 얻는 대가로 평시 비용과 데이터 정합성 복잡도가 커집니다.

RPO와 RTO를 근거 없이 0으로 잡으면 평시 인프라 비용과 운영 부담을 감당할 수 없습니다. 아래 격자는 AWS 4대 DR 전략을 평시 데이터, 컴퓨트, RPO, RTO, 비용·난이도 다섯 축으로 비교합니다.
![AWS 4대 DR 전략의 평시 구성과 RPO·RTO·비용 비교](./_assets/AWS%20DR·Multi-Region·RDS%20PITR.dr-models.svg)

위에서 아래로 내려갈수록 DR 리전의 평시 가동 범위가 넓어져 RPO와 RTO가 줄어듭니다. 오른쪽 아래 강조 칸은 Active-Active가 0에 가까운 복구 시간을 얻는 대신 쓰기 충돌과 분산 락 난이도를 치른다는 점을 보입니다.

### Backup & Restore

가장 저렴하고 단순한 전략입니다. 평시에는 스냅샷과 객체 백업만 보조 리전(예: Amazon S3 교차 리전 복제)으로 복사합니다[^aws-dr-opts]. 보조 리전에 앱 서버나 네트워크 자원은 띄우지 않습니다.

재해가 나면 코드형 인프라(IaC) 도구인 AWS CloudFormation이나 AWS CDK로 보조 리전 인프라를 새로 만듭니다[^aws-dr-opts]. 이어서 백업을 복원하고 AMI(Amazon Machine Image)와 앱 코드를 배포해 트래픽을 넘깁니다. 백업 주기가 RPO를 결정하고 인프라 재구축 시간이 RTO를 결정하므로 둘 다 통상 수 시간 단위입니다.

IaC와 배포 자동화가 빠지면 장애 당일 수작업 실수로 RTO를 넘기기 쉽습니다[^aws-dr-opts]. 이 전략은 리전 재해뿐 아니라 모든 DR 단계에서 논리 데이터 손상을 되돌리는 최후의 안전망으로 함께 유지해야 합니다[^aws-dr-opts].

### Pilot Light와 Warm 비교

실무에서 가장 자주 헷갈리는 두 전략이 **Pilot Light**와 **Warm Standby**입니다. 둘 다 보조 리전에 DB를 상시 가동하며 주 리전 데이터를 지속 복제합니다[^aws-dr-opts].

결정적 차이는 평시 애플리케이션 컴퓨트 가동 여부입니다[^aws-dr-opts]. Pilot Light는 핵심 데이터 계층만 켜 두고 앱 서버는 꺼 두거나 미배포 상태로 둡니다. 재해 시 트래픽을 즉시 받을 수 없어 IaC로 서버를 기동·확장하고 DB를 승격해야 합니다. 그래서 RTO는 통상 수십 분 단위입니다.

반면 Warm Standby는 보조 리전에 축소된 용량의 완전한 프로덕션 복사본을 상시 실행합니다[^aws-dr-opts]. 평시에도 요청을 처리할 수 있는 상태라 장애 시 트래픽을 먼저 넘기고 Auto Scaling으로 용량만 키웁니다. RTO가 수 분 단위로 줄어들며 보조 리전의 정기 기능·부하 검증도 수월합니다[^aws-dr-opts].

### Multi-Site Active-Active

여러 리전에 전체 프로덕션 용량을 동시 배치해 모든 리전이 실시간 트래픽을 처리하는 구조가 **Multi-Site Active-Active**입니다[^aws-dr-opts]. 전체 용량을 두되 평시 트래픽을 보내지 않는 Hot Standby(Active-Passive)와 다릅니다[^aws-dr-opts].

한 리전이 마비되면 남은 리전으로 트래픽을 우회해 RTO와 RPO를 0에 가깝게 낮춥니다. 그러나 여러 리전에서 쓰기를 동시에 받으면 데이터베이스 계층 복잡도가 급격히 올라갑니다.

- 쓰기 충돌: 두 리전에서 같은 레코드를 동시에 수정할 때 쓸 병합 규칙(Last-Write-Wins, CRDT 등)을 직접 설계해야 합니다.
- 쓰기 포워딩(Write Forwarding): 단일 리더 리전으로 쓰기를 전달하면 충돌은 피하지만 교차 리전 왕복 지연이 모든 쓰기에 붙습니다.
- 분산 락과 멱등성: 재고 차감이나 결제처럼 강한 일관성이 필요하면 리전 간 분산 락이나 사용자별 리전 고정이 필요합니다.

Active-Active라도 논리적 데이터 손상에서는 예외가 아닙니다. 양방향 복제가 잘못된 삭제나 오염까지 모든 리전에 퍼뜨립니다. 따라서 시점 복구가 가능한 백업 계층을 반드시 병행해야 합니다[^aws-dr-opts].

### 4대 전략 선택 기준 비교

네 전략의 평시 상태, 승격 절차, 선택 기준을 표로 정리하면 다음과 같습니다.

| 전략 | 평시 DR 리전 상태 | 장애 시 승격 절차 | 선택 기준 |
|---|---|---|---|
| Backup & Restore | 백업·IaC 템플릿 보관 | IaC 인프라 생성 → 데이터 복원 → 배포 | 비용 최우선, 수 시간 중단 허용 워크로드 |
| Pilot Light | 핵심 DB 지속 복제, 앱 미기동 | DB 승격 → 앱 서버 기동·확장 → 라우팅 전환 | 낮은 평시 비용과 수십 분대 복구 균형 |
| Warm Standby | DB 복제, 축소된 앱 상시 가동 | DB 승격 → 트래픽 전환 → 앱 스케일아웃 | 수 분대 RTO와 상시 검증 필요 서비스 |
| Multi-Site Active-Active | 다중 리전 100% 동시 서비스 | 장애 리전 라우팅 제외 → 잔여 리전 흡수 | 무중단 수준 SLA, 충돌 제어 투자 가능 조직 |

규제나 매출 SLA가 수 분 이하 복구를 강제하지 않으면 Warm Standby나 Pilot Light에서 시작하는 편이 안전합니다. 실측 RTO를 검증하며 단계를 올려야 과도한 Active-Active 복잡도를 피할 수 있습니다.



## 3. RDS 고가용성·PITR·복제

> Amazon RDS Multi-AZ는 물리 장애를 자동 페일오버로 흡수하고 Cross-Region Read Replica는 리전 재해에 대비합니다. Automated Backup 기반 PITR은 논리적 데이터 손상을 신규 인스턴스 복원으로 되돌립니다.

Multi-AZ를 켠 RDS에서도 실수로 테이블을 지우면 동기 복제 탓에 스탠바이 테이블까지 같은 순간 유실됩니다. Multi-AZ만으로는 논리 삭제를 막지 못하므로 물리 장애와 논리 손상의 복구 경로를 분리해 두어야 합니다.

아래 시퀀스는 상단의 Multi-AZ 물리 장애 자동 페일오버와 하단의 14:00 `DROP TABLE` PITR 복구를 나란히 보입니다.
![RDS Multi-AZ 자동 페일오버와 논리 삭제 PITR 복구 흐름](./_assets/AWS%20DR·Multi-Region·RDS%20PITR.rds-pitr-failover.svg)

평시에는 Primary가 AZ-b Standby로 동기 물리 복제를 수행하고 S3로 일간 스냅샷과 5분 로그를 아카이브합니다. 상단 분기처럼 AZ-a 물리 장애가 나면 Standby가 자동 승격하고 DNS CNAME이 바뀌어 앱이 같은 주소로 재연결합니다.

반면 하단 분기처럼 14:00에 `DROP TABLE`이 실행되면 삭제가 Standby에도 그대로 복제됩니다. 이때는 03:00 스냅샷과 13:59까지의 로그를 재적용해 원본 DB를 유지한 채 신규 RDS 인스턴스를 생성해야 합니다.

### Multi-AZ 인스턴스와 클러스터 비교

Amazon RDS는 단일 리전 고가용성 구성으로 두 가지 Multi-AZ 모드를 제공합니다[^rds-maz-inst][^rds-maz-clust].

- **Multi-AZ DB Instance**: 다른 AZ에 동기식 물리 복제 스탠바이 1대를 둡니다. 스탠바이는 읽기 트래픽을 받지 않는 페일오버 전용입니다[^rds-maz-inst]. Primary 장애 시 DNS CNAME을 스탠바이로 자동 교체하며 통상 60~120초가 걸립니다[^rds-maz-fail].
- **Multi-AZ DB Cluster**: 3개 AZ에 라이터 1대와 읽기 가능한 리더 스탠바이 2대를 둡니다. MySQL과 PostgreSQL에서 지원하며 반동기(semisynchronous) 복제로 읽기 부하를 분산합니다[^rds-maz-clust]. 장애 시 가장 최신 변경을 가진 리더로 자동 전환하며 통상 35초 이내에 끝납니다[^rds-maz-feat].

| 비교 항목 | Multi-AZ DB Instance | Multi-AZ DB Cluster |
|---|---|---|
| 구성 노드와 AZ | Primary 1 + Standby 1 (2개 AZ) | Writer 1 + Reader 2 (3개 AZ) |
| 복제 방식 | 동기식 스토리지 복제 | 반동기식 엔진 복제 |
| 스탠바이 읽기 | 불가 (페일오버 전용) | 가능 (읽기 전용 엔드포인트 제공) |
| 대표 페일오버 시간 | 통상 60~120초 | 통상 35초 이내 |
| 주요 주의점 | 대용량 트랜잭션 복구 시 지연 증가 | MySQL·PostgreSQL 지원, 테이블 PK 권장 |

Multi-AZ DB Instance 페일오버 완료 여부는 RDS DB 이벤트 로그로 확인해야 합니다. `DescribeDBInstances` 응답과 콘솔의 AZ 필드는 페일오버가 끝난 뒤에도 몇 분 늦게 갱신될 수 있기 때문입니다[^rds-maz-fail].

### 교차 리전 읽기 복제본과 승격

리전 단위 재해에 대비하려면 다른 리전에 Cross-Region Read Replica를 둡니다. Read Replica는 비동기 복제를 써서 주 리전 쓰기 지연을 늘리지 않습니다. 대신 네트워크 지연이나 부하에 따라 복제 지연(replica lag)이 생겨 `RPO > 0`이 됩니다[^rds-rr].

주 리전 장애가 확정되면 보조 리전의 Read Replica를 독립 인스턴스로 승격(promote)합니다[^rds-rr-promote]. 승격은 기존 주 리전과의 복제를 영구히 끊는 수동 또는 자동화 스크립트 작업입니다. 교차 리전 복제 지연이 통상 1초 미만이어야 하고 관리형 리전 전환이 필요하면 Amazon Aurora Global Database를 검토합니다[^aws-dr-opts].

### 자동 백업과 PITR 동작 원리

RDS Automated Backup은 백업 창에 DB 인스턴스 전체 스토리지 볼륨 스냅샷을 매일 찍습니다[^rds-backup]. 이와 별도로 RDS는 데이터베이스 트랜잭션 로그(WAL·binlog 등)를 5분마다 Amazon S3에 올립니다[^rds-pitr].

일간 스냅샷과 5분 주기 트랜잭션 로그를 합쳐 보존 기간 안의 특정 초로 되돌리는 기능이 **PITR**(Point-in-Time Recovery)입니다. 보존 기간은 0~35일 사이로 설정합니다[^rds-ret]. 0일로 내리면 자동 백업이 꺼지며 Read Replica가 연결된 인스턴스에는 0일을 설정할 수 없습니다[^rds-ret].

복원 가능한 최신 시각은 콘솔의 Automated backups 화면이나 CLI로 확인합니다. `describe-db-instances` 명령의 `LatestRestorableTime` 필드가 그 값입니다[^rds-pitr]. 로그 업로드 주기가 5분이므로 통상 현재 시각보다 약 5분 전까지 복원할 수 있습니다.

### PITR 복원과 엔드포인트 교체 절차

PITR은 기존 DB 인스턴스를 덮어쓰지 않고 새 DB 인스턴스를 생성합니다[^rds-pitr]. 원본 인스턴스가 그대로 남으므로 복원 데이터를 먼저 검증하고 원인 분석용 상태도 보존할 수 있습니다.

복원 명령을 실행할 때 아래 세 가지 운영 함정을 미리 점검해야 합니다.

1. 보안·파라미터 그룹 기본값 적용: CLI·API로 복원할 때 옵션을 빠뜨리면 기본 파라미터·옵션·보안 그룹이 붙습니다[^rds-pitr]. 원본과 같은 커스텀 그룹을 복원 옵션에 넣거나 복원 직후 바꿔야 합니다.
2. 백그라운드 지연 로딩: `gp3`나 `io2 Block Express` 볼륨은 `available` 뒤에도 S3에서 최대 4 TiB/시간 속도로 블록을 읽어 옵니다[^rds-pitr]. `StorageOperationStatus`가 `Initializing`인 동안은 최대 I/O 성능이 나오지 않습니다.
3. 엔드포인트 교체와 검증 순서: 새 인스턴스는 새 DNS 엔드포인트를 받습니다. 바로 트래픽을 보내지 말고 데이터 정합성부터 검증해야 합니다.

```bash
# 1. 복원 가능한 최신 시각 확인
aws rds describe-db-instances \
  --db-instance-identifier prod-orders-db \
  --query 'DBInstances[0].LatestRestorableTime'

# 2. 사고 직전 시각(UTC)으로 신규 RDS 인스턴스 PITR 복원
aws rds restore-db-instance-to-point-in-time \
  --source-db-instance-identifier prod-orders-db \
  --target-db-instance-identifier prod-orders-db-pitr \
  --restore-time 2026-12-19T04:59:00Z \
  --db-parameter-group-name prod-pg16-custom \
  --vpc-security-group-ids sg-0123456789abcdef0
```

검증이 끝나면 기존 인스턴스로 들어가는 쓰기를 먼저 멈춥니다. 그다음 앱 설정이나 사내 DNS CNAME을 `prod-orders-db-pitr` 주소로 교체합니다. 기존 주소를 그대로 유지해야 하면 원본 이름을 `prod-orders-db-old`로 바꾼 뒤 복원 인스턴스를 `prod-orders-db`로 개명합니다.



## 4. 페일오버·페일백과 복구 검증

> 장애 전환은 트래픽만 옮기는 작업이 아니라 원본 리전의 쓰기를 막아 Split-brain을 차단하는 제어 문제입니다. 전환만큼 중요한 것이 원복(페일백)의 역방향 재동기화와 정기 훈련을 통한 RTO·RPO 실측입니다.

주 리전 응답이 느려졌다는 알람만 보고 보조 리전 DB를 성급히 승격하면 두 리전이 동시에 쓰기를 받는 **Split-brain** 장애가 발생합니다. 두 리전이 각자 다른 데이터를 기록하면 복구 뒤 데이터를 수동으로 병합해야 합니다.

### Split-brain 방지와 ARC 전환

Split-brain을 막으려면 보조 리전을 승격하기 전에 원본 리전의 쓰기 경로를 먼저 차단(fencing)해야 합니다. 로드밸런서와 DNS 라우팅에서 원본 리전을 빼고 가능하면 원본 DB의 쓰기 권한을 회수합니다.

리전 전환을 AWS 콘솔이나 단일 리전 컨트롤 플레인 API에 맡기면 장애 시 전환 자체가 막힙니다[^aws-dr-opts]. Amazon Route 53 **ARC**(Application Recovery Controller)의 Routing Control은 이 의존을 끊습니다. 5개 AWS 리전에 분산된 데이터 플레인 클러스터 위에서 On·Off 스위치로 트래픽을 제어하기 때문입니다[^arc-rc].

- CLI·API 순환 호출: 장애 시에는 콘솔 대신 CLI나 SDK로 5개 리전 클러스터 엔드포인트를 순환 재시도해 상태를 바꿉니다[^arc-rc].
- Assertion Rule: 최소 1개 리전의 Routing Control이 `On` 상태를 유지하도록 강제해 모든 리전을 끄는 fail-open 사고를 막습니다[^arc-safety].
- Gating Rule: 상위 마스터 스위치가 `Off`면 하위 Routing Control 변경을 막아 자동 페일오버 폭주를 차단합니다[^arc-safety].

### DNS TTL과 클라이언트 캐시 한계

Route 53 헬스 체크나 RDS Multi-AZ CNAME이 새 IP로 바뀌어도 트래픽이 즉시 따라오지 않는 일이 흔합니다. DNS 레코드의 TTL(Time-To-Live)을 5~60초로 낮춰도 중간 리졸버나 앱 런타임이 옛 IP를 붙잡을 수 있습니다.

대표 사례가 JVM(Java Virtual Machine)의 DNS 캐시입니다. 일부 JVM 구성은 재시작 전까지 DNS 결과를 영구 캐시해 페일오버 뒤에도 죽은 Primary IP로만 접속합니다[^rds-maz-fail]. AWS RDS 문서는 `networkaddress.cache.ttl`을 60초 이하로 두라고 권고합니다[^rds-maz-fail].

```properties
# $JAVA_HOME/conf/security/java.security (또는 앱 초기화 시 Security.setProperty 적용)
networkaddress.cache.ttl=60
```

커넥션 풀(HikariCP 등)도 죽은 TCP 소켓을 붙잡지 않도록 최대 수명(`maxLifetime`)과 유효성 검사 타임아웃을 함께 점검해야 합니다. DNS TTL 단축만으로는 이미 열려 있던 소켓 연결을 끊지 못하기 때문입니다.

### 페일백 절차와 데이터 재동기화

주 리전이 살아났다고 트래픽을 바로 되돌리면 DR 리전에서 장애 기간에 쌓인 신규 쓰기가 모두 유실됩니다. 안전한 페일백(Failback)은 다섯 단계를 순서대로 밟습니다.

1. 원본 리전 인프라 복구: 장애 원인을 해소하고 주 리전의 네트워크·컴퓨트·DB 환경을 깨끗하게 준비합니다.
2. 역방향 복제 재동기화: 활성 상태인 DR 리전 DB에서 주 리전 DB로 역방향 복제를 걸어 장애 기간 변경분을 따라잡게 합니다.
3. 짧은 읽기 전용 창 확보: 복제 지연이 0에 수렴하면 DR 리전 쓰기를 잠시 멈추고 잔여 트랜잭션 반영을 확인합니다.
4. 원본 승격과 라우팅 전환: 주 리전 DB를 쓰기 가능한 Primary로 승격하고 Route 53 ARC로 트래픽을 되돌립니다.
5. 정방향 복제 재구성: 주 리전이 정상 서비스에 들어가면 다시 주 리전 → DR 리전 복제와 백업 파이프라인을 복원합니다.

### 정기 복구 훈련과 증적 경계

AWS DR 백서는 자주 시험한 복구 경로만 실제 장애에서 동작한다고 강조합니다[^aws-dr-test]. 백업 파일이 S3에 쌓여 있어도 리허설을 하지 않으면 장애 당일 KMS 키 권한 누락, 보조 리전 서비스 할당량 부족, 낡은 AMI 때문에 복구가 멈춥니다[^aws-dr-test].

정기 복구 훈련(**GameDay**)에서는 세 가지를 정량으로 확인합니다.

- 실제 RTO·RPO 측정: 장애 선언부터 데이터 검증과 트래픽 전환 완료까지 걸린 시간과 마지막 커밋 시점 차이를 목표치와 맞댑니다.
- 구성 드리프트 점검: AWS Config나 CloudFormation 드리프트 감지로 주·DR 리전의 보안 그룹과 서비스 할당량 차이를 평소에 잡습니다[^aws-dr-test].
- 증적 기록 보관: 훈련 일시, 실행 절차, 실측 RTO·RPO, 발견된 결함과 조치 계획을 문서로 남깁니다.

이 문서가 다루는 범위는 AWS 인프라와 RDS의 복구 기술과 훈련 실행까지입니다. 보안 인증 심사에 낼 감사 증적 선정과 정기 검토 거버넌스 기준은 [07_devops/docs/governance/](../../../07_devops/docs/governance/README.md)에서 다룹니다.



## 자가 점검

> 본문에서 다룬 장애 반경, DR 전략, RDS 복제·PITR, 페일오버·페일백 절차를 상황형 질문으로 점검합니다.

1. 운영 중인 RDS Multi-AZ DB Instance에서 배치 스크립트 오류로 오후 2시에 주문 테이블이 `DROP TABLE` 되었습니다. 이때 Multi-AZ 자동 페일오버로 복구할 수 없는 이유와 올바른 복구 절차의 주의사항 두 가지는 무엇인가요?
2. 한 서비스 팀이 Pilot Light 전략으로 보조 리전에 RDS Cross-Region Read Replica를 두고 앱 서버는 꺼 두었습니다. 경영진이 RTO를 수십 분에서 수 분 이내로 줄이라고 요구하면 어떤 전략으로 올려야 하며 평시 구성과 비용은 어떻게 달라지나요?
3. RDS Multi-AZ DB Instance에서 Primary AZ 장애가 나서 RDS 이벤트 로그상 90초 만에 페일오버가 끝났습니다. 그런데 Java 앱 서버들이 5분 넘게 연결 타임아웃 오류를 내고 있습니다. 가장 먼저 의심해야 할 원인과 설정 항목은 무엇인가요?
4. 리전 장애로 DR 리전으로 전환해 3시간 동안 주문을 처리한 뒤 원래 주 리전이 복구되었습니다. 바로 Route 53 ARC Routing Control을 주 리전으로 되돌리면 어떤 문제가 생기며 어떤 순서로 페일백해야 하나요?
5. Multi-Site Active-Active 구성을 도입하면 모든 장애에서 데이터 손실 없이(RPO=0) 즉시 복구된다고 가정했습니다. 이 가정에서 조용히 실패하거나 기대와 다르게 깨지는 두 가지 지점은 무엇인가요?



## 정답 (자답 후 펼치기)

> 위 질문 5개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — 논리 삭제와 PITR 주의사항

Multi-AZ 동기 복제는 물리적 AZ 장애만 막습니다. `DROP TABLE` 같은 정상 SQL 명령은 스탠바이에도 즉시 복제되므로 페일오버로 되살릴 수 없습니다.

대신 일간 스냅샷과 5분 주기 S3 트랜잭션 로그를 합친 PITR로 사고 직전 시각(예: 13:59)의 새 DB 인스턴스를 생성해야 합니다. 이때 커스텀 파라미터 그룹과 VPC 보안 그룹이 기본값으로 초기화되지 않았는지 확인하고, 데이터 검증 뒤 쓰기를 멈춘 다음 엔드포인트를 교체합니다.

### 정답 2 — Pilot Light와 Warm 전환

Pilot Light는 앱 서버가 꺼져 있어 장애 시 서버 기동과 확장 시간이 RTO(수십 분)를 차지합니다. RTO를 수 분 이내로 줄이려면 보조 리전에 축소된 용량의 완전한 앱 스택을 상시 가동하는 Warm Standby로 올려야 합니다. 장애 시 즉시 트래픽을 받으며 스케일아웃할 수 있지만 평시에도 보조 리전 컴퓨트 비용과 이중 배포 관리 부담이 계속 듭니다.

### 정답 3 — JVM DNS 캐시와 커넥션 풀

RDS Multi-AZ 페일오버는 기존 엔드포인트의 DNS CNAME이 가리키는 IP를 스탠바이로 바꿉니다. Java 앱이 5분 넘게 옛 Primary IP로 접속을 시도한다면 JVM DNS 캐시 TTL이 길거나 영구 캐시로 설정됐을 가능성이 높습니다. `networkaddress.cache.ttl`을 60초 이하로 낮추고 커넥션 풀이 끊어진 소켓을 재사용하지 않도록 유효성 검사와 최대 수명을 함께 점검해야 합니다.

### 정답 4 — 페일백 데이터 유실과 재동기화

주 리전이 복구되자마자 라우팅을 되돌리면 DR 리전에서 3시간 동안 처리한 신규 주문이 주 리전에 반영되지 않아 유실되거나 Split-brain이 생깁니다. 안전한 페일백은 주 리전 복구 → DR에서 주 리전으로 역방향 복제 재동기화 → 짧은 읽기 전용 창으로 쓰기 중단 및 지연 0 확인 → 주 리전 승격과 ARC 전환 → 정방향 복제 재구성 순서로 진행해야 합니다.

### 정답 5 — Active-Active의 두 가지 한계

첫째, `DROP TABLE`이나 앱 버그로 생긴 논리적 데이터 오염은 양방향 복제를 타고 모든 리전에 퍼집니다. Active-Active만으로 막을 수 없어 별도 PITR·백업이 필수입니다. 둘째, 두 리전이 같은 데이터를 동시에 수정할 때 충돌 해결 규칙이나 Write Forwarding·분산 락 설계가 빠지면 정합성이 조용히 깨지거나 교차 리전 지연으로 쓰기 성능이 무너집니다.



## 참고 자료

- [클러스터 업그레이드·ETCD 백업·복구](../kubernetes/operations/02-02.클러스터%20업그레이드·ETCD%20백업·복구.md) — 쿠버네티스 컨트롤 플레인의 etcd 스냅샷 백업과 다중 멤버 복구 정본
- [Backup·Restore](../../../05_data/docs/mariadb-operator/Backup·Restore.md) — MariaDB Operator 기반 선언적 백업과 바이너리 로그 PITR 정본
- [모니터링·백업·복구 — 지표·admission control·DR](../../../06_observability/book/dgos_opensearch/13-01.모니터링·백업·복구%20—%20지표·admission%20control·DR.md) — OpenSearch 스냅샷과 교차 클러스터 복제(CCR) 기반 검색 계층 DR
- [07_devops/docs/governance/](../../../07_devops/docs/governance/README.md) — 백업·복구 훈련 증적 관리와 보안 인증 거버넌스 경계
- [Deployment Models — 배포 모델과 고가용성 인프라 구축](../../book/production-kubernetes/02-01.Deployment%20Models%20—%20배포%20모델과%20고가용성%20인프라%20구축.md) — 가용 영역(AZ) 이중화, etcd 리전 분산 제약, 장애 반경 설계

[^aws-dr-opts]: AWS Whitepaper — Disaster Recovery of Workloads on AWS: Disaster recovery options in the cloud (2026-12-19 확인). <https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html>
[^aws-dr-bcp]: AWS Whitepaper — Disaster Recovery of Workloads on AWS: Business continuity plan (BCP) (2026-12-19 확인). <https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html>
[^aws-dr-test]: AWS Whitepaper — Disaster Recovery of Workloads on AWS: Testing disaster recovery (2026-12-19 확인). <https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/testing-disaster-recovery.html>
[^rds-maz-inst]: Amazon RDS User Guide — Multi-AZ DB instance deployments for Amazon RDS (2026-12-19 확인). <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html>
[^rds-maz-fail]: Amazon RDS User Guide — Failing over a Multi-AZ DB instance for Amazon RDS (2026-12-19 확인). <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html>
[^rds-maz-clust]: Amazon RDS User Guide — Multi-AZ DB cluster deployments for Amazon RDS (2026-12-19 확인). <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html>
[^rds-maz-feat]: Amazon RDS Features — Multi-AZ Deployments (Multi-AZ DB cluster 35초 이내 자동 페일오버, 2026-12-19 확인). <https://aws.amazon.com/rds/features/multi-az/>
[^rds-rr]: Amazon RDS User Guide — Working with DB instance read replicas (2026-12-19 확인). <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html>
[^rds-rr-promote]: Amazon RDS User Guide — Promoting a read replica to be a standalone DB instance (2026-12-19 확인). <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.Promote.html>
[^rds-backup]: Amazon RDS User Guide — Introduction to backups (2026-12-19 확인). <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html>
[^rds-ret]: Amazon RDS User Guide — Backup retention period (2026-12-19 확인). <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html>
[^rds-pitr]: Amazon RDS User Guide — Restoring a DB instance to a specified time for Amazon RDS (2026-12-19 확인). <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html>
[^arc-rc]: Amazon Application Recovery Controller (ARC) Developer Guide — Routing control in ARC (2026-12-19 확인). <https://docs.aws.amazon.com/r53recovery/latest/dg/routing-control.html>
[^arc-safety]: Amazon Application Recovery Controller (ARC) Developer Guide — Creating safety rules for routing control (2026-12-19 확인). <https://docs.aws.amazon.com/r53recovery/latest/dg/routing-control.safety-rules.html>
