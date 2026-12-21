---
title: unshare 참조 시트
tags: [linux, cheatsheet, isolate, namespace, unshare, cli, reference]
status: draft
source:
  - util-linux 2.41.3 `unshare --help`·`man 1 unshare` 원문 (Ubuntu 26.04.1 LTS VM, aarch64)
  - https://man7.org/linux/man-pages/man1/unshare.1.html
  - https://man7.org/linux/man-pages/man2/unshare.2.html
  - https://man7.org/linux/man-pages/man7/time_namespaces.7.html
  - https://man7.org/linux/man-pages/man7/user_namespaces.7.html
  - https://github.com/util-linux/util-linux/blob/v2.41.3/sys-utils/unshare.c
  - https://github.com/torvalds/linux/blob/v6.12/kernel/nsproxy.c
  - https://github.com/torvalds/linux/blob/v6.12/fs/exec.c
related:
  - ../README.md
  - ./nsenter%C2%B7lsns.md
  - ./chroot%C2%B7pivot_root.md
  - ../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md
  - ../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md
  - ../../../../07_devops/docs/artifact/container/04-01.rootfs%C2%B7namespace%C2%B7pivot_root%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%A1%B0%EB%A6%BD.md
  - ../../../../07_devops/docs/artifact/container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md
updated: 2026-12-21
---

# unshare 참조 시트

---

> 부모와 분리된 새 네임스페이스에서 프로그램을 실행하는 `unshare` 의 문법과 종료 코드, 실측 예제와 함정을 모았습니다.

## 개요

> `unshare` 는 지정한 네임스페이스를 부모로부터 분리한 뒤 대상 프로그램(생략 시 `${SHELL}`, 기본 `/bin/sh`)을 실행합니다.[^man-unshare]

`util-linux` 패키지가 제공하는 `/usr/bin/unshare` 외부 바이너리입니다. 실측 환경은 OrbStack 의 Ubuntu 26.04.1 LTS VM(aarch64)입니다. 커널은 `7.2.12-orbstack-00394-gbecdd6130068` 입니다. 도구 버전은 `unshare from util-linux 2.41.3` 입니다.

이 명령은 `unshare(2)` 시스템 콜의 CLI 래퍼이므로 Linux 전용입니다. 커널 `nsproxy` 와 `cred->user_ns` 구조는 [namespace 8종·구조·시스템 콜](../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md)에서 다룹니다. User NS 매핑 이론은 [user namespace·UID 매핑·rootless](../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md)를 봅니다.



## 핵심 문법

> `unshare` 는 분리할 네임스페이스 플래그와 매핑·전파·실행 옵션을 나열한 뒤 실행할 명령과 인자를 붙입니다.

```bash
# 호출 형태 (unshare --help 의 Usage 줄)
unshare [options] [<program> [<argument>...]]

# 8종 분리 (8종 네임스페이스 분리)
unshare -m \
  -u \
  -i \
  -n \
  -p \
  -U \
  -C \
  -T \
  --fork \
  --mount-proc \
  --map-root-user \
  bash

# 단일 자원 격리 확인 (개별 네임스페이스 격리 확인)
unshare --uts bash -c 'hostname ns-demo; hostname'
unshare --net ip -brief link

# PID 격리와 /proc 재마운트 및 자식 정리 (PID 격리와 자식 제어)
unshare --pid \
  --fork \
  --mount-proc \
  --kill-child \
  bash -c 'ps -ef'

# 마운트 전파 정책 지정 (마운트 전파 정책 제어)
unshare -m --propagation slave findmnt -no PROPAGATION -T 경로

# 비특권 User NS 와 다중 ID 매핑 (User NS 비특권 매핑)
unshare -U \
  -r \
  --map-auto \
  bash -c 'id; cat /proc/self/uid_map'

# Time NS 오프셋 적용 (Time NS 시계 오프셋)
unshare -T \
  --fork \
  --boottime 86400 \
  --monotonic 3600 \
  uptime -p

# 바인드 마운트로 네임스페이스 영속화 (네임스페이스 영속 바인드)
unshare --net=/tmp/cmd-unshare/ns/netns-demo ip link set lo up
```

### 주요 옵션 요약

`unshare --help` 옵션을 역할별로 묶었습니다. 기본 동작은 `util-linux 2.41.3` 기준입니다.[^man-unshare]

```bash
# 분류   옵션                                            역할 (괄호는 암묵 포함 옵션)
# NS     -m, --mount[=<file>]                            Mount NS 분리 (file 지정 시 바인드 영속화)
# NS     -u, --uts[=<file>]                              UTS NS 분리 (호스트명·도메인명)
# NS     -i, --ipc[=<file>]                              IPC NS 분리 (System V·POSIX MQ)
# NS     -n, --net[=<file>]                              Network NS 분리
# NS     -p, --pid[=<file>]                              PID NS 분리 (자식 프로세스 번호 공간)
# NS     -U, --user[=<file>]                             User NS 분리
# NS     -C, --cgroup[=<file>]                           Cgroup NS 분리
# NS     -T, --time[=<file>]                             Time NS 분리
# 마운트 --mount-proc[=<dir>]                            procfs 마운트, 기본 /proc (--mount)
# 마운트 --propagation private|shared|slave|unchanged    마운트 전파 재귀 설정 (기본 private)
# 마운트 --mount-binfmt[=<dir>]                          binfmt_misc 마운트 (--user·--mount, 미실측)
# 마운트 -l, --load-interp <file>                        binfmt 정의 등록 (--mount-binfmt, 미실측)
# 실행   -f, --fork                                      명령을 자식으로 fork 해 실행
# 실행   --kill-child[=<signame>]                        종료 시 자식에 시그널 (--fork, 기본 SIGKILL)
# 실행   -R, --root <dir>                                루트 디렉터리 변경 (chroot, 미실측)
# 실행   -w, --wd <dir>                                  작업 디렉터리 변경
# 실행   -S, --setuid <uid> / -G, --setgid <gid>         진입 후 UID / GID 변경 (보조 그룹 해제)
# 매핑   -r, --map-root-user                             현재 EUID·EGID -> 0 (--user·--setgroups=deny)
# 매핑   -c, --map-current-user                          현재 EUID·EGID 유지 (--user·--setgroups=deny)
# 매핑   --map-user <uid|name>                           현재 EUID 를 지정 UID 로 (--user)
# 매핑   --map-group <gid|name>                          현재 EGID 를 지정 GID 로 (--user·deny)
# 매핑   --map-users <in>:<out>:<cnt>|auto|subids|all    UID 대역 매핑 (--user)
# 매핑   --map-groups <in>:<out>:<cnt>|auto|subids|all   GID 대역 매핑 (--user)
# 매핑   --map-auto                                      subuid·subgid 첫 블록을 0 부터 자동 매핑
# 매핑   --owner <uid>:<gid>                             User NS 소유자 지정 (--user)
# 매핑   --setgroups allow|deny                          setgroups(2) 허용 또는 차단
# 매핑   --keep-caps                                     User NS 가 부여한 capability 유지
# 시계   --monotonic <sec> / --boottime <sec>            MONOTONIC / BOOTTIME 오프셋 (-T 필요)
# 기타   -h, --help / -V, --version                      도움말 / 버전 출력
```



## 종료 코드

> 자체 실패는 `1`, 실행 실패는 `126`·`127` 입니다. 진입 뒤에는 자식 종료 코드를 그대로 넘깁니다.[^exit]

```bash
# 0    정상 종료 (자식 프로그램 0 종료 포함)
# 1    잘못된 옵션, 인자 충돌, unshare(2)·mount(2)·파일 쓰기 실패 등
# 126  실행 권한 없음 (Permission denied)
# 127  명령을 찾지 못함 (No such file or directory)
# N    자식 프로그램 종료 코드 N (시그널 종료는 128+시그널 번호)

# 버전·성공·자식 종료 코드 전달
unshare --version >/dev/null; echo "rc=$?"             # rc=0
unshare true; echo "rc=$?"                             # rc=0
unshare bash -c 'exit 42'; echo "rc=$?"                # rc=42
unshare --fork bash -c 'exit 42'; echo "rc=$?"         # rc=42
unshare --fork bash -c 'kill -TERM $$'; echo "rc=$?"   # rc=143

# 알 수 없는 옵션과 의존 옵션 누락은 1 로 끝난다
unshare --no-such-opt 2>&1; echo "rc=$?"
# unshare: unrecognized option '--no-such-opt' / Try 'unshare --help' for more information. / rc=1

unshare --monotonic 10 true 2>&1; echo "rc=$?"
# unshare: options --monotonic and --boottime require unsharing of a time namespace (-T) / rc=1

# 비특권 권한 부족(EPERM)도 1 로 끝난다 (dev 계정)
sudo -u dev unshare --net true 2>&1; echo "rc=$?"
# unshare: unshare failed: Operation not permitted / rc=1

# 실행 권한 부재(126)와 명령 부재(127). 126 예는 「실습 준비」 의 디렉터리가 있어야 한다
sudo touch /tmp/cmd-unshare/not-exec && sudo chmod 644 /tmp/cmd-unshare/not-exec
sudo unshare /tmp/cmd-unshare/not-exec 2>&1; echo "rc=$?"
# unshare: failed to execute /tmp/cmd-unshare/not-exec: Permission denied / rc=126

unshare no-such-cmd-xyz 2>&1; echo "rc=$?"
# unshare: failed to execute no-such-cmd-xyz: No such file or directory / rc=127
```



## 유스케이스

> 모든 예제는 `/tmp/cmd-unshare` 에서 실행합니다. 뒤 예제는 앞 예제에서 푼 옵션과 디렉터리를 이어 씁니다.

### 실습 준비

> 아래 블록을 실행해 작업 디렉터리를 권한별로 만들고 기준 환경을 확인합니다.

VM 의 `/` 와 `/tmp` 는 `shared` 마운트 전파 상태입니다. 비특권 예제는 `dev`(UID 1000) 계정으로 실행합니다.

```bash
# 작업 디렉터리 생성 (「마운트 전파 정책 제어」·「User NS 비특권 매핑」·「네임스페이스 영속 바인드」 사용)
sudo rm -rf /tmp/cmd-unshare
sudo install -d -m 755 /tmp/cmd-unshare
sudo install -d \
  -m 755 \
  -o root \
  -g root \
  /tmp/cmd-unshare/ns /tmp/cmd-unshare/prop
sudo install -d \
  -m 755 \
  -o dev \
  -g dev \
  /tmp/cmd-unshare/dev

# 버전·커널·전파·상한·dev 계정 확인
unshare --version                             # unshare from util-linux 2.41.3
uname -r                                      # 7.2.12-orbstack-00394-gbecdd6130068
findmnt -no TARGET,FSTYPE,PROPAGATION -T /    # / btrfs shared
findmnt -no TARGET,FSTYPE,PROPAGATION -T /tmp # /tmp tmpfs shared
sysctl -n user.max_user_namespaces            # 32138
sudo -u dev id                                # uid=1000(dev) gid=1000(dev) groups=1000(dev)
grep '^dev:' /etc/subuid /etc/subgid          # /etc/subuid:dev:100000:65536 / /etc/subgid:dev:100000:65536
```

이 VM 커널에는 `kernel.apparmor_restrict_unprivileged_userns` sysctl 파일이 없습니다. 일반 Ubuntu 24.04+ 호스트에서 비특권 User NS 가 막히면 해당 sysctl 을 확인합니다.

### 8종 네임스페이스 분리

> 8개 플래그를 모두 주면 호스트와 다른 inode 의 8종 네임스페이스 세트가 만들어집니다.

```bash
# 호스트 기준선 inode 출력
readlink /proc/self/ns/{cgroup,ipc,mnt,net,pid,time,user,uts}

# 8종 네임스페이스 동시 분리
#   -m -u -i -n -p -U -C -T  8종 네임스페이스 전체 분리
#   --fork                   명령을 자식으로 fork 해 PID·Time NS 진입
#   --mount-proc             새 Mount NS 에 /proc 재마운트
#   --map-root-user          현재 EUID·EGID 를 내부 0:0 으로 매핑 (-r)
sudo unshare -m \
  -u \
  -i \
  -n \
  -p \
  -U \
  -C \
  -T \
  --fork \
  --mount-proc \
  --map-root-user \
  bash -c 'readlink /proc/self/ns/{cgroup,ipc,mnt,net,pid,time,user,uts}'
```

```bash
# 결과 (호스트 8줄 다음 분리 후 8줄)
cgroup:[4026532292]
ipc:[4026532290]
mnt:[4026532288]
net:[4026532305]
pid:[4026532291]
time:[4026531834]
user:[4026531837]
uts:[4026532289]
cgroup:[4026532304]
ipc:[4026532302]
mnt:[4026532300]
net:[4026532309]
pid:[4026532303]
time:[4026532841]
user:[4026532298]
uts:[4026532301]
```

### 개별 네임스페이스 격리 확인

> `--uts`·`--ipc`·`--net`·`--cgroup` 네 가지를 하나씩 분리해 격리되는 자원을 확인합니다.

```bash
# UTS: 내부 hostname 변경이 호스트에 번지지 않는다
echo "host_before=$(hostname)"                                           # host_before=ubuntu
sudo unshare --uts bash -c 'hostname ns-demo; echo "inside=$(hostname)"' # inside=ns-demo
echo "host_after=$(hostname)"                                            # host_after=ubuntu

# IPC: 호스트 공유 메모리 세그먼트가 새 IPC NS 에서는 보이지 않는다
SHMID=$(sudo ipcmk -M 4096 | awk '{print $NF}')
sudo ipcs -m | grep -E "Shared|key|$SHMID"
sudo unshare --ipc ipcs -m
sudo ipcrm -m "$SHMID" >/dev/null
```

```bash
# 결과 (호스트 다음 새 IPC NS)
------ Shared Memory Segments --------
key        shmid      owner      perms      bytes      nattch     status      
0x013c5777 51         root       644        4096       0                       
------ Shared Memory Segments --------
key        shmid      owner      perms      bytes      nattch     status      
```

```bash
# Network: 초기 인터페이스는 DOWN 상태 lo 하나뿐이다
sudo unshare --net ip -brief link    # lo               DOWN           00:00:00:00:00:00 <LOOPBACK>

# Cgroup: 임시 cgroup v2 경로가 --cgroup 뒤 / 로 보인다
sudo mkdir -p /sys/fs/cgroup/cmd-unshare-cg
sudo bash -c '
  echo $$ > /sys/fs/cgroup/cmd-unshare-cg/cgroup.procs
  echo "before=$(cat /proc/self/cgroup)"
  unshare --cgroup bash -c "echo after=\$(cat /proc/self/cgroup)"
'
sudo rmdir /sys/fs/cgroup/cmd-unshare-cg
# before=0::/cmd-unshare-cg
# after=0::/

# 일부 NS 만 분리하고 lsns -p 로 공유·분리 범위를 확인한다
sudo bash -c '
unshare --uts \
  --ipc \
  --pid \
  --fork \
  --mount-proc \
  bash -c "hostname ns-lab; sleep 5" &
UPID=$!; sleep 0.4; CPID=$(pgrep -P "$UPID" | head -n1); lsns -p "$CPID"
kill "$UPID" "$CPID" 2>/dev/null || true; wait "$UPID" 2>/dev/null || true
'
```

```bash
# 결과 (lsns -p 12889)
        NS TYPE   NPROCS   PID USER COMMAND
4026531834 time       23     1 root /usr/lib/systemd/systemd --system --deserial
... (user·cgroup·net 도 PID 1 의 같은 COMMAND)
4026532743 mnt         2 12887 root unshare --uts --ipc --pid --fork --mount-pro
4026532745 uts         2 12887 root unshare --uts --ipc --pid --fork --mount-pro
4026532746 ipc         2 12887 root unshare --uts --ipc --pid --fork --mount-pro
4026532747 pid         1 12889 root └─sleep 5
```

`mnt`·`uts`·`ipc` 는 `unshare`(12887)와 `sleep`(12889) 둘을 묶었습니다. `pid` 만 자식 `12889` 혼자(`NPROCS=1`) 분리됐습니다.

### PID 격리와 자식 제어

> `--pid` 는 `--fork` 와 `--mount-proc` 을 함께 써야 셸 PID 와 `/proc` 목록이 일치합니다.

```bash
# --fork 만 주면 $$ 는 1 이지만 /proc 은 호스트 번호를 가리킨다
sudo unshare --pid --fork \
  bash -c 'echo "PID=$$ proc_self=$(readlink /proc/self)"'
# PID=1 proc_self=12876

# --mount-proc 을 더하면 /proc 도 새 PID NS 기준으로 마운트된다
sudo unshare --pid \
  --fork \
  --mount-proc \
  bash -c 'echo "PID=$$ proc_self=$(readlink /proc/self)"; ps -ef'
```

```bash
# 결과
PID=1 proc_self=2
UID          PID    PPID  C STIME TTY          TIME CMD
root           1       0  0 10:02 pts/2    00:00:00 ps -ef
```

`proc_self=2` 는 `$(readlink /proc/self)` 가 서브셸(PID 2)로 실행된 결과입니다. `ps -ef` 는 `bash -c` 최적화로 PID 1 로 `exec` 됐습니다.

```bash
# --kill-child 유무별 unshare SIGKILL 뒤 자식 sleep 잔존 수 비교
#   --kill-child  unshare 종료 시 자식(PID 1)에 시그널 전송 (기본 SIGKILL, --fork 암묵)
sudo bash -c '
set +m
unshare --pid \
  --fork \
  --mount-proc \
  bash -c "sleep 441 & sleep 442 & wait" &
U1=$!; sleep 0.3; kill -KILL "$U1"; sleep 0.3
echo "no_killchild_sleeps=$(pgrep -x sleep -a | grep -cE "44[12]")"
pgrep -x sleep -a | grep -E "44[12]" |
  awk "{print \$1}" | xargs -r kill -9 2>/dev/null

unshare --pid \
  --fork \
  --mount-proc \
  --kill-child \
  bash -c "sleep 443 & sleep 444 & wait" &
U2=$!; sleep 0.3; kill -KILL "$U2"; sleep 0.3
echo "with_killchild_sleeps=$(pgrep -x sleep -a | grep -cE "44[34]")"
'
# no_killchild_sleeps=2
# with_killchild_sleeps=0
```

### 마운트 전파 정책 제어

> `--propagation` 은 새 Mount NS 안에서 마운트 이벤트가 호스트와 오가는 방향을 재귀 지정합니다.

```bash
# shared 바인드 부모 아래 기본값(생략)과 네 모드의 PROPAGATION 값 비교
#   --propagation  private, shared, slave, unchanged 중 하나 지정
sudo bash -c '
P=/tmp/cmd-unshare/prop
mkdir -p $P/sub
mount --bind $P $P
mount --make-shared $P
echo "parent_prop=$(findmnt -no PROPAGATION -T $P)"
for mode in default private shared slave unchanged; do
  if [ "$mode" = "default" ]; then p=$(unshare -m findmnt -no PROPAGATION -T $P)
  else p=$(unshare -m --propagation "$mode" findmnt -no PROPAGATION -T $P); fi
  echo "mode=$mode child_prop=$p"
done
'
```

```bash
# 결과
parent_prop=shared
mode=default child_prop=private
mode=private child_prop=private
mode=shared child_prop=shared
mode=slave child_prop=private,slave
mode=unchanged child_prop=shared
```

`private` 는 자식 마운트를 숨기고 `shared` 는 호스트에도 드러냅니다. `slave` 는 호스트→자식 단방향 전파만 허용합니다.

```bash
# 실제 tmpfs 마운트로 private·shared·slave 전파 방향 검증
sudo bash -c '
P=/tmp/cmd-unshare/prop
unshare -m --propagation private bash -c "mount -t tmpfs tmpfs $P/sub"
echo "host_sees_after_private=$(mountpoint -q $P/sub && echo yes || echo no)"
unshare -m --propagation shared bash -c "mount -t tmpfs tmpfs $P/sub"
echo "host_sees_after_shared=$(mountpoint -q $P/sub && echo yes || echo no)"
umount $P/sub

unshare -m --propagation slave bash -c "
sleep 0.5; echo slave_sees_host=\$(mountpoint -q $P/sub && echo yes || echo no)
mkdir -p $P/sub2; mount -t tmpfs tmpfs $P/sub2
" &
SP=$!; sleep 0.2; mount -t tmpfs tmpfs $P/sub; wait "$SP"
echo "host_sees_slave_sub2=$(mountpoint -q $P/sub2 && echo yes || echo no)"
umount $P/sub; rmdir $P/sub2; umount $P
'
```

```bash
# 결과
host_sees_after_private=no
host_sees_after_shared=yes
slave_sees_host=yes
host_sees_slave_sub2=no
```

### User NS 비특권 매핑

> 일반계정(`dev`, UID 1000)은 `sudo` 없이 `-U` 와 매핑 옵션을 조합해 내부 `root` 권한이나 다중 ID 대역을 얻습니다.

```bash
# -U -r: UID·GID 1000 -> 0:0 단일 매핑, setgroups deny 자동 적용 (호스트 user ns=4026531837)
sudo -u dev unshare -U -r \
  bash -c 'id; cat /proc/self/uid_map /proc/self/gid_map /proc/self/setgroups
    readlink /proc/self/ns/user
    grep -E "^Cap(Inh|Prm|Eff|Amb):" /proc/self/status'

# -U -c: 현재 UID·GID 를 동일 번호(1000:1000)로 매핑
#   -c, --map-current-user  현재 EUID·EGID 를 동일 번호로 매핑 (--user·--setgroups=deny)
sudo -u dev unshare -U -c \
  bash -c 'id; cat /proc/self/uid_map /proc/self/setgroups
    grep -E "^Cap(Inh|Prm|Eff|Amb):" /proc/self/status'
```

```bash
# 결과 (-U -r 다음 -U -c)
uid=0(root) gid=0(root) groups=0(root)
         0       1000          1
         0       1000          1
deny
user:[4026532737]
CapInh:	0000000000000000
CapPrm:	000001ffffffffff
CapEff:	000001ffffffffff
CapAmb:	0000000000000000
uid=1000(dev) gid=1000(dev) groups=1000(dev)
      1000       1000          1
deny
CapInh:	0000000000000000
CapPrm:	0000000000000000
CapEff:	0000000000000000
CapAmb:	0000000000000000
```

`-U -r` 은 내부 UID `0` 이라 `CapPrm`·`CapEff` 가 유지되지만 `-U -c` 는 `execve` 뒤 모두 `0` 입니다. 비-0 UID 에도 capability 를 남기려면 `--keep-caps` 를 붙입니다.

```bash
# 임의 UID·GID 매핑과 --keep-caps 효과 (--keep-caps 없으면 네 줄 모두 0000000000000000)
#   --map-user   현재 EUID 를 지정 UID 로 매핑 (--user)
#   --map-group  현재 EGID 를 지정 GID 로 매핑 (--user·--setgroups=deny)
#   --keep-caps  User NS capability 를 execve 뒤에도 유지
sudo -u dev unshare \
  --map-user 100 \
  --map-group 100 \
  bash -c 'id; cat /proc/self/uid_map /proc/self/setgroups'
# uid=100(syslog) gid=100(users) groups=100(users) / 100 1000 1 / deny

sudo -u dev unshare \
  --map-user 1000 \
  --map-group 1000 \
  --keep-caps \
  bash -c 'id; grep -E "^Cap(Inh|Prm|Eff|Amb):" /proc/self/status'
```

```bash
# 결과 (-U -r --keep-caps 도 CapInh·CapAmb 까지 모두 000001ffffffffff)
uid=1000(dev) gid=1000(dev) groups=1000(dev)
CapInh:	000001ffffffffff
CapPrm:	000001ffffffffff
CapEff:	000001ffffffffff
CapAmb:	000001ffffffffff
```

다중 ID 대역은 `--map-users=auto` 나 `--map-auto` 를 씁니다. 두 옵션은 `newuidmap`·`newgidmap` 을 부릅니다.[^man-unshare]

```bash
# --map-users=auto 단독 실행 시 현재 EUID(1000)가 빠져 65534(nobody)가 된다
#   --map-users   inneruid:outeruid:count 또는 auto·subids·all 로 UID 대역 매핑
#   --map-groups  innergid:outergid:count 또는 auto·subids·all 로 GID 대역 매핑
sudo -u dev unshare \
  --map-users=auto \
  --map-groups=auto \
  bash -c 'id; cat /proc/self/uid_map /proc/self/setgroups'
# uid=65534(nobody) gid=65534(nogroup) groups=65534(nogroup) / 0 100000 65536 / allow

# -r 과 --map-auto 조합: 0->1000, 1..65535->100000..165534, setgroups 는 allow
#   --map-auto  --map-users=auto 와 --map-groups=auto 축약형
sudo -u dev unshare -U \
  -r \
  --map-auto \
  bash -c '
  id; cat /proc/self/uid_map /proc/self/setgroups
  touch /tmp/cmd-unshare/dev/mapped && chown 1:1 /tmp/cmd-unshare/dev/mapped
  ls -ln /tmp/cmd-unshare/dev/mapped
'
ls -ln /tmp/cmd-unshare/dev/mapped
```

```bash
# 결과 (내부 1:1 다음 호스트 100000:100000)
uid=0(root) gid=0(root) groups=0(root)
         0       1000          1
         1     100000      65535
allow
-rw-r--r-- 1 1 1 0 Dec 21 10:02 /tmp/cmd-unshare/dev/mapped
-rw-r--r-- 1 100000 100000 0 Dec 21 10:02 /tmp/cmd-unshare/dev/mapped
```

직접 범위를 쓸 때는 `util-linux 2.39` 부터 `inner:outer:count` 순서입니다.[^man-unshare]

```bash
# 직접 범위 지정과 미할당 대역 거부
sudo -u dev unshare \
  -U \
  --map-root-user \
  --map-users=1:100000:10 \
  --map-groups=1:100000:10 \
  bash -c 'cat /proc/self/uid_map /proc/self/setgroups'
# 0 1000 1 / 1 100000 10 / allow

sudo -u dev unshare --map-users=1:200000:10 true 2>&1; echo "rc=$?"
# newuidmap: uid range [1-11) -> [200000-200010) not allowed / rc=1

# --setgroups allow: --map-groups=auto 는 통과, --map-group 과는 상호 배타 오류
#   --setgroups  User NS 내 setgroups(2) allow 또는 deny 지정
sudo -u dev unshare \
  -U \
  --setgroups allow \
  --map-users=auto \
  --map-groups=auto \
  cat /proc/self/setgroups
# allow

sudo -u dev unshare \
  -U \
  --setgroups allow \
  --map-group 0 \
  cat /proc/self/setgroups 2>&1; echo "rc=$?"
# unshare: options --setgroups=allow and --map-group are mutually exclusive / rc=1

sudo -u dev unshare -U --setgroups=deny cat /proc/self/setgroups    # deny

# --owner 로 소유자를 지정하고 --wd·--setuid·--setgid 로 실행 환경을 바꾼다
#   --owner   새 User NS 의 부모 쪽 소유자 uid:gid (--user)
#   --wd      진입 후 작업 디렉터리 변경 (-w)
#   --setuid  진입 후 UID 변경 (-S)
#   --setgid  진입 후 GID 변경 및 보조 그룹 해제 (-G)
sudo unshare --owner 1000:1000 bash -c 'id; readlink /proc/self/ns/user'
# uid=65534(nobody) gid=65534(nogroup) groups=65534(nogroup) / user:[4026532752]

sudo unshare --wd /tmp pwd                     # /tmp
sudo unshare --setuid 1000 --setgid 1000 id    # uid=1000(dev) gid=1000(dev) groups=1000(dev)
```

### Time NS 시계 오프셋

> `-T` 와 `--boottime`·`--monotonic` 으로 단조·부팅 시계만 옮기고 `CLOCK_REALTIME` 은 그대로 둡니다.[^man-timens]

```bash
# 호스트 기준선 시계와 uptime 조회
python3 -c 'import time; t = lambda c: int(time.clock_gettime(c))  # 0·1·7
print("host", f"REALTIME={t(0)} BOOTTIME={t(7)} MONOTONIC={t(1)}")'
uptime -p

# 부팅 시계 +86400초(1일), 단조 시계 +3600초(1시간) 적용
#   --boottime   CLOCK_BOOTTIME 오프셋(초, -T 필요)
#   --monotonic  CLOCK_MONOTONIC 오프셋(초, -T 필요)
sudo unshare \
  -T \
  --fork \
  --boottime 86400 \
  --monotonic 3600 \
  bash -c 'cat /proc/self/timens_offsets; python3 -c "
import time; t = lambda c: int(time.clock_gettime(c))
print(\"ns  \", f\"REALTIME={t(0)} BOOTTIME={t(7)} MONOTONIC={t(1)}\")"
    uptime -p'
```

```bash
# 결과 (호스트 다음 Time NS 내부)
host REALTIME=1797814971 BOOTTIME=256417 MONOTONIC=256417
up 2 days, 23 hours, 13 minutes
monotonic        3600         0
boottime        86400         0
ns   REALTIME=1797814971 BOOTTIME=342817 MONOTONIC=260017
up 3 days, 23 hours, 13 minutes
```

```bash
# dev 계정의 비특권 Time NS 오프셋 (+3600초)
sudo -u dev unshare -U \
  -T \
  --fork \
  --boottime 3600 \
  bash -c 'cat /proc/self/timens_offsets; uptime -p'
```

```bash
# 결과
monotonic           0         0
boottime         3600         0
up 3 days, 13 minutes
```

### 네임스페이스 영속 바인드

> `-n=/경로` 처럼 파일을 넘기면 바인드 마운트로 네임스페이스가 프로세스 종료 뒤에도 남습니다.[^man-unshare]

```bash
# Network NS 영속화, lo 활성화, 종료 뒤 유지 확인, nsenter 진입, umount 해제
sudo touch /tmp/cmd-unshare/ns/netns-demo
sudo unshare --net=/tmp/cmd-unshare/ns/netns-demo ip link set lo up
sudo findmnt -no TARGET,SOURCE,FSTYPE,PROPAGATION /tmp/cmd-unshare/ns/netns-demo
sudo lsns -t net | grep -E 'NS|netns-demo'
sudo nsenter --net=/tmp/cmd-unshare/ns/netns-demo ip -brief link
sudo umount /tmp/cmd-unshare/ns/netns-demo
sudo findmnt -no TARGET /tmp/cmd-unshare/ns/netns-demo || echo "gone"
sudo rm -f /tmp/cmd-unshare/ns/netns-demo
```

```bash
# 결과
/tmp/cmd-unshare/ns/netns-demo nsfs[net:[4026532754]] nsfs shared
        NS TYPE NPROCS PID USER    NETNSID NSFS                           COMMAND
4026532754 net       0     root            /tmp/cmd-unshare/ns/netns-demo 
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP> 
gone
```

### 실습 정리

> 「주의사항과 동작 원리」 재현을 모두 끝낸 뒤 아래 명령으로 잔여 마운트와 임시 디렉터리를 지웁니다.

```bash
# 잔여 마운트 확인 뒤 /tmp/cmd-unshare 삭제
sudo findmnt | grep cmd-unshare || echo "no leftover mounts"    # no leftover mounts
sudo rm -rf /tmp/cmd-unshare
ls -d /tmp/cmd-unshare 2>&1 || echo "dir removed"               # dir removed
```



## 주의사항과 동작 원리

> 실측에서 확인한 `unshare` 함정 여섯 가지와 에러 원인을 재현 출력과 함께 모았습니다.

### PID fork 누락과 ENOMEM

> `--pid` 만 쓰고 `--fork` 를 빼면 첫 자식 종료 직후 둘째 `fork()` 가 `ENOMEM` 으로 실패합니다.

`unshare(CLONE_NEWPID)` 는 셸을 옮기지 않고 `pid_ns_for_children` 만 바꾸므로, PID 1 인 첫 자식이 끝나면 PID 할당이 닫힙니다. 상세 함수는 [namespace 8종·구조·시스템 콜](../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md)을 봅니다.

```bash
# --fork 누락 재현
sudo unshare --pid bash -c 'echo "shell_pid=$$"
  readlink /proc/$$/ns/pid /proc/$$/ns/pid_for_children
  /bin/echo "second_fork"; true' 2>&1; echo "rc=$?"
```

```bash
# 결과
shell_pid=14217
pid:[4026532291]
pid:[4026532852]
bash: fork: Cannot allocate memory
rc=254
```

`--pid` 와 `--fork` 는 항상 짝으로 씁니다. 다만 `--pid=/경로` 영속 바인드는 `--fork` 없이도 성공하는데, `util-linux 2.36+` 가 `pid_for_children` 을 바인드하기 때문입니다.[^man-unshare]

```bash
# --fork 없이도 바인드 마운트는 남지만 내부 둘째 fork 는 여전히 실패한다
sudo bash -c '
touch /tmp/cmd-unshare/ns/pid-test
unshare --pid=/tmp/cmd-unshare/ns/pid-test \
  bash -c "echo a=\$(readlink /proc/self/ns/pid) \
    b=\$(readlink /proc/self/ns/pid_for_children)"
findmnt -no TARGET,SOURCE,FSTYPE /tmp/cmd-unshare/ns/pid-test
umount /tmp/cmd-unshare/ns/pid-test && rm -f /tmp/cmd-unshare/ns/pid-test
'
# bash: fork: Cannot allocate memory
# /tmp/cmd-unshare/ns/pid-test nsfs[pid:[4026532737]] nsfs
```

### 비특권 mount-proc 실패

> `dev` 계정은 `-U -r` 없이 `--mount-proc` 을 못 쓰고, `-U -r` 만 줘도 `--pid --fork` 없이는 거부됩니다.

```bash
# -U -r 누락 -> Mount NS 단계 EPERM
sudo -u dev unshare --mount-proc true 2>&1; echo "rc=$?"
# unshare: unshare failed: Operation not permitted / rc=1

# --pid --fork 누락 -> /proc 마운트 단계 EPERM
sudo -u dev unshare -U \
  -r \
  --mount-proc \
  true 2>&1; echo "rc=$?"
# unshare: mount /proc failed: Operation not permitted / rc=1

# -U -r -p -f --mount-proc 모두 지정 -> 성공
sudo -u dev unshare -U \
  -r \
  -p \
  -f \
  --mount-proc \
  bash -c 'echo "PID=$$ proc_self=$(readlink /proc/self)"; ps -ef'
```

```bash
# 결과 (성공)
PID=1 proc_self=2
UID          PID    PPID  C STIME TTY          TIME CMD
root           1       0  0 10:02 pts/2    00:00:00 ps -ef
```

User NS 안에서 새 `procfs` 를 마운트하려면 민감 경로 노출을 막기 위해 새 PID NS 가 필요합니다.[^man-userns] 마찬가지로 `-u` 를 빼면 `hostname` 변경도 `hostname: you must be root to change the host name`(`rc=1`)으로 실패합니다.

### setgroups deny 중복 지정 오류

> `util-linux 2.41.3` 에서 `-r`·`--map-group`·`--map-groups=auto` 와 `--setgroups=deny` 를 함께 주면 `EPERM` 이 납니다.[^unshare-src]

```bash
# 이미 deny/newgidmap 을 처리하는 옵션에 --setgroups=deny 를 겹쳐 쓰면 실패한다
sudo -u dev unshare \
  -U \
  -r \
  --setgroups=deny \
  bash -c 'cat /proc/self/setgroups' 2>&1; echo "rc=$?"
# unshare: write failed /proc/self/setgroups: Operation not permitted / rc=1

sudo -u dev unshare \
  -U \
  --setgroups=deny \
  --map-users=auto \
  --map-groups=auto \
  true 2>&1; echo "rc=$?"
# unshare: write failed /proc/self/setgroups: Operation not permitted / rc=1

# strace 로 확인한 이중 쓰기
sudo strace -e trace=unshare,openat,write \
  unshare -U \
  -r \
  --setgroups=deny \
  true 2>&1 \
  | grep -E 'unshare|setgroups|gid_map|uid_map|EPERM'
```

```bash
# 결과 (strace)
unshare(CLONE_NEWUSER)                  = 0
openat(AT_FDCWD, "/proc/self/uid_map", O_WRONLY) = 3
openat(AT_FDCWD, "/proc/self/setgroups", O_WRONLY) = 3
openat(AT_FDCWD, "/proc/self/gid_map", O_WRONLY) = 3
openat(AT_FDCWD, "/proc/self/setgroups", O_WRONLY) = 3
write(3, "deny", 4)                     = -1 EPERM (Operation not permitted)
write(2, "unshare: ", 9unshare: )                = 9
write(2, "write failed /proc/self/setgroup"..., 33write failed /proc/self/setgroups) = 33
```

`sys-utils/unshare.c` 는 `-r` 처리 때 `deny` 와 `gid_map` 을 먼저 쓰고, 다음 블록이 `--setgroups=deny` 를 한 번 더 씁니다. 커널은 `gid_map` 기록 뒤 `setgroups` 수정을 막으므로 `-EPERM` 을 돌려줍니다.[^unshare-src]

`-r`·`-c`·`--map-group` 을 쓸 때는 `--setgroups=deny` 를 생략합니다. `deny` 가 된 User NS 에서는 `echo allow > /proc/self/setgroups` 가 `Operation not permitted` 로 실패합니다.

### 마운트 전파 기본값과 영속 바인드

> `unshare -m` 은 기본으로 전파를 `private` 로 바꿉니다. `--mount=<file>` 은 부모가 `shared` 면 실패합니다.[^man-unshare]

```bash
# -m 없이 --propagation 만 주면 조용히 무시된다
sudo unshare --propagation private findmnt -no PROPAGATION -T /tmp    # shared

# shared 부모 아래 --mount=<file> 실패 vs private 바인드 부모 아래 성공
sudo bash -c '
N=/tmp/cmd-unshare/ns
touch $N/mntns-fail
unshare --mount=$N/mntns-fail true 2>&1; echo "mnt_shared_rc=$?"
rm -f $N/mntns-fail
mkdir -p $N/priv; mount --bind $N/priv $N/priv; mount --make-private $N/priv
touch $N/priv/mntns-demo
unshare --mount=$N/priv/mntns-demo true 2>&1; echo "mnt_priv_rc=$?"
findmnt -no TARGET,SOURCE,FSTYPE $N/priv/mntns-demo
umount $N/priv/mntns-demo; umount $N/priv; rm -rf $N/priv
'
```

```bash
# 결과
unshare: mount /proc/14202/ns/mnt on /tmp/cmd-unshare/ns/mntns-fail failed: Invalid argument
mnt_shared_rc=1
mnt_priv_rc=0
/tmp/cmd-unshare/ns/priv/mntns-demo nsfs[mnt:[4026532852]] nsfs
```

호스트 마운트를 계속 받아야 하면 `--propagation slave` 나 `unchanged` 를 명시합니다.

### fork 시그널 무시와 kill-child

> `--fork` 로 자식을 기다리는 `unshare` 는 `SIGINT` 와 `SIGTERM` 을 무시합니다. 자식으로 전달하지도 않습니다.[^man-unshare]

```bash
# SIGTERM 은 무시되고 SIGKILL 때만 --kill-child 가 자식 트리를 정리한다
sudo bash -c '
set +m
unshare --pid \
  --fork \
  --mount-proc \
  --kill-child \
  bash -c "sleep 443 & sleep 444 & wait" &
U2=$!; sleep 0.3; kill -TERM "$U2"; sleep 0.2
echo "after_SIGTERM=$(kill -0 "$U2" 2>/dev/null && echo alive || echo dead)" \
  "sleeps=$(pgrep -x sleep -a | grep -cE "44[34]")"
kill -KILL "$U2"; sleep 0.3
echo "after_SIGKILL=$(kill -0 "$U2" 2>/dev/null && echo alive || echo dead)" \
  "sleeps=$(pgrep -x sleep -a | grep -cE "44[34]")"
'
# after_SIGTERM=alive sleeps=2
# after_SIGKILL=dead sleeps=0
```

정상 종료가 필요하면 `unshare` 가 아니라 내부 자식 PID 로 시그널을 보냅니다.

### Time NS와 execve 전환 조건

> `unshare(CLONE_NEWTIME)` 은 호출자를 옮기지 않습니다. 그러나 Linux 6.2+ 커널은 `execve()` 시점에 새 Time NS 로 전환합니다.[^timens-exec]

`unshare -T --boottime 86400 uptime -p` 도 이 VM(`7.2.12`)에서는 `--fork` 없이 오프셋이 반영됐습니다. `execve()` 의 `exec_task_namespaces()` 가 `timens_on_fork()` 를 부르기 때문입니다.[^timens-exec]

```bash
# 시스템 콜 직후(before_exec)와 execve 직후(after_exec)의 time NS·BOOTTIME 비교
sudo python3 -c '
import ctypes, os, time
libc = ctypes.CDLL(None, use_errno=True); libc.unshare(0x80)
with open("/proc/self/timens_offsets", "w") as f: f.write("boottime 3600 0\n")
print("before_exec", os.readlink("/proc/self/ns/time"),
      os.readlink("/proc/self/ns/time_for_children"),
      int(time.clock_gettime(time.CLOCK_BOOTTIME)), flush=True)
code = """import os, time
print("after_exec", os.readlink("/proc/self/ns/time"),
      os.readlink("/proc/self/ns/time_for_children"),
      int(time.clock_gettime(time.CLOCK_BOOTTIME)))"""
os.execv("/usr/bin/python3", ["python3", "-c", code])
'
```

```bash
# 결과
before_exec time:[4026531834] time:[4026532298] 256479
after_exec time:[4026532298] time:[4026532298] 260079
```

Linux 5.6~6.1 과 호환되려면 `-T` 에 `--fork` 를 붙입니다. `CLOCK_REALTIME` 은 Time NS 로 바뀌지 않습니다.[^man-timens]



## 관련 문서

> 네임스페이스 커널 원리와 `unshare` 로 컨테이너를 조립하는 실습 문서입니다.

- [리눅스 명령어 시트](../README.md) — 다른 리눅스 명령어 시트 목록
- [nsenter·lsns 참조 시트](./nsenter%C2%B7lsns.md) — 만든 네임스페이스를 조회하고 다시 진입하는 짝 명령
- [chroot·pivot_root 참조 시트](./chroot%C2%B7pivot_root.md) — 새 Mount NS 안에서 루트를 바꾸는 명령
- [namespace 8종·구조·시스템 콜](../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md) — `nsproxy`·`struct pid` 구조와 `clone`·`unshare`·`setns` 제약
- [user namespace·UID 매핑·rootless](../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md) — `uid_map`·`setgroups deny`·`/etc/subuid`·`ns_capable()` 원리
- [rootfs·namespace·pivot_root 로 컨테이너 조립](../../../../07_devops/docs/artifact/container/04-01.rootfs%C2%B7namespace%C2%B7pivot_root%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%A1%B0%EB%A6%BD.md) — `unshare` 와 OverlayFS·`pivot_root` 단일 컨테이너 조립
- [veth·cgroup·OverlayFS 로 컨테이너 두 대 통합 조립](../../../../07_devops/docs/artifact/container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md) — 영속 netns 와 `veth`·cgroup v2·OverlayFS 통합 조립



## 참고 자료

> 검증 환경과 원문 대조 근거입니다.

- 검증 환경: Ubuntu 26.04.1 LTS VM(OrbStack, aarch64), `unshare from util-linux 2.41.3` — 2026-12-21 실측
- 커널·격리 경로: `7.2.12-orbstack-00394-gbecdd6130068`, `/tmp/cmd-unshare` (실측 뒤 `umount`·삭제 완료)
- 미실측 옵션: `--mount-binfmt`, `-l/--load-interp`, `-R/--root` 는 미실측입니다. `--map-users=subids|all`, `--map-subids`, `--kill-child=<signame>`(기본 외 시그널)도 `--help`·`man 1 unshare` 만 확인했습니다.
- [unshare(1) — man7.org](https://man7.org/linux/man-pages/man1/unshare.1.html)
- [unshare(2) — man7.org](https://man7.org/linux/man-pages/man2/unshare.2.html)
- [time_namespaces(7) — man7.org](https://man7.org/linux/man-pages/man7/time_namespaces.7.html)
- [user_namespaces(7) — man7.org](https://man7.org/linux/man-pages/man7/user_namespaces.7.html)

[^man-unshare]: `man 1 unshare` (`util-linux 2.41.3`, VM 내 확인 및 <https://man7.org/linux/man-pages/man1/unshare.1.html>) — `DESCRIPTION`("If program is not given, then \"${SHELL}\" is run (default: /bin/sh)", "util-linux version 2.36 uses /proc/[pid]/ns/pid_for_children", "automatically sets propagation to private ... since util-linux version 2.27"), `-f, --fork`("ignores SIGINT and SIGTERM and does not forward any signals to the child"), `--map-users`("Before util-linux version 2.39, this option expected a comma-separated argument").
[^exit]: `man 1 unshare` (`util-linux 2.41.3`) 에는 별도 EXIT STATUS 절이 없습니다. 위 `0`·`1`·`42`·`126`·`127`·`143` 값은 실측 VM 에서 직접 실행해 확인했습니다.
[^man-timens]: `man 7 time_namespaces` (VM 내 확인 및 <https://man7.org/linux/man-pages/man7/time_namespaces.7.html>) — "Note that time namespaces do not virtualize the CLOCK_REALTIME clock."
[^man-userns]: `man 7 user_namespaces` (<https://man7.org/linux/man-pages/man7/user_namespaces.7.html>) 및 `man 1 unshare` `NOTES` — "The proc and sysfs filesystems mounting as root in a user namespace have to be restricted so that a less privileged user cannot get more access to sensitive files that a more privileged user made unavailable."
[^unshare-src]: `util-linux v2.41.3`, `sys-utils/unshare.c` 1216–1225행 (<https://github.com/util-linux/util-linux/blob/v2.41.3/sys-utils/unshare.c>) — `if (mapgroup != (gid_t) -1 && !groupmap)` 블록 안에서 `setgroups_control(SETGROUPS_DENY)`·`map_id(_PATH_PROC_GIDMAP, ...)` 실행 뒤 `if (setgrpcmd != SETGROUPS_NONE)` 블록에서 `setgroups_control(setgrpcmd)` 를 재호출합니다.
[^timens-exec]: Linux Kernel `v6.12`, `fs/exec.c` 1286행 `exec_task_namespaces()` 및 `kernel/nsproxy.c` 260–274행 (<https://github.com/torvalds/linux/blob/v6.12/kernel/nsproxy.c>, <https://github.com/torvalds/linux/blob/v6.12/fs/exec.c>) — `if (tsk->nsproxy->time_ns_for_children == tsk->nsproxy->time_ns) return 0;` 검사 뒤 `timens_on_fork(new, tsk)` 와 `switch_task_namespaces(tsk, new)` 를 호출합니다. 이 경로는 커밋 `2b5f9dad32ed`("fs/exec: switch timens when a task gets a new mm")로 들어왔으며 `v6.1` 의 `fs/exec.c` 에는 없고 `v6.2` 부터 있습니다. <https://github.com/torvalds/linux/commit/2b5f9dad32ed>
