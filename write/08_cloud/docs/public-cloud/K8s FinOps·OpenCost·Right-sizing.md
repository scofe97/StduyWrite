---
title: K8s FinOps·OpenCost·Right-sizing
tags: [kubernetes, finops, opencost, kubecost, right-sizing, cost-allocation, public-cloud]
status: draft
source:
  - https://opencost.io/docs/specification/
  - https://opencost.io/docs/integrations/api/
  - https://opencost.io/docs/integrations/metrics/
  - https://opencost.io/docs/configuration/aws/
  - https://opencost.io/docs/faq/
  - https://www.finops.org/wg/calculating-container-costs/
  - https://www.finops.org/wg/container-cost-allocation/
  - https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
  - https://goldilocks.docs.fairwinds.com/
related:
  - ./AWS%20비용%20최적화·태깅.md
  - ../kubernetes/operations/01-04.클러스터%20사양%20산정.md
  - ../kubernetes/operations/03-02.자원%20모니터링%20파이프라인.md
  - ../../book/kubernetes-patterns/29-01.Elastic%20Scale%20—%20부하에%20맞춰%20세%20차원으로%20자동%20확장.md
  - ../../book/kubernetes-patterns/02-01.Predictable%20Demands%20—%20자원%20요구를%20선언해%20스케줄러에%20알리기.md
  - ../../../02_os/docs/kernel/01-01.cgroup%20v2.md
updated: 2026-12-19
---

# K8s FinOps·비용 배분

---

> 클라우드 청구서는 노드와 디스크 총액만 찍기 때문에 OpenCost 같은 비용 엔진으로 파드 단위까지 분해해야 합니다. 분해한 비용은 과다 예약과 미할당 여유로 갈라 적정화하고 Showback 을 거쳐 Chargeback 과 자동 절감으로 옮깁니다.

## 학습 목표

> 이 문서를 읽고 나면 쿠버네티스 비용 가시화부터 자원 적정화, 조직 배부 단계까지 설명하고 진단할 수 있습니다. AWS 계정 단위 태깅과 약정 할인(RI·SP) 전략은 [AWS 비용 최적화·태깅](./AWS%20비용%20최적화·태깅.md)이 다루고 여기서는 클러스터 내부 배분과 절감에 집중합니다.

1. 클라우드 청구서만으로 팀·서비스별 쿠버네티스 비용이 가려지는 구조적 원인을 설명할 수 있습니다.
2. OpenCost 의 `max(request, usage)` 배분 공식과 유휴·공유 비용 배부 방식을 수치로 계산할 수 있습니다.
3. 노드의 Request Slack 과 Idle Slack 을 분리하고 VPA 권고와 CPU·메모리 `limits` 트레이드오프를 판단할 수 있습니다.
4. Showback 에서 Chargeback 으로 전환할 때 필요한 라벨 표준과 합의 항목, 자동 절감 수단의 손익을 비교할 수 있습니다.



## 1. 청구서에 가려지는 K8s 비용

> 클라우드 청구서는 워커 노드 인스턴스와 볼륨 총액만 보여 줍니다. 공유 클러스터 안에서 어느 팀과 서비스가 비용을 키웠는지 추적하려면 청구서와 클러스터 내부 상태를 잇는 계층이 필요합니다.

AWS 계정의 월간 청구서에는 Amazon EC2(Elastic Compute Cloud) 노드 요금과 EBS(Elastic Block Store) 볼륨 요금, 로드밸런서 요금만 찍힙니다. 워커 노드 20대짜리 공유 클러스터에 8개 팀이 함께 배포하면 청구서에는 EC2 20대 총액만 남습니다. 어느 팀의 트래픽이 늘어 노드가 4대 추가됐는지 청구서만으로는 가려낼 수 없습니다.[^finops-calc]

**FinOps**는 엔지니어링·재무·비즈니스 팀이 클라우드 지출을 공동으로 가시화하고 최적화하는 클라우드 재무 운영 체계입니다. 노드 사양과 Allocatable 계산의 기초는 [클러스터 사양 산정](../kubernetes/operations/01-04.클러스터%20사양%20산정.md)이 다룹니다. HPA(Horizontal Pod Autoscaler)와 VPA(Vertical Pod Autoscaler), Cluster Autoscaler 동작은 [Elastic Scale](../../book/kubernetes-patterns/29-01.Elastic%20Scale%20—%20부하에%20맞춰%20세%20차원으로%20자동%20확장.md)에서 먼저 볼 수 있습니다. 여기서는 그 위에서 비용 귀속이 끊어지는 두 가지 구조적 원인을 짚습니다.

### 공유 노드와 동적 스케줄링

쿠버네티스 스케줄러는 여러 팀의 파드를 같은 워커 노드 위에 빈자리 중심으로 배치합니다. 한 대의 `m6i.2xlarge` 노드 위에서 결제 팀 파드와 검색 팀 파드가 함께 돕니다. 배포나 오토스케일링이 일어나면 파드는 몇 분 만에 다른 노드로 옮겨 갑니다.

클라우드 공급자의 인스턴스 태그는 워커 노드 단위에만 붙습니다. 따라서 노드 위에서 수시로 바뀌는 파드 점유 비율을 청구서 태그로는 담아내지 못합니다.[^finops-calc]

### 비컴퓨트 항목과 컨트롤 플레인 비용

컴퓨트 노드만 세어도 클러스터 총비용은 맞지 않습니다. OpenCost 명세는 클러스터 총비용을 **클러스터 자산 비용**과 **클러스터 오버헤드 비용**의 합으로 정의합니다.[^opencost-spec]

자산 비용에는 노드 CPU 와 메모리뿐 아니라 영구 볼륨(PV, Persistent Volume)과 로드밸런서(LB, Load Balancer)가 들어갑니다. 가용 영역 간 전송과 인터넷 송신 트래픽 요금도 여기에 속합니다.

오버헤드 비용에는 EKS 같은 관리형 컨트롤 플레인의 시간당 고정 요금이 포함됩니다.[^opencost-spec]

| 비용 항목 | 클라우드 청구서 표기 | 청구서만으로 놓치는 정보 |
|---|---|---|
| 워커 노드 컴퓨트 | EC2 인스턴스 시간당 합계 | 노드 안 팀별 파드 점유율과 빈 공간 비중 |
| 영구 볼륨(PV) | EBS 볼륨 용량·IOPS 합계 | 어느 PVC(PersistentVolumeClaim)와 네임스페이스가 점유하는지 |
| 로드밸런서(LB) | ALB·NLB 시간당·LCU 요금 | 공유 Ingress 뒤 서비스별 트래픽 비중 |
| 네트워크 송신(egress) | 교차 AZ·인터넷 전송 GB | 통신을 유발한 출발 파드와 네임스페이스 |
| 컨트롤 플레인 | 클러스터 관리 시간당 고정비 | 테넌트별 배부 기준 |

이 다섯 항목이 노드와 계정 단위로 뭉개지면 엔지니어링 팀은 자기 서비스의 원가를 알 수 없습니다. 원가가 보이지 않으면 팀은 장애를 피하려고 파드 자원 요청을 넉넉하게 올립니다. 그 결과 클러스터 청구서가 계속 커지는 악순환이 이어집니다.



## 2. OpenCost·비용 산정 모델

> OpenCost 는 Prometheus 가 모은 파드 예약·실사용 시계열에 클라우드 단가를 곱해 컨테이너 단위 비용을 계산합니다. 배분 공식은 `max(request, usage)` 이며 남는 용량과 시스템 비용은 별도 항목으로 띄우거나 비례 배부합니다.

클라우드 청구서만으로는 파드 단위 원가를 알 수 없습니다. 가격 API·CUR(Cost and Usage Report) 단가와 Prometheus 시계열을 OpenCost 엔진에서 결합해야 합니다. 아래 도식은 AWS `m6i.2xlarge`(8 vCPU, 32 GiB, `$0.384/h`) 노드를 기준으로 그 배분 흐름을 보여 줍니다.

![OpenCost 파드·네임스페이스 비용 배분 흐름](./_assets/K8s%20FinOps·OpenCost·Right-sizing.cost-allocation.svg)

그림 왼쪽 위에서 `m6i.2xlarge` 의 시간당 가격 `$0.384/h` 가 CPU 와 RAM 단가로 나뉩니다. 동시에 왼쪽 가운데의 `kube-state-metrics`(KSM)와 `cAdvisor` 가 예약값과 실사용량을 Prometheus 로 보냅니다. 아래쪽 주황색 OpenCost 엔진이 두 입력을 `max(req, use)` 로 결합합니다. 오른쪽에서는 `payments` 와 `search`, `__idle__` 의 시간당 비용 합이 정확히 `$0.384/h` 로 떨어집니다.

### 지표와 클라우드 단가 결합

OpenCost 는 지표를 직접 수집하지 않고 Prometheus 를 시계열 저장소로 삼습니다.[^opencost-aws] kubelet 안의 `cAdvisor` 수집 구조는 [자원 모니터링 파이프라인](../kubernetes/operations/03-02.자원%20모니터링%20파이프라인.md)이 다룹니다. OpenCost 가 Prometheus 에서 읽는 핵심 원천 지표는 세 갈래입니다.[^opencost-metrics]

- kube-state-metrics(KSM): `kube_pod_container_resource_requests` 로 컨테이너 예약값을 읽습니다. `kube_node_status_capacity` 와 `kube_node_status_allocatable` 로 노드 용량도 함께 가져옵니다.[^opencost-metrics]
- cAdvisor: `container_cpu_usage_seconds_total` 로 CPU 소비량을 읽습니다. 메모리는 `container_memory_working_set_bytes` 를 실사용량 기준으로 삼습니다.[^opencost-spec]
- node-exporter: `node_cpu_seconds_total` 과 `node_memory_MemTotal_bytes` 로 노드 하드웨어 기준을 보강합니다.[^opencost-metrics]

단가 쪽에서는 노드의 `node.spec.providerID` 를 보고 클라우드 공급자를 판별합니다.[^opencost-aws] AWS 환경이면 별도 설정 없이 공개 EC2 가격 API 에서 리전별 온디맨드 단가를 가져옵니다.[^opencost-aws] 스팟(Spot) 인스턴스는 S3 의 Spot Instance Data Feed 를 연동해 시간당 스팟 단가를 반영합니다.[^opencost-aws]

클라우드 공급자는 노드 전체 가격만 주고 CPU 와 RAM 개별 단가를 따로 주지 않는 경우가 많습니다. OpenCost 명세 Appendix A 는 기본 한계 단가 비율을 유지한 채 노드 총액과 맞도록 정규화합니다.[^opencost-spec]

AWS 기본 설정 비율은 CPU `$0.031611` 대 RAM `$0.004237` 입니다.[^opencost-aws] 이를 `m6i.2xlarge` 요금 `$0.384/h`(`us-east-1` Linux 온디맨드 기준)에 정규화하면 CPU 는 `$0.03125/core·h` 로 8코어 합 `$0.250/h` 입니다. RAM 은 `$0.0041875/GiB·h` 로 32 GiB 합 `$0.134/h` 로 떨어집니다.

### max(request, usage) 공식

CPU·메모리·GPU 처럼 프로비저닝 시간 기준으로 과금되는 자원은 `max(request, usage)` 공식을 따릅니다.[^opencost-spec] OpenCost 는 컨테이너가 요청한 `request` 와 실제 소비한 `usage` 중 더 큰 값을 과금 기준량으로 삼아 시간당 단가를 곱합니다.

이 공식을 쓰는 이유는 스케줄링 계약에 있습니다. 파드가 CPU 3.4 vCPU 를 `requests` 로 선언하고 실제로는 1.3 vCPU 만 쓸 수 있습니다. 그래도 스케줄러는 나머지 2.1 vCPU 를 다른 파드에 내주지 못합니다. 예약만 걸고 쓰지 않은 용량도 결국 노드를 점유하므로 `request` 가 비용의 하한선이 됩니다.[^opencost-spec]

반대로 `limits` 를 열어 둔 파드가 순간적으로 `requests` 를 넘어 2.4 vCPU 를 소비할 때도 있습니다. 이때는 실제 점유한 `usage` 쪽이 더 크므로 2.4 vCPU 기준으로 배분합니다. 계산은 컨테이너 단위에서 수행한 뒤 파드·디플로이먼트·라벨·네임스페이스·클러스터 단위로 합산합니다.[^opencost-spec]

예외도 하나 있습니다. OpenCost 명세는 이미지 내려받기에 실패한 `ImagePullBackOff` 상태 파드를 현재 과금 대상에서 뺍니다.[^opencost-spec] `requests` 가 매니페스트에 적혀 있어도 비용을 부과하지 않습니다.

앞선 `m6i.2xlarge` 노드 예시에서 두 네임스페이스의 시간당 비용을 직접 검산해 보겠습니다.

| 대상 | CPU 배분량 | RAM 배분량 | CPU 비용 | RAM 비용 | 합계 |
|---|---|---|---|---|---|
| `ns=payments` | `max(3.4, 1.3) = 3.4` | `max(16, 11) = 16 GiB` | `$0.106/h` | `$0.067/h` | `$0.173/h` |
| `ns=search` | `max(2.0, 0.8) = 2.0` | `max(8, 6) = 8 GiB` | `$0.063/h` | `$0.034/h` | `$0.096/h` |
| `__idle__` (잔여) | `8.0 - 5.4 = 2.6` | `32 - 24 = 8 GiB` | `$0.081/h` | `$0.034/h` | `$0.115/h` |
| 노드 합계 | `8.0 vCPU` | `32 GiB` | `$0.250/h` | `$0.134/h` | `$0.384/h` |

표의 세 행을 더하면 `$0.173 + $0.096 + $0.115 = $0.384/h` 가 됩니다. 개별 셀은 소수 셋째 자리 반올림 값이며 합계는 노드 실제 시간당 요금과 일치합니다.

### 유휴 비용과 공유 비용 배분

노드 총비용에서 워크로드 배분 합계를 뺀 나머지가 **유휴 비용**(Cluster Idle Cost)입니다.[^opencost-spec] OpenCost Allocation API(`/allocation`)는 [curl](../../../02_os/docs/cmd/net/curl.md)로 쿼리 파라미터를 바꿔 유휴 비용 처리 방식을 선택합니다.[^opencost-api]

```bash
# 1. 유휴 비용을 __idle__ 별도 항목으로 분리해 조회
curl -s "http://localhost:9003/allocation?window=7d&aggregate=namespace&includeIdle=true"

# 2. 유휴 비용을 활성 네임스페이스에 자원별 비례 배부해 조회
curl -s "http://localhost:9003/allocation?window=7d&aggregate=namespace&shareIdle=true"
```

`includeIdle=true` 는 미할당 용량을 `__idle__` 항목으로 그대로 노출합니다. 플랫폼 팀이 클러스터 빈 공간 규모를 추적할 때 적합합니다.

반대로 `shareIdle=true` 를 켜면 유휴 비용 `$0.115/h` 를 각 네임스페이스의 비유휴 비용 비율대로 나눠 붙입니다.[^opencost-api] 앞선 표에서 `payments` 는 비유휴 합계(`$0.269/h`)의 64.3%를 차지합니다. 여기에 `+$0.074/h` 가 더해져 `$0.247/h` 가 됩니다. `search` 는 35.7%인 `+$0.041/h` 가 붙어 `$0.137/h` 가 되며 두 값의 합은 다시 `$0.384/h` 입니다.

`kube-system` 과 Ingress 컨트롤러, Prometheus 수집기처럼 모든 팀이 함께 쓰는 **공유 비용**(Shared Cost)도 배부 기준이 필요합니다. OpenCost 명세는 세 가지 방식을 제시합니다.[^opencost-spec]

- 균등 배부(Uniform): 활성 테넌트 수로 똑같이 나눕니다.
- 비례 배부(Proportional): 각 테넌트가 소비한 클러스터 자산 비용 비중에 맞춰 나눕니다.
- 커스텀 지표 배부(Custom metric): Ingress 트래픽이나 송신 바이트처럼 실제 사용량 지표로 나눕니다.

### OpenCost 와 Kubecost 비교

OpenCost 는 Kubecost 가 핵심 비용 배분 엔진을 CNCF(Cloud Native Computing Foundation)에 기증해 만든 오픈소스 프로젝트입니다.[^opencost-faq] 라이선스는 Apache 2.0 이며 Kubecost 상용 제품도 내부 배분 엔진으로 OpenCost 를 그대로 씁니다.[^opencost-faq] 두 도구의 경계는 단가 정산 깊이, 멀티 클러스터 집계, 운영 편의 기능에서 갈립니다.

| 비교 기준 | OpenCost (CNCF 오픈소스) | Kubecost (상용·엔터프라이즈) |
|---|---|---|
| 라이선스·거버넌스 | Apache 2.0 · CNCF 인큐베이팅 | 상용 제품(OpenCost 코어 기반) |
| 클라우드 단가 정산 | 공개 온디맨드 가격 API·Spot Feed·CUR 조회(Cloud Costs) | 예약 인스턴스(RI)·Savings Plans·기업 할인까지 파드 배분액에 자동 정산[^opencost-faq] |
| 멀티 클러스터 | 클러스터 로컬 에이전트(통합 뷰는 Thanos·Grafana 별도 구축) | 통합 멀티 클러스터·멀티 클라우드 대시보드 내장[^opencost-faq] |
| 권고·거버넌스 | API·Prometheus 메트릭 중심, 기본 UI 제공 | Right-sizing 권고, 예산 알람, SSO·RBAC, 장기 보관 내장[^opencost-faq] |

이미 Prometheus·Thanos·Grafana 스택을 운영하며 라이선스 비용 없이 가시화를 시작하려면 OpenCost 가 적합합니다. 반면 수십 개 클러스터의 RI(Reserved Instance)와 SP(Savings Plans) 할인 단가를 회계 마감서와 맞춰야 하는 조직도 있습니다. 이런 환경에서는 자동 정산과 권고, SSO 를 내장한 Kubecost 나 관리형 FinOps 도구가 운영 공수를 줄여 줍니다.



## 3. 낭비 진단과 Right-sizing

> 클러스터 CPU 사용률이 28%에 그쳐도 원인은 하나로 뭉뚱그릴 수 없습니다. 파드가 과다 요청한 Request Slack 과 노드에 남은 Idle Slack 을 갈라야 앱 팀과 플랫폼 팀이 각자 맞는 조치를 취합니다.

노드 CPU 실사용률이 28%로 낮아도 두 낭비를 가리지 못하면 오토스케일러 설정만 고치다 실패합니다. 아래 막대 도식은 `m6i.2xlarge`(Allocatable 7.5 vCPU) 노드에서 Allocatable, Pod Requests 합계, 실제 P95 사용량을 단일 축 위에 대조한 그림입니다.

![8 vCPU 노드의 Request Slack 과 Idle Slack 대조](./_assets/K8s%20FinOps·OpenCost·Right-sizing.slack-waste.svg)

위에서 셋째 줄을 보면 실제 P95 사용량은 2.1 vCPU 로 Allocatable 의 28%에 불과합니다. 그런데 둘째 줄의 Pod Requests 합계는 5.4 vCPU 까지 차 있습니다. 예약률로 따지면 이미 72%입니다.

두 값의 차이인 3.3 vCPU(44%)가 Request Slack 입니다. Requests 합계 5.4 vCPU 와 Allocatable 7.5 vCPU 사이의 빈 공간 2.1 vCPU(28%)가 Idle Slack 입니다. 맨 아래 누적 막대가 보여 주듯 7.5 vCPU 중 5.4 vCPU 가 놀고 있지만 해법은 두 조각이 완전히 다릅니다.

### Request·Idle Slack 분리

**Request Slack** 은 파드가 `requests` 로 예약해 둔 용량에서 실제 피크 사용량을 뺀 과다 예약분입니다. 기준은 보통 P95 또는 P99 사용량이며 예시 노드에서는 3.3 vCPU 를 차지합니다. 이 낭비는 노드 오토스케일러가 노드를 줄이려 해도 사라지지 않습니다. 스케줄러가 보기에는 노드 예약률이 72%라서 축소 대상이 아니기 때문입니다. 따라서 워크로드 소유 팀이 매니페스트의 `requests` 를 낮추는 **Right-sizing**(자원 적정화)으로 줄여야 합니다.

**Idle Slack** 은 노드 `Allocatable` 에서 배치된 파드 `requests` 합계를 뺀 미할당 빈 공간입니다. 예시 노드에서 2.1 vCPU 를 차지합니다.

2절 표의 `__idle__` 2.6 vCPU 는 노드 요금이 붙는 Capacity 8.0 기준이라 시스템 예약 0.5 vCPU 가 더해진 값입니다. 여기서는 파드를 실제로 놓을 수 있는 Allocatable 7.5 기준을 씁니다.

이 낭비는 개별 앱 팀이 제어하기 어렵습니다. 인스턴스 크기가 파드 크기의 배수와 맞지 않아 생기는 단편화, 노드 축소 지연, 과도한 정적 노드 수가 주원인입니다. 플랫폼 팀이 인스턴스 유형을 조정하거나 노드 통합과 오토스케일러 설정을 다듬어 줄여야 합니다.

| 낭비 층 | 계산 식 | 예시 수치 | 주원인 | 해결 주체와 수단 |
|---|---|---|---|---|
| Request Slack | `Pod Requests - P95 Usage` | `5.4 - 2.1 = 3.3 vCPU` | 보수적인 초기 requests 설정 | 서비스 팀 · VPA 권고와 Right-sizing |
| Idle Slack | `Node Allocatable - Pod Requests` | `7.5 - 5.4 = 2.1 vCPU` | 노드 단편화·정적 과다 프로비저닝 | 플랫폼 팀 · Bin-packing·노드 축소 |

두 층을 분리하면 조치 순서도 분명해집니다. Request Slack 3.3 vCPU 를 먼저 줄여 Pod Requests 합계를 2.5~3.0 vCPU 수준으로 내려야 합니다. 그래야 빈 공간이 Idle Slack 으로 넘어가면서 오토스케일러가 노드를 실제로 통합·축소할 여지가 생깁니다. Right-sizing 없이 노드 축소만 시도하면 예약률 벽에 막혀 비용이 줄지 않습니다.

### VPA·Goldilocks 적정화 절차

실사용 기반 Right-sizing 은 파드를 바로 재시작하는 자동 모드보다 권고를 먼저 모아 GitOps 에 반영하는 쪽이 안전합니다. VPA 를 `updateMode: "Off"` 로 두면 VPA Recommender 가 과거 사용량 히스토그램을 계산해 `status.recommendation` 에 권고값만 적습니다.[^goldilocks] 실행 중인 파드는 건드리지 않습니다.

워크로드가 수십 개를 넘으면 `kubectl describe vpa` 로 일일이 읽기 어렵습니다. Fairwinds Goldilocks 는 특정 라벨이 붙은 네임스페이스의 워크로드마다 `Off` 모드 VPA 를 자동 생성합니다. 현재 설정과 VPA 권고값을 나란히 보여 주는 대시보드도 함께 제공합니다.[^goldilocks]

```yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: payments-api-vpa
  namespace: payments
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: payments-api
  updatePolicy:
    updateMode: "Off"
```

```bash
# Goldilocks 대상 네임스페이스 활성화 (Off 모드 VPA 자동 생성)
kubectl label namespace payments goldilocks.fairwinds.com/enabled=true
```

실무 Right-sizing 루프는 네 단계로 굴립니다.

1. 장기 구간 수집: Prometheus 에서 최소 7~14일 구간의 CPU·메모리 P95 와 P99 를 추출합니다. 월말 배치나 주말 피크가 있으면 30일 이상으로 늘려 `container_cpu_usage_seconds_total` 과 `container_memory_working_set_bytes` 를 봅니다.
2. VPA 권고와 대조: Goldilocks 대시보드가 보여 주는 VPA 권고값을 Prometheus P99 와 맞댑니다. 일회성 급증에 흔들린 이상치를 여기서 거릅니다.
3. HPA 충돌 점검: CPU 기반 HPA 가 걸린 서비스는 VPA `Auto` 나 `Recreate` 모드를 함께 켜지 않습니다. VPA 는 `Off` 모드로만 두고 수동 PR 로 기준 `requests` 를 낮춥니다.
4. 단계적 적용과 회귀 확인: 스테이징과 카나리아에 먼저 반영합니다. CPU 스로틀링 비율과 응답 P99 지연, OOM(Out of Memory) 재시작 횟수가 오르지 않는지 확인합니다.

### CPU·메모리 limits 트레이드오프

Right-sizing 과정에서 `requests` 와 함께 `limits` 를 잘못 손대면 비용 대신 장애가 돌아옵니다. 리눅스 커널 cgroup 이 CPU 와 메모리를 다루는 성질이 정반대이기 때문입니다.[^k8s-res] 커널 cgroup v2 의 `cpu.max` 와 `memory.max` 원리는 [cgroup v2](../../../02_os/docs/kernel/01-01.cgroup%20v2.md)가 다룹니다. QoS 클래스 판정은 [Predictable Demands](../../book/kubernetes-patterns/02-01.Predictable%20Demands%20—%20자원%20요구를%20선언해%20스케줄러에%20알리기.md)를 참고합니다.

CPU 는 압축 가능한 자원입니다. 컨테이너에 CPU `limits` 를 걸면 커널 CFS(Completely Fair Scheduler) 대역폭 제어가 동작합니다. 100ms 주기마다 할당된 쿼터를 소진한 프로세스를 다음 주기까지 멈춰 세웁니다.[^k8s-res] 노드에 유휴 CPU 가 남아 있어도 스로틀링이 걸려 API P99 응답 지연이 튈 수 있습니다.

이 때문에 멀티 스레드 앱이나 지연에 민감한 서비스는 CPU `requests` 만 실측 P95 에 맞춰 정확히 잡습니다. CPU `limits` 는 넉넉히 두거나 의도적으로 생략해 노드 여유 CPU 를 빌려 쓰는 전략을 많이 택합니다. 단, CPU `limits` 를 비우면 한 파드가 노드 CPU 를 독점하는 이웃 간섭(noisy neighbor) 위험이 생깁니다. `requests` 기준 CPU 가중치(`cpu.weight`) 보장과 노드 포화 감시가 전제되어야 합니다.

메모리는 압축 불가능한 자원입니다. 프로세스가 할당받은 메모리를 커널이 되돌려 받지 못하면 `limits` 도달 시 OOM Killer 가 컨테이너를 종료(`OOMKilled`, 종료 코드 137)합니다.[^k8s-res]

반대로 메모리 `requests` 를 실사용보다 낮게 잡고 `limits` 만 크게 열어 두면 다른 장애가 터집니다. 노드에 파드가 과밀 배치된 뒤 동시에 메모리가 늘면서 노드 압박 축출이 연쇄로 발생합니다. 따라서 운영 핵심 워크로드는 메모리를 `requests == limits` 로 맞춰 배치 시점에 필요한 메모리를 미리 확보하는 편이 안전합니다.

| 자원 | 성질 | 권장 설정 방향 | 잘못 설정했을 때의 실패 |
|---|---|---|---|
| CPU | 압축 가능(시간 분할) | `requests` 는 P95 실측 기반, `limits` 는 넉넉히 두거나 부하 특성 따라 생략 검토 | 과도하게 낮은 `limits` → 노드 여유가 있어도 CFS 스로틀링과 P99 지연 급증 |
| Memory | 압축 불가(회수 곤란) | 핵심 서비스는 `requests == limits` 로 P99 + 여유분 확보 | `requests < limits` 과밀 배치 → 노드 메모리 포화와 연쇄 축출·OOMKilled |



## 4. Showback·Chargeback

> 비용 수치를 곧장 부서 예산 차감(Chargeback)으로 연결하면 데이터 정합성 논쟁과 공유 비용 갈등으로 제도가 멈춥니다. 라벨 표준과 Showback 으로 먼저 신뢰를 확보한 뒤 합의된 규칙 위에서 Chargeback 과 자동 절감으로 나아갑니다.

FinOps Foundation 의 라벨 사전은 컨테이너 비용 배분을 Crawl → Walk → Run 성숙도 단계로 나눠 라벨을 도입하도록 안내합니다.[^finops-labels] 배분 숫자가 청구서와 어긋나면 개발 팀이 측정 도구 자체를 불신하므로 신뢰를 쌓는 순서가 중요합니다.

### 라벨 표준과 Showback 도입

**Showback** 은 예산 이동 없이 팀별 사용량과 비용을 투명하게 공유하는 가시화 단계입니다. Showback 이 동작하려면 모든 워크로드의 소유자를 기계가 읽을 수 있어야 합니다. 소유자가 빠진 파드는 `unallocated` 로 떨어져 책임을 물을 수 없습니다. FinOps Foundation 의 Container Cost Allocation 사전은 라벨마다 도입 단계를 붙여 두었습니다. Crawl 단계의 `team`·`application`·`cost-center` 에 Walk 단계의 `environment` 를 더한 네 축이 시작 세트로 알맞습니다.[^finops-labels]

- `team` (또는 `owner`): 비용에 책임지는 엔지니어링 팀 식별자입니다.
- `app` (또는 `service`): 제품과 서비스 계층별 원가 집계 기준입니다.
- `env`: 운영(`prod`)과 개발·스테이징(`dev`, `staging`)을 갈라 매출원가(COGS)와 개발비를 분리합니다.
- `cost-center`: 재무 조직의 회계 코드와 연결하는 열쇠입니다.

라벨 규칙은 위키 문서로만 공지하면 금세 누락됩니다. OPA Gatekeeper 나 Kyverno 같은 Admission 정책으로 필수 라벨 누락을 경고(audit) 단계에서 먼저 잡습니다. 유예 기간을 거쳐 차단(enforce)으로 전환해야 누락이 멈춥니다.

표준이 자리 잡으면 매주 또는 매월 각 팀에 Showback 리포트를 보냅니다. 리포트에는 네임스페이스별 비용, 전월 대비 증감, Request Slack 상위 워크로드 5개를 함께 싣습니다. 예산 갈등이 없는 상태에서 엔지니어 스스로 과다 예약 파드를 줄이는 동기를 만드는 단계입니다.

### Chargeback 전환과 배부 합의

Showback 숫자가 2~3분기 이상 안정적으로 검증되고 클라우드 청구서와 오차가 허용 범위 안에 들어오면 **Chargeback**(부서 예산 실제 배부)을 검토합니다. 이때 기술 도구보다 먼저 조직이 합의해야 할 정책 세 가지가 있습니다.

1. Idle 비용 귀속 주체: 미할당 빈 공간(`__idle__`)을 플랫폼 팀 공통 예산으로 둘지, `shareIdle=true` 로 서비스 팀에 비례 배부할지 정합니다. 서비스 팀이 제어할 수 없는 노드 단편화 비용을 전가하면 반발이 커집니다.
2. 공유 인프라 배부 기준: `kube-system` 과 Ingress, 관측 스택, 관리형 컨트롤 플레인 요금을 어떻게 나눌지 문서로 못 박습니다. 균등 배부, 자산 비용 비례, 트래픽 지표 기준 중 하나를 택합니다.
3. 약정 할인(RI·SP) 반영 방식: 온디맨드 기준으로 과금할지, 전사 할인율을 평균 적용한 순단가(Amortized Net Cost)로 정산할지 재무 팀과 일치시킵니다.[^opencost-spec]

### 비운영 축소와 노드 통합 절감

가시화와 Right-sizing 으로 파드 단위를 줄였다면 실제 클라우드 청구서를 낮추는 일은 자동화가 맡습니다.

가장 효과가 빠르고 위험이 낮은 수단은 비운영 환경의 야간·주말 스케일다운입니다. 대상은 `dev`, `staging`, `qa` 클러스터입니다. 주 168시간 중 평일 업무 시간인 50~60시간만 켜 두고 나머지는 복제본을 0으로 내리거나 워커 노드 그룹을 축소합니다. kube-downscaler, CronJob, KEDA 등을 쓰면 가동 시간 기준으로 64~70% 줄어드는 셈이고 노드 컴퓨트 비용이 그만큼 내려갑니다. 디스크나 로드밸런서처럼 시간과 무관한 고정비는 그대로 남습니다. 단, StatefulSet 이나 초기화 시간이 긴 컴포넌트는 제외 목록으로 분리합니다.

운영 클러스터에서는 **Bin-packing**(파드를 적은 노드에 조밀하게 채우는 배치)과 Spot 인스턴스 혼합이 핵심입니다. 상태가 없고 중단에 견디는 워크로드는 노드 종료 핸들러와 PDB(PodDisruptionBudget)를 갖춘 상태에서 Spot 노드에 섞어 배치합니다.

노드 프로비저너로 Karpenter 를 쓰면 파드 `requests` 조합에 딱 맞는 인스턴스 크기를 골라 띄웁니다. 사용률이 떨어진 노드는 더 작은 인스턴스로 통합(consolidation)해 Idle Slack 을 자동으로 줄입니다. Karpenter 의 `NodePool`·`EC2NodeClass`·consolidation 정책 상세는 추후 별도 Karpenter 편에서 다룹니다.

### 오버프로비저닝 비용 트레이드오프

Bin-packing 과 노드 통합을 극한까지 밀어붙이면 노드에 빈자리가 사라집니다. 이때 갑작스러운 트래픽 급증으로 HPA 가 파드를 늘리면 문제가 생깁니다. 기존 노드에 자리가 없어 새 EC2 노드가 부팅되고 kubelet 이 준비될 때까지 1~3분 동안 파드가 `Pending` 상태로 묶입니다.

이 지연을 줄이려고 쓰는 기법이 오버프로비저닝(overprovisioning)입니다. 기본 우선순위 0 보다 낮은 `-1` 의 `PriorityClass` 를 붙인 빈 자리 표시 파드(Pause Pod)를 미리 띄웁니다. 이렇게 클러스터에 경험적으로 10~15% 안팎의 예비 노드 용량을 잡아 둡니다.

실제 서비스 파드가 스케줄되면 스케줄러가 낮은 우선순위의 Pause Pod 를 즉시 선점(preempt)해 수 초 안에 자리를 내줍니다. 밀려난 Pause Pod 가 `Pending` 상태가 되면서 백그라운드에서 오토스케일러가 새 노드를 미리 띄웁니다.

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: overprovisioning
value: -1
globalDefault: false
description: "트래픽 급증 시 선점되어 즉시 자리를 내주는 헤드룸 전용 우선순위"
```

오버프로비저닝은 속도를 돈으로 사는 명시적 트레이드오프입니다. Pause Pod 가 잡아 두는 용량만큼 Idle Slack 과 상시 노드 요금이 그대로 늘어납니다. 따라서 모든 클러스터에 일괄 적용하지 않습니다. 트래픽이 분 단위로 급등하는 대고객 API 노드 풀에만 최소 헤드룸을 두어 지연 목표(SLO)와 상시 비용의 균형을 맞춥니다.



## 자가 점검

> 아래 질문 4개에 먼저 스스로 답한 뒤 파일 끝의 정답 절과 비교해 보세요.

1. `m6i.2xlarge` 노드(CPU `$0.03125/h`, RAM `$0.0041875/h`)에 `payments` 네임스페이스가 배치되어 있습니다. CPU `requests` 는 4.0 vCPU(실사용 1.0 vCPU), RAM `requests` 는 12 GiB(실사용 8 GiB)입니다. OpenCost 는 각각 어느 수치를 기준으로 계산하며 시간당 합계는 얼마인가요?
2. 한 클러스터의 평균 노드 CPU 실사용률이 25%에 머물러 있습니다. 플랫폼 팀이 비용을 줄이려고 노드 오토스케일러의 축소 임계값을 조정했지만 노드가 단 한 대도 줄어들지 않았습니다. Request Slack 과 Idle Slack 관점에서 가장 먼저 의심할 원인과 해결 순서는 무엇인가요?
3. 지연에 민감한 주문 API 파드에 Right-sizing 을 적용하면서 CPU `requests` 와 `limits` 를 모두 실측 평균값 `500m` 으로 낮췄습니다. 메모리는 `requests` 512 MiB, `limits` 2 GiB 로 두었습니다. 이 설정이 트래픽 피크 시점에 일으킬 두 가지 서로 다른 장애 양상은 무엇인가요?
4. OpenCost 의 기본 설정(공개 AWS 가격 API 연동, `includeIdle=true`)만으로 전사 Chargeback 정산서를 자동 발행하려 합니다. 실제 AWS 청구서와 조용히 어긋나거나 회계 정산에 쓸 수 없는 지점 세 가지는 무엇인가요?



## 정답 (자답 후 펼치기)

> 위 자가 점검 질문 4개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — max(request, usage) 기준 계산

CPU 는 `max(4.0, 1.0) = 4.0 vCPU`, RAM 은 `max(12, 8) = 12 GiB` 를 기준으로 계산합니다. 파드가 실제로는 적게 쓰더라도 `requests` 만큼 노드 자원을 예약해 다른 파드가 쓰지 못하게 막기 때문입니다. 시간당 비용은 CPU `4.0 × $0.03125 = $0.125/h` 와 RAM `12 × $0.0041875 = $0.05025/h` 를 더해 약 `$0.175/h` 가 됩니다.

### 정답 2 — Request Slack 과다와 축소 불가

노드의 실제 CPU 사용률은 25%로 낮지만 파드들의 `requests` 합계가 노드 Allocatable 의 대부분을 점유해 Request Slack 이 큰 상태입니다. Cluster Autoscaler 나 노드 통합기는 실제 사용량이 아니라 `requests` 합계로 노드 축소 가능 여부를 판단합니다. 예약률이 높으면 노드를 비우지 못합니다. 먼저 VPA `Off` 모드나 Prometheus P95·P99 로 파드 `requests` 를 적정화해 Request Slack 을 Idle Slack 으로 전환해야 합니다. 그다음 오토스케일러가 노드를 통합·축소하게 해야 합니다.

### 정답 3 — CFS 스로틀링과 노드 메모리 축출

CPU 와 메모리에서 서로 다른 장애가 발생합니다. 첫째, CPU `limits` 를 평균값 `500m` 으로 꽉 조이면 피크 순간 커널 CFS 대역폭 제어에 걸립니다. 노드에 빈 CPU 가 남아 있어도 스로틀링이 일어나 API P99 응답 지연이 급증합니다.

둘째, 메모리를 `requests`(512 MiB)보다 `limits`(2 GiB)가 4배 크게 두면 스케줄러가 512 MiB 기준으로 파드를 한 노드에 과밀 배치합니다. 피크 때 여러 파드가 동시에 메모리를 1~2 GiB 까지 늘리면서 노드 전체 메모리 압박 축출이나 OOMKilled 가 연쇄로 터집니다.

### 정답 4 — OpenCost 기본 설정의 정산 한계

세 가지 지점에서 실제 AWS 청구서와 어긋납니다. 첫째, OpenCost 의 기본 `/allocation` 단가는 공개 온디맨드 가격표 기준입니다. 기업 약정 할인(RI·Savings Plans)이나 프라이빗 가격 계약이 반영되지 않아 실제 청구서보다 과대 계상됩니다.

둘째, `includeIdle=true` 로 두면 `__idle__` 과 `kube-system` 같은 공유 비용이 어느 팀에도 배부되지 않은 채 남습니다. 필수 라벨이 빠진 파드도 `unallocated` 로 떨어져 부서별 총합이 청구서 총액과 맞지 않습니다.

셋째, `ImagePullBackOff` 상태 파드는 현재 OpenCost 명세상 과금에서 빠집니다. 여기에 Prometheus 보관 기간이 짧으면 월말 마감용 장기 이력이 유실됩니다.



## 참고 자료

[^opencost-spec]: OpenCost — OpenCost Specification (2026-12-19 확인). <https://opencost.io/docs/specification/>
[^opencost-api]: OpenCost — Integrations: API (`/allocation`, `includeIdle`, `shareIdle`, `idleByNode`, 2026-12-19 확인). <https://opencost.io/docs/integrations/api/>
[^opencost-metrics]: OpenCost — OpenCost Metrics Reference (2026-12-19 확인). <https://opencost.io/docs/integrations/metrics/>
[^opencost-aws]: OpenCost — AWS Configuration (EC2 Pricing API, Spot Instance Data Feed, CUR 2.0, 2026-12-19 확인). <https://opencost.io/docs/configuration/aws/>
[^opencost-faq]: OpenCost — FAQ (OpenCost vs Kubecost, 2026-12-19 확인). <https://opencost.io/docs/faq/>
[^finops-calc]: FinOps Foundation — Calculating Container Costs (2026-12-19 확인). <https://www.finops.org/wg/calculating-container-costs/>
[^finops-labels]: FinOps Foundation — Container Cost Allocation Labels and Dictionary (2026-12-19 확인). <https://www.finops.org/wg/container-cost-allocation/>
[^k8s-res]: Kubernetes — Resource Management for Pods and Containers (2026-12-19 확인). <https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/>
[^goldilocks]: Fairwinds — Goldilocks Documentation (VPA `Off` mode recommendations, 2026-12-19 확인). <https://goldilocks.docs.fairwinds.com/>

- [클러스터 사양 산정](../kubernetes/operations/01-04.클러스터%20사양%20산정.md) — 노드 Capacity 에서 Allocatable 이 산출되는 공식과 N+1 사양 계산 기준
- [자원 모니터링 파이프라인](../kubernetes/operations/03-02.자원%20모니터링%20파이프라인.md) — kubelet 안 cAdvisor 의 수집 경로와 metrics-server·Prometheus 경계
- [Elastic Scale](../../book/kubernetes-patterns/29-01.Elastic%20Scale%20—%20부하에%20맞춰%20세%20차원으로%20자동%20확장.md) — HPA·VPA·Cluster Autoscaler·KEDA 의 동작 원리와 HPA·VPA 충돌 조건
- [Predictable Demands](../../book/kubernetes-patterns/02-01.Predictable%20Demands%20—%20자원%20요구를%20선언해%20스케줄러에%20알리기.md) — `requests`·`limits` 와 QoS 세 등급, PriorityClass 선점 동작
- [cgroup v2](../../../02_os/docs/kernel/01-01.cgroup%20v2.md) — `cpu.weight`·`cpu.max`·`memory.max` 가 커널에서 CPU 스로틀링과 OOM 을 강제하는 원리
