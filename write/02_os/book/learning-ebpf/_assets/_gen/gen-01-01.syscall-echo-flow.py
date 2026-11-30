# 타입 스펙: type-data-flow — echo "hello" 의 시스템 콜 111회가 시스템 콜 진입점 한 관문으로 모이는 fan-in
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 7쪽 strace -c 출력(calls 열: execve 1 · openat 30(errors 12) · close 20 · mmap 20 · mprotect 4 · write 1 · total 111)
# '그 밖 35' = newfstatat 19 + read 3 + brk 3 + munmap 3 + faccessat·getrandom·rseq·set_robust_list·prlimit64·set_tid_address·futex 각 1
# strace -c 는 횟수 집계라 호출 순서와 오류 원인을 담지 않는다. 칸 사이에 순서 화살표를 두지 않는다
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 534
d = D(W, H, "LEARNING EBPF · 01-01 §2", "시스템 콜 111회가 지나는 관문",
      "echo hello 예제의 시스템 콜이 커널 진입점으로 모이는 흐름",
      "예제 환경의 strace -c 횟수 · 칸 순서는 호출 순서가 아님")

d.t(24, 108, 'echo "hello"  (사용자 공간)', 13, MUTED, KR, "start", 600)
calls = [("execve", 1, None), ("openat", 30, "오류 12"), ("close", 20, None), ("mmap", 20, None),
         ("mprotect", 4, None), ("그 밖", 35, None), ("write", 1, None)]
CW, GAP, X0 = 112, 14, 26
assert sum(c[1] for c in calls) == 111
for i, (name, n, note) in enumerate(calls):
    x = X0 + i * (CW + GAP)
    cx = x + CW / 2
    d.box(x, 120, CW, 76, PAPER2, RULE, 0.9, 6)
    d.t(cx, 142, name, 13, INK, KR if name == "그 밖" else MONO, "middle")
    d.t(cx, 170, str(n), 22, INK, MONO, "middle", 600)
    if note:
        d.t(cx, 188, note, 12, WARN, KR, "middle")
    d.arrow([(cx, 198), (cx, 249)], MUTED, "ar", 1.3)

d.tone(X0, 252, W - 2 * X0, 52, ACC, r=6, op="14", sw=1.4)
d.t(W / 2, 276, "시스템 콜 진입점 sys_enter · eBPF 훅", 15, ACC, KR, "middle", 600)
d.t(W / 2, 295, "합계 111회", 13, INK, KR, "middle")

d.box(X0, 336, W - 2 * X0, 48, PAPER2, RULE, 0.9, 6)
d.t(W / 2, 365, "커널이 요청을 처리", 14, INK, KR, "middle")
d.arrow([(W / 2, 306), (W / 2, 333)], MUTED, "ar", 1.3)

wx = X0 + 6 * (CW + GAP) + CW / 2
d.tone(wx - 100, 416, 156, 48, OK, r=6, op="12", sw=1.2)
d.t(wx - 22, 445, "터미널에 hello", 14, OK, KR, "middle", 600)
d.arrow([(wx, 386), (wx, 413)], OK, "ok", 1.3)
d.t(wx - 112, 445, "write 의 결과", 12, MUTED, KR, "end")

d.legend(480, [("eBPF 관측 지점", ACC), ("화면 출력", OK), ("오류 반환", WARN)])
d.save("01-01.syscall-echo-flow.svg")
