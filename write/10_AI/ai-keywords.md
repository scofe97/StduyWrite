---
title: AI 개발 키워드 — DevOps 축
tags: [keywords, ai, llm, agent, mcp, gitops, devops]
status: final
source:
  - ../10_AI/README.md
  - ../07_devops/book/aic_ai-infra-claude/README.md
related:
  - ../README.md
  - ../08_cloud/k8s-keywords.md
  - ../06_observability/observability-keywords.md
updated: 2026-12-14
---

# AI 개발 키워드 — DevOps 축
---

> AI 개발 키워드 표. 문서를 쓸 때 참고합니다.



## 1단계 · 모델을 도구로 쓰기

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 모델 종류와 선택 기준 | 필수 |  | AI Engineering 1장 |
| 추론 노력과 사고 깊이 조절 | 필수 |  | |
| 구조화 출력과 JSON Schema | 필수 |  | |
| 토큰 넷 — 입력 · 출력 · 추론 · 캐시 | 필수 |  | AI Engineering 1장 |
| 비용과 지연의 셈법 | 필수 |  | |
| 토크나이저 — BPE · 언어마다 토큰 수가 다른 이유 | 선택 | | |
| 모델 교체와 거부 · 폴백 | 추천 |  | |
| 모델 캐스케이드 — 값싼 분류기로 거르고 필요할 때만 큰 모델 | 추천 | | |
| 세대별로 무엇이 달라지는가 | 선택 |  | |



## 2단계 · 프롬프트와 컨텍스트

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 지시 3계층 — 시스템 · 개발자 · 사용자 | 필수 |  | AI Engineering 5장 |
| 출력 형식과 예시 설계 | 필수 |  | AI Engineering 5장 |
| 컨텍스트 윈도우 구성 | 필수 |  | |
| 압축 · 우선순위 · 축출 | 필수 |  | |
| 프롬프트 캐싱과 접두 일치 | 필수 |  | |
| 컨텍스트 격리와 토큰 예산 | 추천 |  | |
| 컨텍스트 부패와 롱컨텍스트 한계 | 추천 |  | |
| RAG — 런북과 매니페스트를 근거로 | 추천 |  | AI Engineering 6장 |
| 프롬프트 회귀 시험 | 추천 |  | |



## 3단계 · 도구 연결과 MCP

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 도구 호출과 도구 스키마 | 필수 |  | AI Agents 4장 |
| 도구 표면 설계 — 범용 셸과 전용 도구 | 필수 |  | AI Agents 4장 |
| 결과 압축과 오류 · 재시도 | 필수 |  | |
| JSON-RPC 와 도구 스키마 | 추천 | [flats: MCP·JSON-RPC](../10_AI/project/flats/04-01.MCP%C2%B7JSON-RPC%C2%B7Same-origin%C2%B7CSRF%C2%B7DNS%20rebinding.md) | Claude Code 7장 |
| MCP 삼자 — 호스트 · 클라이언트 · 서버 | 필수 |  | Claude Code 7장 |
| Tools · Resources · Prompts | 필수 |  | Claude Code 7장 |
| 전송 방식과 인증 | 추천 |  | |
| 읽기 전용과 쓰기의 분리 | 필수 |  | Claude Code 5장 |
| 승인 게이트와 감사 로그 | 필수 | [flats: 승인·신뢰 모델](../10_AI/project/flats/04-04.approval%C2%B7trust%20model.md) | |
| MCP 엔드포인트 하나로 여러 작업 공간 묶기 — 작업 공간 붙이기와 떼기 · 별칭으로 경로 가르기 | 선택 | | |
| 웹 AI 클라이언트의 원격 MCP 커넥터 — 공개 HTTPS 엔드포인트 등록 · 인증 방식 고르기 | 추천 | | |
| 에이전트 편집 도구의 낡은 수정 막기 — 읽은 시점의 내용 태그 대조 · 여러 파일 원자적 패치 | 추천 | | |



## 4단계 · 하네스와 에이전트

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 에이전트 루프의 뼈대 | 필수 |  | AI Agents 2장 |
| 워크플로우로 고정할 자리 | 필수 |  | AI Agents 2장 |
| 상태 · 메모리 · 중단과 재개 | 필수 |  | AI Agents 6장 |
| 오케스트레이션 패턴 | 필수 |  | AI Agents 5장 |
| 하나에서 여럿으로 — 서브에이전트 | 추천 |  | AI Agents 8장 |
| 사람이 끼는 지점 | 필수 |  | AI Agents 13장 |
| 완료 검증과 루브릭 | 필수 |  | AI Agents 9장 |
| 하네스 사례 하나 뜯어보기 | 선택 | 자료 미연결 | |
| ReAct — 추론과 도구 호출을 번갈아 반복 | 추천 | [당근 발표 정리](../_digest/devops/2026-10-10_당근_빌더_밋업_2026_인프라_발표_5편.md) | [ReAct 논문](https://arxiv.org/abs/2210.03629) |
| 에이전트 런타임(Agent Runtime) — 에이전트의 실행 환경과 생명주기 관리 | 선택 |  |  |
| 계획(Planning) — 목표를 작은 단계로 분해 | 선택 |  |  |



## 5단계 · AI 개발 환경

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 에이전틱 개발이 바꾼 것 | 필수 |  | Claude Code 1장 |
| 행동 규칙 · 스킬 · 훅 | 필수 | | Claude Code 6장 |
| 맥락 주입 시점 — 항상 · 트리거 뒤 · 세션 시작 선택 | 선택 |  |  |
| 권한과 신뢰 경계 | 필수 |  | Claude Code 5장 |
| 분위기 코딩이 막히는 자리 | 추천 | | Claude Code 4장 |
| 워크트리로 작업 공간 가르기 | 추천 |  | |
| 여러 에이전트 동시 운전 | 추천 |  | |
| 이슈에서 PR 까지 한 줄기 | 추천 |  | |
| 거짓 성공과 개입 신호 | 필수 |  | |
| 화면 밖 자동화 | 선택 |  | |



## 6단계 · GitAIOps — 인프라를 AI 와 짓기

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| GitOps 선언과 드리프트 | 필수 | [GitOps에서 GitAIOps로](../07_devops/book/aic_ai-infra-claude/01-02.GitOps%EC%97%90%EC%84%9C%20GitAIOps%EB%A1%9C.md) | AI 인프라 1장 |
| ArgoCD Application 과 롤백 | 필수 | [ArgoCD GitOps](../07_devops/book/aic_ai-infra-claude/03-01.%ED%91%B8%EC%8B%9C%20%EB%B0%B0%ED%8F%AC%EC%9D%98%20%ED%95%9C%EA%B3%84%EC%99%80%20ArgoCD%20GitOps%20%E2%80%94%20%EC%84%A4%EC%B9%98%C2%B7%EC%97%B0%EA%B2%B0%C2%B7%EB%A1%A4%EB%A7%81%C2%B7%EB%A1%A4%EB%B0%B1.md) | AI 인프라 3장 |
| CI 연결과 무한 루프 방어 | 필수 | [Actions CI와 ArgoCD](../07_devops/book/aic_ai-infra-claude/03-02.%EA%B9%83%ED%97%88%EB%B8%8C%20%EC%95%A1%EC%85%98%20CI%EC%99%80%20ArgoCD%20%EC%97%B0%EA%B2%B0%20%E2%80%94%20%EB%B9%8C%EB%93%9C%EB%B6%80%ED%84%B0%20%EB%B0%B0%ED%8F%AC%EA%B9%8C%EC%A7%80.md) | AI 인프라 3장 |
| 관측을 한 번에 세우기 | 필수 | [메트릭 관측](../07_devops/book/aic_ai-infra-claude/04-01.%EA%B4%80%EC%B8%A1%20%EA%B0%80%EB%8A%A5%EC%84%B1%EA%B3%BC%20%EB%A9%94%ED%8A%B8%EB%A6%AD%20%E2%80%94%20%ED%94%84%EB%A1%9C%EB%A9%94%ED%85%8C%EC%9A%B0%EC%8A%A4%C2%B7%EA%B7%B8%EB%9D%BC%ED%8C%8C%EB%82%98.md) | AI 인프라 4장 |
| 로그와 알림 규칙 | 필수 | [로그와 알림](../07_devops/book/aic_ai-infra-claude/04-02.%EB%A1%9C%EA%B7%B8%EC%99%80%20%EC%95%8C%EB%A6%BC%20%E2%80%94%20Loki%C2%B7Fluent%20Bit%C2%B7PrometheusRule.md) | AI 인프라 4장 |
| 롤링 업데이트의 빈틈과 Gateway API | 필수 | [Rolling Update 한계](../07_devops/book/aic_ai-infra-claude/05-01.Rolling%20Update%EC%9D%98%20%ED%95%9C%EA%B3%84%EC%99%80%20Gateway%20API.md) | AI 인프라 5장 |
| Blue/Green 무중단 전환 | 필수 | [Blue/Green 전환](../07_devops/book/aic_ai-infra-claude/05-02.Blue-Green%20%EB%AC%B4%EC%A4%91%EB%8B%A8%20%EC%A0%84%ED%99%98%EA%B3%BC%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%20%EA%B2%B0%EC%A0%95%20%EA%B8%B0%EB%A1%9D.md) | AI 인프라 5장 |
| 점진적 배포 Canary | 필수 | [Canary 배포](../07_devops/book/aic_ai-infra-claude/06-02.%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%20Canary%EC%99%80%20claude-context.md) | AI 인프라 6장 |
| 상태 공유와 시크릿 관리 | 추천 | [Valkey·Secret Manager](../07_devops/book/aic_ai-infra-claude/06-01.Valkey%20%EC%BA%90%EC%8B%9C%EC%99%80%20Google%20Secret%20Manager.md) | AI 인프라 6장 |
| 멀티 노드풀과 Spot VM | 추천 | [멀티 노드풀](../07_devops/book/aic_ai-infra-claude/07-01.SMB%20%EA%B5%AC%EC%A1%B0%EC%9D%98%20%ED%95%9C%EA%B3%84%EC%99%80%20%EB%A9%80%ED%8B%B0%20%EB%85%B8%EB%93%9C%ED%92%80.md) | AI 인프라 7장 |
| App of Apps 와 멀티테넌시 | 추천 | [App of Apps와 멀티테넌시](../07_devops/book/aic_ai-infra-claude/07-02.App%20of%20Apps%EC%99%80%20%EB%A9%80%ED%8B%B0%ED%85%8C%EB%84%8C%EC%8B%9C.md) | AI 인프라 7장 |
| 이벤트 드리븐과 분산 트레이싱 | 추천 | [Kafka·Tempo](../07_devops/book/aic_ai-infra-claude/08-01.Kafka%20%EC%9D%B4%EB%B2%A4%ED%8A%B8%20%EB%93%9C%EB%A6%AC%EB%B8%90%EA%B3%BC%20Tempo%20%EB%B6%84%EC%82%B0%20%ED%8A%B8%EB%A0%88%EC%9D%B4%EC%8B%B1.md) | AI 인프라 8장 |
| 행동 규칙 · 메모리 · 결정 기록 | 필수 | [Actions CI와 ArgoCD](../07_devops/book/aic_ai-infra-claude/03-02.%EA%B9%83%ED%97%88%EB%B8%8C%20%EC%95%A1%EC%85%98%20CI%EC%99%80%20ArgoCD%20%EC%97%B0%EA%B2%B0%20%E2%80%94%20%EB%B9%8C%EB%93%9C%EB%B6%80%ED%84%B0%20%EB%B0%B0%ED%8F%AC%EA%B9%8C%EC%A7%80.md) | AI 인프라 3~6장 |
| 위험 명령 가드레일 | 필수 | [CronJob·가드레일](../07_devops/book/aic_ai-infra-claude/08-02.CronJob%20%EB%B0%B0%EC%B9%98%20%EC%9E%90%EB%8F%99%ED%99%94%EC%99%80%20command-guardrails.md) | AI 인프라 8장 |
| 살아있는 운영 표준으로 굳히기 | 필수 | [GitAIOps 운영 표준](../07_devops/book/aic_ai-infra-claude/09-01.GitAIOps%20%E2%80%94%20%EC%82%B4%EC%95%84%EC%9E%88%EB%8A%94%20%EC%9A%B4%EC%98%81%20%ED%91%9C%EC%A4%80%EC%9D%98%20%ED%83%84%EC%83%9D.md) | AI 인프라 9장 |



## 7단계 · 평가와 가드레일

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 골든 데이터셋과 회귀 시험 | 필수 |  | AI Engineering 3장 |
| confidence 보정과 임계값 설계 — false positive 와 negative 의 교환 | 추천 | | |
| 무엇을 잴 것인가 | 필수 |  | AI Engineering 4장 |
| 심판 모델과 그 한계 | 추천 |  | AI Agents 9장 |
| 공개 벤치마크와 reward hacking — 점수가 오르는데 좋아지지 않을 때 | 선택 | | [SWE-bench](https://www.swebench.com/) |
| CI 게이트로 굳히기 | 필수 |  | |
| 주입 3종 — 프롬프트 · 도구 · 유출 | 필수 |  | AI Agents 12장 |
| 외부 데이터를 지시로 읽지 않기 | 필수 |  | AI Agents 12장 |
| 샌드박스와 최소 권한 | 필수 |  | AI Agents 12장 |
| 시크릿 가리기와 개인정보 마스킹 | 필수 |  | |
| 자동화 수준 나누기 — 조회는 자동 · 재시작은 승인 · DB 와 권한 변경은 엄격한 승인 | 추천 | | |
| 실행 안전장치 — allowlist · 사전 조건 검사 · dry-run · timeout · 실행 뒤 검증 · 실패 시 중단 | 추천 | | |
| 예산 한도와 속도 제한 | 추천 |  | |



## 8단계 · 운영

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| 에이전트 지표와 감사 로그 | 필수 |  | AI Agents 10장 |
| 과업당 비용과 병목 | 필수 |  | AI Agents 10장 |
| 모델 공급자 실패 구분 — 401 · 403 · 429 · 쿼터 · BYOK 키 만료와 교체 | 선택 | | |
| 개선 루프 | 추천 | | AI Agents 11장 |
| 사람과 에이전트의 협업 | 추천 | | AI Agents 13장 |
| 프로덕션 준비와 배포 | 추천 | | Introducing MLOps 5·6장 |
| 모니터링과 되먹임 | 추천 | | Introducing MLOps 7장 |
| 모델 거버넌스 | 추천 | | Introducing MLOps 8장 |
| 추론 서빙 비용 | 선택 | | AI Engineering 9장 |
| 아키텍처와 사용자 피드백 | 선택 | | AI Engineering 10장 |
| ChatOps — Slack 봇이 Prometheus · Loki · Tempo API 를 도구로 부르기 | 선택 | | |
| Runbook 자동화 — 반복 장애 대응을 절차로 굳히기 · 잘못 고른 Runbook 의 피해 | 선택 | | |
| AIOps — 이상 탐지 · 사건 상관 분석 | 선택 | | |
| 운영 에이전트 협업 — 경보 분석에서 수정 PR 까지 | 선택 | [당근 발표 정리](../_digest/devops/2026-10-10_당근_빌더_밋업_2026_인프라_발표_5편.md) | |
| LLM 관측(LLM Observability) — 모델 호출 층의 신호: 입력·출력 토큰 · TTFT · token throughput | 선택 |  | [GPU 지표 행](../06_observability/observability-keywords.md) |
| MLOps 의 모델 수명주기(Model Lifecycle) — Model Registry · Model Versioning 으로 서빙할 모델 판을 등록·구분 | 선택 |  |  |



## 9단계 · 모델 서빙 인프라

| 개념 | 우선순위 | 노트 | 책 |
|---|:---:|---|---|
| LLM 서빙과 웹 서비스의 차이 — GPU · VRAM · 가중치 로딩 · 토큰 단위 지표 | 추천 | [LLM 서빙 01-01](docs/llm-serving/01-01.LLM%20%EC%84%9C%EB%B9%99%C2%B7VRAM%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EA%B5%90%EC%B2%B4.md) | AI Engineering 9장 |
| 추론 두 단계 — prefill 과 decode · TTFT · TPOT | 추천 | [LLM 서빙 01-01](docs/llm-serving/01-01.LLM%20%EC%84%9C%EB%B9%99%C2%B7VRAM%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EA%B5%90%EC%B2%B4.md) | AI Engineering 9장 |
| KV Cache 와 PagedAttention | 추천 | [LLM 서빙 01-01](docs/llm-serving/01-01.LLM%20%EC%84%9C%EB%B9%99%C2%B7VRAM%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EA%B5%90%EC%B2%B4.md) | [vLLM 공식 문서](https://docs.vllm.ai/) |
| Continuous Batching — 처리량과 지연의 교환 | 추천 | | [vLLM 공식 문서](https://docs.vllm.ai/) |
| Tensor Parallelism · Pipeline Parallelism — 모델을 여러 GPU 에 나누기 | 선택 | [LLM 서빙 01-01](docs/llm-serving/01-01.LLM%20%EC%84%9C%EB%B9%99%C2%B7VRAM%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EA%B5%90%EC%B2%B4.md) | [vLLM 공식 문서](https://docs.vllm.ai/) |
| CUDA · NVIDIA Driver · CUDA Runtime 의 층 | 선택 | | |
| GPU 워크로드 확장 — 대기열과 GPU 지표로 KEDA · HPA, 노드는 Karpenter | 추천 | | [KEDA](https://keda.sh/docs/) |
| Kubernetes 위 모델 서빙 — vLLM 배포 · 가중치 캐시 · 긴 준비 시간 | 선택 | | [vLLM 공식 문서](https://docs.vllm.ai/) |
| Training 과 Inference 의 갈림 — 장시간 배치와 지속 요청 처리 · training throughput 대 TTFT · token throughput(초당 처리 토큰) | 선택 |  |  |
| Dynamic Batching — 서버가 추론 요청을 모아 batch 를 만드는 방식. Continuous Batching 과 같은 말이 아님 | 선택 |  | [Triton Batchers](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/batcher.html) |
| Quantization — 모델 정밀도를 낮춰 메모리 사용을 줄이는 교환 | 선택 | [LLM 서빙 01-01](docs/llm-serving/01-01.LLM%20%EC%84%9C%EB%B9%99%C2%B7VRAM%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EA%B5%90%EC%B2%B4.md) | [vLLM Quantization](https://docs.vllm.ai/en/latest/features/quantization/) |
| CUDA 프로그래밍 용어 — kernel(GPU 에서 실행하는 함수) · host memory 와 device memory · stream(비동기 작업의 순서 단위). 모델을 만드는 쪽에 가까워 용어까지만 | 선택 |  | [Programming Model](https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html) · [CUDA Streams](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/asynchronous-execution.html) |
| KServe — Kubernetes 위 모델 서빙(CNCF incubating, 확인 2026-11-30) | 선택 |  | [KServe](https://kserve.github.io/website/docs/intro) · [CNCF](https://www.cncf.io/projects/kserve/) |
| TensorRT-LLM · Triton Inference Server — NVIDIA 추론 도구. NVIDIA 는 Dynamo 를 Triton 의 후속으로 소개(확인 2026-11-30). 이 표의 서빙 정독 기준은 vLLM 이라 이름과 자리까지만 | 선택 |  | [TensorRT-LLM](https://nvidia.github.io/TensorRT-LLM/) · [Dynamo](https://developer.nvidia.com/dynamo) |
| ML Pipeline 과 Kubeflow — Kubernetes 위 컨테이너 기반 ML workflow(Kubeflow Pipelines) · Continuous Training · Continuous Inference(뜻은 미확인). CI 파이프라인과 다름. 모델을 만드는 쪽에 가까워 이름과 자리까지만 | 선택 |  | [Kubeflow Pipelines](https://www.kubeflow.org/docs/components/pipelines/overview/) |
| Ray — 분산 컴퓨팅. Ray Cluster(head·worker node) · task(비동기로 실행하는 함수) · actor(상태를 가진 worker). 모델 서빙 로드맵에서는 용어까지만 | 선택 |  | [Ray Core](https://docs.ray.io/en/latest/ray-core/key-concepts.html) · [Ray Cluster](https://docs.ray.io/en/latest/cluster/key-concepts.html) |



## 넣지 않은 것

> 다른 문서가 정본이거나 이 로드맵의 축과 다른 것들입니다.

| 대상 | 이유 |
|---|---|
| 사전학습 · 파인튜닝 · 데이터셋 구축 | 모델을 만드는 쪽입니다. AI Engineering 7·8장과 Build a LLM (From Scratch) 를 걸지 않았습니다 |
| 모델 아키텍처와 어텐션 내부 | 같은 이유입니다. 모델은 이 로드맵에서 고르고 부르는 대상입니다. AI Engineering 2장도 걸지 않았습니다 |
| 임베딩 모델 학습과 벡터 DB 운영 | 2단계는 검색을 쓰는 쪽만 봅니다. 벡터 DB 자체의 운영은 자료가 생기면 별도로 답니다 |
| 에이전트 제품의 화면 설계 | AI Agents 3·7장은 사용자 경험과 학습 루프 쪽입니다. 직무 축이 다릅니다 |
| 쿠버네티스 오브젝트와 내부 구조 | [Kubernetes 로드맵](../08_cloud/k8s-keywords.md)이 맡습니다. 6단계는 그 위에 배포 흐름을 얹는 자리입니다 |
| 지표 · 로그 · 트레이스의 일반 이론 | [관측 가능성 로드맵](../06_observability/observability-keywords.md)이 맡습니다. 8단계는 에이전트 고유 축만 봅니다 |
| MLOps 의 모델 개발 절차 | Introducing MLOps 4장과 9~11장 사례는 모델을 만드는 팀의 일입니다 |
| 학습 클러스터 — 분산 학습 스케줄링 | 모델을 만드는 쪽입니다. 추론 서빙 인프라는 9단계가, GPU 노드 자원은 [Kubernetes 로드맵](../08_cloud/k8s-keywords.md) 4단계가 맡습니다 |
| ML 플랫폼 — 피처 스토어 | 백엔드 키워드 목록이 백엔드 밖 심화로 따로 뺀 키워드 |
