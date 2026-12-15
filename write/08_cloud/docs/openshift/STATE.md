---
topic: openshift-ingress-tls-propagation
scope: stateful
level: 기본
last_verified: null
blocked_count: 0
next_lesson: "선행 0번(01-04 §1, §3) Phase 1 Q1 해결 질문부터 — 원인(중간 CA 누락·브라우저 캐시) 완료, 해결→비교→한 줄 설명 후 Q2(§3 HAProxy PEM)로 진행"
updated: 2026-12-04
---

# OpenShift TLS 학습 상태

## 미션 — 왜 이걸 배우는가
TLS 인증서 사슬, HAProxy 단일 PEM, 일반 쿠버네티스 Ingress TLS 갱신 원리를 연결한다. 최종 목표는 OpenShift 에서 Ingress TLS Secret 이 파생 Route 와 Router 로 전파되는 경로와 경계를 설명·진단하는 것이다.



## 현재 난이도 레벨
기본 — `kubernetes-in-action` 12장 Phase 4 완료 이력(2026-09-20)이 있어 Phase 0 을 생략한다.



## 막힌 지점
- Q1(`01-04` §1 신뢰 사슬·중간 CA 누락, 진행 중 — 미통과, Phase 1 중 판정 미공개):
  - 첫 예측: "인증서에 그 접속되는 클라이언트에 대한 서명이 브라우저에만 있어서 그런거 아닌가?" (해결·비교 미응답).
  - 판정: `잘못 알던 인과`(서버 인증서에 클라이언트 서명이 든다고 봄) + `몰랐던 사실`(루트·중간 CA 2계층, 중간 CA 공개키 누락, 브라우저 캐시).
  - 도움 여부: `도움받은 응답`(첫 "잘모르겠음" 뒤 A 개인키=A 공개키 전제 제공 → "중간 CA 공개키 없음" 스스로 도출).
  - 브라우저 편차: "내부에 미리 기본 탑재"로 추측 → 이전 다른 사이트 접속 시 저장(캐시)으로 보정.
  - 중단 지점: 원인 토론 완료. 해결 질문(전송 인증서 구성·순서)까지 던진 뒤 `cc-oke` 로 인계.



## 미해결 질문
- (아직 없음)



## 다음 레슨 후보 + 고른 이유
- 선행 0번: [01-04.SSL certificate chains·crt](../../../02_os/docs/proxy/01-04.SSL%20certificate%20chains·crt.md) (§1, §3) — TLS 사슬과 HAProxy PEM. 완료 시 큐 개별 행 추가.
- 선행 1번: [12-02.Ingress TLS·SNI](../../book/kubernetes-in-action/12-02.Ingress%20TLS·SNI.md) (§1, §2) — 기학습(`kia ch12`). 전제 1문항 확인, 기존 큐 유지.
- 선행 2번: [01-01.Ingress TLS·Secret 갱신](../kubernetes/networking/01-01.Ingress%20TLS·Secret%20갱신.md) (전체) — 일반 K8s 갱신 원리. 완료 시 큐 개별 행 추가.
- 도착점 3번: [01-01.Ingress·Route TLS 전파](./01-01.Ingress·Route%20TLS%20인증서%20전파.md) (전체) — OpenShift 고유 전파 경로. 완료 시 큐 개별 행 추가.



## 지금 다루지 않는 것
- `01-04` §2(Nginx)·§4(`openssl` 세부 옵션) — OpenShift Router 선행 범위 밖 · 다시 볼 조건: Nginx 설정이나 세부 진단이 필요할 때



## 볼 자료 (셋 이내)
- [OpenShift Docs — Certificates](https://docs.redhat.com/en/documentation/openshift_container_platform/latest/html/security_and_compliance/configuring-certificates) — 1차 · 지금: 인증서 구성 정본
- [OpenShift Docs — Ingress traffic](https://docs.redhat.com/en/documentation/openshift_container_platform/latest/html/networking/configuring-ingress-cluster-traffic) — 1차 · 지금: Router·Route 정본
- [route-controller-manager `ingress.go`](https://github.com/openshift/route-controller-manager/blob/main/pkg/route/ingress/ingress.go) — 1차 · 지금: Ingress→Route 복사 구현



## 물어볼 곳
- [openshift/router GitHub Issues](https://github.com/openshift/router/issues)



## 코칭 기록 (선택)
- 2026-12-04 · 조언 · overdue_reviews · 연체 12편(최장 88일)·재고 19·drift 1 · 학습자 답(그대로 감)
