---
title: 06_observability/docs/incident-management — 장애 관리
tags: [moc, observability, incident-management, runbook, postmortem]
status: draft
related:
  - ../../README.md
  - ../../observability-keywords.md
  - ../../../troubleshooting/README.md
updated: 2026-12-01
---

# 06_observability/docs/incident-management — 장애 관리

---

> 알림이 울린 뒤에 누가 무엇을 판단하고, 그 기록을 어떻게 후속 조치로 닫는지 배울 자리입니다. 본문 문서는 아직 없고, 지금은 쓸 주제만 정해 두었습니다.

## 범위와 경계

> 이 폴더는 일반적인 장애 대응 절차와 양식을 맡습니다. 인접 주제는 아래 표의 자리에 둡니다.

탐지·대응·복구·회고의 전 주기(온콜·런북·SOP·포스트모템)를 맡습니다. 여기서 SOP 는 표준 운영 절차, 런북은 알림 하나를 따라 할 수 있게 적은 작업 절차, 포스트모템은 장애가 끝난 뒤의 검토 기록을 말합니다.

| 맡지 않는 것 | 맡는 자리 |
|---|---|
| 알림 룰과 SLO 이론 | [`01_Foundations/`](../../01_Foundations/) 에 두고 여기서는 링크합니다 |
| 변경 관리(등급·승인·사후 확인) | [`07_devops/docs/governance/`](../../../07_devops/docs/governance/README.md) 가 맡습니다 |
| 개별 장애 사례 | 최상위 [`troubleshooting/`](../../../troubleshooting/README.md) 에 둡니다 |
| 런북 자동화 | [`10_AI/`](../../../10_AI/README.md) 몫이며 런북 작성법은 다시 쓰지 않습니다 |
| 사내 사례와 사내 양식 | 넣지 않고 일반 양식만 씁니다 |



## 쓸 문서

> 세 편 모두 아직 파일이 없습니다. 근거 열은 각 질문이 나온 채용공고 조사의 갈래입니다.

| 파일명(아직 없음) | 다루는 질문 | 근거가 된 채용공고 갈래 |
|---|---|---|
| `01-01.장애 대응 SOP.md` | 탐지부터 종료까지 무엇을 어떤 순서로 판단하고 어떤 양식으로 보고하는가 | 온프레미스 인프라, 서비스 인프라 운영 |
| `01-02.런북.md` | 알림 하나를 어떻게 따라 할 수 있는 절차로 바꾸는가 | 온프레미스 인프라, 서비스 인프라 운영 |
| `01-03.포스트모템.md` | 사고 기록을 어떻게 후속 조치로 닫는가 | 온프레미스 인프라, 플랫폼·SRE, 서비스 인프라 운영 |



## 읽는 순서

> 세 편은 앞 편을 전제로 읽는 연재라 번호를 붙입니다.

`01-01.장애 대응 SOP.md` → `01-02.런북.md` → `01-03.포스트모템.md`
