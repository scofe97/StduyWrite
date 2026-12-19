---
title: fio 참조 시트
tags: [linux, cheatsheet, storage, fio, cli, reference]
status: draft
source:
  - fio 3.41 `fio --help`·`man fio` 원문 (Ubuntu 26.04.1 LTS VM, aarch64)
  - https://fio.readthedocs.io/en/latest/fio_doc.html
related:
  - ../README.md
  - ./dd.md
  - ./df·du.md
  - ../resource/iostat.md
  - ../../../book/systems-performance/09-03.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%A9%EB%B2%95%EB%A1%A0%C2%B7%EC%8B%9C%EA%B0%81%ED%99%94%C2%B7%EC%8B%A4%ED%97%98%C2%B7%ED%8A%9C%EB%8B%9D.md
  - ../../../book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md
  - ../../../book/systems-performance/12-02.%EB%B2%A4%EC%B9%98%EB%A7%88%ED%82%B9%20%E2%80%94%20%EB%B2%A4%EC%B9%98%EB%A7%88%ED%82%B9%20%EC%9C%A0%ED%98%95.md
updated: 2026-12-19
---

# fio 참조 시트

---

> 합성 입출력 부하를 만들어 처리량과 지연 백분위를 재는 `fio` 의 자주 쓰는 패턴과 작업 파일과 함정을 실측 출력과 함께 모았습니다.

## 개요

> `fio` 는 읽기·쓰기 패턴, 블록 크기, 큐 깊이, I/O 엔진을 지정해 스토리지 기준선을 재는 외부 바이너리입니다.

Debian 과 Ubuntu 는 `apt install fio` 로 설치합니다. RHEL 계열은 `dnf install fio` 로 설치합니다. 실측 환경은 OrbStack 의 Ubuntu 26.04.1 LTS VM(aarch64)입니다. 커널은 `7.2.12-orbstack-00394-gbecdd6130068` 이고 도구는 `fio-3.41` 과 `jq-1.8.1` 입니다.

macOS 에서는 `brew install fio` 로 설치합니다. 다만 `libaio` 와 `io_uring` 은 Linux 전용 I/O 엔진이라 macOS 에서 쓸 수 없습니다. macOS 에서 비동기 입출력을 재려면 `ioengine=posixaio` 를 지정합니다.[^ioengine-os]



## 핵심 문법

> `fio` 는 전역 옵션 뒤에 작업 옵션이나 작업 파일(`.fio`)을 붙여 부하의 방향·크기·동시성·출력 형식을 정합니다.

```bash
# 호출 형태 (fio --help 의 Usage 줄)
fio [options] [job options] <job file(s)>

# 순차 쓰기·읽기 처리량 기준선을 잰다 (순차 처리량 기준선)
fio --name=seq --filename=경로 --rw=write --bs=1m --direct=1 --iodepth=16

# 랜덤 읽기와 혼합 부하로 IOPS 와 지연 백분위를 잰다 (랜덤 IOPS 와 지연 측정)
fio --name=rand --rw=randrw --rwmixread=70 --bs=8k --numjobs=2 --group_reporting

# 블록마다 fsync 를 호출해 동기 쓰기 지연을 잰다 (DB WAL 동기 쓰기)
fio --name=wal --rw=write --bs=8k --direct=1 --fsync=1 --ioengine=psync

# 결과를 JSON 으로 내보내 jq 로 핵심 값을 뽑는다 (JSON 출력 파싱)
fio --name=jread --rw=randread --bs=8k --output-format=json --eta=never

# 작업 파일 문법만 검사한 뒤 실행한다 (작업 파일과 배치 수집)
fio --parse-only bench.fio
fio --eta=never bench.fio

# 세미콜론 구분 한 줄 형식으로 배치 수집한다 (작업 파일과 배치 수집)
fio --minimal --terse-version=3 --eta=never bench.fio
```

### 출력 핵심 지표

> 기본(`normal`) 출력에서 먼저 볼 지표입니다. 가운데 열은 「랜덤 IOPS 와 지연 측정」 의 `randread8k` 실측값입니다.[^metrics]

IOPS 는 초당 입출력 완료 횟수입니다. BW 는 초당 전송 대역폭입니다. `slat` 은 제출 지연이고 `clat` 은 완료 지연이며 `lat` 은 생성부터 완료까지의 전체 지연입니다.

```bash
# 지표                   실측값(randread8k)     뜻
# IOPS                   620k                   초당 완료한 입출력 요청 수
# BW                     4844MiB/s (5080MB/s)   초당 전송량. 2진(MiB)과 10진(MB)을 함께 찍는다
# slat (avg)             1194.63 nsec           커널에 요청을 제출하는 데 걸린 시간(동기 엔진 생략)
# clat (avg)             101799.27 nsec         제출 뒤 완료까지 시간(동기 엔진은 I/O 시간 포함)
# lat (avg)              102.99 usec            요청 생성부터 완료까지 합계 (slat + clat)
# clat p50               75 usec                완료 지연의 50번째 백분위(중앙값)
# clat p95               186 usec               완료 지연의 95번째 백분위
# clat p99               433 usec               완료 지연의 99번째 백분위
# clat p99.9             2024 usec              완료 지연의 99.9번째 백분위
# IO depths              32=100.0%              실행 중 유지한 큐 깊이 분포(2의 거듭제곱 구간)
# submit / complete      4=100.0%               한 번의 제출·완료 호출에서 묶은 개수 분포
# issued rwts            1860868,0,0,0          발행된 read, write, trim, sync 호출 횟수
# sync (avg, --fsync=1)  2978.96 usec           fsync·fdatasync 지연(「DB WAL 동기 쓰기」 값)
```



## 종료 코드

> 정상 종료는 `0` 입니다. 알 수 없는 옵션이나 잘못된 값이나 쓰기 방지 차단은 모두 `1` 로 끝납니다.[^exit]

```bash
# 0  정상 완료
# 1  알 수 없는 옵션, 옵션 파싱 오류, --readonly 위반 등

# 버전 출력은 0 으로 끝난다
fio --version >/dev/null; echo "rc=$?"    # rc=0

# 알 수 없는 옵션은 오류 메시지를 찍고 1 로 끝난다
fio --no-such-opt 2>&1 | head -n 1; echo "rc=${PIPESTATUS[0]}"
# fio: unrecognized option '--no-such-opt' / rc=1
```

파싱 오류와 쓰기 방지 차단은 「실습 준비」 로 `/tmp/fio-lab` 을 만든 뒤 확인했습니다. 잘못된 `--rw=bogus` 도 `fio: failed parsing rw=bogus` 와 `rc=1` 을 냈습니다.

```bash
# --readonly 는 쓰기·trim 패턴을 시작 전에 차단한다
fio \
  --readonly \
  --name=ro \
  --rw=write \
  --filename=/tmp/fio-lab/t.bin \
  --size=1m 2>&1; echo "rc=$?"
```

```bash
# 결과
fio: job <ro> has write or trim bit set, but fio is in read-only mode
Correct format for offending option
                  rw: IO direction
               alias: readwrite
                type: string (opt=bla)
             default: read
fio: failed parsing rw=write
        valid values: read       Sequential read
                    : write      Sequential write
                    : trim       Sequential trim
                    : randread   Random read
                    : randwrite  Random write
                    : randtrim   Random trim
                    : rw         Sequential read and write mix
                    : readwrite  Sequential read and write mix
                    : randrw     Random read and write mix
                    : trimwrite  Trim and write mix, trims preceding writes
                    : randtrimwrite Randomly trim and write mix, trims preceding writes

rc=1
```

`--warnings-fatal` 을 붙이면 파싱 경고도 오류로 처리해 종료 코드가 `0` 이 아니게 됩니다.



## 유스케이스

> 모든 예는 위에서 아래로 따라 실행하도록 배치했습니다. 뒤 예는 앞 예에서 만든 파일과 푼 옵션을 그대로 씁니다.

### 실습 준비

> 아래 블록을 실행하면 `ext4` 루프백 이미지를 `/tmp/fio-lab` 에 마운트해 실제 블록 계층 경로를 만듭니다.

실측 VM 에서는 `/tmp` 가 메모리 기반 `tmpfs` 입니다. `/var/tmp` 는 `btrfs`(`/dev/vdb1`)입니다. 그래서 512MiB 이미지 파일을 `/var/tmp` 에 두고 `/tmp/fio-lab` 에 마운트했습니다. 디스크 장치(`/dev/...`)에는 직접 쓰지 않습니다. 일반 사용자 계정에서는 `mount` 에 `sudo` 가 필요합니다. 마운트 지점이 `root` 소유라서 `chown` 으로 소유자를 바꿔야 `fio` 가 파일을 만들 수 있습니다.

```bash
# 도구 버전과 파일시스템 종류를 확인한다
fio --version    # fio-3.41
jq --version     # jq-1.8.1
df -T /tmp /var/tmp
```

```bash
# 결과
Filesystem     Type  1K-blocks     Used Available Use% Mounted on
tmpfs          tmpfs   6557028        8   6557020   1% /tmp
/dev/vdb1      btrfs  95879168 33697764  62181404  36% /
```

```bash
# /tmp/fio-lab 작업 디렉터리에 ext4 루프백 이미지를 마운트한다
mkdir -p /tmp/fio-lab
truncate -s 512M /var/tmp/fio-lab-ext4.img
mkfs.ext4 -q /var/tmp/fio-lab-ext4.img
sudo mount -o loop /var/tmp/fio-lab-ext4.img /tmp/fio-lab
sudo chown "$USER" /tmp/fio-lab
cd /tmp/fio-lab
df -T /tmp/fio-lab
```

```bash
# 결과
Filesystem     Type 1K-blocks  Used Available Use% Mounted on
/dev/loop0     ext4    498900   152    462052   1% /tmp/fio-lab
```

### 순차 처리량 기준선

> 큰 블록(`1m`)과 높은 큐 깊이(`16`)로 순차 쓰기와 순차 읽기의 대역폭 상한을 잽니다.

순차 쓰기를 먼저 실행해 `/tmp/fio-lab/bench.bin` 128MiB 파일을 채웁니다. 뒤이은 읽기 예제는 이 파일을 재사용합니다.

```bash
# 1MiB 순차 쓰기 처리량 기준선
#   --name        작업 이름. 결과 머리줄과 기본 파일 이름 접두사
#   --filename    대상 파일이나 장치 경로
#   --rw          입출력 패턴 (read, write, randread, randwrite, randrw 등)
#   --bs          요청 하나의 블록 크기
#   --size        작업마다 수행할 총 입출력 크기
#   --direct=1    O_DIRECT 로 페이지 캐시 우회
#   --ioengine    커널에 입출력을 넘기는 엔진 (libaio, io_uring, psync 등)
#   --iodepth     동시에 비행 중으로 유지할 요청 수
#   --eta=never   진행률(ETA) 줄 출력 끄기
fio \
  --name=seqwrite \
  --filename=/tmp/fio-lab/bench.bin \
  --rw=write \
  --bs=1m \
  --size=128m \
  --direct=1 \
  --ioengine=libaio \
  --iodepth=16 \
  --eta=never
```

```bash
# 결과
seqwrite: (g=0): rw=write, bs=(R) 1024KiB-1024KiB, (W) 1024KiB-1024KiB, (T) 1024KiB-1024KiB, ioengine=libaio, iodepth=16
fio-3.41
Starting 1 process
seqwrite: Laying out IO file (1 file / 128MiB)

seqwrite: (groupid=0, jobs=1): err= 0: pid=2623: Sat Dec 19 16:43:07 2026
  write: IOPS=2666, BW=2667MiB/s (2796MB/s)(128MiB/48msec); 0 zone resets
    slat (usec): min=6, max=911, avg=48.40, stdev=90.55
    clat (usec): min=1515, max=10021, avg=5624.73, stdev=1958.10
     lat (usec): min=1931, max=10028, avg=5673.13, stdev=1952.75
    clat percentiles (usec):
     |  1.00th=[ 1876],  5.00th=[ 2933], 10.00th=[ 3884], 20.00th=[ 3982],
     | 30.00th=[ 4047], 40.00th=[ 4883], 50.00th=[ 4948], 60.00th=[ 5932],
     | 70.00th=[ 6980], 80.00th=[ 7832], 90.00th=[ 8848], 95.00th=[ 8979],
     | 99.00th=[ 9896], 99.50th=[10028], 99.90th=[10028], 99.95th=[10028],
     | 99.99th=[10028]
  lat (msec)   : 2=3.12%, 4=19.53%, 10=76.56%, 20=0.78%
  cpu          : usr=4.26%, sys=8.51%, ctx=44, majf=0, minf=11
  IO depths    : 1=0.8%, 2=1.6%, 4=3.1%, 8=6.2%, 16=88.3%, 32=0.0%, >=64=0.0%
     submit    : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
     complete  : 0=0.0%, 4=99.1%, 8=0.0%, 16=0.9%, 32=0.0%, 64=0.0%, >=64=0.0%
     issued rwts: total=0,128,0,0 short=0,0,0,0 dropped=0,0,0,0
     latency   : target=0, window=0, percentile=100.00%, depth=16

Run status group 0 (all jobs):
  WRITE: bw=2667MiB/s (2796MB/s), 2667MiB/s-2667MiB/s (2796MB/s-2796MB/s), io=128MiB (134MB), run=48-48msec

Disk stats (read/write):
  loop0: ios=0/0, sectors=0/0, merge=0/0, ticks=0/0, in_queue=0, util=0.00%
```

실행 시간이 48ms 로 짧아 `Disk stats` 의 `loop0` 집계가 `0/0` 으로 찍혔습니다. 이어서 같은 파일을 순차 읽기로 잽니다.

```bash
# 같은 128MiB 파일의 순차 읽기 핵심 지표만 거른다
fio \
  --name=seqread \
  --filename=/tmp/fio-lab/bench.bin \
  --rw=read \
  --bs=1m \
  --size=128m \
  --direct=1 \
  --ioengine=libaio \
  --iodepth=16 \
  --eta=never | grep -E "read:|slat|clat|99\.00th|IO depths"
```

```bash
# 결과
seqread: (g=0): rw=read, bs=(R) 1024KiB-1024KiB, (W) 1024KiB-1024KiB, (T) 1024KiB-1024KiB, ioengine=libaio, iodepth=16
seqread: (groupid=0, jobs=1): err= 0: pid=2869: Sat Dec 19 16:46:09 2026
  read: IOPS=4571, BW=4571MiB/s (4793MB/s)(128MiB/28msec)
    slat (usec): min=2, max=174, avg=11.04, stdev=23.81
    clat (usec): min=782, max=5981, avg=3407.35, stdev=820.92
    clat percentiles (usec):
     | 99.00th=[ 5997], 99.50th=[ 5997], 99.90th=[ 5997], 99.95th=[ 5997],
  IO depths    : 1=0.8%, 2=1.6%, 4=3.1%, 8=6.2%, 16=88.3%, 32=0.0%, >=64=0.0%
```

실제 운영 볼륨을 잴 때는 `--runtime=30 --time_based` 와 더 큰 `--size` 를 줘야 통계가 안정됩니다.

### 랜덤 IOPS 와 지연 측정

> 작은 블록(`8k`·`4k`)과 다중 작업(`--numjobs=2`)으로 랜덤 IOPS 와 `clat p99` 꼬리 지연을 잽니다.

PostgreSQL 기본 페이지 크기인 8KB 에 맞춰 `io_uring` 엔진으로 3초간 랜덤 읽기를 돌립니다.

```bash
# 8KB 랜덤 읽기 IOPS 와 clat 백분위를 한 그룹으로 집계한다
#   --numjobs          병렬 프로세스(또는 스레드) 수
#   --group_reporting  여러 작업 통계를 그룹 하나 요약으로 합친다
#   --runtime          최대 실행 시간(초)
#   --time_based       size 를 다 채워도 runtime 까지 반복 실행한다
fio \
  --name=randread8k \
  --filename=/tmp/fio-lab/bench.bin \
  --rw=randread \
  --bs=8k \
  --size=128m \
  --direct=1 \
  --ioengine=io_uring \
  --iodepth=32 \
  --numjobs=2 \
  --group_reporting \
  --runtime=3 \
  --time_based \
  --eta=never
```

```bash
# 결과
randread8k: (g=0): rw=randread, bs=(R) 8192B-8192B, (W) 8192B-8192B, (T) 8192B-8192B, ioengine=io_uring, iodepth=32
...
fio-3.41
Starting 2 processes

randread8k: (groupid=0, jobs=2): err= 0: pid=2643: Sat Dec 19 16:43:11 2026
  read: IOPS=620k, BW=4844MiB/s (5080MB/s)(14.2GiB/3001msec)
    slat (nsec): min=375, max=80828k, avg=1194.63, stdev=61629.05
    clat (nsec): min=208, max=89901k, avg=101799.27, stdev=430089.06
     lat (usec): min=2, max=89902, avg=102.99, stdev=435.46
    clat percentiles (usec):
     |  1.00th=[   36],  5.00th=[   56], 10.00th=[   63], 20.00th=[   69],
     | 30.00th=[   71], 40.00th=[   73], 50.00th=[   75], 60.00th=[   80],
     | 70.00th=[   89], 80.00th=[  104], 90.00th=[  139], 95.00th=[  186],
     | 99.00th=[  433], 99.50th=[  685], 99.90th=[ 2024], 99.95th=[ 2966],
     | 99.99th=[ 7767]
   bw (  MiB/s): min= 1957, max= 6335, per=93.49%, avg=4529.11, stdev=884.08, samples=10
   iops        : min=250616, max=810956, avg=579726.20, stdev=113162.19, samples=10
  lat (nsec)   : 250=0.01%, 500=0.01%
  lat (usec)   : 2=0.01%, 4=0.01%, 10=0.02%, 20=0.02%, 50=3.35%
  lat (usec)   : 100=74.70%, 250=19.19%, 500=1.92%, 750=0.36%, 1000=0.15%
  lat (msec)   : 2=0.18%, 4=0.06%, 10=0.03%, 20=0.01%, 50=0.01%
  lat (msec)   : 100=0.01%
  cpu          : usr=11.92%, sys=35.68%, ctx=62137, majf=0, minf=154
  IO depths    : 1=0.1%, 2=0.1%, 4=0.1%, 8=0.1%, 16=0.1%, 32=100.0%, >=64=0.0%
     submit    : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
     complete  : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.1%, 64=0.0%, >=64=0.0%
     issued rwts: total=1860868,0,0,0 short=0,0,0,0 dropped=0,0,0,0
     latency   : target=0, window=0, percentile=100.00%, depth=32

Run status group 0 (all jobs):
   READ: bw=4844MiB/s (5080MB/s), 4844MiB/s-4844MiB/s (5080MB/s-5080MB/s), io=14.2GiB (15.2GB), run=3001-3001msec

Disk stats (read/write):
  loop0: ios=1787747/0, sectors=28603952/0, merge=0/0, ticks=112306/0, in_queue=112306, util=100.00%
```

블록을 4KB 로 줄이고 `libaio` 로 잰 별도 실행 결과는 `IOPS=848k` 와 `BW=3311MiB/s` 였습니다. 그때 `clat p99` 는 `219 usec` 였습니다. 아래는 읽기 70% 와 쓰기 30% 를 섞은 `randrw` 8KB 측정입니다.

```bash
# 읽기 70% 와 쓰기 30% 혼합 랜덤 입출력의 핵심 줄을 거른다
#   --rwmixread  혼합 패턴에서 읽기 요청이 차지하는 비율(기본 50)
fio \
  --name=randrw8k \
  --filename=/tmp/fio-lab/bench.bin \
  --rw=randrw \
  --rwmixread=70 \
  --bs=8k \
  --size=128m \
  --direct=1 \
  --ioengine=io_uring \
  --iodepth=32 \
  --numjobs=2 \
  --group_reporting \
  --runtime=3 \
  --time_based \
  --eta=never | grep -E "read:|write:|99\.00th|IO depths|READ:|WRITE:"
```

```bash
# 결과
  read: IOPS=461k, BW=3599MiB/s (3774MB/s)(10.6GiB/3005msec)
     | 99.00th=[  260], 99.50th=[  326], 99.90th=[  603], 99.95th=[  807],
  write: IOPS=198k, BW=1547MiB/s (1623MB/s)(4650MiB/3005msec); 0 zone resets
     | 99.00th=[  258], 99.50th=[  326], 99.90th=[  594], 99.95th=[  783],
  IO depths    : 1=0.1%, 2=0.1%, 4=0.1%, 8=0.1%, 16=0.1%, 32=100.0%, >=64=0.0%
   READ: bw=3599MiB/s (3774MB/s), 3599MiB/s-3599MiB/s (3774MB/s-3774MB/s), io=10.6GiB (11.3GB), run=3005-3005msec
  WRITE: bw=1547MiB/s (1623MB/s), 1547MiB/s-1547MiB/s (1623MB/s-1623MB/s), io=4650MiB (4876MB), run=3005-3005msec
```

읽기 `461k` 와 쓰기 `198k` 의 비율이 `70:30` 에 가깝습니다. `clat p99` 는 각각 `260 usec` 과 `258 usec` 입니다. 부하 중에 다른 창에서 `iostat -x -d -y <장치> 1` 을 실행하면 큐 길이와 대기 시간을 같이 볼 수 있습니다.

### DB WAL 동기 쓰기

> `--fsync=1` 로 블록 쓰기마다 `fsync(2)` 를 호출해 데이터베이스 WAL(Write-Ahead Log) 플러시 비용을 잽니다.

WAL 은 커밋마다 영속성을 보장하려고 `fsync` 나 `fdatasync` 를 부릅니다. `fio` 는 이때 동기화 지연을 별도 절로 출력합니다. 그 절 이름은 `fsync/fdatasync/sync_file_range` 입니다.[^fsync]

```bash
# 8KB 순차 쓰기마다 fsync 를 호출한다 (총 2048블록)
#   --fsync=N   N블록을 쓸 때마다 fsync(2) 를 호출한다(기본 0)
fio \
  --name=wal-fsync \
  --filename=/tmp/fio-lab/wal.bin \
  --rw=write \
  --bs=8k \
  --size=16m \
  --direct=1 \
  --fsync=1 \
  --ioengine=psync \
  --eta=never
```

```bash
# 결과
wal-fsync: (g=0): rw=write, bs=(R) 8192B-8192B, (W) 8192B-8192B, (T) 8192B-8192B, ioengine=psync, iodepth=1
fio-3.41
Starting 1 process
wal-fsync: Laying out IO file (1 file / 16MiB)

wal-fsync: (groupid=0, jobs=1): err= 0: pid=2676: Sat Dec 19 16:43:25 2026
  write: IOPS=333, BW=2665KiB/s (2729kB/s)(16.0MiB/6148msec); 0 zone resets
    clat (usec): min=7, max=2000, avg=22.51, stdev=62.69
     lat (usec): min=7, max=2000, avg=22.69, stdev=62.72
    clat percentiles (usec):
     |  1.00th=[    9],  5.00th=[   10], 10.00th=[   10], 20.00th=[   11],
     | 30.00th=[   13], 40.00th=[   14], 50.00th=[   16], 60.00th=[   18],
     | 70.00th=[   21], 80.00th=[   26], 90.00th=[   35], 95.00th=[   51],
     | 99.00th=[   96], 99.50th=[  130], 99.90th=[  265], 99.95th=[ 1876],
     | 99.99th=[ 2008]
   bw (  KiB/s): min= 1756, max= 4119, per=98.24%, avg=2618.33, stdev=650.56, samples=12
   iops        : min=  219, max=  514, avg=326.92, stdev=81.26, samples=12
  lat (usec)   : 10=11.38%, 20=56.20%, 50=27.20%, 100=4.30%, 250=0.73%
  lat (usec)   : 500=0.10%
  lat (msec)   : 2=0.05%, 4=0.05%
  fsync/fdatasync/sync_file_range:
    sync (usec): min=942, max=63374, avg=2978.96, stdev=2106.64
    sync percentiles (usec):
     |  1.00th=[ 1074],  5.00th=[ 1254], 10.00th=[ 1516], 20.00th=[ 2057],
     | 30.00th=[ 2311], 40.00th=[ 2540], 50.00th=[ 2737], 60.00th=[ 2966],
     | 70.00th=[ 3195], 80.00th=[ 3589], 90.00th=[ 4293], 95.00th=[ 5080],
     | 99.00th=[ 7963], 99.50th=[11600], 99.90th=[25822], 99.95th=[31589],
     | 99.99th=[63177]
  cpu          : usr=0.11%, sys=0.33%, ctx=4101, majf=0, minf=14
  IO depths    : 1=200.0%, 2=0.0%, 4=0.0%, 8=0.0%, 16=0.0%, 32=0.0%, >=64=0.0%
     submit    : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
     complete  : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
     issued rwts: total=0,2048,0,2047 short=0,0,0,0 dropped=0,0,0,0
     latency   : target=0, window=0, percentile=100.00%, depth=1

Run status group 0 (all jobs):
  WRITE: bw=2665KiB/s (2729kB/s), 2665KiB/s-2665KiB/s (2729kB/s-2729kB/s), io=16.0MiB (16.8MB), run=6148-6148msec

Disk stats (read/write):
  loop0: ios=0/5717, sectors=0/76192, merge=0/1906, ticks=0/5858, in_queue=11657, util=92.56%
```

쓰기 `clat` 평균은 `22.51 usec` 입니다. 반면 `sync` 평균은 `2978.96 usec` 이고 `p99` 는 `7963 usec` 입니다. 같은 16MiB 를 `--fsync` 없이 돌린 별도 실행은 `41msec` 에 끝나며 `IOPS=50.0k` 와 `BW=390MiB/s` 를 찍었습니다.

### JSON 출력 파싱

> `--output-format=json` 과 `jq` 를 묶으면 CI 나 프로비저닝 검사에서 IOPS 와 나노초 단위 `clat p99` 를 바로 뽑습니다.

JSON 의 지연 백분위는 `clat_ns.percentile` 아래에 소수점 6자리 문자열 키(`"99.000000"`)로 들어갑니다.[^format] 전체 지연 버킷까지 필요하면 `json+` 를 씁니다.

```bash
# JSON 파일로 저장한 뒤 read.iops 와 clat p99·p99.9(ns)를 추출한다
#   --output-format  출력 형식 (normal, terse, json, json+)
#   jq               JSON 키 경로로 원하는 필드만 뽑는다
fio \
  --name=jread \
  --filename=/tmp/fio-lab/bench.bin \
  --rw=randread \
  --bs=8k \
  --size=128m \
  --direct=1 \
  --ioengine=libaio \
  --iodepth=16 \
  --runtime=2 \
  --time_based \
  --output-format=json \
  --eta=never > /tmp/fio-lab/result.json \
  && jq '{
    job: .jobs[0].jobname,
    iops: .jobs[0].read.iops,
    bw_kib: .jobs[0].read.bw,
    clat_p99_ns: .jobs[0].read.clat_ns.percentile."99.000000",
    clat_p99_9_ns: .jobs[0].read.clat_ns.percentile."99.900000"
  }' /tmp/fio-lab/result.json
```

```bash
# 결과
{
  "job": "jread",
  "iops": 409607.196402,
  "bw_kib": 3276857,
  "clat_p99_ns": 97792,
  "clat_p99_9_ns": 333824
}
```

### 작업 파일과 배치 수집

> 여러 시나리오를 `.fio` 작업 파일에 고정하고 `--parse-only`, `--eta=never`, `--terse-version` 으로 자동 수집합니다.

`[global]` 절에 공통 옵션을 두고 작업 절마다 달라지는 항목만 적습니다. `stonewall` 을 넣으면 앞 작업이 끝난 뒤 다음 작업을 시작해 부하가 섞이지 않습니다.[^stonewall]

```bash
# 읽기·쓰기 두 단계 작업 파일을 만들고 문법만 먼저 검사한다
#   --parse-only  I/O 를 시작하지 않고 옵션 문법만 검증한다
cat <<'EOF' > /tmp/fio-lab/bench.fio
[global]
ioengine=io_uring
direct=1
bs=8k
size=128m
filename=/tmp/fio-lab/bench.bin
runtime=2
time_based=1
group_reporting=1

[randread-qd16]
rw=randread
iodepth=16
numjobs=2
stonewall

[randwrite-qd16]
rw=randwrite
iodepth=16
numjobs=2
stonewall
EOF

fio --parse-only /tmp/fio-lab/bench.fio; echo "parse_rc=$?"    # parse_rc=0

# ETA 출력 없이 실행하고 작업별 핵심 지표만 거른다
fio --eta=never /tmp/fio-lab/bench.fio \
  | grep -E "^rand|read:|write:|99\.00th|IO depths|READ:|WRITE:"
```

```bash
# 결과
randread-qd16: (g=0): rw=randread, bs=(R) 8192B-8192B, (W) 8192B-8192B, (T) 8192B-8192B, ioengine=io_uring, iodepth=16
randwrite-qd16: (g=1): rw=randwrite, bs=(R) 8192B-8192B, (W) 8192B-8192B, (T) 8192B-8192B, ioengine=io_uring, iodepth=16
randread-qd16: (groupid=0, jobs=2): err= 0: pid=2893: Sat Dec 19 16:46:18 2026
  read: IOPS=633k, BW=4942MiB/s (5182MB/s)(9889MiB/2001msec)
     | 99.00th=[  105], 99.50th=[  126], 99.90th=[  186], 99.95th=[  225],
  IO depths    : 1=0.1%, 2=0.1%, 4=0.1%, 8=0.1%, 16=100.0%, 32=0.0%, >=64=0.0%
randwrite-qd16: (groupid=1, jobs=2): err= 0: pid=2895: Sat Dec 19 16:46:18 2026
  write: IOPS=353k, BW=2758MiB/s (2891MB/s)(5518MiB/2001msec); 0 zone resets
     | 99.00th=[  302], 99.50th=[  343], 99.90th=[  494], 99.95th=[  545],
  IO depths    : 1=0.1%, 2=0.1%, 4=0.1%, 8=0.1%, 16=100.0%, 32=0.0%, >=64=0.0%
   READ: bw=4942MiB/s (5182MB/s), 4942MiB/s-4942MiB/s (5182MB/s-5182MB/s), io=9889MiB (10.4GB), run=2001-2001msec
  WRITE: bw=2758MiB/s (2891MB/s), 2758MiB/s-2758MiB/s (2891MB/s-2891MB/s), io=5518MiB (5786MB), run=2001-2001msec
```

배치 수집에서는 세미콜론 구분 한 줄 출력인 `--minimal` 과 `--terse-version` 을 씁니다. 버전 3 에서 읽기 IOPS 는 8번 열입니다. `clat p99` 는 `99.000000%=` 로 시작하는 30번 열입니다.

```bash
# terse v3 한 줄에서 주요 열과 clat p99 를 뽑는다
#   --minimal        세미콜론 구분 한 줄(terse) 출력
#   --terse-version  terse 출력 스키마 버전(기본 3, 2·4·5 선택 가능)
fio \
  --name=terse-demo \
  --filename=/tmp/fio-lab/bench.bin \
  --rw=randread \
  --bs=8k \
  --size=128m \
  --direct=1 \
  --ioengine=libaio \
  --iodepth=16 \
  --runtime=2 \
  --time_based \
  --minimal \
  --terse-version=3 \
  --eta=never > /tmp/fio-lab/terse.csv

cut -d';' -f1-10,14-17,30 /tmp/fio-lab/terse.csv
# 3;fio-3.41;terse-demo;0;0;6849528;3423052;427881;2001;0;6;1395;36.294980;14.305109;99.000000%=74

awk -F';' '{
  for (i=18; i<=37; i++)
    if ($i ~ /^99\.000000%=/)
      print "ver="$1, "fio="$2, "job="$3, "iops="$8, "clat_p99_usec="$i, "col="i
}' /tmp/fio-lab/terse.csv
# ver=3 fio=fio-3.41 job=terse-demo iops=427881 clat_p99_usec=99.000000%=74 col=30
```

`terse` 의 지연 값은 항상 마이크로초(usec) 단위라 JSON 의 나노초(`clat_ns`)와 혼동하지 않도록 주의합니다.

### 실습 정리

> 「주의사항과 동작 원리」 의 재현 명령도 `/tmp/fio-lab/bench.bin` 을 쓰므로 아래 정리는 맨 끝에 한 번만 실행합니다.

```bash
# ext4 루프백을 해제하고 임시 디렉터리와 이미지 파일을 지운다
cd /
sudo umount /tmp/fio-lab
rmdir /tmp/fio-lab
rm -f /var/tmp/fio-lab-ext4.img
losetup -a | grep fio-lab || echo "no loop"    # no loop
```



## 주의사항과 동작 원리

> 수치를 믿기 전에 대상 경로 안전, 페이지 캐시, 실제 큐 깊이 달성 여부, 버스트 한도, 측정 왜곡을 확인합니다.

### 블록 디바이스 파괴 위험

> `--filename=/dev/nvme0n1` 같은 장치 경로에 쓰기 패턴을 주면 파티션 표와 파일시스템이 즉시 덮어써집니다.

`fio` 는 쓰기와 trim 계열 패턴에서 대상에 직접 씁니다. 해당 패턴은 `write`, `randwrite`, `rw`, `randrw`, `trim`, `randtrim`, `trimwrite` 입니다. 마운트된 장치는 `allow_mounted_write` 기본값(`false`)이 한 번 막아 줍니다. 하지만 마운트 전 장치나 잘못 고른 디스크는 막지 못합니다.[^mounted]

파일시스템 기준선에는 항상 일반 파일 경로를 씁니다. 읽기 전용 시험에는 `--readonly` 를 붙입니다. 위반 시 `rc=1` 차단 출력은 「종료 코드」 에 있습니다.

### 페이지 캐시 착시와 tmpfs

> `--direct=0` 기본값은 페이지 캐시를 타므로 RAM 속도가 디스크 성능으로 잘못 측정될 수 있습니다.[^direct]

```bash
# 버퍼링 읽기(--direct=0)와 직접 읽기(--direct=1)를 비교한다
for d in 0 1; do
  fio \
    --name="read-d$d" \
    --filename=/tmp/fio-lab/bench.bin \
    --rw=randread \
    --bs=8k \
    --size=128m \
    --direct="$d" \
    --ioengine=psync \
    --runtime=2 \
    --time_based \
    --eta=never | grep -E "read:|slat|clat|99\.00th|IO depths"
done
```

```bash
# 결과 (direct=0 다음 direct=1)
  read: IOPS=58.0k, BW=453MiB/s (475MB/s)(906MiB/2001msec)
    clat (usec): min=2, max=2035, avg=16.63, stdev=23.61
    clat percentiles (usec):
     | 99.00th=[   74], 99.50th=[   99], 99.90th=[  235], 99.95th=[  334],
  IO depths    : 1=100.0%, 2=0.0%, 4=0.0%, 8=0.0%, 16=0.0%, 32=0.0%, >=64=0.0%
  read: IOPS=50.6k, BW=395MiB/s (415MB/s)(791MiB/2001msec)
    clat (nsec): min=1625, max=9425.4k, avg=19289.95, stdev=39070.74
    clat percentiles (usec):
     | 99.00th=[   60], 99.50th=[   79], 99.90th=[  210], 99.95th=[  343],
  IO depths    : 1=100.0%, 2=0.0%, 4=0.0%, 8=0.0%, 16=0.0%, 32=0.0%, >=64=0.0%
```

이 VM 에서는 `read-d0`(`58.0k`)와 `read-d1`(`50.6k`)의 차이가 작았습니다. OrbStack VM 의 가상 디스크 아래 호스트 캐시가 있어 게스트 `O_DIRECT` 도 영향을 받기 때문입니다. 물리 서버나 클라우드 볼륨에서는 `--direct=1` 을 줘야 실제 디스크 지연이 드러납니다.

`/tmp`(`tmpfs`) 위에 `--direct=1` 쓰기를 시험한 별도 실행도 `EINVAL` 로 실패하지 않았습니다. 커널 `7.2.12` 에서 `rc=0` 과 `BW=1000MiB/s` 와 `clat avg=733.44 nsec` 로 끝났습니다. `tmpfs` 는 메모리이므로 측정 전 `df -T` 로 대상 파일시스템을 먼저 확인합니다.

### 동기 엔진과 iodepth

> 동기 I/O 엔진(`sync`, `psync`)은 `--iodepth=32` 를 줘도 큐 깊이 1 로만 동작합니다.[^iodepth]

```bash
# 네 조합(sync, libaio+d=0, libaio+d=1, io_uring+d=1)을 --iodepth=32 로 비교한다
for spec in sync:1 libaio:0 libaio:1 io_uring:1; do
  eng=${spec%:*}
  d=${spec#*:}
  fio \
    --name="${eng}-d${d}" \
    --filename=/tmp/fio-lab/bench.bin \
    --rw=randread \
    --bs=8k \
    --size=128m \
    --direct="$d" \
    --ioengine="$eng" \
    --iodepth=32 \
    --runtime=2 \
    --time_based \
    --eta=never | grep -E "read:|IO depths|submit|complete"
done
```

```bash
# 결과 (순서대로 sync:1, libaio:0, libaio:1, io_uring:1)
  read: IOPS=55.5k, BW=434MiB/s (455MB/s)(868MiB/2001msec)
  IO depths    : 1=100.0%, 2=0.0%, 4=0.0%, 8=0.0%, 16=0.0%, 32=0.0%, >=64=0.0%
     submit    : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
     complete  : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
  read: IOPS=46.3k, BW=362MiB/s (379MB/s)(724MiB/2001msec)
  IO depths    : 1=0.1%, 2=0.1%, 4=0.1%, 8=0.1%, 16=0.1%, 32=100.0%, >=64=0.0%
     submit    : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
     complete  : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.1%, 64=0.0%, >=64=0.0%
  read: IOPS=617k, BW=4823MiB/s (5057MB/s)(9650MiB/2001msec)
  IO depths    : 1=0.1%, 2=0.1%, 4=0.1%, 8=0.1%, 16=0.1%, 32=100.0%, >=64=0.0%
     submit    : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
     complete  : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.1%, 64=0.0%, >=64=0.0%
  read: IOPS=335k, BW=2617MiB/s (2744MB/s)(5236MiB/2001msec)
  IO depths    : 1=0.1%, 2=0.1%, 4=0.1%, 8=0.1%, 16=0.1%, 32=100.0%, >=64=0.0%
     submit    : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.0%, 64=0.0%, >=64=0.0%
     complete  : 0=0.0%, 4=100.0%, 8=0.0%, 16=0.0%, 32=0.1%, 64=0.0%, >=64=0.0%
```

`sync` 는 `--iodepth=32` 를 무시하고 `IO depths: 1=100.0%` 로 돌았습니다. `libaio` 는 `--direct=0` 일 때도 `IO depths: 32=100.0%` 로 찍혔습니다. 하지만 실제 IOPS 는 `46.3k` 로 동기 수준에 머물렀습니다. Linux 버퍼링 I/O 는 비동기 큐잉되지 않으므로 `IO depths` 와 `IOPS` 와 `direct=1` 을 함께 확인합니다.

### 짧은 실행과 버스트 크레딧

> 짧은 `--runtime` 과 작은 `--size` 는 클라우드 볼륨 버스트 크레딧이나 SSD SLC 캐시만 재는 오류를 만듭니다.

AWS EBS `gp2` 는 버스트 크레딧이 있을 때 상한 성능(1TiB 미만 3,000 IOPS)을 냅니다. 크레딧이 바닥나면 기준 성능으로 떨어집니다. SSD 의 SLC(Single-Level Cell) 쓰기 캐시도 차기 전에는 정상 상태보다 훨씬 빠른 수치를 보입니다.

정상 상태 기준선을 잡을 때는 파일 크기를 캐시보다 키우고 `--runtime` 을 길게 줍니다. 짧은 2~3초 실행은 명령 검증과 상대 비교에만 씁니다.

### Coordinated Omission

> 기본 `inline` 제출 모드에서는 장치가 밀릴 때 다음 요청 발행도 늦어져 꼬리 지연이 과소 측정됩니다.[^co]

`--rate_iops` 로 목표 부하를 고정할 때 `rate_process=poisson` 과 `--thinktime` 을 함께 검토합니다. 기본 `io_submit_mode=inline` 은 앞 요청 완료 뒤 다음 요청을 만드는 closed-loop 방식에 가깝습니다. `io_submit_mode=offload` 는 전용 스레드 풀이 일정 속도로 요청을 발행해 대기 시간을 `lat` 에 반영합니다.

```bash
# inline 과 offload 제출 모드의 clat·lat 차이를 비교한다
#   --rate_iops       초당 발행 목표 IOPS 상한
#   --rate_process    요청 간격 분포 (linear 또는 poisson)
#   --io_submit_mode  제출 방식 (inline 또는 offload)
for mode in inline offload; do
  fio \
    --name="rate-$mode" \
    --filename=/tmp/fio-lab/bench.bin \
    --rw=randread \
    --bs=4k \
    --size=128m \
    --direct=1 \
    --ioengine=psync \
    --rate_iops=2000 \
    --rate_process=poisson \
    --io_submit_mode="$mode" \
    --runtime=2 \
    --time_based \
    --eta=never | grep -E "read:|slat|clat|lat \(|99\.00th"
done
```

```bash
# 결과 (inline 다음 offload)
  read: IOPS=1965, BW=7862KiB/s (8051kB/s)(15.4MiB/2001msec)
    clat (nsec): min=1875, max=970957, avg=20091.96, stdev=22396.42
     lat (nsec): min=1875, max=971249, avg=20130.92, stdev=22411.82
    clat percentiles (usec):
     | 99.00th=[   69], 99.50th=[   83], 99.90th=[  289], 99.95th=[  545],
  lat (usec)   : 2=0.05%, 4=10.12%, 10=2.82%, 20=45.51%, 50=39.11%
  lat (usec)   : 100=2.03%, 250=0.23%, 500=0.08%, 750=0.03%, 1000=0.03%
  read: IOPS=1965, BW=7862KiB/s (8051kB/s)(15.4MiB/2001msec)
    clat (usec): min=2, max=1341, avg=25.13, stdev=54.80
     lat (usec): min=3, max=2415, avg=41.40, stdev=84.03
    clat percentiles (usec):
     | 99.00th=[  190], 99.50th=[  334], 99.90th=[ 1057], 99.95th=[ 1090],
  lat (usec)   : 4=0.92%, 10=10.58%, 20=52.81%, 50=30.89%, 100=3.13%
  lat (usec)   : 250=1.04%, 500=0.33%, 750=0.13%, 1000=0.08%
  lat (msec)   : 2=0.10%
```

두 실행 모두 `IOPS=1965` 였습니다. `inline` 에서는 `clat` 평균(`20.09 usec`)과 `lat` 평균(`20.13 usec`)이 거의 같았습니다. `offload` 에서는 `lat` 평균(`41.40 usec`)과 최댓값(`2415 usec`)이 크게 벌어졌습니다. `man fio` 는 비동기 엔진과 `offload` 조합을 권장하지 않으므로 `psync` 로 비교했습니다.



## 관련 문서

> 함께 볼 명령어 시트와 디스크·벤치마킹 이론 노트입니다.

- [리눅스 명령어 시트](../README.md) — 다른 명령어 시트 목록
- [dd 참조 시트](./dd.md) — `conv=fdatasync` 와 `oflag=direct` 로 단순 순차 쓰기를 재는 법
- [df·du 참조 시트](./df·du.md) — 테스트 파일 생성 전후 여유 공간과 inode 를 확인하는 법
- [iostat 참조 시트](../resource/iostat.md) — `fio` 실행 중 장치 쪽 `w_await`·`aqu-sz`·`%util` 을 나란히 보는 법
- [디스크 — 방법론·시각화·실험·튜닝](../../../book/systems-performance/09-03.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EB%B0%A9%EB%B2%95%EB%A1%A0%C2%B7%EC%8B%9C%EA%B0%81%ED%99%94%C2%B7%EC%8B%A4%ED%97%98%C2%B7%ED%8A%9C%EB%8B%9D.md) — 디스크 마이크로 벤치마킹 설계와 튜닝 원칙
- [디스크 — 관측 도구](../../../book/systems-performance/09-04.%EB%94%94%EC%8A%A4%ED%81%AC%20%E2%80%94%20%EA%B4%80%EC%B8%A1%20%EB%8F%84%EA%B5%AC.md) — `iostat`·`biolatency` 같은 블록 계층 관측 도구
- [벤치마킹 — 벤치마킹 유형](../../../book/systems-performance/12-02.%EB%B2%A4%EC%B9%98%EB%A7%88%ED%82%B9%20%E2%80%94%20%EB%B2%A4%EC%B9%98%EB%A7%88%ED%82%B9%20%EC%9C%A0%ED%98%95.md) — 마이크로 벤치마크의 한계와 `fio` 의 위치



## 참고 자료

> 검증 환경과 공식 문서 각주 정의입니다.

- 검증 환경: Ubuntu 26.04.1 LTS VM(OrbStack, aarch64), `fio-3.41`, `jq-1.8.1` — 2026-12-19 실측
- 커널·경로: `7.2.12-orbstack-00394-gbecdd6130068`, `/tmp/fio-lab`(`ext4` 루프백 `/dev/loop0`)
- [fio 공식 문서 — Read the Docs](https://fio.readthedocs.io/en/latest/fio_doc.html)
- `fio(1)`·`fio --help`·`fio --cmdhelp=<옵션>` 원문 — 같은 VM 에서 2026-12-19 확인

[^ioengine-os]: `man fio` (`fio-3.41`) `ioengine` — "io_uring: Fast Linux native asynchronous I/O.", "libaio: Linux native asynchronous I/O. Note that Linux may only support queued behavior with non-buffered I/O (set `direct=1' or `buffered=0').", "posixaio: POSIX asynchronous I/O using aio_read(3) and aio_write(3)." <https://fio.readthedocs.io/en/latest/fio_doc.html>
[^metrics]: `man fio` (`fio-3.41`) INTERPRETING THE OUTPUT — "slat: This is the time it took to submit the I/O.", "clat: this denotes the time from submission to completion of the I/O pieces.", "lat: this denotes the time from when fio created the I/O unit to completion of the I/O operation." <https://fio.readthedocs.io/en/latest/fio_doc.html>
[^exit]: `man fio` (`fio-3.41`) 에는 별도 EXIT STATUS 절이 없습니다. 위 `rc=0`·`rc=1` 값은 실측 VM 에서 직접 실행해 확인했습니다.
[^fsync]: `man fio` (`fio-3.41`) `fsync=int` — "If writing to a file, issue an fsync(2) (or its equivalent) of the dirty data for every number of blocks given." 같은 절은 비버퍼링 I/O 에서는 일부 엔진 외에 파일 동기화를 건너뛸 수 있다는 주의도 적습니다. <https://fio.readthedocs.io/en/latest/fio_doc.html>
[^format]: `man fio` (`fio-3.41`) `--output-format` — "Set the reporting format to `normal', `terse', `json', or `json+'. ... `json+' is like `json', except it adds a full dump of the latency buckets." <https://fio.readthedocs.io/en/latest/fio_doc.html>
[^stonewall]: `man fio` (`fio-3.41`) `stonewall` — "Wait for preceding jobs in the job file to exit, before starting this one. ... A stone wall also implies starting a new reporting group, see group_reporting." <https://fio.readthedocs.io/en/latest/fio_doc.html>
[^mounted]: `man fio` (`fio-3.41`) `allow_mounted_write` — "If this isn't set, fio will abort jobs that are destructive (e.g. that write) to what appears to be a mounted device or partition. ... Default: false." `--readonly` — "Turn on safety read-only checks, preventing writes and trims." <https://fio.readthedocs.io/en/latest/fio_doc.html>
[^direct]: `man fio` (`fio-3.41`) `direct=bool` — "If value is true, use non-buffered I/O. This is usually O_DIRECT. ... Default: false." <https://fio.readthedocs.io/en/latest/fio_doc.html>
[^iodepth]: `man fio` (`fio-3.41`) `iodepth=int` — "Note that increasing iodepth beyond 1 will not affect synchronous ioengines (except for small degrees when verify_async is in use). Even async engines may impose OS restrictions causing the desired depth not to be achieved. This may happen on Linux when using libaio and not setting `direct=1', since buffered I/O is not async on that OS." <https://fio.readthedocs.io/en/latest/fio_doc.html>
[^co]: `man fio` (`fio-3.41`) `io_submit_mode=str` — "The benefit is that fio can manage submission rates independently of the device completion rates. This avoids skewed latency reporting if I/O gets backed up on the device side (the coordinated omission problem). Note that this option cannot reliably be used with async IO engines." <https://fio.readthedocs.io/en/latest/fio_doc.html>
