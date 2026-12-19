---
title: troubleshooting/08_cloud — 사례 4편 (완료 3 · 미완료 1)
tags: [moc, troubleshooting, cloud, kubernetes]
status: draft
related:
  - ../README.md
  - ../_drill/sources.md
updated: 2026-12-19
---

# troubleshooting/08_cloud

---

> 쿠버네티스 오브젝트와 컨트롤러의 동작에서 생기는 일입니다. 스케줄러 선점·Pod 종료 신호·Service 셀렉터와 라벨·노드 라벨로 대상을 고르는 컨트롤러 설정(Calico 경로 반사기)처럼 클러스터 운영 규칙이 원인인 사례가 여기 속합니다. 패킷 경로가 원인이면 [`02_os`](../02_os/README.md) 로 갑니다.

파일명이 증상입니다. 날짜순으로 쌓이니 훑으면 됩니다. 옛 계층 문자는 [`_drill/log.md`](../_drill/log.md) 의 과거 회차가 쓰던 이름이고, 대응표는 [troubleshooting 지도](../README.md) 의 계층 절에 있습니다.

## 사례

> 풀이와 정리가 끝난 사례 3편입니다.

| 날짜 | 사례 | 옛 계층 |
|------|------|---------|
| 2026-09-09 | [아무도 안 죽었는데 다 죽은 클러스터](./2026-09-09_%EC%95%84%EB%AC%B4%EB%8F%84%20%EC%95%88%20%EC%A3%BD%EC%97%88%EB%8A%94%EB%8D%B0%20%EB%8B%A4%20%EC%A3%BD%EC%9D%80%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md) | B |
| 2026-09-12 | [배포할 때마다 잠깐 나오는 502](./2026-09-12_%EB%B0%B0%ED%8F%AC%ED%95%A0%20%EB%95%8C%EB%A7%88%EB%8B%A4%20%EC%9E%A0%EA%B9%90%20%EB%82%98%EC%98%A4%EB%8A%94%20502.md) | B |
| 2026-09-14 | [업그레이드 2분 뒤 멈춘 클러스터](./2026-09-14_%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%202%EB%B6%84%20%EB%92%A4%20%EB%A9%88%EC%B6%98%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md) | B |



## 미완료·무효 기록

> 풀이 미기입(미완료 1편)입니다. 본문은 지우지 않고 보존합니다.

| 날짜 | 기록 | 옛 계층 | 상태 | 사유 |
|------|------|---------|------|------|
| 2026-09-22 | [롤아웃 중 일부 Pod 에만 몰린 쓰기](./2026-09-22_%EB%A1%A4%EC%95%84%EC%9B%83%20%EC%A4%91%20%EC%9D%BC%EB%B6%80%20Pod%20%EC%97%90%EB%A7%8C%20%EB%AA%B0%EB%A6%B0%20%EC%93%B0%EA%B8%B0.md) | B | 미완료 | 풀이 미기입(`## 푸는 동안` 상태) |

## 어디부터 보나

> 걷어낸 사례집 38건에서 반복되던 진입 축입니다.

`kubectl get pods` 의 두 열이 안내가 됩니다. `ImagePullBackOff` 는 이미지를 가져오는 단계, `CrashLoopBackOff` 와 `Init:0/1` 은 컨테이너가 뜨는 단계, `Pending` 은 놓일 자리를 찾는 단계, `Evicted` 는 자원 한계입니다. 접속이 안 되면 네트워크, 볼륨이면 스토리지, 권한 거절이면 RBAC 쪽입니다.

문서에 걸쳐 반복되는 명령이 셋 있습니다.

- `kubectl describe`: 상태와 이벤트를 읽습니다
- `kubectl logs --previous`: 죽기 직전 인스턴스의 마지막 말을 봅니다
- `kubectl get endpoints`: Service 와 Pod 가 실제로 연결됐는지 확인합니다

## 참고 읽을거리

> 같은 증상을 더 넓게 훑고 싶을 때 읽습니다.

- [쿠버네티스 공식 — 클러스터 디버깅](https://kubernetes.io/ko/docs/tasks/debug/debug-cluster/)
- [50 Common Errors in Kubernetes](https://www.linkedin.com/pulse/50-common-errors-kubernetes-avinash-tietler-ocoqc/)
- [Common Kubernetes Errors and How to Troubleshoot Them](https://www.linkedin.com/pulse/common-kubernetes-errors-how-troubleshoot-them-pramod-medi-mjkgc/)

## 관련 문서

- [troubleshooting 지도](../README.md) — 계층 표와 여는 절차
- [출제 소스](../_drill/sources.md) — 이 폴더의 근거 노트
