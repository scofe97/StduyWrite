---
title: CKS Study Guide — 정독 인덱스
tags: [moc, study-index, book, cks, kubernetes-security, cluster-hardening, certification]
status: draft
source:
  - 《Certified Kubernetes Security Specialist (CKS) Study Guide》(Benjamin Muschko, O'Reilly, 2023, ISBN 978-1098132972) — 1판 (2판 존재는 확인 안 됨)
  - 챕터 PDF 폴더 — GoogleDrive/내 드라이브/book/Certified Kubernetes Security Specialist (CKS) Study Guide/ (7개 장 + 부록)
  - https://lovereading.co.uk/book/9781098132972/isbn/Certified-Kubernetes-Security-Specialist-CKS-Study-Guide-by-Benjamin-Muschko.html  # 저자·출판사·ISBN·출판일 2023-06-23 확인 (2026-11-05 조회)
  - https://www.cncf.io/blog/2023/02/01/kubernetes-and-cloud-security-associate-kcsa-certification-coming-in-q3-2023/  # KCSA 발표 2023-02-01, 정식 출시는 2023 3분기 예고 (2026-11-05 조회)
  - https://training.linuxfoundation.org/blog/kubernetes-and-cloud-native-security-associate-kcsa-launches/  # KCSA 출시 보도자료 2024-02-27 (2026-11-05 조회)
related:
  - ../container-security/README.md
  - ../kubernetes-in-action/README.md
  - ../kubernetes-up-and-running/README.md
  - ../../k8s-keywords.md
  - ../../README.md
learning:
  topic: cks-study-guide
  scope: durable
  level: 입문
  last_verified: 2026-12-24
  blocked_count: 2
  next_lesson: "다음 세션 첫머리 02-02 지연 검증 2문항(오늘 막힌 축) → 03-01 Phase 1 예측→채점 진행 (ZPD 입문 — 선행 보완 전제: NetworkPolicy ipBlock+셀렉터 별도 - to: OR 분리·namespaceSelector {} 의미·TLS 클라이언트 --cacert 대 서버 Secret 역할 분리; 02-01·02-02 Phase 3 미실행)"
  updated: 2026-12-24
updated: 2026-12-24
---

# CKS Study Guide — 정독 인덱스

《Certified Kubernetes Security Specialist (CKS) Study Guide》(Benjamin Muschko, O'Reilly, 2023)를 장 단위로 정독한 노트입니다.

클러스터 운영자가 시험 실기처럼 하드닝 절차를 직접 치는 관점을 다룹니다. 독자는 CKA 수준의 운영 지식을 갖췄다고 보고, 겹치는 기초는 반복하지 않습니다.[^author]

이 폴더에는 CKS 고유 내용만 둡니다. 격리·공급망·탐지의 원리는 아래 형제 노트에 맡깁니다.

## 작성된 정독 노트

11편 모두 작성했습니다. 편 번호는 장 번호(NN)와 장 안의 순서(MM)입니다.

| 편 | 노트 | 다루는 내용 |
|----|------|------------|
| 01-01 | [01-01.CKS 시험의 범위와 준비 — 자격증 경로·출제 도메인·시험 환경](./01-01.CKS%20%EC%8B%9C%ED%97%98%EC%9D%98%20%EB%B2%94%EC%9C%84%EC%99%80%20%EC%A4%80%EB%B9%84%20%E2%80%94%20%EC%9E%90%EA%B2%A9%EC%A6%9D%20%EA%B2%BD%EB%A1%9C%C2%B7%EC%B6%9C%EC%A0%9C%20%EB%8F%84%EB%A9%94%EC%9D%B8%C2%B7%EC%8B%9C%ED%97%98%20%ED%99%98%EA%B2%BD.md) | 자격증 경로, 출제 도메인과 비중, 시험 환경 |
| 02-01 | [02-01.클러스터 경계 세우기 — NetworkPolicy·CIS 벤치마크·TLS Ingress](./02-01.%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EA%B2%BD%EA%B3%84%20%EC%84%B8%EC%9A%B0%EA%B8%B0%20%E2%80%94%20NetworkPolicy%C2%B7CIS%20%EB%B2%A4%EC%B9%98%EB%A7%88%ED%81%AC%C2%B7TLS%20Ingress.md) | NetworkPolicy, kube-bench로 CIS 벤치마크 점검, Ingress TLS |
| 02-02 | [02-02.노드와 접근 지점 지키기 — 메타데이터·바이너리 검증](./02-02.%EB%85%B8%EB%93%9C%EC%99%80%20%EC%A0%91%EA%B7%BC%20%EC%A7%80%EC%A0%90%20%EC%A7%80%ED%82%A4%EA%B8%B0%20%E2%80%94%20%EB%A9%94%ED%83%80%EB%8D%B0%EC%9D%B4%ED%84%B0%C2%B7%EB%B0%94%EC%9D%B4%EB%84%88%EB%A6%AC%20%EA%B2%80%EC%A6%9D.md) | 노드 포트 점검, 메타데이터 서버 접근 차단, 플랫폼 바이너리 체크섬 검증 |
| 03-01 | [03-01.클러스터 굳히기 — API 접근·CSR·RBAC](./03-01.%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EA%B5%B3%ED%9E%88%EA%B8%B0%20%E2%80%94%20API%20%EC%A0%91%EA%B7%BC%C2%B7CSR%C2%B7RBAC.md) | API 요청 처리 순서와 익명 접근 제어, CSR로 사용자 만들기, RBAC |
| 03-02 | [03-02.파드 권한과 클러스터 업그레이드 — ServiceAccount·kubeadm](./03-02.%ED%8C%8C%EB%93%9C%20%EA%B6%8C%ED%95%9C%EA%B3%BC%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%20%E2%80%94%20ServiceAccount%C2%B7kubeadm.md) | ServiceAccount 최소 권한·토큰 발급/폐기, 버전 체계와 kubeadm 업그레이드 |
| 04-01 | [04-01.노드 호스트 굳히기 — 패키지·계정·포트·AppArmor·seccomp](./04-01.%EB%85%B8%EB%93%9C%20%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EA%B5%B3%ED%9E%88%EA%B8%B0%20%E2%80%94%20%ED%8C%A8%ED%82%A4%EC%A7%80%C2%B7%EA%B3%84%EC%A0%95%C2%B7%ED%8F%AC%ED%8A%B8%C2%B7AppArmor%C2%B7seccomp.md) | 호스트 OS 줄이기, 계정과 파일 권한, 외부 네트워크 줄이기, AppArmor·seccomp |
| 05-01 | [05-01.파드 보안 설정 강제하기 — securityContext·Pod Security Admission·Gatekeeper](./05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md) | securityContext, Pod Security Admission, OPA Gatekeeper |
| 05-02 | [05-02.데이터와 실행 경계 지키기 — etcd 암호화·런타임 샌드박스·mTLS](./05-02.%EB%8D%B0%EC%9D%B4%ED%84%B0%EC%99%80%20%EC%8B%A4%ED%96%89%20%EA%B2%BD%EA%B3%84%20%EC%A7%80%ED%82%A4%EA%B8%B0%20%E2%80%94%20etcd%20%EC%95%94%ED%98%B8%ED%99%94%C2%B7%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8A%A4%C2%B7mTLS.md) | etcd 암호화, RuntimeClass 샌드박스(gVisor·Kata), mTLS |
| 06-01 | [06-01.이미지 작게 만들고 미리 검사하기 — 베이스 이미지·멀티 스테이지·Hadolint·Kubesec](./06-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%9E%91%EA%B2%8C%20%EB%A7%8C%EB%93%A4%EA%B3%A0%20%EB%AF%B8%EB%A6%AC%20%EA%B2%80%EC%82%AC%ED%95%98%EA%B8%B0%20%E2%80%94%20%EB%B2%A0%EC%9D%B4%EC%8A%A4%20%EC%9D%B4%EB%AF%B8%EC%A7%80%C2%B7%EB%A9%80%ED%8B%B0%20%EC%8A%A4%ED%85%8C%EC%9D%B4%EC%A7%80%C2%B7Hadolint%C2%B7Kubesec.md) | 작은 베이스 이미지, 멀티 스테이지 빌드, Hadolint·Kubesec 검사 |
| 06-02 | [06-02.믿을 수 있는 이미지만 들이기 — 서명·digest·레지스트리 허용 목록·Trivy](./06-02.%EB%AF%BF%EC%9D%84%20%EC%88%98%20%EC%9E%88%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%EB%A7%8C%20%EB%93%A4%EC%9D%B4%EA%B8%B0%20%E2%80%94%20%EC%84%9C%EB%AA%85%C2%B7digest%C2%B7%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%20%ED%97%88%EC%9A%A9%20%EB%AA%A9%EB%A1%9D%C2%B7Trivy.md) | 이미지 서명과 digest, 허용 레지스트리(ImagePolicyWebhook), Trivy 스캔 |
| 07-01 | [07-01.실행 중인 클러스터 지켜보기 — Falco·불변 컨테이너·감사 로그](./07-01.%EC%8B%A4%ED%96%89%20%EC%A4%91%EC%9D%B8%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%A7%80%EC%BC%9C%EB%B3%B4%EA%B8%B0%20%E2%80%94%20Falco%C2%B7%EB%B6%88%EB%B3%80%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%C2%B7%EA%B0%90%EC%82%AC%20%EB%A1%9C%EA%B7%B8.md) | Falco 규칙, 불변 컨테이너, audit policy |

2·3·5·6장은 두 편으로 나눴습니다. 6장은 원문 순서 대신 이미지를 만드는 쪽(06-01)과 들이는 쪽(06-02)으로 나눴습니다. 부록은 별도 편이 없습니다. 답은 2~7장의 각 편 「정답」 절에 들어 있으며, 2장 연습 4·5는 Kubernetes Dashboard 보관(archived)으로 02-02에서 제외했습니다.

편 나눔의 근거가 된 장별 단어 수는 `pdftotext`로 쟀습니다. 1장 2,453, 2장 8,002, 3장 5,718, 4장 5,600, 5장 8,460, 6장 7,431, 7장 5,880, 부록 5,409단어입니다.



## 장과 시험 도메인

책의 장 순서가 시험 도메인 순서를 따르므로, 도메인 하나가 장 하나에 대응합니다. 비중은 CNCF CKS 커리큘럼 v1.37 기준이며 2026-11-27에 조회했습니다.

| 장 | 책의 주제 | 시험 도메인 | 비중 |
|----|----------|------------|-----:|
| 1 | 자격증 경로와 시험 안내 | — | — |
| 2 | 클러스터 설정 | Cluster Setup | 15% |
| 3 | 클러스터 하드닝 | Cluster Hardening | 15% |
| 4 | 노드 호스트 하드닝 | System Hardening | 10% |
| 5 | 마이크로서비스 취약점 줄이기 | Minimize Microservice Vulnerabilities | 20% |
| 6 | 공급망 보안 | Supply Chain Security | 20% |
| 7 | 모니터링·로깅·런타임 보안 | Monitoring, Logging and Runtime Security | 20% |



## 위임 대상

이 책과 겹치는 주제는 형제 책 노트에 맡기고 링크만 겁니다. 『Container Security』는 커널이 세우는 격리 경계를, 『Kubernetes in Action』은 오브젝트를 다루므로 이 책과 층이 다릅니다.

- 샌드박싱(seccomp·AppArmor·gVisor·Kata): [컨테이너 격리 강화](../container-security/08-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B0%95%ED%99%94%20%E2%80%94%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8B%B1%EC%9D%98%20%EC%84%B8%20%EA%B0%88%EB%9E%98.md), [컨테이너 격리 깨뜨리기](../container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md)
- 이미지 공급망: [이미지 공급망 보안](../container-security/06-02.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B3%B5%EA%B8%89%EB%A7%9D%20%EB%B3%B4%EC%95%88%20%E2%80%94%20%EB%B9%8C%EB%93%9C%EB%B6%80%ED%84%B0%20%EB%B0%B0%ED%8F%AC%EA%B9%8C%EC%A7%80.md)
- 런타임 탐지: [컨테이너 런타임 보호](../container-security/13-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%9F%B0%ED%83%80%EC%9E%84%20%EB%B3%B4%ED%98%B8%20%E2%80%94%20%EC%A0%95%EC%83%81%EC%9D%84%20%EC%A0%95%EC%9D%98%ED%95%B4%20%EC%9D%B4%EC%83%81%EC%9D%84%20%EC%9E%A1%EB%8B%A4.md)
- NetworkPolicy 일반 동작: [NetworkPolicy와 DNS](../networking-and-kubernetes/04-03.NetworkPolicy%EC%99%80%20DNS.md)
- RBAC 설계와 운영: [RBAC 노트](../kubernetes-up-and-running/14-01.RBAC%20%E2%80%94%20%EC%9D%B8%EA%B0%80%EB%A5%BC%20%EC%84%A4%EA%B3%84%ED%95%98%EA%B3%A0%20%EC%9A%B4%EC%98%81%ED%95%98%EB%8A%94%20%EB%B2%95.md)
- 어드미션 정책(Gatekeeper): [Policy and Governance](../kubernetes-up-and-running/20-01.Policy%20and%20Governance%20%E2%80%94%20Gatekeeper%20%EB%A1%9C%20%EB%A7%8C%EB%93%A4%EA%B8%B0%20%EC%A0%84%EC%97%90%20%EB%A7%89%EA%B3%A0%20%EB%A7%8C%EB%93%A0%20%EB%92%A4%EC%97%90%20%EC%84%B8%EB%8A%94%20%EB%B2%95.md)



## 로드맵 속 자리

[쿠버네티스 로드맵](../../k8s-keywords.md)의 6단계 「보안과 확장」 개념 표는 API 접근 하드닝(3장)과 감사 로그(7장) 행을 이 책으로 잇습니다. 두 행은 형제 책 노트가 없어서 책 칸이 이 책을 가리킵니다.



## 장별 메모

- 버전: 책은 쿠버네티스 1.26 기준입니다. 보안 기본값과 필드는 버전마다 바뀌므로, 노트에는 현재 값을 버전과 함께 적습니다.
- 번호와 도식: 파일명은 `NN-MM.제목.md`입니다. 도식은 `_assets/`의 SVG이고 생성 스크립트는 `_assets/_gen/`에 있습니다.
- 작성 규약: `writing-method` 스킬의 정독 노트 규약을 따릅니다.
- Spring 절: 접점이 자연스러운 5장(Secret 소비)과 7장(컨테이너 불변성)만 후보입니다. 지금 노트에는 없습니다.



## 학습 상태

> 세션을 새로 열 때 이 표부터 읽습니다.

| 항목 | 현재 값 |
|------|--------|
| 진행률 | 7/7 장, 정독 노트 11편. 부록 답은 각 편의 「정답」 절에 있음(2장 연습 4·5는 Dashboard 보관으로 02-02에서 제외) |
| 난이도 레벨 | 입문 (2026-12-24 02-01 앞 편 지연 검증 2문항 중 2막힘으로 기본→입문 하향) |
| 막힌 지점 | 02-02 Phase 1·2·4 완료(2026-12-24, 이견 없음, Phase 3 미실행[사용자 선택]): [Phase 4 · 세션 끝 상황형 1문항 중 1막힘 — 설정 오류 진단(Cilium 기본 `ipBlock`+`namespaceSelector: {}` 동일 원소 오류)] 최초 독립 응답='`ipBlock`을 쓰지 않거나 Cilium 설정에서 파드·노드 IP 허용 옵션을 켜야 할 것 같고 그 외 잘 모르겠다'(불확실 어조, 고확신 오답 아님; YAML 동일 원소 오류·별도 OR 분리 미도달) · 도움 여부=원문 1줄 힌트(`ipBlock`은 다른 셀렉터와 한 원소에 함께 적을 수 없어 API 서버 거부) 제공 뒤에도 '잘 모르겠다'로 미도달→정답 공개 · 시점/근거=2026-12-24 세션 끝 당일 Phase 4 1문항(당일 1문항이라 `level`·`last_verified`·`blocked_count` 미변경) · 설명 방식/효과=수정 YAML 및 `egress` 허용 목록·`namespaceSelector: {}` 빈 중괄호(모든 네임스페이스) 의미 설명, 학습자 발언("모든 네임스페이스를 선택하기 때문에 모두 허용이 돼 버린다. 이해했습니다") 확인 `도움됨` · 마무리 질문(가장 자신 없는 부분)=연속 곁질문으로 보류 / Phase 1 기록 — [문항 1 · §1 노드 기본 포트와 방화벽] 원인='kubectl은 6443→8443 변경인데 기본 포트만 열어 막힘(일치), 노드 간 파드 통신은 기본 포트 외 앱 서비스 포트들이 호스트 방화벽에 막혀 실패'(잘못 알던 인과 — 파드 트래픽이 앱 서비스 포트 그대로 호스트 방화벽을 통과한다고 봄; CNI 노드 간 포트 전제 보완 뒤 정리) · 해결='Used By: Self·etcd 방화벽 범위 정확히 모르겠다'(몰랐던 사실 — 전제 1개 제공 뒤 Self 로컬 전용·etcd 컨트롤 플레인 내부 허용 도출) · 비교='공용 인터넷 편의성·노출면 vs VPN 보안·접속 제약'(일치) · 한 줄 설명 통과 / [문항 2 · §1 메타데이터 서버로 가는 egress 차단] 원인='NetworkPolicy 없어서 + CNI 노드 간 포트를 열어 줘서 뚫림'(잘못 알던 인과 — NetworkPolicy 부재는 일치하나 인바운드/노드 간 CNI 개방과 파드→VM 로컬 메타데이터 egress 방향을 혼동; 단일 노드 반례·흐름 도식 뒤 층 분리 정리) · 해결='Egress 정책 걸면 기본 차단이므로 169.254.169.254만 막고 나머지는 허용으로 풀어야 함'(일치 — 선택·잠금 원리와 ipBlock 전체 허용+단일 IP 제외 구조 도출) · 비교='문항 3 비교로 통합 진행' / [문항 3 · §1 정책이 덜 막거나 더 막는 조건(누수·합집합)] 원인='두 정책이 OR 합집합으로 적용돼 기본 거부 위에 하나 빼고 전체 허용이 겹쳐 외부 IPv4 전체가 열림'(일치 — 02-01 막힌 축 OR 합집합 자가 적용 성공) · 해결='다른 egress 정책이 뚫을 수 있음 + Ingress 전용 정책이 Egress를 전체 허용으로 덮는지 혼동, CNI·hostNetwork 미언급'(잘못 알던 인과 — Ingress/Egress 독립 정리 및 hostNetwork 용어 제공 뒤 veth 우회 추론) · 비교='OR 혼합 주의 일치, 단 화이트리스트=공개망·블랙리스트=폐쇄망으로 정반대 혼동'(잘못 알던 인과 — 폐쇄망 반례 뒤 자가 교정) · 한 줄 설명='OR 합집합·화이트/블랙리스트 통과, 메타데이터 덜 막히는 3조건 재확인(새 장면)에서 다른 egress 정책만 회상하고 CNI 미지원·hostNetwork 미도달(도움받음)' / [문항 4 · §1 정책이 덜 막거나 더 막는 조건(Cilium·IPv6 오차단)] 원인='IPv4만 선언해 IPv6 선언이 없어 차단됨(IPv6 일치, Cilium 기본 ipBlock 내부 미매칭은 초기 도움받음→Phase 1 끝 새 장면 재확인에서 원인 혼자 도출 통과)' · 해결='IPv6 허용 방법 물어봄(몰랐던 사실 — ::/0·별도 원소 OR 전제 제공 뒤 외부=ipBlock·내부=라벨 셀렉터 도출, 단 Phase 1 끝 재확인에서 namespaceSelector: {}·별도 - to: 수정 방식 미도달로 도움받음)' · 비교='블랙리스트/화이트리스트 같은 최소 권한 대 호환성 축'(일치) · 한 줄 설명 통과 / [문항 5 · §2 플랫폼 바이너리 체크섬 검증] 원인='FAILED·종료 코드 0 아님'(일치) · 해결='오염·달라진 바이너리 재다운로드해 SHA-256 같을 때까지 확인'(일치) · 비교='체크섬은 파일 위조 확인, 서명 검증은 어디에 쓰는지 모름'(몰랐던 사실 — 전제 1개 제공 뒤 체크섬 동시 위조를 서명 검증이 잡는다는 핵심 도출, 체크섬=공개 키 혼동 정정) · 한 줄 설명 통과 / 보강 후보(02-02): 1. 노드 포트와 메타데이터 서버 보호 › 메타데이터 서버로 가는 egress 차단 — 표준 NetworkPolicy에 특정 IP를 직접 거부(deny)하는 필드가 없어 0.0.0.0/0 전체 허용 + except 제외 구조를 쓰는 이유 미기재 / 오늘 막힌 축(2026-12-24): 02-02 §1 정책이 덜 막거나 더 막는 조건(`ipBlock`+`namespaceSelector` 동일 원소 불가·별도 `- to:` OR 분리·`namespaceSelector: {}` 빈 중괄호 의미·API 서버 `CiliumNetworkPolicy` `kube-apiserver` entity·IPv6 `::/0` `except: fd00:ec2::254/128`, Phase 1·4 도움받음/막힘) · §1 메타데이터 덜 막히는 3조건(CNI 미지원·`hostNetwork`·다른 egress 허용 정책, 재확인 도움받음) · §1 노드 기본 포트와 방화벽(공식 표 누락 CNI 노드 간 포트 대 앱 서비스 포트, 잘못 알던 인과) · §1 호스트 인바운드 대 파드→메타데이터 egress 층 분리 및 화이트/블랙리스트 구분(잘못 알던 인과) · §2 체크섬(해시 지문) 대 `cosign` 서명 검증(같은 출처 동시 변조 방어) / 02-01 앞 편 지연 검증 완료(2026-12-24, 하루 넘긴 첫머리 지연 검증 2문항 중 2막힘, ZPD 기본→입문): [문항 1 · §2 WARN 분기] 최초 독립 응답='실행된 노드(모드)가 달라서'(불확실 어조 `?`, 오답) · 되묻기 1·2회='모르겠다/이해 못 함'(미도달→정답 공개, 1/5 막힘) · 설명 방식/효과=원문 표 기준(`tests`+`scored:false`→PASS vs `type:manual`→항상 WARN) 설명, 학습자 발언 확인 `도움됨` / [문항 2 · §3 TLS Ingress 443 인증서 오류] 최초 독립 응답='TLS에서 정상 Secret 보고 있는지·인증 제대로 되는지'(불확실 어조 `?`, Secret 참조 방향만 부분 언급; 네임스페이스·가짜 인증서·`SAN`·`hosts`/`rules`·`--cacert` 짝 누락) · 되묻기 1회='구체적으로 말하기 힘듦' · 되묻기 2회='Ingress 컨트롤러가 CA와 Secret을 읽는다'(역할 혼동 오개념, 미도달→정답 공개, 1/5 막힘) · 설명 방식/효과=서버(Secret) 대 클라이언트(`--cacert`) 역할 분리 및 3대 점검 지점 설명, 학습자 재진술 확인 `도움됨` / 이하 2026-12-23 기록 — 02-01 Phase 1·2 완료(2026-12-23, 이견 없음, Phase 3 미실행·Phase 4 미실시로 종료): [문항 1 · 1 닫기] 원인='기본 막는 정책 없어 노드·네임스페이스 간 모두 통신 가능'(일치) · 해결='backend→frontend Egress도 허용 + 두 정책 결합은 AND'(잘못 알던 인과 — 반례 질문 뒤 미선택 방향 비격리·정책 간 OR 합집합 자가 교정) · 비교='단일 파드 정책 vs 기본 거부+덧씌우기'(일치) · 한 줄 설명 통과 / [문항 2 · 1 닫기] 원인='대시 두 번으로 OR 결합'(일치) · 해결='대시 제거'(일치) · 비교='kubernetes.io/metadata.name을 상단 metadata.namespace로 혼동'(잘못 알던 인과 — YAML 자리 보완 뒤 1:1 정확 매칭 vs 그룹 라벨 정리) · 한 줄 설명 통과 / [문항 3 · 1 닫기] 원인='DNS 53번 차단'(일치) · 해결='CoreDNS 라벨로 좁힘'(일치) · 비교='블랙리스트 vs 화이트리스트'(일치) · 한 줄 설명 통과 / [문항 4 · 2 점검] 원인='Job이 뜬 노드만 검사·마스터 테인트로 워커 배치'(일치) · 해결='kube-system 네임스페이스로 NoSchedule 테인트 우회'(잘못 알던 인과 — 전제 제공 뒤 tolerations 단독 시 워커 배치 가능성·노드별 실행 도출) · 비교='job.yaml 고정 vs job-master.yaml(:latest)'(보류→재확인 미답, 도움받음) / [문항 5 · 2 점검] 원인='정적 파드 kubelet 실시간 감시'(일치) · 해결(복구)='노드 로그 확인 후 매니페스트 수정'(일치) · 해결([WARN] 1.2.11 vs 1.2.20)='1·2차 모르겠다'(몰랐던 사실 — 재확인 미답, 도움받음) / [문항 6 · 3 입구 암호화] 원인='앞단 L7 프록시 TLS 종료 후 내부 HTTP'(일치) · 해결='Istio mTLS'(일치) · 비교='보안성 vs 파드별 인증서 관리'(일치) · 한 줄 요약 보류 / [문항 7 · 3 입구 암호화] 원인='443 표시 중 curl --cacert 검증 오류 1·2차 모르겠다'(몰랐던 사실 — 재확인에서 Ingress YAML만 짚고 Secret 이름·네임스페이스→가짜 인증서 및 인증서 SAN 누락·불일치 미도달, 도움받음) / 보강 후보: 1. NetworkPolicy 격리 › 셀렉터의 AND 와 OR — kubernetes.io/metadata.name을 from[].namespaceSelector.matchLabels에 넣는 짧은 YAML 예시 부재(상단 metadata.namespace와 자리 혼동 소지) / 보강 후보: 2. kube-bench 점검 › Job 실행과 배치 조건 — tolerations만으로는 워커 노드 배치를 못 막아 nodeAffinity를 함께 쓰는 이유와 operator: Exists(빈 값 라벨) 의미 미기재 / 오늘 막힌 축(2026-12-23): 02-01 §1 기본 거부와 허용의 합집합(미선택 방향 비격리·정책 간 OR 합집합) · §1 셀렉터의 AND 와 OR(from[].namespaceSelector의 kubernetes.io/metadata.name 자리 구분) · §2 Job 실행과 배치 조건(kube-system 아닌 tolerations+nodeAffinity 조합·노드별 점검·job-master.yaml :latest 비교) · §2 결과 판정과 Manual 항목(tests+scored:false→PASS vs type:manual→WARN, 도움받음) · §3 HTTPS 응답 확인/정답 6(Secret 이름·네임스페이스 불일치→가짜 인증서·SAN 누락·hosts/rules/--cacert 짝 검증, 도움받음) |
| 다음 레슨 후보 | 다음 세션 첫머리 02-02 지연 검증 2문항(오늘 막힌 축) → 03-01 Phase 1 예측→채점 진행 (ZPD 입문 — 선행 보완 전제: NetworkPolicy `ipBlock`+셀렉터 별도 `- to:` OR 분리·`namespaceSelector: {}` 의미·TLS 클라이언트 `--cacert` 대 서버 Secret 역할 분리; 02-01·02-02 Phase 3 미실행) |
| 최근 검증 결과 | 02-01~07-01은 2026-11-05·11-06에 게이트 실패 0과 적대적 내용 검증을 마쳤습니다. 01-01은 2026-11-27에 공식 페이지 기준으로 다시 대조했습니다(KCSA 설명 수정, 도식 세 장 추가). 02-01·02-02·03-01·03-02는 2026-12-22에 보강했습니다(3장 03-01·03-02 분할 포함). 수정 곳 수는 git 이력에 있습니다 |
| 버전 차이 기록 | 4 (시험 기준 쿠버네티스 버전, Cluster Setup 비중, System Hardening 비중, Pod 보안 항목 표기) |
| 복습 회차 | 0 |

### 코칭 기록

- 2026-12-23 · 조언 · gate_overdue · lml ch06(21일 경과) · 학습자 답(답 없음)
- 2026-12-24 · 조언 · gate_overdue · lml ch06(22일 경과) · 학습자 답(답 없음)



## 관련 문서

- [『Container Security』 정독본](../container-security/README.md) — 같은 `book/` 영역, 격리 경계 중심의 짝
- [『Kubernetes in Action, 2판』 정독본](../kubernetes-in-action/README.md) — 오브젝트 중심의 짝, Secret·SecurityContext 사용법
- [『Kubernetes: Up and Running』 정독본](../kubernetes-up-and-running/README.md) — RBAC와 Gatekeeper 정책 운영
- [쿠버네티스 로드맵](../../k8s-keywords.md) — 6단계 보안 개념 표
- [08_cloud MOC](../../README.md) — 상위 카테고리 경계

[^author]: 저자 Benjamin Muschko가 쓴 『Certified Kubernetes Administrator (CKA) Study Guide』를 1장이 선행 학습 자료로 가리킵니다. 저자 서지와 출판일은 위 `source`의 서점 목록 페이지에서 확인했고, 출판사 O'Reilly의 제품 페이지는 접근이 막혀(HTTP 403) 직접 읽지 못했습니다.
