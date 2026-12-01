---
title: split·cat 참조 시트
tags: [linux, cheatsheet, file, split, cat, cli, reference]
status: draft
source:
  - split --help, cat --help 원문 (Debian 12 컨테이너, GNU coreutils 9.1)
  - GNU Coreutils Manual 9.12 (https://www.gnu.org/software/coreutils/manual/coreutils.txt)
  - GNU Bash Reference Manual 5.3 (https://www.gnu.org/software/bash/manual/bash.txt)
  - split(1) (macOS 26.6 의 man 원문)
related:
  - ./sha256sum·cmp.md
  - ./rsync.md
  - ../ssh/scp·sftp.md
  - ../README.md
updated: 2026-12-01
---

# split·cat 참조 시트

---

> 큰 파일을 정한 크기의 조각으로 나누는 `split` 과, 받은 쪽에서 조각을 이어 붙이는 `cat` 을 실제로 돌린 예제로 모았습니다.

## 개요

> `split` 은 파일 하나를 여러 조각 파일로 나누고, `cat` 은 여러 파일을 적힌 순서대로 이어 출력합니다.

두 명령은 GNU coreutils 의 명령입니다. 출력은 Debian 12(12.15) 컨테이너의 coreutils 9.1-1 과 bash 5.2.15 에서 받았습니다. 100MB 단위의 일은 크기를 줄여 2,500,000바이트 파일로 재현했습니다.

macOS 의 `/usr/bin/split` 은 옵션과 크기 단위가 다른 BSD 구현입니다. 실측한 차이는 「macOS 의 split 이 다른 점」 에 있습니다.



## 핵심 문법

> `split` 은 조각 크기와 이름 앞부분(접두사)을 정하고, `cat` 은 셸이 `접두사*` 를 펼친 순서대로 이어 붙입니다.

```bash
# 호출 형태. --help 의 Usage 줄 그대로다
split [OPTION]... [FILE [PREFIX]]
cat [OPTION]... [FILE]...

# 바이트 수로 크기를 정해 쪼갠다 (크기를 정해 쪼개기)
split -b 100000000 big.tar big.tar.part-

# 1024 단위와 1000 단위를 가려 쓴다 (용량 제한에 맞는 크기 고르기)
split -b 100M big.tar big.tar.part-
split -b 100MB big.tar big.tar.part-

# 접미사를 숫자 세 자리로 만든다 (접두사와 접미사 정하기)
split -b 100000000 -d -a 3 big.tar big.tar.part-

# 조각을 이름 순서대로 합친다 (cat 으로 다시 합치기)
cat big.tar.part-* > big.tar
```

### 크기 단위

```bash
# GNU split 의 SIZE 는 정수에 단위를 붙일 수 있다. 가운데 열은 곱하는 값이다
#   K   1024              KB   1000
#   M   1024*1024         MB   1000*1000
#   G   1024*1024*1024    GB   1000*1000*1000
# KiB·MiB 같은 이진 접두어는 K·M 과 같다
```

위 목록은 `split --help` 의 SIZE 설명을 옮긴 것입니다.[^size]



## 종료 코드

> GNU `split` 과 `cat` 은 성공하면 0, 실패하면 0 이 아닌 값으로 끝납니다.[^exit]

아래 예는 「실습 준비」 를 돌린 상태에서 이어집니다. 실패 세 가지는 이 환경에서 모두 1 이었습니다.

```bash
# 모르는 옵션
split --nope big.tar; echo $?
```

```bash
split: unrecognized option '--nope'
Try 'split --help' for more information.
1
```

```bash
# 없는 입력 파일
split -b 1000000 nosuch.tar part-; echo $?    # split: cannot open 'nosuch.tar' for reading: No such file or directory / 1

# cat 도 없는 파일에서 1 로 끝난다
cat nosuch; echo $?    # cat: nosuch: No such file or directory / 1
```

위 블록의 `/` 는 두 줄로 나온 출력을 한 줄에 줄여 적은 것입니다. `cat` 이 0 으로 끝나도 합친 결과가 온전하다는 뜻은 아닙니다. 이 경우는 「조각이 빠져도 성공하는 cat」 에 있습니다.



## 유스케이스

> 예는 「실습 준비」 가 만든 `~/split-lab` 에서 위에서 아래로 차례로 돌립니다.

### 실습 준비

> 컨테이너를 띄우고 난수로 채운 2,500,000바이트 파일 `big.tar` 를 만듭니다. 이름만 `.tar` 이고 내용은 아카이브가 아닙니다.

```bash
# 호스트에서 컨테이너에 들어간다. --rm 이라 나가면 컨테이너가 지워진다
docker run --rm -it debian:12 bash
```

```bash
# 컨테이너 안에서 실습 폴더와 입력 파일을 만든다. big.tar 는 거의 모든 유스케이스가 쓴다
export LANG=C.UTF-8
umask 022
cd ~; rm -rf split-lab; mkdir split-lab; cd split-lab
head -c 2500000 /dev/urandom > big.tar
ls -l big.tar    # -rw-r--r-- 1 root root 2500000 Dec  1 08:38 big.tar
```

### 크기를 정해 쪼개기

> `-b` 로 조각 하나의 바이트 수를 정하면, 마지막 조각만 남은 크기가 됩니다.

```bash
# 1,000,000바이트씩 나눈다. 마지막 인자는 조각 이름의 접두사다
#   -b   조각 하나에 담을 크기
split -b 1000000 big.tar big.tar.part-
ls -l big.tar.part-*
```

```bash
-rw-r--r-- 1 root root 1000000 Dec  1 08:38 big.tar.part-aa
-rw-r--r-- 1 root root 1000000 Dec  1 08:38 big.tar.part-ab
-rw-r--r-- 1 root root  500000 Dec  1 08:38 big.tar.part-ac
```

접두사 뒤에는 `aa`, `ab`, `ac` 가 차례로 붙었습니다. 원본 `big.tar` 는 그대로 남습니다.

```bash
# 상한을 넘는 조각이 있는지 센다. +1000000c 는 1,000,000바이트보다 큰 파일이다
find . -name "big.tar.part-*" -size +1000000c | wc -l    # 0
```

### 용량 제한에 맞는 크기 고르기

> `M` 은 1024 의 제곱이고 `MB` 는 1000 의 제곱이라, 제한이 어느 쪽인지 모르면 바이트 수로 적습니다.

```bash
# 같은 파일을 1M 과 1MB 로 나눠 조각 크기를 잰다
mkdir mib mb
split -b 1M big.tar mib/part-
wc -c mib/part-*
```

```bash
1048576 mib/part-aa
1048576 mib/part-ab
 402848 mib/part-ac
2500000 total
```

```bash
split -b 1MB big.tar mb/part-
wc -c mb/part-*
```

```bash
1000000 mb/part-aa
1000000 mb/part-ab
 500000 mb/part-ac
2500000 total
```

```bash
# numfmt 로 100M 두 해석의 바이트 수를 본다. iec 는 1024 단위, si 는 1000 단위다
numfmt --from=iec 100M    # 104857600
numfmt --from=si 100M     # 100000000
```

제한이 "100MB" 라고만 되어 있으면 `-b 100000000` 이 안전합니다. 100,000,000바이트는 두 해석 어느 쪽의 상한도 넘지 않습니다. `-b 100M` 의 조각은 104,857,600바이트라 10진수 100MB 제한을 넘습니다.

### 접두사와 접미사 정하기

> 접두사를 생략하면 `x`, 크기를 생략하면 1000줄 단위이고, 접미사의 글자와 자릿수는 옵션으로 바꿉니다.

```bash
# 크기와 접두사를 모두 생략한다. 2500줄 파일이 1000줄씩 나뉜다
#   --verbose   조각을 열 때마다 이름을 알린다
mkdir def; seq 2500 > def/nums.txt
(cd def && split --verbose nums.txt && wc -l x*)
```

```bash
creating file 'xaa'
creating file 'xab'
creating file 'xac'
 1000 xaa
 1000 xab
  500 xac
 2500 total
```

```bash
# 숫자 세 자리 접미사로 만든다
#   -d   글자 대신 0 부터 시작하는 숫자를 쓴다
#   -a   접미사 자릿수를 정한다. 생략하면 2 에서 시작한다
mkdir num one ext
split -b 1000000 -d -a 3 big.tar num/big.tar.part-
ls num
```

```bash
big.tar.part-000
big.tar.part-001
big.tar.part-002
```

```bash
# 숫자를 1 부터 시작한다
#   --numeric-suffixes=N   숫자 접미사를 N 부터 센다
split -b 1000000 --numeric-suffixes=1 -a 2 big.tar one/part-
ls one
```

```bash
part-01
part-02
part-03
```

```bash
# 접미사 뒤에 확장자를 더 붙인다
#   --additional-suffix   조각 이름 끝에 붙일 문자열
split -b 1000000 --additional-suffix=.bin big.tar ext/part-
ls ext
```

```bash
part-aa.bin
part-ab.bin
part-ac.bin
```

### cat 으로 다시 합치기

> `cat 접두사*` 의 출력을 새 파일로 보내면 조각이 이름 순서대로 이어집니다.

```bash
# 조각 셋을 합친다. 출력 이름은 접두사 패턴에 걸리지 않게 짓는다
cat big.tar.part-* > restored.tar
ls -l big.tar restored.tar
```

```bash
-rw-r--r-- 1 root root 2500000 Dec  1 08:38 big.tar
-rw-r--r-- 1 root root 2500000 Dec  1 08:38 restored.tar
```

크기가 같다는 것만으로는 내용이 같은지 알 수 없습니다. 쪼갠 뒤 확인은 → [sha256sum·cmp](./sha256sum%C2%B7cmp.md)

### 합치기 전 여유 공간 보기

> 합치는 동안과 합친 뒤에는 조각과 합본이 함께 있으므로, 조각 합계만큼의 공간이 더 필요합니다.

```bash
# 조각만 있을 때의 합계를 바이트로 본다
#   du -c   마지막에 합계를 더한다
#   du -b   실제 파일 크기를 바이트로 센다
du -cb big.tar.part-*
```

```bash
1000000	big.tar.part-aa
1000000	big.tar.part-ab
500000	big.tar.part-ac
2500000	total
```

```bash
# 합본까지 있으면 두 배가 된다
du -cb big.tar.part-* restored.tar
```

```bash
1000000	big.tar.part-aa
1000000	big.tar.part-ab
500000	big.tar.part-ac
2500000	restored.tar
5000000	total
```

```bash
# 합치기 전에는 합칠 위치의 남은 바이트가 조각 합계보다 큰지 본다
#   df -B1           크기를 바이트로 보인다
#   df --output=avail   남은 공간 열만 보인다
df -B1 --output=avail .
```

```bash
      Avail
45395546112
```

원본을 남긴 채 쪼개는 보내는 쪽도 같습니다. 원본과 조각이 함께 있어 원본 크기만큼의 공간이 더 듭니다.

### 용량 제한 매체로 큰 tar 옮기기

> 파일 하나의 크기가 제한된 전송 매체에는 제한 이하의 조각으로 나눠 싣고, 받는 쪽에서 합칩니다.

실습에서는 폴더 셋이 보내는 쪽(`send`), 전송 매체(`media`), 받는 쪽(`recv`)을 대신합니다. 파일당 제한은 1,000,000바이트로 줄였습니다. 실제 제한이 100MB 라면 `-b 100000000` 으로 바꿉니다.

```bash
mkdir send media recv; cp big.tar send/

# 보내는 쪽: 제한 크기로 나눈다
(cd send && split -b 1000000 big.tar big.tar.part-)

# 원본은 두고 조각만 매체에 싣고, 받는 쪽으로 옮긴다
cp send/big.tar.part-* media/
cp media/big.tar.part-* recv/

# 받는 쪽: 합치고 크기를 본다
(cd recv && cat big.tar.part-* > big.tar && wc -c big.tar)    # 2500000 big.tar
```

받는 폴더에는 같은 접두사의 옛 조각이 없어야 합니다. 이유는 「이전 조각이 섞이는 경우」 에 있습니다. 내용까지 맞는지는 → [sha256sum·cmp](./sha256sum%C2%B7cmp.md)

### 실습 정리

```bash
# 컨테이너 셸을 나간다. --rm 으로 띄워서 파일도 함께 지워진다
exit
```



## 주의사항과 동작 원리

> `cat` 은 받은 이름을 이어 붙일 뿐 조각의 짝을 검사하지 않으므로, 순서와 개수는 파일 이름과 글로브가 정합니다.

### 글로브가 순서를 지키는 이유

> bash 는 패턴에 맞는 이름을 정렬해 넘기고, GNU `split` 은 정렬 순서가 원본 순서가 되도록 이름을 짓습니다.

`cat` 은 인자를 적힌 순서대로 출력합니다.[^cat] `big.tar.part-*` 를 이름 목록으로 바꾸는 것은 `cat` 이 아니라 셸이며, bash 는 그 목록을 정렬합니다.[^glob] `split` 의 기본 접미사는 두 글자에서 시작합니다. 자리가 모자라기 전에 폭을 두 글자 늘려도 정렬 순서가 유지됩니다.[^order]

```bash
# 700바이트를 1바이트씩 나눠 조각 700개를 만들고, 폭이 바뀌는 자리를 본다
head -c 700 big.tar > s700; mkdir wide
split -b 1 s700 wide/part-
ls wide | sed -n "1p;649,652p;700p"
```

```bash
part-aa
part-yy
part-yz
part-zaaa
part-zaab
part-zabx
```

```bash
# -d 의 숫자 접미사도 89 다음이 9000 이라 이름순이 유지된다
head -c 100 big.tar > s100; mkdir widenum
split -b 1 -d s100 widenum/part-
ls widenum | sed -n "1p;89,92p;100p"
```

```bash
part-00
part-88
part-89
part-9000
part-9001
part-9009
```

이 보장은 한 번의 `split` 이 만든 조각에만 해당합니다. 다른 실행의 파일이나 다른 파일이 패턴에 걸리면 아래처럼 깨집니다.

### 접미사 자리가 넘치는 경우

> `-a` 로 폭을 고정했는데 자리가 모자라면 `split` 은 실패하고, 이미 만든 앞쪽 조각은 남습니다.[^order]

```bash
# 한 글자 접미사는 26개까지다. 30,000바이트를 1000바이트씩이면 30개가 필요하다
head -c 30000 big.tar > s30k; mkdir short
split -b 1000 -a 1 s30k short/part-    # split: output file suffixes exhausted
ls short | wc -l                       # 26
```

```bash
# 남은 조각은 오류 없이 합쳐지지만 뒤 4,000바이트가 없다
cat short/part-* > short.out
wc -c s30k short.out
```

```bash
30000 s30k
26000 short.out
56000 total
```

그래서 `split` 의 종료 코드를 확인한 뒤에 조각을 보냅니다. 두 글자(`-a 2`)의 한계는 676개입니다.

```bash
mkdir two; split -b 1 -a 2 s700 two/part-    # split: output file suffixes exhausted
ls two | wc -l; ls two | tail -n 1           # 676 / part-zz
```

`--numeric-suffixes=N` 처럼 시작값을 주면 폭이 자동으로 늘지 않습니다.[^from]

```bash
mkdir from1; split -b 1 --numeric-suffixes=1 s100 from1/part-    # split: output file suffixes exhausted
ls from1 | wc -l; ls from1 | tail -n 1                           # 99 / part-99
```

위 두 블록의 `/` 는 두 줄 출력을 줄여 적은 것입니다.

### 이전 조각이 섞이는 경우

> `split` 은 같은 이름만 덮어쓰고 남는 옛 조각은 지우지 않아서, `cat 접두사*` 가 옛 조각까지 합칩니다.

```bash
# 5,000,000바이트 파일을 먼저 쪼갠 폴더에 2,500,000바이트 파일을 같은 접두사로 쪼갠다
head -c 5000000 /dev/urandom > old.tar; mkdir stale
split -b 1000000 old.tar stale/big.tar.part-
split -b 1000000 big.tar stale/big.tar.part-
ls stale
```

```bash
big.tar.part-aa
big.tar.part-ab
big.tar.part-ac
big.tar.part-ad
big.tar.part-ae
```

```bash
# ad·ae 는 old.tar 의 조각이라 합본이 원본보다 크다
cat stale/big.tar.part-* > stale.out
wc -c big.tar stale.out
```

```bash
2500000 big.tar
4500000 stale.out
7000000 total
```

접미사 폭이 다른 두 실행이 섞이면 순서까지 뒤섞입니다.

```bash
# 111222 를 세 글자 접미사로, AABBCC 를 두 글자 접미사로 같은 폴더에 쪼갠다
printf 111222 > old.txt; printf AABBCC > new.txt; mkdir width
split -b 3 -a 3 old.txt width/part-
split -b 2 -a 2 new.txt width/part-
echo width/part-*      # width/part-aa width/part-aaa width/part-aab width/part-ab width/part-ac
cat width/part-*; echo # AA111222BBCC
```

쪼개는 쪽과 합치는 쪽 모두 새 빈 폴더를 쓰면 이 두 경우가 생기지 않습니다.

### 패턴이 넓어 다른 파일이 걸리는 경우

> `*` 를 접두사보다 앞에서 끊으면 해시 파일이나 원본까지 합칠 목록에 들어갑니다.

```bash
# 조각, 원본, 이름이 비슷한 다른 파일을 한 폴더에 두고 echo 로 펼친 결과만 본다
mkdir glob; cp big.tar big.tar.part-* glob/; echo dummy > glob/big.tar.parts.sha256
(cd glob && echo big.tar.part-*)    # big.tar.part-aa big.tar.part-ab big.tar.part-ac
(cd glob && echo big.tar.part*)     # big.tar.part-aa big.tar.part-ab big.tar.part-ac big.tar.parts.sha256
(cd glob && echo big.tar*)          # big.tar big.tar.part-aa big.tar.part-ab big.tar.part-ac big.tar.parts.sha256
```

합치기 전에 `cat` 자리에 `echo` 를 넣으면 실제로 넘어갈 이름을 먼저 볼 수 있습니다. 접두사를 `-` 나 `.` 같은 구분 글자로 끝내면 `.parts.sha256` 같은 이웃 이름과 갈립니다.

### 조각이 빠져도 성공하는 cat

> 글로브는 있는 파일만 펼치므로, 가운데 조각이 없어도 `cat` 은 0 으로 끝납니다.

```bash
# ab 를 뺀 두 조각만 둔다
mkdir gap; cp big.tar.part-aa big.tar.part-ac gap/
cat gap/big.tar.part-* > gap.out; echo $?    # 0
wc -c gap.out                                # 1500000 gap.out
```

원본보다 1,000,000바이트 작은데 오류 출력이 없습니다. 보내는 쪽의 해시와 맞대어야 드러나며, 방법은 → [sha256sum·cmp](./sha256sum%C2%B7cmp.md)

### 맞는 조각이 없으면 비는 출력 파일

> bash 에서 패턴에 맞는 파일이 하나도 없으면 `cat` 은 실패하지만, `>` 의 대상 파일은 이미 비워진 뒤입니다.

```bash
# 내용이 있는 keep.txt 를 출력 대상으로 두고, 조각이 없는 폴더를 합친다
mkdir empty; echo precious > keep.txt; wc -c keep.txt    # 9 keep.txt
cat empty/big.tar.part-* > keep.txt                      # cat: 'empty/big.tar.part-*': No such file or directory
wc -c keep.txt                                           # 0 keep.txt
```

bash 는 맞는 이름이 없으면 패턴 글자를 그대로 넘깁니다.[^glob] 또 명령을 실행하기 전에 리다이렉션을 처리해 대상 파일을 0바이트로 자릅니다.[^redir] 폴더를 잘못 짚으면 앞서 만든 합본이 사라질 수 있습니다.

macOS 에서 `zsh -f` 로 같은 모양을 돌리면 결과가 다릅니다. `zsh:1: no matches found: none-*` 로 1 이 나왔고, 9바이트였던 `keep.txt` 는 그대로였습니다.

### 출력 이름이 패턴에 걸리는 경우

> 합본 이름이 `접두사*` 에 걸리면 첫 실행은 성공하고, 다시 돌릴 때 `cat` 이 출력 파일을 입력으로 받습니다.

```bash
mkdir self; cp big.tar.part-* self/; cd self

# 첫 실행: 패턴을 펼칠 때는 big.tar.part-all 이 아직 없어 0 으로 끝난다
cat big.tar.part-* > big.tar.part-all; echo $?    # 0

# 두 번째 실행: 이번에는 big.tar.part-all 이 패턴에 걸린다
cat big.tar.part-* > big.tar.part-all             # cat: big.tar.part-all: input file is output file
cd ..
```

두 번째 실행은 1 로 끝났습니다. 합본은 `big.tar` 처럼 `.part-` 가 들지 않는 이름으로 짓습니다.

### macOS 의 split 이 다른 점

> macOS 의 BSD `split` 은 GNU 의 긴 옵션이 없고, `1MB` 를 1,048,576바이트로 읽으며, 접미사 폭을 늘리지 않았습니다.

아래는 macOS 26.6.2 의 `/usr/bin/split` 에서 돌린 결과입니다. man 의 `-b` 형식은 `byte_count[K|k|M|m|G|g]` 뿐입니다.[^bsd]

```bash
# 입력 파일 셋을 만든다. macOS 의 빈 폴더에서 돌린다
head -c 2500000 /dev/urandom > big.tar; head -c 700 big.tar > s700; head -c 101 big.tar > s101

# GNU 전용 옵션은 usage 를 찍고 64 로 끝난다
split -b 1000000 --additional-suffix=.bin big.tar part-
```

```bash
split: illegal option -- -
usage: split [-cd] [-l line_count] [-a suffix_length] [file [prefix]]
       split [-cd] -b byte_count[K|k|M|m|G|g] [-a suffix_length] [file [prefix]]
       split [-cd] -n chunk_count [-a suffix_length] [file [prefix]]
       split [-cd] -p pattern [-a suffix_length] [file [prefix]]
```

`--numeric-suffixes=1` 과 `--verbose` 도 같은 출력과 64 였습니다. `-d -a 3` 은 `part-000` 부터 `part-002` 까지 만들었습니다.

```bash
# 1MB 와 1000KB 는 오류 없이 받지만 GNU 의 1000 단위가 아니다
mkdir mb kb num wide dig
split -b 1MB big.tar mb/part-
wc -c mb/part-*
```

```bash
 1048576 mb/part-aa
 1048576 mb/part-ab
  402848 mb/part-ac
 2500000 total
```

```bash
split -b 1000KB big.tar kb/part-
wc -c kb/part-*
```

```bash
 1024000 kb/part-aa
 1024000 kb/part-ab
  452000 kb/part-ac
 2500000 total
```

크기 제한이 있으면 macOS 에서도 `-b 100000000` 처럼 바이트 수로 적습니다.

```bash
# 같은 700개를 나누면 두 글자 676개에서 멈추고 65 로 끝난다
split -b 1 s700 wide/part-            # split: too many files
ls wide | wc -l; ls wide | tail -n 1  # 676 / part-zz

# -d 는 101개를 나눌 때 100개에서 멈춘다
split -b 1 -d s101 dig/part-          # split: too many files
ls dig | wc -l; ls dig | tail -n 1    # 100 / part-99
```

위 블록의 `/` 는 두 줄 출력을 줄여 적은 것입니다.



## 관련 문서

> 합친 결과를 확인하는 짝 시트와 파일을 옮기는 시트입니다.

- [sha256sum·cmp](./sha256sum%C2%B7cmp.md) — 조각과 합본이 원본과 같은지 확인할 때
- [rsync 참조 시트](./rsync.md) — 네트워크로 옮기며 끊긴 전송을 이어 보낼 때
- [scp·sftp 참조 시트](../ssh/scp%C2%B7sftp.md) — 조각을 SSH 로 주고받을 때
- [리눅스 명령어 시트](../README.md) — 다른 명령 시트 목록



## 참고 자료

> 검증 환경과 각주가 가리키는 매뉴얼입니다.

- 검증 환경: Debian GNU/Linux 12 (bookworm, 12.15) 컨테이너, coreutils 9.1-1, bash 5.2.15. macOS 26.6.2 의 `/usr/bin/split`. 2026-12-01 실행
- [GNU Coreutils Manual](https://www.gnu.org/software/coreutils/manual/coreutils.txt) — 9.12 판. 2026-12-01 조회
- [GNU Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.txt) — 5.3 판. 2026-12-01 조회

[^size]: `split --help` (GNU coreutils 9.1) — "The SIZE argument is an integer and optional unit (example: 10K is 10*1024).", "Units are K,M,G,T,P,E,Z,Y (powers of 1024) or KB,MB,... (powers of 1000).", "Binary prefixes can be used, too: KiB=K, MiB=M, and so on."
[^exit]: GNU Coreutils Manual 9.12, `cat` 절과 `split` 절 — "An exit status of zero indicates success, and a nonzero value indicates failure." https://www.gnu.org/software/coreutils/manual/coreutils.txt
[^cat]: GNU Coreutils Manual 9.12, 3.1 cat — "‘cat’ copies each FILE (‘-’ means standard input), or standard input if none are given, to standard output." 적힌 순서로 이어진다는 것은 `cat --help` 의 예 "cat f - g  Output f's contents, then standard input, then g's contents." 입니다. https://www.gnu.org/software/coreutils/manual/coreutils.txt
[^glob]: GNU Bash Reference Manual 5.3, Filename Expansion — "replaced with a sorted list of filenames matching the pattern", "subject to the value of the ‘GLOBSORT’ shell variable", "If no matching filenames are found, and the shell option ‘nullglob’ is disabled, the word is left unchanged." `GLOBSORT` 는 5.3 판의 설명이며, 실측은 bash 5.2.15 의 기본 설정입니다. https://www.gnu.org/software/bash/manual/bash.txt
[^order]: GNU Coreutils Manual 9.12, 5.3 split — "concatenating the output files in traditional sorted order by file name produces the original input file (except ‘-nr/N’)", "will increase this width by two when the next most significant position reaches the last character", "If the ‘-a’ option is specified and the output file names are exhausted, ‘split’ reports an error without deleting the output files that it did create." https://www.gnu.org/software/coreutils/manual/coreutils.txt
[^from]: GNU Coreutils Manual 9.12, 5.3 split, `--numeric-suffixes[=FROM]` — "consequently the auto suffix length expansion described above is disabled". https://www.gnu.org/software/coreutils/manual/coreutils.txt
[^redir]: GNU Bash Reference Manual 5.3, Redirections — "Before a command is executed, its input and output may be “redirected” using a special notation interpreted by the shell.", Redirecting Output — "If the file does not exist it is created; if it does exist it is truncated to zero size." https://www.gnu.org/software/bash/manual/bash.txt
[^bsd]: split(1), macOS 26.6 의 `man split` — "split [-cd] -b byte_count[K|k|M|m|G|g] [-a suffix_length] [file [prefix]]", "If m or M is appended to the number, the file is split into byte_count megabyte pieces." `MB` 표기는 man 에 없고 1,048,576 은 이 시트의 실측입니다.
