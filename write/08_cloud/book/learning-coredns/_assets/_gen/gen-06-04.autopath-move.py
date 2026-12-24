# 06-04 §5 — autopath 는 검색 경로 순회를 네트워크에서 CoreDNS 내부로 옮긴다.
# 원문 근거: 원서 6장 p.40-41 "CoreDNS will figure out the search path on the server side. When it recognizes a query
#            that looks like it is the first in a search ... it will iterate over that search path
#            itself, internally. This is much, much faster because there is no network involved;
#            it's just an internal loop. If it gets a result, it will return a CNAME pointing to that
#            result." / 대가: "To figure out the search path, CoreDNS needs to know the namespace of
#            the client pod. The only information it has on the client pod is the source IP address
#            of the query ... Enabling pods verified mode does this, but it increases the memory" (p.41).
# 타입 스펙: type-swimlane — 레인을 건너는 넘겨받음이 논지이고, 반복이 어느 레인에 있는지가 결론이다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, BAD, OK, KR, MONO

W, H = 880, 540
d = D(W, H, "LEARNING COREDNS · 06-04 §5",
      "반복이 네트워크에서 서버 안으로 옮겨 간다",
      "위 레인은 autopath 없이, 아래 레인은 켜고 난 뒤다. 클라이언트가 하던 검색 경로 순회 5회가 "
      "네트워크 왕복에서 CoreDNS 안의 내부 루프로 자리를 옮겨 왕복이 6회에서 1회로 준다.",
      "주황 상자가 옮겨 간 내부 루프입니다")

LANES = [("BEFORE", "autopath 없이", 116), ("AFTER", "autopath 를 켜고", 260)]
LH = 112
LX = 152

for nm, sub, y in LANES:
    d.box(LX, y, 708, LH, PAPER, RULE, 0.8, 6)
    d.t(20, y + 36, nm, 12, MUTED, MONO, "start", 600)
    d.t(20, y + 58, sub, 12, MUTED, KR, "start")

d.line(LX, 244, 860, 244, RULE, 1.0)

d.box(LX + 20, 140, 164, 60, PAPER2, RULE, 1.0)
d.t(LX + 102, 168, "클라이언트", 14, INK, KR, "middle", 600)
d.t(LX + 102, 188, "검색 경로 순회", 12, MUTED, KR)
d.tone(LX + 232, 140, 200, 60, BAD, 6, "12", 1.4)
d.t(LX + 332, 168, "네트워크 왕복 6회", 14, BAD, KR, "middle", 600)
d.t(LX + 332, 188, "실패 5회 + 성공 1회", 12, BAD, KR)
d.box(LX + 480, 140, 208, 60, PAPER2, RULE, 1.0)
d.t(LX + 584, 168, "CoreDNS", 14, INK, MONO, "middle", 600)
d.t(LX + 584, 188, "질의 6회 처리", 12, MUTED, KR)
d.arrow([(LX + 184, 170), (LX + 228, 170)], MUTED, "ar", 1.4)
d.arrow([(LX + 432, 170), (LX + 476, 170)], MUTED, "ar", 1.4)

d.box(LX + 20, 284, 164, 60, PAPER2, RULE, 1.0)
d.t(LX + 102, 312, "클라이언트", 14, INK, KR, "middle", 600)
d.t(LX + 102, 332, "질의 1회", 12, MUTED, KR)
d.box(LX + 232, 284, 200, 60, PAPER2, RULE, 1.0)
d.t(LX + 332, 312, "네트워크 왕복 1회", 14, OK, KR, "middle", 600)
d.t(LX + 332, 332, "CNAME 과 A 동반", 12, MUTED, KR)
d.tone(LX + 480, 284, 208, 60, ACC, 6, "12", 1.4)
d.t(LX + 584, 310, "CoreDNS", 14, ACC, MONO, "middle", 600)
d.t(LX + 584, 332, "질의 1회 + 내부 루프 5회", 12, ACC, KR)
d.arrow([(LX + 184, 314), (LX + 228, 314)], MUTED, "ar", 1.4)
d.arrow([(LX + 432, 314), (LX + 476, 314)], MUTED, "ar", 1.4)

d.tone(20, 396, 840, 56, ACC, 6, "0E", 1.4)
d.t(440, 420, "대가 · 출발지 IP → 네임스페이스 · pods verified 필요", 13, ACC, KR)
d.t(440, 440, "그 모드의 메모리 · 2~2.5배", 12, MUTED, KR)

d.legend(476, [("옮겨 간 내부 루프", ACC), ("없앤 왕복 5회", BAD), ("남은 왕복 1회", OK)])
d.save("06-04.autopath-move.svg")
