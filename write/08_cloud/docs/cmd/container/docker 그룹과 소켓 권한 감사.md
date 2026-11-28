---
title: "docker 그룹과 소켓 권한 감사 참조 시트"
tags: ["cloud", "command", "container", "docker", "security"]
status: draft
source:
  - "Docker Engine 29.1.3 (Ubuntu 26.04.1 LTS, OrbStack VM) 실측"
  - "https://docs.docker.com/engine/security/"
  - "https://docs.docker.com/engine/install/linux-postinstall/"
  - "https://docs.docker.com/reference/cli/dockerd/"
  - "gpasswd(1) man 페이지 (passwd 1:4.17.4)"
related:
  - ../README.md
  - ./docker.md
  - ./podman.md
  - ../../../../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md
updated: "2026-11-29"
---

# docker 그룹과 소켓 권한 감사 참조 시트

---

> `docker` 그룹이 호스트 root 와 같은 권한을 주는 이유를 소켓 권한과 `-v /:/host` 재현으로 보이고, `gpasswd` 로 회수한 뒤 `getent group` 으로 감사하는 명령을 따라 치면 그대로 나오는 예제로 모았습니다.

## 개요

> `docker` 그룹 멤버는 sudo 없이 root 가 도는 `dockerd` 에 요청을 보낼 수 있으므로, 그 그룹은 sudoers 에 이름을 올리는 것과 같은 등급의 권한입니다.

`docker` CLI 는 요청을 전달할 뿐이고 컨테이너는 root 로 도는 `dockerd` 가 만듭니다. `dockerd` 는 `/var/run/docker.sock` 을 만들고 root 나 `docker` 그룹 멤버에게만 열어 둡니다.[^sock] 소켓에 닿는 사람은 호스트 `/` 를 컨테이너에 마운트해 마음대로 읽고 쓸 수 있습니다.[^surface] Docker 공식 문서도 `docker` 그룹이 root 수준 권한을 준다고 경고합니다.[^warn]

이 시트의 출력은 OrbStack Ubuntu 26.04.1 LTS VM(aarch64)의 Docker Engine 29.1.3 에서 root 로 실측했습니다. 실측 계정은 `dg-test` 이고 끝에서 지웁니다. 다른 배포판의 `docker` 그룹 번호(GID)와 그룹 도구 버전은 다를 수 있습니다.



## 핵심 문법

> 소켓의 소유자와 그룹으로 누가 닿는지를 보고, `getent group docker` 로 멤버를 읽고, `gpasswd -d` 로 회수합니다. 아래 꼴의 `USER` 는 바꿔 쓰는 자리표시자라 그대로 실행하지 않습니다.

```bash
# 소켓의 소유자·그룹·권한과 데몬을 돌리는 계정을 본다 (소켓 권한과 그룹 없는 계정)
ls -l /var/run/docker.sock
ps -o user=,comm= -C dockerd

# 그룹에 넣고 멤버를 읽는다 (그룹 추가와 새 로그인)
usermod -aG docker USER
getent group docker

# 새 로그인에서 그룹이 반영됐는지 본다 (그룹 추가와 새 로그인)
su - USER -c 'id'

# 그룹에서 회수한다 (그룹 회수와 재로그인 확인)
gpasswd -d USER docker

# 멤버를 허용 목록과 비교한다 (허용 목록과 멤버 비교 감사)
getent group docker | cut -d: -f4 | tr ',' '\n' | sort | comm -13 allowed.txt -
```



## 종료 코드

> 소켓에 닿지 못하면 `docker` 가 1 로 끝나고, 그 밖의 종료 코드는 확인하지 않았습니다.[^exit]

```bash
# 0  요청이 데몬에 닿아 명령이 성공했다
# 1  소켓 권한이 없어 거절됐다
su -s /bin/sh nobody -c 'docker ps >/dev/null 2>&1; echo $?'    # 1
```



## 유스케이스

### 실습 준비

> 아래 블록을 한 번 붙여 넣으면 `docker` 그룹이 아닌 테스트 계정과 이미지가 생기고, 이 아래 예는 모두 root 셸에서 위에서 아래로 차례로 돌립니다.

```bash
# 그룹이 없는 테스트 계정을 만들고 베이스 이미지를 받는다
#   useradd -m   홈 디렉터리를 함께 만든다
#   pull -q      진행 상황을 숨기고 받은 이미지의 전체 이름만 출력한다
useradd -m -s /bin/bash dg-test
docker pull -q alpine:3.20
```

```bash
# 결과
docker.io/library/alpine:3.20
```

### 소켓 권한과 그룹 없는 계정

> 소켓은 root 와 `docker` 그룹에만 열려 있고 `dockerd` 는 root 로 돌며, 그룹에 없는 계정은 소켓 문턱에서 거절됩니다.

```bash
# 소켓의 소유자·그룹·권한을 본다
ls -l /var/run/docker.sock    # srw-rw---- 1 root docker 0 Nov 29 04:45 /var/run/docker.sock

# 데몬 프로세스의 실행 계정을 본다
#   ps -o user=,comm=   머리글 없이 계정과 명령 이름만 찍는다
#   ps -C               명령 이름이 같은 프로세스만 고른다
ps -o user=,comm= -C dockerd    # root     dockerd

# 그룹에 없는 계정으로 소켓에 요청한다
su - dg-test -c 'docker ps; echo "exit=$?"'
```

```bash
# 결과
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
exit=1
```

### 그룹 추가와 새 로그인

> `usermod -aG docker` 는 `/etc/group` 만 바꾸므로 새 로그인에서 `id` 에 `docker` 가 보여야 그 계정이 소켓에 닿습니다.[^relogin]

```bash
# 그룹에 넣고 멤버를 확인한다
#   usermod -aG   기존 보조 그룹을 지우지 않고 이 그룹을 덧붙인다
usermod -aG docker dg-test
getent group docker    # docker:x:104:simbohyeon,dg-test

# 새 로그인에서 그룹 목록을 본다
su - dg-test -c 'id'    # uid=1002(dg-test) gid=1002(dg-test) groups=1002(dg-test),104(docker)
```

### 호스트 root 파일 읽기 재현

> `-v /:/host` 로 호스트 `/` 를 마운트하고 `chroot` 하면 컨테이너 안 root 가 호스트 root 파일을 그대로 다룹니다.[^surface]

```bash
# docker 그룹 계정이 호스트 / 를 마운트해 호스트 root 로 일한다
#   run --rm   컨테이너가 끝나면 함께 지운다
#   -v /:/host 호스트의 / 를 컨테이너의 /host 로 마운트한다
#   chroot     /host 를 루트로 삼고 그 안에서 명령을 돌린다
# /etc/shadow 의 내용은 찍지 않고 소유자·권한·줄 수만 본다
su - dg-test -c 'docker run --rm -v /:/host alpine:3.20 \
  chroot /host sh -c "id -u; ls -l /etc/shadow; wc -l < /etc/shadow"'
```

```bash
# 결과
0
-rw-r----- 1 root shadow 824 Nov 29 07:50 /etc/shadow
31
```

같은 계정이 컨테이너 밖에서 읽으면 거절됩니다. 출력의 `0` 이 컨테이너 안 `id -u` 이고, 줄 수는 호스트의 계정 수에 따라 달라집니다.

```bash
# 같은 계정으로 컨테이너 없이 읽는다
su - dg-test -c 'cat /etc/shadow; echo "exit=$?"'
```

```bash
# 결과
cat: /etc/shadow: Permission denied
exit=1
```

쓰기도 같은 길로 됩니다. 아래는 root 홈에 빈 파일 하나를 만들었다가 지워 쓰기 권한만 확인합니다. `/etc/shadow` 변조와 `authorized_keys` 주입은 호스트를 망가뜨리므로 실행하지 않았습니다.

```bash
# 컨테이너에서 호스트 /root 에 빈 파일을 만들고 호스트에서 지운다
su - dg-test -c 'docker run --rm -v /:/host alpine:3.20 \
  chroot /host sh -c "touch /root/dg-proof; ls -l /root/dg-proof"'
ls -l /root/dg-proof
rm /root/dg-proof
```

```bash
# 결과
-rw-r--r-- 1 root root 0 Nov 29 07:50 /root/dg-proof
-rw-r--r-- 1 root root 0 Nov 29 07:50 /root/dg-proof
```

### 그룹 회수와 재로그인 확인

> `gpasswd -d` 는 `/etc/group` 에서 이름만 지우므로, 새 로그인은 막히지만 회수 전에 열린 세션은 그룹을 쥔 채 남습니다.[^gpasswd]

```bash
# 회수 전에 열어 둔 세션이 신호 파일을 기다렸다가 자기 그룹과 컨테이너 수를 찍는다
su - dg-test -c 'bash -c "while [ ! -e /tmp/dg-go ]; do sleep 0.2; done; id -Gn; docker ps -q | wc -l"' > /tmp/dg-old.out 2>&1 &
sleep 2

# 그룹에서 회수하고 멤버를 확인한다
#   gpasswd -d   그룹에서 사용자를 지운다
gpasswd -d dg-test docker
getent group docker    # docker:x:104:simbohyeon

# 새 로그인에서 막혔는지 본다
su - dg-test -c 'id -Gn; docker ps 2>&1 | head -1'
```

```bash
# 결과
Removing user dg-test from group docker
docker:x:104:simbohyeon
dg-test
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

```bash
# 회수 전에 열린 세션에 신호를 보내고 그 출력을 본다
touch /tmp/dg-go
wait
cat /tmp/dg-old.out
rm -f /tmp/dg-go /tmp/dg-old.out
```

```bash
# 결과
dg-test docker
0
```

옛 세션의 `id -Gn` 에 `docker` 가 남아 있고 `docker ps` 도 통했습니다(컨테이너 0개). 회수한 뒤에는 그 계정의 세션을 모두 끝내야 접근이 사라집니다.

### 허용 목록과 멤버 비교 감사

> `getent group docker` 의 멤버를 허용 목록과 `comm -13` 으로 맞대면 목록 밖의 이름만 남고, 남은 이름이 있으면 스크립트가 1 로 끝납니다.

```bash
# 허용 목록과 감사 스크립트를 만든다
#   comm -13   첫째 파일에만 있는 줄(1)과 둘 다 있는 줄(3)을 빼고 둘째 파일에만 있는 줄을 낸다
#   tee        화면에 찍으면서 extra.txt 에도 쓴다
mkdir -p /root/dg-audit && cd /root/dg-audit
printf 'simbohyeon\n' > allowed.txt
cat > audit.sh <<'EOS'
#!/bin/sh
# 허용 목록 밖의 docker 그룹 멤버 이름을 찍고, 있으면 1 로 끝난다
getent group docker | cut -d: -f4 | tr ',' '\n' | sed '/^$/d' | sort > now.txt
sort allowed.txt | comm -13 - now.txt | tee extra.txt
[ ! -s extra.txt ]
EOS
chmod +x audit.sh

# 허용된 멤버만 있을 때 돌린다
./audit.sh; echo "exit=$?"    # exit=0

# 허용 목록에 없는 계정을 그룹에 넣고 다시 돌린다
useradd -M -s /usr/sbin/nologin dg-extra
usermod -aG docker dg-extra
./audit.sh; echo "exit=$?"
```

```bash
# 결과
dg-extra
exit=1
```

종료 코드가 0 이 아니면 알려야 하므로 cron 에 `./audit.sh || <알림 명령>` 꼴로 걸면 변경 경보가 됩니다. 알림 명령(웹훅 등)은 외부로 나가는 호출이라 이 시트에서 실행하지 않았습니다.

`getent group docker` 의 멤버 칸에는 `docker` 를 기본 그룹으로 가진 계정이 나오지 않습니다. 같은 비교를 `getent passwd` 의 그룹 번호 칸으로도 해야 빠지지 않습니다.

```bash
# docker 를 기본 그룹(GID 104)으로 가진 계정을 만든다
useradd -M -s /usr/sbin/nologin -g docker dg-prim

# 그룹 멤버 칸에는 안 나오고, 감사 스크립트도 이 계정을 놓친다
getent group docker
./audit.sh; echo "exit=$?"

# 기본 그룹 번호로 찾는다
getent passwd | awk -F: '$4 == 104 {print $1}'

# 그룹 번호만 docker 로 낮춰 소켓에 닿는지 본다
#   setpriv --reuid --regid   계정과 기본 그룹을 이 값으로 바꿔 명령을 돌린다
#   --clear-groups            보조 그룹을 모두 비운다
HOME=/tmp setpriv --reuid=dg-prim --regid=docker --clear-groups docker ps; echo "exit=$?"
```

```bash
# 결과
docker:x:104:simbohyeon,dg-extra
dg-extra
exit=1
dg-prim
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
exit=0
```

### 실습 정리

> 만든 계정과 이미지와 작업 폴더를 지웁니다.

```bash
# 감사용 계정과 작업 폴더를 지운다
userdel dg-extra
userdel dg-prim
cd / && rm -rf /root/dg-audit

# 로그인 세션의 사용자 서비스를 끝내고 테스트 계정과 홈을 지운다
#   loginctl terminate-user   그 계정의 세션과 프로세스를 모두 끝낸다
loginctl terminate-user dg-test
sleep 1
userdel -r dg-test

# 이미지를 지우고 남은 것이 없는지 본다
docker rmi alpine:3.20 >/dev/null
getent group docker    # docker:x:104:simbohyeon
id dg-test             # id: 'dg-test': no such user
```



## 주의사항과 동작 원리

### 계정이 사용 중이라 userdel 이 실패함

> `su -` 로 로그인한 계정은 `systemd --user` 프로세스가 남아 `userdel` 이 "currently used by process" 로 실패하므로 `loginctl terminate-user` 로 먼저 끝냅니다.

```bash
# 로그인 세션을 거친 계정을 바로 지운다
userdel -r dg-test    # userdel: user dg-test is currently used by process 2238

# 세션을 끝낸 뒤 지운다
loginctl terminate-user dg-test; sleep 1
userdel -r dg-test
```

`su -` 는 PAM 세션을 열어 그 계정의 사용자 서비스 관리자를 띄우고, 그 프로세스가 계정을 쥐고 있습니다. 위 감사 예의 `setpriv` 는 PAM 세션을 열지 않아 같은 문제가 없었습니다.

### 허용 목록 감사의 사각

> 멤버 칸만 비교하면 `docker` 를 기본 그룹으로 가진 계정과 소켓의 그룹을 바꾼 경우를 놓칩니다.

기본 그룹 계정은 위 「허용 목록과 멤버 비교 감사」 에서 보았습니다. `dockerd` 는 `-G, --group` 옵션과 `daemon.json` 의 `group` 으로 소켓의 그룹을 바꿀 수 있습니다. 그래서 그룹 이름만 믿지 말고 `ls -l /var/run/docker.sock` 의 그룹을 함께 확인합니다.[^sock] 이 두 번째 경우는 설정을 바꿔 돌려 보지 않았고 공식 문서의 옵션 설명만 확인했습니다.

### 근본 대책은 소켓을 사람에게 열지 않는 것

> 그룹을 잘 관리해도 소켓 접근 자체가 root 권한이므로, 일반 사용자 권한으로 데몬을 돌리는 rootless 모드나 데몬이 없는 `podman` 으로 가는 것이 대책입니다.[^surface]

Docker 공식 문서는 데몬이 root 권한을 요구하지만 rootless 모드를 켜면 아니라고 적습니다.[^surface] 이 시트는 rootless 모드를 실행하지 않았으므로, 일반 사용자 매핑과 포트 제한은 아래 「관련 문서」 의 시트를 봅니다.



## 관련 문서

> 같은 폴더의 시트와 rootless 빌드 배경을 이어서 봅니다.

- [docker 참조 시트](./docker.md) — 이미지 반입 명령을 다루는 시트
- [podman 참조 시트](./podman.md) — 데몬 없이 일반 사용자 권한으로 컨테이너를 띄우는 시트
- [rootless 빌드의 조건](../../../../07_devops/docs/artifact/container/01-02.rootless%20%EB%B9%8C%EB%93%9C%EC%9D%98%20%EC%A1%B0%EA%B1%B4.md) — subuid·newuidmap 과 일반 사용자 빌드를 설명하는 노트



## 참고 자료

> 검증 환경과 공식 문서입니다.

- 검증 환경: OrbStack Ubuntu 26.04.1 LTS VM(aarch64), Docker Engine 29.1.3 (`docker 29.1.3-0ubuntu4.1`), passwd 1:4.17.4, getent(glibc 2.43)
- [Docker Engine security — Docker daemon attack surface](https://docs.docker.com/engine/security/)
- [Linux post-installation steps for Docker Engine](https://docs.docker.com/engine/install/linux-postinstall/)
- [dockerd CLI reference](https://docs.docker.com/reference/cli/dockerd/)

[^sock]: dockerd 문서에 "By default, a unix domain socket (or IPC socket) is created at /var/run/docker.sock, requiring either root permission, or docker group membership." 라고 적혀 있습니다. https://docs.docker.com/reference/cli/dockerd/ 소유자와 권한 `srw-rw---- root docker` 는 위 실측의 `ls -l` 출력입니다. 옵션 표에는 "-G, --group string  Group for the unix socket (default \"docker\")" 가 있습니다.
[^surface]: Docker 보안 문서에 "This daemon requires root privileges unless you opt-in to Rootless mode" 와 "only trusted users should be allowed to control your Docker daemon" 이 있습니다. 같은 절에 "you can start a container where the /host directory is the / directory on your host; and the container can alter your host filesystem without any restriction" 이 있습니다. https://docs.docker.com/engine/security/
[^warn]: 설치 후 단계 문서에 "The docker group grants root-level privileges to the user." 라는 경고가 있고 데몬 공격 표면 문서를 가리킵니다. https://docs.docker.com/engine/install/linux-postinstall/
[^relogin]: 같은 문서에 "Log out and log back in so that your group membership is re-evaluated." 가 있습니다. https://docs.docker.com/engine/install/linux-postinstall/ 회수 때 옛 세션이 그룹을 유지한 것은 위 실측에서 직접 확인했습니다.
[^gpasswd]: `gpasswd(1)` 에 "-d, --delete user  Remove the user from the named group." 가 있고, 이미 열린 세션의 그룹 목록을 바꾼다는 설명은 없습니다. 옛 세션이 `docker` 를 유지한 것은 위 실측의 `id -Gn` 출력입니다.
[^exit]: 이 시트의 실측에서 본 값입니다. `nobody` 계정이 소켓에 닿지 못해 `docker ps` 가 1 로 끝났습니다. 다른 실패 유형의 종료 코드는 확인하지 않았습니다.
