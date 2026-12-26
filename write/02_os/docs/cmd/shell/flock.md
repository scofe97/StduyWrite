---
title: flock 참조 시트
tags: [linux, cheatsheet, flock, lock, shell, cron, cli, reference]
status: draft
source:
  - util-linux flock(1) (OrbStack Ubuntu 26.04 VM `util-linux 2.41.3`, Debian 13 컨테이너 `util-linux 2.41.5`, util-linux v2.41 `flock.1.adoc`·`flock.c`)
  - Linux man-pages 6.9.1 flock(2) (https://man7.org/linux/man-pages/man2/flock.2.html)
  - 《Learning Modern Linux》 3장 "Shells and Scripting"(Michael Hausenblas, O'Reilly, 2022)의 `flock -n` 예
related:
  - ../README.md
  - ./crontab.md
  - ./timeout.md
  - ../../../book/learning-modern-linux/03-03.bash%20는%20조용히%20실패하므로%20시끄럽게%20만들어야%20한다.md
updated: "2026-12-26"
---

# flock 참조 시트

---

> 같은 락 파일을 쓰는 프로세스를 하나만 돌게 하는 `flock` 사용법과 커널 동작 원리를 따라 치면 나오는 예제로 모았습니다.

## 개요

> `flock` 은 락 파일에 커널 락을 걸고 락을 쥔 동안만 명령을 돌립니다.

`util-linux`(Linux 기본 시스템 관리 도구 묶음 패키지)가 제공하는 **외부 바이너리**(`/usr/bin/flock`)입니다. 외부 바이너리는 셸 내장 명령이 아니라 파일시스템에 독립 실행 파일로 놓인 프로그램입니다.

macOS(26.6.2 실측)에는 기본 탑재되지 않습니다. 기존 유스케이스는 OrbStack Ubuntu 26.04 VM(`util-linux 2.41.3`)에서 실측했습니다. 추가 종료 코드와 동작 원리 예제는 OrbStack Docker Debian 13 컨테이너(`util-linux 2.41.5`)에서 확인했습니다. 락을 못 잡았을 때 기본 동작은 기다림입니다.[^flock-man]



## 핵심 문법

> 락 파일이나 파일 디스크립터 번호를 정하고 락 충돌 시 기다릴지 포기할지를 옵션으로 고릅니다.

**파일 디스크립터(FD)**는 프로세스가 열어 둔 파일을 커널이 식별하기 위해 붙이는 정수 번호입니다. 표준 입력(`0`), 표준 출력(`1`), 표준 오류(`2`) 뒤의 번호(`3` 이상)를 락 용도로 지정합니다.

`exec N>` 으로 현재 셸 프로세스의 `N` 번 FD 에 락 파일을 열어 둡니다. 백그라운드 자식이 FD 를 물려받아 락이 남는 문제를 피하려면 명령 뒤에 `9>&-`(그 명령에서만 FD 9를 닫는 표기)를 붙입니다.

```bash
# 호출 형태 (flock --help 의 Usage)
flock [options] <file>|<directory> <command> [<argument>...]
flock [options] <file>|<directory> -c <command>
flock [options] <file descriptor number>

# 락이 풀릴 때까지 기다린 뒤 명령을 돌린다 (락이 잡혀 있을 때의 옵션 차이)
flock 락파일 명령

# 정한 초만 기다리고 실패한다
flock -w 초 락파일 명령

# 기다리지 않고 즉시 실패한다
flock -n 락파일 명령

# 실패했을 때의 종료 코드를 바꾼다
flock -n -E 코드 락파일 명령

# 단발 스크립트 첫머리에서 중복 실행을 막는다 (스크립트 안에서 중복 실행 막기)
exec 200> 락파일
flock -n 200 || exit 1

# 서브셸 블록이 끝날 때 FD 를 자동으로 닫는다 (FD 수명과 자식 프로세스 상속)
( flock -n 9 || exit 1; 명령 ) 9> 락파일

# 서브셸 안에서 백그라운드 자식의 FD 9 상속만 끊는다 (FD 수명과 자식 프로세스 상속)
( flock -n 9 || exit 1; 명령 9>&- & ) 9> 락파일

# 자식 명령을 실행하기 전에 락 FD 를 닫는다 (FD 수명과 자식 프로세스 상속)
flock -o 락파일 명령

# 읽기용 공유 락, 명시 해제, 셸 문자열, 비포크 실행 (공유 락과 실행 제어 핵심 옵션)
flock -s 락파일 명령
flock -u 9
flock 락파일 -c '명령1 | 명령2'
flock -F 락파일 명령
```



## 종료 코드

> 명령이 돌았으면 그 명령의 종료 코드를 돌려줍니다. 락 충돌이나 실행 실패 때는 `flock` 이 따로 정한 코드를 냅니다.[^flock-exit]

인자 오류나 명령 실행 실패가 나면 `flock` 은 C 시스템 헤더 `sysexits.h` 의 코드(`64`~`78`)를 돌려줍니다. 아래 오류 예제는 Debian 13 컨테이너 실측입니다.

```bash
# 0              락 획득 성공 (명령 형태면 명령이 0 으로 끝난 경우)
# (명령의 코드)  명령이 돌았으면 자식 명령의 종료 코드를 그대로 반환
# 1              -n 이나 -w 가 락을 못 잡고 실패한 경우 (-E 0~255 로 변경)
# 64             EX_USAGE: 인자 부족, 잘못된 옵션, -F 와 -o 동시 지정
# 66·71·73       파일 열기 실패(66), 시스템 오류(71), 쓰기·공간 오류(73)
# 69             EX_UNAVAILABLE: 지정한 명령을 실행하지 못한 경우

# 호환되지 않는 옵션을 함께 준 경우 (64)
# 옵션 검사 단계에서 실패하므로 락 파일을 만들지 않는다
flock -F -o cmd-lab.lock true; echo $?
# flock: the --no-fork and --close options are incompatible
# 64
```

없는 명령의 실행 불가(`69`) 재현은 「실습 준비」 뒤 「락이 잡혀 있을 때의 옵션 차이」에 있습니다.



## 유스케이스

> 예제는 위에서 아래로 따라 치게 배치했고, 뒤 예제는 앞에서 푼 옵션만 씁니다.

### 실습 준비

> 아래 블록을 Linux 셸에 한 번 붙여 넣으면 이 시트의 예제가 쓰는 폴더와 도우미 함수가 생깁니다.

OrbStack 의 Linux VM 에서 실행합니다. 정리할 것은 `~/cmd-lab/flock` 폴더와 `/tmp` 의 락 파일 하나입니다.

```bash
mkdir -p ~/cmd-lab/flock && cd ~/cmd-lab/flock

# hold N: 락 파일을 N초 쥔 프로세스를 뒤에서 띄운다
# 0.3초는 뒤에서 뜬 프로세스가 락을 쥘 때까지 기다리는 여유다
hold() { flock cmd-lab.lock sleep "$1" & sleep 0.3; }

# time 이 찍는 형식을 걸린 초 한 줄로 줄인다
TIMEFORMAT='%1R초'
```

### 락이 잡혀 있을 때의 옵션 차이

> 락이 잡혀 있으면 옵션 없는 `flock` 은 풀릴 때까지 기다리고, `-w` 는 정한 초만 기다리고, `-n` 은 한 번도 기다리지 않습니다.

주기 배치처럼 다음 회차가 곧 돌아오면 `-n` 으로 겹친 회차를 건너뜁니다. 짧은 경합만 흡수하고 싶으면 `-w 초` 로 대기 상한을 둡니다. 옵션 없는 기본 대기는 작업이 밀릴 때 대기 프로세스가 끝없이 쌓이므로 cron 주기 작업에는 쓰지 않습니다.

`-n` 은 잠시 기다리다 포기하는 옵션이 아니라 기다림 자체를 하지 않습니다. 아래는 `hold 5` 로 5초짜리 락을 잡아 둔 채 각 옵션을 걸어 본 결과입니다.[^flock-nw]

```bash
# 옵션 없이 건다. 락이 풀릴 때까지 기다렸다가 명령을 돌린다
hold 5; time flock cmd-lab.lock echo got-lock; echo "exit=$?"; wait
# got-lock / 4.7초 / exit=0

# -w 는 정한 초만 기다리고 실패한다
#   -w   락을 못 잡으면 이 초 안에서 기다리다 실패한다 (--timeout). 소수도 받는다
hold 5; time flock -w 2 cmd-lab.lock echo got-lock; echo "exit=$?"; wait
# 2.0초 / exit=1

# -n 은 기다리지 않고 바로 실패한다
#   -n   기다리지 않고 실패한다 (--nonblock)
hold 5; time flock -n cmd-lab.lock echo got-lock; echo "exit=$?"; wait
# 0.0초 / exit=1

# -w 0 은 -n 과 같은 뜻이다
hold 5; time flock -w 0 cmd-lab.lock echo got-lock; echo "exit=$?"; wait
# 0.0초 / exit=1

# 락을 못 잡았을 때의 종료 코드를 바꾼다
#   -E   락을 못 잡았을 때의 종료 코드 (--conflict-exit-code). 기본은 1
hold 5; time flock -n -E 99 cmd-lab.lock echo got-lock; echo "exit=$?"; wait
# 0.0초 / exit=99

# 없는 명령을 주면 락 충돌(1)이 아니라 실행 불가(69)로 끝난다
flock cmd-lab.lock nonexistent-cmd; echo "exit=$?"
# flock: failed to execute nonexistent-cmd: No such file or directory
# exit=69
```

첫 줄의 4.7초는 `hold` 가 락을 잡은 뒤 0.3초를 보낸 값이라 5초에서 그만큼 줄었습니다.

### 스크립트 안에서 중복 실행 막기

> 스크립트 첫머리에서 락을 걸면 같은 스크립트를 두 번 띄울 때 뒤에 온 쪽만 메시지를 남기고 끝납니다.

한 번 실행하고 곧바로 끝나는 단발 스크립트는 `exec 200>` 방식이 단순합니다. 장기 실행 셸에는 「FD 수명과 자식 프로세스 상속」의 서브셸 패턴을 씁니다. 백그라운드 자식을 띄우면 서브셸만으로는 부족하므로 자식 명령에 `9>&-` 를 붙이거나 `flock -o` 를 씁니다.

락 파일은 일부러 `/tmp` 에 둡니다. 스크립트가 끝나면 그 스크립트가 잡은 락도 함께 풀립니다.

```bash
# 200 번 FD 로 락 파일을 열고 그 번호에 락을 건다
# 못 잡으면 메시지를 남기고 종료 코드 1 로 끝난다
cat > backup.sh << 'EOF'
#!/usr/bin/env bash
exec 200> /tmp/cmd-lab-backup.lock
flock -n 200 || { echo "이미 다른 백업 작업이 실행 중입니다." >&2; exit 1; }
sleep 3
echo "백업 끝"
EOF
chmod +x backup.sh
```

```bash
# 첫 실행이 락을 쥔 동안 두 번째를 띄운다
./backup.sh & sleep 0.5; ./backup.sh; echo "exit=$?"; wait
# 이미 다른 백업 작업이 실행 중입니다. / exit=1 / 백업 끝

# 첫 실행이 끝나면 락도 풀려서 다시 돌 수 있다
./backup.sh; echo "exit=$?"
# 백업 끝 / exit=0
```

### 주기 실행이 겹칠 때

> 3초 걸리는 작업을 1초마다 띄우면 `-n` 은 겹친 회차를 버리고, 옵션 없는 `flock` 은 회차마다 늦어지는 줄을 세웁니다.

cron 처럼 같은 작업을 주기로 띄우는 쪽을 흉내 낸 함수입니다. 작업이 간격보다 길면 기다리는 프로세스가 회차마다 하나씩 쌓입니다.

```bash
# run5 [flock 옵션]: 3초 작업을 락 아래에서 1초 간격으로 5번 띄운다
# 회차마다 끝난 시각이나 포기한 시각을 찍고 5번째 직후 flock 수를 센다
# 인자 없이 부르면 옵션 없이 건다
run5() {
  local t0=$SECONDS n
  for n in 1 2 3 4 5; do
    # $1 을 일부러 따옴표 없이 쓴다
    # 빈 인자일 때 "" 가 파일명으로 넘어가면 옵션 없는 호출이 깨진다
    ( flock $1 cmd-lab.lock sleep 3 \
        && echo "t=$((SECONDS - t0)) 회차 $n 끝" \
        || echo "t=$((SECONDS - t0)) 회차 $n 포기" ) &
    sleep 1
  done
  # pgrep -c -x flock 은 호스트 전체에서 이름이 flock 인 프로세스를 센다
  # 다른 작업의 flock 이 없는 격리 실습 환경 기준 값이다
  echo "t=$((SECONDS - t0)) flock 프로세스 $(pgrep -c -x flock)개"
  wait
}

run5 -n
```

```bash
# 결과
t=1 회차 2 포기
t=2 회차 3 포기
t=3 회차 1 끝
t=4 회차 5 포기
t=5 flock 프로세스 1개
t=6 회차 4 끝
```

```bash
run5
```

```bash
# 결과
t=3 회차 1 끝
t=5 flock 프로세스 4개
t=6 회차 2 끝
t=9 회차 3 끝
t=12 회차 4 끝
t=15 회차 5 끝
```

`-n` 은 1·4회차만 돌고 나머지 셋을 버립니다. 옵션 없는 쪽은 5회차를 모두 돌지만 끝나는 시각이 3초씩 밀립니다. `t=5` 의 프로세스 넷은 락을 보유한 하나와 기다리는 셋입니다.

실제 `crontab` 에 등록할 때는 `flock` 명령, 락 파일, 실행 스크립트를 모두 절대 경로로 적습니다. cron 의 작업 디렉터리와 `PATH` 는 터미널과 다르므로 상대 경로 락 파일을 쓰면 수동 실행과 다른 파일을 잠글 수 있습니다.

```bash
# crontab -e 에 넣는 한 줄 (셸에 직접 입력하지 않는다)
# Debian 13 컨테이너 cron 실측: 75초 작업을 매분 등록하면 2회차 진입이 차단된다
* * * * * /usr/bin/flock -n /tmp/myjob.lock /절대/경로/job.sh
```

### 실습 정리

```bash
cd ~ && rm -rf ~/cmd-lab/flock /tmp/cmd-lab-backup.lock
unset -f hold run5
unset TIMEFORMAT
```



## 주의사항과 동작 원리

> `flock` 은 커널 권고 락과 FD 수명에 묶여 있어 일반 파일 입출력, 자식 상속, 락 파일 삭제에서 흔한 운영 장애가 생깁니다.

### 권고 락의 한계

> `flock(2)` 는 권고 락이라 `flock` 을 거치지 않는 일반 프로세스의 파일 읽기와 쓰기를 막지 못합니다.

**권고 락(advisory lock)**은 모든 참여 프로세스가 스스로 락을 확인하기로 약속할 때만 효력이 있습니다. 커널은 일반 `read` 나 `write` 시점에 `flock(2)` 락을 검사하지 않습니다. 쓰기 권한만 있으면 다른 프로세스가 잠긴 파일을 덮어쓸 수 있습니다.[^flock-syscall]

```bash
# 앞 절의 실습 정리를 거쳤거나 이 절부터 바로 시작할 때 실습 폴더를 만든다
mkdir -p ~/cmd-lab/flock && cd ~/cmd-lab/flock

# Debian 13 컨테이너 실측: 배타 락이 걸린 파일에 일반 리다이렉션으로 쓰기
flock app.lock sleep 2 &
sleep 0.2

# flock 을 쓰지 않는 프로세스는 락을 무시하고 그대로 덮어쓴다
echo "bypass-write" > app.lock; echo "write-exit=$?"
# write-exit=0

cat app.lock; wait
# bypass-write
```

데이터 파일 자체에 락을 걸어도 일반 쓰기 도구는 막지 못합니다. 같은 자원을 다루는 모든 스크립트가 합의한 전용 `.lock` 파일을 두고 그 락 안에서만 작업해야 합니다.

### FD 수명과 자식 프로세스 상속

> 락은 열린 FD 가 모두 닫힐 때 풀립니다. 장기 셸의 `exec` 나 백그라운드 자식이 FD 를 물려받으면 락이 남습니다.

장기 실행 셸이나 백그라운드 자식을 띄우는 스크립트에서는 `exec 9>` 를 피합니다. FD `9` 가 열려 있으면 후속 `flock -n` 이 계속 `exit 1` 로 실패합니다. 장기 셸은 서브셸 `( ... ) 9> app.lock` 으로 수명을 묶습니다. 백그라운드 자식은 `9>&-`(그 명령에서만 FD 9를 닫는 표기)나 `flock -o` 로 상속을 끊습니다.
![FD 수명과 자식 상속에 따른 락 해제 경로 비교](_assets/flock.fd-lifetime-inheritance.svg)

시작 요청은 스크립트가 `app.lock` 을 열어 배타 락(`LOCK_EX`)을 획득하는 시점입니다.

1. 위험 경로 (`A1~A3`): `exec 9>` 나 일반 실행 뒤에 띄운 백그라운드 자식(`sleep &`)이 FD `9` 를 물려받습니다(`A1`). 부모 셸이 끝나도 자식의 FD `9` 가 열려 있어 자식이 닫을 때까지 `LOCK_EX` 가 풀리지 않습니다(`A2`). 후속 `flock -n` 은 계속 `exit 1` 로 실패합니다(`A3`).
2. 안전 경로 (`B1~B3`): 서브셸의 `9>&-` 나 명령형 `flock -o` 로 자식 FD 상속을 차단합니다(`B1`). 블록이나 `flock` 명령이 끝나면 마지막 락 FD 가 닫혀 `LOCK_EX` 가 즉시 풀립니다(`B2`). 이어 들어온 `flock -n` 은 정상적으로 `exit 0` 으로 락을 얻습니다(`B3`).

`flock(2)` 에서 충돌 판정은 파일의 **inode**(파일시스템이 파일마다 붙이는 고유 번호) 단위입니다. 락 소유는 커널의 **open file description**(`open()` 한 번에 생기는 열림 상태) 단위입니다. `fork(2)` 나 `dup(2)` 로 복제된 FD 는 같은 열림 상태를 가리켜 락을 공유합니다. 복제된 FD 가 하나라도 열려 있으면 락이 유지됩니다.[^flock-syscall]

```bash
# Debian 13 컨테이너 실측: 장기 셸의 exec 9> 는 작업 뒤에도 FD 9 를 붙든다
bash -c '
  exec 9> app.lock
  flock -n 9 || exit 1
  echo "work-done"
  sleep 2
' &
p=$!; sleep 0.3

# /proc/<pid>/fd 로 어느 프로세스가 락 FD 를 쥐고 있는지 확인한다
ls -l /proc/$p/fd/9
# l-wx------ 1 root root 64 ... /proc/17/fd/9 -> /root/cmd-lab/flock/app.lock

# 작업이 끝나고 sleep 중인 동안 후속 락 시도가 실패한다
flock -n app.lock echo "reacquired"; echo "during-loop-exit=$?"; wait
# during-loop-exit=1

# 서브셸로 범위를 묶으면 블록 종료 시 FD 9 가 닫혀 락이 바로 풀린다
bash -c '
  ( flock -n 9 || exit 1; echo "work-done" ) 9> app.lock
  sleep 2
' &
sleep 0.3
flock -n app.lock echo "reacquired"; echo "after-subshell-exit=$?"; wait
# reacquired / after-subshell-exit=0
```

서브셸이나 `flock` 명령 안에서 백그라운드 자식을 띄우면 자식이 FD 를 물려받습니다. 이때는 명령 형태에서 `-o`(`--close`)를 붙이거나 서브셸 안 백그라운드 명령에 `9>&-` 를 붙여 상속을 끊습니다.[^flock-opts]

```bash
# Debian 13 컨테이너 실측: -o 없이 백그라운드 자식을 띄우면 락이 남는다
flock inherit.lock bash -c 'sleep 2 &'
sleep 0.2
flock -n inherit.lock echo "got-after-no-o"; echo "no-o-exit=$?"; sleep 2.2
# no-o-exit=1

# -o 는 자식 명령 실행 직전에 락 FD 를 닫아 백그라운드 상속을 막는다
#   -o   명령을 실행하기 전에 락 FD 를 닫는다 (--close)
flock -o close.lock bash -c 'sleep 2 &'
sleep 0.2
flock -n close.lock echo "got-after-o"; echo "with-o-exit=$?"; sleep 2.2
# got-after-o / with-o-exit=0

# 서브셸 형태에서는 백그라운드 명령에 9>&- 를 붙여 FD 9 만 닫는다
( flock -n 9 || exit 1; sleep 2 9>&- & ) 9> safe.lock
sleep 0.2
flock -n safe.lock echo "safe-got-lock"; echo "safe-exit=$?"; sleep 2.2
# safe-got-lock / safe-exit=0
```

### 락 파일 삭제와 inode 교체 함정

> `flock(2)` 는 파일 경로가 아니라 열린 파일의 inode 단위로 충돌을 판정합니다. 작업 끝에 락 파일을 지우면 중복 실행이 뚫립니다.

작업이 끝나도 `rm app.lock` 으로 락 파일을 지우지 않습니다. 락 파일은 빈 파일 그대로 남겨 두어야 다음 프로세스가 같은 inode 에서 락을 다툽니다.
![락 파일 삭제 시 inode 교체와 중복 실행 흐름](_assets/flock.unlink-inode-trap.svg)

시작 요청은 프로세스 A 가 `app.lock` 을 열어 배타 락을 요청하는 시점입니다.

1. 프로세스 A 가 `open("app.lock")` 으로 기존 `inode #101` 을 열고 `flock(LOCK_EX)` 로 배타 락을 획득합니다.
2. 정리 루틴이 `rm app.lock` 을 실행하면 디렉터리 항목만 삭제됩니다. 프로세스 A 가 열어 둔 FD 는 `inode #101` 을 그대로 가리킵니다.
3. 프로세스 B 가 `open("app.lock", O_CREAT)`(없으면 생성)를 호출하면 같은 경로에 새 `inode #202` 가 생깁니다. `#101` 과 다른 파일이므로 B 도 즉시 `LOCK_EX` 를 얻습니다.
4. 이 시점에 A(`#101`)와 B(`#202`)가 동시에 실행되어 중복 차단 보장이 무너집니다.

```bash
# Debian 13 컨테이너 실측: 락 파일 삭제 시 새 inode 로 중복 진입
( flock -n 9 || exit 1; sleep 2 ) 9> trap.lock &
p=$!; sleep 0.2

# A 가 잡은 원래 inode 번호를 확인한다
stat -c "before-rm inode=%i" trap.lock
# before-rm inode=8727084

# 디렉터리 항목을 지워도 A 의 FD 9 는 (deleted) 상태로 원래 inode 를 유지한다
rm trap.lock
ls -l /proc/$p/fd/9
# l-wx------ 1 root root 64 ... /proc/14/fd/9 -> /root/cmd-lab/flock/trap.lock (deleted)

# B 는 같은 경로에 새 inode 를 만들어 A 와 동시에 락을 잡는다
flock -n trap.lock stat -c "B-locked inode=%i" trap.lock
echo "B-exit=$?"; wait
# B-locked inode=8727085 / B-exit=0
```

`trap` 으로 종료 시 락 파일을 지워도 위와 같은 함정이 생깁니다. `/run/lock` 이나 `/tmp` 아래 빈 락 파일은 용량이 0바이트이므로 지우지 않고 재사용합니다.

### 공유 락과 실행 제어 핵심 옵션

> 기본 배타 락(`-x`) 외에 공유 락(`-s`), 명시 해제(`-u`), 셸 문자열 실행(`-c`), 비포크 실행(`-F`)을 목적에 맞게 고릅니다.

읽기 작업 여럿을 동시에 돌리면서 쓰기만 막고 싶으면 `-s`(`--shared`)를 씁니다. 쓰기 작업은 기본값인 `-x`(`--exclusive`, `-e` 별칭)로 단독 점유합니다. 단, 공유 락을 배타 락으로 바꾸는 전환은 원자적이지 않아 기존 락 해제와 새 락 획득 사이에 다른 프로세스가 끼어들 수 있습니다.[^flock-syscall]

`-u`(`--unlock`)는 FD 가 닫히기 전에 락을 명시적으로 풉니다. 보통은 프로세스나 서브셸이 끝날 때 자동 해제됩니다. 락이 필요 없는 후속 구간을 앞 작업과 분리할 때만 씁니다.

`-c`(`--command`)는 단일 문자열을 `$SHELL -c` 로 넘겨 파이프나 리다이렉션이 든 명령을 실행합니다. `-F`(`--no-fork`)는 `fork()` 없이 `flock` 프로세스를 대상 명령으로 바꿉니다(`execvp`). 불필요한 부모 `flock` 프로세스가 남지 않습니다. 대신 락을 유지할 부모가 사라지므로 `-F` 와 `-o` 는 함께 쓸 수 없고 동시 지정 시 종료 코드 `64` 로 실패합니다.[^flock-opts]

```bash
# Debian 13 컨테이너 실측: 공유 락(-s)은 복수 허용, 배타 락(-x)은 충돌
#   -s   공유 락(읽기 락)을 건다 (--shared)
#   -x   배타 락(쓰기 락)을 건다 (--exclusive, 기본값)
flock -s sh.lock sleep 2 &
sleep 0.2
flock -s -n sh.lock echo "second-reader-ok"; echo "sh-exit=$?"
# second-reader-ok / sh-exit=0

flock -x -n sh.lock echo "writer-ok"; echo "ex-exit=$?"; wait
# ex-exit=1

# -u 로 FD 종료 전에 락을 직접 푼다
#   -u   보유 중인 락을 명시적으로 해제한다 (--unlock)
( flock -n 9 || exit 1; flock -u 9; flock -n sh.lock echo "unlocked-early" ) \
  9> sh.lock
# unlocked-early

# -c 로 파이프가 포함된 단일 문자열 명령을 셸로 실행한다
#   -c   단일 명령 문자열을 $SHELL -c 로 실행한다 (--command)
flock -n sh.lock -c 'echo a | tr a A'
# A

# 기본 실행은 부모 flock 이 남지만 -F 는 명령 자체로 교체된다
#   -F   fork 없이 명령으로 프로세스를 교체한다 (--no-fork)
flock nf.lock sleep 1 &
p=$!; sleep 0.2; cat /proc/$p/comm; wait
# flock

flock -F nf.lock sleep 1 &
p=$!; sleep 0.2; cat /proc/$p/comm; wait
# sleep
```

### 네트워크 파일시스템과 macOS 차이

> NFS 와 CIFS 에서는 커널 버전과 마운트 옵션에 따라 락 동작이 달라집니다. macOS 에는 `flock` 이 기본 탑재되지 않습니다.

Linux 2.6.11 이하의 NFS(네트워크 파일시스템)에서는 `flock(2)` 이 로컬 호스트 안에서만 동작했습니다. Linux 2.6.12부터 NFS 클라이언트가 파일 전체 범위의 `fcntl(2)` 바이트 범위 락으로 에뮬레이션합니다. 이 때문에 NFS 위에서는 `flock(2)` 과 `fcntl(2)` 락이 서로 영향을 줍니다. 배타 락을 걸려면 파일이 쓰기 가능하게 열려 있어야 합니다. Linux 2.6.37부터는 `nfs(5)` 의 `local_lock` 마운트 옵션으로 락을 로컬로만 처리할 수 있습니다.[^flock-netfs]

CIFS·SMB 마운트는 Linux 5.4까지 `flock(2)` 락을 SMB 로 전달하지 않습니다. 원격 클라이언트에서는 파일이 잠기지 않은 것으로 보입니다. Linux 5.5부터는 SMB 전체 파일 바이트 범위 락으로 에뮬레이션해 `fcntl(2)` 락과 서로 영향을 줍니다. SMB 는 강제 락 성격이 있어 잠긴 파일에 다른 FD 로 입출력하면 `EACCES` 오류가 날 수 있습니다.[^flock-netfs]

`util-linux` 2.41 이상의 `flock` 은 `--fcntl` 옵션도 제공하며 커널 Linux 3.15 이상이 필요합니다. `flock(2)` 대신 커널 OFD(Open File Description) 락인 `fcntl(F_OFD_SETLK)` 을 씁니다. 로컬 파일시스템에서는 `--fcntl` 락과 `flock(2)` 락이 서로 독립적이므로 같은 프로젝트 안에서 섞어 쓰지 않습니다.[^flock-opts]

macOS(26.6.2 실측)에는 `util-linux` 의 `flock` 명령이 기본 탑재되지 않습니다. 로컬에서 Linux 배치 스크립트를 검증할 때는 Linux 컨테이너나 VM 을 씁니다. 양쪽 이식성이 필요하면 원자적 `mkdir` 락 패턴이나 `python3` 의 `fcntl.flock` 으로 대체합니다.

### 주의사항 실습 정리

```bash
# 주의사항 절에서 만든 실습 폴더와 락 파일들을 지운다
cd ~ && rm -rf ~/cmd-lab/flock
```



## 관련 문서

> 이 시트를 쓰는 책 노트와 이어지는 시트입니다.

- [bash 는 조용히 실패하므로 시끄럽게 만들어야 한다](../../../book/learning-modern-linux/03-03.bash%20는%20조용히%20실패하므로%20시끄럽게%20만들어야%20한다.md) — 포기와 기다림 가운데 무엇을 고르는지, 중복 실행을 막아야 하는 이유
- [crontab 참조 시트](./crontab.md) — 주기 실행을 등록하는 법
- [timeout 참조 시트](./timeout.md) — 락을 얻은 뒤 실행하는 작업 자체에 최대 수행 시간을 거는 법
- [리눅스 명령어 시트](../README.md) — 다른 명령 시트 목록



## 참고 자료

> 검증 환경, 공식 문서, 각주 정의입니다.

- 검증 환경: OrbStack Ubuntu 26.04 VM(`util-linux 2.41.3`, `bash 5.3.9`), Debian 13 컨테이너(`util-linux 2.41.5`, `bash 5.2.37`)
- macOS 미탑재 확인: macOS 26.6.2 (`which flock` 없음)
- [flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html) — 2026-12-26 조회 (`util-linux v2.41` `sys-utils/flock.1.adoc`·`flock.c` 대조)
- [flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html) — 2026-12-26 조회 (Linux man-pages 6.9.1)
- 원서: 《Learning Modern Linux》 3장 Shells and Scripting (Michael Hausenblas, O'Reilly, 2022년) — `flock -n` 으로 중복 실행을 막는 예

[^flock-man]: flock(1) DESCRIPTION — "By default, if the lock cannot be immediately acquired, flock waits until the lock is available." <https://man7.org/linux/man-pages/man1/flock.1.html>
[^flock-nw]: flock(1) OPTIONS — `-n` "Fail rather than wait if the lock cannot be immediately acquired. See the -E option for the exit status used." `-w` "Fail if the lock cannot be acquired within seconds. Decimal fractional values are allowed. See the -E option for the exit status used. The zero number of seconds is interpreted as --nonblock." <https://man7.org/linux/man-pages/man1/flock.1.html>
[^flock-exit]: flock(1) EXIT STATUS — "The command uses <sysexits.h> exit status values for everything, except when using either of the options -n or -w which report a failure to acquire the lock with an exit status given by the -E option, or 1 by default." "When using the command variant, and executing the child worked, then the exit status is that of the child command." `util-linux v2.41` `sys-utils/flock.c` 는 인자·옵션 충돌에 `EX_USAGE`(64), 열기 실패에 `EX_NOINPUT`(66)·`EX_OSERR`(71)·`EX_CANTCREAT`(73), 명령 실행 실패에 `EX_UNAVAILABLE`(69) 를 반환합니다. <https://man7.org/linux/man-pages/man1/flock.1.html>
[^flock-syscall]: flock(2) DESCRIPTION·NOTES — "flock() places advisory locks only; given suitable permissions on a file, a process is free to ignore the use of flock() and perform I/O on the file." "Locks created by flock() are associated with an open file description (see open(2)). This means that duplicate file descriptors (created by, for example, fork(2) or dup(2)) refer to the same lock... the lock is released either by an explicit LOCK_UN operation on any of these duplicate file descriptors, or when all such file descriptors have been closed." "Converting a lock (shared to exclusive, or vice versa) is not guaranteed to be atomic." <https://man7.org/linux/man-pages/man2/flock.2.html>
[^flock-opts]: flock(1) OPTIONS 및 util-linux v2.41 ReleaseNotes — `-s, --shared`, `-e, -x, --exclusive`, `-u, --unlock`, `-o, --close` ("Close the file descriptor on which the lock is held before executing command"), `-c, --command`, `-F, --no-fork` ("Do not fork before executing command... This option is incompatible with --close as there would otherwise be nothing left to hold the lock"), `--fcntl` (util-linux v2.41 도입; "Instead of flock(2), apply an fcntl(2) open file description lock... These locks are independent of those applied via flock(2)... This is only available on kernel versions >= 3.15."). <https://man7.org/linux/man-pages/man1/flock.1.html>
[^flock-netfs]: flock(2) NFS details·CIFS details — "Since Linux 2.6.12, NFS clients support flock() locks by emulating them as fcntl(2) byte-range locks on the entire file. This means that fcntl(2) and flock() locks do interact with one another over NFS. It also means that in order to place an exclusive lock, the file must be opened for writing." "Since Linux 2.6.37, the kernel supports a compatibility mode that allows flock() locks (and also fcntl(2) byte region locks) to be treated as local; see the discussion of the local_lock option in nfs(5)." "Up to Linux 5.4, flock() is not propagated over SMB. A file with such locks will not appear locked for remote clients." "Since Linux 5.5, flock() locks are emulated with SMB byte-range locks on the entire file... Another important side-effect is that the locks are not advisory anymore: any IO on a locked file will always fail with EACCES when done from a separate file descriptor." <https://man7.org/linux/man-pages/man2/flock.2.html>
