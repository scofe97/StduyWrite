---
title: OpenLDAP·base DN 설계
tags: [ldap, openldap, identity, dn, directory, kubernetes, helm]
status: draft
source:
  - https://www.rfc-editor.org/rfc/rfc4512
  - https://www.rfc-editor.org/rfc/rfc4514
  - https://www.openldap.org/doc/admin26/
related:
  - ../../README.md
  - ../../../07_devops/book/argocd-up-and-running/06-01.Argo%20CD%20%EC%82%AC%EC%9A%A9%EC%9E%90%EC%99%80%20%EC%9D%B8%EC%A6%9D%20%E2%80%94%20admin%C2%B7%EB%A1%9C%EC%BB%AC%20%EC%82%AC%EC%9A%A9%EC%9E%90%C2%B7%ED%86%A0%ED%81%B0%EA%B3%BC%20SSO.md
  - ../../../06_observability/book/dgos_opensearch/12-01.%EB%B3%B4%EC%95%88%20%E2%80%94%20%EC%9D%B8%EC%A6%9D%C2%B7%EC%9D%B8%EA%B0%80%C2%B7FGAC%C2%B7%EB%A9%80%ED%8B%B0%ED%85%8C%EB%84%8C%EC%8B%9C.md
updated: 2026-12-04
---

# OpenLDAP·base DN 설계

---

> LDAP 디렉터리 트리의 기준점인 `base DN` 이 어떻게 구성되는지 이해하고, Kubernetes 환경에서 도메인을 바꿀 때 `base DN` 이 함께 바뀌어 기존 계정 조회가 깨지는 문제를 예방합니다.

## 학습 목표와 범위

> OpenLDAP 의 계층형 식별자(`DN`) 구조와 도메인 변경 시 운영 주의점을 설명할 수 있습니다.

1. LDAP 의 트리 구조인 DIT 와 고유 이름 `DN`, 도메인 조각 `dc` 의 관계를 설명할 수 있습니다.
2. Helm 차트가 서비스 도메인에서 `base DN` 을 자동 파생할 때 도메인 변경이 왜 로그인 실패를 부르는지 설명할 수 있습니다.
3. 도메인을 변경하면서 기존 LDAP 데이터를 유지하기 위한 `base DN` 고정 전략을 적용할 수 있습니다.

이 문서는 RFC 4512·4514 와 OpenLDAP 2.6 관리자 가이드를 바탕으로 `base DN` 운영 함정만 다룹니다. OIDC·SAML 브리지(Dex 등) 연동은 [Argo CD 사용자와 인증](../../../07_devops/book/argocd-up-and-running/06-01.Argo%20CD%20%EC%82%AC%EC%9A%A9%EC%9E%90%EC%99%80%20%EC%9D%B8%EC%A6%9D%20%E2%80%94%20admin%C2%B7%EB%A1%9C%EC%BB%AC%20%EC%82%AC%EC%9A%A9%EC%9E%90%C2%B7%ED%86%A0%ED%81%B0%EA%B3%BC%20SSO.md)을 참고합니다.



## 1. LDAP 디렉터리와 base DN

> LDAP 는 계정과 그룹을 관계형 테이블이 아니라 트리(DIT)로 저장하며, 모든 엔트리는 루트에서 내려오는 고유 경로인 DN 으로 식별합니다.

GitLab·Jenkins·Argo CD 마다 계정을 따로 만들면 퇴사자 회수와 비밀번호 관리가 도구 수만큼 불어납니다. **LDAP** 은 Lightweight Directory Access Protocol 의 약자입니다. 계정·그룹 속성을 중앙 디렉터리 한 곳에 두고 여러 서비스가 바인드와 검색으로 공유하는 프로토콜입니다[^rfc4512].

LDAP 안의 모든 항목은 **DIT** 라는 계층 트리에 놓입니다. DIT 는 Directory Information Tree 의 약자입니다. 각 항목의 고유 주소가 **DN**(Distinguished Name)이며, 잎 노드에서 루트 방향으로 쉼표로 이어 씁니다[^rfc4514].

```bash
# DN 구조 예시 (잎 노드 → 조직 단위 → base DN)
# cn=alice,ou=people,dc=dev,dc=example,dc=local
```

| 속성 약어 | 정식 이름 | 역할 |
|---|---|---|
| `dc` | Domain Component | DNS 도메인의 점(`.`)으로 나뉜 조각 하나 |
| `ou` | Organizational Unit | 사용자(`people`)·그룹(`groups`) 같은 논리 하위 묶음 |
| `cn` | Common Name | 사용자나 그룹의 개별 이름 |
| `uid` | User ID | 로그인 식별자로 자주 쓰는 사용자 ID |

트리의 가장 위쪽 기준 경로가 **base DN**(OpenLDAP 환경변수에서 보통 `LDAP_ROOT`)입니다. 관리자 계정(`cn=admin,<base DN>`)과 모든 사용자·그룹 엔트리는 이 `base DN` 아래에 저장됩니다[^openldap-doc].



## 2. 도메인 변경과 base DN 불일치

> 서비스 접속 도메인에서 `base DN` 을 자동 생성하는 차트 설정은 도메인을 바꾸는 순간 저장된 데이터 트리와 서버 설정의 `base DN` 을 어긋나게 만듭니다.

Helm 차트로 OpenLDAP 을 올릴 때 `ldapDomain: openldap.{{ .Values.global.domain }}` 으로 두는 구성이 흔합니다. 차트 헬퍼는 점(`.`)을 기준으로 문자열을 쪼개 `dc=` 형식으로 바꿉니다.

- 초기 도메인 `dev.example.local` → `LDAP_ROOT` = `dc=openldap,dc=dev,dc=example,dc=local`
- 변경 도메인 `prod.example.local` → `LDAP_ROOT` = `dc=openldap,dc=prod,dc=example,dc=local`

문제는 영속 볼륨(PVC) 안의 OpenLDAP 데이터베이스(LMDB)입니다. PVC 에 이미 저장된 엔트리와 관리자 계정은 예전 접미사(`dc=dev,...`)로 기록되어 있습니다.

설정 파일과 ConfigMap 의 `LDAP_ROOT` 만 새 접미사(`dc=prod,...`)로 바뀌어 재배포되면 두 가지 장애가 생깁니다.

1. 관리자 바인드 DN 이 `cn=admin,dc=openldap,dc=prod,...` 로 바뀌어 기존 데이터베이스의 관리자 계정으로 로그인할 수 없습니다.
2. 연계된 서비스들이 새 `base DN` 으로 검색을 보내면 기존 `dc=dev,...` 트리의 사용자를 한 명도 찾지 못합니다.



## 3. base DN 고정과 변경 전략

> 접속용 웹 도메인(`ldap.도메인`, `phpldapadmin.도메인`)과 디렉터리 내부의 `base DN` 은 목적이 다르므로 서로 분리해 고정해야 합니다.

`base DN` 은 네트워크 주소가 아니라 디렉터리 데이터의 논리 루트 이름입니다. 접속 도메인이 스테이징에서 운영으로 바뀌더라도 디렉터리 트리 이름을 함께 바꿀 이유는 없습니다.

| 구분 | 역할 | 도메인 변경 시 처리 |
|---|---|---|
| 접속 호스트 (`ldap.`, `phpldapadmin.`) | VirtualService·Ingress 라우팅과 TLS 인증서 대상 | 새 도메인(`global.domain`)을 따름 |
| `base DN` (`ldapDomain` / `LDAP_ROOT`) | 데이터베이스 내부 트리와 바인드 DN 접미사 | 기존 DN 문자열로 명시 고정 |

이미 데이터가 쌓인 클러스터의 도메인을 바꿀 때는 `ldapDomain` 에 도메인 템플릿 대신 기존 `dc=` 문자열을 직접 적어 고정합니다. 예시는 `"dc=openldap,dc=dev,dc=example,dc=local"` 입니다.

신규 클러스터를 처음 설계한다면 환경 이름(`dev`, `edu`)이 빠진 중립 도메인(`dc=example,dc=internal`)으로 `base DN` 을 고정합니다. 그러면 이후 환경 전환에도 안전합니다. 변경 뒤에는 ConfigMap 의 `LDAP_ROOT` 값이 기존과 같은지 확인합니다.

```bash
# 재배포 뒤 OpenLDAP ConfigMap 의 LDAP_ROOT 가 유지됐는지 확인합니다
kubectl -n <namespace> get cm openldap-env -o jsonpath='{.data.LDAP_ROOT}{"\n"}'
```



## 4. 관련 실습

> 별도 실습 저장소 코드 없이 배포 전 `helmfile diff` 로 `LDAP_ROOT` 유지 여부를 확인해 DN 어긋남을 검증합니다.

이 문서는 RFC 4512·4514 와 OpenLDAP 디렉터리 모델의 운영 원칙을 정리한 개념 노트입니다. 배포 전 `helm template` 이나 `helmfile diff` 로 `openldap-env` ConfigMap 의 `LDAP_ROOT` 변경 여부를 먼저 대조합니다.



## 관련 문서

- [02_os MOC](../../README.md) — OS 공통 기반 및 계정·접근 카테고리 지도
- [Argo CD 사용자와 인증](../../../07_devops/book/argocd-up-and-running/06-01.Argo%20CD%20%EC%82%AC%EC%9A%A9%EC%9E%90%EC%99%80%20%EC%9D%B8%EC%A6%9D%20%E2%80%94%20admin%C2%B7%EB%A1%9C%EC%BB%AC%20%EC%82%AC%EC%9A%A9%EC%9E%90%C2%B7%ED%86%A0%ED%81%B0%EA%B3%BC%20SSO.md) — Dex 커넥터를 통한 LDAP 연동 구조
- [OpenSearch 보안 — 인증·인가·FGAC·멀티테넌시](../../../06_observability/book/dgos_opensearch/12-01.%EB%B3%B4%EC%95%88%20%E2%80%94%20%EC%9D%B8%EC%A6%9D%C2%B7%EC%9D%B8%EA%B0%80%C2%B7FGAC%C2%B7%EB%A9%80%ED%8B%B0%ED%85%8C%EB%84%8C%EC%8B%9C.md) — LDAP 그룹과 backend role 매핑



## 참고 자료

[^rfc4512]: IETF RFC 4512 — Lightweight Directory Access Protocol (LDAP): Directory Information Models. DIT 와 엔트리·속성 모델을 정의합니다. <https://www.rfc-editor.org/rfc/rfc4512> (2026-12-04 조회)
[^rfc4514]: IETF RFC 4514 — Lightweight Directory Access Protocol (LDAP): String Representation of Distinguished Names. DN 문자열 표기 규약을 정의합니다. <https://www.rfc-editor.org/rfc/rfc4514> (2026-12-04 조회)
[^openldap-doc]: OpenLDAP Software 2.6 Administrator's Guide. suffix(`base DN`)와 `rootdn`·LMDB 데이터베이스 구성을 설명합니다. <https://www.openldap.org/doc/admin26/> (2026-12-04 조회)
