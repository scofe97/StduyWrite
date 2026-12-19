---
title: strace·perf·bpftrace 참조 시트
tags: [linux, cheatsheet, kernel, strace, perf, bpftrace, tracing, cli, reference]
status: draft
source:
  - strace 6.19 strace(1) (Ubuntu 26.04 `man strace`·`strace --help` 원문, man7.org)
  - linux-perf 7.0.14 (`perf --help`·`perf stat -h`·`perf record -h`·`perf report -h` 원문, perfwiki.github.io)
  - bpftrace v0.25.0 bpftrace(8) (Ubuntu 26.04 `man bpftrace`·`bpftrace --help` 원문, manpages.ubuntu.com·docs.bpftrace.org)
  - ptrace(2)·perf_event_open(2) (Ubuntu 26.04 `man` 원문, man7.org, docs.kernel.org perf-security)
  - macOS 26.6.2 `man dtrace`·`man fs_usage` 원문 (다르게 동작하는 환경)
related:
  - ../README.md
  - ../resource/iostat.md
  - ../resource/lsof.md
  - ../process/ps.md
  - ../../kernel/01-01.cgroup%20v2.md
  - ../../kernel/05-01.Linux%20PSI%EC%99%80%20procfs%20%EC%BB%A4%EB%84%90%20%EA%B4%80%EC%B8%A1%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4.md
  - ../../../book/systems-performance/13-01.perf%20%E2%80%94%20%EA%B0%9C%EC%9A%94%C2%B7%EC%84%9C%EB%B8%8C%EC%BB%A4%EB%A7%A8%EB%93%9C%C2%B7%EC%9B%90%EB%9D%BC%EC%9D%B4%EB%84%88.md
  - ../../../book/systems-performance/15-01.BPF%20%E2%80%94%20%EA%B0%9C%EC%9A%94%C2%B7BCC%20vs%20bpftrace%C2%B7BCC.md
  - ../../../book/systems-performance/15-02.BPF%20%E2%80%94%20bpftrace%20%EB%8F%84%EA%B5%AC%C2%B7%EC%9B%90%EB%9D%BC%EC%9D%B4%EB%84%88.md
updated: 2026-12-19
---

# strace·perf·bpftrace

---

> 리눅스 장애 분석에 쓰는 `strace`, `perf`, `bpftrace` 의 계층별 선택 기준과 대표 옵션을 Ubuntu 26.04 VM 실측 출력으로 모았습니다.

## 개요

> 세 도구는 각각 시스템 콜 인터셉트, 이벤트 샘플링, 커널 내부 동적 집계 층을 맡으며 오버헤드와 운영 안전성이 뚜렷하게 갈립니다.

`strace`, `perf`, `bpftrace` 는 모두 Linux 커널 인터페이스에 기대는 외부 바이너리입니다. 이 시트는 Ubuntu 26.04.1 LTS OrbStack VM 에서 실측했습니다. 아키텍처는 aarch64 이며 커널은 `7.2.12-orbstack-00394-gbecdd6130068` 입니다. 도구 버전은 `strace 6.19`, `perf 7.0.14`, `bpftrace v0.25.0` 입니다.

```bash
# 계층과 오버헤드 기준의 역할 구분
# 도구       관측 기제                       주 용도                                운영 위험도
# strace     ptrace 시스템 콜 진입·종료 중단   실패한 파일·권한·네트워크 호출 추적     높음 (고빈도 시 수십 배 지연)
# perf       PMU·소프트웨어 이벤트 샘플링      CPU 핫스팟 추출과 플레임그래프 입력      낮음 (주기 표본 추출)
# bpftrace   eBPF 프로브와 커널 내 맵 집계     지연 히스토그램과 커널 내부 함수 추적    낮음 (맵 집계 사용 시)
```

PMU(성능 모니터링 유닛)는 CPU 하드웨어 카운터를 뜻하며 가상머신에서는 미지원인 경우가 많습니다. eBPF(extended Berkeley Packet Filter)는 검증기를 거친 바이트코드를 커널 안에서 안전하게 실행하는 서브시스템입니다.

세 도구는 모두 Linux 전용이라 macOS 에서는 `dtrace`·`fs_usage`·Instruments 로 대체합니다.[^macos] 이 VM 은 `ptrace_scope=1` 과 `perf_event_paranoid=2` 로 잠겨 있습니다. `unprivileged_bpf_disabled` 값도 `2` 입니다.



## 핵심 문법

> `strace` 는 필터와 시간 옵션으로 호출을 좁히고, `perf` 는 서브커맨드로 측정·기록·분석을 나누며, `bpftrace` 는 프로브와 필터·액션 블록으로 커널 이벤트를 집계합니다.

```bash
# 호출 형태 (strace --help, perf --help, bpftrace --help)
strace [-ACdffhiqqrtttTvVwxxyyzZ] [-e EXPR]... [-o FILE] [-S SORTBY] { -p PID | PROG [ARGS] }
perf [--version] [--help] [OPTIONS] COMMAND [ARGS]
bpftrace [options] -e 'program'

# 시스템 콜 빈도·오류·시간 요약 (시스템 콜 빈도와 소요 요약)
strace -c -S calls -- 명령

# 파일·네트워크 호출을 마이크로초 시각·소요 시간과 함께 추적 (파일과 네트워크 호출 추적)
strace -f -tt -T -e trace=%file,%network -- 명령
strace -f -e trace=%file,%network -e status=failed -- 명령
strace -f -tt -T -e trace=%file,%network -p PID

# 하드웨어·소프트웨어 이벤트 카운트 집계 (하드웨어와 소프트웨어 카운터)
perf stat -e cpu-clock,task-clock,context-switches,page-faults -- 명령

# CPU 샘플링 기록과 표준 출력 리포트 (샘플링 핫스팟과 호출 스택)
perf record -e cpu-clock -F 99 -g --call-graph fp -o cpu.data -- 명령
perf report --stdio -i cpu.data --no-children --percent-limit 1
perf script -i cpu.data

# 사용 가능한 tracepoint·kprobe 목록 탐색 (프로브 탐색과 openat 집계)
bpftrace -l 'tracepoint:syscalls:sys_enter_open*'
bpftrace -l 'kprobe:do_sys_open*'

# 프로세스·경로별 openat 빈도 집계 (프로브 탐색과 openat 집계)
bpftrace -e 'tracepoint:syscalls:sys_enter_openat { @[comm] = count(); } interval:s:1 { exit(); }'

# 진입·종료 시각 차이로 read 지연 히스토그램 생성 (read 지연 히스토그램 측정)
bpftrace -q -e 'tracepoint:syscalls:sys_enter_read { @ts[curtask] = nsecs; } tracepoint:syscalls:sys_exit_read /@ts[curtask]/ { @usecs = hist((nsecs - @ts[curtask]) / 1000); $d = delete(@ts, curtask); }' -c '명령'
```

`-e trace=%file,%network` 에서 `%` 없는 `file,network` 표기는 deprecated 입니다.[^strace-group]



## 종료 코드

> `strace` 는 추적한 명령의 종료 상태를 그대로 돌려주고, `perf` 는 오류 유형마다 `129`·`244`·`255` 를 내며, `bpftrace` 는 권한·문법·프로브 오류 모두 `1` 로 끝납니다.[^exit-codes]

```bash
# strace
#   0   대상 명령이 정상 종료했다
#   N   대상 명령이 N 으로 끝났을 때 그대로 전파된다
#   1   존재하지 않는 PID, 권한 부족, 잘못된 인자 등 strace 자체 오류
strace -c true >/dev/null 2>&1; echo $?    # 0
strace false 2>/dev/null; echo $?    # 1
strace -p 999999 2>&1; echo $?
# strace: attach: ptrace(PTRACE_SEIZE, 999999): No such process / 1

strace -Z 2>&1 | head -n 1; echo ${PIPESTATUS[0]}
# strace: must have PROG [ARGS] or -p PID / 1

# perf
#   0    측정 또는 기록을 정상 완료했다
#   129  알 수 없는 옵션이나 잘못된 이벤트 이름 문법 오류
#   244  존재하지 않는 PID 대상 attach 실패 (실측값)
#   255  perf_event_paranoid 등 권한 부족으로 이벤트 열기 실패 (실측값)
perf stat -e cpu-clock -- true >/dev/null 2>&1; echo $?    # 0

perf stat -e no_such_event -- true 2>&1 | head -n 2; echo ${PIPESTATUS[0]}
# event syntax error: 'no_such_event' / \___ Bad event name / 129

perf record -e cpu-clock -o /dev/null -p 999999 2>&1 | head -n 3; echo ${PIPESTATUS[0]}
# Couldn't create thread/CPU maps: No such process / 244

perf --bogus 2>&1 | head -n 1; echo ${PIPESTATUS[0]}    # Unknown option: --bogus / 129

# 권한이 없는 사용자의 시스템 전체(-a) 샘플링
perf record -a -e cpu-clock -o /dev/null -- sleep 0.1 2>&1 | head -n 3; echo ${PIPESTATUS[0]}
```

```bash
# perf -a 권한 부족 출력
Error:
Failure to open event 'cpu-clock:u' on PMU 'software' which will be removed.
Access to performance monitoring and observability operations is limited.
255
```

```bash
# bpftrace
#   0   스크립트 실행을 정상 완료했다
#   1   권한 부족, 문법 오류, 매칭 프로브 없음, 알 수 없는 옵션, safe mode 차단
sudo bpftrace -e 'BEGIN { exit(); }' 2>&1; echo $?    # Attached 1 probe / 0
bpftrace -e 'BEGIN { exit(); }' 2>&1 | head -n 3; echo ${PIPESTATUS[0]}
# ERROR: Failed to open kernel function info: Error reading events from /sys/kernel/tracing/available_events (Permission denied) / 1

sudo bpftrace -e 'BEGIN { broken' 2>&1 | head -n 4; echo ${PIPESTATUS[0]}
```

```bash
# bpftrace 문법 오류·프로브 미발견·알 수 없는 옵션 출력
stdin:1:9-15: ERROR: syntax error, unexpected end of file
BEGIN { broken
        ~~~~~~
1
```

```bash
# 매칭되는 tracepoint 없음
sudo bpftrace -e 'tracepoint:no:such { exit(); }' 2>&1 | head -n 3; echo ${PIPESTATUS[0]}
```

```bash
stdin:1:1-19: ERROR: No matches for tracepoint no:such.
tracepoint:no:such { exit(); }
~~~~~~~~~~~~~~~~~~
1
```

```bash
# 알 수 없는 옵션
bpftrace --bogus 2>&1 | head -n 2; echo ${PIPESTATUS[0]}
# bpftrace: unrecognized option '--bogus' / USAGE: / 1
```

한 줄 주석 안의 `/` 는 여러 줄로 찍힌 출력을 이어 적은 표시입니다.



## 유스케이스

> `/tmp/trace-lab` 아래에 작은 C 바이너리 세 개를 만들고, 기초 요약부터 실시간 추적·샘플링·커널 히스토그램까지 차례로 실측합니다.

### 실습 준비

> 아래 블록을 Ubuntu 26.04 VM 셸에 한 번 붙여 넣으면 이 시트의 모든 예가 쓰는 도구와 테스트 바이너리가 준비됩니다.

`perf` 와 `bpftrace` 커널 추적은 `sudo` 권한을 요구하며, 테스트 바이너리는 `/tmp/trace-lab` 에만 만듭니다.

```bash
# 필수 패키지 설치 확인 (Ubuntu 26.04 기준)
sudo apt-get update -qq
sudo apt-get install -y -qq strace bpftrace linux-perf linux-tools-common gcc libc6-dev

# 작업 디렉터리와 입력 파일 생성 (「파일과 네트워크 호출 추적」 부터 여러 곳에서 사용)
mkdir -p /tmp/trace-lab && cd /tmp/trace-lab
printf "hello tracing world\n" > data.txt

# CPU 핫스팟 실습용 바이너리 (「하드웨어와 소프트웨어 카운터」, 「샘플링 핫스팟과 호출 스택」)
cat > cpu_work.c << 'EOF'
#include <stdint.h>
#include <stdio.h>
__attribute__((noinline)) uint64_t hot_hash(uint64_t n) {
    uint64_t h = 14695981039346656037ULL;
    for (uint64_t i = 0; i < n; i++) { h ^= i; h *= 1099511628211ULL; }
    return h;
}
__attribute__((noinline)) uint64_t warm_mix(uint64_t n) {
    uint64_t s = 0;
    for (uint64_t i = 0; i < n; i++) s += (i * 2654435761ULL) ^ (s >> 3);
    return s;
}
int main(void) {
    uint64_t a = hot_hash(300000000ULL), b = warm_mix(100000000ULL);
    printf("sum=%llu\n", (unsigned long long)(a ^ b));
    return 0;
}
EOF

# 파일·네트워크 실패 호출 재현용 바이너리 (「시스템 콜 빈도와 소요 요약」 부터 여러 곳에서 사용)
cat > net_io.c << 'EOF'
#include <arpa/inet.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>
int main(int argc, char **argv) {
    int loops = (argc > 1) ? atoi(argv[1]) : 5;
    int delay_us = (argc > 2) ? atoi(argv[2]) : 0;
    char buf[64];
    struct sockaddr_in addr;
    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_port = htons(19999);
    inet_pton(AF_INET, "127.0.0.1", &addr.sin_addr);
    for (int i = 0; i < loops; i++) {
        int fd = open("data.txt", O_RDONLY);
        if (fd >= 0) { (void)read(fd, buf, sizeof(buf)); close(fd); }
        int miss = open("missing.conf", O_RDONLY);
        if (miss >= 0) close(miss);
        int sock = socket(AF_INET, SOCK_STREAM, 0);
        if (sock >= 0) { (void)connect(sock, (struct sockaddr *)&addr, sizeof(addr)); close(sock); }
        if (delay_us > 0) usleep(delay_us);
    }
    return 0;
}
EOF

# 오버헤드 측정용 바이너리 (「strace 중단 오버헤드 실측」)
cat > syscall_bench.c << 'EOF'
#include <stdio.h>
#include <stdlib.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>
static double now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1000.0 + ts.tv_nsec / 1e6;
}
int main(int argc, char **argv) {
    long n = (argc > 1) ? atol(argv[1]) : 100000, acc = 0;
    double t0 = now_ms();
    for (long i = 0; i < n; i++) acc += syscall(SYS_getpid);
    printf("calls=%ld elapsed_ms=%.2f pid_check=%ld\n", n, now_ms() - t0, acc / n);
    return 0;
}
EOF

gcc -O2 -fno-omit-frame-pointer -g -o cpu_work cpu_work.c
gcc -O2 -fomit-frame-pointer -o cpu_work_nofp cpu_work.c
gcc -O2 -fno-omit-frame-pointer -g -o net_io net_io.c
gcc -O2 -o syscall_bench syscall_bench.c
```

`cpu_work` 는 프레임 포인터를 유지했습니다. `cpu_work_nofp` 는 비교 실험을 위해 생략했습니다.

### 시스템 콜 빈도와 소요 요약

> `strace -c` 는 개별 호출 줄 대신 커널 시간·호출 횟수·오류 수를 표 형태로 요약합니다.[^strace-c]

```bash
# 호출 횟수 내림차순으로 요약한다
#   strace -c         개별 추적 줄을 숨기고 종료 시 요약만 출력한다
#   strace -S calls   요약 정렬 기준을 호출 횟수(calls)로 바꾼다
strace -c -S calls -- ./net_io 20 2>&1
```

```bash
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
  0.00    0.000000           0        42        20 openat
  0.00    0.000000           0        42           close
  0.00    0.000000           0        21           read
  0.00    0.000000           0        20           socket
  0.00    0.000000           0        20        20 connect
  0.00    0.000000           0         7           mmap
  0.00    0.000000           0         4           mprotect
  0.00    0.000000           0         3           munmap
  0.00    0.000000           0         2           fstat
  0.00    0.000000           0         1         1 faccessat
  0.00    0.000000           0         1           set_tid_address
  0.00    0.000000           0         1           set_robust_list
  0.00    0.000000           0         1           brk
  0.00    0.000000           0         1           execve
  0.00    0.000000           0         1           prlimit64
  0.00    0.000000           0         1           getrandom
  0.00    0.000000           0         1           rseq
------ ----------- ----------- --------- --------- ----------------
100.00    0.000000           0       169        41 total
```

`openat` 42회 중 20회, `connect` 20회 전부가 오류로 잡혔습니다. `seconds` 는 벽시계 시간이 아니라 커널 내 CPU 시간이라 짧은 호출은 `0.000000` 으로 표시됩니다.

### 파일과 네트워크 호출 추적

> `-e trace=%file,%network` 로 대상 호출군만 걸러 내고, `-tt -T` 로 시각과 소요 시간을 붙이며, 실행 중인 프로세스에는 `-p` 로 붙습니다.[^strace-opt]

```bash
# 새 명령을 띄워 파일·네트워크 호출만 시각과 소요 시간으로 기록한다
#   strace -f                        fork·vfork·clone 으로 생긴 자식과 스레드를 함께 추적한다
#   strace -tt                       벽시계 시각을 마이크로초 단위로 앞에 붙인다
#   strace -T                        각 시스템 콜에 걸린 시간을 줄 끝에 <초> 로 찍는다
#   strace -e trace=%file,%network   파일·네트워크 분류 시스템 콜만 남긴다
strace \
  -f \
  -tt \
  -T \
  -e trace=%file,%network \
  -- ./net_io 1 2>&1
```

```bash
16:53:20.888324 execve("./net_io", ["./net_io", "1"], 0xffffd9593ca8 /* 25 vars */) = 0 <0.000110>
16:53:20.888557 faccessat(AT_FDCWD, "/etc/ld.so.preload", R_OK) = -1 ENOENT (No such file or directory) <0.000003>
16:53:20.888655 openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3 <0.000004>
16:53:20.888693 openat(AT_FDCWD, "/usr/lib/aarch64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3 <0.000001>
16:53:20.888822 openat(AT_FDCWD, "data.txt", O_RDONLY) = 3 <0.000002>
16:53:20.888853 openat(AT_FDCWD, "missing.conf", O_RDONLY) = -1 ENOENT (No such file or directory) <0.000002>
16:53:20.888864 socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3 <0.000013>
16:53:20.888924 connect(3, {sa_family=AF_INET, sin_port=htons(19999), sin_addr=inet_addr("127.0.0.1")}, 16) = -1 ECONNREFUSED (Connection refused) <0.000120>
16:53:20.889117 +++ exited with 0 +++
```

```bash
# 실패한 호출만 따로 걸러 원인을 빠르게 찾는다
#   strace -e status=failed   음수 반환값(실패)을 낸 시스템 콜만 출력한다
strace \
  -f \
  -e trace=%file,%network \
  -e status=failed \
  -- ./net_io 2 2>&1
```

```bash
faccessat(AT_FDCWD, "/etc/ld.so.preload", R_OK) = -1 ENOENT (No such file or directory)
openat(AT_FDCWD, "missing.conf", O_RDONLY) = -1 ENOENT (No such file or directory)
connect(3, {sa_family=AF_INET, sin_port=htons(19999), sin_addr=inet_addr("127.0.0.1")}, 16) = -1 ECONNREFUSED (Connection refused)
openat(AT_FDCWD, "missing.conf", O_RDONLY) = -1 ENOENT (No such file or directory)
connect(3, {sa_family=AF_INET, sin_port=htons(19999), sin_addr=inet_addr("127.0.0.1")}, 16) = -1 ECONNREFUSED (Connection refused)
+++ exited with 0 +++
```

```bash
# 실행 중인 프로세스에 0.45초만 붙었다가 SIGINT 로 안전하게 분리한다
#   strace -p PID       대상 PID 에 attach 하고 중단 시 detach 해 프로세스를 살려 둔다
#   timeout -s INT 초   지정 시간 뒤 SIGINT 를 보내 정상 detach 를 유도한다
./net_io 20 150000 & pid=$!
sleep 0.05
sudo timeout -s INT 0.45 strace \
  -f \
  -tt \
  -T \
  -e trace=%file,%network \
  -p $pid 2>&1 | head -n 20
wait $pid 2>/dev/null || true
```

```bash
strace: Process 5757 attached
16:53:57.932592 openat(AT_FDCWD, "data.txt", O_RDONLY) = 3 <0.000005>
16:53:57.932720 openat(AT_FDCWD, "missing.conf", O_RDONLY) = -1 ENOENT (No such file or directory) <0.000003>
16:53:57.932756 socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3 <0.000009>
16:53:57.932778 connect(3, {sa_family=AF_INET, sin_port=htons(19999), sin_addr=inet_addr("127.0.0.1")}, 16) = -1 ECONNREFUSED (Connection refused) <0.000045>
16:53:58.085542 openat(AT_FDCWD, "data.txt", O_RDONLY) = 3 <0.000024>
16:53:58.085625 openat(AT_FDCWD, "missing.conf", O_RDONLY) = -1 ENOENT (No such file or directory) <0.000003>
16:53:58.085639 socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3 <0.000009>
16:53:58.085656 connect(3, {sa_family=AF_INET, sin_port=htons(19999), sin_addr=inet_addr("127.0.0.1")}, 16) = -1 ECONNREFUSED (Connection refused) <0.000076>
16:53:58.235890 openat(AT_FDCWD, "data.txt", O_RDONLY) = 3 <0.000006>
16:53:58.235956 openat(AT_FDCWD, "missing.conf", O_RDONLY) = -1 ENOENT (No such file or directory) <0.000004>
16:53:58.235972 socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3 <0.000009>
16:53:58.235988 connect(3, {sa_family=AF_INET, sin_port=htons(19999), sin_addr=inet_addr("127.0.0.1")}, 16) = -1 ECONNREFUSED (Connection refused) <0.000074>
strace: Process 5757 detached
```

`-e status=failed` 는 호출이 끝나 반환값이 정해진 뒤에 출력하므로 다중 스레드에서는 시간순과 달라질 수 있습니다.[^strace-status]

### 하드웨어와 소프트웨어 카운터

> `perf stat` 은 실행이 끝날 때까지 하드웨어·소프트웨어 이벤트 개수를 합산해 보여 주며, PMU 미지원 VM 에서는 소프트웨어 이벤트를 씁니다.

```bash
# 하드웨어 PMU 이벤트와 소프트웨어 이벤트를 함께 지정한다
#   perf stat -e 목록   쉼표로 구분한 이벤트만 집계한다
perf stat \
  -e cycles,instructions,cpu-clock,task-clock,context-switches,page-faults \
  -- ./cpu_work 2>&1
```

```bash
sum=6467512308703677289

 Performance counter stats for './cpu_work':

   <not supported>      cycles:u                                                              
   <not supported>      instructions:u                                                        
            422.34 msec cpu-clock:u                                                           
            422.34 msec task-clock:u                                                          
                 0      context-switches:u                                                    
                46      page-faults:u                                                         

       0.422584037 seconds time elapsed

       0.422489000 seconds user
       0.000000000 seconds sys
```

이 VM 은 `sudo` 로도 `cycles`, `instructions`, `cache-misses` 가 `<not supported>` 입니다. 아래는 소프트웨어 이벤트만 지정해 커널 영역까지 센 결과입니다.

```bash
# 소프트웨어 이벤트만으로 문맥 전환과 페이지 폴트를 센다
sudo perf stat \
  -e cpu-clock,task-clock,context-switches,cpu-migrations,page-faults \
  -- ./cpu_work 2>&1
```

```bash
sum=6467512308703677289

 Performance counter stats for './cpu_work':

            430.99 msec cpu-clock                                                             
            431.00 msec task-clock                                                            
               103      context-switches                                                      
                 0      cpu-migrations                                                        
                49      page-faults                                                           

       0.431411811 seconds time elapsed

       0.431156000 seconds user
       0.000000000 seconds sys
```

### 샘플링 핫스팟과 호출 스택

> `perf record` 는 일정 주기로 스택 표본을 `perf.data` 에 저장하고, `perf report --stdio` 가 함수별 비율을 계산합니다.

```bash
# 초당 99회(cpu-clock) 표본을 뽑고 프레임 포인터(fp) 방식으로 호출 스택을 기록한다
#   perf record -F 주파수          초당 샘플링 횟수를 지정한다
#   perf record -g                 호출 그래프(call graph)를 함께 기록한다
#   perf record --call-graph fp    프레임 포인터 체인으로 스택을 되감는다
#   perf record -o 파일            기록 파일을 지정한다
sudo perf record \
  -e cpu-clock \
  -F 99 \
  -g \
  --call-graph fp \
  -o /tmp/trace-lab/cpu.data \
  -- ./cpu_work 2>&1
```

```bash
sum=6467512308703677289
[ perf record: Woken up 1 times to write data ]
Failed to open /proc/schedstat
[ perf record: Captured and wrote 0.013 MB /tmp/trace-lab/cpu.data (44 samples) ]
```

```bash
# Self(함수 자체 실행 비율) 중심으로 상위 핫스팟을 뽑는다
#   perf report --stdio            TUI 대신 표준 출력으로 표를 찍는다
#   perf report -i 파일            읽을 perf.data 경로를 지정한다
#   perf report --no-children      자식 호출 합산을 끄고 Self 비율만 보여 준다
#   perf report --percent-limit N  비율 N% 미만 항목을 숨긴다
sudo perf report \
  --stdio \
  -i /tmp/trace-lab/cpu.data \
  --no-children \
  --percent-limit 1 2>&1 | head -n 25
```

```bash
# To display the perf.data header info, please use --header/--header-only options.
#
#
# Total Lost Samples: 0
#
# Samples: 44  of event 'cpu-clock'
# Event count (approx.): 444444440
#
# Overhead  Command   Shared Object  Symbol      
# ........  ........  .............  ............
#
    81.82%  cpu_work  cpu_work       [.] hot_hash
            |
            ---hot_hash
               main
               0xffffb3562f1c
               __libc_start_main
               _start

    18.18%  cpu_work  cpu_work       [.] warm_mix
            |
            ---warm_mix
               main
               0xffffb3562f1c
               __libc_start_main
               _start
```

```bash
# 호출자(caller) 트리에서 Children 비율까지 확인한다
#   perf report --children        하위 호출 시간을 포함한 Children 열을 함께 표시한다
#   perf report -g graph,0.5,caller  0.5% 이상 경로를 호출자부터 트리 형태로 펼친다
sudo perf report \
  --stdio \
  -i /tmp/trace-lab/cpu.data \
  --children \
  --percent-limit 1 \
  -g graph,0.5,caller 2>&1 | head -n 22
```

```bash
# To display the perf.data header info, please use --header/--header-only options.
#
#
# Total Lost Samples: 0
#
# Samples: 44  of event 'cpu-clock'
# Event count (approx.): 444444440
#
# Children      Self  Command   Shared Object     Symbol                
# ........  ........  ........  ................  ......................
#
   100.00%     0.00%  cpu_work  cpu_work          [.] _start
            |
            ---_start
               __libc_start_main
               0xffffb3562f1c
               main
               |          
               |--81.82%--hot_hash
               |          
                --18.18%--warm_mix
```

`hot_hash` 가 81.82%, `warm_mix` 가 18.18% 로 3억 회와 1억 회 반복 비율에 가깝게 나왔습니다. 플레임그래프를 만들 때는 아래 `perf script` 출력을 `stackcollapse-perf.pl` 과 `flamegraph.pl` 로 넘깁니다.

```bash
# 플레임그래프 변환 입력이 되는 원시 표본 스택을 확인한다
sudo perf script -i /tmp/trace-lab/cpu.data 2>&1 | head -n 6
```

```bash
cpu_work    4857 108097.198881:   10101010 cpu-clock: 
	    aaaae76f0864 hot_hash+0x24 (/tmp/trace-lab/cpu_work)
	    aaaae76f0693 main+0x13 (/tmp/trace-lab/cpu_work)
	    ffffb3562f1c [unknown] (/usr/lib/aarch64-linux-gnu/libc.so.6)
	    ffffb356305c __libc_start_main+0x9c (/usr/lib/aarch64-linux-gnu/libc.so.6)
	    aaaae76f0730 _start+0x30 (/tmp/trace-lab/cpu_work)
```

### 프로브 탐색과 openat 집계

> `bpftrace -l` 로 커널에 존재하는 tracepoint 와 kprobe 이름을 먼저 찾고, 커널 맵(`@`)에 빈도를 집계해 출력합니다.[^bpftrace-list]

```bash
# open 계열 tracepoint 와 kprobe 이름을 와일드카드로 찾는다
#   bpftrace -l 패턴   와일드카드에 맞는 프로브 목록만 출력한다
sudo bpftrace -l 'tracepoint:syscalls:sys_enter_open*' 2>&1
sudo bpftrace -l 'kprobe:do_sys_open*' 2>&1
```

```bash
tracepoint:syscalls:sys_enter_open_by_handle_at
tracepoint:syscalls:sys_enter_open_tree
tracepoint:syscalls:sys_enter_open_tree_attr
tracepoint:syscalls:sys_enter_openat
tracepoint:syscalls:sys_enter_openat2
kprobe:do_sys_open
kprobe:do_sys_openat2
```

```bash
# 1초 동안 프로세스 이름(comm)별 openat 호출 횟수를 센다
#   bpftrace -e 프로그램   인라인 bpftrace 스크립트를 컴파일해 부착한다
#   bpftrace -c 명령       자식 명령을 실행하고 종료 시 프로브도 함께 멈춘다
sudo bpftrace \
  -e 'tracepoint:syscalls:sys_enter_openat { @[comm] = count(); } interval:s:1 { exit(); }' \
  -c './net_io 50 1000' 2>&1
```

```bash
Attached 2 probes


@[bpftrace]: 1
@[net_io]: 102
```

```bash
# net_io 프로세스가 연 파일 경로별로 횟수를 센다
#   bpftrace -q   "Attached N probes" 같은 안내 메시지를 숨긴다
sudo bpftrace \
  -q \
  -e 'tracepoint:syscalls:sys_enter_openat /comm == "net_io"/ { @[str(args.filename)] = count(); }' \
  -c './net_io 20' 2>&1
```

```bash
@[/usr/lib/aarch64-linux-gnu/libc.so.6]: 1
@[/etc/ld.so.cache]: 1
@[missing.conf]: 20
@[data.txt]: 20
```

동적 라이브러리 적재 2회와 루프 20회의 `data.txt`·`missing.conf` 가 합쳐져 `net_io` 의 `openat` 횟수와 정확히 맞습니다.

### read 지연 히스토그램 측정

> `sys_enter_read` 와 `sys_exit_read` 시각 차이를 커널 맵에 쌓고 `hist()` 로 2의 거듭제곱 구간 히스토그램을 그립니다.

```bash
# curtask 포인터를 키로 진입 시각을 저장하고 종료 시 지연(µs)을 히스토그램에 누적한다
sudo bpftrace \
  -q \
  -e 'tracepoint:syscalls:sys_enter_read /comm == "net_io"/ { @ts[curtask] = nsecs; } tracepoint:syscalls:sys_exit_read /@ts[curtask]/ { @usecs = hist((nsecs - @ts[curtask]) / 1000); $d = delete(@ts, curtask); }' \
  -c './net_io 200' 2>&1
```

```bash
@usecs:
[0]                  186 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|
[1]                    9 |@@                                                  |
[2, 4)                 2 |                                                    |
[4, 8)                 1 |                                                    |
[8, 16)                2 |                                                    |
[16, 32)               0 |                                                    |
[32, 64)               1 |                                                    |
```

대부분(186회)이 1µs 미만에서 끝났고, 간헐적으로 32~64µs 구간까지 튄 꼬리 지연 1회가 평균 없이도 바로 드러납니다. `bpftrace v0.25.0` 에서는 반환값을 버리면 경고가 뜨므로 `$d = delete(@ts, curtask);` 형태로 받았습니다.

### 장애 상황별 도구 선택 기준

> 증상이 파일·연결 실패인지, CPU 포화인지, 운영 중 지연 분포인지에 따라 첫 명령을 갈라 잡습니다.

```bash
# 증상                          1순위 도구   출발 명령 요지                                     운영 주의점
# 파일 없음·권한 거부·연결 실패   strace       strace -f -tt -T -e trace=%file,%network -p PID   초당 호출이 많으면 수 초만 attach
# CPU 100%·특정 스레드 핫스팟    perf         perf record -e cpu-clock -F 99 -g --call-graph fp  VM PMU 미지원 시 cpu-clock 사용
# 고트래픽 지연 꼬리·커널 내부    bpftrace     tracepoint + @usecs = hist(...) 커널 내 집계      매 이벤트 printf() 출력 금지
# 종료 시점 호출 종류만 파악      strace -c    strace -c -S calls -- 명령                        wall time 이 아닌 커널 CPU 시간
```

### 실습 정리

```bash
# 임시 작업 디렉터리와 컴파일한 바이너리·perf.data 를 모두 지운다
cd / && rm -rf /tmp/trace-lab
```



## 주의사항과 동작 원리

> 편리함과 오버헤드·권한·커널 제약이 서로 맞물려 있으므로, 운영 프로세스에 붙이기 전에 네 가지 한계를 확인합니다.

### strace 중단 오버헤드 실측

> `strace` 는 매 시스템 콜 진입과 종료마다 `ptrace` 중단(stop)을 일으켜 문맥 전환을 2회씩 추가하므로 고빈도 프로세스에 수십 배 지연을 만듭니다.[^ptrace-stop]

`syscall_bench` 로 `getpid()` 100,000회의 내부 경과 시간을 3회씩 쟀습니다. `clock_gettime(CLOCK_MONOTONIC)` 기준이라 LLVM 컴파일 기동 시간은 빠집니다.

```bash
# 기준선: ./syscall_bench 100000 (3회 반복)
calls=100000 elapsed_ms=12.93 pid_check=5245
calls=100000 elapsed_ms=10.99 pid_check=5246
calls=100000 elapsed_ms=9.82 pid_check=5247

# strace -o /dev/null -- ./syscall_bench 100000 (3회 반복, 중앙값 기준 약 29.6배 느림)
calls=100000 elapsed_ms=326.41 pid_check=5250
calls=100000 elapsed_ms=325.18 pid_check=5253
calls=100000 elapsed_ms=320.75 pid_check=5256

# sudo bpftrace -q -e 'tracepoint:syscalls:sys_enter_getpid { @c = count(); }' -c './syscall_bench 100000' (3회 반복, 중앙값 기준 약 1.1배)
calls=100000 elapsed_ms=12.15 pid_check=5262
@c: 100000
calls=100000 elapsed_ms=12.86 pid_check=5275
@c: 100000
calls=100000 elapsed_ms=12.26 pid_check=5288
@c: 100000
```

기준선 중앙값은 10.99ms, `strace` 는 325.18ms, `bpftrace` 는 12.26ms 였습니다. 트래픽이 몰린 운영 프로세스에는 `strace -p` 를 오래 붙이지 말고 `bpftrace` 맵 집계로 바꿉니다.

### 권한과 컨테이너 격리 제약

> 일반 사용자와 기본 컨테이너는 `ptrace`·`perf_event_open`·`tracefs` 가 커널 sysctl 과 capability 로 잠겨 있습니다.[^yama]

이 VM 의 기본 sysctl 값과 권한 상태는 아래와 같습니다.

```bash
# 현재 커널의 추적 관련 접근 제한 값 확인
sysctl kernel.yama.ptrace_scope kernel.perf_event_paranoid kernel.kptr_restrict kernel.unprivileged_bpf_disabled
```

```bash
kernel.yama.ptrace_scope = 1
kernel.perf_event_paranoid = 2
kernel.kptr_restrict = 1
kernel.unprivileged_bpf_disabled = 2
```

```bash
# tracefs 와 BTF 파일 권한 확인
ls -ld /sys/kernel/tracing /sys/kernel/btf/vmlinux
# -r--r--r-- 1 root root 5281178 Dec 18 10:49 /sys/kernel/btf/vmlinux
# drwx------ 6 root root       0 Jan  1  1970 /sys/kernel/tracing
```

`kernel.yama.ptrace_scope=1` 에서는 같은 계정의 형제 프로세스에도 `strace -p` 가 차단됩니다. `CAP_SYS_PTRACE` 가 없으면 `Operation not permitted` 로 끝납니다.

```bash
# 같은 셸에서 백그라운드로 띄운 형제 프로세스(sleep)에 일반 사용자가 attach 시도
sleep 2 & pid=$!; sleep 0.05; strace -p $pid 2>&1; echo "rc=$?"; kill $pid 2>/dev/null; wait $pid 2>/dev/null || true
# strace: attach: ptrace(PTRACE_SEIZE, 4967): Operation not permitted / rc=1
```

`perf` 는 `perf_event_paranoid=2` 면 시스템 전체(`-a`) 수집을 막습니다. 이때는 `CAP_PERFMON` 이나 `root` 권한이 필요합니다.[^perf-sec]

`bpftrace` 는 `CAP_BPF` 와 `CAP_PERFMON` 권한이 필요합니다. `/sys/kernel/tracing` 마운트와 `/sys/kernel/btf/vmlinux` BTF 정보도 있어야 합니다.

### VM PMU 제약과 심볼 해석

> 클라우드와 VM 에서는 하드웨어 PMU 이벤트가 `<not supported>` 로 빠지기 쉬우며, 프레임 포인터 유무에 따라 기록 파일 크기가 크게 갈립니다.

이 VM 에서는 `cycles`, `instructions`, `cache-misses` 가 `sudo` 로도 `<not supported>` 였습니다. 따라서 소프트웨어 이벤트 `-e cpu-clock` 이나 `-e task-clock` 을 대체재로 씁니다.

```bash
# -fomit-frame-pointer 로 컴파일한 바이너리에 fp 와 dwarf 방식 비교
sudo perf record -e cpu-clock -F 99 -g --call-graph fp -o /tmp/trace-lab/cpu_nofp.data -- ./cpu_work_nofp 2>&1
# [ perf record: Captured and wrote 0.012 MB /tmp/trace-lab/cpu_nofp.data (42 samples) ]

sudo perf record -e cpu-clock -F 99 -g --call-graph dwarf -o /tmp/trace-lab/cpu_dwarf.data -- ./cpu_work_nofp 2>&1
# [ perf record: Captured and wrote 0.360 MB /tmp/trace-lab/cpu_dwarf.data (43 samples) ]
```

`--call-graph dwarf` 는 0.360MB 로 `fp`(0.012MB)의 30배였습니다. 프레임 포인터가 생략된 x86_64 바이너리는 `-fno-omit-frame-pointer` 나 `dwarf` 가 필요합니다.

`perf` 는 ELF Build ID 기준으로 심볼을 캐시합니다. 캐시가 남으면 `strip` 사본도 함수 이름이 보입니다. JVM 은 `perf-map-agent` 나 `-XX:+PreserveFramePointer` 로 JIT 심볼을 노출합니다.

### bpftrace 안전장치와 주의점

> `bpftrace` 는 eBPF 검증기와 safe mode 로 위험한 실행을 막지만, 초고빈도 프로브에서 `printf()` 를 남발하면 버퍼 손실과 CPU 부하를 일으킵니다.[^bpftrace-safe]

```bash
# 기본 safe mode 는 system() 같은 파괴적 함수를 실행 전에 차단한다
sudo bpftrace -e 'BEGIN { system("id"); exit(); }' 2>&1; echo "rc=$?"
# stdin:1:9-21: ERROR: system() is an unsafe function being used in safe mode / rc=1

# 이 환경의 bpftrace v0.25.0 에서는 while 대신 bounded range for 루프를 권한다
sudo bpftrace -q -e 'BEGIN { $i = 0; while ($i < 10000000) { $i++; } exit(); }' 2>&1 | head -n 4
```

```bash
stdin:1:17-22: WARNING: While loops are deprecated and may be removed in the future.
BEGIN { $i = 0; while ($i < 10000000) { $i++; } exit(); }
                ~~~~~
HINT: For loops support ranges (e.g. `for ($x : $start..$end) { ... }`), and can be used in place of while. These are more easily proven to be bounded by the verifier.
```

이 VM 에서는 `tid` 키 조회 시 `get_ns_current_pid_tgid, retcode: -22` 경고가 반복됐습니다. 같은 히스토그램을 `curtask` 로 바꾸자 경고가 사라졌습니다.

초고빈도 프로브에 `printf()` 를 직접 걸면 매 이벤트가 ring buffer 로 복사됩니다. 이는 드롭과 CPU 부하를 만듭니다. 운영에서는 `count()`·`hist()` 로 커널 맵에 집계한 뒤 출력합니다.



## 관련 문서

> 이 시트와 이어지는 명령어 시트, 커널 문서, 책 정독 노트입니다.

- [리눅스 명령어 시트](../README.md) — 분류별 명령 시트 전체 목록
- [iostat 참조 시트](../resource/iostat.md) — 디스크 지연·큐 길이로 I/O 병목을 먼저 가르는 법
- [lsof 참조 시트](../resource/lsof.md) — 프로세스가 열고 있는 파일 디스크립터와 소켓 확인
- [ps 참조 시트](../process/ps.md) — `strace -p`·`perf` 에 넘길 대상 PID 와 스레드 탐색
- [cgroup v2](../../kernel/01-01.cgroup%20v2.md) — 컨테이너 자원 제한과 스로틀 확인
- [Linux PSI와 procfs 커널 관측 인터페이스](../../kernel/05-01.Linux%20PSI%EC%99%80%20procfs%20%EC%BB%A4%EB%84%90%20%EA%B4%80%EC%B8%A1%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4.md) — 트레이싱 전에 확인할 procfs·PSI 지표
- [perf — 개요·서브커맨드·원라이너](../../../book/systems-performance/13-01.perf%20%E2%80%94%20%EA%B0%9C%EC%9A%94%C2%B7%EC%84%9C%EB%B8%8C%EC%BB%A4%EB%A7%A8%EB%93%9C%C2%B7%EC%9B%90%EB%9D%BC%EC%9D%B4%EB%84%88.md) — `perf` 샘플링 이론과 원라이너 모음
- [BPF — 개요·BCC vs bpftrace·BCC](../../../book/systems-performance/15-01.BPF%20%E2%80%94%20%EA%B0%9C%EC%9A%94%C2%B7BCC%20vs%20bpftrace%C2%B7BCC.md) — eBPF 도구 생태계 비교
- [BPF — bpftrace 도구·원라이너](../../../book/systems-performance/15-02.BPF%20%E2%80%94%20bpftrace%20%EB%8F%84%EA%B5%AC%C2%B7%EC%9B%90%EB%9D%BC%EC%9D%B4%EB%84%88.md) — 실전 `bpftrace` 도구 패턴



## 참고 자료

> 검증 환경, 공식 문서, 각주 정의입니다.

- 검증 환경: Ubuntu 26.04.1 LTS OrbStack VM(aarch64, `7.2.12-orbstack-00394-gbecdd6130068`) — 2026-12-19 실측
- 도구 패키지: `strace 6.19+ds-0ubuntu5`, `linux-perf 7.0.0-48.48`(`perf 7.0.14`), `bpftrace 0.25.0-1ubuntu1`, `gcc 4:15.2.0-5ubuntu1`
- [strace(1) — man7.org](https://man7.org/linux/man-pages/man1/strace.1.html)
- [ptrace(2) — man7.org](https://man7.org/linux/man-pages/man2/ptrace.2.html)
- [perf(1) — man7.org](https://man7.org/linux/man-pages/man1/perf.1.html)
- [perf_event_open(2) — man7.org](https://man7.org/linux/man-pages/man2/perf_event_open.2.html)
- [Linux Kernel — Perf events and tool security](https://docs.kernel.org/admin-guide/perf-security.html)
- [perf Wiki](https://perfwiki.github.io/main/)
- [bpftrace(8) — Ubuntu 26.04](https://manpages.ubuntu.com/manpages/resolute/man8/bpftrace.8.html)
- [bpftrace Documentation](https://docs.bpftrace.org/)

[^macos]: macOS 26.6.2(Darwin 25.6.0 arm64)에서는 `strace`·`perf`·`bpftrace` 가 없으며 `/usr/sbin/dtrace` 와 `/usr/bin/fs_usage` 를 제공합니다. `man fs_usage` — "The fs_usage utility presents an ongoing display of system call usage information pertaining to filesystem activity. It requires root privileges due to the kernel tracing facility it uses to operate." `man dtrace` — "DTrace is a comprehensive dynamic tracing framework ported from Solaris."
[^strace-group]: `man strace` (6.19) — "The syntax without a preceding percent sign (\"--trace=network\") is deprecated." <https://man7.org/linux/man-pages/man1/strace.1.html>
[^exit-codes]: `man strace` (6.19) DIAGNOSTICS — "When command exits, strace exits with the same exit status. If command is terminated by a signal, strace terminates itself with the same signal". `perf` 와 `bpftrace` 오류 코드는 이 VM 에서 각 명령 실행 후 `$?`·`${PIPESTATUS[0]}` 로 실측한 값입니다. <https://man7.org/linux/man-pages/man1/strace.1.html>
[^strace-c]: `man strace` (6.19) — "-c --summary-only: Counts time, calls, and errors for each system call and report a summary on program exit, suppressing the regular output. This shows system time (CPU time spent in the kernel), which is independent of wall clock time." <https://man7.org/linux/man-pages/man1/strace.1.html>
[^strace-opt]: `man strace` (6.19) — "-f: Traces child processes as they are created by currently traced processes as a result of the fork(2), vfork(2) and clone(2) system calls.", "-tt: Prints the wall clock time with microsecond precision.", "-T: Shows the time spent in system calls." <https://man7.org/linux/man-pages/man1/strace.1.html>
[^strace-status]: `man strace` (6.19) — "When using the status qualifier, the chronological order of events may not be preserved. This is because strace must wait for a system call to complete before deciding whether to print it." <https://man7.org/linux/man-pages/man1/strace.1.html>
[^bpftrace-list]: `man bpftrace` (v0.25.0) — "-l [SEARCH|FILENAME]: List all probes that match the SEARCH pattern. ... This pattern supports wildcards in the same way that probes do." <https://manpages.ubuntu.com/manpages/resolute/man8/bpftrace.8.html>
[^ptrace-stop]: `man ptrace` — "PTRACE_SYSCALL ... Restart the stopped tracee as for PTRACE_CONT, but arrange for the tracee to be stopped at the next entry to or exit from a system call, or after execution of a single instruction" <https://man7.org/linux/man-pages/man2/ptrace.2.html>
[^yama]: `man ptrace` — "1 (\"restricted ptrace\") [default value]: When performing an operation that requires a PTRACE_MODE_ATTACH check, the calling process must either have the CAP_SYS_PTRACE capability in the user namespace of the target process or it must have a predefined relationship with the target process. By default, the predefined relationship is that the target process must be a descendant of the caller." <https://man7.org/linux/man-pages/man2/ptrace.2.html>
[^perf-sec]: `man perf_event_open` — "When pid is greater than zero, permission to perform this system call is governed by CAP_PERFMON (since Linux 5.9) and a ptrace access mode PTRACE_MODE_READ_REALCREDS check on older Linux versions". <https://docs.kernel.org/admin-guide/perf-security.html>
[^bpftrace-safe]: `man bpftrace` (v0.25.0) — "--unsafe: Some calls, like 'system', are marked as unsafe as they can have dangerous side effects ('system(\"rm -rf\")') and are disabled by default." <https://manpages.ubuntu.com/manpages/resolute/man8/bpftrace.8.html>
