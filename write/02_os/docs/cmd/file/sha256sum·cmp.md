---
title: sha256sum·cmp 참조 시트
tags: [linux, cheatsheet, file, sha256sum, cmp, checksum, integrity, cli, reference]
status: draft
source:
  - sha256sum(1) GNU coreutils 9.1 (Debian 12 컨테이너의 `man sha256sum` 원문)
  - cmp(1) GNU diffutils 3.8 (Debian 12 컨테이너의 `man cmp` 원문)
related:
  - ./split·cat.md
  - ./rsync.md
  - ../README.md
  - ../../../../07_devops/docs/cmd/image/trivy.md
  - ../../../../07_devops/docs/cmd/image/cosign.md
learning:
  topic: sha256sum-cmp
  scope: durable
  level: 기본
  last_verified:            # Phase 4 자답 미실시 — Phase 1 예측→채점만 함
  blocked_count:
  next_lesson: "Phase 1 출구 통과(2026-12-10, 예측→채점 4문항: Q1 위치 정보·Q2 절대 경로 거짓 OK·Q3 목록 밖 파일·Q4 --ignore-missing). 첫 예측 판정 — Q1 원인·해결 일치, 위치 정보 없음은 몰랐던 사실, 곁질문 '-c 는 첫 FAILED 에서 멈춘다'는 잘못 알던 인과(예외 시 멈추는 Java 습관), 도움받음 / Q2 '실행 폴더 옆 손상본이 열린다'는 잘못 알던 인과, 원인은 OK 줄 경로로 자력 도출, 해결은 두 번 막혀 설명(Java new File 상대·절대 경로 비유, 효과 도움됨) 뒤 한 줄, 도움받음 / Q3 원인·해결·비교 일치, 도움 없음 / Q4 원인·해결 일치, 비교에서 독립 파일 다섯을 한 파일 조각으로 읽은 잘못 알던 인과, 전제(독립 완성 파일, Maven jar 비유) 하나 뒤 자력, 도움받음. 다음은 Phase 2 노트 대조 — '-c 는 해시 파일에 적힌 줄만 적힌 경로대로 읽는다'(Q2·Q4 어긋남)를 §절대 경로가 만드는 거짓 OK·§빠진 조각과 --ignore-missing 와 맞대 식별·설명·분류한다."
updated: 2026-12-01
---

# sha256sum·cmp 참조 시트

---

> 옮기거나 쪼갰다 합친 파일이 원본과 같은지 `sha256sum` 과 `cmp` 로 확인하는 예를 모았습니다.

## 개요

> `sha256sum` 은 파일의 SHA-256 해시를 기록하고 나중에 대조하며, `cmp` 는 두 파일을 바이트 단위로 비교합니다.

`sha256sum` 은 Debian 패키지 `coreutils` 9.1-1, `cmp` 는 `diffutils` 1:3.8-4 의 외부 바이너리입니다(`dpkg -S` 로 확인). 출력은 locale 을 설정하지 않은 Debian 12.15 컨테이너에서 받았습니다.

파일을 쪼개고 합치는 방법은 → [split·cat](./split%C2%B7cat.md) 에서 다룹니다. 이 시트는 그 결과를 확인하는 쪽만 다룹니다.

macOS 26.6.2 한 대에는 `/sbin/sha256sum` 과 `/usr/bin/shasum` 이 모두 있었습니다. 다른 macOS 버전은 확인하지 않았고, 차이는 「macOS 의 sha256sum 과 shasum」 에 적었습니다.



## 핵심 문법

> `sha256sum` 은 해시를 파일에 적어 두고 `-c` 로 다시 계산해 맞대며, `cmp` 는 비교할 두 파일을 직접 받습니다.

```bash
# 호출 형태. --help 의 Usage 줄 그대로다
sha256sum [OPTION]... [FILE]...
cmp [OPTION]... FILE1 [FILE2 [SKIP1 [SKIP2]]]

# 해시를 기록하고 대조한다 (해시 기록하고 대조하기)
sha256sum big.tar > big.tar.sha256
sha256sum -c big.tar.sha256

# 조각마다 해시를 기록하고 대조한다 (조각마다 해시 기록하고 대조하기)
sha256sum big.tar.part-* > big.tar.parts.sha256
sha256sum -c big.tar.parts.sha256

# 실패한 줄만 보거나, 종료 코드만 받는다 (실패만 보기와 종료 코드만 받기)
sha256sum -c --quiet big.tar.parts.sha256
sha256sum -c --status big.tar.parts.sha256

# 없는 파일은 건너뛰고 있는 파일만 대조한다 (빠진 조각과 --ignore-missing)
sha256sum -c --ignore-missing big.tar.parts.sha256

# 형식이 깨진 줄이 있으면 실패로 끝낸다 (깨진 줄을 --strict 로 잡기)
sha256sum -c --strict mixed.sha256

# 파일로 만들지 않고 합친 흐름을 원본 해시와 맞댄다 (합친 파일을 원본 해시로 대조하기)
cat big.tar.part-* | sha256sum -c big.tar.stdin.sha256

# 두 파일을 바이트 단위로 비교한다 (cmp 로 원본과 바이트 비교하기)
cmp FILE1 FILE2
cmp -s FILE1 FILE2
```



## 종료 코드

> `sha256sum` 은 이 시트의 실측에서 성공 0, 실패 1 이었고, `cmp` 는 같음 0, 다름 1, 비교 불가 2 입니다.[^cmpexit]

```bash
# sha256sum
# 0  대조한 파일이 모두 일치했다 (해시를 기록할 때는 모두 읽었다)
# 1  해시 불일치, 파일을 못 읽음, 대조한 파일이 0개, 옵션 오류,
#    --strict 에서 형식이 깨진 줄이 있음

# cmp
# 0  두 입력이 같다
# 1  두 입력이 다르다
# 2  비교하지 못했다 (없는 파일, 모르는 옵션)
```

아래 예는 「실습 준비」 를 돌리지 않아도 빈 디렉터리에서 돌아갑니다.

```bash
# 없는 파일은 sha256sum 이 1, cmp 가 2 다
sha256sum nosuch; echo "rc=$?"
cmp /etc/hostname nosuch; echo "rc=$?"
```

```bash
sha256sum: nosuch: No such file or directory
rc=1
cmp: nosuch: No such file or directory
rc=2
```



## 유스케이스

> 예는 앞 예가 만든 상태를 이어 쓰므로 위에서 아래로 차례로 돌립니다.

### 실습 준비

> 컨테이너를 하나 띄우고, 원본 파일 `big.tar` 와 100,000 바이트 조각 네 개를 만듭니다.

`big.tar` 는 이름만 tar 이고 내용은 숫자를 적은 텍스트입니다. 내용이 늘 같아서 아래와 같은 해시가 나옵니다.

```bash
# 호스트에서 컨테이너를 띄워 들어간다. 나오면 컨테이너와 파일이 함께 사라진다
docker run --rm -it debian:12 bash
```

```bash
# orig 는 보내는 쪽, recv 는 받는 쪽, joined 는 합치는 자리다
cd ~
mkdir -p sum-lab/orig sum-lab/recv sum-lab/joined && cd sum-lab/orig
seq 1 60000 > big.tar
split -b 100000 big.tar big.tar.part-
ls -l
```

```bash
total 692
-rw-r--r-- 1 root root 348894 Dec  1 08:37 big.tar
-rw-r--r-- 1 root root 100000 Dec  1 08:37 big.tar.part-aa
-rw-r--r-- 1 root root 100000 Dec  1 08:37 big.tar.part-ab
-rw-r--r-- 1 root root 100000 Dec  1 08:37 big.tar.part-ac
-rw-r--r-- 1 root root  48894 Dec  1 08:37 big.tar.part-ad
```

### 해시 기록하고 대조하기

> 해시를 파일로 남겨 두면 `-c` 가 그 파일에 적힌 이름을 읽어 해시를 다시 계산하고 맞댑니다.

```bash
# 해시를 기록한다. 표준 출력을 파일로 보낸다
sha256sum big.tar > big.tar.sha256; echo "rc=$?"    # rc=0
cat big.tar.sha256
# 67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3  big.tar

# -c 는 인자를 해시 파일로 읽고, 거기 적힌 파일을 다시 계산해 맞댄다
#   -c   해시 파일을 읽어 대조한다
sha256sum -c big.tar.sha256; echo "rc=$?"
```

```bash
big.tar: OK
rc=0
```

### 해시 파일 형식 읽기

> 기본 형식 한 줄은 해시, 공백, 입력 방식 글자, 파일 이름 순서라서 텍스트 방식은 공백이 두 칸으로 보입니다.[^format]

입력 방식 글자는 텍스트면 공백, 바이너리면 `*` 입니다. man 은 GNU 시스템에서 두 방식의 차이가 없다고 적습니다.[^format] 아래 두 줄의 해시도 같습니다.

```bash
# cat -A 는 줄 끝을 $ 로 보인다. 해시와 이름 사이는 공백 두 칸이다
sha256sum big.tar | cat -A
# 67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3  big.tar$

# -b 는 둘째 칸을 * 로 바꾼다
#   -b   바이너리 방식으로 읽었다고 표시한다
sha256sum -b big.tar
# 67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3 *big.tar

# --tag 는 BSD 형식으로 적는다. -c 는 이 형식도 읽는다
#   --tag   알고리즘 이름과 파일 이름을 앞에 적는다
sha256sum --tag big.tar
# SHA256 (big.tar) = 67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3

sha256sum --tag big.tar | sha256sum -c -    # big.tar: OK

# 파일 이름이 - 인 줄은 표준 입력에서 읽었다는 뜻이다
printf 'abc' | sha256sum
# ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  -
```

### 조각마다 해시 기록하고 대조하기

> 조각 해시를 한 파일에 모아 함께 보내면, 받는 쪽은 어느 조각이 어긋났는지 합치기 전에 알 수 있습니다.

해시 파일 이름 `big.tar.parts.sha256` 은 `big.tar.part-*` 패턴에 걸리지 않습니다. `.parts` 뒤에 `-` 가 없기 때문입니다.

```bash
# 보내는 쪽에서 조각 네 개의 해시를 한 파일에 기록한다
sha256sum big.tar.part-* > big.tar.parts.sha256
cat big.tar.parts.sha256
```

```bash
7e7970088224ef68c7df1dc5e46e55f25dcccc207ebfa62c0ba0fa5eb4d2d2cb  big.tar.part-aa
2d4b69bc5ec83b1667505e7eb5cfd99d81417fcc301a1109bd664253406ec4d0  big.tar.part-ab
57de234b8787b402c8f5fa9f4b09213c46d1ed1fa81f1d943d3096e8a336c841  big.tar.part-ac
4e95245df8acb0bf540de512ec9b1343de29e5f02d2e748a3055d467ee28d227  big.tar.part-ad
```

```bash
# 조각과 해시 파일 둘을 받는 쪽으로 복사하고 거기서 대조한다
cp big.tar.part-* big.tar.sha256 big.tar.parts.sha256 ../recv/
cd ../recv
sha256sum -c big.tar.parts.sha256; echo "rc=$?"
```

```bash
big.tar.part-aa: OK
big.tar.part-ab: OK
big.tar.part-ac: OK
big.tar.part-ad: OK
rc=0
```

### 손상된 조각 찾기

> 한 바이트만 바뀌어도 그 파일 줄이 `FAILED` 가 되고, 마지막에 `did NOT match` 경고와 종료 코드 1 이 나옵니다.

```bash
# 101번째 바이트(앞에서 100 바이트를 건너뛴 자리)의 원래 값을 본다
dd if=big.tar.part-ac bs=1 skip=100 count=1 status=none | od -c
```

```bash
0000000   3
0000001
```

```bash
# 그 한 바이트를 X 로 덮어쓴다. conv=notrunc 라 뒤쪽은 잘리지 않아 크기가 그대로다
printf 'X' | dd of=big.tar.part-ac bs=1 seek=100 conv=notrunc status=none
ls -l big.tar.part-ac ../orig/big.tar.part-ac
```

```bash
-rw-r--r-- 1 root root 100000 Dec  1 08:37 ../orig/big.tar.part-ac
-rw-r--r-- 1 root root 100000 Dec  1 08:37 big.tar.part-ac
```

```bash
# 크기는 같지만 해시 대조는 실패한다
sha256sum -c big.tar.parts.sha256; echo "rc=$?"
```

```bash
big.tar.part-aa: OK
big.tar.part-ab: OK
big.tar.part-ac: FAILED
big.tar.part-ad: OK
sha256sum: WARNING: 1 computed checksum did NOT match
rc=1
```

`FAILED` 가 난 조각만 다시 받으면 됩니다. 아래 두 예가 이 손상 상태를 이어 씁니다.

### 실패만 보기와 종료 코드만 받기

> `--quiet` 는 `OK` 줄을 숨기고, `--status` 는 대조 결과를 찍지 않은 채 종료 코드로만 알립니다.[^verify]

```bash
# 조각이 많으면 OK 줄을 숨겨 실패한 줄만 본다
#   --quiet   일치한 파일의 OK 줄을 찍지 않는다
sha256sum -c --quiet big.tar.parts.sha256; echo "rc=$?"
```

```bash
big.tar.part-ac: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
rc=1
```

```bash
# 스크립트의 조건으로 쓸 때는 출력 없이 종료 코드만 받는다
#   --status   대조 결과를 찍지 않는다
sha256sum -c --status big.tar.parts.sha256; echo "rc=$?"    # rc=1
if sha256sum -c --status big.tar.parts.sha256; then echo ok; else echo broken; fi    # broken
```

```bash
# 원본 조각을 다시 복사해 되돌린다. --quiet 는 모두 일치하면 아무것도 찍지 않는다
cp ../orig/big.tar.part-ac big.tar.part-ac
sha256sum -c --quiet big.tar.parts.sha256; echo "rc=$?"    # rc=0
```

### 빠진 조각과 --ignore-missing

> 목록의 파일이 없으면 `FAILED open or read` 로 실패하지만, `--ignore-missing` 을 주면 그 파일을 건너뛰고 성공할 수 있습니다.

```bash
# 마지막 조각을 다른 이름으로 치워 빠진 상태를 만든다
mv big.tar.part-ad ../part-ad.hold
sha256sum -c big.tar.parts.sha256; echo "rc=$?"
```

```bash
big.tar.part-aa: OK
big.tar.part-ab: OK
big.tar.part-ac: OK
sha256sum: big.tar.part-ad: No such file or directory
big.tar.part-ad: FAILED open or read
sha256sum: WARNING: 1 listed file could not be read
rc=1
```

```bash
# 같은 상태에서 --ignore-missing 은 0 으로 끝난다
#   --ignore-missing   없는 파일은 실패로 치지 않고 줄도 찍지 않는다
sha256sum -c --ignore-missing big.tar.parts.sha256; echo "rc=$?"
```

```bash
big.tar.part-aa: OK
big.tar.part-ab: OK
big.tar.part-ac: OK
rc=0
```

따라서 조각이 모두 왔는지 확인할 때는 `--ignore-missing` 을 쓰지 않습니다. 여러 배포 파일의 해시가 한 목록에 있고 그중 하나만 받았을 때가 이 옵션의 자리입니다. 대조한 파일이 하나도 없으면 이 옵션을 줘도 실패합니다.

```bash
# 파일이 하나도 없는 디렉터리에서 돌리면 1 이다
mkdir ../empty; cd ../empty
sha256sum -c --ignore-missing ../recv/big.tar.parts.sha256; echo "rc=$?"
```

```bash
sha256sum: ../recv/big.tar.parts.sha256: no file was verified
rc=1
```

```bash
# 받는 쪽으로 돌아가 치운 조각을 되돌린다
cd ../recv
mv ../part-ad.hold big.tar.part-ad
```

### 깨진 줄을 --strict 로 잡기

> 해시 파일에 형식이 깨진 줄이 섞여도 기본은 경고만 하고 0 으로 끝나며, `--strict` 를 주면 1 로 끝납니다.[^verify]

```bash
# 정상 줄 뒤에 해시 형식이 아닌 줄을 하나 붙인다
cd ../orig
{ cat big.tar.sha256; echo 'this is not a checksum line'; } > mixed.sha256
sha256sum -c mixed.sha256; echo "rc=$?"
```

```bash
big.tar: OK
sha256sum: WARNING: 1 line is improperly formatted
rc=0
```

```bash
# --warn 은 몇 번째 줄이 깨졌는지 알려 준다
#   --strict   형식이 깨진 줄이 있으면 0 이 아닌 코드로 끝낸다
#   --warn     깨진 줄의 위치를 찍는다
sha256sum -c --strict --warn mixed.sha256; echo "rc=$?"
```

```bash
big.tar: OK
sha256sum: mixed.sha256: 2: improperly formatted SHA256 checksum line
sha256sum: WARNING: 1 line is improperly formatted
rc=1
```

```bash
# 해시 파일 대신 원본을 -c 에 넘기면 읽을 줄이 하나도 없어 1 이다
sha256sum -c big.tar; echo "rc=$?"
```

```bash
sha256sum: big.tar: no properly formatted checksum lines found
rc=1
```

### 합친 파일을 원본 해시로 대조하기

> 해시 파일에는 원본 이름 `big.tar` 가 적혀 있으므로, 합친 파일을 같은 이름으로 다른 디렉터리에 만들고 거기서 `-c` 를 돌립니다.

`-c` 는 해시 파일 속 이름을 현재 디렉터리 기준으로 찾습니다. 해시 파일은 어디에 있든 경로로 넘기면 됩니다.

```bash
# 받은 조각을 joined 에 원본 이름으로 합치고, 그 안에서 원본 해시 파일을 넘긴다
cd ../recv
cat big.tar.part-* > ../joined/big.tar
cd ../joined
sha256sum -c ../orig/big.tar.sha256; echo "rc=$?"
```

```bash
big.tar: OK
rc=0
```

합친 파일의 이름이 달라야 하면 해시 파일의 이름 칸을 바꿔 표준 입력으로 넘깁니다.

```bash
# sed 로 이름 칸만 restored.tar 로 바꾼다. 해시 값은 그대로다
#   -c -   해시 목록을 표준 입력에서 읽는다
cp big.tar restored.tar
sed 's/  big\.tar$/  restored.tar/' ../orig/big.tar.sha256 | sha256sum -c -; echo "rc=$?"
```

```bash
restored.tar: OK
rc=0
```

합친 파일을 디스크에 만들기 전에 확인할 수도 있습니다. 이름 칸을 `-` 로 바꾼 해시 파일을 만들면 `-c` 가 표준 입력을 대조합니다.

```bash
# 조각을 이어 붙인 흐름을 원본 해시와 맞댄다. 합친 파일은 생기지 않는다
cd ../recv
sed 's/  big\.tar$/  -/' big.tar.sha256 > ../big.tar.stdin.sha256
cat ../big.tar.stdin.sha256
# 67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3  -

cat big.tar.part-* | sha256sum -c ../big.tar.stdin.sha256; echo "rc=$?"
```

```bash
-: OK
rc=0
```

```bash
# 조각 ac 를 빼고 이으면 실패한다
cat big.tar.part-a[abd] | sha256sum -c ../big.tar.stdin.sha256; echo "rc=$?"
```

```bash
-: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
rc=1
```

```bash
# 네 조각이 다 있어도 순서가 다르면 실패한다
cat big.tar.part-ab big.tar.part-aa big.tar.part-ac big.tar.part-ad | sha256sum -c ../big.tar.stdin.sha256; echo "rc=$?"
```

```bash
-: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
rc=1
```

### cmp 로 원본과 바이트 비교하기

> `cmp` 는 두 파일이 같으면 아무것도 찍지 않고 0, 다르면 처음 어긋난 위치를 찍고 1 로 끝납니다.

```bash
# 원본과 합친 파일이 같으면 출력이 없다
cd ~/sum-lab
cmp orig/big.tar joined/big.tar; echo "rc=$?"    # rc=0

# 101번째 바이트를 바꾼 사본을 만든다
mkdir bad; cp orig/big.tar bad/big.tar
printf 'X' | dd of=bad/big.tar bs=1 seek=100 conv=notrunc status=none

# 처음 다른 자리의 위치와 줄 번호를 찍는다
cmp orig/big.tar bad/big.tar; echo "rc=$?"
```

```bash
orig/big.tar bad/big.tar differ: char 101, line 37
rc=1
```

```bash
# -b 는 그 자리의 두 값을 8진수와 글자로 함께 보인다
#   -b   다른 바이트의 값을 찍는다
cmp -b orig/big.tar bad/big.tar; echo "rc=$?"
```

```bash
orig/big.tar bad/big.tar differ: byte 101, line 37 is  67 7 130 X
rc=1
```

`67 7` 은 첫 파일의 값(8진수 67, 글자 `7`)이고 `130 X` 는 둘째 파일의 값입니다.

### cmp -s 로 스크립트에서 판정하기

> `-s` 는 보통의 출력을 모두 끄므로, 같은지만 알면 되는 조건문에 씁니다.[^cmpopt]

```bash
# 다르면 1 이고 위치는 찍지 않는다
#   -s   보통의 출력을 끈다
cmp -s orig/big.tar bad/big.tar; echo "rc=$?"    # rc=1

# 조건문에 바로 쓴다
if cmp -s orig/big.tar joined/big.tar; then echo same; else echo differ; fi    # same

# 없는 파일은 -s 여도 1 이 아니라 2 다. 이때는 오류 줄도 나오지 않았다
cmp -s orig/big.tar nosuch; echo "rc=$?"    # rc=2
```

`if cmp -s` 의 `else` 는 1 과 2 를 함께 받습니다. 파일이 없는 경우를 따로 처리해야 하면 `$?` 값을 나눠 봅니다.

### 다른 위치 모두 보기와 짧은 파일

> `-l` 은 다른 바이트를 전부 나열하고, 한쪽이 앞부분까지만 같고 짧으면 `EOF on` 을 찍습니다.

```bash
# 두 번째 손상을 더한 사본을 만든다
cp bad/big.tar bad/two.tar
printf 'Y' | dd of=bad/two.tar bs=1 seek=200000 conv=notrunc status=none

# 열은 위치(1부터), 첫 파일의 값, 둘째 파일의 값이다. 값은 8진수다
#   -l   다른 바이트의 위치와 값을 모두 찍는다
cmp -l orig/big.tar bad/two.tar; echo "rc=$?"
```

```bash
   101  67 130
200001  61 131
rc=1
```

```bash
# 앞 300,000 바이트만 가진 파일은 끝난 쪽을 알려 준다
head -c 300000 orig/big.tar > bad/short.tar
cmp orig/big.tar bad/short.tar; echo "rc=$?"
```

```bash
cmp: EOF on bad/short.tar after byte 300000, line 51851
rc=1
```

### 조각을 합치지 않고 cmp 하기

> `-` 를 파일 이름으로 주면 표준 입력을 읽으므로, 조각을 이어 붙인 흐름을 원본과 바로 비교합니다.[^cmpopt]

```bash
# 합친 파일을 만들지 않고 비교한다
cat recv/big.tar.part-* | cmp - orig/big.tar; echo "rc=$?"    # rc=0

# 조각 ac 를 빼면 200,001번째부터 어긋난다
cat recv/big.tar.part-a[abd] | cmp - orig/big.tar; echo "rc=$?"
```

```bash
- orig/big.tar differ: char 200001, line 35185
rc=1
```

첫 두 조각이 200,000 바이트이므로, 어긋난 위치가 셋째 조각의 첫 바이트입니다.

### sha256sum 과 cmp 고르기

> 원본을 같은 자리에서 읽을 수 있으면 `cmp`, 원본은 두고 해시만 옮겨야 하면 `sha256sum` 을 고릅니다.

- **`cmp`**: 두 입력을 한 명령이 함께 읽어야 합니다. 원본과 사본이 같은 서버에 있을 때 씁니다. 해시 파일이 필요 없고, 처음 어긋난 위치를 알려 줍니다.
- **`sha256sum`**: 받는 쪽에 원본이 없어도 됩니다. 보내는 쪽이 만든 해시 줄을 파일과 함께 옮기고 받는 쪽에서 대조합니다. 결과는 일치 여부뿐이고, 어느 바이트가 다른지는 알 수 없습니다.

### 실습 정리

> 「주의사항과 동작 원리」 의 예가 이 상태를 이어 쓰므로, 그 절까지 돌린 뒤 컨테이너를 나옵니다.

```bash
# 컨테이너 셸을 나온다. --rm 으로 띄웠으므로 컨테이너와 실습 파일이 함께 사라진다
exit
```



## 주의사항과 동작 원리

> `-c` 의 `OK` 는 해시 파일에 적힌 이름과 값만 확인한 결과라서, 경로·목록·해시 파일의 출처는 따로 봐야 합니다.

### 다른 폴더에서 -c 가 실패

> 해시 파일 속 상대 경로는 해시 파일의 위치가 아니라 현재 디렉터리를 기준으로 풀립니다.

```bash
# 해시 파일을 경로로 가리켜도 그 안의 big.tar 는 지금 디렉터리에서 찾는다
cd ~/sum-lab
sha256sum -c orig/big.tar.sha256; echo "rc=$?"
```

```bash
sha256sum: big.tar: No such file or directory
big.tar: FAILED open or read
sha256sum: WARNING: 1 listed file could not be read
rc=1
```

```bash
# 파일이 있는 디렉터리로 옮겨서 돌린다. ( ) 안의 cd 는 지금 셸의 위치를 바꾸지 않는다
(cd orig && sha256sum -c big.tar.sha256); echo "rc=$?"
```

```bash
big.tar: OK
rc=0
```

기록할 때 경로를 붙이면 그 경로가 그대로 저장됩니다. 그래서 같은 해시 파일이 어느 디렉터리에서는 통과하고 다른 디렉터리에서는 실패합니다.

```bash
# sum-lab 에서 orig/big.tar 로 기록하면 이름 칸도 orig/big.tar 다
sha256sum orig/big.tar > rel.sha256; cat rel.sha256
# 67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3  orig/big.tar

sha256sum -c rel.sha256; echo "rc=$?"
```

```bash
orig/big.tar: OK
rc=0
```

```bash
# orig 안으로 들어가면 orig/orig/big.tar 를 찾는 셈이라 실패한다
cd orig; sha256sum -c ../rel.sha256; echo "rc=$?"
```

```bash
sha256sum: orig/big.tar: No such file or directory
orig/big.tar: FAILED open or read
sha256sum: WARNING: 1 listed file could not be read
rc=1
```

### 절대 경로가 만드는 거짓 OK

> 절대 경로로 기록한 해시 파일은 어디서 돌려도 그 경로의 파일을 읽으므로, 손상된 사본 옆에서도 `OK` 가 나올 수 있습니다.

```bash
# 원본을 절대 경로로 기록한다
cd ~/sum-lab
sha256sum "$PWD/orig/big.tar" > abs.sha256; cat abs.sha256
# 67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3  /root/sum-lab/orig/big.tar

# bad 의 big.tar 는 손상본인데 OK 다. 읽은 파일은 orig 의 원본이다
cd bad
sha256sum -c ../abs.sha256; echo "rc=$?"
```

```bash
/root/sum-lab/orig/big.tar: OK
rc=0
```

```bash
# 파일 이름만 적힌 해시 파일은 지금 디렉터리의 손상본을 읽어 실패한다
sha256sum -c ../orig/big.tar.sha256; echo "rc=$?"
```

```bash
big.tar: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
rc=1
```

옮겨서 대조할 해시 파일은 파일이 있는 디렉터리에서 이름만으로 만듭니다. `OK` 줄 앞의 경로가 확인하려던 파일인지도 읽어야 합니다.

### 목록에 없는 파일은 검사 밖

> `-c` 는 해시 파일에 적힌 줄만 확인하므로, 패턴에 걸리는 파일이 더 있어도 0 으로 끝납니다.

옛 조각이 남아 있으면 대조는 통과하는데 `cat big.tar.part-*` 에는 그 파일이 섞입니다.

```bash
# 목록에 없는 조각 ae 를 만든다
cd ~/sum-lab/recv
echo junk > big.tar.part-ae
sha256sum -c --quiet big.tar.parts.sha256; echo "rc=$?"    # rc=0

# 파일 이름 목록과 해시 파일의 이름 칸을 맞대면 보인다
diff <(ls big.tar.part-*) <(awk '{print $2}' big.tar.parts.sha256); echo "rc=$?"
```

```bash
5d4
< big.tar.part-ae
rc=1
```

위 `awk '{print $2}'` 는 파일 이름에 공백이 없을 때의 꼴입니다. 합친 뒤 원본 해시로 한 번 더 대조하면 섞인 파일이 있는 합본은 통과하지 못합니다.

```bash
# 남은 ae 를 패턴 밖으로 치운다
mv big.tar.part-ae ../part-ae.extra
```

### 해시 파일이 패턴에 걸림

> 해시 파일 이름이 대상 패턴에 걸리면, 두 번째 기록부터 해시 파일이 자기 자신을 목록에 넣어 대조가 실패합니다.

```bash
# 첫 실행 때는 해시 파일이 아직 없어 패턴에 안 걸리고, 두 번째 실행 때는 걸린다
mkdir ../self; cp big.tar.part-* ../self/; cd ../self
sha256sum big.tar.* > big.tar.all.sha256
sha256sum big.tar.* > big.tar.all.sha256
cat big.tar.all.sha256
```

```bash
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  big.tar.all.sha256
7e7970088224ef68c7df1dc5e46e55f25dcccc207ebfa62c0ba0fa5eb4d2d2cb  big.tar.part-aa
2d4b69bc5ec83b1667505e7eb5cfd99d81417fcc301a1109bd664253406ec4d0  big.tar.part-ab
57de234b8787b402c8f5fa9f4b09213c46d1ed1fa81f1d943d3096e8a336c841  big.tar.part-ac
4e95245df8acb0bf540de512ec9b1343de29e5f02d2e748a3055d467ee28d227  big.tar.part-ad
```

```bash
# 첫 줄의 해시는 빈 입력의 해시다. 리다이렉션이 파일을 비운 직후에 읽었기 때문이다
echo -n | sha256sum
# e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  -

sha256sum -c big.tar.all.sha256; echo "rc=$?"
```

```bash
big.tar.all.sha256: FAILED
big.tar.part-aa: OK
big.tar.part-ab: OK
big.tar.part-ac: OK
big.tar.part-ad: OK
sha256sum: WARNING: 1 computed checksum did NOT match
rc=1
```

`big.tar.part-*` 처럼 해시 파일 이름이 걸리지 않는 패턴을 쓰면 피할 수 있습니다. 같은 이유로 해시 파일 이름을 `big.tar.part-` 로 시작하게 짓지 않습니다. 합칠 때 `cat` 이 해시 파일까지 이어 붙이게 됩니다.

### --status 에도 남는 오류 줄

> `--status` 를 줘도 파일을 못 읽었다는 오류 줄은 나옵니다.

```bash
# 없는 파일 nosuch 를 적은 해시 파일을 만든다. 해시 자리는 0 64개다
printf '%064d  nosuch\n' 0 > miss.sha256
sha256sum -c --status miss.sha256; echo "rc=$?"
```

```bash
sha256sum: nosuch: No such file or directory
rc=1
```

출력이 전혀 없어야 하는 자리에서는 `2>/dev/null` 을 따로 붙입니다.

### OK 가 보증하지 않는 출처

> `OK` 는 파일이 해시 파일의 값과 같다는 뜻이고, 그 해시 파일을 누가 만들었는지는 확인하지 않습니다.

파일과 해시 파일을 같은 경로로 받으면, 둘을 함께 바꾼 사람의 파일도 `OK` 가 됩니다. 해시 대조는 전송 중 손상을 찾는 데 쓰고, 출처까지 확인해야 하면 서명 검증을 더합니다. 컨테이너 이미지와 파일의 서명 검증은 [cosign 참조 시트](../../../../07_devops/docs/cmd/image/cosign.md)에 있습니다.

### cmp 의 char 와 byte

> 같은 `cmp` 가 위치 앞의 낱말을 locale 에 따라 `char` 또는 `byte` 로 찍으므로, 이 낱말로 출력을 파싱하지 않습니다.

```bash
# locale 을 설정하지 않은 컨테이너에서는 char, C.UTF-8 에서는 byte 다
cd ~/sum-lab
cmp orig/big.tar bad/big.tar
LANG=C.UTF-8 cmp orig/big.tar bad/big.tar
```

```bash
orig/big.tar bad/big.tar differ: char 101, line 37
orig/big.tar bad/big.tar differ: byte 101, line 37
```

스크립트는 종료 코드로 판정합니다. 위에서 본 `-b` 출력은 locale 설정 없이도 `byte` 였습니다.

### macOS 의 sha256sum 과 shasum

> 확인한 macOS 26.6.2 에는 두 명령이 다 있었고, `shasum` 은 `-a 256` 을 빼면 SHA-256 이 아닌 값을 냅니다.

`/sbin/sha256sum` 은 `sha256sum (Darwin) 1.0` 이라는 바이너리라 GNU coreutils 와 다른 구현입니다. `/usr/bin/shasum` 6.02 는 Perl 스크립트입니다. 아래는 그 Mac 에서 같은 내용의 `big.tar` 로 돌린 결과입니다.

```bash
# 두 명령의 SHA-256 은 Debian 에서 받은 값과 같다
/sbin/sha256sum big.tar | tee big.tar.sha256
shasum -a 256 big.tar

# -a 를 빼면 40자 해시가 나온다
shasum big.tar
```

```bash
67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3  big.tar
67235281ebbe500c400cb9fd79407125d547975f9fffe671917e0a8000df7dd3  big.tar
ecc4e775e947d2d465a7b995c9f78c036353c493  big.tar
```

```bash
# 한쪽이 만든 해시 파일을 두 명령 모두 읽는다
/usr/bin/shasum -a 256 -c big.tar.sha256; echo "rc=$?"
/sbin/sha256sum -c big.tar.sha256; echo "rc=$?"
```

```bash
big.tar: OK
rc=0
big.tar: OK
rc=0
```

두 명령 모두 `--quiet`·`--status` 는 일치하는 파일에서 출력 없이 0 이었습니다. `--ignore-missing` 은 없는 파일을 건너뛰고 0, `--strict` 는 깨진 줄이 있을 때 1 이었습니다. 불일치 출력은 macOS 에서 돌리지 않았습니다.



## 관련 문서

> 파일을 쪼개고 옮기는 시트와, 내려받은 파일을 `sha256sum -c` 로 확인한 시트입니다.

- → [split·cat](./split%C2%B7cat.md) — 파일을 쪼개고 합치는 방법
- [rsync 참조 시트](./rsync.md) — 크기와 수정 시각 대신 체크섬으로 달라진 파일을 가리는 `-c`
- [trivy 참조 시트](../../../../07_devops/docs/cmd/image/trivy.md) — 받은 릴리스 파일을 `--ignore-missing` 으로 대조하는 예
- [cosign 참조 시트](../../../../07_devops/docs/cmd/image/cosign.md) — 체크섬 대조와 서명 검증
- [리눅스 명령어 시트](../README.md) — 다른 명령 시트 목록



## 참고 자료

> 검증 환경과 각주가 가리키는 매뉴얼입니다.

- 검증 환경: Debian 12.15 컨테이너, coreutils 9.1-1, diffutils 1:3.8-4, locale 미설정. macOS 비교는 macOS 26.6.2. 2026-12-01 실행
- [GNU coreutils sha256sum](https://www.gnu.org/software/coreutils/sha256sum) — man 이 안내하는 전체 문서 주소. 인용은 컨테이너의 man 원문입니다
- [GNU diffutils](https://www.gnu.org/software/diffutils/) — man 이 안내하는 프로젝트 주소. 인용은 컨테이너의 man 원문입니다

[^format]: sha256sum(1), GNU coreutils 9.1 — "The default mode is to print a line with: checksum, a space, a character indicating input mode ('*' for binary, ' ' for text or where binary is insignificant), and name for each FILE.", "Note: There is no difference between binary mode and text mode on GNU systems."
[^verify]: sha256sum(1), GNU coreutils 9.1 — "--quiet  don't print OK for each successfully verified file", "--status  don't output anything, status code shows success", "--strict  exit non-zero for improperly formatted checksum lines", "-w, --warn  warn about improperly formatted checksum lines". `sha256sum` 의 종료 코드 1 은 이 시트의 실측입니다.
[^cmpexit]: cmp(1), GNU diffutils 3.8 — "Exit status is 0 if inputs are the same, 1 if different, 2 if trouble."
[^cmpopt]: cmp(1), GNU diffutils 3.8 — "-s, --quiet, --silent  suppress all normal output", "If a FILE is '-' or missing, read standard input."
