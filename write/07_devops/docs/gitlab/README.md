---
title: 07_devops/docs/gitlab — GitLab 구조와 운영
tags: [moc, devops, gitlab]
status: draft
source:
  - https://docs.gitlab.com/development/architecture/
  - https://docs.gitlab.com/administration/reference_architectures/
  - https://docs.gitlab.com/administration/auth/oidc/
  - https://docs.gitlab.com/update/upgrade_paths/
  - https://docs.gitlab.com/administration/backup_restore/
  - https://docs.gitlab.com/update/docker/
  - https://docs.gitlab.com/charts/installation/upgrade/
  - https://docs.gitlab.com/administration/object_storage/
  - https://docs.gitlab.com/user/group/import/direct_transfer_migrations/
related:
  - ../README.md
  - ../../devops-keywords.md
  - ../jenkins/03-04.GitLab 연동·이미지 등록 파이프라인 설계.md
  - ../../../02_os/docs/identity-access/README.md
  - ../../../02_os/docs/network/README.md
updated: 2026-12-22
---

# GitLab 구조와 운영

---

> GitLab 의 내부 프로세스 구조와 요청 처리 경로, 인증, 연동, 운영 절차(업그레이드·롤백·백업·복원·이관)를 GitLab 19.8 공식 문서 기준으로 정리합니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다. 아직 쓰지 않은 편은 파일 링크 없이 주제만 적었습니다.

- 01 구조
  - [01-01 GitLab 구성 요소와 요청 경로](01-01.GitLab%20구성%20요소와%20요청%20경로.md)
  - 01-02 Linux 패키지(Omnibus) 구조와 설정 적용(`gitlab.rb`·`reconfigure`·`from_file`·`runit`·`logrotate`·`/etc/gitlab/trusted-certs/`·Docker/Helm 설정 차이): 아직 없음
  - 01-03 확장 구성 요소(Registry·Runner·Pages·KAS·MailRoom·검색·Geo): 아직 없음
  - 01-04 HA 분리 구성과 관측 계층(Praefect·Patroni·PgBouncer·Redis Sentinel·Consul·Exporter): 아직 없음
- 02 인증
  - 02-01 OIDC(OmniAuth) 외부 IdP·인증 브로커 연동: 아직 없음
    - 콜백·브로커 경계·Discovery/JWKS·폐쇄망 사설 CA·다단 리버스 프록시 신뢰·쿠키/JWT 버퍼
    - OIDC 일반론은 [identity-access](../../../02_os/docs/identity-access/README.md), TLS·CA 배포 일반론은 [network](../../../02_os/docs/network/README.md) 참조
  - 02-02 세션 만료·2단계 인증과 비상 로그인(Redis `session_expire_delay`·다계층 Idle Timeout 정합·강제 로그아웃 SSO 단절·2FA·로컬 비상 로그인): 아직 없음
- 03 연동
  - 03-01 Webhook 동작과 자동 비활성화: 아직 없음 (Jenkins 파이프라인과 겹치는 설계는 [jenkins/03-04](../jenkins/03-04.GitLab%20연동·이미지%20등록%20파이프라인%20설계.md) 참조)
- 04 운영
  - [04-01 버전 업그레이드 경로와 롤백 전략](04-01.버전%20업그레이드%20경로·롤백%20전략.md)
  - [04-02 GitLab 백업과 복원](04-02.백업·복원.md)
  - [04-03 GitLab 데이터 이관](04-03.데이터%20이관.md)
