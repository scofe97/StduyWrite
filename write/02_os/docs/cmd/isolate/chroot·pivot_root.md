---
title: "chroot·pivot_root 참조 시트"
tags: [linux, cheatsheet, isolate, chroot, pivot_root, container, rootfs, cli, reference]
status: draft
source:
  - "chroot (uutils coreutils) 0.10.0 (`chroot --version`, `chroot --help`, Ubuntu 26.04 `man 1 rust-chroot`)"
  - "chroot (GNU coreutils) 9.7 (`/usr/sbin/gnuchroot --version`, `--help`, Ubuntu 26.04 `man 8 gnuchroot`)"
  - "pivot_root from util-linux 2.41.3 (`util-linux-extra` 2.41.3-3ubuntu2.4, `pivot_root --version`, `--help`, `man 8 pivot_root`)"
  - "BusyBox v1.37.0 (`busybox-static` 1:1.37.0-7ubuntu1, `busybox pivot_root --help`)"
  - "https://man7.org/linux/man-pages/man1/chroot.1.html"
  - "https://man7.org/linux/man-pages/man2/chroot.2.html"
  - "https://man7.org/linux/man-pages/man8/pivot_root.8.html"
  - "https://man7.org/linux/man-pages/man2/pivot_root.2.html"
  - "https://man7.org/linux/man-pages/man2/umount.2.html"
  - "https://www.gnu.org/software/coreutils/chroot"
related:
  - ../README.md
  - ./unshare.md
  - ../../kernel/02-01.mount%20propagation.md
  - ../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md
  - ../../../../07_devops/docs/artifact/container/04-01.rootfs%C2%B7namespace%C2%B7pivot_root%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%A1%B0%EB%A6%BD.md
  - ../../../../07_devops/docs/artifact/container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md
  - ../../../../08_cloud/book/container-security/04-01.namespace%EC%99%80%20%EB%A3%A8%ED%8A%B8%20%EB%94%94%EB%A0%89%ED%86%A0%EB%A6%AC%20%E2%80%94%20%EA%B2%A9%EB%A6%AC%EB%A5%BC%20%EB%A7%8C%EB%93%9C%EB%8A%94%20%EB%91%90%20%EC%9E%A5%EC%B9%98.md
updated: "2026-12-21"
---

# chroot·pivot_root

---

> 프로세스의 루트 디렉터리를 바꾸는 `chroot` 와 마운트 네임스페이스의 루트 마운트를 교체하는 `pivot_root` 의 버전, 종료 코드, 옵션별 실측과 오류 판독 기준을 모았습니다.



## 개요

> 두 명령은 모두 `/` 의 기준을 바꾸지만 적용 범위와 옛 루트 마운트 처리 방식이 다릅니다.

`chroot` 는 coreutils 패키지가 제공하는 외부 바이너리입니다. `pivot_root` 는 util-linux 계통의 외부 바이너리입니다. glibc 에 래퍼가 없어 `syscall(SYS_pivot_root, ...)` 를 직접 부릅니다.[^pivot2-wrapper]

이 시트는 Ubuntu 26.04.1 LTS OrbStack VM 에서 실측했습니다. 아키텍처는 aarch64 이며 커널은 `7.2.12-orbstack-00394-gbecdd6130068` 입니다. 기본 `/usr/bin/chroot` 는 Rust 구현인 `uutils coreutils 0.10.0` 입니다. GNU 구현 `9.7` 은 `/usr/sbin/gnuchroot` 에 따로 들어 있습니다.

이 VM 의 기본 `util-linux 2.41.3-3ubuntu2.2` 에는 `pivot_root` 가 없습니다. 선택 패키지 `util-linux-extra 2.41.3-3ubuntu2.4` 로 분리됐기 때문입니다. 시스템 패키지를 바꾸지 않으려고 `.deb` 를 `/tmp/cmd-chroot/ext` 에만 풀었습니다. 기본 설치된 `busybox-static 1:1.37.0-7ubuntu1` 의 `busybox pivot_root` 도 대조했습니다.

```bash
# 패키지 출처와 동작 범위 비교
# 명령          제공 패키지                               실측 버전         변경 대상                            옛 루트 마운트   필요 capability
# chroot        coreutils-from-uutils / gnu-coreutils     0.10.0 / 9.7      호출 프로세스의 루트 디렉터리         그대로 남음       CAP_SYS_CHROOT
# pivot_root    util-linux-extra (또는 busybox-static)    2.41.3 / 1.37.0   mount namespace 의 루트 마운트        put_old 로 이동   CAP_SYS_ADMIN
```

`mount namespace` 는 프로세스가 보는 마운트 트리 목록을 나누는 커널 격리 공간입니다. `capability` 는 root 권한을 나눈 Linux 세부 권한 단위입니다. `CAP_SYS_CHROOT` 와 `CAP_SYS_ADMIN` 은 현재 user namespace 기준으로 검사합니다.[^cap-scope]

macOS 의 `/usr/sbin/chroot` 는 BSD 옵션(`-G`·`-g`·`-u`)만 지원합니다. GNU 긴 옵션과 `pivot_root` 명령은 없습니다.[^macos-env] `chroot` 탈출 3경로 이론은 [namespace와 루트 디렉토리 — 격리를 만드는 두 장치](../../../../08_cloud/book/container-security/04-01.namespace%EC%99%80%20%EB%A3%A8%ED%8A%B8%20%EB%94%94%EB%A0%89%ED%86%A0%EB%A6%AC%20%E2%80%94%20%EA%B2%A9%EB%A6%AC%EB%A5%BC%20%EB%A7%8C%EB%93%9C%EB%8A%94%20%EB%91%90%20%EC%9E%A5%EC%B9%98.md#chroot-탈출-원리와-cwd-잔존-경로) 로 위임합니다. 전체 컨테이너 조립 시나리오는 [커널 부품으로 컨테이너 조립](../../../../07_devops/docs/artifact/container/04-01.rootfs%C2%B7namespace%C2%B7pivot_root%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%A1%B0%EB%A6%BD.md) 에서 이어 봅니다.



## 핵심 문법

> `chroot` 는 옵션으로 사용자·그룹·`cwd` 처리를 고른 뒤 새 루트와 명령을 넘기고, `pivot_root` 는 새 루트와 옛 루트 자리를 두 인자로 받습니다.

```bash
# 호출 형태 (chroot --help, gnuchroot --help, pivot_root --help, busybox pivot_root --help)
chroot [OPTION]... NEWROOT [COMMAND [ARG]...]
/usr/sbin/gnuchroot [OPTION] NEWROOT [COMMAND [ARG]...]
pivot_root [options] new_root put_old
busybox pivot_root NEW_ROOT PUT_OLD

# 정적 busybox 로 최소 rootfs 에 진입 (정적 busybox 최소 루트 진입)
sudo chroot NEWROOT /bin/sh -c 'pwd; ls /bin'

# 실행할 사용자·그룹·보조 그룹을 함께 전환 (--userspec·--groups 전환)
sudo chroot --userspec=UID:GID --groups=G1,G2 NEWROOT /bin/id

# NEWROOT 가 '/' 일 때 현재 작업 디렉터리 유지 (--skip-chdir 와 cwd 유지)
sudo chroot --skip-chdir / pwd

# 격리된 mount namespace 에서 옛 루트를 put_old 로 이동 (pivot_root 기본 전환과 분리)
cd NEWROOT && pivot_root . put_old && cd / && umount -l /put_old

# 임시 디렉터리 없이 옛 루트를 같은 지점에 겹쳐 분리 (pivot_root . . 패턴)
cd NEWROOT && pivot_root . . && umount -l .
```

`cwd`(current working directory)는 프로세스의 현재 작업 디렉터리입니다. `rootfs` 는 새 루트(`/`)가 될 디렉터리 트리 전체를 가리킵니다.

### pivot_root 전제 조건

> `pivot_root(new_root, put_old)` 는 커널이 네 가지 핵심 전제와 부가 제약을 검사하며 하나라도 어기면 `EINVAL`·`EBUSY`·`EPERM`·`ENOTDIR` 로 거절합니다.[^pivot2-rules]

```bash
# 4대 핵심 전제 조건 (위반 시 대표 errno)
#   1. new_root 마운트 지점   new_root 는 '/' 가 아닌 마운트 지점이어야 한다 (누락: EINVAL, '/': EBUSY)
#   2. put_old 위치           put_old 는 new_root 와 같거나 그 아래여야 한다 (외부 경로: EINVAL)
#   3. 비공유 전파 상태       new_root 부모와 현재 루트 부모가 MS_SHARED 가 아니어야 한다 (shared: EINVAL)
#   4. 별도 마운트 계층       new_root·put_old 는 현재 루트와 다른 마운트에 있어야 한다 (같은 마운트: EBUSY)

# man 2 pivot_root 부가 제약
#   디렉터리 여부             new_root 와 put_old 는 모두 디렉터리여야 한다 (파일 지정: ENOTDIR)
#   현재 루트 조건            현재 루트도 마운트 지점이며 initramfs(rootfs)가 아니어야 한다 (chroot 뒤 등: EINVAL)
#   put_old 전파 상태         put_old 가 이미 마운트 지점이면 MS_SHARED 가 아니어야 한다 (shared: EINVAL)
#   권한                      대상 mount namespace 소유 user namespace 의 CAP_SYS_ADMIN 필요 (미보유: EPERM)
```

`bind mount` 는 이미 존재하는 디렉터리를 자기 자신이나 다른 경로에 마운트 지점으로 다시 연결하는 동작입니다. `MS_SHARED`(propagation `shared`)는 마운트·언마운트 사건이 다른 마운트 네임스페이스 동료 그룹으로 번지는 전파 상태입니다.



## 종료 코드

> `chroot` 는 `125`·`126`·`127` 로 실패 단계를 나누고 성공 시 실행한 명령의 코드를 돌려주며, `pivot_root` 는 오류 유형을 구분하지 않고 `1` 로 끝납니다.[^exit-codes]

```bash
# chroot (uutils 0.10.0 · GNU 9.7 공통 실측)
#   0     COMMAND 가 정상 종료했다
#   N     COMMAND 가 돌려준 종료 코드 N 을 그대로 전파한다
#   125   chroot 자체가 실패했다 (인자 오류, 권한 부족, 없는 NEWROOT, 잘못된 사용자, --skip-chdir 위반)
#   126   COMMAND 를 찾았으나 실행할 수 없다 (실행 권한 없음 등)
#   127   COMMAND 를 찾지 못했다 (빈 rootfs, 동적 링커·공유 라이브러리 부재 포함)
sudo chroot /tmp/cmd-chroot/root-bb /bin/sh -c 'echo ok'; echo $?    # ok / 0
sudo chroot /tmp/cmd-chroot/root-bb /bin/sh -c 'exit 42'; echo $?    # 42

chroot --bogus 2>&1 | head -n 1; echo ${PIPESTATUS[0]}
# error: unexpected argument '--bogus' found / 125

chroot /tmp/cmd-chroot/root-bb /bin/sh -c 'id' 2>&1; echo $?
# chroot: cannot chroot to '/tmp/cmd-chroot/root-bb': Operation not permitted (os error 1) / 125

sudo chroot /tmp/cmd-chroot/no-such-dir /bin/sh 2>&1; echo $?
# chroot: cannot change root directory to '/tmp/cmd-chroot/no-such-dir': no such directory / 125

# 실행 비트 없는 파일 (126) 과 없는 명령 (127)
printf 'not an executable\n' > /tmp/cmd-chroot/root-bb/bin/noexec
chmod 644 /tmp/cmd-chroot/root-bb/bin/noexec
sudo chroot /tmp/cmd-chroot/root-bb /bin/noexec 2>&1; echo $?
# chroot: failed to run command '/bin/noexec': Permission denied (os error 13) / 126

rm -f /tmp/cmd-chroot/root-bb/bin/noexec

sudo chroot /tmp/cmd-chroot/root-bb /bin/nope 2>&1; echo $?
# chroot: failed to run command '/bin/nope': No such file or directory (os error 2) / 127

# pivot_root (util-linux 2.41.3 · busybox 1.37.0 공통 실측)
#   0   루트 마운트 교체에 성공했다
#   1   인자 오류, 권한 부족(EPERM), 조건 위반(EINVAL·EBUSY·ENOTDIR) 등 모든 실패
PR=/tmp/cmd-chroot/ext/usr/bin/pivot_root
"$PR" 2>&1 | head -n 1; echo ${PIPESTATUS[0]}    # pivot_root: bad usage / 1
"$PR" --bogus 2>&1 | head -n 1; echo ${PIPESTATUS[0]}
# /tmp/cmd-chroot/ext/usr/bin/pivot_root: unrecognized option '--bogus' / 1

"$PR" /tmp/cmd-chroot/newroot /tmp/cmd-chroot/newroot/put_old 2>&1; echo $?
# pivot_root: failed to change root from `/tmp/cmd-chroot/newroot' to `/tmp/cmd-chroot/newroot/put_old': Operation not permitted / 1

busybox pivot_root \
  /tmp/cmd-chroot/newroot /tmp/cmd-chroot/newroot/put_old 2>&1; echo $?
# pivot_root: : Operation not permitted / 1
```

한 줄 주석 안의 `/` 는 여러 줄로 찍힌 출력을 이어 적은 표시입니다. 아래 `실습 준비` 블록을 먼저 실행하면 위 코드가 그대로 돌아갑니다.



## 유스케이스

> `/tmp/cmd-chroot` 아래에 정적 `busybox` 루트와 빈 디렉터리를 만들고, 옵션 전환부터 `pivot_root` 두 가지 패턴까지 차례로 실측합니다.

### 실습 준비

> 아래 블록을 Ubuntu 26.04 VM 셸에 한 번 실행하면 이 시트의 모든 예가 쓰는 작업 디렉터리와 `pivot_root` 바이너리가 준비됩니다.

`pivot_root` 예제는 모두 `unshare -m` 자식 마운트 네임스페이스 안에서 실행해 VM 의 루트를 건드리지 않습니다.

```bash
# 작업 폴더와 각 유스케이스용 디렉터리 생성 (「빈 디렉터리 진입 실패 판독」 부터 여러 곳에서 사용)
LAB=/tmp/cmd-chroot
mkdir -p "$LAB/root-empty" "$LAB/root-dyn/bin" "$LAB/root-bb/bin"
mkdir -p "$LAB/newroot/bin" "$LAB/newroot/put_old" "$LAB/newroot/proc"
mkdir -p "$LAB/newroot-dot/bin" "$LAB/newroot-dot/proc" "$LAB/plain-dir/put_old"

# 정적 busybox 복사와 자주 쓰는 애플릿 심볼릭 링크 연결 (「정적 busybox 최소 루트 진입」 부터 여러 곳에서 사용)
cp /usr/bin/busybox "$LAB/root-bb/bin/busybox"
cp /usr/bin/busybox "$LAB/newroot/bin/busybox"
cp /usr/bin/busybox "$LAB/newroot-dot/bin/busybox"
for cmd in sh id pwd ls echo cat mount umount \
    mkdir rmdir grep tr head wc env; do
  ln -sf busybox "$LAB/root-bb/bin/$cmd"
  ln -sf busybox "$LAB/newroot/bin/$cmd"
  ln -sf busybox "$LAB/newroot-dot/bin/$cmd"
done

# 호스트·새 루트 식별용 마커 파일 생성 (「pivot_root 기본 전환과 분리」, 「pivot_root . . 패턴」)
echo "HOST-MARKER" > "$LAB/host-marker.txt"
echo "NEWROOT-MARKER" > "$LAB/newroot/newroot-marker.txt"
echo "DOT-ROOT-MARKER" > "$LAB/newroot-dot/dot-marker.txt"

# util-linux-extra 패키지를 시스템 설치 없이 /tmp/cmd-chroot/ext 에만 추출
cd "$LAB" && apt-get download util-linux-extra >/dev/null
mkdir -p "$LAB/ext" && dpkg-deb -x "$LAB"/util-linux-extra*.deb "$LAB/ext"
PR="$LAB/ext/usr/bin/pivot_root"
```

```bash
# 정적 링크 여부 확인 (공유 라이브러리가 없어 새 루트에 .so 를 복사하지 않아도 된다)
file /usr/bin/busybox
ldd /usr/bin/busybox 2>&1 || true
```

```bash
# 결과
/usr/bin/busybox: ELF 64-bit LSB executable, ARM aarch64, version 1 (GNU/Linux), statically linked, BuildID[sha1]=d920adf36f50517e2990abf4daf15c5df853fb19, for GNU/Linux 3.7.0, stripped
	not a dynamic executable
```

`static link`(정적 링크) 바이너리는 필요한 라이브러리 코드가 실행 파일 안에 함께 들어 있습니다. 그래서 `ldd` 가 `not a dynamic executable` 을 내더라도 단독으로 실행됩니다.

### 정적 busybox 최소 루트 진입

> 정적 링크된 `busybox` 와 심볼릭 링크만 둔 디렉터리로 공유 라이브러리 없이 `chroot` 에 진입합니다.

```bash
# 최소 rootfs 안에서 pwd·ls·echo 실행
sudo chroot "$LAB/root-bb" /bin/sh -c 'pwd; ls /bin | head -n 5; echo from-bb'
```

```bash
# 결과
/
busybox
cat
echo
env
grep
from-bb
```

```bash
# 호스트 환경 변수를 비우고 최소 PATH 만 넘겨 진입
#   env -i   부모 프로세스의 환경 변수를 모두 지운다
sudo env -i PATH=/bin chroot "$LAB/root-bb" /bin/sh -c 'id; pwd; env'
```

```bash
# 결과
uid=0 gid=0 groups=0
/
SHLVL=1
PATH=/bin
PWD=/
```

명령을 생략하고 `chroot NEWROOT` 만 실행하면 `$SHELL -i`(기본 `/bin/sh -i`)를 띄웁니다. `SHELL=/bin/sh` 로 바꾼 경우의 실측입니다.

```bash
# 명령 생략 시 $SHELL 을 새 루트 안에서 실행한다
echo 'echo via-env-shell; exit' |
  sudo env SHELL=/bin/sh chroot "$LAB/root-bb" 2>&1
```

```bash
# 결과


BusyBox v1.37.0 (Ubuntu 1:1.37.0-7ubuntu1) built-in shell (ash)
Enter 'help' for a list of built-in commands.

/ # via-env-shell
```

### 빈 디렉터리 진입 실패 판독

> 빈 디렉터리나 동적 바이너리만 복사한 디렉터리는 모두 종료 코드 `127` 로 실패하며 오류 메시지가 가리키는 `No such file or directory` 는 대상 실행 파일이 아니라 셸·로더 부재입니다.

```bash
# 빈 디렉터리 진입: 명령 생략 시 부모의 $SHELL(/bin/bash)을 찾다 127
sudo chroot "$LAB/root-empty" 2>&1; echo $?
# chroot: failed to run command '/bin/bash': No such file or directory (os error 2) / 127

# 명시적으로 /bin/sh 를 넘겨도 빈 디렉터리라 127
sudo chroot "$LAB/root-empty" /bin/sh 2>&1; echo $?
# chroot: failed to run command '/bin/sh': No such file or directory (os error 2) / 127

# 동적 링크된 /bin/sh 바이너리만 복사해도 동적 로더·libc 가 없어 127
cp /bin/sh "$LAB/root-dyn/bin/sh"
sudo chroot "$LAB/root-dyn" /bin/sh -c 'echo hi' 2>&1; echo $?
# chroot: failed to run command '/bin/sh': No such file or directory (os error 2) / 127

# 빠진 공유 라이브러리와 동적 링커(ld-linux-aarch64.so.1) 확인
ldd /bin/sh
```

```bash
# 결과
	linux-vdso.so.1 (0x0000ffff8562b000)
	libc.so.6 => /usr/lib/aarch64-linux-gnu/libc.so.6 (0x0000ffff853d0000)
	/lib/ld-linux-aarch64.so.1 (0x0000ffff855e0000)
```

`dynamic linker`(동적 링커)는 공유 라이브러리를 올리는 로더로, ELF 헤더의 `/lib/ld-linux-aarch64.so.1` 경로가 대상입니다. 바이너리가 있어도 로더가 없으면 `execve(2)` 가 같은 `ENOENT` 를 내므로 `chroot` 도 `127` 을 돌려줍니다.

### --userspec·--groups 전환

> `--userspec` 은 실행 계정의 UID·GID 를, `--groups` 는 보조 그룹 목록을 바꿉니다.

```bash
# 숫자 UID:GID 로 비특권 전환
#   chroot --userspec=USER:GROUP   전환할 사용자와 기본 그룹을 이름 또는 숫자 ID 로 지정한다
sudo chroot --userspec=65534:65534 "$LAB/root-bb" /bin/id    # uid=65534 gid=65534 groups=65534

# 보조 그룹 목록을 100,200 으로 덮어쓰기
#   chroot --groups=G_LIST   쉼표로 구분한 보조 그룹 ID 또는 이름 목록을 지정한다
sudo chroot \
  --userspec=65534:65534 \
  --groups=100,200 \
  "$LAB/root-bb" /bin/id    # uid=65534 gid=65534 groups=100,200

# 새 루트 안에 /etc/passwd·/etc/group 이 없어도 이름 조회가 동작한 실측
sudo chroot --userspec=nobody:nogroup "$LAB/root-bb" /bin/id    # uid=65534 gid=65534 groups=65534

# 이름 조회를 건너뛰는 +ID 표기 (GNU·uutils 모두 허용)
sudo chroot --userspec=+65534:+65534 "$LAB/root-bb" /bin/id    # uid=65534 gid=65534 groups=65534

# 없는 사용자 이름은 chroot 자체 오류로 125
sudo chroot --userspec=no_such_user:65534 "$LAB/root-bb" /bin/id 2>&1; echo $?
# chroot: invalid user / 125
```

`--userspec=nobody` 처럼 그룹을 빼도 기본 그룹이 적용되어 `--groups=100,200` 과 조합하면 `uid=65534 gid=65534 groups=100,200` 이 됩니다. GNU 매뉴얼은 새 루트 안쪽 정의를 우선하며 `+` 접두사는 이름 조회를 건너뛴다고 적습니다.[^gnu-userspec]

### --skip-chdir 와 cwd 유지

> `--skip-chdir` 은 `chroot` 뒤 `cwd` 를 `/` 로 옮기지 않게 하지만 `NEWROOT` 가 기존 `/` 일 때만 허용됩니다.[^gnu-skip]

```bash
# 작업 폴더를 /tmp/cmd-chroot 로 옮겨 두고 비교한다
cd "$LAB"

# 기본 동작: NEWROOT 가 '/' 여도 cwd 를 '/' 로 옮긴다
sudo chroot / pwd    # /

# --skip-chdir 지정: cwd(/tmp/cmd-chroot)가 그대로 유지된다
#   chroot --skip-chdir   루트 전환 뒤 cwd 를 '/' 로 바꾸지 않는다 (NEWROOT가 '/'일 때만 허용)
sudo chroot --skip-chdir / pwd    # /tmp/cmd-chroot

# NEWROOT 가 '/' 가 아니면 uutils 와 GNU 모두 125 로 거절한다
sudo chroot --skip-chdir "$LAB/root-bb" /bin/pwd 2>&1; echo $?
# chroot: option --skip-chdir only permitted if NEWROOT is old '/' / 125

sudo /usr/sbin/gnuchroot --skip-chdir "$LAB/root-bb" /bin/pwd 2>&1; echo $?
# gnuchroot: option --skip-chdir only permitted if NEWROOT is old '/' / 125
```

이 옵션은 새 루트로 격리하는 용도가 아닙니다. 루트(`/`)를 유지한 채 `--userspec`·`--groups` 만 바꿀 때 `cwd` 를 보존합니다.

### pivot_root 기본 전환과 분리

> 격리된 mount namespace 안에서 전제 조건 네 가지를 맞춘 뒤 `pivot_root . put_old` 를 부르고 옛 루트를 `umount -l` 로 떼어 냅니다.

`unshare -m` 은 새 mount namespace 를 만듭니다. `mount --make-rprivate /` 는 하위 마운트까지 재귀적으로 `private` 전파 상태로 바꿉니다.

```bash
# unshare -m 자식 셸 안에서 전제 준비 -> pivot_root -> lazy unmount 실행
#   unshare -m                  새 mount namespace 를 만든다
#   mount --make-rprivate /     루트 이하 전파 상태를 재귀적으로 private 로 바꾼다
#   mount --bind SRC DST        디렉터리를 자기 자신이나 다른 경로에 마운트 지점으로 연결한다
#   umount -l TARGET            MNT_DETACH 로 트리를 즉시 분리하고 참조가 닫히면 해제한다
sudo unshare -m bash -s "$LAB" "$PR" <<'INNER'
set -e
LAB="$1"
PR="$2"
mount --make-rprivate /
mount --bind "$LAB/newroot" "$LAB/newroot"
echo "mountpoint_before=$(mountpoint -q "$LAB/newroot" && echo yes || echo no)"
echo "prop_before=$(findmnt -no PROPAGATION /)"
cd "$LAB/newroot"
"$PR" . put_old
cd /
hash -r
echo "root_after_pivot=$(ls / | tr '\n' ' ')"
echo "old_via_put_old=$(cat /put_old/tmp/cmd-chroot/host-marker.txt)"
umount -l /put_old
rmdir /put_old
echo "root_after_umount=$(ls / | tr '\n' ' ')"
echo "newroot_marker=$(cat /newroot-marker.txt)"
INNER

# 위에서 rmdir 한 put_old 를 뒤 예가 다시 쓰므로 만들어 둔다
mkdir -p "$LAB/newroot/put_old"
```

```bash
# 결과
mountpoint_before=yes
prop_before=private
root_after_pivot=bin newroot-marker.txt proc put_old 
old_via_put_old=HOST-MARKER
root_after_umount=bin newroot-marker.txt proc 
newroot_marker=NEWROOT-MARKER
```

`hash -r` 은 `bash` 가 기억한 옛 명령 경로를 지웁니다. 새 루트의 `/bin/ls` 를 다시 찾게 하는 단계입니다. `busybox pivot_root . put_old` 도 똑같이 성공했습니다(`rc=0`).

### pivot_root . . 패턴

> `put_old` 임시 디렉터리를 만들지 않고 `pivot_root . .` 을 호출한 뒤 `umount -l .` 로 옛 루트만 떼어 냅니다.

`runc` 같은 컨테이너 런타임이 쓰는 방식입니다. `pivot_root(".", ".")` 는 옛 루트 마운트를 새 루트 마운트 위의 `/` 자리에 겹쳐 쌓습니다.[^pivot2-dot]

```bash
# 임시 put_old 폴더 없이 pivot_root . . 으로 옛 루트를 쌓은 뒤 분리
sudo unshare -m bash -s "$LAB" "$PR" <<'INNER'
set -e
LAB="$1"
PR="$2"
mount --make-rprivate /
mount --bind "$LAB/newroot-dot" "$LAB/newroot-dot"
cd "$LAB/newroot-dot"
"$PR" . .
hash -r
mount -t proc proc /proc
echo "mounts_before=$(wc -l < /proc/mounts)"
echo "root_entries=$(ls / | tr '\n' ' ')"
echo "dot_entries=$(ls . | tr '\n' ' ')"
echo "marker=$(cat /dot-marker.txt)"
grep ' / ' /proc/mounts
umount -l .
echo "mounts_after=$(wc -l < /proc/mounts)"
cat /proc/mounts
INNER
```

```bash
# 결과
mounts_before=195
root_entries=bin dot-marker.txt proc 
dot_entries=bin dot-marker.txt proc 
marker=DOT-ROOT-MARKER
/dev/vdb1 / btrfs rw,noatime,nodatasum,nodatacow,ssd,discard,space_cache=v2,subvolid=260,subvol=/scon/containers/01M7275GZN9A2AXJCVV5XY6RH2 0 0
tmpfs / tmpfs rw,nosuid,nodev,relatime,size=6557028k,nr_inodes=1048576,inode64 0 0
mounts_after=2
tmpfs / tmpfs rw,nosuid,nodev,relatime,size=6557028k,nr_inodes=1048576,inode64 0 0
proc /proc proc rw,relatime 0 0
```

호출 직후 `/` 와 `.` 가 모두 새 루트(`tmpfs /`)라 `ls .` 에 호스트 파일이 보이지 않습니다. `umount -l .` 는 `/` 에 겹친 옛 루트(btrfs)부터 떼어 195개 마운트를 2개(`tmpfs /`·`proc /proc`)로 줄였고 `busybox` 도 같았습니다.

### 실습 정리

> 「주의사항과 동작 원리」 재현을 모두 끝낸 뒤 실행합니다. 그 절의 예가 `$LAB` 과 `$PR` 을 이어 씁니다.

```bash
# VM 의 임시 작업 디렉터리 삭제와 호스트 마운트 잔여 여부 확인
sudo rm -rf /tmp/cmd-chroot
test ! -e /tmp/cmd-chroot && echo "DIR_CLEAN=OK"
findmnt -rn | grep /tmp/cmd-chroot || echo "MOUNT_CLEAN=OK"
```



## 주의사항과 동작 원리

> `pivot_root` 에러 메시지의 `EINVAL`·`EBUSY` 는 원인이 여럿 겹치므로 어떤 조건을 빠뜨렸는지 구현별 메시지와 함께 구분합니다.

### mount --bind 누락 함정

> 일반 디렉터리는 마운트 지점이 아니라서 `pivot_root` 가 `EINVAL`(Invalid argument)로 즉시 거절합니다.

```bash
# bind mount 없이 일반 디렉터리에서 pivot_root 시도
sudo unshare -m bash -s "$LAB" "$PR" <<'INNER'
mount --make-rprivate /
cd "$1/plain-dir"
"$2" . put_old 2>&1; echo "rc=$?"
INNER
# pivot_root: failed to change root from `.' to `put_old': Invalid argument / rc=1

# 같은 조건을 busybox pivot_root 로 실행하면 인자 경로가 빈칸으로 찍힌다
sudo unshare -m bash -s "$LAB" <<'INNER'
mount --make-rprivate /
busybox pivot_root "$1/newroot" "$1/newroot/put_old" 2>&1; echo $?
INNER
# pivot_root: : Invalid argument / 1
```

커널은 `new_root` 가 별도 마운트 지점일 때만 루트 마운트를 교체합니다. OverlayFS 나 `tmpfs` 를 올리지 않은 폴더는 `mount --bind new_root new_root` 로 먼저 마운트 지점을 만듭니다.

현재 루트와 같은 마운트에 있는 디렉터리를 새 루트로 주면 `EINVAL` 대신 `EBUSY` 가 납니다. 위 재현은 `/tmp` 가 별도 `tmpfs` 마운트라 `EINVAL` 입니다.

### shared 전파 상태 함정

> `new_root` 의 부모 마운트가 `shared` 전파 상태면 `mount --bind` 를 해도 `pivot_root` 가 `EINVAL` 로 실패합니다.

```bash
# 부모 tmpfs 마운트를 shared 로 둔 상태에서 pivot_root 재현
sudo unshare -m bash -s "$LAB" "$PR" <<'INNER'
LAB="$1"
PR="$2"
mkdir -p "$LAB/shared-parent"
mount -t tmpfs tmpfs "$LAB/shared-parent"
mount --make-shared "$LAB/shared-parent"
mkdir -p "$LAB/shared-parent/newroot/put_old"
mount --bind "$LAB/shared-parent/newroot" "$LAB/shared-parent/newroot"
echo "parent propagation: $(findmnt -no PROPAGATION "$LAB/shared-parent")"
cd "$LAB/shared-parent/newroot"
"$PR" . put_old 2>&1; echo "rc=$?"
INNER
# parent propagation: shared
# pivot_root: failed to change root from `.' to `put_old': Invalid argument / rc=1
```

다른 mount namespace 로 루트 교체가 번지는 일을 막는 커널 안전장치이며 부모를 `mount --make-rprivate /` 로 내리면 해소됩니다.[^pivot2-rules] 전파 4종의 규칙은 [mount propagation](../../kernel/02-01.mount%20propagation.md) 에서 다룹니다.

```bash
# 그 밖의 대표 errno 재현 (put_old 외부 경로, new_root='/', 파일 지정, chroot 뒤 호출)
sudo unshare -m bash -s "$LAB" "$PR" <<'INNER'
LAB="$1"
PR="$2"
mount --make-rprivate /
mkdir -p "$LAB/outside_old"
mount --bind "$LAB/newroot" "$LAB/newroot"
"$PR" "$LAB/newroot" "$LAB/outside_old" 2>&1; echo "outside_old_rc=$?"
"$PR" / "$LAB/outside_old" 2>&1; echo "newroot_slash_rc=$?"
"$PR" "$LAB/host-marker.txt" "$LAB/newroot/put_old" 2>&1; echo "notdir_rc=$?"
INNER
```

```bash
# 결과
pivot_root: failed to change root from `/tmp/cmd-chroot/newroot' to `/tmp/cmd-chroot/outside_old': Invalid argument
outside_old_rc=1
pivot_root: failed to change root from `/' to `/tmp/cmd-chroot/outside_old': Device or resource busy
newroot_slash_rc=1
pivot_root: failed to change root from `/tmp/cmd-chroot/host-marker.txt' to `/tmp/cmd-chroot/newroot/put_old': Not a directory
notdir_rc=1
```

`chroot` 직후에는 현재 루트가 마운트 지점이 아닙니다. 이때는 새 루트가 별도 마운트여도 `pivot_root` 가 `EINVAL` 입니다.

```bash
# chroot 안에서 별도 tmpfs 마운트를 새 루트로 삼아도 실패한다
sudo unshare -m bash -s "$LAB" <<'INNER'
mount --make-rprivate /
mkdir -p "$1/jail/bin" "$1/jail/sub"
cp /usr/bin/busybox "$1/jail/bin/"
mount -t tmpfs tmpfs "$1/jail/sub"
mkdir "$1/jail/sub/old"
chroot "$1/jail" /bin/busybox sh -c 'cd /sub && /bin/busybox pivot_root . old; echo rc=$?'
INNER
# pivot_root: : Invalid argument / rc=1
```

### cd / 누락과 EBUSY 함정

> `pivot_root` 전에 `new_root` 로 옮기지 않으면 `cwd` 가 옛 루트 하위 폴더에 남아 있고, 하위 마운트가 딸린 옛 루트는 일반 `umount` 가 `EBUSY` 로 실패합니다.

```bash
# cd new_root 와 cd / 없이 절대 경로로 pivot_root 실행
sudo unshare -m bash -s "$LAB" "$PR" <<'INNER'
LAB="$1"
PR="$2"
mount --make-rprivate /
mount --bind "$LAB/newroot" "$LAB/newroot"
cd "$LAB"
echo "before_cwd=$(pwd)"
"$PR" "$LAB/newroot" "$LAB/newroot/put_old"
echo "after_cwd=$(pwd)"
echo "old_host=$(cat /put_old/tmp/cmd-chroot/host-marker.txt)"
umount /put_old 2>&1; echo "umount_rc=$?"
umount -l /put_old 2>&1; echo "umount_l_rc=$?"
cd /
echo "after_cd_slash_cwd=$(pwd)"
INNER
```

```bash
# 결과
before_cwd=/tmp/cmd-chroot
after_cwd=/tmp/cmd-chroot
old_host=HOST-MARKER
umount: can't unmount /put_old: Device or resource busy
umount_rc=1
umount_l_rc=0
after_cd_slash_cwd=/
```

`man 2 pivot_root` 는 옛 루트 `/` 를 가리키던 프로세스의 루트와 `cwd` 만 새 루트로 옮깁니다.[^pivot2-cwd] `/tmp/cmd-chroot` 같은 하위 폴더는 옮겨 주지 않으므로 `pivot_root` 뒤에 반드시 `cd /` 를 불러야 합니다.

```bash
# cd / 와 exec /bin/sh 로 실행 파일·cwd 를 새 루트로 바꿔도 남은 참조와 하위 마운트 확인
sudo unshare -m bash -s "$LAB" "$PR" <<'INNER'
set -e
LAB="$1"
PR="$2"
mount --make-rprivate /
mount --bind "$LAB/newroot" "$LAB/newroot"
mkdir -p "$LAB/newroot/put_old" "$LAB/newroot/dev"
mount -t tmpfs -o mode=755 tmpfs "$LAB/newroot/dev"
mknod -m 666 "$LAB/newroot/dev/null" c 1 3
cd "$LAB/newroot"
"$PR" . put_old
exec /bin/sh -c '
  mount -t proc proc /proc
  echo "submounts_under_put_old=$(grep -c " /put_old/" /proc/mounts)"
  ls -l /proc/self/fd
  umount /put_old 2>&1; echo "umount_rc=$?"
  umount -l /put_old 2>&1; echo "umount_l_rc=$?"
' </dev/null
INNER
```

```bash
# 결과
submounts_under_put_old=191
total 0
lr-x------    1 0        0               64 Dec 21 01:11 0 -> /dev/null
lrwx------    1 0        0               64 Dec 21 01:11 1 -> /dev/pts/2
lrwx------    1 0        0               64 Dec 21 01:11 2 -> /dev/pts/2
ls: /proc/self/fd/3: cannot read link: No such file or directory
lr-x------    1 0        0               64 Dec 21 01:11 3
umount: can't unmount /put_old: Device or resource busy
umount_rc=1
umount_l_rc=0
```

옛 루트 아래에 하위 마운트 191개와 표준 출력(`/dev/pts/2`)이 남아 일반 `umount` 는 `EBUSY` 로 거부됐습니다. `umount -l`(`MNT_DETACH`)는 경로 트리에서 즉시 떼고 열린 fd 와 참조가 닫힌 뒤에 해제합니다.[^umount2-detach]

### uutils·GNU·BusyBox 차이

> Ubuntu 26.04 기본 `chroot` 는 `uutils` 구현이고 `pivot_root` 는 별도 패키지로 빠져 있으므로 스크립트에서 에러 문구 파싱과 바이너리 존재 확인에 주의합니다.

```bash
# 실측된 구현별 출력·패키지 차이
# 항목                   uutils chroot 0.10.0                  GNU gnuchroot 9.7
# 기본 바이너리 경로      /usr/bin/chroot                       /usr/sbin/gnuchroot
# 없는 NEWROOT 메시지     no such directory                     No such file or directory
# OS 오류 접미사          (os error 1 / 2 / 13) 표기 있음        없음
# --skip-chdir·종료 코드  NEWROOT!='/' 시 125, 126/127 동일     동일
#
# 항목                   util-linux pivot_root 2.41.3          busybox pivot_root 1.37.0
# Ubuntu 26.04 패키지     util-linux-extra (기본 미설치)         busybox-static (기본 설치됨)
# 실패 메시지 형식        failed to change root from ...: 원인   pivot_root: : 원인 (경로 생략)
# 실패 종료 코드          1                                     1
```

자동화 스크립트는 `chroot` 종료 코드(`125`·`126`·`127`)를 신뢰하되 에러 문구 정규식은 `uutils` 와 GNU 양쪽을 고려합니다. Ubuntu 26.04 최소 이미지에는 `pivot_root` 가 없을 수 있어 `util-linux-extra` 나 `busybox pivot_root` 존재부터 확인합니다.



## 관련 문서

> 이 시트와 이어지는 명령어 시트, 커널 문서, 컨테이너 조립·보안 노트입니다.

- [리눅스 명령어 시트](../README.md) — 분류별 명령 시트 전체 목록
- [unshare 참조 시트](./unshare.md) — `pivot_root` 전에 mount·PID·UTS 네임스페이스를 나누는 명령
- [mount propagation](../../kernel/02-01.mount%20propagation.md) — `shared`·`private`·`slave`·`unbindable` 전파 규칙 정본
- [리눅스 네임스페이스 구조](../../kernel/04-01.namespace%208%EC%A2%85%C2%B7%EA%B5%AC%EC%A1%B0%C2%B7%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%BD%9C.md) — 네임스페이스 8종 커널 구조와 시스템 콜 제약
- [커널 부품으로 컨테이너 조립](../../../../07_devops/docs/artifact/container/04-01.rootfs%C2%B7namespace%C2%B7pivot_root%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%A1%B0%EB%A6%BD.md) — OverlayFS·`pivot_root`·열린 fd 실측 조립 전체 흐름
- [컨테이너 두 대 통합 조립](../../../../07_devops/docs/artifact/container/04-03.veth%C2%B7cgroup%C2%B7OverlayFS%20%EB%A1%9C%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%91%90%20%EB%8C%80%20%ED%86%B5%ED%95%A9%20%EC%A1%B0%EB%A6%BD.md) — 다중 lowerdir·veth·cgroup 통합 시나리오
- [namespace와 루트 디렉토리 — 격리를 만드는 두 장치](../../../../08_cloud/book/container-security/04-01.namespace%EC%99%80%20%EB%A3%A8%ED%8A%B8%20%EB%94%94%EB%A0%89%ED%86%A0%EB%A6%AC%20%E2%80%94%20%EA%B2%A9%EB%A6%AC%EB%A5%BC%20%EB%A7%8C%EB%93%9C%EB%8A%94%20%EB%91%90%20%EC%9E%A5%EC%B9%98.md#chroot-탈출-원리와-cwd-잔존-경로) — `chroot` 탈출 3경로 이론과 차단 비교



## 참고 자료

> 검증 환경, 패키지 버전, 공식 매뉴얼과 각주 정의입니다.

- 검증 환경: Ubuntu 26.04.1 LTS OrbStack VM(aarch64, `7.2.12-orbstack-00394-gbecdd6130068`) — 2026-12-21 실측
- `chroot` 패키지: `coreutils-from-uutils 0.0.0~ubuntu25`(`chroot 0.10.0`), `gnu-coreutils 9.7-3ubuntu2.1`(`gnuchroot 9.7`)
- `pivot_root` 패키지: `util-linux 2.41.3-3ubuntu2.2`, `util-linux-extra 2.41.3-3ubuntu2.4`(비설치 추출 `2.41.3`)
- 대체 바이너리: `busybox-static 1:1.37.0-7ubuntu1`(`busybox pivot_root 1.37.0`)
- [chroot(1) — man7.org](https://man7.org/linux/man-pages/man1/chroot.1.html)
- [chroot invocation — GNU coreutils](https://www.gnu.org/software/coreutils/chroot)
- [chroot(2) — man7.org](https://man7.org/linux/man-pages/man2/chroot.2.html)
- [pivot_root(8) — man7.org](https://man7.org/linux/man-pages/man8/pivot_root.8.html)
- [pivot_root(2) — man7.org](https://man7.org/linux/man-pages/man2/pivot_root.2.html)
- [umount(2) — man7.org](https://man7.org/linux/man-pages/man2/umount.2.html)

[^pivot2-wrapper]: Ubuntu 26.04 `man 2 pivot_root` (Linux man-pages 6.17) — "Note: glibc provides no wrapper for pivot_root(), necessitating the use of syscall(2)." <https://man7.org/linux/man-pages/man2/pivot_root.2.html>
[^cap-scope]: `man 2 chroot` — "Only a privileged process (Linux: one with the CAP_SYS_CHROOT capability in its user namespace) may call chroot().", `man 2 pivot_root` — "The calling process must have the CAP_SYS_ADMIN capability in the user namespace that owns the caller's mount namespace."
[^macos-env]: macOS 호스트 `which chroot` 는 `/usr/sbin/chroot` 이며 `man 8 chroot` 시놉시스가 `chroot [-G group[,group ...]] [-g group] [-u user] newroot [command [arg ...]]` 입니다. `pivot_root` 는 없습니다.
[^pivot2-rules]: `man 2 pivot_root` (Linux man-pages 6.17) DESCRIPTION·ERRORS 절의 제한 사항 및 `EBUSY`·`EINVAL`·`ENOTDIR`·`EPERM` 명세입니다. <https://man7.org/linux/man-pages/man2/pivot_root.2.html>
[^exit-codes]: `gnuchroot --help` / `man 8 gnuchroot` — `125`("if the chroot command itself fails"), `126`("if COMMAND is found but cannot be invoked"), `127`("if COMMAND cannot be found"). `uutils chroot 0.10.0`·`pivot_root 2.41.3`·`busybox pivot_root 1.37.0` 코드는 VM 실측 `$?`·`${PIPESTATUS[0]}` 결과입니다.
[^gnu-userspec]: GNU coreutils `chroot` 매뉴얼 — `--userspec` 이름 조회 시 안팎을 모두 확인하되 chroot 안쪽 매치를 우선하고, `+` 를 붙이면 이름 조회를 건너뜁니다. <https://www.gnu.org/software/coreutils/chroot>
[^gnu-skip]: GNU coreutils `chroot` 매뉴얼 — `--skip-chdir` 은 `NEWROOT` 가 기존 `/` 로 지정됐을 때만 허용됩니다. <https://www.gnu.org/software/coreutils/chroot>
[^pivot2-dot]: `man 2 pivot_root` (Linux man-pages 6.17) `pivot_root(".", ".")` 절 — "This sequence succeeds because the pivot_root() call stacks the old root mount point on top of the new root mount point at /." <https://man7.org/linux/man-pages/man2/pivot_root.2.html>
[^pivot2-cwd]: `man 2 pivot_root` (Linux man-pages 6.17) — "pivot_root() does not change the caller's current working directory (unless it is on the old root directory), and thus it should be followed by a chdir(\"/\") call."
[^umount2-detach]: `man 2 umount` — `MNT_DETACH` 는 마운트를 즉시 보이지 않게 떼고 바쁜 참조가 모두 닫힌 뒤 해제하는 lazy unmount 플래그입니다. <https://man7.org/linux/man-pages/man2/umount.2.html>
