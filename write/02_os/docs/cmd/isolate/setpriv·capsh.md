---
title: setpriv·capsh 참조 시트
tags: [linux, cheatsheet, isolate, setpriv, capsh, capabilities, privilege, cli, reference]
status: draft
source:
  - setpriv from util-linux 2.41.3 (Ubuntu 26.04 util-linux 2.41.3-3ubuntu2.2, `man setpriv`·`setpriv --help`)
  - capsh (Ubuntu 26.04 libcap2-bin 1:2.75-10ubuntu2, `man capsh`·`capsh --help`)
  - https://man7.org/linux/man-pages/man1/setpriv.1.html
  - https://man7.org/linux/man-pages/man1/capsh.1.html
  - https://man7.org/linux/man-pages/man7/capabilities.7.html
  - https://man7.org/linux/man-pages/man2/PR_CAP_AMBIENT_RAISE.2const.html
related:
  - ../README.md
  - ./unshare.md
  - ../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md
  - ../../../book/learning-modern-linux/04-01.%EC%A0%84%EB%B6%80%20%EC%95%84%EB%8B%88%EB%A9%B4%20%EC%A0%84%EB%AC%B4%EC%97%90%EC%84%9C%20%EC%9E%98%EA%B2%8C%20%EC%AA%BC%EA%B0%9C%EB%8A%94%20%EC%AA%BD%EC%9C%BC%EB%A1%9C.md
  - ../../../../08_cloud/book/container-security/02-01.Linux%20%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C%C2%B7%EA%B6%8C%ED%95%9C%C2%B7capability%20%E2%80%94%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%B3%B4%EC%95%88%EC%9D%98%20%EB%B0%94%EB%8B%A5.md
  - ../../../../08_cloud/book/container-security/04-01.namespace%EC%99%80%20%EB%A3%A8%ED%8A%B8%20%EB%94%94%EB%A0%89%ED%86%A0%EB%A6%AC%20%E2%80%94%20%EA%B2%A9%EB%A6%AC%EB%A5%BC%20%EB%A7%8C%EB%93%9C%EB%8A%94%20%EB%91%90%20%EC%9E%A5%EC%B9%98.md
  - ../../../../08_cloud/book/container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md
updated: 2026-12-21
---

# setpriv·capsh 참조 시트

---

> 프로세스 권한을 낮추거나 capability 를 조작·해석할 때 쓰는 `setpriv` 와 `capsh` 의 핵심 옵션과 실측 출력을 모았습니다.

## 개요

> `setpriv` 는 PAM 없이 `execve(2)` 직전에 프로세스 권한을 설정하는 래퍼이고, `capsh` 는 capability 실험·비트마스크 해석·검증에 쓰는 셸 래퍼입니다.

두 도구 모두 Linux 전용 외부 바이너리입니다. Ubuntu 26.04.1 LTS OrbStack VM에서 실측했습니다. 커널은 `7.2.12-orbstack-00394-gbecdd6130068`(aarch64)입니다. `setpriv` 는 `util-linux 2.41.3-3ubuntu2.2` 소속이며 경로는 `/usr/bin/setpriv` 입니다. `capsh` 는 `libcap2-bin 1:2.75-10ubuntu2` 소속이며 경로는 `/usr/sbin/capsh` 입니다. macOS 26.6.2 에는 두 도구가 모두 없습니다.[^macos]

```bash
# 두 명령의 패키지·역할·표기 기준 비교
# 항목          setpriv                                     capsh
# 소속 패키지   util-linux 2.41.3                           libcap2-bin 1:2.75
# 기본 경로     /usr/bin/setpriv                            /usr/sbin/capsh
# 주 용도       서비스·스크립트 권한 강등 후 execve 실행    capability 실험·비트마스크 해석·단언
# 이름 표기     cap_ 접두사 생략 (net_bind_service)         cap_ 접두사 포함 (cap_net_bind_service)
# 상태 조회     -d (3집합) / -d -d (5집합 전체)             --print (securebits·모드) / --current (IAB)
# 옵션 평가     설정을 모아 execve 전 한 번에 적용          왼쪽에서 오른쪽으로 순서대로 즉시 실행
# 대상 미지정   종료 코드 1 오류                            -- 없이 호출하면 상태 변경 후 종료 코드 0
```

PAM 은 로그인 시 인증·세션 규칙을 적용하는 프레임워크입니다. `setpriv` 는 `su`·`runuser` 와 달리 PAM 이나 비밀번호 프롬프트를 거치지 않고 setuid 비트도 없습니다.[^setpriv-desc]

capability 5집합 이론은 [전부 아니면 전무에서 잘게 쪼개는 쪽으로](../../../book/learning-modern-linux/04-01.%EC%A0%84%EB%B6%80%20%EC%95%84%EB%8B%88%EB%A9%B4%20%EC%A0%84%EB%AC%B4%EC%97%90%EC%84%9C%20%EC%9E%98%EA%B2%8C%20%EC%AA%BC%EA%B0%9C%EB%8A%94%20%EC%AA%BD%EC%9C%BC%EB%A1%9C.md)에서 다룹니다. `ns_capable()` 과 `capable()` 의 커널 권한 스코핑은 [user namespace·UID 매핑·rootless](../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md)에 있습니다.



## 핵심 문법

> `setpriv` 는 옵션 뒤에 실행할 프로그램을 붙이고, `capsh` 는 왼쪽부터 순서대로 실행할 인자를 나열한 뒤 `--` 로 `/bin/bash` 에 인자를 넘깁니다.

```bash
# 호출 형태 (setpriv --help, capsh --help)
setpriv [options] <program> [<argument>...]
capsh [args ...]

# 현재 권한·capability 상태 조회 (현재 권한과 capability 조회)
setpriv --dump
capsh --print

# 비특권 계정 전환과 보조 그룹 제어 (비특권 전환과 보조 그룹 제어)
setpriv \
  --reuid=사용자 \
  --regid=그룹 \
  --clear-groups|--init-groups \
  -- 명령

# execve 이후 권한 상승 차단 (no_new_privs 로 승격 차단)
setpriv --no-new-privs -- 명령

# capability 전체 축소와 단일 권한 부여 (capability 축소와 ambient 부여)
setpriv \
  --inh-caps=-all \
  --ambient-caps=-all \
  --bounding-set=-all \
  -- 명령
setpriv \
  --reuid=nobody \
  --regid=nogroup \
  --clear-groups \
  --inh-caps=+cap \
  --ambient-caps=+cap \
  -- 명령

# /proc/PID/status 16진수 해석과 능력 조회 (capsh 비트마스크 해석과 상태 점검)
capsh --decode=16진수값
capsh --explain=cap_이름

# bounding set 제거 및 ambient 셸 실행 (capsh 로 권한 축소와 ambient 실행)
capsh --drop=cap_이름 -- -c '명령'
capsh \
  --keep=1 \
  --caps="cap_이름+eip cap_setpcap,cap_setuid,cap_setgid+ep" \
  --user=nobody \
  --addamb=cap_이름 \
  -- -c '명령'
```

### capability 집합 표기와 IAB 기호

> `capsh --caps` 와 `capsh --current` 출력은 `libcap` 의 텍스트 표기와 IAB 벡터 기호를 씁니다.

```bash
# --caps 와 Current: 출력의 집합 플래그 (cap_from_text 형식)
# e   Effective   현재 커널 권한 검사에 실제로 쓰이는 집합
# p   Permitted   스레드가 가질 수 있는 권한의 상한 집합
# i   Inheritable execve 를 넘어 파일 capability 와 결합하는 집합
# +   지정 집합에 추가 (예: cap_net_bind_service+eip)
# -   지정 집합에서 제거 (예: cap_sys_chroot-ep)
# =   지정 집합을 그대로 교체 (예: =ep 는 전체, = 는 빈 집합)

# Current IAB: 출력의 접두 기호 (cap_iab_from_text 형식)
# 이름    Inheritable 에 포함됨
# ^이름   Ambient 와 Inheritable 에 모두 포함됨
# !이름   Bounding set 에서 제거(drop)됨
```

`setpriv` 는 `cap_` 접두사를 뺀 소문자 이름(예: `net_bind_service`)이나 `cap_N` 번호 형식을 받습니다. `all` 을 쓰면 `+all`·`-all` 로 전체를 한 번에 지정합니다.[^setpriv-cap]



## 종료 코드

> `setpriv` 는 옵션 적용 실패 시 `127` 을 내고 실행 뒤에는 대상 명령의 코드를 전파하며, `capsh` 는 성공 `0` 과 오류 `1` 두 가지를 기본으로 씁니다.[^exit-codes]

```bash
# setpriv
#   0    대상 명령이 정상 종료했거나 --dump·--list-caps 조회 성공
#   N    대상 명령을 실행한 뒤에는 그 명령의 종료 코드 N 을 그대로 전파
#   1    옵션 문법 오류, 프로그램 미지정, --dump 와 다른 옵션 혼용
#   127  옵션 적용 실패(권한 부족 등)로 실행 중단, 또는 대상 파일 실행 실패
setpriv true; echo $?    # 0

setpriv sh -c 'exit 42'; echo $?    # 42

setpriv \
  --reuid=1000 \
  --regid=1000 \
  --clear-groups \
  true 2>&1; echo $?
# setpriv: setresuid failed: Operation not permitted / 127

setpriv --bogus 2>&1 | head -n 1; echo ${PIPESTATUS[0]}
# setpriv: unrecognized option '--bogus' / 1

setpriv 2>&1; echo $?    # setpriv: No program specified / 1

setpriv -d --no-new-privs 2>&1; echo $?
# setpriv: --dump is incompatible with all other options / 1

setpriv /nonexistent/cmd 2>&1; echo $?
# setpriv: failed to execute /nonexistent/cmd: No such file or directory / 127

# capsh
#   0  모든 인자를 정상 처리했거나 --has-*·--is-* 단언 통과
#   1  알 수 없는 옵션, 권한 부족, --has-*·--is-* 단언 실패
#   N  -- 로 bash 를 exec 했거나 -+ 로 자식을 띄웠을 때 자식 종료 코드 전파
capsh --print >/dev/null; echo $?    # 0

capsh --bogus >/dev/null; echo $?    # 1

capsh --drop=cap_sys_chroot 2>&1; echo $?
# unable to raise CAP_SETPCAP for BSET changes: Operation not permitted / 1

capsh --has-p=cap_net_bind_service 2>&1; echo $?
# cap[cap_net_bind_service] not permitted / 1

capsh --is-uid=0 2>&1; echo $?    # uid: got=501, want=0 / 1

capsh -- -c 'exit 42'; echo $?    # 42

capsh -+ -c 'exit 42'; echo $?    # 42
```

`capsh --bogus` 는 오류와 usage 48줄을 `stdout` 으로 내고 `1` 로 끝납니다. `capsh -+` 는 자식이 시그널로 종료돼도 `1` 을 돌려줍니다(주석의 `/` 는 줄바꿈 표시).[^exit-codes]



## 유스케이스

> `/tmp/cmd-setpriv` 에 테스트 스크립트 하나를 준비하고, 상태 조회부터 비특권 전환·권한 축소·비트마스크 해석·ambient 실행까지 순서대로 실측합니다.

### 실습 준비

> 아래 블록을 Ubuntu 26.04 VM 셸에 한 번 붙여 넣으면 뒤 예제가 쓰는 디렉터리와 80번 포트 바인딩 스크립트가 만들어집니다.

```bash
# 작업 디렉터리와 80번 포트 바인딩 스크립트 생성 (「capability 축소와 ambient 부여」부터 여러 곳)
mkdir -p /tmp/cmd-setpriv && cd /tmp/cmd-setpriv
cat > bind80.py << 'EOF'
import socket
s = socket.socket()
s.bind(("127.0.0.1", 80))
print("BIND_OK")
s.close()
EOF

# 실습에 쓸 바이너리의 setuid 비트와 파일 capability 확인
ls -lL /usr/bin/sudo /usr/bin/ping /usr/bin/setpriv /usr/sbin/capsh
getcap /usr/bin/ping /usr/bin/sudo
```

```bash
# 결과
-rwxr-xr-x+ 1 root root  212672 Oct 31  2025 /usr/bin/ping
-rwxr-xr-x  1 root root   68024 Aug 19 23:23 /usr/bin/setpriv
-rwsr-xr-x  1 root root 1053944 Aug 27 17:15 /usr/bin/sudo
-rwxr-xr-x  1 root root   70512 Apr 10  2026 /usr/sbin/capsh
/usr/bin/ping cap_net_raw=ep
```

이 VM 의 `/usr/bin/sudo` 는 setuid root(`-rwsr-xr-x`)입니다. `/usr/bin/ping` 은 파일 capability `cap_net_raw=ep` 를 가집니다.

### 현재 권한과 capability 조회

> `setpriv -d` 는 UID·보조 그룹·`no_new_privs` 와 capability 3집합을 보여 주고, `-d` 를 두 번 주면 Effective 와 Permitted 까지 모두 출력합니다.[^setpriv-dump]

```bash
# root 권한의 기본 상태 조회 (3집합: Inheritable, Ambient, Bounding)
#   setpriv -d, --dump   현재 프로세스 권한 상태를 출력하고 exec 하지 않는다
sudo setpriv --dump
```

```bash
# 결과
uid: 0
euid: 0
gid: 0
egid: 0
Supplementary groups: 0
no_new_privs: 0
Inheritable capabilities: [none]
Ambient capabilities: [none]
Capability bounding set: chown,dac_override,dac_read_search,fowner,fsetid,kill,setgid,setuid,setpcap,linux_immutable,net_bind_service,net_broadcast,net_admin,net_raw,ipc_lock,ipc_owner,sys_module,sys_rawio,sys_chroot,sys_ptrace,sys_pacct,sys_admin,sys_boot,sys_nice,sys_resource,sys_time,sys_tty_config,mknod,lease,audit_write,audit_control,setfcap,mac_override,mac_admin,syslog,wake_alarm,block_suspend,audit_read,perfmon,bpf,checkpoint_restore
Securebits: [none]
Parent death signal: [none]
```

```bash
# -d -d 로 Effective·Permitted 집합까지 함께 확인한다
sudo setpriv -d -d | grep -E '^(uid|Effective|Permitted|Inheritable|Ambient)'
```

```bash
# 결과
uid: 0
Effective capabilities: chown,dac_override,dac_read_search,fowner,fsetid,kill,setgid,setuid,setpcap,linux_immutable,net_bind_service,net_broadcast,net_admin,net_raw,ipc_lock,ipc_owner,sys_module,sys_rawio,sys_chroot,sys_ptrace,sys_pacct,sys_admin,sys_boot,sys_nice,sys_resource,sys_time,sys_tty_config,mknod,lease,audit_write,audit_control,setfcap,mac_override,mac_admin,syslog,wake_alarm,block_suspend,audit_read,perfmon,bpf,checkpoint_restore
Permitted capabilities: chown,dac_override,dac_read_search,fowner,fsetid,kill,setgid,setuid,setpcap,linux_immutable,net_bind_service,net_broadcast,net_admin,net_raw,ipc_lock,ipc_owner,sys_module,sys_rawio,sys_chroot,sys_ptrace,sys_pacct,sys_admin,sys_boot,sys_nice,sys_resource,sys_time,sys_tty_config,mknod,lease,audit_write,audit_control,setfcap,mac_override,mac_admin,syslog,wake_alarm,block_suspend,audit_read,perfmon,bpf,checkpoint_restore
Inheritable capabilities: [none]
Ambient capabilities: [none]
```

```bash
# 커널이 아는 전체 capability 개수를 확인한다 (이 커널은 41개)
#   setpriv --list-caps   커널이 지원하는 capability 이름을 한 줄에 하나씩 출력한다
setpriv --list-caps | wc -l    # 41

# capsh 로 Securebits 잠금 상태와 libcap 추정 모드까지 조회한다
#   capsh --print   현재 capability·Bounding·Ambient·IAB·Securebits·모드를 출력한다
sudo capsh --print
```

```bash
# 결과 (sudo capsh --print)
Current: =ep
Bounding set =cap_chown,cap_dac_override,cap_dac_read_search,cap_fowner,cap_fsetid,cap_kill,cap_setgid,cap_setuid,cap_setpcap,cap_linux_immutable,cap_net_bind_service,cap_net_broadcast,cap_net_admin,cap_net_raw,cap_ipc_lock,cap_ipc_owner,cap_sys_module,cap_sys_rawio,cap_sys_chroot,cap_sys_ptrace,cap_sys_pacct,cap_sys_admin,cap_sys_boot,cap_sys_nice,cap_sys_resource,cap_sys_time,cap_sys_tty_config,cap_mknod,cap_lease,cap_audit_write,cap_audit_control,cap_setfcap,cap_mac_override,cap_mac_admin,cap_syslog,cap_wake_alarm,cap_block_suspend,cap_audit_read,cap_perfmon,cap_bpf,cap_checkpoint_restore
Ambient set =
Current IAB: 
Securebits: 00/0x0/1'b0 (no-new-privs=0)
 secure-noroot: no (unlocked)
 secure-no-suid-fixup: no (unlocked)
 secure-keep-caps: no (unlocked)
 secure-no-ambient-raise: no (unlocked)
uid=0(root) euid=0(root)
gid=0(root)
groups=0(root)
Guessed mode: HYBRID (4)
```

기본 `-d` 만으로는 `Effective` 와 `Permitted` 가 빠집니다. 실제 효력을 볼 때는 `setpriv -d -d` 나 `capsh --print` 를 씁니다.

### 비특권 전환과 보조 그룹 제어

> `setpriv` 로 UID·GID 를 낮출 때는 보조 그룹 처리 방식을 반드시 골라야 하며, `--clear-groups` 와 `--init-groups` 의 결과가 다릅니다.

```bash
# 보조 그룹이 있는 시스템 계정(syslog)으로 두 옵션을 비교한다
#   setpriv --reuid=값       실제(real)와 유효(effective) UID 를 함께 바꾼다
#   setpriv --regid=값       실제(real)와 유효(effective) GID 를 함께 바꾼다
#   setpriv --clear-groups   기존 보조 그룹 목록을 모두 지운다
#   setpriv --init-groups    initgroups(3) 로 /etc/group 기준 보조 그룹을 채운다
sudo setpriv \
  --reuid=syslog \
  --regid=syslog \
  --clear-groups \
  -- id
# uid=100(syslog) gid=101(syslog) groups=101(syslog)

sudo setpriv \
  --reuid=syslog \
  --regid=syslog \
  --init-groups \
  -- id
# uid=100(syslog) gid=101(syslog) groups=101(syslog),4(adm)

# 환경 변수까지 대상 계정 기준으로 초기화한다
#   setpriv --reset-env   TERM 외 환경 변수를 비우고 HOME·SHELL·USER·LOGNAME·PATH 를 채운다
sudo setpriv \
  --reuid=nobody \
  --regid=nogroup \
  --clear-groups \
  --reset-env \
  -- env | sort
```

```bash
# 결과 (--reset-env)
HOME=/nonexistent
LOGNAME=nobody
PATH=/usr/local/bin:/usr/bin
SHELL=/usr/sbin/nologin
TERM=dumb
USER=nobody
```

`--init-groups` 를 준 `syslog` 는 `/etc/group` 에 등록된 `4(adm)` 보조 그룹을 얻습니다. `--reset-env` 를 빼면 호출자 `root` 의 `HOME`·`PATH` 가 자식 프로세스로 남습니다.[^setpriv-env]

### no_new_privs 로 승격 차단

> `--no-new-privs` 비트를 켜면 `execve(2)` 시 setuid·setgid 비트와 파일 capability 로 인한 권한 상승이 차단됩니다.[^setpriv-nnp]

```bash
# 플래그가 켜지는지 /proc/self/status 로 확인한다
#   setpriv --no-new-privs   no_new_privs 비트를 켠다 (축약형 --nnp)
setpriv --no-new-privs -- grep NoNewPrivs /proc/self/status    # NoNewPrivs:	1

# setuid root 인 sudo 실행이 거부되는지 확인한다
setpriv --no-new-privs -- sudo -n id 2>&1; echo "rc=$?"
```

```bash
# 결과
sudo: The "no new privileges" flag is set, which prevents sudo from running as root.
sudo: If sudo is running in a container, you may need to adjust the container configuration to disable the flag.
rc=1
```

```bash
# 자식 셸로 상속되고 해제되지 않는지 확인한다
setpriv --no-new-privs \
  -- bash -c 'grep NoNewPrivs /proc/self/status
    setpriv --dump | grep no_new_privs'
# NoNewPrivs:	1
# no_new_privs: 1
```

실행 래퍼 앞에 `--no-new-privs` 를 두면 내부 setuid 바이너리의 권한 상승을 막습니다.

### capability 축소와 ambient 부여

> `setpriv` 로 불필요한 capability 를 깎아 `chroot` 같은 특권 호출을 막거나, 비특권 계정에 `net_bind_service` 하나만 ambient 로 내려 줄 수 있습니다.

```bash
# 모든 capability 를 비우고 실행해 5집합이 [none] 인지 확인한다
#   setpriv --inh-caps=목록       Inheritable 집합에 +cap/-cap 변경을 적용한다
#   setpriv --ambient-caps=목록   Ambient 집합에 +cap/-cap 변경을 적용한다
#   setpriv --bounding-set=목록   Bounding 집합에서 -cap 으로 권한 상한을 제거한다
sudo setpriv \
  --inh-caps=-all \
  --ambient-caps=-all \
  --bounding-set=-all \
  -- setpriv -d -d |
  grep -E '^(Effective|Permitted|Inheritable|Ambient|Capability bounding)'
```

```bash
# 결과
Effective capabilities: [none]
Permitted capabilities: [none]
Inheritable capabilities: [none]
Ambient capabilities: [none]
Capability bounding set: [none]
```

```bash
# chroot 기준선과 sys_chroot 만 제거한 결과를 비교한다
sudo chroot / /usr/bin/true; echo "rc=$?"    # rc=0

sudo setpriv \
  --bounding-set=-sys_chroot \
  --inh-caps=-sys_chroot \
  -- chroot / /usr/bin/true 2>&1; echo "rc=$?"
# chroot: cannot chroot to '/': Operation not permitted (os error 1) / rc=125

# nobody 계정으로 80번 포트 바인딩: inh 단독 실패 vs inh+ambient 성공
sudo setpriv \
  --reuid=nobody \
  --regid=nogroup \
  --clear-groups \
  --inh-caps=+net_bind_service \
  -- python3 /tmp/cmd-setpriv/bind80.py 2>&1; echo "rc=$?"
# PermissionError: [Errno 13] Permission denied / rc=1

sudo setpriv \
  --reuid=nobody \
  --regid=nogroup \
  --clear-groups \
  --inh-caps=+net_bind_service \
  --ambient-caps=+net_bind_service \
  -- python3 /tmp/cmd-setpriv/bind80.py 2>&1; echo "rc=$?"
# BIND_OK / rc=0

# 같은 조합으로 띄운 프로세스의 /proc/self/status 비트마스크 확인
sudo setpriv \
  --reuid=nobody \
  --regid=nogroup \
  --clear-groups \
  --inh-caps=+net_bind_service \
  --ambient-caps=+net_bind_service \
  -- grep -E '^(Uid|Gid|Groups|Cap)' /proc/self/status
```

```bash
# 결과
Uid:	65534	65534	65534	65534
Gid:	65534	65534	65534	65534
Groups:	 
CapInh:	0000000000000400
CapPrm:	0000000000000400
CapEff:	0000000000000400
CapBnd:	000001ffffffffff
CapAmb:	0000000000000400
```

`--inh-caps=+net_bind_service` 단독 지정은 `python3` 에 파일 capability 가 없어 실패합니다. `--ambient-caps=+net_bind_service` 를 함께 줘야 네 집합이 `0x400` 으로 유지되어 80번 포트를 엽니다.

### capsh 비트마스크 해석과 상태 점검

> `capsh --decode` 는 `/proc/<PID>/status` 의 `CapEff`·`CapBnd` 16진수를 사람 이름으로 즉시 풀고, `--has-*` 옵션은 스크립트 단언에 씁니다.[^capsh-decode]

```bash
# 전체 41비트, Docker 기본 14개 비트, 단일 비트(10번)를 해석한다
#   capsh --decode=16진수   /proc/<PID>/status 의 16진수 비트마스크를 이름으로 푼다
capsh --decode=000001ffffffffff
capsh --decode=00000000a80425fb
capsh --decode=0000000000000400
```

```bash
# 결과
0x000001ffffffffff=cap_chown,cap_dac_override,cap_dac_read_search,cap_fowner,cap_fsetid,cap_kill,cap_setgid,cap_setuid,cap_setpcap,cap_linux_immutable,cap_net_bind_service,cap_net_broadcast,cap_net_admin,cap_net_raw,cap_ipc_lock,cap_ipc_owner,cap_sys_module,cap_sys_rawio,cap_sys_chroot,cap_sys_ptrace,cap_sys_pacct,cap_sys_admin,cap_sys_boot,cap_sys_nice,cap_sys_resource,cap_sys_time,cap_sys_tty_config,cap_mknod,cap_lease,cap_audit_write,cap_audit_control,cap_setfcap,cap_mac_override,cap_mac_admin,cap_syslog,cap_wake_alarm,cap_block_suspend,cap_audit_read,cap_perfmon,cap_bpf,cap_checkpoint_restore
0x00000000a80425fb=cap_chown,cap_dac_override,cap_fowner,cap_fsetid,cap_kill,cap_setgid,cap_setuid,cap_setpcap,cap_net_bind_service,cap_net_raw,cap_sys_chroot,cap_mknod,cap_audit_write,cap_setfcap
0x0000000000000400=cap_net_bind_service
```

```bash
# 개별 capability 설명과 지원 모드 목록을 확인한다
#   capsh --explain=이름   해당 capability 가 허용하는 작업과 비트 위치를 출력한다
#   capsh --modes          --mode= 에 넘길 수 있는 libcap 보안 모드 목록을 출력한다
capsh --modes    # Supported modes: NOPRIV PURE1E_INIT PURE1E HYBRID
capsh --explain=cap_net_bind_service
```

```bash
# 결과 (--explain)
cap_net_bind_service (10) [/proc/self/status:CapXXX: 0x0000000000000400]

    Allows a process to bind to privileged ports:
      - TCP/UDP sockets below 1024
      - ATM VCIs below 32
```

```bash
# 스크립트용 상태 단언 (--has-b, --has-ambient, --has-no-new-privs)
#   capsh --has-b=이름         Bounding set 에 해당 capability 가 없으면 종료 코드 1
#   capsh --has-ambient        커널이 ambient capability 를 지원하지 않으면 종료 코드 1
#   capsh --has-no-new-privs   no_new_privs 가 꺼져 있으면 종료 코드 1
capsh --has-b=cap_sys_chroot && echo "HAS_CHROOT"    # HAS_CHROOT
capsh --has-ambient && echo "HAS_AMBIENT"    # HAS_AMBIENT
capsh --no-new-privs --has-no-new-privs && echo "NNP_ON"    # NNP_ON
```

### capsh 로 권한 축소와 ambient 실행

> `capsh --drop` 으로 Bounding set 에서 권한을 빼고, `--caps`·`--keep=1`·`--user`·`--addamb` 를 순서대로 조합해 비특권 셸에 단일 권한만 넘깁니다.

```bash
# Bounding set 에서 cap_sys_chroot 를 빼고 bash 를 실행한다
#   capsh --drop=목록   Bounding set 에서 쉼표로 나열한 capability 를 제거한다
#   capsh --current     Current 와 Current IAB 두 줄만 간결하게 출력한다
#   capsh -- 인자       남은 인자를 /bin/bash 에 넘겨 exec 한다
sudo capsh --drop=cap_sys_chroot -- \
  -c 'capsh --current; chroot / /usr/bin/true; echo rc=$?'
```

```bash
# 결과
Current: =ep cap_sys_chroot-ep
Current IAB: !cap_sys_chroot
chroot: cannot chroot to '/': Operation not permitted (os error 1)
rc=125
```

```bash
# nobody 로 전환하면서 cap_net_bind_service 만 ambient 로 유지해 80번 포트를 연다
#   capsh --keep=1        UID 변경 뒤에도 Permitted 집합을 남기는 keep-caps 를 켠다
#   capsh --caps=텍스트   cap_from_text 형식으로 현재 프로세스 capability 를 설정한다
#   capsh --user=계정     계정의 UID·GID·보조 그룹으로 전환한다
#   capsh --addamb=목록   지정 capability 를 Ambient 집합에 추가한다
sudo capsh \
  --keep=1 \
  --caps="cap_net_bind_service+eip cap_setpcap,cap_setuid,cap_setgid+ep" \
  --user=nobody \
  --addamb=cap_net_bind_service \
  -- -c 'id; capsh --current; python3 /tmp/cmd-setpriv/bind80.py'
```

```bash
# 결과
uid=65534(nobody) gid=65534(nogroup) groups=65534(nogroup)
Current: cap_net_bind_service=eip
Current IAB: ^cap_net_bind_service
BIND_OK
```

`--` 가 `/bin/bash` 를 `execve(2)` 하면서 Bounding set 변경이 자식 명령에 반영됩니다.

### 상황별 명령 선택 기준

> 운영 스크립트에 넣을 권한 강등은 `setpriv`, 비트마스크 해석과 실험·단언은 `capsh` 를 고릅니다.

```bash
# 하려는 일                                  권장 명령                                    핵심 포인트
# 컨테이너·서비스 실행 전 비특권 강등        setpriv --reuid --regid --clear-groups       --reset-env 와 --no-new-privs 병용
# 비특권 프로세스에 단일 특권만 부여         setpriv --inh-caps=+X --ambient-caps=+X      두 옵션을 반드시 짝으로 지정
# /proc/PID/status 의 CapEff 16진수 해석     capsh --decode=<hex>                         이름 목록으로 즉시 변환
# 프로세스 5집합 전체와 Securebits 확인      setpriv -d -d 또는 capsh --print             setpriv -d 단독은 Effective 생략
# CI·진단 스크립트에서 권한 유무 단언        capsh --has-b / --has-p / --has-no-new-privs 조건 실패 시 종료 코드 1 반환
```

### 실습 정리

> 「주의사항과 동작 원리」 재현을 모두 끝낸 뒤 실행합니다. 「capsh --user 와 옵션 순서」 가 `bind80.py` 를 이어 씁니다.

```bash
# 임시 작업 디렉터리와 Python 스크립트를 삭제한다
cd / && rm -rf /tmp/cmd-setpriv
```



## 주의사항과 동작 원리

> 두 명령은 오류를 숨기거나 `execve(2)` 시점 차이로 예상과 다른 상태를 남길 수 있어, 아래 여섯 가지 함정을 먼저 확인합니다.

### 보조 그룹 미지정 오류와 잔존 함정

> `setpriv` 는 `--regid` 만 주면 안전장치로 실패하고, `--keep-groups` 를 쓰면 호출자의 특권 보조 그룹이 비특권 계정으로 그대로 넘어갑니다.[^setpriv-group]

```bash
# 그룹 옵션을 빼고 --reuid·--regid 만 주면 실행하지 않고 실패한다
sudo setpriv --reuid=nobody --regid=nogroup -- id 2>&1; echo "rc=$?"
# setpriv: --[re]gid requires --keep-groups, --clear-groups, --init-groups, or --groups / rc=1

# 호출자가 0(root)·4(adm)·27(sudo) 보조 그룹을 들고 있을 때 --keep-groups 사용
#   setpriv --groups=목록   쉼표로 나열한 GID·그룹 이름으로 보조 그룹을 지정한다
sudo setpriv --groups=0,4,27 -- setpriv \
  --reuid=nobody \
  --regid=nogroup \
  --keep-groups \
  -- id
# uid=65534(nobody) gid=65534(nogroup) groups=65534(nogroup),0(root),4(adm),27(sudo)
```

권한을 낮출 때 호출자 보조 그룹을 남길 이유가 없으면 `--clear-groups` 나 `--init-groups` 를 명시합니다. `--keep-groups` 는 상위 래퍼가 이미 넘긴 `root`·`sudo`·`docker` 그룹을 그대로 물려줍니다.

### ambient 단독 지정의 조용한 실패

> `--inh-caps` 없이 `setpriv --ambient-caps=+cap` 만 주면 커널은 `EPERM` 으로 거부하지만, `util-linux 2.41.3` 의 `setpriv` 는 오류 없이 종료 코드 `0` 으로 끝납니다.[^ambient-eperm]

```bash
# --inh-caps 없이 --ambient-caps=+net_bind_service 만 준 경우
sudo setpriv \
  --reuid=nobody \
  --regid=nogroup \
  --clear-groups \
  --ambient-caps=+net_bind_service \
  -- setpriv -d -d | grep -E '^(Inheritable|Ambient)'
# Inheritable capabilities: [none]
# Ambient capabilities: [none]

# 같은 조건에서 strace 로 prctl 반환값 확인
sudo strace -e prctl setpriv \
  --reuid=nobody \
  --regid=nogroup \
  --clear-groups \
  --ambient-caps=+net_bind_service \
  -- true 2>&1 | grep AMBIENT
# prctl(PR_CAP_AMBIENT, PR_CAP_AMBIENT_IS_SET, CAP_CHOWN, 0, 0) = 0
# prctl(PR_CAP_AMBIENT, PR_CAP_AMBIENT_RAISE, CAP_NET_BIND_SERVICE, 0, 0) = -1 EPERM (Operation not permitted)

# 반대로 capsh --addamb 는 Inheritable 이 없으면 즉시 종료 코드 1 로 실패한다
sudo capsh --addamb=cap_net_bind_service -- -c 'id' 2>&1; echo "rc=$?"
# failed to raise ambient [cap_net_bind_service=10] / rc=1
```

커널 `PR_CAP_AMBIENT_RAISE` 는 잘못된 번호에 `EINVAL`, Permitted·Inheritable 에 없는 권한에 `EPERM` 을 냅니다.[^ambient-eperm] `setpriv` 의 종료 코드 `0` 을 믿지 말고 자식 안에서 `CapAmb` 값을 확인합니다.

### bounding set 제거 후 복구 불가

> Bounding set 에서 한 번 뺀 capability 는 되돌릴 수 없는데, `setpriv --bounding-set=+cap` 은 오류 없이 무시되고 `--inh-caps=+cap` 으로 올리려 할 때 비로소 `EPERM` 이 납니다.[^setpriv-cap]

```bash
# 제거한 sys_chroot 를 --bounding-set=+sys_chroot 로 다시 넣으려는 시도
sudo setpriv --bounding-set=-sys_chroot -- setpriv \
  --bounding-set=+sys_chroot \
  -- chroot / /usr/bin/true 2>&1; echo "rc=$?"
# chroot: cannot chroot to '/': Operation not permitted (os error 1) / rc=125

# 같은 조건에서 --inh-caps=+sys_chroot 로 추가하면 즉시 127 EPERM 으로 거부된다
sudo setpriv --bounding-set=-sys_chroot -- setpriv \
  --inh-caps=+sys_chroot \
  -- true 2>&1; echo "rc=$?"
# setpriv: apply capabilities: Operation not permitted / rc=127
```

`man setpriv` 는 Bounding set 을 뺄 때 Inheritable 도 함께 빼라고 경고합니다.[^setpriv-cap] 이 VM 에서 `--bounding-set=+sys_chroot` 는 `PR_CAPBSET_DROP` 없이 종료 코드 `0` 으로 끝났습니다.

### capsh 실행 전과 후의 차이

> `capsh --drop` 은 `--` 없이 부르면 조용히 종료하고, `execve(2)` 전에는 `Current` 에 권한이 남으며, `--caps` 만으로 `root` 권한을 빼면 `execve(2)` 뒤 되살아납니다.

```bash
# -- 없이 부르면 상태만 바꾸고 바로 종료 코드 0 으로 끝난다
sudo capsh --drop=cap_sys_chroot; echo "rc=$?"    # rc=0

# --drop 직후 execve(2) 전에는 Current 에 cap_sys_chroot 가 남아 --chroot=/ 가 성공한다
#   capsh --chroot=경로   capsh 프로세스 안에서 직접 chroot(2) 를 호출한다
sudo capsh --drop=cap_sys_chroot --chroot=/ \
  -- -c 'echo INSIDE_CHROOT_OK'; echo "rc=$?"
# INSIDE_CHROOT_OK / rc=0

# --drop 없이 --caps 로만 root 의 cap_sys_chroot 를 빼면 bash exec 뒤 다시 살아난다
sudo capsh --caps="all=eip cap_sys_chroot-eip" -- \
  -c 'capsh --current; chroot / /usr/bin/true'; echo "rc=$?"
```

```bash
# 결과
Current: =eip cap_sys_chroot-i
Current IAB: cap_chown,cap_dac_override,cap_dac_read_search,cap_fowner,cap_fsetid,cap_kill,cap_setgid,cap_setuid,cap_setpcap,cap_linux_immutable,cap_net_bind_service,cap_net_broadcast,cap_net_admin,cap_net_raw,cap_ipc_lock,cap_ipc_owner,cap_sys_module,cap_sys_rawio,cap_sys_ptrace,cap_sys_pacct,cap_sys_admin,cap_sys_boot,cap_sys_nice,cap_sys_resource,cap_sys_time,cap_sys_tty_config,cap_mknod,cap_lease,cap_audit_write,cap_audit_control,cap_setfcap,cap_mac_override,cap_mac_admin,cap_syslog,cap_wake_alarm,cap_block_suspend,cap_audit_read,cap_perfmon,cap_bpf,cap_checkpoint_restore
rc=0
```

UID 0 프로세스는 `execve(2)` 할 때 Bounding set 전체를 Effective·Permitted 로 다시 채웁니다. 따라서 `root` 로 실행할 명령의 권한을 줄일 때는 `--caps` 가 아니라 `--drop` 을 써야 합니다.

### capsh --user 와 옵션 순서

> `capsh --user` 는 `libcap` 의 `cap_setuid(3)` 를 쓰므로 `--keep=1` 없이도 Permitted 집합이 남고, 옵션은 왼쪽부터 순서대로 적용됩니다.[^capsh-user]

```bash
# --keep=1 없이 --caps + --user=nobody 만 실행해도 Permitted(+p)가 그대로 남는다
sudo capsh \
  --caps="cap_net_bind_service+eip cap_setpcap,cap_setuid,cap_setgid+ep" \
  --user=nobody \
  --print | grep -E '^(Current|uid)'
```

```bash
# 결과
Current: cap_net_bind_service=ip cap_setgid,cap_setuid,cap_setpcap+p
Current IAB: cap_net_bind_service
uid=65534(nobody) euid=65534(nobody)
```

```bash
# --addamb 없이 실행하면 Effective 가 비어 80번 포트 바인딩은 실패한다
sudo capsh \
  --keep=1 \
  --caps="cap_net_bind_service+eip cap_setpcap,cap_setuid,cap_setgid+ep" \
  --user=nobody \
  -- -c 'python3 /tmp/cmd-setpriv/bind80.py' 2>&1; echo "rc=$?"
# PermissionError: [Errno 13] Permission denied / rc=1
```

`capsh --user` 직후 Effective 만 비고 `cap_setuid`·`cap_setpcap` 이 Permitted 에 남습니다. 같은 프로세스 안에서 권한을 다시 올릴 수 있으므로 불필요한 Permitted 는 `--caps` 로 먼저 뺍니다.

### no_new_privs 불가역성과 환경 변수

> `no_new_privs` 는 한 번 켜면 자식에서 끌 수 없으며, VM 설정에 따라 `ping` 같은 도구는 파일 capability 없이도 성공할 수 있습니다.

```bash
# 이 VM 의 net.ipv4.ping_group_range 확인
sysctl net.ipv4.ping_group_range    # net.ipv4.ping_group_range = 0	2147483647

# 그래서 --no-new-privs 아래에서도 ping 은 성공한다 (ICMP 소켓 허용)
setpriv --no-new-privs -- ping -c 1 -W 1 127.0.0.1 >/dev/null 2>&1; echo "rc=$?"    # rc=0
```

`ping` 의 `cap_net_raw=ep` 는 차단됐지만 비특권 ICMP(`ping_group_range`)가 열려 있어 성공했습니다. `man setpriv` 는 SELinux·AppArmor 로 제한된 프로그램에 `no_new_privs` 를 걸면 전이 규칙이 막혀 실행이 실패할 수 있다고 경고합니다.[^setpriv-nnp]



## 관련 문서

> 이어서 볼 명령어 시트와 개념·보안 노트입니다.

- [리눅스 명령어 시트](../README.md) — 분류별 명령 시트 전체 목록
- [unshare 참조 시트](./unshare.md) — 네임스페이스 분리와 `setpriv` 를 함께 묶어 실행할 때
- [user namespace·UID 매핑·rootless](../../kernel/04-02.user%20namespace%C2%B7UID%20%EB%A7%A4%ED%95%91%C2%B7rootless.md) — `ns_capable()` 과 `capable()` 의 커널 권한 스코핑
- [전부 아니면 전무에서 잘게 쪼개는 쪽으로](../../../book/learning-modern-linux/04-01.%EC%A0%84%EB%B6%80%20%EC%95%84%EB%8B%88%EB%A9%B4%20%EC%A0%84%EB%AC%B4%EC%97%90%EC%84%9C%20%EC%9E%98%EA%B2%8C%20%EC%AA%BC%EA%B0%9C%EB%8A%94%20%EC%AA%BD%EC%9C%BC%EB%A1%9C.md) — UID 4종과 capability·seccomp·ACL 배경 이론
- [Linux 시스템 콜·권한·capability](../../../../08_cloud/book/container-security/02-01.Linux%20%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C%C2%B7%EA%B6%8C%ED%95%9C%C2%B7capability%20%E2%80%94%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%B3%B4%EC%95%88%EC%9D%98%20%EB%B0%94%EB%8B%A5.md) — 컨테이너 보안 관점의 setuid 와 capability 기초
- [namespace와 루트 디렉토리](../../../../08_cloud/book/container-security/04-01.namespace%EC%99%80%20%EB%A3%A8%ED%8A%B8%20%EB%94%94%EB%A0%89%ED%86%A0%EB%A6%AC%20%E2%80%94%20%EA%B2%A9%EB%A6%AC%EB%A5%BC%20%EB%A7%8C%EB%93%9C%EB%8A%94%20%EB%91%90%20%EC%9E%A5%EC%B9%98.md) — 격리 기본 장치와 `chroot` 맥락
- [컨테이너 격리 깨뜨리기](../../../../08_cloud/book/container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md) — 컨테이너 `root` 와 과잉 capability 가 깨는 경계



## 참고 자료

> 검증 환경과 공식 매뉴얼, 각주 근거입니다.

- 검증 환경: Ubuntu 26.04.1 LTS OrbStack VM(aarch64, `7.2.12-orbstack-00394-gbecdd6130068`) — 2026-12-21 실측
- 패키지(setpriv): `util-linux 2.41.3-3ubuntu2.2` (`setpriv from util-linux 2.41.3`)
- 패키지(capsh): `libcap2-bin 1:2.75-10ubuntu2`
- 보조 도구: `iputils-ping 3:20250605-1ubuntu1`, `sudo 1.9.17p2-1ubuntu3.2`
- [setpriv(1) — man7.org](https://man7.org/linux/man-pages/man1/setpriv.1.html)
- [capsh(1) — man7.org](https://man7.org/linux/man-pages/man1/capsh.1.html)
- [capabilities(7) — man7.org](https://man7.org/linux/man-pages/man7/capabilities.7.html)
- [PR_CAP_AMBIENT_RAISE(2const) — man7.org](https://man7.org/linux/man-pages/man2/PR_CAP_AMBIENT_RAISE.2const.html)

[^macos]: macOS 26.6.2(Darwin 25.6.0 arm64)에서 `command -v setpriv capsh` 결과가 비어 두 명령 모두 제공되지 않습니다.
[^setpriv-desc]: `man setpriv` (util-linux 2.41.3) — "In comparison to su(1) and runuser(1), setpriv neither uses PAM, nor does it prompt for a password. It is a simple, non-set-user-ID wrapper around execve(2)". <https://man7.org/linux/man-pages/man1/setpriv.1.html>
[^setpriv-cap]: `man setpriv` (util-linux 2.41.3) — "A capability can be added to the inheritable set only if it is currently present in the bounding set.", "A capability can be added to the ambient set only if it is currently present in both the permitted and inheritable sets.", "Notwithstanding the syntax offered by setpriv, the kernel does not permit capabilities to be added to the bounding set.", "If you drop a capability from the bounding set without also dropping it from the inheritable set, you are likely to become confused. Do not do that." <https://man7.org/linux/man-pages/man1/setpriv.1.html>
[^exit-codes]: `man setpriv` (util-linux 2.41.3) NOTES — "If applying any specified option fails, program will not be run and setpriv will return with exit status 127." `man capsh` (libcap 2.75) EXIT STATUS — "Following successful execution, capsh exits with status 0. Following an error, capsh immediately exits with status 1." `-+` 항목 — "When the child exits, capsh exits with the status of the child or 1 in the case that the child was terminated by a signal." 나머지 반환 코드는 이 VM 에서 `$?`·`${PIPESTATUS[0]}` 로 실측한 값입니다.
[^setpriv-dump]: `man setpriv` (util-linux 2.41.3) — "-d, --dump: Dump the current privilege state. This option can be specified more than once to show extra, mostly useless, information. Incompatible with all other options."
[^setpriv-env]: `man setpriv` (util-linux 2.41.3) — "--reset-env: Clears all the environment variables except TERM; initializes the environment variables HOME, SHELL, USER, LOGNAME according to the user’s passwd entry; sets PATH to /usr/local/bin:/bin:/usr/bin for a regular user".
[^setpriv-nnp]: `man setpriv` (util-linux 2.41.3) — "--no-new-privs: Set the no_new_privs bit. With this bit set, execve(2) will not grant new privileges. ... Certain LSMs, especially AppArmor, may result in failures to execute certain programs. This bit is inherited by child processes and cannot be unset." NOTES — "setting no_new_privs and then execing a program that is SELinux-confined (as this tool would do) may prevent the SELinux restrictions from taking effect."
[^capsh-decode]: `man capsh` (libcap 2.75) — "--decode=N ... This option provides a quick way to decode a capability vector represented in this hexadecimal form."
[^setpriv-group]: `man setpriv` (util-linux 2.41.3) — "For safety, you must specify one of --clear-groups, --groups, --keep-groups, or --init-groups if you set any primary gid."
[^ambient-eperm]: `man 2 PR_CAP_AMBIENT_RAISE` — "EINVAL: cap does not specify a valid capability. EPERM: either the capability specified in cap is not present in the process's permitted and inheritable capability sets, or the PR_CAP_AMBIENT_LOWER securebit has been set." <https://man7.org/linux/man-pages/man2/PR_CAP_AMBIENT_RAISE.2const.html>
[^capsh-user]: `man capsh` (libcap 2.75) — "--user=username: ... set them all using cap_setuid(3) and cap_setgroups(3). Following this command, the effective capabilities will be cleared, but the permitted set will not be, so the running program is still privileged."
