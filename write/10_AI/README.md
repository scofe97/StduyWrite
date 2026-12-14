---
title: 10_AI MOC
tags: [moc, ai, llm]
status: final
related:
  - roadmap.md
updated: 2026-12-14
---

# 10_AI

> AI 모델과 도구를 다루는 카테고리입니다. LLM 모델 릴리스 정리, 에이전트 도구, 프롬프트 설계 같은 주제를 모읍니다.



## 경계 기준

특정 프레임워크에 종속된 AI 활용(예: Spring AI, LangChain4j 연동)은 해당 언어나 프레임워크 카테고리로 보냅니다. 모델 자체의 특성·릴리스·API와 모델 독립적인 에이전트 도구만 여기에 둡니다. Claude Code 같은 CLI 도구도 *모델 능력·API 동작* 축에서 다루고 설치·키맵 수준의 설정은 다루지 않습니다.



## 키워드

### ai-keywords.md

키워드 파일: [ai-keywords.md](ai-keywords.md)

| 묶음 | 다룬 문서 | 빈 필수 키워드 |
|---|---|---|
| 1단계 · 모델을 도구로 쓰기 | 0편 | 모델 종류와 선택 기준 · 추론 노력과 사고 깊이 조절 · 구조화 출력과 JSON Schema · 토큰 넷 · 비용과 지연의 셈법 |
| 2단계 · 프롬프트와 컨텍스트 | 0편 | 지시 3계층 · 출력 형식과 예시 설계 · 컨텍스트 윈도우 구성 · 압축 · 우선순위 · 축출 · 프롬프트 캐싱과 접두 일치 |
| 3단계 · 도구 연결과 MCP | 2편 | 도구 호출과 도구 스키마 · 도구 표면 설계 · 결과 압축과 오류 · 재시도 · MCP 삼자 · Tools · Resources · Prompts · 읽기 전용과 쓰기의 분리 |
| 4단계 · 하네스와 에이전트 | 0편 | 에이전트 루프의 뼈대 · 워크플로우로 고정할 자리 · 상태 · 메모리 · 중단과 재개 · 오케스트레이션 패턴 · 사람이 끼는 지점 · 완료 검증과 루브릭 |
| 5단계 · AI 개발 환경 | 0편 | 에이전틱 개발이 바꾼 것 · 행동 규칙 · 스킬 · 훅 · 권한과 신뢰 경계 · 거짓 성공과 개입 신호 |
| 6단계 · GitAIOps — 인프라를 AI 와 짓기 | 0편 | — |
| 7단계 · 평가와 가드레일 | 0편 | 골든 데이터셋과 회귀 시험 · 무엇을 잴 것인가 · CI 게이트로 굳히기 · 주입 3종 · 외부 데이터를 지시로 읽지 않기 · 샌드박스와 최소 권한 · 시크릿 가리기와 개인정보 마스킹 |
| 8단계 · 운영 | 0편 | 에이전트 지표와 감사 로그 · 과업당 비용과 병목 |
| 9단계 · 모델 서빙 인프라 | 1편 | — |

개념편을 `docs/` 에 다시 쓰는 중이라 1~8단계 노트 칸이 대부분 비어 있습니다. 새 문서를 쓰면 그 행의 노트 칸에 겁니다.



## 하위 폴더·문서 목록

읽는 순서는 [AI 학습 로드맵](ai-keywords.md)이 정합니다. DevOps 직무 축으로 아홉 단계를 세웠고, 모델을 만드는 쪽(사전학습·파인튜닝·데이터셋 구축)은 로드맵의 대상이 아닙니다.

| 폴더 | 편수 | 다루는 범위 |
|------|------|------------|
| [`docs/claude-code/`](docs/claude-code/) | 12편 | Claude Code 기능 노트 — CLI 옵션 실측과 슬래시 명령·메모리·스킬·서브에이전트·MCP·훅·플러그인·체크포인트·권한·세션·설정 |
| [`docs/herdr/`](docs/herdr/) | 5편 | herdr CLI·단축키·reviewr 플러그인 사용법과 내 설정·세션 운영 규칙 |
| [`docs/agent-skills/`](docs/agent-skills/) | 1편 | gosuda/dalcom-skills 로 본 스킬 저장소 설계 — 저작물·생성물 분리, 검사 규칙 자체 시험, 공개 저장소 여섯 곳 비교 |
| [`docs/llm-serving/`](docs/llm-serving/) | 1편 | 온프레미스 LLM 서빙 기초 — VRAM 3요소 산정, 추론 두 단계와 지표, GPU 세대 교체 드리프트, 폐쇄망 모델·엔진·파서 교체 |
| [`project/flats/`](project/flats/) | 23편 + 인덱스 | gosuda/flats(v0.11.0) 학습 시리즈. 불변 artifact·content hash·SQLite WAL, WebAssembly/QuickJS 샌드박스, 오버레이 네트워크 노출, MCP 승인 모델, serve 조립·백업, 코드 리뷰까지 설치본 기준으로 따라갑니다. [portal-tunnel 시리즈](../02_os/project/portal-tunnel/README.md)와 상호 링크 |

카테고리 바로 아래 있던 개념편 열한 편(`01-01`, `02-01`~`02-10`)은 옛 구조의 초안이라 [`_archive/10_AI/`](../_archive/10_AI/README.md) 로 옮겼습니다. 정본이 아니므로 키워드 표의 노트 칸에서도 뺐습니다.



## 예정 주제 — docs 재구성

> 개념 정본은 `docs/` 에 둡니다. 키워드 표의 단계마다 폴더 하나를 잡았습니다.

폴더는 첫 문서를 쓸 때 만들고, 옛 개념편은 재료로만 읽습니다. 옛 글을 옮겨 적지 않고 공식 문서와 다시 맞춰 봅니다.

| 자리 | 넣을 문서 | 키워드 | 재료가 되는 옛 글 |
|---|---|---|---|
| `docs/model/` | 모델 종류와 선택, 추론 노력, 구조화 출력, 토큰과 비용, 모델 교체와 폴백, 벤더별 모델 비교 | 1단계 | 01-01 · 02-01 |
| `docs/prompt-context/` | 지시 3계층, 출력 형식, 컨텍스트 윈도우와 압축, 프롬프트 캐싱, RAG 심화(문서 추출 · 권한 기반 검색 · 근거 추적 · 긴 문서 MapReduce) | 2단계 | 02-03 · 02-06 · 02-07 · 02-08 |
| `docs/tool-mcp/` | 도구 호출과 스키마, 결과 압축과 재시도, MCP 삼자, 읽기와 쓰기의 분리 | 3단계 | 02-04 |
| `docs/agent/` | 에이전트 루프, 워크플로우로 고정할 자리, 상태와 메모리, 오케스트레이션, 완료 검증, Agentic RAG(재탐색·자기 교정) | 4단계 | 02-02 · 02-05 |
| `docs/claude-code/`·`docs/herdr/` (있음) | 에이전틱 개발 도구 노트를 이어서 씁니다 | 5단계 | — |
| `docs/eval-guardrail/` | 골든 데이터셋, 심판 모델, 주입 3종, 샌드박스, 자동화 수준 나누기와 실행 안전장치 | 7단계 | 02-09 · 02-10 |
| `docs/aiops/` | ChatOps 봇, Runbook 자동화, 이상 탐지와 사건 상관 분석 | 8단계 새 행 | — |
| `docs/llm-serving/` (있음) | vLLM 공식 문서 정독을 이어 갑니다. 추론 두 단계와 TTFT·TPOT → KV Cache·PagedAttention → Continuous Batching → 병렬화 → Kubernetes 배포와 확장, 온프레미스 LLM 서버 사양 산정(GPU·VRAM 사이징) | 9단계 | — |
| `book/{슬러그}/` | 키워드 표 책 열이 가리키는 《AI Engineering》·《AI Agents》를 정독하면 책마다 한 폴더 | 1~9단계 | — |
| `project/incident-bot/` | Slack 에서 물으면 Prometheus·Loki·Tempo 를 조회해 원인 후보를 내고, 실행은 승인을 받는 봇의 실습 기록. 코드는 `~/study/runners-lab/ai/` 아래에 두고 이름은 `study-lab` 스킬로 정합니다 | 7·8단계 | — |
| `project/vllm-lab/` | vLLM 을 Kubernetes 에 올려 지표로 확장해 보는 실습 기록. GPU 노드가 있는 환경이 필요합니다 | 9단계 | — |

경계는 이렇습니다.

- GPU 노드 자원과 스케줄링: [`08_cloud/`](../08_cloud/README.md)
- GPU 지표 수집(DCGM Exporter): [`06_observability/`](../06_observability/README.md)
- Crossplane·Backstage 같은 플랫폼 도구: [`07_devops/`](../07_devops/README.md)
