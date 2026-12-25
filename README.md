# StudyWrite (runners-high) — 개발·인프라 학습 아카이브

공부한 내용과 운영 트러블슈팅을 "남에게 설명할 수 있는 수준"까지 정착시켜 두는 기술 지식 저장소입니다. Kubernetes·인프라·OS/네트워크·백엔드 전반을 중심으로, 책과 공식 문서, 실습에서 검증한 원리를 시간이 지나도 다시 꺼내 읽을 수 있는 문서와 SVG 도식으로 남깁니다.

## 대표 진입점

| 영역 | 바로가기 | 다루는 내용 |
|---|---|---|
| 전체 지도 (MOC) | [`write/README.md`](write/README.md) | 전 카테고리 안내와 분야별 개발 키워드 지도 |
| 장애 사례·진단 드릴 | [`write/troubleshooting/`](write/troubleshooting/) | 운영 장애 분석, 원인 규명 절차, 진단 훈련 |
| 클라우드·Kubernetes | [`write/08_cloud/`](write/08_cloud/) | Kubernetes 내부 구조·네트워킹·보안·운영, Service Mesh |
| DevOps · CI/CD | [`write/07_devops/`](write/07_devops/) | CI/CD 파이프라인, ArgoCD GitOps, Jenkins, 레지스트리 |
| 관측성 (Observability) | [`write/06_observability/`](write/06_observability/) | 메트릭·로깅·트레이싱, Prometheus, OpenTelemetry |
| OS · 네트워크 | [`write/02_os/`](write/02_os/) | 리눅스 커널, 네임스페이스·cgroup, TCP/IP·DNS 패킷 경로 |
| 동반 실습 저장소 | [StudyLab](https://github.com/scofe97/StudyLab) | Terraform·Go·Bazel로 직접 구현하고 검증하는 실습 모노레포 |

## 기록 방식

도구가 아니라 파일이 오래 남습니다. 특정 노트 앱에 묶이지 않고 순수 Markdown과 YAML 프론트매터만으로 운용하며, 링크와 문서 수명 관리도 텍스트 파일 안에서 끝냅니다. 도구가 바뀌어도 저장소는 그대로 읽힙니다.

목적은 두 가지입니다. 첫째는 개념과 장애 원인을 설명 가능한 글로 정착시키는 것이고, 둘째는 같은 주제를 다시 만났을 때 빠르게 찾아 복습할 수 있도록 MOC(Map of Content) 구조를 유지하는 것입니다. 그래서 이 저장소의 문서는 키워드 나열이 아니라 "왜 그렇게 동작하는가"를 담은 문장으로 작성합니다.

## 전체 카테고리

학습 최종본은 모두 [`write/`](write/) 아래 주제별 카테고리로 모입니다. 언어·프레임워크가 아니라 **주제**가 1차 분류 축이며, 각 카테고리 내부는 출처에 따라 `book/`(책 정독 노트), `docs/`(공식 문서·개념 정리), `project/`(실습 기록)로 구분합니다. 예를 들어 JVM 심화 노트와 키워드 지도는 [`write/01_language/`](write/01_language/) 아래에 있습니다.

| # | 카테고리 | 범위 |
|---|----------|------|
| 01 | [`01_language/`](write/01_language/) | Java·Go·Python 등 언어 문법·관용구·표준 API, JVM 심화 |
| 02 | [`02_os/`](write/02_os/) | 리눅스 커널·네임스페이스·cgroup·프로세스·메모리·네트워킹 |
| 03 | [`03_architecture/`](write/03_architecture/) | DDD, Hexagonal, Clean Architecture, 설계 원칙과 트레이드오프 |
| 04 | [`04_messaging/`](write/04_messaging/) | Kafka, Redpanda, Avro, Schema Registry, 이벤트 기반 아키텍처 |
| 05 | [`05_data/`](write/05_data/) | 분산 시스템·트랜잭션·복제·합의·DB 운영 |
| 06 | [`06_observability/`](write/06_observability/) | Logging, Tracing, Metrics, OpenTelemetry |
| 07 | [`07_devops/`](write/07_devops/) | CI/CD, ArgoCD, Jenkins, Nexus, SonarQube |
| 08 | [`08_cloud/`](write/08_cloud/) | Kubernetes, Service Mesh, Cloud Native, OpenStack |
| 09 | [`09_spring/`](write/09_spring/) | Spring Framework·Boot·Cloud (전 카테고리 집계는 [`write/09_spring/README.md`](write/09_spring/README.md)) |
| 10 | [`10_AI/`](write/10_AI/) | 생성형 AI 원리와 활용 |
| — | [`troubleshooting/`](write/troubleshooting/) | 주제를 가로지르는 장애 사례와 진단 드릴 |
| 99 | [`99_ETC/`](write/99_ETC/) | 분류 보류 — 일정 기간 체류 후 재배치 |

구현과 실험이 필요한 실습 코드는 동반 저장소인 [StudyLab](https://github.com/scofe97/StudyLab)에서 별도로 관리합니다.

## 문서 수명 관리

학습 문서는 프론트매터에 `status`를 둡니다. 초안은 `draft`로 시작하고, 직접 다시 읽어 내용과 근거를 검토한 뒤 `final`로 승격합니다.

## 작성 규약

학습 노트 파일명에는 날짜 접두사를 붙이지 않고(사례·요약 기록은 예외), 갱신 시점은 `updated` 필드로 관리합니다. Typora 호환을 위해 Obsidian 위키링크(`[[...]]`)는 쓰지 않으며, 새 문서의 문체는 합니다체를 기본으로 합니다.
