---
title: 02_os/docs/identity-access — 계정·신원과 접근 제어
tags: [moc, os, identity, access, ldap, sso, oidc, scim, ztna, pam, official-docs]
status: draft
related:
  - ../../os-keywords.md
  - ../../network-keywords.md
  - ../../README.md
  - ./01-01.OpenLDAP%C2%B7base%20DN%20%EC%84%A4%EA%B3%84.md
  - ./04-01.VPN%C2%B7%EC%A0%84%EC%9A%A9%EB%A7%9D%C2%B7ZTNA%20%EC%9B%90%EA%B2%A9%20%EC%A0%91%EA%B7%BC%20%ED%86%B5%EC%A0%9C.md
  - ./05-01.Bastion%C2%B7PAM%C2%B7JIT%20%EC%99%80%20VPC%20%EB%A7%9D%20%EB%B6%84%EB%A6%AC%20%ED%9A%A1%EC%A0%81%20%EC%9D%B4%EB%8F%99%20%EB%B0%A9%EC%96%B4.md
  - ../cmd/README.md
  - ../network/README.md
  - ../../project/lampson-lab/README.md
  - ../../book/ostep_operating-systems-three-easy-pieces/README.md
  - ../../book/cntd_computer-networking-top-down/08-04.%EB%A7%9D%20%EA%B3%84%EC%B8%B5%EC%97%90%20%ED%86%B5%EC%A7%B8%EB%A1%9C%20%EC%94%8C%EC%9A%B0%EA%B3%A0%20%EB%AC%B4%EC%84%A0%EC%97%90%20%EB%B6%99%EC%9E%85%EB%8B%88%EB%8B%A4.md
  - ../../../07_devops/docs/governance/README.md
  - ../../../08_cloud/docs/public-cloud/README.md
  - ../../../08_cloud/docs/kubernetes/README.md
  - ../../../08_cloud/book/kubernetes-up-and-running/14-01.RBAC%20%E2%80%94%20%EC%9D%B8%EA%B0%80%EB%A5%BC%20%EC%84%A4%EA%B3%84%ED%95%98%EA%B3%A0%20%EC%9A%B4%EC%98%81%ED%95%98%EB%8A%94%20%EB%B2%95.md
  - ../../../08_cloud/book/kubernetes-patterns/26-01.Access%20Control%20%E2%80%94%20RBAC%EC%9C%BC%EB%A1%9C%20%EB%88%84%EA%B0%80%20%EB%AC%B4%EC%97%87%EC%9D%84%20%ED%95%A0%20%EC%88%98%20%EC%9E%88%EB%8A%94%EC%A7%80.md
  - ../../../09_spring/docs/spring-security/README.md
updated: 2026-12-21
---

# docs/identity-access
---

> 신원·신뢰 기초, 디렉터리 서비스와 중앙 인증, OAuth 2.0·OIDC·인증 서버, 기업 SSO·SAML·SCIM 계정 수명주기, VPN·ZTNA 네트워크 접근 통제, 특권 접근 관리(PAM)·DB 접근 제어를 번호 묶음으로 정리합니다. RFC 와 1차 공식 문서를 중심으로 개념과 운영 경계를 정리합니다.

## 번호별 주제

> 장 번호별로 다루는 주제와 1차 공식 문서·RFC 축입니다.

- `00` 신원·신뢰와 접근 통제 모델
  - `identity` 와 `trust` 의 차이, 인증(Authentication)과 인가(Authorization)의 분리
  - 접근 통제 모델(DAC·MAC·RBAC·ABAC·Capability)과 정책 집행 경계(PEP·PDP, 게이트웨이의 거친 인가와 도메인 인가)
  - 사용자 신원(Human Identity)과 워크로드 신원(Workload Identity, SPIFFE·SVID)의 갈림, 제로 트러스트 전제
  - 1차 축: NIST SP 800-207(Zero Trust Architecture), NIST SP 800-63(Digital Identity Guidelines), SPIFFE Specification
- `01` 디렉터리 서비스와 중앙 인증 — 1편 작성 완료
  - LDAP DIT·`base DN`(`dc=`) 계층 구조와 도메인 변경 시 `base DN` 고정 전략([OpenLDAP·base DN 설계](./01-01.OpenLDAP%C2%B7base%20DN%20%EC%84%A4%EA%B3%84.md))
  - 리눅스 중앙 인증 — Kerberos 티켓(KDC·TGT·TGS)과 SSSD(`sssd`)·NSS/PAM 을 통한 원격 디렉터리 계정 연동
  - 중앙 디렉터리와 상위 SSO/IdP 브리지(Dex·Keycloak 등) 연동 경계
  - 1차 축: RFC 4512·4514(LDAP), OpenLDAP 2.6 Administrator's Guide, RFC 4120(Kerberos V5), SSSD Docs
- `02` OAuth 2.0·OIDC·JWT 와 인증 서버
  - OAuth 2.0 권한 위임(Authorization Code + PKCE·`state`·`nonce`·Client Credentials·Device Code·Token Introspection)과 OIDC 로그인(IdP·Relying Party·Discovery)
  - ID Token·Access Token·Refresh Token 의 역할 분리, 액세스 토큰을 로그인에 쓰는 의사 인증 안티패턴, Bearer 토큰 교체·폐기
  - JWT·JWS·JWKS 서명 검증(`iss`·`aud`·`exp`, ID Token 은 `nonce` 포함), 자체 호스팅 인증 서버(Ory Hydra·Ory Kratos·Keycloak·Dex)와 앞단 인증 대행(OAuth2 Proxy·API Gateway)
  - 로그인 공격 방어(credential stuffing·계정 잠금 DoS·IP+계정 복합 키·더미 해시)
  - 1차 축: RFC 6749·7636·7519·7662·9700, OpenID Connect Core 1.0, OWASP Authentication / Credential Stuffing Prevention Cheat Sheet, Ory·OAuth2 Proxy Docs
- `03` 기업 SSO·SAML 과 SCIM 계정 수명주기
  - OIDC(JSON·JWT)와 SAML 2.0(XML assertion) 비교 — 기업 SSO 에 SAML 이 남는 이유와 모바일·네이티브 앱 제약
  - SCIM 기반 계정 수명주기 — 입사·이동·퇴사에 맞춘 IdP→앱 계정 생성·변경·비활성화, SSO 로그인과 프로비저닝의 갈림
  - MFA·세션 관리·즉시 권한 회수와 정기 접근 검토의 경계(정기 검토 절차와 증적은 `07_devops/docs/governance/` 몫)
  - 1차 축: OASIS SAML 2.0 Technical Overview, RFC 7643·7644(SCIM Core Schema·Protocol), NIST SP 800-63B
- `04` 네트워크 접근 통제 — VPN 과 ZTNA — 1편 작성 완료
  - 경계 기반 VPN(IPsec·GRE, site-to-site 대 remote-access)의 신뢰 모델과 내부망 과노출 한계([VPN·전용망·ZTNA 원격 접근 통제](./04-01.VPN%C2%B7%EC%A0%84%EC%9A%A9%EB%A7%9D%C2%B7ZTNA%20%EC%9B%90%EA%B2%A9%20%EC%A0%91%EA%B7%BC%20%ED%86%B5%EC%A0%9C.md))
  - ZTNA(Zero Trust Network Access)와 VPN 의 갈림 — 신원·단말 기반 앱 단위 접근, SSE·SASE 계층 구조(Cloudflare Access·Twingate 등)
  - IPsec·VPN 암호 기초는 [컴퓨터 네트워킹 08-04](../../book/cntd_computer-networking-top-down/08-04.%EB%A7%9D%20%EA%B3%84%EC%B8%B5%EC%97%90%20%ED%86%B5%EC%A7%B8%EB%A1%9C%20%EC%94%8C%EC%9A%B0%EA%B3%A0%20%EB%AC%B4%EC%84%A0%EC%97%90%20%EB%B6%99%EC%9E%85%EB%8B%88%EB%8B%A4.md) 가 정본이고, `02_os/docs/network/` 는 터널 기초 후보 자리입니다. 여기서는 접근 통제 아키텍처에 집중합니다.
  - 1차 축: NIST SP 800-207, RFC 4301(IPsec Architecture), Cloudflare Zero Trust / ZTNA Docs
- `05` 특권 접근 관리(PAM)·JIT 와 DB 접근 제어 — 1편 작성 완료
  - 특권 접근 관리(PAM)와 상시 고정 권한의 위험 — 저스트 인 타임(JIT) 임시 권한 승인·만료, Bastion 과 단명 SSH 인증서([Bastion·PAM·JIT 와 VPC 망 분리 횡적 이동 방어](./05-01.Bastion%C2%B7PAM%C2%B7JIT%20%EC%99%80%20VPC%20%EB%A7%9D%20%EB%B6%84%EB%A6%AC%20%ED%9A%A1%EC%A0%81%20%EC%9D%B4%EB%8F%99%20%EB%B0%A9%EC%96%B4.md) · `project/lampson-lab/` 참조 구현 연계)
  - 세션 레코딩과 명령·쿼리 감사 — 서버 SSH 세션 녹화와 DB 접근 제어 프록시(QueryPie 등)의 쿼리 감사·마스킹·차단 흐름
  - 클라우드 IAM·STS 설정은 `08_cloud/docs/public-cloud/`, 감사 로그 보존과 심사 증적 체계는 `07_devops/docs/governance/` 와 경계를 나눕니다.
  - 1차 축: NIST SP 800-53(AC·AU 통제군), OpenSSH Certificates Spec, OWASP Authorization Cheat Sheet



## 상위·이웃·활용처

> 이 폴더와 이어지는 로드맵, 상위 색인, 이웃 정본입니다.

- 통합 경로: [OS 학습 로드맵](../../os-keywords.md) — 5단계 중앙 인증·특권 접근 키워드, [네트워크 학습 로드맵](../../network-keywords.md) — 5단계 VPN·ZTNA 와 7단계 신원·OAuth2·OIDC·SAML·SCIM 키워드
- 상위: [02_os/ MOC](../../README.md)
- 이웃(호스트 명령·권한): [02_os/docs/cmd/](../cmd/README.md) — 파일 권한·ACL 명령 시트(`perm` 분류, 계정 명령은 후보)
- 이웃(TLS·PKI·신뢰 저장소): [02_os/docs/network/](../network/README.md) — TLS 1.2·1.3 과 사설 Root CA·신뢰 저장소 배포 정본
- 이웃(단명 SSH 인증서 참조 구현): [02_os/project/lampson-lab/](../../project/lampson-lab/README.md) — SPIRE 워크로드 신원·step-ca 단명 SSH 인증서·sshd 호스트 매핑 실습 정독
- 이웃(OS 접근 통제 이론): [OSTEP 정독본](../../book/ostep_operating-systems-three-easy-pieces/README.md) — 주체·객체·ACL·Capability·DAC/MAC/RBAC 기초 이론(43장)
- 이웃(정기 검토·감사 증적): [07_devops/docs/governance/](../../../07_devops/docs/governance/README.md) — 접근 권한 정기 검토 절차, ISMS·ISO 27001 통제와 감사 증적을 맡는 자리(해당 편 미작성)
- 이웃(클라우드 IAM 설정): [08_cloud/docs/public-cloud/](../../../08_cloud/docs/public-cloud/README.md) — AWS IAM 정책·역할·STS AssumeRole 등 공급자별 IAM 설정을 맡는 자리(본문 미작성)
- 활용처(클러스터 인증·RBAC): [08_cloud/docs/kubernetes/](../../../08_cloud/docs/kubernetes/README.md) — kubeconfig·TLS 와 API 접근 보안(RBAC 정본은 [Kubernetes Up and Running 14-01](../../../08_cloud/book/kubernetes-up-and-running/14-01.RBAC%20%E2%80%94%20%EC%9D%B8%EA%B0%80%EB%A5%BC%20%EC%84%A4%EA%B3%84%ED%95%98%EA%B3%A0%20%EC%9A%B4%EC%98%81%ED%95%98%EB%8A%94%20%EB%B2%95.md)·[Kubernetes Patterns 26-01](../../../08_cloud/book/kubernetes-patterns/26-01.Access%20Control%20%E2%80%94%20RBAC%EC%9C%BC%EB%A1%9C%20%EB%88%84%EA%B0%80%20%EB%AC%B4%EC%97%87%EC%9D%84%20%ED%95%A0%20%EC%88%98%20%EC%9E%88%EB%8A%94%EC%A7%80.md))
- 활용처(앱 인증·인가 구현): [09_spring/docs/spring-security/](../../../09_spring/docs/spring-security/README.md) — Spring Security 필터 체인·세션·CSRF·로그인 실패 응답과 프록시 신뢰 경계
