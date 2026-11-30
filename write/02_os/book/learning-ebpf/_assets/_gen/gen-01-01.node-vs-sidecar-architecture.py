# 타입 스펙: type-architecture — 사이드카가 빠진 채굴 앱의 마이닝 풀 연결을 사이드카 도구와 커널 eBPF 정책이 각각 보는 범위
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 12~13쪽 Figure 1-4(노드의 모든 컨테이너가 커널 공유)·15쪽(채굴 앱·마이닝 풀·호스트 전체 트래픽 단속, "could easily be stopped")
# 원서는 채굴 앱을 호스트에 배포한다고만 쓴다. Pod C 는 그 앱을 그림에 놓은 자리다
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, BAD, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 940, 486
d = D(W, H, "LEARNING EBPF · 01-01 §5", "채굴 앱의 연결을 누가 보는가",
      "사이드카 기반 도구는 사이드카 없는 채굴 앱을 놓치고 커널 eBPF 정책은 호스트의 모든 트래픽을 본다")

ZW, PW, PG = 440, 128, 12
for zx, title, col in ((20, "사이드카 기반 보안", WARN), (480, "커널 eBPF 보안", OK)):
    d.box(zx, 92, ZW, 332, PAPER, RULE, 1.0, 8)
    d.t(zx + 16, 116, title, 14, col, KR, "start", 600)
    for k, (pod, kind) in enumerate((("Pod A", "앱"), ("Pod B", "앱"), ("Pod C", "채굴 앱"))):
        px = zx + 16 + k * (PW + PG)
        bad = k == 2
        d.box(px, 132, PW, 108, PAPER2, BAD if bad else RULE, 1.0, 6)
        d.t(px + PW / 2, 154, pod, 13, BAD if bad else INK, MONO, "middle", 600)
        d.t(px + PW / 2, 176, kind, 12, BAD if bad else MUTED, KR, "middle")
        if zx == 20:
            if bad:
                d.t(px + PW / 2, 216, "사이드카 없음", 12, BAD, KR, "middle", 600)
            else:
                d.tone(px + 8, 192, PW - 16, 36, WARN, r=4, op="14", sw=1.1)
                d.t(px + PW / 2, 215, "사이드카 감시", 12, WARN, KR, "middle")

cL = 20 + 16 + 2 * (PW + PG) + PW / 2
d.arrow([(cL, 242), (cL, 357)], BAD, "bad", 1.6)
d.tone(cL - 64, 360, 128, 44, BAD, r=6, op="12", sw=1.2)
d.t(cL, 387, "마이닝 풀", 14, BAD, KR, "middle", 600)
d.t(cL - 12, 304, "감시 없이 연결", 13, BAD, KR, "end")

xs = [480 + 16 + k * (PW + PG) + PW / 2 for k in range(3)]
for k, x in enumerate(xs):
    d.arrow([(x, 242), (x, 281)], BAD if k == 2 else MUTED, "bad" if k == 2 else "ar", 1.4)
d.tone(496, 284, 408, 48, ACC, r=6, op="14", sw=1.4)
d.t(700, 313, "호스트 커널 · eBPF 네트워크 정책", 14, ACC, KR, "middle", 600)
d.tone(xs[2] - 64, 360, 128, 44, OK, r=6, op="12", sw=1.2)
d.t(xs[2], 378, "패킷 폐기 가능", 14, OK, KR, "middle", 600)
d.t(xs[2], 396, "마이닝 풀 연결", 12, MUTED, KR, "middle")
d.arrow([(xs[2], 334), (xs[2], 357)], BAD, "bad", 1.4)

d.legend(432, [("사이드카", WARN), ("채굴 연결", BAD), ("eBPF 정책", ACC), ("차단 가능", OK)])
d.save("01-01.node-vs-sidecar-architecture.svg")
