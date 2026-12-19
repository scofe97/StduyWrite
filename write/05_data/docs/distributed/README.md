---
title: 05_data/docs/distributed — 분산 합의·조율
tags: [moc, distributed-systems, consensus, raft, paxos, quorum, leader-election]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../book/designing-data-intensive-applications/10-04.합의와%20코디네이션%20서비스.md
  - ../../../08_cloud/docs/kubernetes/operations/02-01.etcd%20헬스·유지보수.md
updated: 2026-12-19
---

# 분산 합의·조율

---

> Raft·Paxos 원 논문과 etcd 공식 문서·소스 코드를 1차 자료로 삼아 합의 프로토콜의 선출·복제·읽기 일관성 규칙을 다루는 주제 폴더입니다.

## 번호별 주제

> 01 번대는 합의 알고리즘과 선출·쿼럼 규칙을 다루며, 아직 다른 번호 묶음은 두지 않습니다.

- `01` 리더 선출·쿼럼·합의 알고리즘 — [합의 알고리즘 — Raft·Paxos·리더 선출과 쿼럼](./01-01.합의%20알고리즘%20—%20Raft·Paxos·리더%20선출과%20쿼럼.md) (1편). 과반수 쿼럼과 홀수 노드, Raft 선출·복제·Figure 8 안전성을 다룹니다. Single-Decree·Multi-Paxos 비교와 ReadIndex·Lease·PreVote·멤버십 변경도 포함합니다.



## 다루는 경계

> 이 폴더는 합의 프로토콜의 규칙과 읽기 일관성 경계를 정본으로 두며, 분산 이론 기초와 제품 운영 절차는 이웃 문서로 보냅니다.

- 본 폴더: Raft·Paxos·Multi-Paxos 규칙, 쿼럼·리더 선출, ReadIndex·Leader Lease, `fsync` 지연·Term 폭주·멤버십 변경을 다룹니다.
- DDIA 2판: 합의·FLP([10-04](../../book/designing-data-intensive-applications/10-04.합의와%20코디네이션%20서비스.md))·부분 실패([09-01](../../book/designing-data-intensive-applications/09-01.부분%20실패와%20비신뢰%20네트워크.md))·불신뢰 시계([09-02](../../book/designing-data-intensive-applications/09-02.불신뢰%20시계.md))·선형성([10-01](../../book/designing-data-intensive-applications/10-01.선형성.md))을 봅니다.
- etcd 운영: `RAFT TERM`·`INDEX` 판독과 compaction·defrag 는 [etcd 헬스·유지보수](../../../08_cloud/docs/kubernetes/operations/02-01.etcd%20헬스·유지보수.md)에서 다룹니다.



## 관련 문서

- [docs MOC](../README.md) — 05_data/docs 폴더 규칙과 전체 목록
- [05_data MOC](../../README.md) — 데이터 카테고리 전체 지도
- [DDIA 10-04 합의와 코디네이션 서비스](../../book/designing-data-intensive-applications/10-04.합의와%20코디네이션%20서비스.md) — 합의의 이론적 정의와 코디네이션 서비스 개요
- [etcd 헬스·유지보수](../../../08_cloud/docs/kubernetes/operations/02-01.etcd%20헬스·유지보수.md) — 실제 Raft 기반 저장소 etcd 의 운영 점검 절차
