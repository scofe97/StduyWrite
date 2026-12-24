# 04-02 §2 — 입력 큐잉이 누적되지 않는 쪽. 패브릭이 회선의 N=3배면 한 슬롯 안에 셋을 다 건넌다.
# §1 과 같은 골격·stride 를 쓴다(_cc_04_02_slots). 달라지는 것은 슬롯당 통과 개수(3개)뿐이며, 출력 큐는 별도다.
# 타입 스펙: type-data-flow — semantic-patterns 의 "Fan-in queue / bottleneck". 같은 격자에서 입력 병목이 풀린 쪽.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import OK, INFO, ACC
from _cc_04_02_slots import frame, slot, out_arrow, bottom_banner, LEGEND_Y

d = frame(
    "COMPUTER NETWORKING TOP-DOWN · 04-02 §2",
    "패브릭이 회선의 N배면 슬롯 끝 입력 큐가 0개입니다",
    "§1과 같은 격자에서 패브릭만 N=3배로 높였습니다. 슬롯 안에 셋을 다 건네므로 입력 큐가 누적되지 않습니다.",
    "입력 포트 세 곳에 슬롯마다 패킷이 하나씩 같은 출력으로 도착한다. 패브릭이 회선 속도의 3배로 동작하므로 "
    "슬롯 끝 입력 큐가 매 슬롯 0개가 된다. 다만 출력 포트로 모인 패킷의 출력 큐는 별도다.",
    "패브릭 3×R_line (N=3배)",
    out_sub="출력 큐 별도",
    speed_color=ACC,
    out_color=INFO,
)

slot(d, 0, crossed=3, left=0)
slot(d, 1, crossed=3, left=0)
slot(d, 2, crossed=3, left=0)
out_arrow(d, 2, c=OK)
bottom_banner(d, "슬롯 끝 입력 큐 0개 (출력 큐 별도 · N=3배 가속)", c=ACC, focal=True)

d.legend(LEGEND_Y, [("슬롯 내 3개 통과 · 입력 큐 0", OK), ("N=3배 가속 결과", ACC), ("출력 포트 (출력 큐 별도)", INFO)])
d.save("04-02.fabric-speedup.svg")
