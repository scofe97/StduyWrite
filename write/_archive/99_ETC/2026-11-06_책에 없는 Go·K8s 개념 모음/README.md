---
title: 책에 없는 Go·K8s 개념 모음
tags: [go, kubernetes, helm, istio, index]
status: draft
updated: 2026-11-25
---

# 책에 없는 Go·K8s 개념 모음

> 정독한 책(Network Programming with Go 등)이 다루지 않았지만 실무 코드에서 자주 만나는 개념을 정리해 둔 임시 참고 폴더입니다. 13편은 각 카테고리 정본 문서로 옮겼고, 현재는 Go 테스트 대역 1편만 남았습니다.



## 이 폴더를 읽는 법

원래 14편이 있던 임시 문서(`status: draft`) 가운데 13편은 각 카테고리의 정본 문서로 옮겨 지금은 1편만 남았습니다. 번호는 붙이지 않았으며 서로 가까운 개념은 한 편으로 묶었습니다.

인용문은 2026-11-06 에 원문과 대조했습니다. 공식 문서와 소스를 `curl`·`go doc` 로 받아 159건을 맞춰 봤고, 어긋난 서술 1건(miniredis 의 `CLUSTER` 지원 범위)은 고쳤습니다.

출처 주소는 가능한 곳마다 버전이나 커밋을 고정했습니다. 고정 주소가 없는 페이지(Go 명세, Dockerfile reference, WHATWG, nginx 등)에는 `(2026-11-06 확인)` 을 붙였습니다. Go 예제는 go1.25.1 에서 `go vet`·빌드를 통과했지만, Kubernetes·Istio 내용은 클러스터에서 직접 돌려 보지 않았습니다.



## 남은 문서

| 문서 | 다루는 것 |
|------|----------|
| [Go 테스트 대역 — 시간 주입·fake clientset·miniredis·kfake](./Go%20테스트%20대역%20—%20시간%20주입·fake%20clientset·miniredis·kfake.md) | 시계·K8s API·Redis·Kafka 를 테스트에서 대신하는 도구 |



## 옮겨 간 곳

- 최신값만 전달하는 채널 — 버퍼 1·drop-oldest → [01-01.최신값만 전달하는 채널·drop-oldest](../../../01_language/docs/go/concurrency/01-01.%EC%B5%9C%EC%8B%A0%EA%B0%92%EB%A7%8C%20%EC%A0%84%EB%8B%AC%ED%95%98%EB%8A%94%20%EC%B1%84%EB%84%90%C2%B7drop-oldest.md)
- 요청 본문 제한 — http.MaxBytesReader·MaxBytesHandler → [03-03.MaxBytesReader·MaxBytesHandler](../../../01_language/docs/go/net-http/03-03.MaxBytesReader·MaxBytesHandler.md)
- 종료 신호 전파 — signal.NotifyContext·Server.BaseContext·Shutdown → [03-02.Server 타임아웃·Shutdown](../../../01_language/docs/go/net-http/03-02.Server%20%ED%83%80%EC%9E%84%EC%95%84%EC%9B%83%C2%B7Shutdown.md)
- SSE 서버 — http.Flusher·text-event-stream·ping → [03-04.SSE·Flusher·ResponseController](../../../01_language/docs/go/net-http/03-04.SSE·Flusher·ResponseController.md)
- HMAC 서명 쿠키 세션 — crypto-hmac → [03-05.Cookie·SameSite·HMAC 서명](../../../01_language/docs/go/net-http/03-05.Cookie%C2%B7SameSite%C2%B7HMAC%20%EC%84%9C%EB%AA%85.md)
- franz-go — kgo·kadm·컨슈머 lag → [kgo·kadm](../../../04_messaging/docs/franz-go/kgo·kadm.md)
- 멀티 플랫폼 Go 이미지 빌드 — BUILDPLATFORM·TARGETARCH → [buildx](../../../07_devops/docs/cmd/image/buildx.md)
- Helm 템플릿 값 검증·차트 파일 읽기 — required·fail·Files.Get → [Helm 템플릿 값 검증](../../../07_devops/docs/helm/02-02.Helm%20%ED%85%9C%ED%94%8C%EB%A6%BF%20%EA%B0%92%20%EA%B2%80%EC%A6%9D.md)
- Helm 렌더 결과 테스트 — helm template·helm lint·helm-unittest → [Helm 렌더 테스트](../../../07_devops/docs/helm/02-03.Helm%20%EB%A0%8C%EB%8D%94%20%ED%85%8C%EC%8A%A4%ED%8A%B8.md)
- Helm 배포 동작 — checksum-config·resource-policy keep·reset-then-reuse-values → [Helm 릴리스 운영](../../../07_devops/docs/helm/01-01.Helm%20%EB%A6%B4%EB%A6%AC%EC%8A%A4%20%EC%9A%B4%EC%98%81.md) · [Helm values와 렌더 검증](../../../07_devops/docs/helm/01-02.Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md) · [Helm 차트 작성](../../../07_devops/docs/helm/02-01.Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9E%91%EC%84%B1.md)
- Istio 사이드카 시동 순서 — holdApplicationUntilProxyStarts → [사이드카 시동·종료 순서](../../../08_cloud/docs/istio/01-02.%EC%82%AC%EC%9D%B4%EB%93%9C%EC%B9%B4%20%EC%8B%9C%EB%8F%99%C2%B7%EC%A2%85%EB%A3%8C%20%EC%88%9C%EC%84%9C.md)
- Istio VirtualService — delegate·매치 순서·rewrite·redirect → [VirtualService 라우팅](../../../08_cloud/docs/istio/03-01.VirtualService%20%EB%9D%BC%EC%9A%B0%ED%8C%85.md)
- kubelet 통계 API — stats-summary·nodes-stats RBAC → [자원 모니터링 파이프라인](../../../08_cloud/docs/kubernetes/operations/03-02.%EC%9E%90%EC%9B%90%20%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8.md)
