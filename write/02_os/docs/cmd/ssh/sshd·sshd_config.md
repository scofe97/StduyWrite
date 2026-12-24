---
title: sshd·sshd_config 참조 시트
tags: [linux, cheatsheet, ssh, sshd, sshd-config, server, reference]
status: draft
source:
  - OpenSSH 9.2p1 sshd(8)·sshd_config(5) (Debian 12 컨테이너의 `man` 원문, manpages.debian.org bookworm)
  - semanage-port(8) (manpages.debian.org bookworm) · RHEL 9 Securing networks (docs.redhat.com) · selinux-policy corenetwork.te.in (github.com/fedora-selinux)
  - ufw(8) (manpages.debian.org bookworm) · su(1) (manpages.debian.org bookworm) · Ubuntu 24.04 LTS Release Notes·Ubuntu Discourse (ubuntu.com)
  - OpenStack Nova Admin·Configuration Guide (docs.openstack.org/nova/latest) · Nova source (opendev.org/openstack/nova)
related:
  - ./ssh.md
  - ./ssh-keygen·ssh-copy-id·ssh-agent.md
  - ./scp·sftp.md
  - ../service/systemctl 함정·동작 원리.md
  - ../README.md
updated: 2026-12-24
---

# sshd·sshd_config 참조 시트

---

> 서버 쪽 `sshd` 의 설정을 검사하고, 자주 바꾸는 설정을 적용하고, 디버그 실행과 로그로 접속이 왜 거절됐는지 읽는 방법을 컨테이너에서 따라 치면 그대로 나오는 예제로 모았습니다.

## 개요

> `sshd` 는 서버에서 ssh 접속을 받는 데몬이고, 동작은 `sshd_config` 설정 파일이 정합니다.

`sshd` 는 Debian 12 의 `openssh-server` 1:9.2p1 패키지가 `/usr/sbin/sshd` 로 설치하는 외부 바이너리입니다. 출력은 `OpenSSH_9.2, OpenSSL 3.0.22` 로 답하는 컨테이너 `srv` 에서 받았고, 클라이언트는 `cli` 입니다. 이 컨테이너에는 systemd 가 없어 `/usr/sbin/sshd -D -e` 로 직접 띄웠습니다. 서비스 이름과 `ssh.socket` 은 [systemctl 함정·동작 원리](../service/systemctl%20함정·동작%20원리.md) 가 맡으므로 다루지 않습니다.[^sshd-D]

이 시트는 `ssh` 시트의 「실습 준비」 를 이어받습니다. 컨테이너 셋(`srv`·`jump`·`cli`)과 `srv` 의 sshd 가 이미 떠 있어야 하므로 [ssh 접속·config·포트 포워딩 참조 시트](./ssh.md) 의 준비 블록을 먼저 돌려 둡니다. 서버 쪽 인증 파일(`authorized_keys`)은 [ssh-keygen·ssh-copy-id·ssh-agent 참조 시트](./ssh-keygen·ssh-copy-id·ssh-agent.md) 가 다룹니다.



## 핵심 문법

> `sshd` 는 설정 파일을 `-t`·`-T` 로 검사하고, 바꾼 설정은 `SIGHUP` 으로 다시 읽히며, `-d` 로 한 접속을 디버그합니다.

```bash
# sshd 호출 형태 (잘못된 옵션을 주면 unknown option 줄과 판 줄 뒤에 나온다)
usage: sshd [-46DdeiqTtV] [-C connection_spec] [-c host_cert_file]
            [-E log_file] [-f config_file] [-g login_grace_time]
            [-h host_key_file] [-o option] [-p port] [-u len]

# 설정 파일의 문법을 검사한다 (설정 검사하기)
sshd -t

# 실제로 적용되는 설정을 전부 찍는다 (설정 검사하기)
sshd -T

# 접속 조건을 가정해 Match 가 적용된 설정을 찍는다 (조건별 설정 바꾸기)
sshd -T -C user=사용자,host=호스트,addr=주소

# 데몬에 설정을 다시 읽게 한다 (설정 적용하기)
kill -HUP $(cat /run/sshd.pid)

# 디버그 모드로 한 접속만 받는다 (디버그 실행하기)
sshd -d -p 포트
```

### sshd_config 에서 자주 바꾸는 키워드

> 설정 파일은 `키워드 값` 한 줄이 한 설정이고, 단일 값 키워드는 처음 읽힌 값이 이깁니다.

```bash
# sshd_config 의 키워드. 이 시트의 예가 쓰는 것만 옮겼다
#   Port                     sshd 가 접속을 받을 포트 번호. 기본은 22이며 여러 줄 적으면 모두 연다
#   PasswordAuthentication   비밀번호 인증을 허용할지. yes 또는 no
#   PermitRootLogin          root 로 로그인을 허용할지. yes·prohibit-password·no 등
#   PubkeyAuthentication     공개 키 인증을 허용할지
#   AllowUsers               이 목록에 있는 사용자만 로그인을 허용한다
#   Match                    조건(User·Address 등)이 맞는 접속에만 아래 줄들을 적용한다
#   LogLevel                 로그를 얼마나 자세히 남길지. 기본은 INFO
#   StrictModes              로그인 전에 사용자 파일의 권한과 소유자를 검사할지
```

`Port` 는 단일 값 키워드와 달리 여러 줄 선언을 허용합니다. 나열한 모든 포트에서 동시에 접속을 받습니다.[^port]



## 종료 코드

> `sshd` 의 man 에는 종료 코드 절이 없어 실측한 값만 싣습니다.[^no-exit]

```bash
# sshd -t   0   설정에 문제가 없다
#           255 설정 파일에 틀린 줄이 있거나, 권한 분리 디렉터리(/run/sshd)가 없다
#           1   호스트 키가 없거나 읽을 수 없다

# 문제가 없으면 아무것도 찍지 않고 0 으로 끝난다
sshd -t; echo $?    # 0
```

틀린 설정이 255 로 끝나는 예는 「틀린 설정 읽기」 에 있습니다.



## 유스케이스

> 예는 앞 예가 만든 상태를 이어 쓰므로 위에서 아래로 차례로 돌립니다.

### 실습 준비

> 서버 쪽 명령은 `srv` 의 root 셸에서, 접속은 `cli` 의 `appuser` 셸에서 돌립니다. `cli` 에는 호스트 키 자동 수락 설정만 더합니다.

별도로 만드는 파일은 없고, 「틀린 설정 읽기」 부터 `/etc/ssh/sshd_config.d/` 에 설정 조각을 만들었다가 지웁니다.

```bash
# 호스트 터미널에서 서버(srv)의 root 셸과 클라이언트(cli)의 appuser 셸을 따로 연다
docker exec -it srv bash
docker exec -it -u appuser cli bash

# 새 호스트 키는 묻지 않고 받는 설정을 둔다
# ssh 시트의 config 예와 같은 줄이라 두 번 들어가도 같은 값이다
#   accept-new   처음 보는 호스트 키는 받고, 바뀐 키는 거부한다
mkdir -p ~/.ssh
printf 'Host *\n  StrictHostKeyChecking accept-new\n' >> ~/.ssh/config

# 권한이 넓으면 ssh 가 config 를 읽지 않는다
chmod 600 ~/.ssh/config

# srv 의 호스트 키를 미리 받아 둔다. 이후 접속은 cli 의 appuser 셸에서 돌린다
ssh srv true
```

### 설정 검사하기

> `sshd -t` 는 설정이 맞는지만 확인하고, `sshd -T` 는 파일 여러 개를 합친 결과를 한 줄씩 찍습니다.

```bash
# srv 에서 설정 문법을 검사한다
#   -t   설정과 호스트 키만 검사하고 끝낸다
sshd -t; echo $?    # 0

# 적용된 설정 중 이 시트가 다루는 것만 본다
#   -T   적용될 설정 전체를 찍는다
#   grep -E   확장 정규식으로 찾는다
sshd -T \
  | grep -E '^(port|passwordauthentication|permitrootlogin|pubkeyauthentication|strictmodes|authorizedkeysfile) '
```

```bash
port 22
permitrootlogin without-password
pubkeyauthentication yes
passwordauthentication no
strictmodes yes
authorizedkeysfile .ssh/authorized_keys .ssh/authorized_keys2
```

`sshd -T` 는 설정에 쓰지 않은 키워드의 기본값도 찍으므로 `PermitRootLogin` 이 없어도 `without-password` 가 나옵니다. man 은 이 값을 `prohibit-password` 의 옛 이름이라고 적습니다.[^root]

### 틀린 설정 읽기

> 설정 조각에 틀린 줄이 있으면 `sshd -t` 가 파일과 줄 번호를 알려 주고 255 로 끝납니다.

```bash
# 키워드 이름을 틀리게 쓴 조각을 만들고 검사한다
echo 'PasswordAuthentications no' > /etc/ssh/sshd_config.d/20-bad.conf
sshd -t; echo $?
```

```bash
/etc/ssh/sshd_config.d/20-bad.conf: line 1: Bad configuration option: PasswordAuthentications
/etc/ssh/sshd_config.d/20-bad.conf: terminating, 1 bad configuration options
255
```

```bash
# 값을 틀리게 쓴 조각도 같다
echo 'PermitRootLogin maybe' > /etc/ssh/sshd_config.d/20-bad.conf
sshd -t; echo $?

# 틀린 조각은 지운다
rm /etc/ssh/sshd_config.d/20-bad.conf
```

```bash
/etc/ssh/sshd_config.d/20-bad.conf line 1: unsupported option "maybe".
255
```

그래서 설정을 적용하기 전에 `sshd -t` 를 먼저 돌려 틀린 줄이 없는지 확인합니다.

### 설정 적용하기

> 설정 조각을 만들고 `SIGHUP` 을 보내면 데몬이 설정을 다시 읽고, 로그에 그 사실이 남습니다.

```bash
# 설정 조각을 만든다. /etc/ssh/sshd_config.d/ 의 *.conf 가 sshd_config 에 포함된다
echo 'MaxAuthTries 3' > /etc/ssh/sshd_config.d/20-tries.conf

# 문법을 검사한 뒤 데몬에 다시 읽게 한다
# /run/sshd.pid 는 데몬이 자기 PID 를 적어 둔 파일이다
sshd -t && kill -HUP $(cat /run/sshd.pid)

# 로그에서 다시 읽었는지, 값이 바뀌었는지 확인한다
grep 'Received SIGHUP' /var/log/sshd.log | tail -1    # Received SIGHUP; restarting.
#   grep -i   대소문자를 가리지 않는다
sshd -T | grep -i '^maxauthtries'    # maxauthtries 3

# 조각을 지우고 되돌린다
rm /etc/ssh/sshd_config.d/20-tries.conf
kill -HUP $(cat /run/sshd.pid)
```

systemd 서버에서는 `kill` 대신 `systemctl reload ssh` 를 씁니다. 이 컨테이너에는 systemd 가 없어 실측하지 않았습니다.

### 비밀번호 인증 거절 확인하기

> `PasswordAuthentication no` 이면 서버가 허용하는 인증 방법이 공개 키뿐이라, 공개 키를 내지 않는 접속은 `Permission denied (publickey)` 로 거절됩니다.

실습 준비가 `PasswordAuthentication no` 를 `/etc/ssh/sshd_config.d/10-lab.conf` 에 넣어 두었으므로 설정은 이미 적용되어 있습니다.

```bash
# cli 에서 공개 키 인증을 끄고 접속한다
#   ssh -o PubkeyAuthentication=no   공개 키 인증을 시도하지 않는다
#   ssh -o BatchMode=yes             비밀번호 등을 묻지 않고 실패한다
ssh -o PubkeyAuthentication=no -o BatchMode=yes srv true; echo $?
```

```bash
appuser@srv: Permission denied (publickey).
255
```

### root 로그인 막기

> `PermitRootLogin no` 를 적용하면 공개 키가 맞는 root 계정도 거절되고, 로그에 거절한 주소가 남습니다.

```bash
# srv 에서 root 의 authorized_keys 에 appuser 의 첫 키를 복사해 root 키 로그인을 가능하게 만든다
#   install -d   디렉터리를 만든다
#   install -m   권한을 정한다
install -d -m 700 /root/.ssh
head -1 /home/appuser/.ssh/authorized_keys > /root/.ssh/authorized_keys
chmod 600 /root/.ssh/authorized_keys

# cli 에서 root 로 접속한다. 기본값(prohibit-password)은 키 로그인을 허용한다
ssh -o BatchMode=yes root@srv id -un; echo $?    # root / 0
```

```bash
# srv 에서 root 로그인을 막고 적용한다
echo 'PermitRootLogin no' > /etc/ssh/sshd_config.d/20-root.conf
sshd -t && kill -HUP $(cat /run/sshd.pid)
sshd -T | grep -i '^permitrootlogin'    # permitrootlogin no

# cli 에서 같은 접속을 다시 시도한다
ssh -o BatchMode=yes root@srv id -un; echo $?    # root@srv: Permission denied (publickey). / 255
```

```bash
# srv 에서 거절 로그를 읽는다
tail -4 /var/log/sshd.log
```

```bash
Server listening on :: port 22.
ROOT LOGIN REFUSED FROM 192.0.2.20 port 54618
ROOT LOGIN REFUSED FROM 192.0.2.20 port 54618 [preauth]
Connection closed by authenticating user root 192.0.2.20 port 54618 [preauth]
```

```bash
# 원래대로 되돌린다
rm /etc/ssh/sshd_config.d/20-root.conf
kill -HUP $(cat /run/sshd.pid)
rm -rf /root/.ssh
```

클라이언트에는 이유가 없이 `Permission denied (publickey)` 만 보이고, 이유는 서버 로그에 있습니다.

### 접속 사용자 제한하기

> `AllowUsers` 에 이름이 없는 사용자는 공개 키가 맞아도 로그인되지 않습니다.

```bash
# srv 에서 appuser 가 아닌 사용자만 허용한다
echo 'AllowUsers nobody' > /etc/ssh/sshd_config.d/20-allow.conf
sshd -t && kill -HUP $(cat /run/sshd.pid)
sshd -T | grep -i '^allowusers'    # allowusers nobody

# cli 에서 접속한다
ssh -o BatchMode=yes srv hostname; echo $?    # appuser@srv: Permission denied (publickey). / 255
```

```bash
# srv 에서 거절 로그를 읽는다
tail -3 /var/log/sshd.log
```

```bash
Server listening on :: port 22.
User appuser from 192.0.2.20 not allowed because not listed in AllowUsers
Connection closed by invalid user appuser 192.0.2.20 port 59962 [preauth]
```

```bash
# appuser 를 허용하도록 바꾸면 다시 접속된다
echo 'AllowUsers appuser' > /etc/ssh/sshd_config.d/20-allow.conf
sshd -t && kill -HUP $(cat /run/sshd.pid)

# cli 에서 접속한다
ssh -o BatchMode=yes srv hostname; echo $?    # srv / 0

# 조각을 지우고 되돌린다
rm /etc/ssh/sshd_config.d/20-allow.conf
kill -HUP $(cat /run/sshd.pid)
```

### 조건별 설정 바꾸기

> `Match` 아래 줄은 조건이 맞는 접속에만 적용되고, `sshd -T -C` 로 접속 조건을 가정해 결과를 확인합니다.

```bash
# cli(192.0.2.20)에서 오는 접속에만 TCP 포워딩과 X11 포워딩을 끈다
printf '%s\n' \
  'Match Address 192.0.2.20' \
  '  AllowTcpForwarding no' \
  '  X11Forwarding no' \
  > /etc/ssh/sshd_config.d/30-match.conf
sshd -t; echo $?    # 0

# 조건 없이 설정을 찍으면 Match 는 적용되지 않는다
sshd -T | grep -E '^(allowtcpforwarding|x11forwarding)'
```

```bash
x11forwarding yes
allowtcpforwarding yes
```

```bash
# 접속 조건을 가정해 찍는다
#   -C   접속 조건. user·host·addr 를 쉼표로 이어 준다
sshd -T -C user=appuser,host=cli,addr=192.0.2.20 \
  | grep -E '^(allowtcpforwarding|x11forwarding)'
```

```bash
x11forwarding no
allowtcpforwarding no
```

```bash
# 다른 주소에서 오는 접속은 Match 에 걸리지 않는다
sshd -T -C user=appuser,host=jump,addr=192.0.2.30 \
  | grep -E '^(allowtcpforwarding|x11forwarding)'
```

```bash
x11forwarding yes
allowtcpforwarding yes
```

```bash
# 조각을 지우고 되돌린다
rm /etc/ssh/sshd_config.d/30-match.conf
kill -HUP $(cat /run/sshd.pid)
```

### 디버그 실행하기

> `sshd -d` 는 다른 포트에서 접속 하나만 받으며 그 과정을 표준 오류로 모두 찍고 끝납니다.

```bash
# srv 에서 2200 번 포트에 디버그 sshd 를 띄우고 로그를 파일로 모은다
#   -d   디버그 모드. 접속 하나만 처리하고 데몬이 되지 않는다
#   -p   받을 포트. 실제 sshd 와 겹치지 않게 다른 포트를 쓴다
/usr/sbin/sshd -d -p 2200 2> /tmp/dbg.log &

# cli 에서 그 포트로 접속한다
#   ssh -p   접속할 포트
ssh -p 2200 -o BatchMode=yes srv hostname; echo $?
```

```bash
Environment:
  USER=appuser
  LOGNAME=appuser
  HOME=/home/appuser
  PATH=/usr/local/bin:/usr/bin:/bin:/usr/games
  SHELL=/bin/bash
  MOTD_SHOWN=pam
  SSH_CLIENT=192.0.2.20 48688 2200
  SSH_CONNECTION=192.0.2.20 48688 192.0.2.10 2200
srv
0
```

디버그 모드의 서버는 세션 환경 변수 줄(`Environment:`)을 접속한 클라이언트의 화면에도 보냅니다. 포트 번호는 실행마다 다릅니다.

```bash
# 인증 흐름만 골라 읽는다
#   grep -n   줄 번호를 붙인다
#   cut -c    가져올 문자 위치
grep -nE 'Server listening|userauth-request|Accepted|Postponed' /tmp/dbg.log \
  | cut -c1-150
```

```bash
11:Server listening on 0.0.0.0 port 2200.
13:Server listening on :: port 2200.
44:debug1: userauth-request for user appuser service ssh-connection method none [preauth]
49:debug1: userauth-request for user appuser service ssh-connection method publickey [preauth]
57:Accepted key ED25519 SHA256:GV//FQkwXzjOl7NC6M5Kpc70rfWw6cOWytBddPHzzIk found at /home/appuser/.ssh/authorized_keys:1
59:Postponed publickey for appuser from 192.0.2.20 port 48688 ssh2 [preauth]
60:debug1: userauth-request for user appuser service ssh-connection method publickey-hostbound-v00@openssh.com [preauth]
67:Accepted key ED25519 SHA256:GV//FQkwXzjOl7NC6M5Kpc70rfWw6cOWytBddPHzzIk found at /home/appuser/.ssh/authorized_keys:1
71:Accepted publickey for appuser from 192.0.2.20 port 48688 ssh2: ED25519 SHA256:GV//FQkwXzjOl7NC6M5Kpc70rfWw6cOWytBddPHzzIk
```

줄 번호·포트·지문은 실행마다 다르고, 전체 로그는 이 접속에서 100줄이 넘어 위처럼 줄여 적었습니다. `Accepted key ... found at ...authorized_keys:1` 은 서버가 `authorized_keys` 몇째 줄의 키와 맞췄는지 알려 줍니다.

### 서버 로그 읽기

> 기본 로그 수준(`INFO`)은 성공한 접속과 거절한 접속의 줄만 남기고, 어느 키를 냈는지는 `VERBOSE` 에서 나옵니다.

```bash
# srv 에서 로그 수준을 올리고 적용한다
echo 'LogLevel VERBOSE' > /etc/ssh/sshd_config.d/20-log.conf
sshd -t && kill -HUP $(cat /run/sshd.pid)

# cli 에서 접속한 뒤 srv 에서 마지막 로그를 본다
ssh -o BatchMode=yes srv true
tail -6 /var/log/sshd.log | cut -c1-200
```

```bash
Accepted key ED25519 SHA256:GV//FQkwXzjOl7NC6M5Kpc70rfWw6cOWytBddPHzzIk found at /home/appuser/.ssh/authorized_keys:1
Accepted publickey for appuser from 192.0.2.20 port 50936 ssh2: ED25519 SHA256:GV//FQkwXzjOl7NC6M5Kpc70rfWw6cOWytBddPHzzIk
User child is on pid 5347
Starting session: command for appuser from 192.0.2.20 port 50936 id 0
Received disconnect from 192.0.2.20 port 50936:11: disconnected by user
Disconnected from user appuser 192.0.2.20 port 50936
```

```bash
# VERBOSE 조각을 지우고 기본 수준으로 되돌린다
rm /etc/ssh/sshd_config.d/20-log.conf
kill -HUP $(cat /run/sshd.pid)
```

```bash
# 서버에 등록하지 않은 키와 없는 사용자로 접속해 본다. cli 에서 돌린다
#   ssh -i                      쓸 개인 키 파일
#   ssh -o IdentitiesOnly=yes   -i 로 준 키만 쓴다
ssh \
  -i ~/.ssh/id_stray \
  -o IdentitiesOnly=yes \
  -o BatchMode=yes \
  srv true
ssh -o BatchMode=yes nouser@srv true

# srv 에서 거절 줄을 본다
tail -4 /var/log/sshd.log
```

```bash
Server listening on :: port 22.
Connection closed by authenticating user appuser 192.0.2.20 port 43658 [preauth]
Invalid user nouser from 192.0.2.20 port 43662
Connection closed by invalid user nouser 192.0.2.20 port 43662 [preauth]
```

등록하지 않은 키의 거절은 `Connection closed by authenticating user` 한 줄뿐이고 이유는 적히지 않습니다. 없는 사용자는 `Invalid user` 가 먼저 나옵니다.

### SSH 포트 변경하기 (새 포트 병행 전환)

> 새 포트를 22번과 함께 열어 검증한 뒤 22번을 닫으면 원격 접속이 끊기는 사고를 막을 수 있습니다.

이 절차는 systemd·방화벽·SELinux 가 있는 실제 호스트 기준입니다. 이 컨테이너 실습 환경에는 해당 구성이 없어 공식 문서로 명령을 대조했고 출력은 싣지 않았습니다.

#### 1. 새 포트 병행 선언과 문법 검사

설정 파일을 고치기 전에 `Include` 줄 유무와 기존 `Port` 줄의 위치를 먼저 확인합니다. 단일 값 키워드는 먼저 읽힌 값이 이기지만(「설정 조각의 우선순위」) `Port` 는 여러 파일에 걸쳐 누적됩니다.[^port]

`/etc/ssh/sshd_config` 에서 `#Port 22` 가 주석인 채 조각에 `Port 2222` 만 넣으면 22번이 곧바로 닫힙니다. 전환 기간에는 원본을 백업한 뒤 `Port 22` 와 `Port 2222` 를 함께 선언하고 `sshd -t`·`sshd -T` 로 확인합니다.

```bash
# [대상 서버, root] Include 줄 유무와 기존 Port 줄을 먼저 확인한다
#   grep -r   하위 디렉터리까지 재귀 검색한다
grep -n '^Include' /etc/ssh/sshd_config
grep -rnE '^\s*Port\b' /etc/ssh/sshd_config /etc/ssh/sshd_config.d/ 2>/dev/null

# 되돌릴 때 쓸 원본 설정을 백업한다
cp -a /etc/ssh/sshd_config /etc/ssh/sshd_config.bak
```

`Include` 결과가 비어 있으면(RHEL·Rocky 8 등) `sshd_config.d/` 대신 본문에 직접 적습니다. `Port` 검색 결과가 비어 있으면 기본 22번만 쓰는 상태입니다. 주석 해제된 `Port` 줄이 나왔다면 그 파일과 포트를 기록해 두고 5단계에서 `Port 22` 를 함께 정리합니다.

```bash
# [대상 서버, root] Include 줄이 있을 때: 조각 파일에 22번과 2222번을 함께 선언한다
printf '%s\n' 'Port 22' 'Port 2222' > /etc/ssh/sshd_config.d/99-port.conf

# 문법을 검사하고 적용될 포트 목록에 22 와 2222 가 모두 있는지 확인한다
sshd -t && sshd -T | grep '^port '
```

```bash
# [대상 서버, root] Include 줄이 비어 있을 때(RHEL·Rocky 8 등): 본문에 직접 적는다
# 파일 끝에 활성 Match 블록이 있다면 그 위에 적어야 sshd -t 를 통과한다
printf '\n%s\n%s\n' 'Port 22' 'Port 2222' >> /etc/ssh/sshd_config

# 문법을 검사하고 적용될 포트 목록에 22 와 2222 가 모두 있는지 확인한다
sshd -t && sshd -T | grep '^port '
```

#### 2. 방화벽과 SELinux 선반영

`sshd` 를 리로드하기 전에 방화벽과 SELinux 를 먼저 엽니다. RHEL·Rocky 계열의 SELinux 정책은 기본으로 TCP 22번만 `ssh_port_t` 타입으로 허용합니다.[^selinux-corenet]

`ssh_port_t` 에 새 포트를 등록하지 않으면 기본 SELinux 정책이 비표준 포트 사용을 막습니다.[^selinux-port] 방화벽과 SELinux 명령 옵션은 [firewall-cmd 참조 시트](../net/firewall-cmd.md)와 [semanage·restorecon·setsebool 참조 시트](../security/semanage%C2%B7restorecon%C2%B7setsebool.md)에 있습니다.

```bash
# [대상 서버, root] firewalld 를 쓰는 호스트(RHEL·Rocky 계열)에서 2222/tcp 를 영구 허용한다
#   --permanent   영구 규칙에 저장한다 (--reload 뒤에 현재 규칙에 반영)
#   --add-port    허용할 포트와 프로토콜을 더한다
firewall-cmd --permanent --add-port=2222/tcp && firewall-cmd --reload

# ufw 를 쓰는 호스트(Ubuntu·Debian 계열)라면 아래처럼 연다
ufw allow 2222/tcp

# SELinux Enforcing 환경(RHEL·Rocky 계열)에서 ssh_port_t 에 2222/tcp 를 등록한다
#   -a   포트 규칙을 추가한다
#   -t   할당할 SELinux 포트 타입을 정한다
#   -p   프로토콜(tcp 또는 udp)을 정한다
semanage port \
  -a \
  -t ssh_port_t \
  -p tcp \
  2222

# ssh_port_t 목록에 2222 가 등록됐는지 확인한다
#   -l   등록된 포트 타입 목록을 출력한다
semanage port -l | grep ssh_port_t
```

#### 3. 리로드와 새 포트 검증

작업 중인 기존 22번 SSH 세션은 검증이 끝날 때까지 닫지 않습니다. 배포판마다 서비스 이름이 `sshd`(RHEL·Rocky)와 `ssh`(Debian 계열)로 다릅니다.

Ubuntu 22.10 이상에서 `ssh.socket` 이 활성이면 `reload` 로 포트가 바뀌지 않습니다.[^ubuntu-socket] Ubuntu 24.04 이상은 `daemon-reload` 와 `ssh.socket` 재시작으로 generator 가 새 포트를 반영합니다. Ubuntu 22.10~23.10 은 `ssh.socket.d/addresses.conf` 를 함께 고친 뒤 재시작합니다.[^ubuntu-socket]

`ssh`·`sshd` 별칭과 `ssh.socket` 기본 동작은 [systemctl 함정·동작 원리](../service/systemctl%20함정·동작%20원리.md)에 있습니다. 반영 뒤 [ss 참조 시트](../net/ss.md)의 `ss -tlnp` 로 두 포트가 모두 열렸는지 보고 새 터미널에서 접속을 시험합니다.

```bash
# [대상 서버, root] 소켓 활성화 여부를 먼저 확인한다 (active 면 아래 소켓 블록을 실행한다)
systemctl is-active ssh.socket
```

```bash
# [대상 서버, root] RHEL·Rocky 계열 (ssh.socket 비활성)
systemctl reload sshd
```

```bash
# [대상 서버, root] Debian·Ubuntu 전통 데몬 (ssh.socket 비활성)
systemctl reload ssh
```

```bash
# [대상 서버, root] Ubuntu 24.04 이상 ssh.socket 활성 환경
#   daemon-reload   systemd generator 를 다시 돌려 sshd_config 의 Port 를 ssh.socket 에 반영한다
systemctl daemon-reload && systemctl restart ssh.socket
```

```bash
# [대상 서버, root] 22번과 2222번이 모두 LISTEN 상태인지 확인한다
#   -tlnp   듣는(l) TCP(t) 소켓을 숫자 포트(n)와 프로세스(p)로 표시한다
#   ssh.socket 활성 환경은 프로세스가 systemd 로 보여 포트 번호로 거른다
ss -tlnp | grep -E ':(22|2222) '
```

```bash
# [내 PC, 새 터미널] 기존 22번 세션을 둔 채 2222번 접속을 검증한다
ssh -p 2222 사용자@호스트 hostname
```

새 터미널에서 2222번 접속이 실패하면 기존 22번 세션에서 설정을 되돌립니다.

```bash
# [대상 서버, root] 2222번 접속 실패 시 조각을 지우고 백업을 복원한 뒤 리로드한다
rm -f /etc/ssh/sshd_config.d/99-port.conf
cp -a /etc/ssh/sshd_config.bak /etc/ssh/sshd_config
sshd -t && systemctl reload sshd

# Debian 계열 전통 데몬은 systemctl reload ssh, ssh.socket 활성 환경은 아래로 되돌린다
# systemctl daemon-reload && systemctl restart ssh.socket
```

#### 4. 클라이언트와 자동화 설정 전환

개인 접속용 `~/.ssh/config` 의 대상 `Host` 블록에 `Port 2222` 를 반영합니다. `Host` 별칭과 우선순위 문법은 [ssh 접속·config·포트 포워딩 참조 시트](./ssh.md#config-로-접속-이름-만들기)에 있습니다.

배포·배치·모니터링 도구와 컴퓨트 노드 간 내부 SSH 클라이언트(「OpenStack Nova 와 SSH 포트」)도 22번을 닫기 전에 새 포트로 바꿉니다.

```bash
# [내 PC, 새 터미널] ~/.ssh/config 에 반영된 최종 포트를 접속 없이 확인한다
#   ssh -G   Host·Match 를 평가한 최종 설정을 출력한다
ssh -G 호스트별칭 | grep -E '^(hostname|port|user) '
```

#### 5. 22번 제거와 방화벽 회수

모든 사용자와 자동화 소비처가 새 포트로 넘어간 뒤에만 22번을 닫습니다. `/etc/ssh/sshd_config` 본문이나 다른 조각에 주석 해제된 `Port 22` 가 남으면 22번이 계속 열립니다.

먼저 조각 파일과 본문에서 `Port 22` 를 빼고 문법 검사·적용 포트 확인·리로드까지 한 묶음으로 실행합니다. 1단계 `grep` 에서 다른 조각에 `Port 22` 가 있었다면 그 줄도 함께 주석 처리합니다.

```bash
# [대상 서버, root] 병행 조각을 백업한 뒤 2222번만 남기고 본문의 Port 22 를 주석 처리한다
# Debian 계열 전통 데몬은 마지막 줄을 systemctl reload ssh 로 바꾼다
cp -a /etc/ssh/sshd_config.d/99-port.conf /root/99-port.conf.bak \
  && printf '%s\n' 'Port 2222' > /etc/ssh/sshd_config.d/99-port.conf \
  && sed -i -E 's/^([[:space:]]*[Pp][Oo][Rr][Tt][[:space:]]+22([[:space:]]|$))/#\1/' /etc/ssh/sshd_config \
  && sshd -t \
  && sshd -T | grep '^port ' \
  && systemctl reload sshd
```

```bash
# [대상 서버, root] Include 가 없는 RHEL·Rocky 8 은 본문의 Port 22 만 주석 처리하고 리로드한다
sed -i -E 's/^([[:space:]]*[Pp][Oo][Rr][Tt][[:space:]]+22([[:space:]]|$))/#\1/' /etc/ssh/sshd_config \
  && sshd -t \
  && sshd -T | grep '^port ' \
  && systemctl reload sshd
```

```bash
# [대상 서버, root] Ubuntu ssh.socket 활성 환경은 아래로 소켓 포트를 갱신한다
# (22.10~23.10 은 ssh.socket.d/addresses.conf 의 22번 ListenStream= 도 제거한다)
systemctl daemon-reload && systemctl restart ssh.socket
```

```bash
# [대상 서버, root] 22번이 내려가고 2222번만 LISTEN 상태인지 확인한다
ss -tlnp | grep -E ':(22|2222) '
```

새 터미널에서 2222 접속이 성공한 뒤에만 아래 방화벽 22번 삭제를 진행합니다. 접속이 실패하면 방화벽을 건드리지 말고 기존 세션에서 백업한 조각과 본문을 복원해 되돌립니다.

```bash
# [내 PC, 새 터미널] 22번 제거 뒤에도 2222번 접속이 되는지 확인한다
ssh -p 2222 사용자@호스트 hostname
```

```bash
# [대상 서버, root] 2222번 접속이 실패하면 백업한 조각과 본문을 복원하고 리로드한다
# Include 가 없는 RHEL·Rocky 8 은 두 번째 줄(본문 복원)부터 실행한다
cp -a /root/99-port.conf.bak /etc/ssh/sshd_config.d/99-port.conf
cp -a /etc/ssh/sshd_config.bak /etc/ssh/sshd_config
sshd -t && systemctl reload sshd

# Debian 계열 전통 데몬은 systemctl reload ssh, ssh.socket 활성 환경은 아래로 되돌린다
# systemctl daemon-reload && systemctl restart ssh.socket
```

새 터미널의 2222 접속이 확인되면 사용하는 방화벽에 맞는 블록 하나만 실행해 22번을 닫습니다.

```bash
# [대상 서버, root] firewalld 에서 22번을 닫는다 (RHEL·Rocky 계열)
# firewall-cmd --list-all 로 ssh 서비스인지 22/tcp 포트인지 확인하고 해당 항목을 지운다
firewall-cmd --permanent --remove-service=ssh && firewall-cmd --reload
```

```bash
# [대상 서버, root] ufw 에서 22번을 닫는다 (Ubuntu·Debian 계열)
# ufw status numbered 로 규칙 이름을 먼저 확인한다
ufw delete allow 22/tcp
```

### 실습 정리

> 「주의사항과 동작 원리」 의 예도 srv·jump 의 설정을 건드리므로 그 절까지 마친 뒤 돌립니다. 컨테이너와 네트워크는 `ssh` 시트의 「실습 정리」 가 지웁니다.

```bash
# srv 에서 이 시트가 만든 파일을 지운다
rm -f /tmp/dbg.log /etc/ssh/sshd_config.d/2*.conf /etc/ssh/sshd_config.d/3*.conf
kill -HUP $(cat /run/sshd.pid)
```



## 주의사항과 동작 원리

### 설정 조각의 우선순위

> `sshd_config` 맨 위가 `/etc/ssh/sshd_config.d/*.conf` 를 포함하므로, 같은 단일 값 키워드를 파일 끝에 덧붙여도 조각의 값이 이깁니다.

```bash
# 조각이 no 로 정한 값을 sshd_config 끝에서 yes 로 덮으려 한다
echo 'PasswordAuthentication yes' >> /etc/ssh/sshd_config
sshd -T | grep -i '^passwordauthentication'    # passwordauthentication no

# 덧붙인 줄을 지운다
#   sed -i   파일을 제자리에서 고친다
sed -i '$d' /etc/ssh/sshd_config
```

```bash
# 포함 줄의 위치를 확인한다
grep -n '^Include' /etc/ssh/sshd_config    # 12:Include /etc/ssh/sshd_config.d/*.conf
```

처음 읽힌 값을 쓰는 규칙은 `ssh_config` 와 같습니다. 설정이 먹지 않으면 `sshd -T` 로 최종 값을 먼저 확인하고, 값을 정한 파일은 `/etc/ssh/sshd_config.d/` 를 먼저 봅니다.[^first]

### 권한 분리 디렉터리가 없을 때

> `/run/sshd` 가 없으면 `sshd -t` 가 설정은 멀쩡한데도 255 로 끝납니다.

```bash
# jump 에서 디렉터리를 지우고 검사한다. 호스트 터미널에서 돌린다
docker exec jump bash -c 'rmdir /run/sshd; sshd -t; echo $?'    # Missing privilege separation directory: /run/sshd / 255

# 다시 만들면 통과한다
docker exec jump bash -c '
  install -d -m 755 /run/sshd
  sshd -t; echo $?'    # 0
```

이 디렉터리가 없는 컨테이너에서는 직접 만들어야 하고, 이 실습의 준비 블록이 `install -d -m 755 /run/sshd` 를 하는 이유입니다.

### 거절 이유의 위치

> 거절의 모든 이유는 클라이언트에 `Permission denied (publickey)` 한 줄로 합쳐지고, 이유는 서버 로그에만 있습니다.

`PermitRootLogin`·`AllowUsers`·`StrictModes` 위반이 모두 같은 메시지였으므로, 서버 로그가 없으면 `ssh -v` 로 낸 키를 보고 설정을 하나씩 확인합니다. `StrictModes` 위반의 로그는 [ssh-keygen·ssh-copy-id·ssh-agent 참조 시트](./ssh-keygen·ssh-copy-id·ssh-agent.md) 의 「서버의 .ssh 권한」 에 있습니다.

### OpenStack Nova 와 SSH 포트

> OpenStack `nova-compute` 는 `resize` 와 `cold migration` 에 `nova` 계정 SSH(기본 22번)를 씁니다. 컴퓨트 노드 `sshd` 포트만 바꾸면 두 작업이 접속 실패로 깨집니다.

OpenStack Compute(`nova-compute`)는 `resize` 와 `cold migration` 때 컴퓨트 노드 사이에서 디스크를 옮깁니다. 기본 전송 방식은 `remote_filesystem_transport = ssh` 입니다.[^nova-transport] 이때 `nova` 계정이 키 기반 `ssh`·`scp` 로 원격 명령과 파일 복사를 수행합니다.[^nova-ssh]

`nova.conf` 에는 이 전송에 쓸 SSH 포트를 따로 지정하는 옵션이 없습니다. `nova-compute` 는 포트 옵션 없이 시스템의 `ssh`·`scp` 를 직접 호출합니다. 접속 포트는 `/var/lib/nova/.ssh/config` 나 `/etc/ssh/ssh_config` 를 따릅니다.[^nova-src]

`sshd` 포트를 바꿀 때 관리자 `~/.ssh/config` 만 고치면 `/var/lib/nova/.ssh/config` 가 누락됩니다. 22번과 새 포트를 병행하는 동안에는 22번으로 조용히 성공하므로 누락을 놓치기 쉽습니다. 22번을 닫은 뒤에야 `resize` 와 `cold migration` 이 SSH 접속 실패로 깨집니다. Nova 로그에는 `ProcessExecutionError` 가 남습니다.[^nova-migration]

22번을 회수하기 전에 `/var/lib/nova/.ssh/config` 에 새 포트를 넣고 `nova` 계정으로 접속을 검증합니다. `nova` 계정은 로그인 셸이 없을 수 있어 root 권한으로 셸을 지정해 실행합니다.[^su-shell] OpenStack 컴퓨트 노드가 없는 환경이라 공식 문서 기준으로 적었고 출력은 싣지 않았습니다.

```bash
# /var/lib/nova/.ssh/config 에 컴퓨트 노드 대상 새 포트를 추가한다
# Host 패턴은 컴퓨트 노드 호스트명이나 마이그레이션 대역에 맞춘다 (예: 192.0.2.*)
cat << 'EOF' >> /var/lib/nova/.ssh/config
Host 192.0.2.*
    Port 2222
EOF

# 소유자와 권한을 맞춘다 (권한이 넓으면 ssh 가 config 를 거부한다)
chown nova:nova /var/lib/nova/.ssh/config
chmod 600 /var/lib/nova/.ssh/config

# 22번을 닫기 전에 nova 계정으로 적용 포트와 비대화형 접속을 검증한다
#   su -s /bin/bash - nova   로그인 셸이 없는 서비스 계정에도 root 는 -s 로 셸을 지정해 전환한다
su -s /bin/bash - nova -c 'ssh -G 192.0.2.10 | grep -E "^(hostname|port|user) "'
su -s /bin/bash - nova -c 'ssh -o BatchMode=yes 192.0.2.10 true'
```



## 관련 문서

> 서버 설정이 닿는 클라이언트 쪽 명령과 서비스 관리를 이어서 볼 수 있습니다.

- [리눅스 명령어 시트](../README.md) — 다른 명령 시트 목록
- [ssh 접속·config·포트 포워딩 참조 시트](./ssh.md) — 이 시트가 이어받는 「실습 준비」 와 클라이언트 쪽 `ssh_config`
- [ssh-keygen·ssh-copy-id·ssh-agent 참조 시트](./ssh-keygen·ssh-copy-id·ssh-agent.md) — 서버가 읽는 `authorized_keys` 를 만드는 방법
- [scp·sftp 참조 시트](./scp·sftp.md) — 서버의 `Subsystem sftp` 를 쓰는 파일 전송
- [systemctl 함정·동작 원리](../service/systemctl%20함정·동작%20원리.md) — ssh 서비스 이름과 `ssh.socket`
- [TLS 는 키를 어떻게 안전하게 나누는가 — 핸드셰이크·세션 인증·HTTPS·SSH](../../../book/ostep_operating-systems-three-easy-pieces/45-02.TLS%20는%20키를%20어떻게%20안전하게%20나누는가%20—%20핸드셰이크·세션%20인증·HTTPS·SSH.md) — 호스트 키와 사용자 인증이 하는 일



## 참고 자료

> 검증 환경, 공식 문서, 각주 정의입니다.

- OpenSSH 9.2p1(`openssh-server` 1:9.2p1-2+deb12u10)의 `sshd` 사용법·`man sshd`·`man sshd_config` 원문 — Debian 12 컨테이너 셋에서 2026-11-14 확인
- [sshd(8)](https://manpages.debian.org/bookworm/openssh-server/sshd.8.en.html) · [sshd_config(5)](https://manpages.debian.org/bookworm/openssh-server/sshd_config.5.en.html) — 데몬 옵션과 `Port`·`Include` 키워드 원문
- [semanage-port(8)](https://manpages.debian.org/bookworm/policycoreutils-python-utils/semanage-port.8.en.html) · [RHEL 9 Securing networks](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/securing_networks/assembly_using-secure-communications-between-two-systems-with-openssh_securing-networks#making-openssh-more-secure_assembly_using-secure-communications-between-two-systems-with-openssh) · [selinux-policy corenetwork.te.in](https://github.com/fedora-selinux/selinux-policy/blob/c9s/policy/modules/kernel/corenetwork.te.in) — `ssh_port_t` 기본 포트와 비표준 포트 등록 원문
- [ufw(8)](https://manpages.debian.org/bookworm/ufw/ufw.8.en.html) · [su(1)](https://manpages.debian.org/bookworm/util-linux/su.1.en.html) — `ufw` 포트 규칙 문법과 `su --shell` 동작
- [Ubuntu 24.04 LTS Release Notes (OpenSSH)](https://documentation.ubuntu.com/release-notes/24.04/#openssh) · [Ubuntu Discourse `ssh.socket` 공지](https://discourse.ubuntu.com/t/sshd-now-uses-socket-based-activation-ubuntu-22-10-and-later/30189) · [systemd.generator(7)](https://www.freedesktop.org/software/systemd/man/latest/systemd.generator.html) — Ubuntu 소켓 활성화와 `daemon-reload` 동작
- [OpenStack Nova SSH 구성](https://docs.openstack.org/nova/latest/admin/ssh-configuration.html) · [인스턴스 이전](https://docs.openstack.org/nova/latest/admin/migration.html) · [libvirt 전송 설정](https://docs.openstack.org/nova/latest/configuration/config.html#libvirt.remote_filesystem_transport) · [Nova `utils.py`](https://opendev.org/openstack/nova/src/branch/master/nova/utils.py) · [Nova `remotefs.py`](https://opendev.org/openstack/nova/src/branch/master/nova/virt/libvirt/volume/remotefs.py) — `resize`·`cold migration` 의 SSH 전송

[^sshd-D]: sshd(8) — "-D When this option is specified, sshd will not detach and does not become a daemon. This allows easy monitoring of sshd." "-e Write debug logs to standard error instead of the system log." <https://manpages.debian.org/bookworm/openssh-server/sshd.8.en.html>
[^no-exit]: sshd(8) 의 man 에는 종료 코드 절이 없습니다. 아래 값은 컨테이너에서 해당 호출을 돌려 `echo $?` 로 읽은 것입니다.
[^root]: sshd_config(5) — "The default is prohibit-password." "If this option is set to prohibit-password (or its deprecated alias, without-password), password and keyboard-interactive authentication are disabled for root." 이 판의 `sshd -T` 는 이 값을 `without-password` 로 찍습니다. <https://manpages.debian.org/bookworm/openssh-server/sshd_config.5.en.html>
[^first]: sshd_config(5) — "For each keyword, the first obtained value will be used." "Include the specified configuration file(s)." <https://manpages.debian.org/bookworm/openssh-server/sshd_config.5.en.html>
[^port]: sshd_config(5) `Port` — "Specifies the port number that sshd(8) listens on. The default is 22. Multiple options of this type are permitted. See also ListenAddress." <https://manpages.debian.org/bookworm/openssh-server/sshd_config.5.en.html#Port>
[^selinux-corenet]: fedora-selinux/selinux-policy (`c9s` 브랜치) `policy/modules/kernel/corenetwork.te.in` — `network_port(ssh, tcp,22,s0)` 로 `ssh_port_t` 의 기본 포트를 TCP 22번 하나로 정의합니다. <https://github.com/fedora-selinux/selinux-policy/blob/c9s/policy/modules/kernel/corenetwork.te.in>
[^selinux-port]: semanage-port(8) — "semanage port controls the port number to port type definitions." EXAMPLE: "Allow sshd to listen on tcp port 8991: # semanage port -a -t ssh_port_t -p tcp 8991" <https://manpages.debian.org/bookworm/policycoreutils-python-utils/semanage-port.8.en.html> · RHEL 9 Securing networks, Making OpenSSH more secure (Non-default port) — "You also have to update the default SELinux policy to allow the use of a non-default port. To do so, use the semanage tool from the policycoreutils-python-utils package: # semanage port -a -t ssh_port_t -p tcp <port-number>" <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/securing_networks/assembly_using-secure-communications-between-two-systems-with-openssh_securing-networks#making-openssh-more-secure_assembly_using-secure-communications-between-two-systems-with-openssh>
[^ubuntu-socket]: Ubuntu 24.04 LTS Release Notes (OpenSSH) — "Since Ubuntu 22.10, openssh-server is configured to use systemd socket activation by default. In Ubuntu 24.04 LTS, the implementation changed so that settings from /etc/ssh/sshd_config (and snippets from /etc/ssh/sshd_config.d/) are read by a systemd generator to configure the ssh.socket unit accordingly." <https://documentation.ubuntu.com/release-notes/24.04/#openssh> · Ubuntu Discourse 공식 공지 — "In Ubuntu 22.10, Ubuntu 23.04, and Ubuntu 23.10, on upgrade users who had configured Port settings or a ListenAddress setting in /etc/ssh/sshd_config will find these settings migrated to /etc/systemd/system/ssh.socket.d/addresses.conf." <https://discourse.ubuntu.com/t/sshd-now-uses-socket-based-activation-ubuntu-22-10-and-later/30189> · systemd.generator(7) — "After installing new generators or updating the configuration, systemctl daemon-reload may be executed. This will delete the previous configuration created by generators, re-run all generators, and cause systemd to reload units from disk." <https://www.freedesktop.org/software/systemd/man/latest/systemd.generator.html>
[^nova-transport]: OpenStack Nova Configuration Reference — `[libvirt] remote_filesystem_transport` (Default: `ssh`, Valid Values: `ssh`, `rsync`): "libvirt's transport method for remote file operations." <https://docs.openstack.org/nova/latest/configuration/config.html#libvirt.remote_filesystem_transport>
[^nova-ssh]: OpenStack Nova Admin Guide, Configure SSH between compute nodes — "If you are resizing or migrating an instance between hypervisors, you might encounter an SSH (Permission denied) error. Ensure that each node is configured with SSH key authentication so that the Compute service can use SSH to move disks to other nodes." `/var/lib/nova/.ssh/` 에 키와 `config` 를 둡니다. <https://docs.openstack.org/nova/latest/admin/ssh-configuration.html>
[^nova-src]: OpenStack Nova 소스 — `nova/utils.py` 의 `ssh_execute()` 는 `ssh_cmd = ['ssh', '-o', 'BatchMode=yes']` 로, `nova/virt/libvirt/volume/remotefs.py` 의 `SshDriver.copy_file()` 은 `args = ['scp']`(`-C`·`-r`)로 포트 옵션 없이 직접 호출하므로 접속 포트는 OpenSSH 클라이언트 설정(`/var/lib/nova/.ssh/config`·`/etc/ssh/ssh_config`)을 따릅니다. <https://opendev.org/openstack/nova/src/branch/master/nova/utils.py> · <https://opendev.org/openstack/nova/src/branch/master/nova/virt/libvirt/volume/remotefs.py>
[^nova-migration]: OpenStack Nova Admin Guide, Migrate instances — "The migration operation, which is also known as the cold migration operation ... functions similarly to the resize operation ... If you are using SSH tunneling, you must ensure that each node is configured with SSH key authentication so that the Compute service can use SSH to move disks to other nodes." SSH 구성 오류 시 `ProcessExecutionError` 로 실패합니다. <https://docs.openstack.org/nova/latest/admin/migration.html>
[^su-shell]: su(1) `--shell` — "If the target user has a restricted shell (i.e., not listed in /etc/shells), the --shell option and the SHELL environment variables are ignored unless the calling user is root." <https://manpages.debian.org/bookworm/util-linux/su.1.en.html>
