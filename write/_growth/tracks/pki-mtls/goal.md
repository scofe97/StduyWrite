## 2026-12-17 에 정한 병행 트랙: 인증서 → 폐쇄망 PKI → Ingress TLS·mTLS (2026-12-17 ~ 2027-01-21)

가상화 트랙을 주축으로 두고 병행하며 위 방향(변하지 않는 근본)을 인증서·폐쇄망 PKI·mTLS 에 적용한다.

- 최종 목표: 사설 2계층 CA 부터 폐쇄망 K8s Ingress TLS·`cert-manager`·3계층 mTLS 까지 직접 세우고 깨뜨린다. 장애 증상을 보면 어느 계층(인증서·신뢰 저장소·프록시·Secret·사이드카)을 볼지 짚는다.
- 단계 목표
  - G1 (12-24): `openssl` 2계층 사설 CA·CRL 을 만들고 OS·JVM 에 배포해 깨뜨리기 3종을 재현한다. 사설 CA 신뢰 설계를 3분 안에 말로 설명한다.
  - G2 (12-31): 외부망을 차단한 2노드 폐쇄망(내부 DNS·사설 HTTPS Registry)을 세워 OS·containerd 에 CA 를 반영한다. Go 앱·HAProxy 수동 mTLS 와 깨뜨리기 3종을 재현한다.
  - G3 (01-14): 폐쇄망 `k3s` + `HAProxy Ingress` 에서 TLS·무중단 Secret 교체·Ingress mTLS 를 실측한다. `cert-manager` 자동 갱신과 수동 Secret 충돌을 재현한다(`runners-lab/k8s/airgap-pki-mtls`).
  - G4 (01-21): 폐쇄망 Istio Sidecar `STRICT` mTLS 의 SPIFFE ID 와 인증서 자동 회전을 관측한다. 앱·Ingress·Service Mesh 3계층 mTLS 선택 기준을 정리한다.
- 공부 방식: 가상화 트랙과 같은 5단 흐름(예측 먼저·4-Phase·증상 역색인·깨뜨리기 실험·사흘 뒤 drill)으로 돈다. 기존 정본은 이어받고 빈 곳만 새 문서와 E2E 실습으로 채운다.
- 진행 상태 정본: `write/_growth/tracks/pki-mtls/STATE.md`
