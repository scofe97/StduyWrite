# 04-02 §1 — 입력 큐잉이 생기는 쪽. 슬롯마다 셋이 같은 출력으로 도착하고 하나만 패브릭을 건너 잔류 둘이 누적된다.
# 타입 스펙: type-data-flow — semantic-patterns 의 "Fan-in queue / bottleneck".
#           출발지 여럿 · 보이는 큐 슬롯 · 병목 하나 · 슬롯마다 누적되는 잔량.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import OK, WARN, INFO, ACC
from _cc_04_02_slots import frame, slot, out_arrow, bottom_banner, LEGEND_Y

d = frame(
    "COMPUTER NETWORKING TOP-DOWN · 04-02 §1",
    "패브릭이 회선과 같은 속도면 입력 줄이 쌓입니다",
    "슬롯마다 셋이 같은 출력으로 도착하는데 패브릭은 하나만 건넵니다. 남은 둘이 입력 큐에 계속 얹힙니다.",
    "입력 포트 세 곳에 슬롯마다 패킷이 하나씩 같은 출력으로 도착한다. 패브릭이 회선과 같은 속도라 슬롯당 하나만 건너고 "
    "건너지 못한 둘이 입력 큐에 남아 슬롯마다 2, 4, 6개로 누적된다.",
    "패브릭 1×R_line (N=3 입력)",
    out_sub="R_line",
    speed_color=WARN,
    out_color=INFO,
)

slot(d, 0, crossed=1, left=2)
slot(d, 1, crossed=1, left=4)
slot(d, 2, crossed=1, left=6, focal=True)
out_arrow(d, 2, c=OK)
bottom_banner(d, "슬롯마다 3 도착 · 1 통과 → 입력 큐 2 → 4 → 6개 누적", c=ACC, focal=True)

d.legend(LEGEND_Y, [("패브릭 통과", OK), ("입력 큐 잔류", WARN), ("누적 급증", ACC), ("목적지 출력 포트", INFO)])
d.save("04-02.input-queue-buildup.svg")
