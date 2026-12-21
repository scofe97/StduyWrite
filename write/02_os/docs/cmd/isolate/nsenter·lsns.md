---
title: nsenter·lsns 참조 시트
tags: [linux, command, isolate, nsenter, lsns, namespace, util-linux, reference]
status: draft
source:
  - nsenter from util-linux 2.41.3 (Ubuntu 26.04 `nsenter --version`·`nsenter --help`·`man nsenter` 원문)
  - lsns from util-linux 2.41.3 (Ubuntu 26.04 `lsns --version`·`lsns --help`·`man lsns` 원문)
  - https://man7.org/linux/man-pages/man1/nsenter.1.html
  - https://man7.org/linux/man-pages/man8/lsns.8.html
  - https://man7.org/linux/man-pages/man2/setns.2.html
  - macOS 26.6.2 (Darwin 25.6.0 arm64) `which nsenter lsns` 미설치 확인
related:
  - ../README.md
  - ./unshare.md
  - ../net/ss.md
  - ../process/ps.md
  - ../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md
  - ../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md
  - ../../../../07_devops/docs/artifact/container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md
  - ../../../book/learning-modern-linux/06-02.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%EC%9D%98%20%EC%83%88%EB%A1%9C%EC%9B%80%EC%9D%80%20%EC%9E%AC%EB%A3%8C%EA%B0%80%20%EC%95%84%EB%8B%88%EB%9D%BC%20%EC%A1%B0%ED%95%A9%EC%97%90%20%EC%9E%88%EB%8B%A4.md
updated: 2026-12-21
---

# nsenter·lsns 참조 시트

---

> 실행 중인 프로세스의 네임스페이스 목록을 조회하는 `lsns` 와 기존 네임스페이스에 진입하는 `nsenter` 의 옵션과 출력을 Ubuntu 26.04 VM 실측으로 정리했습니다.



## 개요

> `lsns` 는 접근 가능한 네임스페이스와 소속 프로세스를 나열합니다. `nsenter` 는 지정한 네임스페이스 안에서 다른 프로그램을 실행합니다.

두 명령 모두 `util-linux` 패키지가 제공하는 외부 바이너리입니다. 경로는 `/usr/bin/nsenter` 와 `/usr/bin/lsns` 입니다.

실측 환경은 Ubuntu 26.04.1 LTS OrbStack VM 입니다. 커널은 `7.2.12-orbstack-00394-gbecdd6130068`(aarch64) 입니다. 패키지는 `util-linux 2.41.3-3ubuntu2.2` 입니다.

```bash
# 두 명령의 역할과 기반 인터페이스 구분
# 명령      패키지       주 역할                                핵심 커널 입력
# lsns      util-linux   시스템 네임스페이스 목록과 트리 조회   /proc 및 NS_GET_* ioctl
# nsenter   util-linux   기존 네임스페이스 합류 후 명령 실행    setns(2) 와 nsfd 경로
```

커널 `setns(2)` 내부 검증과 `nsproxy` 구조는 [namespace 8종·구조·시스템 콜](../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md)에서 다룹니다. 두 명령은 리눅스 전용이라 macOS 26.6.2(Darwin 25.6.0 arm64)에는 없습니다.[^macos]



## 핵심 문법

> `lsns` 는 유형과 프로세스 옵션으로 조회 범위를 좁힙니다. `nsenter` 는 대상 PID 또는 바인드 마운트 경로로 진입할 네임스페이스를 고릅니다.

```bash
# 호출 형태 (nsenter --help, lsns --help 원문)
nsenter [options] [<program> [<argument>...]]
lsns [options] [<namespace>]

# 전체 목록과 유형·프로세스 필터 (lsns 전체 목록과 유형 필터, 프로세스별 NS와 열 선택)
lsns
lsns -t net
lsns -p PID

# 열 선택과 트리·스크립트 형식 (프로세스별 NS와 열 선택, 트리 출력과 스크립트 형식)
lsns -o NS,TYPE,NPROCS,PID,USER,COMMAND -t uts
lsns --tree=owner \
  -t user \
  -t pid \
  -t net \
  -o NS,TYPE,NPROCS,PID,USER,COMMAND
lsns -J \
  -t net \
  -o NS,TYPE,NPROCS,NETNSID,NSFS

# 대상 PID 전체 진입과 네트워크 단독 진단 (대상 PID 전체 진입, 최소 컨테이너 네트워크 진단)
nsenter -t PID -a sh -c 'hostname; ip -br addr; ps -ef'
nsenter -t PID -n ss -tlnp

# 경로 직접 진입·User NS·PID NS fork (netns 경로 직접 진입부터 여러 곳)
nsenter --net=/run/netns/cmd_nsenter_demo ip -br addr
nsenter -t PID \
  -U \
  --preserve-credentials \
  id
nsenter -t PID \
  -p \
  -m \
  --no-fork \
  sh -c 'echo $$'
```

실행할 `<program>` 을 생략하면 `${SHELL}`(기본 `/bin/sh`)이 뜹니다.[^nsenter-desc] `lsns` 의 `<namespace>` 위치 인자는 네임스페이스 inode 번호입니다.[^lsns-desc]

### lsns 출력 열

> 아래는 `lsns -H` 가 출력한 사용 가능한 전체 열 13개입니다.

```bash
# 열 이름   자료형      뜻 (lsns -H 원문 기반)
# NS        <integer>   네임스페이스 식별자 (inode 번호)
# TYPE      <string>    네임스페이스 종류 (mnt, net, ipc, user, pid, uts, cgroup, time)
# PATH      <string>    네임스페이스 경로
# NPROCS    <integer>   네임스페이스에 속한 프로세스 수
# PID       <integer>   네임스페이스 안 가장 낮은 PID
# PPID      <integer>   위 PID 의 부모 PID
# COMMAND   <string>    위 PID 의 명령줄
# UID       <integer>   위 PID 의 UID
# USER      <string>    위 PID 의 사용자 이름
# NETNSID   <string>    네트워크 서브시스템이 쓰는 netns ID
# NSFS      <string>    nsfs 마운트 지점 (주로 네트워크 서브시스템에서 사용)
# PNS       <integer>   부모 네임스페이스 식별자 (inode 번호)
# ONS       <integer>   소유자(owner) 네임스페이스 식별자 (inode 번호)
```



## 종료 코드

> `nsenter` 는 실행한 프로그램의 종료 코드를 그대로 전달합니다. `lsns` 는 일반 오류에 `1` 과 알 수 없는 `ioctl` 에 `2` 를 돌려줍니다.[^exit-codes]

`nsenter(1)` 매뉴얼에는 `EXIT STATUS` 절이 없어 아래 값은 VM 실측입니다. `126` 예는 「실습 준비」 를 먼저 실행해야 재현됩니다.

```bash
# nsenter (실측값 기준)
#   0     진입과 대상 명령이 정상 종료했다
#   N     대상 명령이 종료 코드 N 으로 끝났을 때 그대로 전파된다
#   1     PID 없음, 알 수 없는 옵션, 권한 거부, 경로 없음 등 진입 자체 오류
#   126   파일은 있으나 실행 권한이 없어 execve 실패
#   127   대상 명령을 찾지 못해 execve 실패
sudo nsenter -t 1 -u true; echo $?    # 0

sudo nsenter -t 1 -u sh -c 'exit 42'; echo $?    # 42

sudo nsenter -t 999999 -n true 2>&1; echo $?
# nsenter: cannot open /proc/999999/ns/net: No such file or directory / 1

nsenter --bogus 2>&1 | head -n 1; echo ${PIPESTATUS[0]}
# nsenter: unrecognized option '--bogus' / 1

sudo -u nobody nsenter -t 1 -n true 2>&1; echo $?
# nsenter: reassociate to namespaces failed: Operation not permitted / 1

sudo nsenter -n=/run/netns/no_such_ns true 2>&1; echo $?
# nsenter: cannot open /run/netns/no_such_ns: No such file or directory / 1

sudo nsenter -t 1 -u /tmp/cmd-nsenter/not_exec 2>&1; echo $?
# nsenter: failed to execute /tmp/cmd-nsenter/not_exec: Permission denied / 126

sudo nsenter -t 1 -u /no/such/cmd 2>&1; echo $?
# nsenter: failed to execute /no/such/cmd: No such file or directory / 127
```

```bash
# lsns (lsns(8) EXIT STATUS 절 및 실측값)
#   0   성공 (-p 에 없는 PID 를 넘겨도 빈 출력과 함께 0 반환 실측)
#   1   일반 오류 (알 수 없는 옵션, 잘못된 -t 유형, 없는 inode 인자)
#   2   커널이 모르는 ioctl 오류 (매뉴얼 명시, 커널 7.2.12 에서 미재현)
sudo lsns -t uts >/dev/null 2>&1; echo $?    # 0

sudo lsns -p 999999; echo $?    # 0

lsns --bogus 2>&1 | head -n 1; echo ${PIPESTATUS[0]}
# lsns: unrecognized option '--bogus' / 1

sudo lsns -t bogus 2>&1; echo $?
# lsns: unknown namespace type: bogus / 1

sudo lsns 999999 2>&1; echo $?
# lsns: not found namespace: 999999 / 1
```

한 줄 주석 안의 `/` 는 여러 줄 출력과 종료 코드를 이어 적은 표시입니다. 없는 PID 를 `-p` 로 넘겨도 `0` 이 반환되므로 스크립트에서는 빈 출력 여부를 함께 검사합니다.



## 유스케이스

> `/tmp/cmd-nsenter` 와 `cmd_nsenter_demo` 네트워크 네임스페이스를 만들고 목록 조회부터 최소 컨테이너 진단과 자격 증명까지 실측합니다.

### 실습 준비

> 아래 블록을 Ubuntu 26.04 VM 에서 한 번 실행하면 모든 예제가 쓰는 격리 대상 3종이 준비됩니다.

주소 `198.51.100.10/24` 는 RFC 5737 문서용 대역입니다. 출력의 PID 와 inode 번호 및 PID 1 의 `COMMAND` 표기(`/sbin/init` 또는 `systemd`)는 부팅과 실행마다 달라집니다.

```bash
# 격리 작업 폴더와 정적 TCP 서버 소스 생성 (「최소 컨테이너 네트워크 진단」 부터 여러 곳)
mkdir -p /tmp/cmd-nsenter/minroot
chmod 755 /tmp/cmd-nsenter /tmp/cmd-nsenter/minroot
cat > /tmp/cmd-nsenter/mini_srv.c << 'EOF'
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdio.h>
#include <sys/socket.h>
#include <unistd.h>
int main(void) {
    int s = socket(AF_INET, SOCK_STREAM, 0), opt = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));
    struct sockaddr_in a = {0};
    a.sin_family = AF_INET; a.sin_port = htons(18080);
    inet_pton(AF_INET, "198.51.100.10", &a.sin_addr);
    if (bind(s, (struct sockaddr *)&a, sizeof(a)) < 0) { perror("bind"); return 1; }
    if (listen(s, 4) < 0) { perror("listen"); return 1; }
    for (;;) sleep(60);
}
EOF
gcc -O2 \
  -static \
  -o /tmp/cmd-nsenter/minroot/mini_srv \
  /tmp/cmd-nsenter/mini_srv.c
touch /tmp/cmd-nsenter/not_exec && chmod 644 /tmp/cmd-nsenter/not_exec

# 이름 있는 netns 생성 (「netns 경로 직접 진입」 부터 여러 곳)
sudo ip netns add cmd_nsenter_demo
sudo ip -n cmd_nsenter_demo link set lo up
sudo ip -n cmd_nsenter_demo link add dummy0 type dummy
sudo ip -n cmd_nsenter_demo addr add 198.51.100.10/24 dev dummy0
sudo ip -n cmd_nsenter_demo link set dummy0 up

# 대상 A(일반 격리 셸), 대상 B(distroless 모의), 대상 C(nobody User NS)
sudo unshare --uts \
  --ipc \
  --mount \
  --pid \
  --fork \
  --mount-proc \
  nsenter --net=/run/netns/cmd_nsenter_demo \
  sh -c 'hostname ns-demo; sleep 120' &
A_TOP=$!
B='hostname distroless-demo; exec chroot /tmp/cmd-nsenter/minroot /mini_srv'
sudo unshare --uts \
  --ipc \
  --mount \
  --pid \
  --fork \
  --mount-proc \
  nsenter --net=/run/netns/cmd_nsenter_demo \
  sh -c "$B" &
B_TOP=$!
sudo -u nobody unshare --user --map-root-user /bin/sleep 120 &
C_TOP=$!
sleep 0.6

# 자식 PID 체인을 따라 실제 대상 PID 를 찾는다
find_child() {
  local p=$1 target=$2 c nxt
  while true; do
    c=$(cat "/proc/$p/comm" 2>/dev/null || echo "")
    [ "$c" = "$target" ] && { echo "$p"; return; }
    nxt=$(sudo pgrep -P "$p" | head -n1 || true)
    [ -z "$nxt" ] && { echo ""; return; }
    p=$nxt
  done
}
TARGET_A=$(find_child "$A_TOP" sh)
TARGET_B=$(find_child "$B_TOP" mini_srv)
TARGET_C=$(find_child "$C_TOP" sleep)
echo "TARGET_A=$TARGET_A ($(cat /proc/$TARGET_A/comm))" \
  "TARGET_B=$TARGET_B ($(cat /proc/$TARGET_B/comm))" \
  "TARGET_C=$TARGET_C ($(cat /proc/$TARGET_C/comm))"
sudo grep -E '^(Name|Pid|PPid|NSpid|Uid|Gid):' \
  "/proc/$TARGET_A/status" "/proc/$TARGET_B/status" \
  "/proc/$TARGET_C/status"
```

```bash
# 결과 (한 회차의 대상 PID 와 NSpid·Uid 확인)
TARGET_A=15047 (sh) TARGET_B=15045 (mini_srv) TARGET_C=15048 (sleep)
/proc/15047/status:Name:	sh
/proc/15047/status:NSpid:	15047	1
/proc/15045/status:Name:	mini_srv
/proc/15045/status:NSpid:	15045	1
/proc/15048/status:Name:	sleep
/proc/15048/status:Uid:	65534	65534	65534	65534
```

대상 A 와 B 는 `NSpid` 가 호스트 번호와 자식 PID `1` 두 개로 보입니다. 대상 C 는 `nobody`(65534) 소유의 User 네임스페이스 안에 있습니다.

### lsns 전체 목록과 유형 필터

> `lsns` 로 시스템 전체 네임스페이스를 조회합니다. `-t` 로 특정 유형만 걸러 냅니다.[^lsns-opt]

```bash
# 전체 네임스페이스 목록 조회
sudo lsns
```

```bash
# 결과 (대상 A=14343, B=14340, C=14341 기준 실측 회차)
        NS TYPE   NPROCS   PID USER   COMMAND
4026531833 net         0       root   
4026531834 time       33     1 root   /usr/lib/systemd/systemd --system --deserialize=12
... (user·mnt·uts·ipc·pid·cgroup 도 PID 1 의 같은 COMMAND)
4026532293 net        30     1 root   /usr/lib/systemd/systemd --system --deserialize=12
4026532499 mnt         1   139 root   ├─/usr/lib/systemd/systemd-udevd
4026532500 uts         1   139 root   ├─/usr/lib/systemd/systemd-udevd
4026532502 uts         1   250 syslog ├─/usr/sbin/rsyslogd -n -iNONE
4026532509 uts         1   239 root   └─/usr/lib/systemd/systemd-logind
4026532738 net         3 14340 root   /mini_srv
4026532745 mnt         3 14336 root   unshare --uts --ipc --mount --pid --fork --mount-proc nsenter --net=/run/netns/cmd_nsenter_demo sh -c hostname ns-demo; sleep 120
4026532945 mnt         2 14338 root   unshare --uts --ipc --mount --pid --fork --mount-proc nsenter --net=/run/netns/cmd_nsenter_demo sh -c hostname distroless-demo; exec chroot /tmp/cmd-nsenter/minroot /mini_srv
4026532947 uts         2 14338 root   unshare --uts --ipc --mount --pid --fork --mount-proc nsenter --net=/run/netns/cmd_nsenter_demo sh -c hostname distroless-demo; exec chroot /tmp/cmd-nsenter/minroot /mini_srv
4026532948 ipc         2 14338 root   unshare --uts --ipc --mount --pid --fork --mount-proc nsenter --net=/run/netns/cmd_nsenter_demo sh -c hostname distroless-demo; exec chroot /tmp/cmd-nsenter/minroot /mini_srv
4026532949 pid         1 14340 root   └─/mini_srv
4026532950 user        1 14341 nobody /bin/sleep 120
4026532951 uts         3 14336 root   unshare --uts --ipc --mount --pid --fork --mount-proc nsenter --net=/run/netns/cmd_nsenter_demo sh -c hostname ns-demo; sleep 120
4026532952 ipc         3 14336 root   unshare --uts --ipc --mount --pid --fork --mount-proc nsenter --net=/run/netns/cmd_nsenter_demo sh -c hostname ns-demo; sleep 120
4026532953 pid         2 14343 root   └─sh -c hostname ns-demo; sleep 120
```

`-t` 는 한 번에 유형 하나만 받습니다. 여러 유형을 보려면 `-t` 를 반복해야 하며 `-t user,pid` 처럼 쉼표로 묶으면 실패합니다.

```bash
# 네임스페이스 유형별 조회 (net·pid·mnt·user)
#   lsns -t   지정한 유형(mnt, net, ipc, user, pid, uts, cgroup, time)만 표시한다
sudo lsns -t net
sudo lsns -t pid
sudo lsns -t mnt
sudo lsns -t user
```

```bash
# 결과 (유형별 4회 출력)
        NS TYPE NPROCS   PID USER    NETNSID NSFS                        COMMAND
4026531833 net       0       root                                        
4026532293 net      29     1 root unassigned                             /usr/li
4026532738 net       3 14340 root unassigned /run/netns/cmd_nsenter_demo /mini_s
        NS TYPE NPROCS   PID USER COMMAND
4026532291 pid      29     1 root /usr/lib/systemd/systemd --system --deserializ
4026532949 pid       1 14340 root /mini_srv
4026532953 pid       2 14343 root sh -c hostname ns-demo; sleep 120
        NS TYPE NPROCS   PID USER COMMAND
4026532288 mnt      26     1 root /usr/lib/systemd/systemd --system --deserializ
4026532499 mnt       1   139 root └─/usr/lib/systemd/systemd-udevd
4026532745 mnt       3 14336 root unshare --uts --ipc --mount --pid --fork --mou
4026532945 mnt       2 14338 root unshare --uts --ipc --mount --pid --fork --mou
        NS TYPE  NPROCS   PID USER   COMMAND
4026531837 user      31     1 root   /usr/lib/systemd/systemd --system --deseria
4026532950 user       1 14341 nobody /bin/sleep 120
```

`-t net` 은 `NETNSID` 와 `NSFS` 열을 자동으로 붙입니다. 이 열에서 `/run/netns/cmd_nsenter_demo` 마운트 경로가 바로 보입니다.[^lsns-desc]

### 프로세스별 NS와 열 선택

> `-p` 로 특정 프로세스의 8종 네임스페이스를 한 번에 뽑습니다. `-o` 로 필요한 열만 고릅니다.

```bash
# 대상 A 프로세스가 보유한 네임스페이스 8종 조회
#   lsns -p   지정한 PID 가 보유한 네임스페이스만 출력한다
sudo lsns -p "$TARGET_A"
```

```bash
# 결과 (TARGET_A=1100 회차)
        NS TYPE   NPROCS   PID USER COMMAND
4026531834 time       30     1 root /sbin/init
4026531837 user       29     1 root /sbin/init
4026532292 cgroup     30     1 root /sbin/init
4026532301 net         2  1100 root sh -c hostname ns-demo; sleep 120
4026532837 mnt         3  1098 root unshare --uts --ipc --mount --pid --fork --m
4026532840 uts         3  1098 root unshare --uts --ipc --mount --pid --fork --m
4026532841 ipc         3  1098 root unshare --uts --ipc --mount --pid --fork --m
4026532842 pid         2  1100 root └─sh -c hostname ns-demo; sleep 120
```

분리하지 않은 `time`·`user`·`cgroup` 은 PID 1(`/sbin/init`)과 같은 inode 를 공유합니다.

```bash
# 원하는 열만 골라 UTS 네임스페이스 출력 (-u 를 붙이면 긴 COMMAND 도 자르지 않는다)
#   lsns -o   출력할 열 이름을 쉼표로 나열한다 (+열 형식으로 기본 열에 추가 가능)
sudo lsns -o NS,TYPE,NPROCS,PID,USER,COMMAND -t uts
```

```bash
# 결과
        NS TYPE NPROCS   PID USER   COMMAND
4026532289 uts      24     1 root   /usr/lib/systemd/systemd --system --deserial
4026532500 uts       1   139 root   ├─/usr/lib/systemd/systemd-udevd
4026532502 uts       1   250 syslog ├─/usr/sbin/rsyslogd -n -iNONE
4026532509 uts       1   239 root   └─/usr/lib/systemd/systemd-logind
4026532947 uts       2 14338 root   unshare --uts --ipc --mount --pid --fork --m
4026532951 uts       3 14336 root   unshare --uts --ipc --mount --pid --fork --m
```

긴 `COMMAND` 를 끝까지 읽어야 할 때는 `-u`(`--notruncate`)를 함께 붙입니다.

### 트리 출력과 스크립트 형식

> `--tree` 로 소유자와 부모 계층을 확인합니다. 스크립트에는 `-n` 또는 `-J` 와 `-o` 를 함께 씁니다.

```bash
# 소유자(owner) 기준 트리 (--tree=parent 와 --tree=process 도 지원)
#   lsns --tree=REL   owner, parent, process 중 하나로 계층 트리를 그린다 (생략 시 owner)
sudo lsns \
  --tree=owner \
  -t user \
  -t pid \
  -t net \
  -o NS,TYPE,NPROCS,PID,USER,COMMAND
```

```bash
# 결과 (TARGET_A=1100, TARGET_C=1099 회차)
NS           TYPE  NPROCS   PID USER   COMMAND
4026531837   user      29     1 root   /sbin/init
├─4026531833 net        0       root   
├─4026532291 pid       28     1 root   /sbin/init
├─4026532301 net        2  1100 root   sh -c hostname ns-demo; sleep 120
├─4026532305 net       28     1 root   /sbin/init
├─4026532839 user       1  1099 nobody /bin/sleep 120
└─4026532842 pid        2  1100 root   sh -c hostname ns-demo; sleep 120
```

`lsns` 기본 출력 형식은 버전마다 바뀔 수 있습니다. 스크립트에서는 `-o` 로 열을 고정하고 `-n`·`-J`·`-r` 중 하나를 조합합니다.[^lsns-desc]

```bash
# 머리줄을 빼고 반복문 입력으로 쓰기 좋은 열만 출력
#   lsns -n   첫 줄 머리글을 생략한다 (--noheadings)
sudo lsns \
  -n \
  -o NS,TYPE,PID \
  -t uts
```

```bash
# 결과
4026532289 uts       1
4026532500 uts     139
4026532502 uts     250
4026532509 uts     239
4026532947 uts   14338
4026532951 uts   14336
```

```bash
# jq 등과 연동할 JSON 형식 출력
#   lsns -J   JSON 형식으로 출력한다 (--json)
sudo lsns \
  -J \
  -t net \
  -o NS,TYPE,NPROCS,NETNSID,NSFS
```

```bash
# 결과
{
   "namespaces": [
      ... (앞의 net 항목 2개 생략)
      },{
         "ns": 4026532738,
         "type": "net",
         "nprocs": 3,
         "netnsid": "unassigned",
         "nsfs": "/run/netns/cmd_nsenter_demo"
      }
   ]
}
```

### 비특권 lsns 와 root 비교

> 일반 사용자로 `lsns` 를 실행하면 권한이 없는 타 프로세스와 mount 네임스페이스가 조용히 빠집니다.[^lsns-desc]

```bash
# 비특권 계정(nobody)으로 실행
sudo -u nobody lsns
```

```bash
# 결과 (대상 A=14343, B=14340, C=14341 기준 회차)
        NS TYPE   NPROCS   PID USER   COMMAND
4026531834 time        2 14341 nobody /bin/sleep 120
4026531837 user        1 14372 nobody lsns
4026532288 mnt         2 14341 nobody /bin/sleep 120
4026532289 uts         2 14341 nobody /bin/sleep 120
4026532290 ipc         2 14341 nobody /bin/sleep 120
4026532291 pid         2 14341 nobody /bin/sleep 120
4026532292 cgroup      2 14341 nobody /bin/sleep 120
4026532293 net         2 14341 nobody /bin/sleep 120
4026532738 net         0       root   
4026532950 user        1 14341 nobody /bin/sleep 120
```

`sudo lsns` 와 달리 `nobody` 실행에서는 `systemd-udevd` 의 `mnt`·`uts` 가 빠졌습니다. `rsyslogd`·`systemd-logind`·대상 A·B 도 누락됐습니다.

초기 네임스페이스의 `NPROCS` 도 본인 프로세스 2개만 보입니다. `cmd_nsenter_demo`(`4026532738`) 역시 소속 프로세스 3개가 보이지 않아 `NPROCS=0` 으로 찍힙니다.

### 대상 PID 전체 진입

> `-t PID -a` 는 대상 프로세스의 8종 네임스페이스 전체에 한 번에 합류합니다.

```bash
# 대상 A 의 모든 네임스페이스에 들어가 호스트명·주소·프로세스 확인
#   nsenter -t   네임스페이스를 가져올 대상 프로세스 PID 지정
#   nsenter -a   대상 프로세스의 모든 네임스페이스 진입 (--all)
sudo nsenter \
  -t "$TARGET_A" \
  -a \
  sh -c 'hostname; ip -br addr; ps -ef'
```

```bash
# 결과 (TARGET_A=5031 회차)
ns-demo
lo               UNKNOWN        127.0.0.1/8 ::1/128 
dummy0           UNKNOWN        198.51.100.10/24 fe80::78ee:20ff:fe1d:946/64 
UID          PID    PPID  C STIME TTY          TIME CMD
root           1       0  0 10:11 pts/2    00:00:00 sh -c hostname ns-demo; sleep 120
root           3       1  0 10:11 pts/2    00:00:00 sleep 120
root           4       0  0 10:11 pts/5    00:00:00 sh -c hostname; ip -br addr; ps -ef
root           7       4  0 10:11 pts/5    00:00:00 ps -ef
```

호스트명 `ns-demo` 와 `dummy0` 주소 `198.51.100.10/24` 가 확인됩니다. 내부 PID 1(`sh`)과 PID 3(`sleep 120`)도 격리된 상태로 보입니다.

### 최소 컨테이너 네트워크 진단

> `ss` 나 `ip` 가 없는 distroless 컨테이너에서는 `-n` 만 지정해 호스트 도구로 네트워크 상태만 읽습니다.

대상 B(`mini_srv`)는 `/tmp/cmd-nsenter/minroot` 로 `chroot` 돼 있습니다. 내부에 `ss`·`ip`·`sh` 가 없어 `-r` 로 루트까지 바꾸면 실패합니다.

```bash
# -a -r 로 대상 B 루트에 들어가면 ss 가 없어 실패한다
#   nsenter -r   루트 디렉터리를 대상 프로세스의 루트(또는 지정 경로)로 변경
sudo nsenter \
  -t "$TARGET_B" \
  -a \
  -r \
  ss -tlnp 2>&1; echo "rc=$?"
# nsenter: failed to execute ss: No such file or directory / rc=127

# Network NS 만 진입(-n)해 호스트의 ss·ip 로 진단한다
#   nsenter -n   Network 네임스페이스에만 진입 (--net[=file])
sudo nsenter -t "$TARGET_B" -n ss -tlnp
sudo nsenter -t "$TARGET_B" -n ip -br addr
sudo nsenter -t "$TARGET_B" -n ip route
```

```bash
# 결과 (TARGET_B=14340 회차)
State     Recv-Q    Send-Q       Local Address:Port        Peer Address:Port    Process                                                                         
LISTEN    0         4            198.51.100.10:18080            0.0.0.0:*        users:(("mini_srv",pid=14340,fd=3))                                            
lo               UNKNOWN        127.0.0.1/8 ::1/128 
dummy0           UNKNOWN        198.51.100.10/24 fe80::ec15:ff:fe3c:f0d1/64 
198.51.100.0/24 dev dummy0 proto kernel scope link src 198.51.100.10 
```

Mount 네임스페이스를 바꾸지 않았으므로 호스트의 [ss 참조 시트](../net/ss.md) 도구와 `ip` 가 그대로 돕니다. `-p` 가 보여 주는 PID 도 호스트 기준 `14340` 으로 풀립니다.

### netns 경로 직접 진입

> `-t PID` 없이도 `/run/netns/<이름>` 같은 `nsfs` 바인드 마운트 경로를 `--net=` 에 넘겨 직접 진입합니다.

```bash
# PID 지정 없이 cmd_nsenter_demo 경로로 직접 진입
sudo nsenter --net=/run/netns/cmd_nsenter_demo ip -br addr
sudo nsenter --net=/run/netns/cmd_nsenter_demo ss -tlnp
```

```bash
# 결과 (대상 B mini_srv 가 실행 중인 시점)
lo               UNKNOWN        127.0.0.1/8 ::1/128 
dummy0           UNKNOWN        198.51.100.10/24 fe80::ec15:ff:fe3c:f0d1/64 
State     Recv-Q    Send-Q       Local Address:Port        Peer Address:Port    Process                                                                         
LISTEN    0         4            198.51.100.10:18080            0.0.0.0:*        users:(("mini_srv",pid=14340,fd=3))                                            
```

소속 프로세스가 0개인 영구 `netns` 에도 들어갈 수 있습니다. 재현은 「lsns 영구 NS 와 매뉴얼 차이」 의 블록에 있습니다.

### User NS 진입과 자격 증명

> `nsenter -U` 는 기본값으로 보조 그룹을 버리고 UID·GID 를 `0` 으로 바꿉니다. 상황에 따라 `--preserve-credentials` 와 `-S`·`-G` 를 구분합니다.[^nsenter-cred]

대상 C 의 `uid_map` 은 `0 65534 1` 한 줄뿐입니다. 호스트 `root`(0)는 매핑되지 않았습니다.

```bash
# root 진입: 기본은 0, --preserve-credentials 는 미매핑 65534 로 보인다
#   nsenter -U                       User 네임스페이스에 진입 (--user[=file])
#   nsenter --preserve-credentials   진입 시 UID·GID 와 보조 그룹을 건드리지 않는다
sudo nsenter -t "$TARGET_C" -U id    # uid=0(root) gid=0(root) groups=0(root)

sudo nsenter \
  -t "$TARGET_C" \
  -U \
  --preserve-credentials \
  id
# uid=65534(nobody) gid=65534(nogroup) groups=65534(nogroup)

# 명시적 UID·GID 지정 (follow 는 대상 프로세스 값 사용, 미매핑 999 는 실패)
#   nsenter -S   진입한 네임스페이스의 UID 지정 (기본 0, follow 가능)
#   nsenter -G   진입한 네임스페이스의 GID 지정 및 보조 그룹 제거 (기본 0, follow 가능)
sudo nsenter -t "$TARGET_C" \
  -U \
  -S 0 \
  -G 0 \
  id    # uid=0(root) gid=0(root) groups=0(root)

sudo nsenter \
  -t "$TARGET_C" \
  -U \
  -S 999 \
  -G 999 \
  id 2>&1; echo "rc=$?"
# nsenter: setgid() failed: Invalid argument / rc=1

# root 진입 시 capability 보존 여부 비교
#   nsenter --keep-caps   --user 사용 시 User NS 안에서 부여된 capability 를 유지한다
sudo nsenter -t "$TARGET_C" \
  -U \
  --keep-caps \
  sh -c 'grep CapEff /proc/self/status'
# CapEff:	000001ffffffffff

sudo nsenter -t "$TARGET_C" \
  -U \
  --preserve-credentials \
  sh -c 'grep CapEff /proc/self/status'
# CapEff:	0000000000000000

# 소유자 nobody 진입: 기본은 setgroups 실패, --preserve-credentials 는 내부 root 로 성공
sudo -u nobody nsenter -t "$TARGET_C" -U id 2>&1; echo "rc=$?"
# nsenter: setgroups failed: Operation not permitted / rc=1

sudo -u nobody nsenter \
  -t "$TARGET_C" \
  -U \
  --preserve-credentials \
  id
# uid=0(root) gid=0(root) groups=0(root)
```

`-S follow -G follow` 도 `root` 진입에서 `uid=0(root)` 으로 성공했습니다. `nobody` 실패 원인은 [setgroups deny 와 자격 증명](#setgroups-deny-와-자격-증명)에서 봅니다.

### PID NS fork 와 PPID 0

> `nsenter` 는 PID 네임스페이스를 바꿀 때만 기본으로 `fork()` 합니다. `-n`·`-u` 만 지정하거나 `--no-fork` 를 주면 바로 `exec` 합니다.[^nsenter-pid]

```bash
# -p -m 기본 동작(fork): 진입한 ps 자신의 PPID 가 0 으로 찍힌다
#   nsenter -p   PID 네임스페이스에 진입 (--pid[=file])
#   nsenter -m   Mount 네임스페이스에 진입 (--mount[=file])
sudo nsenter -t "$TARGET_A" \
  -p \
  -m \
  ps -ef
```

```bash
# 결과 (TARGET_A=5031 회차)
UID          PID    PPID  C STIME TTY          TIME CMD
root           1       0  0 10:11 pts/2    00:00:00 sh -c hostname ns-demo; sleep 120
root           3       1  0 10:11 pts/2    00:00:00 sleep 120
root           8       0  0 10:11 pts/5    00:00:00 ps -ef
```

PID 8(`ps -ef`)의 `PPID` 가 `0` 인 이유는 부모 `nsenter` 가 호스트 PID 네임스페이스에 있기 때문입니다. 대상 PID 네임스페이스 안에서 부모 번호를 표현할 수 없어 커널이 `0` 으로 돌려줍니다.

```bash
# 같은 caller 셸에서 -n, -u, -p -m, -p -m --no-fork 의 PID·PPID 비교
#   nsenter --no-fork   exec 전에 fork 하지 않는다 (-F)
sudo bash -c "
  echo \"caller=\$\$\"
  nsenter -t $TARGET_A -n sh -c 'echo net_only pid=\$\$ ppid=\$PPID'
  nsenter -t $TARGET_A -u sh -c 'echo uts_only pid=\$\$ ppid=\$PPID'
  nsenter -t $TARGET_A \
  -p \
  -m \
  sh -c 'echo pid_fork pid=\$\$ ppid=\$PPID'
  nsenter -t $TARGET_A \
  -p \
  -m \
  --no-fork \
    sh -c 'echo pid_nofork pid=\$\$ ppid=\$PPID'
  true
"
```

```bash
# 결과 (caller=1180)
caller=1180
net_only pid=1181 ppid=1180
uts_only pid=1182 ppid=1180
pid_fork pid=4 ppid=0
pid_nofork pid=1185 ppid=1180
```

`-n`·`-u`·`--no-fork` 는 모두 `ppid=1180` 으로 `caller` 의 직접 자식입니다. `-p -m` 만 `nsenter` 가 한 번 더 `fork()` 해 `pid=4 ppid=0` 으로 들어갔습니다.

```bash
# --no-fork 시 셸 자신($$)은 호스트 PID 이지만 외부 명령 자식은 대상 PID NS 로 들어간다
sudo nsenter \
  -t "$TARGET_A" \
  -p \
  -m \
  --no-fork \
  sh -c 'echo shell_pid=$$
    readlink /proc/self /proc/self/ns/pid /proc/self/ns/pid_for_children'
```

```bash
# 결과 (TARGET_A=15047 회차)
shell_pid=15240
14
pid:[4026532958]
pid:[4026532958]
```

`echo shell_pid=$$` 는 셸 내장이라 호스트 PID `15240` 을 찍었습니다. 뒤이은 `readlink` 는 외부 명령이라 `sh` 가 `fork()` 했고 대상 PID NS `4026532958` 의 PID `14` 로 실행됐습니다.

### 실습 정리

> 「주의사항과 동작 원리」 의 예가 `TARGET_A` 와 `/tmp/cmd-nsenter` 를 이어 쓰므로 그 재현 뒤에 실행합니다. 「lsns 영구 NS 와 매뉴얼 차이」 만 정리 뒤에 실행합니다.

```bash
# 실습 대상 프로세스 종료 (sudo 자식까지 포함)
for p in "$TARGET_A" "$A_TOP" "$TARGET_B" "$B_TOP" "$TARGET_C" "$C_TOP"; do
  sudo pkill -9 -P "$p" 2>/dev/null || true
  sudo kill -9 "$p" 2>/dev/null || true
done

# 임시 netns 와 작업 폴더 삭제 후 잔여 0건 확인
sudo ip netns del cmd_nsenter_demo
sudo rm -rf /tmp/cmd-nsenter
test ! -e /tmp/cmd-nsenter && echo "dir_removed=yes" || echo "dir_removed=NO"
sudo ip netns list | grep -q cmd_nsenter_demo || echo "netns_left=0"
```



## 주의사항과 동작 원리

> 자주 겪는 오류와 매뉴얼 사이의 미묘한 차이를 실측 출력으로 묶었습니다.

### -p 단독 진입과 procfs 불일치

> `nsenter -p` 만 쓰고 `-m` 을 빼면 `ps` 가 호스트 `/proc` 을 읽어 `fatal library error, lookup self` 로 죽습니다.

```bash
# -m 없이 -p 만 진입하면 셸 PID 와 /proc/self 번호가 어긋난다
sudo nsenter -t "$TARGET_A" -p \
  sh -c 'echo shell_pid=$$; readlink /proc/self; ps -ef | head -n 6'
```

```bash
# 결과 (TARGET_A=15047 회차)
shell_pid=17
15249
fatal library error, lookup self
```

`procfs` 는 마운트 시점의 PID 네임스페이스 기준으로 숫자 디렉터리를 만듭니다. `ps` 같은 `/proc` 조회 도구를 쓰려면 대상과 같은 Mount 네임스페이스(`-m`)를 함께 지정합니다.

### --all 과 같은 User NS 건너뜀

> `nsenter -t PID -a` 는 대상의 User 네임스페이스가 호출자와 같으면 진입을 건너뜁니다.[^nsenter-all]

```bash
# 호출자(root)와 대상 A 는 같은 초기 User NS(4026531837)를 공유한다
sudo readlink /proc/self/ns/user /proc/"$TARGET_A"/ns/user
# user:[4026531837]
# user:[4026531837]

sudo nsenter -t 1 -a id    # uid=0(root) gid=0(root) groups=0(root)
```

capability 를 버린 프로세스가 `setns(2)` 로 같은 User 네임스페이스에 재진입하는 상황을 막습니다. 이 동작은 권한 복구 경로를 차단하려는 보안 설계입니다.[^nsenter-all]

### setgroups deny 와 자격 증명

> 비특권 사용자가 만든 User 네임스페이스에 본인이 들어갈 때 `-U` 만 쓰면 `setgroups failed: Operation not permitted` 가 납니다.

`unshare --user --map-root-user` 는 `/proc/<PID>/setgroups` 에 `deny` 를 쓴 뒤 `gid_map` 을 채웁니다. 기본 `nsenter -U` 가 보조 그룹을 비우려 `setgroups()` 를 부르면 커널이 `EPERM` 으로 거부합니다.

`--preserve-credentials` 를 붙이면 `setgroups()` 와 UID·GID 변경을 건너뜁니다. 상세 규약은 [user namespace·UID 매핑·rootless](../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md)에서 다룹니다.

### --wd 와 --wdns 경로 기준

> `-w`(`--wd`)는 전환 전에 경로를 엽니다. `-W`(`--wdns`)는 전환과 `chroot` 뒤에 엽니다.[^nsenter-wd]

```bash
# 대상 A 의 Mount NS 에 들어갈 때 --wd 와 --wdns 비교
sudo nsenter -t "$TARGET_A" \
  -m \
  --wd=/tmp/cmd-nsenter \
  pwd    # /tmp/cmd-nsenter
sudo nsenter -t "$TARGET_A" \
  -m \
  --wdns=/tmp \
  pwd    # /tmp
```

호스트 디렉터리로 이어지는 터널이 필요하면 `-w`, 컨테이너 내부 경로가 필요하면 `-W` 를 씁니다. 두 옵션은 동시에 쓸 수 없습니다.[^nsenter-wd]

### lsns 영구 NS 와 매뉴얼 차이

> `lsns(8)` 본문에는 영구 네임스페이스를 못 본다고 적혀 있습니다. 하지만 `util-linux 2.41.3` 실측에서는 `-t net` 과 `-P` 모두 `NPROCS=0` 항목을 출력합니다.[^lsns-persistent]

```bash
# 「실습 정리」 뒤에 빈 cmd_nsenter_demo 를 새로 만들어 lsns -t net 과 -P 를 비교한다
#   lsns -P   프로세스가 없는 영구(persistent) 네임스페이스만 출력한다
sudo ip netns add cmd_nsenter_demo
sudo nsenter --net=/run/netns/cmd_nsenter_demo ip -br link
# lo               DOWN           00:00:00:00:00:00 <LOOPBACK>

sudo lsns -t net
sudo lsns -P
sudo ip netns del cmd_nsenter_demo
```

```bash
# 결과 (cmd_nsenter_demo 에 프로세스가 0개인 시점)
        NS TYPE NPROCS PID USER    NETNSID NSFS                        COMMAND
4026531833 net       0     root                                        
4026532298 net       0     root            /run/netns/cmd_nsenter_demo 
4026532305 net      22   1 root unassigned                             /sbin/ini
        NS TYPE NPROCS PID USER COMMAND
4026531833 net       0     root 
4026532298 net       0     root 
```

`-P` 기본 열에는 `NSFS` 가 빠지므로 경로는 `-o NS,TYPE,NPROCS,NSFS` 로 붙입니다. `-t net` 의 `NSFS` 열은 여러 줄이 될 수 있어 스크립트에서는 `-W`(`--nowrap`)를 씁니다.[^lsns-desc]

### unshare·nsenter·lsns 이름

> 같은 `util-linux 2.41.3` 인데도 Mount 네임스페이스 지정 이름이 명령마다 다릅니다.

```bash
# 명령      Mount NS 지정 방식   주의점
# unshare   -m, --mount          --mnt 옵션은 없음 (실측: unrecognized option '--mnt')
# nsenter   -m, --mount[=file]   --mnt 옵션은 없음
# lsns      -t mnt               -t mount 가 아니라 mnt 를 쓴다
```

세 명령을 섞어 쓸 때 `--mnt` 와 `-t mount` 를 혼동하기 쉽습니다.



## 관련 문서

> 이어서 볼 명령어 시트, 커널 정본, 컨테이너 조립 실습과 책 노트입니다.

- [리눅스 명령어 시트](../README.md) — 분류별 리눅스 명령어 시트 전체 목록
- [unshare 참조 시트](./unshare.md) — 새 네임스페이스를 만들고 격리 실행하는 짝 명령
- [ss 참조 시트](../net/ss.md) — `nsenter -t PID -n ss -tlnp` 진단 출력 해석
- [ps 참조 시트](../process/ps.md) — `lsns -p` 와 `nsenter -t` 에 넘길 대상 PID 탐색
- [namespace 8종·구조·시스템 콜](../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md) — `nsproxy`, `struct pid`, `setns(2)` 커널 내부와 멀티스레드 제약
- [user namespace·UID 매핑·rootless](../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md) — `uid_map`, `setgroups deny`, capability 스코핑 정본
- [veth·cgroup·OverlayFS 로 컨테이너 두 대 통합 조립](../../../../07_devops/docs/artifact/container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md) — `unshare` 와 `nsenter --net=` 결합 실전 조립
- [컨테이너의 새로움은 재료가 아니라 조합에 있다](../../../book/learning-modern-linux/06-02.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%EC%9D%98%20%EC%83%88%EB%A1%9C%EC%9B%80%EC%9D%80%20%EC%9E%AC%EB%A3%8C%EA%B0%80%20%EC%95%84%EB%8B%88%EB%9D%BC%20%EC%A1%B0%ED%95%A9%EC%97%90%20%EC%9E%88%EB%8B%A4.md) — 네임스페이스·cgroup·CoW 조합 원리



## 참고 자료

> 검증 환경과 공식 매뉴얼 근거입니다.

- 검증 환경: Ubuntu 26.04.1 LTS OrbStack VM(aarch64, 커널 `7.2.12-orbstack-00394-gbecdd6130068`) — 2026-12-21 실측
- 도구 패키지: `util-linux 2.41.3-3ubuntu2.2` (`nsenter`, `lsns`)
- [nsenter(1) — man7.org](https://man7.org/linux/man-pages/man1/nsenter.1.html)
- [lsns(8) — man7.org](https://man7.org/linux/man-pages/man8/lsns.8.html)
- [setns(2) — man7.org](https://man7.org/linux/man-pages/man2/setns.2.html)

[^macos]: macOS 26.6.2(Darwin 25.6.0 arm64) 에서 `which nsenter lsns` 실행 결과 두 바이너리 모두 설치되어 있지 않음을 확인했습니다.
[^nsenter-desc]: `man nsenter` (util-linux 2.41.3) — "If program is not given, then \"${SHELL}\" is run (default: /bin/sh)." <https://man7.org/linux/man-pages/man1/nsenter.1.html>
[^lsns-desc]: `man lsns` (util-linux 2.41.3) — "The namespace identifier is an inode number." / "The default output is subject to change. ... Always explicitly define expected output mode (--tree or --list) and columns by using the --output option" / "The NSFS column, printed when net is specified for the --type option, is special; it uses multi-line cells. Use the option --nowrap to switch to \",\"-separated single-line representation." / "Note that lsns reads information directly from the /proc filesystem and for non-root users it may return incomplete information." <https://man7.org/linux/man-pages/man8/lsns.8.html>
[^exit-codes]: `man lsns` (util-linux 2.41.3) EXIT STATUS — "0 Success. / 1 General error. / 2 An ioctl was unknown to the kernel." `nsenter(1)` 에는 EXIT STATUS 절이 없으며, 종료 코드는 Ubuntu 26.04 VM 실측값입니다. <https://man7.org/linux/man-pages/man8/lsns.8.html>
[^lsns-opt]: `man lsns` (util-linux 2.41.3) — "-t, --type type: Display the specified type of namespaces only. The supported types are mnt, net, ipc, user, pid, uts, cgroup and time. This option may be given more than once." <https://man7.org/linux/man-pages/man8/lsns.8.html>
[^nsenter-cred]: `man nsenter` (util-linux 2.41.3) — "--preserve-credentials: Don't modify UID and GID when enter user namespace. The default is to drops supplementary groups and sets GID and UID to 0." <https://man7.org/linux/man-pages/man1/nsenter.1.html>
[^nsenter-pid]: `man nsenter` (util-linux 2.41.3) — "nsenter will fork by default if changing the PID namespace, so that the new program and its children share the same PID namespace and are visible to each other. If --no-fork is used, the new program will be exec'ed without forking." <https://man7.org/linux/man-pages/man1/nsenter.1.html>
[^nsenter-all]: `man nsenter` (util-linux 2.41.3) — "The user namespace will be ignored if the same as the caller's current user namespace. It prevents a caller that has dropped capabilities from regaining those capabilities via a call to setns()." <https://man7.org/linux/man-pages/man1/nsenter.1.html>
[^nsenter-wd]: `man nsenter` (util-linux 2.41.3) — "-w, --wd[=directory]: ... The specified directory is open before it switches to the requested namespaces" / "-W, --wdns[=directory]: ... The directory is open after switch to the requested namespaces and after chroot(2) call. The options --wd and --wdns are mutually exclusive." <https://man7.org/linux/man-pages/man1/nsenter.1.html>
[^lsns-persistent]: `man lsns` (util-linux 2.41.3) DESCRIPTION — "lsns is not able to see persistent namespaces without processes where the namespace instance is held by a bind mount to /proc/pid/ns/type." / OPTIONS — "-P, --persistent: Display only the namespaces without processes (aka persistent namespaces), created by bind mounting /proc/pid/ns/type files to a filesystem path." <https://man7.org/linux/man-pages/man8/lsns.8.html>
