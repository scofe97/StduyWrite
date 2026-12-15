---
topic: kubespray-ha-cluster-ops
scope: durable
level: 기본
last_verified: null
blocked_count: null
next_lesson: "Phase 1 역방향 설명 잔여 2조각(API 서버 로드밸런싱 · 순차 업그레이드와 워커/마스터 추가 차이) 마무리 → Phase 2 학습 문서 작성"
updated: 2026-12-14
---

# Kubespray 학습 상태

## 미션 — 왜 이걸 배우는가

Kubespray 인벤토리 기반 HA 개발 클러스터 구축과 코드 기반 확장·업그레이드 운영을 면접에서 근거를 대고 설명한다. 기준 구성은 Kubespray `v2.24.1`의 K8s `v1.28.6`·Calico와 `v2.26.0`의 K8s `v1.30.4`·Cilium이며, master 3·worker 7·etcd 3 토폴로지다.



## 현재 난이도 레벨

기본 — 기존 `kubeadm`·API 로드밸런서·etcd·업그레이드 노트 5편이 있어 Phase 0 을 생략했다. Phase 4 자답을 아직 진행하지 않아 `last_verified` 와 `blocked_count` 는 `null` 로 둔다.



## 이해 근거 (선택)

- 학습자 도출(축 1): 노드 10대 이상에서 `kubeadm` 수동 관리와 실패 복구 부담, `hosts.yaml` 과 `group_vars/` 분리, Ansible 추상화의 디버깅 비용.
- 학습자 도출(축 2): etcd 홀수 3대 Raft 리더 선출과 Split-brain 방지, 외부 HAProxy 의 마스터 IP 비노출과 단일 진입점 제어.
- 학습자 도출(축 3): `remove-node.yml` 실행 전 `hosts.yaml` 선삭제 금지, minor 2칸 점프 금지(`v1.28 → v1.30`).
- 담당 경계(실제 경험): 초기 환경 세팅은 신입 시기 보조로 참여했다. 면접에서는 자동화 구조와 운영 원리·트레이드오프를 중심으로 설명한다.
- 효과 확인된 설명 방식: `application-{profile}.yml`·Spring Boot Starter 비유, 인벤토리 트리, HAProxy 경유 대 직접 통신 ASCII 흐름도.



## 막힌 지점

- 2026-12-14 Phase 1 새 토픽 모드(3축 문항 + 역방향 설명 진행 중, Phase 4 미실시):
  - 축 1 CNI 위치: 첫 응답에서 두 환경 CNI 를 `hosts.yaml` 에 둔다고 혼동(도움받은 응답). 인벤토리 트리 설명 뒤 역방향 설명에서 독립 재진술 통과(`도움됨`).
  - 축 1 트레이드오프: 첫 응답 "잘 모르겠다"(도움받은 응답). 설명 뒤 디버깅 비용은 독립 재진술 통과(`도움됨`). 릴리스 결합·수동 덮어쓰기는 Phase 4 재확인.
  - 축 2 외부 HAProxy 1대 SPOF: 워크로드 유지·외부 단절은 독립 도출했으나, `kubelet` 제어 마비·`keepalived` 이중화는 누락(도움받은 응답). ASCII 흐름도 뒤 이해 확인(`도움됨`).
  - 축 2 마스터 추가·업그레이드: etcd 민감성은 적중했으나, 기존 마스터를 다 멈춘다는 `잘못 알던 인과` 발생(도움받은 응답). 순차 교체 대 etcd 스냅샷 복구 차이를 설명했다(`모름`, 재확인 대상).
  - 축 3 `remove-node.yml` 순서: 첫 응답 "잘 모르겠다"(도움받은 응답). `nodes.md` 절차 설명 뒤 자기 말 재진술과 역방향 설명 모두 통과(`도움됨`).
  - 축 3 순차 업그레이드: minor 2칸 점프 금지는 독립 도출했다. `upgrade-cluster.yml`·`drain`·`serial`·사전 etcd 백업·라벨 변경은 AI 보충이다(`모름`, 재확인 대상).
  - 역방향 설명 잔여: API 로드밸런싱(외부 HAProxy vs `localhost` LB)과 순차 업그레이드·워커/마스터 추가 차이는 다음 세션에 이어간다.



## 미해결 질문

- Phase 2 작성 때 단독 Kubespray 문서의 최종 경로(`08_cloud/docs/kubespray/` 대 `08_cloud/docs/kubernetes/operations/`) 확정.



## 다음 레슨 후보 + 고른 이유

- 1순위: Phase 1 역방향 설명 잔여 2조각 자답 완료 — Phase 1 출구 게이트 통과 조건.
- 2순위: Phase 2 Kubespray 단독 학습 문서 초안 요약·승인·작성 및 기존 노트 5편 대조.
- 3순위: Phase 3 실습 범위 확정 뒤 Phase 4 6문항 독립 자답.



## 지금 다루지 않는 것

- `02_os/docs/proxy/02-01.api-loadbalancer.md` 이관 검토 — 문서 분류 정리 작업 · 다시 볼 조건: Kubespray 문서 작성 뒤 링크 정리 때.
- Calico BGP vs Cilium eBPF 내부 패킷 경로 — 인접층 아래 CNI 별도 토픽 · 다시 볼 조건: CNI 성능·장애 비교 질문을 따로 팔 때.



## 볼 자료 (셋 이내)

- [Kubespray `ha-mode.md` (v2.26.0)](https://github.com/kubernetes-sigs/kubespray/blob/v2.26.0/docs/operations/ha-mode.md) — 1차 · 지금: etcd 리스트 연결과 API LB 안내
- [Kubespray `nodes.md` (v2.26.0)](https://github.com/kubernetes-sigs/kubespray/blob/v2.26.0/docs/operations/nodes.md) — 1차 · 지금: `scale.yml`·`cluster.yml`·`remove-node.yml` 절차
- [Kubespray `upgrades.md` (v2.26.0)](https://github.com/kubernetes-sigs/kubespray/blob/v2.26.0/docs/operations/upgrades.md) — 1차 · 지금: `upgrade-cluster.yml`·`serial`·단계별 업그레이드 절차



## 물어볼 곳

- [kubernetes-sigs/kubespray GitHub Issues](https://github.com/kubernetes-sigs/kubespray/issues)



## 코칭 기록 (선택)

- 2026-12-14 · 조언 · overdue_reviews · 연체 12편(최장 98일)·대기 19편·drift 1 · 학습자 답(그대로 감)
