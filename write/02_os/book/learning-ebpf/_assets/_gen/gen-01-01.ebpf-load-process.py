# 타입 스펙: type-data-flow — eBPF 프로그램 하나가 바이트코드에서 기계어로 바뀌어 이벤트에 실행되고 결과가 사용자 공간으로 올라가는 흐름
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 10~11쪽(verifier·동적 적재·JIT·커널 안 필터링), 3쪽(맵은 프로그램과 사용자 공간이 공유), 본문 §4
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, BAD, INFO, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 940, 500
d = D(W, H, "LEARNING EBPF · 01-01 §4", "프로그램 하나가 적재되어 실행되는 길",
      "바이트코드가 verifier 와 JIT 를 거쳐 이벤트에서 실행되고 골라낸 데이터가 올라가는 흐름")

for y, h, name in ((92, 108, "사용자 공간"), (212, 212, "커널")):
    d.box(16, y, 908, h, PAPER, RULE, 1.0, 8)
    d.t(32, y + 20, name, 13, MUTED, KR, "start", 600)

def card(x, y, w, h, lines, tone=None):
    if tone:
        d.tone(x, y, w, h, tone, r=6, op="14", sw=1.3)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 0.9, 6)
    for k, (txt, size, col) in enumerate(lines):
        fam = KR if any("가" <= c <= "힣" for c in txt) else MONO
        d.t(x + w / 2, y + 22 + k * 22, txt, size, col, fam, "middle", 600 if k < 2 else 400)

W1, STEP, X0 = 148, 184, 32
xs = [X0 + i * STEP for i in range(5)]
card(xs[0], 124, W1, 56, [("eBPF 프로그램", 13, INFO), ("바이트코드", 13, INK)])
card(xs[3], 124, W1, 56, [("프로세스 A · B", 13, INK), ("openat()", 13, INK)])
card(xs[4], 124, W1, 56, [("eBPF 도구", 13, INK), ("골라낸 것만 수신", 12, OK)])

card(xs[0], 252, W1, 84, [("01 적재 요청", 13, INFO), ("bpf()", 14, INK), ("재부팅 없음", 12, MUTED)])
card(xs[1], 252, W1, 84, [("02 검증", 13, ACC), ("verifier", 14, INK), ("멈춤·루프·침범", 12, MUTED)], ACC)
card(xs[2], 252, W1, 84, [("03 JIT 컴파일", 13, OK), ("기계어", 14, INK), ("CPU 직접 실행", 12, MUTED)])
card(xs[3], 252, W1, 84, [("04 이벤트 부착", 13, OK), ("파일 열기", 14, INK), ("호출마다 실행", 12, MUTED)])
card(xs[4], 252, W1, 84, [("05 결과 전달", 13, OK), ("필터·BPF 맵", 14, INK), ("커널 안에서 선별", 12, MUTED)])
card(xs[1], 368, W1, 44, [("거부 · 적재 안 됨", 13, BAD)], BAD)

d.arrow([(xs[0] + 74, 182), (xs[0] + 74, 249)], INFO, "info", 1.4)
for i in range(4):
    d.arrow([(xs[i] + W1 + 3, 294), (xs[i + 1] - 3, 294)], MUTED, "ar", 1.4)
d.t(xs[1] + W1 + 18, 282, "통과", 12, OK, KR, "middle")
d.arrow([(xs[1] + 74, 338), (xs[1] + 74, 365)], BAD, "bad", 1.4)
d.arrow([(xs[3] + 74, 182), (xs[3] + 74, 249)], MUTED, "ar", 1.4)
d.t(xs[3] + 88, 232, "이벤트", 12, INK, KR, "start")
d.arrow([(xs[4] + 74, 250), (xs[4] + 74, 183)], OK, "ok", 1.4)
d.t(xs[4] + 62, 232, "데이터", 12, OK, KR, "end")

d.legend(444, [("적재 요청", INFO), ("검증", ACC), ("실행·전달", OK), ("거부", BAD)])
d.save("01-01.ebpf-load-process.svg")
