---
title: 07_devops/docs/gitlab — GitLab 구조와 운영
tags: [moc, devops, gitlab]
status: draft
source:
  - https://docs.gitlab.com/development/architecture/
  - https://docs.gitlab.com/administration/reference_architectures/
related:
  - ../README.md
  - ../../devops-keywords.md
  - ../jenkins/03-04.GitLab 연동·이미지 등록 파이프라인 설계.md
updated: 2026-12-18
---

# GitLab 구조와 운영

---

> GitLab 의 내부 프로세스 구조와 요청 처리 경로, 인증, 연동, 운영 절차를 GitLab 19.8 공식 문서 기준으로 정리합니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다. 아직 쓰지 않은 편은 파일 링크 없이 주제만 적었습니다.

- 01 구조
  - [01-01 GitLab 구성 요소와 요청 경로](01-01.GitLab%20구성%20요소와%20요청%20경로.md)
  - 01-02 Linux 패키지 설정 적용(`gitlab.rb`·`reconfigure`·`from_file`): 아직 없음
- 02 인증
  - OIDC 로 외부 IdP 연결: 아직 없음
  - 세션 만료와 2단계 인증: 아직 없음
- 03 연동
  - Webhook 동작과 자동 비활성화: 아직 없음 (Jenkins 파이프라인과 겹치는 설계는 [jenkins/03-04](../jenkins/03-04.GitLab%20연동·이미지%20등록%20파이프라인%20설계.md) 참조)
- 04 운영
  - 버전 업그레이드 경로: 아직 없음
  - 백업과 복원: 아직 없음
