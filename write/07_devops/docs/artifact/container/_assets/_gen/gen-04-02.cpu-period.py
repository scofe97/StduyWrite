# 타입 스펙: type-gantt
# 04-02.cpu-period — cpu.max 50000 100000 아래에서 프로세스가 CPU 를 받은 구간(막대)과 못 받은 구간(빈칸)
# 값 출처: 04-02 실습의 한 번 실행 출력(run.out). 두 실험은 시각 원점이 서로 다르다.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, INK, MUTED, RULE, ACC, BAD, INFO, OK, KR, MONO

ONE = [(0.0, 52.8), (105.2, 155.8), (203.7, 253.8), (304.3, 354.8), (402.7, 452.8)]  # run.out:186-190
A = [(6.4, 22.3), (43.2, 66.3), (141.3, 165.3), (243.8, 270.3), (344.2, 367.3), (444.2, 467.3)]  # run.out:203-208
B = [(6.6, 24.3), (43.2, 69.3), (141.3, 168.3), (243.8, 267.3), (344.2, 370.3), (444.2, 471.3)]  # run.out:212-217

W, H = 960, 456
d = D(W, H, "DEVOPS · CONTAINER · 04-02", "cpu.max 50000 100000 이 만드는 실행과 정지",
      "100ms 마다 50ms 분량을 쓰면 멈춘다. 프로세스가 둘이면 같은 50ms 를 나눠 각각 약 25ms 만 실행한다",
      lead="막대 = CPU 를 받은 구간(길이 ms) · 빈칸 = 못 받은 구간 · 처음 500ms")

X0, PX = 176, 1.5  # 1ms = 1.5px, 0~500ms -> 176~926
def X(ms):
    return round(X0 + ms * PX, 1)

for ms in range(0, 501, 100):
    d.line(X(ms), 124, X(ms), 340, RULE, 0.8, "3 5")
    d.t(X(ms), 360, f"{ms} ms", 12, MUTED, MONO)

def lane(y, name, segs, color, label_y):
    d.t(24, y + 17, name, 13, INK, KR, "start", 600)
    d.line(X(0), y + 12, X(500), y + 12, BAD, 0.8, "2 4")
    for s, e in segs:
        d.o.append(f'<rect x="{X(s)}" y="{y}" width="{round((e - s) * PX, 1)}" height="24" rx="3" fill="{PAPER}"/>')
        d.o.append(f'<rect x="{X(s)}" y="{y}" width="{round((e - s) * PX, 1)}" height="24" rx="3" fill="{color}33" stroke="{color}" stroke-width="1.2"/>')
        d.t((X(s) + X(e)) / 2, label_y, f"{e - s:.1f}", 12, INK, MONO)

d.t(24, 108, "프로세스 1개", 13, OK, KR, "start", 600)
d.t(926, 108, "nr_throttled 5 · throttled_usec 249290", 13, MUTED, MONO, "end")  # run.out:196-197
lane(132, "단독", ONE, OK, 176)

d.line(24, 200, 936, 200, RULE, 0.8)
d.t(24, 224, "프로세스 2개 (같은 cgroup)", 13, INFO, KR, "start", 600)
d.t(926, 224, "nr_throttled 6 · throttled_usec 786333", 13, ACC, MONO, "end", 600)  # run.out:223-224
lane(256, "A", A, INFO, 248)
lane(296, "B", B, INFO, 336)

d.legend(384, [("단독 실행", OK), ("둘이 실행", INFO), ("대기 구간", BAD), ("주목 값", ACC)])
out = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-02.cpu-period.svg")
d.save(out)
print("ok gen-04-02.cpu-period")
