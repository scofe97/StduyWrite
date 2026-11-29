---
title: Postgres 스토리지 병목 대비 write 커버리지 점검
tags: [reference, postgresql, storage, io, wal, ebs, observability, gap-analysis]
status: draft
related:
  - ../05_data/README.md
  - ../02_os/README.md
  - ../06_observability/README.md
  - ../08_cloud/README.md
updated: 2026-11-29
---

# Postgres 스토리지 병목 대비 write 커버리지 점검
---
> 「Postgres가 느린 게 아니라 당신의 스토리지가 범인이다」 영상 분석의 50개 항목을 `write/` 와 대조했습니다. 점검 당시 다룸 17건, 일부 15건, 없음 18건이던 것이 보강 뒤 다룸 23건, 일부 14건, 없음 13건이 됐고, PostgreSQL 쓰기 경로·튜닝·실습은 아직 비어 있습니다.

## 1. 점검 기준과 방법

> 대조 대상은 2026-11-29 기준 `write/` 전체 문서이며 `_company/` 는 읽기만 했습니다. 입력은 다른 AI 가 쓴 요약이라 사실은 따로 확인했습니다.

입력 자료의 키워드 표, SRE 관점 주장, 실습 4개, 자료 목록에서 원자 항목을 뽑았습니다. 항목마다 `grep` 으로 `write/` 를 깊이 제한 없이 찾고, 가장 가까운 절을 열어 판정했습니다. `05_data/`, `02_os/`, `06_observability/`, `08_cloud/` 와 키워드 문서를 우선 봤습니다.

- 다룸: 정식 학습 노트나 참조 문서에서 원리나 절차를 직접 찾습니다.
- 일부: 연관 개념은 있으나 핵심 용어, 수치, 실습 중 하나 이상이 빠졌습니다.
- 없음: 관련 문서가 없거나 이름만 같은 다른 맥락뿐입니다.

### 입력 사실 확인

입력의 사실 주장은 아래처럼 나눴습니다. 확인한 것은 1차 자료를 찾았고, 확인하지 못한 것은 보강할 때 1차 자료로 대조해야 합니다.

| 주장 | 상태 | 근거와 메모 |
|---|:---:|---|
| `svctm` 이 최신 sysstat 에 없다 | 확인함 | sysstat 12.1.2 변경 기록(2018-12-14)에 `iostat/sar: Remove service time (svctm) metric` 이 있고 RHEL 9 부터 열이 없습니다. [Red Hat KB](https://access.redhat.com/solutions/2039133) |
| `pg_stat_io` 가 PG 16 에서 생겼다 | 확인함 | [PostgreSQL 16.0 릴리스 노트](https://www.postgresql.org/docs/release/16.0/) |
| PG 17 에서 `pg_stat_checkpointer` 로 분리됐다 | 확인함 | [PostgreSQL 17.0 릴리스 노트](https://www.postgresql.org/docs/release/17.0/). 컬럼 이름도 바뀌었습니다: `checkpoints_req` 는 `num_requested` 입니다. [커밋 메시지](https://www.postgresql.org/message-id/E1qxGRf-0031eB-Ko@gemulon.postgresql.org) |
| PG 18 에서 두 뷰가 또 바뀐다 | 확인함 | `pg_stat_io` 에 바이트 열이 더해지고 `pg_stat_checkpointer` 에 `num_done` 이 더해집니다. [PostgreSQL 18.0 릴리스 노트](https://www.postgresql.org/docs/release/18.0/) |
| gp2 는 크레딧이 떨어지면 기준 성능으로 내려간다 | 일부 확인 | 확인함 부분: 기준 성능은 GiB 당 3 IOPS, 크레딧 상한 5.4백만, 1TiB 미만은 3,000 IOPS 까지 버스트합니다. 크레딧이 떨어진 뒤 기준 성능으로 내려간다는 문장은 문서에 직접 없고, 버스트가 크레딧으로만 일어난다는 서술에서 읽어 낸 추론입니다. [AWS EBS 범용 SSD 문서](https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html)
| 「20배 이상 단축」 같은 Replica 수치 | 확인 못 함 | 입력에 출처가 없습니다. 보강 문서에 옮기지 않습니다 |
| fio 예시의 `--iodepth=32` 가 효과를 낸다 | 확인 못 함 | 기본 I/O 엔진이 동기 방식이면 큐 깊이가 의미 없을 수 있다는 추정입니다. 실습 문서를 쓸 때 fio 문서로 확인합니다 |
| `random_page_cost` 기본값 4.0, 블록 크기 8KB | 확인함 | PostgreSQL 16 문서가 `random_page_cost` 기본값을 4.0, `block_size` 기본값을 8192 바이트로 적습니다. [쿼리 플래너 설정](https://www.postgresql.org/docs/16/runtime-config-query.html), [사전 설정 매개변수](https://www.postgresql.org/docs/16/runtime-config-preset.html)
| EBS 인스턴스 대역폭 한도의 구체 수치 | 확인 못 함 | 인스턴스 유형마다 달라 AWS 문서를 직접 봐야 합니다. 인스턴스와 볼륨 중 작은 쪽이 상한이라는 규칙과 r6i.16xlarge 예만 11-01 에 옮겼고 유형별 수치는 옮기지 않았습니다



## 2. 커버리지 요약과 공백 목록

> 보강 뒤 전체 50건은 다룸 23건, 일부 14건, 없음 13건입니다. 클라우드 스토리지(3.3)는 모두 메워졌고, PostgreSQL 쓰기 경로·튜닝 파라미터·실습은 새 문서 세 편을 쓰기 전까지 비어 있습니다.

| 소절 | 다룸 | 일부 | 없음 | 합계 |
|---|---:|---:|---:|---:|
| 3.1 쓰기 경로와 내구성 | 2 | 3 | 2 | 7 |
| 3.2 스토리지 성능 개념 | 3 | 3 | 0 | 6 |
| 3.3 클라우드 스토리지 | 8 | 0 | 0 | 8 |
| 3.4 진단 도구와 뷰 | 7 | 4 | 3 | 14 |
| 3.5 설정 파라미터와 운영 판단 | 2 | 1 | 3 | 6 |
| 3.6 실습 4개 | 0 | 2 | 2 | 4 |
| 3.7 학습 자료와 토이 프로젝트 | 1 | 1 | 3 | 5 |
| 합계 | 23 | 14 | 13 | 50 |

점검 당시 집계는 다룸 17건, 일부 15건, 없음 18건이었고, 보강으로 아홉 건의 판정이 바뀌었습니다.

- 다룸으로 올라간 여섯 건: Instance Store 명칭, EBS 볼륨 유형, gp2 버스트 크레딧, CloudWatch 수집 해상도, 볼륨과 인스턴스 대역폭을 세트로 보는 원칙, 소모성 Replica 설계입니다.
- 없음에서 일부로 올라간 세 건: `track_io_timing`, postgres_exporter, AWS EBS 문서입니다.
- 키워드 행이나 작성 후보 표기만 생긴 항목(`pg_stat_io`·체크포인트 파라미터·pgbench·fio 등)은 본문이 없어 판정을 올리지 않았습니다.

### 없음 건 요약

- 3.1 쓰기 경로와 내구성
  - 체크포인트가 더티 페이지를 몰아 쓰는 I/O 스파이크
  - `fsync = off` 가 데이터 유실 위험인 금지 설정
- 3.4 진단 도구와 뷰
  - `pg_stat_io`(PG 16+)
  - `pg_stat_activity` 의 IO 대기 이벤트(`DataFileRead`·`WALWrite`·`WALSync`)
  - `pg_stat_bgwriter` 의 `checkpoints_req` 와 PG 17 `pg_stat_checkpointer`
- 3.5 설정 파라미터와 운영 판단
  - `effective_io_concurrency` 상향
  - `max_wal_size`·`checkpoint_timeout`·`checkpoint_completion_target` 로 체크포인트 쓰기 펼치기
  - 프로비저닝 파이프라인에 fio 기준선 측정 단계
- 3.6 실습 4개
  - 실습 2: pgbench 부하 중 wait_event 집계와 `pg_stat_io`
  - 실습 3: `max_wal_size` 로 체크포인트 스파이크 재현과 비교
- 3.7 학습 자료와 토이 프로젝트
  - 『PostgreSQL 14 Internals』 (Egor Rogov, Postgres Professional, 2022–2023, ISBN 978-5-6045970-4-0, PDF 무료: https://edu.postgrespro.com/postgresql_internals-14_en.pdf)
  - PostgreSQL Monitoring Database Activity 문서
  - 토이 프로젝트: fio + pgbench + exporter + Grafana 로 EBS 대 NVMe 비교

### 일부 건과 빠진 부분

- shared_buffers 와 메모리에서 페이지 수정: 01-05 가 `Buffers: shared hit/read` 를 `shared_buffers` 기준으로 바로잡았습니다. `shared_buffers` 가 하는 일, 더티 페이지, WAL 버퍼 구조는 없습니다.
- WAL 로 랜덤 쓰기를 순차 쓰기로 바꾸는 논거: WAL 이 append-only 라는 설명은 있습니다. 「데이터 파일 랜덤 쓰기 대신 로그 순차 쓰기」라는 비용 논거는 적혀 있지 않습니다.
- WAL 동기 기록과 커밋 지연: `synchronous_commit` 단계, WAL 플러시 횟수가 줄면 빨라진다는 사실은 있습니다. `WALWrite`·`WALSync` 대기, `wal_sync_method`, 그룹 커밋은 없습니다.
- 동기 쓰기가 많은 DB 는 저지연 스토리지가 유리: 랜덤 요청은 지연 민감이라는 일반 설명만 있습니다. WAL 동기 쓰기와 스토리지 지연을 잇는 서술은 없습니다.
- 클라우드 할당 IOPS·처리량 한도의 스로틀링: 볼륨 한도와 인스턴스 합산 한도의 원리는 11-01 에 들어갔습니다. 한도를 넘긴 I/O 가 큐잉·스로틀되는 동작과 인스턴스 유형별 수치는 없습니다.
- 8KB 페이지 랜덤 I/O 와 벤더 큰 블록 순차 벤치마크 함정: 벤치마크 오류 유형과 「IOPS 는 동등하지 않다」는 있습니다. PostgreSQL 8KB 페이지 랜덤 I/O 와 벤더 수치를 연결한 서술은 없습니다.
- fio 기준선(8KB 랜덤·`--fsync`·clat p99): fio 가 도구 표 한 줄에 있습니다. 명령·옵션·clat 읽는 법은 없습니다. `dd` 시트가 쓰기 처리량을 `fdatasync` 로 재는 방법을 다룹니다.
- `track_io_timing` 과 `I/O Timings` 줄: 01-05 가 켜면 읽기 시간이 찍힌다고만 적습니다. 켜는 법과 계획 노드에 찍히는 모양은 없습니다.
- node_exporter 디스크 지표와 Grafana: `await`·큐 길이 PromQL 예는 08-01 에 들어갔습니다. Grafana 대시보드는 없습니다.
- postgres_exporter: 수집기 이름 규칙과 기본 켜짐·꺼짐은 08-01 에 있습니다. 체크포인트·WAL 지표를 읽는 법과 설치·접속 설정은 없습니다.
- `random_page_cost` 4.0 을 SSD 에 맞춰 낮추기: 이름이 한 번 나오고 DBA 점검 대상이라고만 적혀 있습니다. 기본값·낮추는 근거·효과는 없습니다.
- 실습 1: fio 8KB 랜덤 I/O + fsync 기준선과 `iostat -xz`: `dd` 쓰기와 `iostat` 관찰은 있습니다. fio 실행과 clat 99th 기록은 없습니다.
- 실습 4: `track_io_timing` + EXPLAIN + `random_page_cost` 비교: EXPLAIN 읽는 법은 설명이고 실습은 아닙니다. 파라미터를 바꿔 계획이 바뀌는지 보는 실습은 없습니다.
- AWS EBS-optimized instances·EBS volume types 문서: gp3·gp2·io2 한도와 인스턴스 합산 규칙은 11-01 갱신 블록에 들어갔습니다. 문서 단위 정독 노트는 아닙니다.



## 3. 항목별 대조표

> 입력의 항목을 일곱 소절로 나눴습니다. 근거는 저장소 상대 링크에 줄 번호를 붙였고, 판정이 다룸인 항목은 빠진 것이 없어 「—」로 둡니다(근거에 추론이 섞인 항목은 비고에 적었습니다).


### 3.1 쓰기 경로와 내구성

다룸 2건, 일부 3건, 없음 2건입니다.

| 항목 | 판정 | 근거 | 빠진 것·비고 |
|---|:---:|---|---|
| shared_buffers 와 메모리에서 페이지 수정 | 일부 | [DDIA 04-03](../05_data/book/designing-data-intensive-applications/04-03.B-tree%EC%99%80%20LSM%20%EB%B9%84%EA%B5%90.md):64, [01-05 인덱스 이론](../05_data/01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md):234, [01-05 인덱스 이론](../05_data/01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md):234-236 | 01-05 가 `Buffers: shared hit/read` 를 `shared_buffers` 기준으로 바로잡았습니다. `shared_buffers` 가 하는 일, 더티 페이지, WAL 버퍼 구조는 없습니다 |
| WAL 선기록과 크래시 복구 | 다룸 | [DDIA 04-03](../05_data/book/designing-data-intensive-applications/04-03.B-tree%EC%99%80%20LSM%20%EB%B9%84%EA%B5%90.md):62·66, [03-04 WAL 패턴](../05_data/01_foundation/03-04.WAL%20%ED%8C%A8%ED%84%B4.md) | — |
| WAL 로 랜덤 쓰기를 순차 쓰기로 바꾸는 논거 | 일부 | [DDIA 04-03](../05_data/book/designing-data-intensive-applications/04-03.B-tree%EC%99%80%20LSM%20%EB%B9%84%EA%B5%90.md):62, [DDIA 04-02](../05_data/book/designing-data-intensive-applications/04-02.LSM%20%EC%A0%80%EC%9E%A5%20%EC%97%94%EC%A7%84.md):67 | WAL 이 append-only 라는 설명은 있습니다. 「데이터 파일 랜덤 쓰기 대신 로그 순차 쓰기」라는 비용 논거는 적혀 있지 않습니다 |
| WAL 동기 기록과 커밋 지연 | 일부 | [bytebytego 01-01](../03_architecture/book/bytebytego-system-design/01-01.%EA%B2%A9%EB%A6%AC%20%EC%88%98%EC%A4%80%EA%B3%BC%20%EB%82%99%EA%B4%80%EC%A0%81%20%EC%9E%A0%EA%B8%88%EC%9D%B4%20%EB%8F%99%EC%8B%9C%20%EC%93%B0%EA%B8%B0%EC%9D%98%20%EC%9D%B4%EC%83%81%20%ED%98%84%EC%83%81%EC%9D%84%20%EB%A7%89%EA%B3%A0%20%EB%8D%B0%EC%9D%B4%ED%84%B0%20%EB%AA%A8%EC%96%91%EC%9D%B4%20%EB%8D%B0%EC%9D%B4%ED%84%B0%EB%B2%A0%EC%9D%B4%EC%8A%A4%20%EC%A2%85%EB%A5%98%EB%A5%BC%20%EA%B3%A0%EB%A5%B8%EB%8B%A4.md):182, [DDIA 04-03](../05_data/book/designing-data-intensive-applications/04-03.B-tree%EC%99%80%20LSM%20%EB%B9%84%EA%B5%90.md):64, [06_operations 01-02](../05_data/06_operations/01-02.DB%20%EB%8D%A4%ED%94%84%EC%99%80%20%EB%A1%9C%EC%BB%AC%20%EC%9D%B4%EA%B4%80%20%28%EC%8B%AC%ED%99%94%29.md):154 | `synchronous_commit` 단계, WAL 플러시 횟수가 줄면 빨라진다는 사실은 있습니다. `WALWrite`·`WALSync` 대기, `wal_sync_method`, 그룹 커밋은 없습니다 |
| 체크포인트가 더티 페이지를 몰아 쓰는 I/O 스파이크 | 없음 | PostgreSQL 체크포인트 설명이 없습니다. 이름만 같은 문서가 있습니다: [flats 01-01 SQLite WAL](../10_AI/project/flats/01-01.Immutable%20artifact%C2%B7content%20hash%C2%B7SQLite%20WAL.md), [mastering_prometheus 03-02](../06_observability/book/mastering_prometheus/03-02.TSDB%20%EC%93%B0%EA%B8%B0%20%EA%B2%BD%EB%A1%9C.md), [data-keywords](../05_data/data-keywords.md):102-103 는 키워드 행과 작성 후보 표기뿐입니다 | PostgreSQL 의 체크포인트 주기·`max_wal_size` 트리거·스파이크 원리. 다른 시스템의 체크포인트는 개념이 다릅니다 |
| fsync 로 디스크 기록을 보장 | 다룸 | [DDIA 08-01](../05_data/book/designing-data-intensive-applications/08-01.ACID%EC%99%80%20%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98%20%EA%B0%9C%EC%9A%94.md):68, [01-04 트랜잭션과 격리 수준](../05_data/01_foundation/01-04.%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98%EA%B3%BC%20%EA%B2%A9%EB%A6%AC%20%EC%88%98%EC%A4%80.md):58, [systems-performance 08-01](../02_os/book/systems-performance/08-01.%ED%8C%8C%EC%9D%BC%20%EC%8B%9C%EC%8A%A4%ED%85%9C%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):122, [dd 참조 시트](../02_os/docs/cmd/storage/dd.md):517 | — |
| `fsync = off` 가 데이터 유실 위험인 금지 설정 | 없음 | [DDIA 08-01](../05_data/book/designing-data-intensive-applications/08-01.ACID%EC%99%80%20%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98%20%EA%B0%9C%EC%9A%94.md):68 는 fsync 오동작에 관한 일반론입니다, [data-keywords](../05_data/data-keywords.md):103 는 `fsync` 를 이름만 올린 키워드 행입니다 | `fsync` 파라미터와 끄면 크래시 뒤 손상될 수 있다는 경고가 없습니다 |

### 3.2 스토리지 성능 개념

다룸 3건, 일부 3건, 없음 0건입니다.

| 항목 | 판정 | 근거 | 빠진 것·비고 |
|---|:---:|---|---|
| IOPS 대 지연(IOPS 만으로는 비교 불가) | 다룸 | [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):146-148, [os-keywords](../02_os/os-keywords.md):99 | — |
| p99 꼬리 지연이 체감 성능을 정한다 | 다룸 | [DDIA 02-02](../05_data/book/designing-data-intensive-applications/02-02.%EC%84%B1%EB%8A%A5%20%E2%80%94%20%EC%9D%91%EB%8B%B5%20%EC%8B%9C%EA%B0%84%EA%B3%BC%20%EC%B2%98%EB%A6%AC%EB%9F%89.md):21, [os-keywords](../02_os/os-keywords.md):110, [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):112 | — |
| 동기 쓰기가 많은 DB 는 저지연 스토리지가 유리 | 일부 | [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):148 | 랜덤 요청은 지연 민감이라는 일반 설명만 있습니다. WAL 동기 쓰기와 스토리지 지연을 잇는 서술은 없습니다 |
| 큐 깊이와 포화로 지연이 급증 | 다룸 | [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):120-124·172, [os-keywords](../02_os/os-keywords.md):99 | — |
| 클라우드 할당 IOPS·처리량 한도의 스로틀링 | 일부 | [systems-performance 11-02](../02_os/book/systems-performance/11-02.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%ED%95%98%EB%93%9C%EC%9B%A8%EC%96%B4%20%EA%B0%80%EC%83%81%ED%99%94.md):206, [cgroup v2](../02_os/docs/kernel/01-01.cgroup%20v2.md):91, [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):169-171 | 볼륨 한도와 인스턴스 합산 한도의 원리는 11-01 갱신 블록에 들어갔습니다. 한도를 넘긴 I/O 가 큐잉·스로틀되는 동작과 인스턴스 유형별 수치는 없습니다(표가 자주 바뀌어 옮기지 않았습니다) |
| 8KB 페이지 랜덤 I/O 와 벤더 큰 블록 순차 벤치마크 함정 | 일부 | [systems-performance 12-01](../02_os/book/systems-performance/12-01.%EB%B2%A4%EC%B9%98%EB%A7%88%ED%82%B9%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%ED%9A%A8%EA%B3%BC%EC%A0%81%20%EB%B2%A4%EC%B9%98%EB%A7%88%ED%82%B9%C2%B7%EC%8B%A4%ED%8C%A8%2016%EA%B0%80%EC%A7%80.md):80·84·105, [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):146, [systems-performance 09-04](../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md):86 | 벤치마크 오류 유형과 「IOPS 는 동등하지 않다」는 있습니다. PostgreSQL 8KB 페이지 랜덤 I/O 와 벤더 수치를 연결한 서술은 없습니다 |

### 3.3 클라우드 스토리지

다룸 8건, 일부 0건, 없음 0건입니다.

| 항목 | 판정 | 근거 | 빠진 것·비고 |
|---|:---:|---|---|
| EBS 는 네트워크 경유라 지연이 늘고 변동 | 다룸 | [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):162-167·239, [DDIA 01-03](../05_data/book/designing-data-intensive-applications/01-03.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20vs%20%EC%85%80%ED%94%84%20%ED%98%B8%EC%8A%A4%ED%8C%85.md):109 | — |
| 이웃 간섭(noisy neighbor) | 다룸 | [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):31, [container-security 01-01](../08_cloud/book/container-security/01-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%B3%B4%EC%95%88%20%EC%9C%84%ED%98%91%20%E2%80%94%20%EC%9C%84%ED%98%91%20%EB%AA%A8%EB%8D%B8%EB%B6%80%ED%84%B0%20%EB%B3%B4%EC%95%88%20%EC%9B%90%EC%B9%99%EA%B9%8C%EC%A7%80.md):152 | — |
| 로컬 NVMe 의 PCIe 직결 저지연 | 다룸 | [systems-performance 09-02](../02_os/book/systems-performance/09-02.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md):133-137 | — |
| 로컬 디스크는 휘발성 | 다룸 | [DDIA 01-03](../05_data/book/designing-data-intensive-applications/01-03.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20vs%20%EC%85%80%ED%94%84%20%ED%98%B8%EC%8A%A4%ED%8C%85.md):107 | — |
| Instance Store 라는 AWS 명칭 | 다룸 | [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):171, [DDIA 06-02](../05_data/book/designing-data-intensive-applications/06-02.%EB%85%B8%EB%93%9C%20%EC%9E%A5%EC%95%A0%20%EC%B2%98%EB%A6%AC%EC%99%80%20%EB%B3%B5%EC%A0%9C%20%EB%A1%9C%EA%B7%B8.md):44, [k8s-keywords](../08_cloud/k8s-keywords.md):94 | — |
| EBS 볼륨 유형(gp2·gp3·io2)과 Provisioned IOPS | 다룸 | [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):167, [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):169, [k8s-keywords](../08_cloud/k8s-keywords.md):94 | — |
| gp2 버스트 크레딧 소진 뒤 성능 급락 | 다룸 | [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):169, [k8s-keywords](../08_cloud/k8s-keywords.md):94 | 크레딧이 바닥난 뒤 기준 성능이 상한이 된다는 문장은 AWS 문서에 직접 없고 크레딧 규칙에서 읽어 낸 추론이며, 11-01 각주에 그렇게 적었습니다 |
| PV·StorageClass 로 클라우드 디스크와 노드 로컬 볼륨 고르기 | 다룸 | [kubernetes-in-action 10-01](../08_cloud/book/kubernetes-in-action/10-01.PV%C2%B7PVC%C2%B7StorageClass%EC%99%80%20%EB%8F%99%EC%A0%81%20%ED%94%84%EB%A1%9C%EB%B9%84%EC%A0%80%EB%8B%9D.md):138·513, [kubernetes-in-action 10-02](../08_cloud/book/kubernetes-in-action/10-02.%EC%A0%95%EC%A0%81%20%ED%94%84%EB%A1%9C%EB%B9%84%EC%A0%80%EB%8B%9D%EA%B3%BC%20node-local%20%EB%B3%BC%EB%A5%A8.md) | — |

### 3.4 진단 도구와 뷰

다룸 7건, 일부 4건, 없음 3건입니다.

| 항목 | 판정 | 근거 | 빠진 것·비고 |
|---|:---:|---|---|
| iostat 의 await·aqu-sz·%util·r_await·w_await | 다룸 | [systems-performance 09-04](../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md):70-84, [iostat 참조 시트](../02_os/docs/cmd/resource/iostat.md):117·133, [bytebytego 06-02](../03_architecture/book/bytebytego-system-design/06-02.%EB%B0%B0%ED%8F%AC%20%EC%A0%84%EB%9E%B5%EC%9D%80%20%EC%83%88%20%EB%B2%84%EC%A0%84%EC%9D%84%20%EC%96%BC%EB%A7%88%EB%82%98%20%EC%A1%B0%EA%B8%88%EC%94%A9%20%EB%82%B4%EB%B3%B4%EB%82%BC%EC%A7%80%20%EC%A0%95%ED%95%98%EA%B3%A0%20%EC%9E%A5%EC%95%A0%20%EB%8C%80%EC%9D%91%EC%9D%80%20%EC%A7%84%EB%8B%A8%20%EB%8F%84%EA%B5%AC%EC%99%80%20%EC%82%AC%ED%9B%84%20%EA%B2%80%ED%86%A0%EB%A1%9C%20%EC%9D%B4%EC%96%B4%EC%A7%84%EB%8B%A4.md):158 | — |
| `svctm` 이 사라진 이유와 await 해석 | 다룸 | [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):104, [systems-performance 09-04](../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md):98 | 입력은 「await 와 svctm 간극으로 판단」이라 하지만 이 지표는 제거됐습니다. 4절 참고 |
| %util 100% 가 한계가 아니고 포화는 큐 길이 | 다룸 | [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):154-174 | — |
| 평균이 가리는 분포와 꼬리 | 다룸 | [systems-performance 09-04](../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md):28·161 | — |
| CloudWatch 1분 평균 뒤 마이크로버스트를 iostat 으로 교차 검증 | 다룸 | [systems-performance 09-04](../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md):28, [systems-performance 09-04](../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md):88 | — |
| CPU 가 낮은데 느리면 I/O 대기부터 확인 | 다룸 | [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):182, [vmstat 참조 시트](../02_os/docs/cmd/resource/vmstat.md):94, [시그널 모델 USE](../06_observability/01_Foundations/01-03.%EC%8B%9C%EA%B7%B8%EB%84%90%20%EB%AA%A8%EB%8D%B8%20%E2%80%94%20Golden%20Signals%2C%20RED%2C%20USE.md):23 | — |
| `pg_stat_io`(PG 16+) | 없음 | [data-keywords](../05_data/data-keywords.md):104 는 이름·버전·공식 문서 링크만 담은 키워드 행입니다 | 뷰 개요, 백엔드·체크포인터별 reads·writes·extends·fsyncs 읽는 법 |
| `pg_stat_activity` 의 IO 대기 이벤트(`DataFileRead`·`WALWrite`·`WALSync`) | 없음 | [01-04 트랜잭션과 격리 수준](../05_data/01_foundation/01-04.%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98%EA%B3%BC%20%EA%B2%A9%EB%A6%AC%20%EC%88%98%EC%A4%80.md):72 는 `xmin horizon` 이야기입니다, [data-keywords](../05_data/data-keywords.md):104 는 이름만 올린 키워드 행입니다 | `wait_event` 로 I/O 대기를 세는 법 |
| `pg_stat_bgwriter` 의 `checkpoints_req` 와 PG 17 `pg_stat_checkpointer` | 없음 | [data-keywords](../05_data/data-keywords.md):104 는 `pg_stat_checkpointer`(17+) 이름만 올린 키워드 행입니다 | 강제 체크포인트 비율 감시와 버전별 컬럼명 차이 |
| fio 기준선(8KB 랜덤·`--fsync`·clat p99) | 일부 | [systems-performance 09-03](../02_os/book/systems-performance/09-03.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%A9%EB%B2%95%EB%A1%A0%C2%B7%EC%8B%9C%EA%B0%81%ED%99%94%C2%B7%EC%8B%A4%ED%97%98%C2%B7%ED%8A%9C%EB%8B%9D.md):136-145, [dd 참조 시트](../02_os/docs/cmd/storage/dd.md):517-558, [cmd README](../02_os/docs/cmd/README.md):210-216 와 [os-keywords](../02_os/os-keywords.md):101 의 작성 후보 표기 | fio 가 도구 표 한 줄에 있습니다. 명령·옵션·clat 읽는 법은 없습니다. `dd` 시트가 쓰기 처리량을 `fdatasync` 로 재는 방법을 다룹니다 |
| `EXPLAIN (ANALYZE, BUFFERS)` 의 shared hit 대 read | 다룸 | [01-05 인덱스 이론](../05_data/01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md):234, [data-keywords](../05_data/data-keywords.md):97 | — |
| `track_io_timing` 과 `I/O Timings` 줄 | 일부 | [01-05 인덱스 이론](../05_data/01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md):236 | 01-05 가 켜면 읽기 시간이 함께 찍힌다고만 적습니다. 켜는 법과 `I/O Timings` 줄이 계획 노드에 찍히는 모양은 없습니다 |
| node_exporter 디스크 지표와 Grafana | 일부 | [Node Exporter 08-01](../06_observability/book/mastering_prometheus/08-01.Node%20Exporter%20%E2%80%94%20exporter%20%EC%9D%98%20%ED%95%B4%EB%B6%80%EC%99%80%20collector.md):236-238, [Node Exporter 08-01](../06_observability/book/mastering_prometheus/08-01.Node%20Exporter%20%E2%80%94%20exporter%20%EC%9D%98%20%ED%95%B4%EB%B6%80%EC%99%80%20collector.md):247-265 | `await`·큐 길이 PromQL 예는 08-01 에 들어갔습니다. Grafana 대시보드는 없습니다 |
| postgres_exporter | 일부 | [Node Exporter 08-01](../06_observability/book/mastering_prometheus/08-01.Node%20Exporter%20%E2%80%94%20exporter%20%EC%9D%98%20%ED%95%B4%EB%B6%80%EC%99%80%20collector.md):267-273 | 08-01 이 수집기 이름 규칙과 기본 켜짐·꺼짐을 적습니다. 체크포인트·WAL 지표를 읽는 법과 설치·접속 설정은 없습니다 |

### 3.5 설정 파라미터와 운영 판단

다룸 2건, 일부 1건, 없음 3건입니다.

| 항목 | 판정 | 근거 | 빠진 것·비고 |
|---|:---:|---|---|
| `random_page_cost` 4.0 을 SSD 에 맞춰 낮추기 | 일부 | [01-05 인덱스 이론](../05_data/01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md):238, [data-keywords](../05_data/data-keywords.md):105 (키워드 행) | 이름이 한 번 나오고 DBA 점검 대상이라고만 적혀 있습니다. 기본값·낮추는 근거·효과는 없습니다 |
| `effective_io_concurrency` 상향 | 없음 | [data-keywords](../05_data/data-keywords.md):105 는 이름과 공식 문서 링크만 담은 키워드 행입니다 | 비동기 prefetch 와 SSD 병렬성 |
| `max_wal_size`·`checkpoint_timeout`·`checkpoint_completion_target` 로 체크포인트 쓰기 펼치기 | 없음 | [data-keywords](../05_data/data-keywords.md):103 는 이름과 공식 문서 링크만 담은 키워드 행입니다 | 세 파라미터의 역할과 조합 |
| IOPS 만 올리지 말고 볼륨 스펙과 인스턴스 대역폭을 세트로 | 다룸 | [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):167, [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):171 | — |
| Primary 는 EBS, Replica 는 로컬 NVMe 로 두고 소모성으로 재복제 | 다룸 | [DDIA 06-02](../05_data/book/designing-data-intensive-applications/06-02.%EB%85%B8%EB%93%9C%20%EC%9E%A5%EC%95%A0%20%EC%B2%98%EB%A6%AC%EC%99%80%20%EB%B3%B5%EC%A0%9C%20%EB%A1%9C%EA%B7%B8.md):21·78, [DDIA 01-03](../05_data/book/designing-data-intensive-applications/01-03.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20vs%20%EC%85%80%ED%94%84%20%ED%98%B8%EC%8A%A4%ED%8C%85.md):107, [DDIA 06-02](../05_data/book/designing-data-intensive-applications/06-02.%EB%85%B8%EB%93%9C%20%EC%9E%A5%EC%95%A0%20%EC%B2%98%EB%A6%AC%EC%99%80%20%EB%B3%B5%EC%A0%9C%20%EB%A1%9C%EA%B7%B8.md):44 | 승격 후보 논리는 추론이라고 본문에 적었고, 「20배」 수치는 옮기지 않았습니다 |
| 프로비저닝 파이프라인에 fio 기준선 측정 단계 | 없음 | 검색 결과가 없습니다 | 배포 전 기준선 측정과 합격 기준 |

### 3.6 실습 4개

다룸 0건, 일부 2건, 없음 2건입니다.

| 항목 | 판정 | 근거 | 빠진 것·비고 |
|---|:---:|---|---|
| 실습 1: fio 8KB 랜덤 I/O + fsync 기준선과 `iostat -xz` | 일부 | [dd 참조 시트](../02_os/docs/cmd/storage/dd.md):517-558, [iostat 참조 시트](../02_os/docs/cmd/resource/iostat.md):338, [cmd README](../02_os/docs/cmd/README.md):210-216 의 작성 후보 표기 | `dd` 쓰기와 `iostat` 관찰은 있습니다. fio 실행과 clat 99th 기록은 없습니다 |
| 실습 2: pgbench 부하 중 wait_event 집계와 `pg_stat_io` | 없음 | [06_operations README](../05_data/06_operations/README.md):32-38 의 작성 후보 표기만 있습니다 | PostgreSQL 16+ 컨테이너, 부하, 두 뷰 집계 쿼리 |
| 실습 3: `max_wal_size` 로 체크포인트 스파이크 재현과 비교 | 없음 | [06_operations README](../05_data/06_operations/README.md):32-38 의 작성 후보 표기만 있습니다 | 작은 값 대 큰 값 비교와 `iostat` 상관 |
| 실습 4: `track_io_timing` + EXPLAIN + `random_page_cost` 비교 | 일부 | [01-05 인덱스 이론](../05_data/01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md):234·238 | EXPLAIN 읽는 법은 설명이고 실습은 아닙니다. 파라미터를 바꿔 계획이 바뀌는지 보는 실습은 없습니다 |

### 3.7 학습 자료와 토이 프로젝트

다룸 1건, 일부 1건, 없음 3건입니다.

| 항목 | 판정 | 근거 | 빠진 것·비고 |
|---|:---:|---|---|
| 『Systems Performance』 | 다룸 | [systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md), [systems-performance 09-04](../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md), [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md) | 09·11장 노트가 있습니다 |
| 『PostgreSQL 14 Internals』 | 없음 | 책 노트가 없습니다. `data-keywords` 의 「Database Internals」 는 다른 책(Petrov)입니다 | 키워드 102·103행에 이름을 올렸습니다. 서지는 Egor Rogov, Postgres Professional, 2022–2023, PDF 무료로 1차 자료(판권면)에서 확인했습니다 |
| PostgreSQL Monitoring Database Activity 문서 | 없음 | [data-keywords](../05_data/data-keywords.md):104 는 문서 링크만 건 키워드 행이고, [01-05 인덱스 이론](../05_data/01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md):236 의 각주가 `blks_hit` 와 `BUFFERS` 만 인용합니다 | — |
| AWS EBS-optimized instances·EBS volume types 문서 | 일부 | [systems-performance 11-01](../02_os/book/systems-performance/11-01.%ED%81%B4%EB%9D%BC%EC%9A%B0%EB%93%9C%20%EC%BB%B4%ED%93%A8%ED%8C%85%20%E2%80%94%20%EB%B0%B0%EA%B2%BD.md):169-171, [k8s-keywords](../08_cloud/k8s-keywords.md):94 | 두 문서의 수치와 합산 규칙은 11-01 갱신 블록에 들어갔습니다. 문서 단위 정독 노트는 아닙니다 |
| 토이 프로젝트: fio + pgbench + exporter + Grafana 로 EBS 대 NVMe 비교 | 없음 | 통합 프로젝트가 없습니다. 구성 요소는 node_exporter 표뿐입니다 | — |


### 3.8 키워드 문서와 README 행

위 항목들이 키워드 문서와 폴더 README 에 올라 있는지 따로 봤습니다. 아래는 보강 뒤 상태이고, 점검 당시에는 EBS·`pg_stat_io`·fio·파라미터 행이 없었습니다.

| 개념 | 키워드·README 상태 | 근거 |
|---|---|---|
| WAL | 키워드 행에 DDIA 04-03·WAL 패턴 링크가 걸림. 05_data README 는 WAL 을 `01_foundation/` 담당으로 적음 | [data-keywords](../05_data/data-keywords.md):89 |
| 체크포인트·버퍼 풀 | 키워드 행은 있으나 링크 칸이 비어 있음(받을 노트가 아직 없음). 작성 후보 표기만 있음 | [data-keywords](../05_data/data-keywords.md):102, [01_foundation README](../05_data/01_foundation/README.md):33-41
| block I/O·IOPS·큐 깊이·fsync | 행 있음, 09-01 링크 | [os-keywords](../02_os/os-keywords.md):99 |
| tail latency·P99 | 행 있음 | [os-keywords](../02_os/os-keywords.md):110 |
| USE·RED | 행 있음 | [os-keywords](../02_os/os-keywords.md):95, [observability-keywords](../06_observability/observability-keywords.md):35 |
| iostat·biolatency 같은 디스크 관측 도구 | 키워드 행 있음(09-04·iostat 시트 링크). cmd README 에는 iostat 행이 있음 | [cmd README](../02_os/docs/cmd/README.md):137 |, [os-keywords](../02_os/os-keywords.md):100
| EXPLAIN ANALYZE | 행 있음. `BUFFERS` 는 행에 없음 | [data-keywords](../05_data/data-keywords.md):97 |
| PV·PVC·StorageClass | 행 있음 | [k8s-keywords](../08_cloud/k8s-keywords.md):93 |
| EBS·gp3·io2·Instance Store·로컬 NVMe | k8s-keywords 에 행 있음(11-01·AWS 문서 링크). 다른 키워드 문서에는 행 없음 | [k8s-keywords](../08_cloud/k8s-keywords.md):94
| `pg_stat_io`·wait event·`pg_stat_checkpointer`·`track_io_timing` | 행 있음(이름·버전·공식 문서 링크만) | [data-keywords](../05_data/data-keywords.md):104
| fio·pgbench·postgres_exporter | fio 행 있음(작성 후보 표기). pgbench 는 06_operations README 의 작성 후보에만 있음. postgres_exporter 행은 어느 키워드 문서에도 없음 | [os-keywords](../02_os/os-keywords.md):101, [06_operations README](../05_data/06_operations/README.md):32-38
| `random_page_cost`·`effective_io_concurrency`·체크포인트 파라미터 | 행 있음(이름과 공식 문서 링크만) | [data-keywords](../05_data/data-keywords.md):103·105
| 새 문서 세 편(체크포인트·fio 시트·pgbench 실습) | 세 폴더 README 의 「작성 후보」 절에 예정 이름·범위·근거 노트·점검 링크로 적음. 파일은 없음 | [01_foundation README](../05_data/01_foundation/README.md):33-41, [06_operations README](../05_data/06_operations/README.md):32-38, [cmd README](../02_os/docs/cmd/README.md):210-216 |



## 4. 찾은 노트 간 어긋남

> 대조하다 찾은 어긋남은 한 곳이고, 확인이 필요한 서술이 한 곳 있습니다. 점검 때는 고치지 않았고, 두 곳 모두 같은 날 5절 결정에 따라 바로잡았습니다.

### `svctm` 표기

systems-performance 노트는 `svctm` 이 부정확해 제거됐다고 적습니다([systems-performance 09-01](../02_os/book/systems-performance/09-01.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%B0%EA%B2%BD%C2%B7%EB%AA%A8%EB%8D%B8%C2%B7%ED%95%B5%EC%8B%AC%20%EA%B0%9C%EB%85%90.md):104, [systems-performance 09-04](../02_os/book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md):98).

반면 [jpf_java-performance 03-01](../01_language/book/jpf_java-performance/03-01.OS%20%EB%A0%88%EB%B2%A8%20%EB%8F%84%EA%B5%AC%20%E2%80%94%20CPU%C2%B7%EB%94%94%EC%8A%A4%ED%81%AC%C2%B7%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC.md)의 100·116행 `iostat -x` 출력 예에는 `svctm` 열이 그대로 있습니다. 옛 sysstat 출력이라는 설명이 없어서, 이 열을 읽으려는 독자가 현재 도구에서 못 찾을 수 있습니다.

### `Buffers: read` 의 뜻

[01-05 인덱스 이론](../05_data/01_foundation/01-05.%EC%9D%B8%EB%8D%B1%EC%8A%A4%20%EC%9D%B4%EB%A1%A0.md):234 는 `read` 를 「디스크에서 가져온 페이지 수」라고 적고 `shared_buffers` 조정을 답으로 듭니다. `read` 가 OS 페이지 캐시에서 온 경우를 가르는지는 이 창에서 PostgreSQL 문서로 확인하지 못했습니다. 보강 때 PostgreSQL 16 문서와 대조했습니다. 문서는 `blks_hit` 에 운영체제 파일시스템 캐시가 들어가지 않는다고 적습니다. 그래서 01-05 는 `read` 에 운영체제 캐시 적중이 섞일 수 있다고 고쳤습니다.



## 5. 보강 후보

> 공백 건을 메우는 후보이며 모두 제안 상태입니다. 실제 수정은 사용자 승인 뒤 별도 작업으로 진행합니다.

2026-11-29 사용자 결정은 다음과 같습니다.

- 아래 새 파일 세 편은 만들지 않습니다. PostgreSQL 쓰기 경로와 체크포인트, `fio.md` 시트, pgbench 실습입니다.
- 세 편은 들어갈 폴더 README 의 「작성 후보」 절과 해당 키워드 행에 후보로만 적었습니다. 폴더는 `05_data/01_foundation`·`02_os/docs/cmd`·`05_data/06_operations` 입니다.
- 기존 노트에 넣는 짧은 흡수와 키워드 행은 진행합니다. 4절의 어긋남 두 곳도 같은 날 바로잡았습니다.
- 흡수와 키워드 행은 같은 날 끝났고 2절 집계는 그 뒤 상태입니다. 남은 것은 새 문서 세 편과 보류 한 행(프로비저닝 파이프라인·토이 프로젝트)입니다.

새 파일은 PostgreSQL 쓰기 경로 노트 한 편, fio 시트 한 편, 실습 한 편으로 줄였습니다.

PostgreSQL 책 노트가 `write/` 에 없고 `05_data/` 에 PostgreSQL 운영 폴더도 없습니다. 기존 폴더 관행은 `05_data/01_foundation/` 이 책에 매이지 않는 기초를, `02_os/docs/cmd/` 가 명령 시트를 맡는 구조입니다. 이를 따라 아래 자리를 제안합니다.

| 항목 | 방식 | 들어갈 자리 | 이유 |
|---|---|---|---|
| 체크포인트·`fsync=off`·`shared_buffers`·WAL 동기 기록과 커밋 지연·랜덤→순차 논거 | 새로 작성 | `05_data/01_foundation/03-05.PostgreSQL 쓰기 경로와 체크포인트.md`(번호는 02-xx 비어 있는지 확인 뒤 확정) | 3.1 의 7건 가운데 5건이 공백이고 한 흐름이라 한 편이 낫습니다. DDIA 04-03 §2 와 03-04 는 링크로 잇습니다 |
| `pg_stat_io`·wait event·`pg_stat_checkpointer`·`track_io_timing`·EXPLAIN `I/O Timings` | 같은 새 문서의 한 절 | 위 문서 뒤쪽 「어디서 보나」 절 | 버전별 컬럼명(PG 16·17·18)이 흔들려 1차 자료 확인이 필요합니다 |
| `random_page_cost`·`effective_io_concurrency`·체크포인트 파라미터 | 기존 문서에 흡수 | 같은 새 문서의 「설정」 절. `01-05.인덱스 이론` 236행은 링크만 추가 | 파라미터 하나하나는 짧아 따로 문서를 만들 만하지 않습니다 |
| fio 8KB 랜덤·fsync 기준선, 실습 1 | 새로 작성 | `02_os/docs/cmd/storage/fio.md`(cmd 시트 관행) | `dd` 시트가 같은 자리에 있고 fio 는 도구 표 한 줄뿐입니다 |
| 실습 2·3·4(pgbench, 체크포인트 비교, EXPLAIN 비교) | 새로 작성 | `05_data/06_operations/` 아래 실습 한 편 | 운영 폴더에 실습 문서 관행이 있습니다(01-0x 덤프 이관) |
| EBS 볼륨 유형·gp2 버스트 크레딧·Instance Store·인스턴스 EBS 대역폭 | 기존 문서에 흡수 | `systems-performance 11-01` 의 EBS 문단(166행 근처)에 갱신 블록 | 이 노트가 「원서 밖 보강」 갱신 블록 관행을 이미 씁니다. 수치는 AWS 문서로 확인합니다 |
| 평균이 가리는 마이크로버스트와 CloudWatch 해상도 | 기존 문서에 흡수 | `systems-performance 09-04` 의 평균 한계 문단 | 한 문장 보강으로 충분합니다 |
| node_exporter await·큐 지표, postgres_exporter | 기존 문서에 흡수 | `mastering_prometheus 08-01` 뒤 짧은 절 | exporter 해부 노트가 있어 같은 자리가 맞습니다 |
| Primary EBS + 소모성 Replica 설계 | 기존 문서에 흡수 | `DDIA 06-02` 에 링크로 잇고 새 PostgreSQL 문서에서 한 단락 | 설계 판단이라 새 파일을 만들지 않습니다. 「20배」 수치는 옮기지 않습니다 |
| 프로비저닝 파이프라인 fio 단계, 토이 프로젝트 | 보강 보류 | — | 학습 노트가 아니라 프로젝트 문서입니다. 위 문서들이 생긴 뒤 `10_AI/project/` 나 runners-lab 에서 결정합니다 |
| 책·문서 자료(PostgreSQL 14 Internals, Monitoring 문서, EBS 문서) | 키워드·README 행만 | `05_data/data-keywords.md` 의 해당 행 비고 | 책 노트를 쓰기 전에는 참고 열에 이름만 둡니다 |
| 키워드 링크 공란 채우기 | 키워드·README 행만 | `data-keywords` 89행 WAL 에 DDIA 04-03 링크, 102행은 새 문서 링크 | 이미 있는 노트로 바로 채울 수 있습니다 |
| 키워드 행 추가 | 키워드·README 행만 | `os-keywords` 에 iostat·biolatency·fio, `data-keywords` 에 체크포인트·`pg_stat_io`·`fsync`, `k8s-keywords` 에 EBS·Instance Store | 세 문서에 해당 행이 없습니다 |
| `svctm` 열 주석, `Buffers: read` 서술 | 기존 문서에 흡수 | jpf 03-01 100행 근처, `01-05` 234행 | 4절의 어긋남을 바로잡습니다 |



## 참고 자료

- [05_data MOC](../05_data/README.md): 데이터 폴더 구조와 `01_foundation/` 범위를 확인합니다.
- [02_os MOC](../02_os/README.md): systems-performance 노트와 cmd 시트 목록을 확인합니다.
- [06_observability MOC](../06_observability/README.md): exporter·시그널 모델 노트를 확인합니다.
- [08_cloud MOC](../08_cloud/README.md): PV·StorageClass 노트를 확인합니다.
- [PostgreSQL 16.0 릴리스 노트](https://www.postgresql.org/docs/release/16.0/): `pg_stat_io` 도입을 확인합니다.
- [PostgreSQL 17.0 릴리스 노트](https://www.postgresql.org/docs/release/17.0/): `pg_stat_checkpointer` 분리를 확인합니다.
- [AWS EBS 범용 SSD 문서](https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html): gp2 버스트 크레딧 수치를 확인합니다.
