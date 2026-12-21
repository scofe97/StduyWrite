---
title: diff 참조 시트
tags: [linux, cheatsheet, diff, cli, reference]
status: draft
source:
  - https://www.gnu.org/software/diffutils/manual/html_node/Invoking-diff.html
  - GNU diffutils 3.8 (Debian 12 컨테이너의 diff --help 실측)
related:
  - ../README.md
  - ./sed.md
  - ../file/sha256sum%C2%B7cmp.md
updated: "2026-12-21"
---

# diff 참조 시트

---

> 두 파일이나 디렉터리의 줄 단위 차이를 비교하고 패치 형태로 꺼내는 GNU `diff` 사용법을 모은 조회용 시트입니다.

## 개요

> `diff` 는 두 입력을 줄 단위로 견주어 추가·삭제·변경 줄만 출력합니다.

`diffutils` 패키지의 외부 바이너리입니다. 이 시트는 GNU 판(diffutils 1:3.8-4, Debian 12.15 컨테이너, `LC_ALL=C`)으로 실측했습니다. macOS 기본 `/usr/bin/diff` 는 Apple FreeBSD 계열이라 일부 GNU 옵션과 색상 조건이 다르게 동작합니다.[^diff-macos]



## 핵심 문법

> 비교할 두 파일·디렉터리(또는 `-` 표준 입력)를 끝에 두고, 앞의 옵션으로 출력 형식과 무시할 차이를 고릅니다.

```bash
# 호출 형태 (--help 의 Usage 줄 그대로)
diff [OPTION]... FILES

# unified 형식으로 문맥과 함께 변경을 읽는다 (unified 포맷으로 변경 읽기)
diff -u FILE1 FILE2

# 파이프 뒤에서도 색상을 유지한다 (색상 유지와 페이저 연결)
diff --color=always -u FILE1 FILE2

# 공백이나 빈 줄 차이를 건너뛴다 (공백과 빈 줄 무시하기)
diff -b -u FILE1 FILE2
diff -w -u FILE1 FILE2
diff -B -u FILE1 FILE2

# 하위 디렉터리와 새 파일까지 재귀로 비교한다 (디렉터리 재귀 비교와 패치 생성)
diff -ruN DIR1 DIR2

# 임시 파일 없이 두 명령 출력을 비교한다 (프로세스 치환으로 명령 출력 비교)
diff -u <(명령1) <(명령2)
```



## 종료 코드

> 두 입력이 같으면 `0`, 다르면 `1`, 비교를 마치지 못하면 `2` 를 돌려줍니다.[^diff-exit]

아래 예는 「실습 준비」 의 `app.conf`·`app.new.conf` 로 돌린 결과입니다.

```bash
# 0  두 입력이 같다
# 1  차이가 있다 (바이너리 파일이 다른 경우도 1)
# 2  오류가 났다 (없는 파일, 모르는 옵션 등)

# 같은 파일은 출력 없이 0 이다
diff app.conf app.conf; echo $?    # 0

# 다른 파일은 기본(normal) 형식 차이를 찍고 1 이다
diff app.conf app.new.conf; echo $?
```

```bash
# 결과
2c2
< listen 8080
---
> listen 8443
9c9,10
< log_level info
---
> log_level warn
> metrics_enabled true
1
```

```bash
# 없는 파일은 stderr 에 오류를 내고 2 다 (2>&1 로 오류를 stdout 에 합쳤다)
diff app.conf nofile.conf 2>&1; echo $?
```

```bash
# 결과
diff: nofile.conf: No such file or directory
2
```

```bash
# 모르는 옵션도 2 다
diff --no-such-opt app.conf app.new.conf 2>&1; echo $?
```

```bash
# 결과
diff: unrecognized option '--no-such-opt'
diff: Try 'diff --help' for more information.
2
```



## 유스케이스

> 예는 위에서 아래로 따라 치게 놓았고, 뒤 예는 앞 예에서 푼 옵션만 씁니다.

### 실습 준비

> 아래 블록을 Linux 컨테이너 셸에 붙여 넣으면 이 시트가 쓰는 파일이 `/tmp/diffsheet` 에 모두 생깁니다.

```bash
# app.conf·app.new.conf: 「unified 포맷으로 변경 읽기」부터 여러 곳
# ws_*.conf: 「공백과 빈 줄 무시하기」
# dir_old·dir_new: 「디렉터리 재귀 비교와 패치 생성」, 「프로세스 치환으로 명령 출력 비교」
# bin_a.dat·bin_b.dat: 「바이너리 파일 비교와 cmp 구분」
export LC_ALL=C
mkdir -p /tmp/diffsheet/dir_old/sub /tmp/diffsheet/dir_new/sub
cd /tmp/diffsheet

cat > app.conf << 'EOF'
server_name example.local
listen 8080
worker_processes 2
keepalive_timeout 30
max_connections 100
timeout_ms 5000
read_timeout_ms 3000
cache_dir /var/cache/app
log_level info
EOF

cat > app.new.conf << 'EOF'
server_name example.local
listen 8443
worker_processes 2
keepalive_timeout 30
max_connections 100
timeout_ms 5000
read_timeout_ms 3000
cache_dir /var/cache/app
log_level warn
metrics_enabled true
EOF

cat > ws_base.conf << 'EOF'
host localhost
port 8080
mode prod
EOF

cat > ws_space.conf << 'EOF'
host  localhost
port 8080 
mode prod
EOF

cat > ws_nospace.conf << 'EOF'
hostlocalhost
port 8080
mode prod
EOF

cat > ws_blank.conf << 'EOF'
host localhost

port 8080
mode prod

EOF

cp app.conf dir_old/app.conf
cp app.new.conf dir_new/app.conf
printf 'threads 4\n' > dir_old/sub/worker.conf
printf 'threads 8\n' > dir_new/sub/worker.conf
printf 'enabled true\n' > dir_new/sub/extra.conf

printf '\x00\x01\x02\x03' > bin_a.dat
printf '\x00\x01\x09\x03' > bin_b.dat
```

`ws_space.conf` 의 둘째 줄 `port 8080 ` 끝에는 공백이 한 칸 있습니다. 시각과 타임존은 컨테이너의 UTC 기준입니다.

### unified 포맷으로 변경 읽기

> `-u` 는 바뀐 줄 앞뒤 문맥을 기본 3줄씩 붙이고, `@@` 헤더로 양쪽 줄 범위를 알립니다.[^diff-unified]

```bash
# 기본 3줄 문맥으로 비교한다 (두 변경 사이가 가까워 한 덩어리로 묶였다)
#   -u   unified 형식으로 기본 3줄 문맥을 출력한다 (--unified[=NUM])
diff -u app.conf app.new.conf
```

```bash
# 결과
--- app.conf	2026-12-21 02:04:53.662567578 +0000
+++ app.new.conf	2026-12-21 02:04:53.670138204 +0000
@@ -1,9 +1,10 @@
 server_name example.local
-listen 8080
+listen 8443
 worker_processes 2
 keepalive_timeout 30
 max_connections 100
 timeout_ms 5000
 read_timeout_ms 3000
 cache_dir /var/cache/app
-log_level info
+log_level warn
+metrics_enabled true
```

`---` 는 첫 파일, `+++` 는 둘째 파일입니다. `@@ -1,9 +1,10 @@` 는 첫 파일 1행부터 9줄과 둘째 파일 1행부터 10줄을 가리킵니다. 줄 맨 앞 공백은 공통 문맥, `-` 는 삭제, `+` 는 추가입니다.

```bash
# 문맥을 1줄로 줄이면 먼 두 변경이 헝크 둘로 갈라진다
#   -U NUM   앞뒤 문맥 줄 수를 NUM 으로 바꾼다 (--unified=NUM)
diff -U 1 app.conf app.new.conf
```

```bash
# 결과
--- app.conf	2026-12-21 02:04:53.662567578 +0000
+++ app.new.conf	2026-12-21 02:04:53.670138204 +0000
@@ -1,3 +1,3 @@
 server_name example.local
-listen 8080
+listen 8443
 worker_processes 2
@@ -8,2 +8,3 @@
 cache_dir /var/cache/app
-log_level info
+log_level warn
+metrics_enabled true
```

```bash
# -U 0 은 바뀐 줄만 남긴다 (1줄 범위는 개수를 생략한다)
diff -U 0 app.conf app.new.conf
```

```bash
# 결과
--- app.conf	2026-12-21 02:04:53.662567578 +0000
+++ app.new.conf	2026-12-21 02:04:53.670138204 +0000
@@ -2 +2 @@
-listen 8080
+listen 8443
@@ -9 +9,2 @@
-log_level info
+log_level warn
+metrics_enabled true
```

### 색상 유지와 페이저 연결

> `--color=always` 는 출력이 파이프로 넘어가도 ANSI 색상 코드를 남깁니다.[^diff-color]

```bash
# 파이프로 넘겨 cat -v 로 제어 문자를 확인한다 (^[[ 는 ESC[ 다)
#   --color=WHEN   색상 출력을 never, always, auto 중 하나로 정한다
#   cat -v         눈에 안 보이는 제어 문자를 ^ 표기로 보인다
diff --color=always -u app.conf app.new.conf | cat -v
```

```bash
# 결과
^[[1m--- app.conf	2026-12-21 02:04:53.662567578 +0000^[[0m
^[[1m+++ app.new.conf	2026-12-21 02:04:53.670138204 +0000^[[0m
^[[36m@@ -1,9 +1,10 @@^[[0m
 server_name example.local
^[[31m-listen 8080^[[0m
^[[32m+listen 8443^[[0m
 worker_processes 2
 keepalive_timeout 30
 max_connections 100
 timeout_ms 5000
 read_timeout_ms 3000
 cache_dir /var/cache/app
^[[31m-log_level info^[[0m
^[[32m+log_level warn^[[0m
^[[32m+metrics_enabled true^[[0m
```

```bash
# --color=auto 는 파이프 뒤에서 제어 문자를 넣지 않는다
diff --color=auto -u app.conf app.new.conf | cat -v
```

```bash
# 결과
--- app.conf	2026-12-21 02:04:53.662567578 +0000
+++ app.new.conf	2026-12-21 02:04:53.670138204 +0000
@@ -1,9 +1,10 @@
 server_name example.local
-listen 8080
+listen 8443
 worker_processes 2
 keepalive_timeout 30
 max_connections 100
 timeout_ms 5000
 read_timeout_ms 3000
 cache_dir /var/cache/app
-log_level info
+log_level warn
+metrics_enabled true
```

```bash
# less 가 있는 환경에서는 -R 로 ANSI 색상을 해석해 화면에 넘긴다
#   less -R   원시 제어 문자 중 ANSI 색상만 해석해 출력한다
diff --color=always -u app.conf app.new.conf | less -R
```

위 `less -R` 예제는 실측 컨테이너(`debian:12`)에 `less` 패키지가 없어 직접 실행하지 못했습니다. `| head` 처럼 뒤 명령이 파이프를 받으면 `$?` 는 `diff` 가 아니라 마지막 명령의 종료 코드가 됩니다.

### 공백과 빈 줄 무시하기

> `-b` 는 공백 개수의 증감을, `-w` 는 모든 공백을, `-B` 는 빈 줄의 추가·삭제를 무시합니다.[^diff-ws]

```bash
# 기본 -u 는 연속 공백과 줄 끝 공백을 차이로 본다
#   cat -A   줄 끝을 $ 로, 탭을 ^I 로 보여 준다
diff -u ws_base.conf ws_space.conf | cat -A
```

```bash
# 결과
--- ws_base.conf^I2026-12-21 02:04:53.680998176 +0000$
+++ ws_space.conf^I2026-12-21 02:04:53.687567993 +0000$
@@ -1,3 +1,3 @@$
-host localhost$
-port 8080$
+host  localhost$
+port 8080 $
 mode prod$
```

```bash
# -b 는 공백 한 칸과 두 칸, 줄 끝 공백 차이를 무시한다
#   -b   공백 개수의 변화와 줄 끝 공백을 무시한다 (--ignore-space-change)
diff -b -u ws_base.conf ws_space.conf; echo $?    # 0

# 공백이 아예 빠진 hostlocalhost 는 -b 로도 걸린다
diff -b -u ws_base.conf ws_nospace.conf; echo $?
```

```bash
# 결과
--- ws_base.conf	2026-12-21 02:04:53.680998176 +0000
+++ ws_nospace.conf	2026-12-21 02:04:53.691568060 +0000
@@ -1,3 +1,3 @@
-host localhost
+hostlocalhost
 port 8080
 mode prod
1
```

```bash
# -w 는 공백 유무 자체를 무시하므로 hostlocalhost 도 같다고 본다
#   -w   줄 안의 모든 공백 문자를 무시한다 (--ignore-all-space)
diff -w -u ws_base.conf ws_nospace.conf; echo $?    # 0

# 다만 줄바꿈으로 갈린 빈 줄은 -w 로도 무시되지 않는다
diff -w -u ws_base.conf ws_blank.conf; echo $?
```

```bash
# 결과
--- ws_base.conf	2026-12-21 02:04:53.680998176 +0000
+++ ws_blank.conf	2026-12-21 02:04:53.694568110 +0000
@@ -1,3 +1,5 @@
 host localhost
+
 port 8080
 mode prod
+
1
```

```bash
# -B 는 빈 줄의 추가·삭제를 무시한다
#   -B   빈 줄만으로 된 변경을 무시한다 (--ignore-blank-lines)
diff -B -u ws_base.conf ws_blank.conf; echo $?    # 0
```

공백 개수와 빈 줄을 함께 건너뛰려면 `-bB` 처럼 묶어 씁니다. 실측에서 `ws_base.conf` 와 공백·빈 줄을 함께 바꾼 파일은 `-b` 에서 `1`, `-bB` 에서 `0` 이었습니다.

### 디렉터리 재귀 비교와 패치 생성

> `-r` 은 하위 디렉터리까지 내려가고, `-N` 은 한쪽에만 있는 파일을 빈 파일로 보고 전체 내용을 패치에 넣습니다.[^diff-dir]

```bash
# -ru 만 주면 새 파일 extra.conf 는 이름만 Only in 으로 알린다
#   -r   하위 디렉터리를 재귀적으로 비교한다 (--recursive)
diff -ru dir_old dir_new; echo $?
```

```bash
# 결과
diff -ru dir_old/app.conf dir_new/app.conf
--- dir_old/app.conf	2026-12-21 02:04:53.697568159 +0000
+++ dir_new/app.conf	2026-12-21 02:04:53.698568176 +0000
@@ -1,9 +1,10 @@
 server_name example.local
-listen 8080
+listen 8443
 worker_processes 2
 keepalive_timeout 30
 max_connections 100
 timeout_ms 5000
 read_timeout_ms 3000
 cache_dir /var/cache/app
-log_level info
+log_level warn
+metrics_enabled true
Only in dir_new/sub: extra.conf
diff -ru dir_old/sub/worker.conf dir_new/sub/worker.conf
--- dir_old/sub/worker.conf	2026-12-21 02:04:53.698568176 +0000
+++ dir_new/sub/worker.conf	2026-12-21 02:04:53.698568176 +0000
@@ -1 +1 @@
-threads 4
+threads 8
1
```

```bash
# -N 을 더하면 없는 파일 쪽 시각을 1970-01-01 로 두고 전체 내용을 + 줄로 낸다
#   -N   한쪽에만 있는 파일을 빈 파일로 취급한다 (--new-file)
diff -ruN dir_old dir_new; echo $?
```

```bash
# 결과
diff -ruN dir_old/app.conf dir_new/app.conf
--- dir_old/app.conf	2026-12-21 02:04:53.697568159 +0000
+++ dir_new/app.conf	2026-12-21 02:04:53.698568176 +0000
@@ -1,9 +1,10 @@
 server_name example.local
-listen 8080
+listen 8443
 worker_processes 2
 keepalive_timeout 30
 max_connections 100
 timeout_ms 5000
 read_timeout_ms 3000
 cache_dir /var/cache/app
-log_level info
+log_level warn
+metrics_enabled true
diff -ruN dir_old/sub/extra.conf dir_new/sub/extra.conf
--- dir_old/sub/extra.conf	1970-01-01 00:00:00.000000000 +0000
+++ dir_new/sub/extra.conf	2026-12-21 02:04:53.698568176 +0000
@@ -0,0 +1 @@
+enabled true
diff -ruN dir_old/sub/worker.conf dir_new/sub/worker.conf
--- dir_old/sub/worker.conf	2026-12-21 02:04:53.698568176 +0000
+++ dir_new/sub/worker.conf	2026-12-21 02:04:53.698568176 +0000
@@ -1 +1 @@
-threads 4
+threads 8
1
```

이 출력을 `> changes.patch` 로 리다이렉션하면 그대로 패치 파일이 됩니다. 실측 컨테이너에는 `patch` 명령이 없어 패치 적용은 확인하지 않았습니다.

```bash
# 내용 대신 다른 파일 이름만 요약한다
#   -q   파일이 다를 때만 여부 한 줄을 보고한다 (--brief)
diff -rq dir_old dir_new; echo $?
```

```bash
# 결과
Files dir_old/app.conf and dir_new/app.conf differ
Only in dir_new/sub: extra.conf
Files dir_old/sub/worker.conf and dir_new/sub/worker.conf differ
1
```

### 프로세스 치환으로 명령 출력 비교

> bash 의 `<(명령)` 을 넘기면 임시 파일을 만들지 않고 두 명령의 출력을 바로 비교합니다.

```bash
# 두 하위 디렉터리의 파일 목록을 바로 견준다
diff -u <(ls dir_old/sub) <(ls dir_new/sub); echo $?
```

```bash
# 결과
--- /dev/fd/63	2026-12-21 02:04:53.720568541 +0000
+++ /dev/fd/62	2026-12-21 02:04:53.720568541 +0000
@@ -1 +1,2 @@
+extra.conf
 worker.conf
1
```

헤더에 파일 이름 대신 `/dev/fd/63`·`/dev/fd/62` 가 찍힙니다. bash 가 각 명령의 출력을 파일 디스크립터로 이어 `diff` 에 넘겼기 때문입니다.

```bash
# printf 출력 둘도 임시 파일 없이 비교한다
diff -u <(printf 'alpha\nbeta\ngamma\n') <(printf 'alpha\ndelta\ngamma\n')
```

```bash
# 결과
--- /dev/fd/63	2026-12-21 02:04:53.722568574 +0000
+++ /dev/fd/62	2026-12-21 02:04:53.722568574 +0000
@@ -1,3 +1,3 @@
 alpha
-beta
+delta
 gamma
```

프로세스 치환은 bash·zsh 문법이므로 `/bin/sh` 스크립트에서는 동작하지 않습니다.

### 실습 정리

> 실습으로 만든 `/tmp/diffsheet` 디렉터리를 지웁니다.

```bash
# 컨테이너 안에서 만든 실습 파일을 모두 삭제한다
cd / && rm -rf /tmp/diffsheet
```



## 주의사항과 동작 원리

> 종료 코드 `1`, 파이프 색상 판별, 바이너리 판정에서 예상이 빗나가기 쉽습니다.

### 종료 코드 1 과 set -e 중단

> `diff` 는 차이가 있어도 `1` 을 돌려주므로, `set -e` 스크립트에서는 오류 없이도 다음 줄이 실행되지 않습니다.

```bash
# 차이가 있으면 reached 가 찍히지 않고 스크립트가 1 로 멈춘다
bash -c 'set -e; diff -q app.conf app.new.conf; echo reached'
# Files app.conf and app.new.conf differ
# (바깥 셸의 $? 는 1)

# 종료 코드를 보존하며 멈춤을 피한다 (0 같음, 1 다름, 2 오류를 뒤에서 가를 수 있다)
bash -c '
  set -e
  rc=0
  diff -q app.conf app.new.conf || rc=$?
  echo "after rc=$rc"
'
# Files app.conf and app.new.conf differ
# after rc=1

# 차이만 넘기고 뒤 명령을 이어 가야 하면 || true 를 붙인다 (오류 2 도 삼키므로 주의한다)
bash -c 'set -e; diff -q app.conf app.new.conf || true; echo "after true rc=$?"'
# Files app.conf and app.new.conf differ
# after true rc=0
```

`&&` 체인에서도 `1` 은 거짓으로 처리되므로, 다음 단계를 늘 실행하려면 `|| rc=$?` 패턴으로 `0`·`1`·`2` 를 직접 분기합니다.

### --color=auto 와 파이프 색상 유실

> `--color=auto` 는 표준 출력이 터미널일 때만 색을 넣으므로 파이프 뒤에서 색이 사라집니다.[^diff-color]

```bash
# 가상 터미널(pty)에서는 --color=auto 도 ANSI 색상 코드를 낸다
#   script -qec   명령을 가상 터미널에서 돌려 출력을 그대로 잡는다
printf 'a\n' > a.txt
printf 'b\n' > b.txt
script -qec 'diff --color=auto -u a.txt b.txt' /dev/null | cat -v
```

```bash
# 결과
^[[1m--- a.txt	2026-12-21 02:05:00.903518287 +0000^[[0m^M
^[[1m+++ b.txt	2026-12-21 02:05:00.903518287 +0000^[[0m^M
^[[36m@@ -1 +1 @@^[[0m^M
^[[31m-a^[[0m^M
^[[32m+b^[[0m^M
```

앞의 「색상 유지와 페이저 연결」 에서 `--color=auto` 가 파이프(`| cat -v`)를 만나자 색을 끈 것과 대조됩니다. 사람 눈으로 읽는 페이저(`| less -R`)에만 `--color=always` 를 씁니다. 패치 저장(`> changes.patch`)이나 다른 도구 파싱에는 색을 끕니다.

### 바이너리 파일 비교와 cmp 구분

> `diff` 는 바이너리 파일의 줄별 차이를 생략하므로, 바이트 위치는 `cmp` 로, 일치 해시는 `sha256sum` 으로 확인합니다.[^diff-binary]

```bash
# NUL 바이트가 든 파일은 줄별 내용 대신 다르다는 한 줄만 찍고 1 이다
diff -u bin_a.dat bin_b.dat; echo $?
# Binary files bin_a.dat and bin_b.dat differ
# 1

# cmp 는 처음 다른 위치와 줄 번호를 찍는다 (rc=1)
cmp bin_a.dat bin_b.dat; echo $?
# bin_a.dat bin_b.dat differ: char 3, line 1
# 1

# cmp -b 는 다른 바이트 값을 8진수와 표기 문자로 보인다
#   cmp -b   다른 바이트의 값을 함께 출력한다
cmp -b bin_a.dat bin_b.dat; echo $?
# bin_a.dat bin_b.dat differ: byte 3, line 1 is   2 ^B  11 ^I
# 1

# 두 파일의 SHA-256 해시를 따로 뽑아 대조한다 (해시 계산 자체는 rc=0)
sha256sum bin_a.dat bin_b.dat; echo $?
```

```bash
# 결과
054edec1d0211f624fed0cbca9d4f9400b0e491c43742af2c5b0abebf0c990d8  bin_a.dat
8a70a5e5b0e10c55ad7744bde3826a92809f08f3295c2e558ae3b388ddd5cbc2  bin_b.dat
0
```

`diff` 는 앞부분에 NUL 바이트가 보이면 바이너리로 판정합니다. 바이트 오프셋 비교나 해시 파일 대조가 필요하면 [sha256sum·cmp 참조 시트](../file/sha256sum%C2%B7cmp.md)를 봅니다.



## 관련 문서

> 이 시트와 이어서 볼 명령어 시트입니다.

- [sed 참조 시트](./sed.md) — `sed -i.bak` 로 고친 설정 파일을 백업과 맞대어 확인할 때
- [sha256sum·cmp 참조 시트](../file/sha256sum%C2%B7cmp.md) — 바이트 단위 비교(`cmp`)와 SHA-256 해시 대조(`sha256sum`)
- [리눅스 명령어 시트](../README.md) — 다른 명령어 시트 목록



## 참고 자료

> 검증 환경과 GNU `diffutils` 공식 매뉴얼, 각주 정의입니다.

- 검증 환경: Debian 12.15 컨테이너, `diffutils` 1:3.8-4(`diff (GNU diffutils) 3.8`), `LC_ALL=C`, 2026-12-21 실측. macOS 대조는 macOS 26.6.2 `/usr/bin/diff`
- [GNU diffutils 매뉴얼 — Invoking diff](https://www.gnu.org/software/diffutils/manual/html_node/Invoking-diff.html)
- [GNU diffutils 매뉴얼 — Options to diff](https://www.gnu.org/software/diffutils/manual/html_node/diff-Options.html)
- [GNU diffutils 매뉴얼 — Detailed Unified](https://www.gnu.org/software/diffutils/manual/html_node/Detailed-Unified.html)
- [GNU diffutils 매뉴얼 — White Space](https://www.gnu.org/software/diffutils/manual/html_node/White-Space.html)
- [GNU diffutils 매뉴얼 — Blank Lines](https://www.gnu.org/software/diffutils/manual/html_node/Blank-Lines.html)
- [GNU diffutils 매뉴얼 — Comparing Directories](https://www.gnu.org/software/diffutils/manual/html_node/Comparing-Directories.html)
- [GNU diffutils 매뉴얼 — Binary](https://www.gnu.org/software/diffutils/manual/html_node/Binary.html)

[^diff-macos]: macOS 26.6.2 의 `/usr/bin/diff --version` 출력은 `Apple diff (based on FreeBSD diff)` 입니다. `--color=when` 은 `--help` 사용법 줄에는 없지만 `man diff` 에 실려 있고 실제 실행도 됩니다. 다만 `--color=auto` 는 tty 여부에 더해 `COLORTERM` 환경변수가 비어 있지 않아야 색을 내며, `--palette`·`--from-file`·`--to-file` 은 거절됩니다(`unrecognized option`, 종료 코드 2). `--unidirectional-new-file` 은 정상 동작해 차이가 있을 때 종료 코드 1 을 돌려줍니다.
[^diff-exit]: Debian 12 `diff --help` — "Exit status is 0 if inputs are the same, 1 if different, 2 if trouble."
[^diff-unified]: GNU diffutils 매뉴얼, "Detailed Description of Unified Format" — `@@ from-file-range to-file-range @@` 범위 규칙(2줄 이상 `start,count`, 1줄은 시작 번호만 표기). <https://www.gnu.org/software/diffutils/manual/html_node/Detailed-Unified.html>
[^diff-color]: GNU diffutils 매뉴얼, `--color[=when]` — "Use color only if standard output is a terminal." <https://www.gnu.org/software/diffutils/manual/html_node/diff-Options.html>
[^diff-ws]: GNU diffutils 매뉴얼, "Suppressing Differences in Blank and Tab Spacing" 및 "Suppressing Differences in Blank Lines". <https://www.gnu.org/software/diffutils/manual/html_node/White-Space.html> , <https://www.gnu.org/software/diffutils/manual/html_node/Blank-Lines.html>
[^diff-dir]: GNU diffutils 매뉴얼, "Comparing Directories". <https://www.gnu.org/software/diffutils/manual/html_node/Comparing-Directories.html>
[^diff-binary]: GNU diffutils 매뉴얼, "Binary Files and Forcing Text Comparisons" — 앞부분 몇 천 바이트 안에 NUL 바이트가 하나라도 있으면 바이너리로 보고 줄별 비교 대신 다르다는 요약만 냅니다. <https://www.gnu.org/software/diffutils/manual/html_node/Binary.html>
