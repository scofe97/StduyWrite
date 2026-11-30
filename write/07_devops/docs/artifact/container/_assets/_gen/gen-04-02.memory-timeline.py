# 타입 스펙: type-line
# 04-02.memory-timeline — memory.max 64M · swap.max 0 에서 8MiB 씩 잡을 때의 memory.current 와 memory.events
# 값 출처: 04-02 실습의 한 번 실행 출력(run.out). 줄 번호는 아래 주석.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, RULE, ACC, WARN, BAD, INFO, KR, MONO

# (할당 MiB, memory.current 바이트, memory.events max, oom_kill)
STEPS = [
    (8, 20836352, 0, 0),      # run.out:145
    (16, 29224960, 0, 0),     # run.out:146
    (24, 37613568, 0, 0),     # run.out:147
    (32, 46002176, 0, 0),     # run.out:148
    (40, 54390784, 0, 0),     # run.out:149
    (48, 62779392, 0, 0),     # run.out:150
    (56, 66932736, 3013, 0),  # run.out:151
]
AFTER_BYTES = 4096            # run.out:163
AFTER_MAX, AFTER_KILL = 19238, 1  # run.out:157, 159

W, H = 960, 496
d = D(W, H, "DEVOPS · CONTAINER · 04-02", "memory.max 를 넘는 순간의 값 흐름",
      "8MiB 씩 잡으면 memory.current 가 오르다가 64MiB 요청에서 SIGKILL 로 끝나고 4096바이트로 떨어진다",
      lead="memory.max 64M · memory.swap.max 0 · 값 단위 MiB")

BASE, SCALE = 344, 3  # 1 MiB = 3px
def Y(mib):
    return round(BASE - mib * SCALE, 1)
XS = [136 + i * 96 for i in range(7)]
XKILL, XAFTER = 808, 896

for v in (0, 16, 32, 48):
    d.line(88, Y(v), 928, Y(v), RULE, 0.8)
    d.t(76, Y(v) + 4, str(v), 12, MUTED, MONO, "end")
d.line(88, Y(64), 928, Y(64), WARN, 1.4, "6 4")
d.t(76, Y(64) + 4, "64", 12, WARN, MONO, "end")
d.t(96, Y(64) - 10, "memory.max", 13, WARN, MONO, "start", 600)

pts = " ".join(f"{x},{Y(b / 1048576)}" for x, (_, b, _, _) in zip(XS, STEPS))
d.o.append(f'<polyline points="{pts}" fill="none" stroke="{INFO}" stroke-width="1.8" stroke-linejoin="round"/>')
for x, (_, b, _, _) in zip(XS, STEPS):
    y = Y(b / 1048576)
    d.o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{INFO}"/>')
    d.t(x + 8, y + 28, f"{b / 1048576:.1f}", 13, INK, MONO, "start")

# 64MiB 단계는 표본이 없으므로 선을 잇지 않고 X 로 표시한다
d.line(XKILL, 120, XKILL, BASE, BAD, 1.2, "4 4")
for a, b in (((-8, -8), (8, 8)), ((-8, 8), (8, -8))):
    d.line(XKILL + a[0], Y(64) + a[1], XKILL + b[0], Y(64) + b[1], BAD, 2.4)
d.t(XKILL - 12, 112, "SIGKILL · exit 137", 13, BAD, MONO, "end", 600)
ya = Y(AFTER_BYTES / 1048576)
d.o.append(f'<circle cx="{XAFTER}" cy="{ya - 4}" r="5" fill="{BAD}"/>')
d.t(XAFTER, ya - 18, "4096 B", 13, BAD, MONO, "middle", 600)

# x 축과 카운터 두 줄
for x, (a, _, mx, kill) in zip(XS, STEPS):
    d.t(x, 368, f"{a}", 13, INK, MONO)
    d.t(x, 400, str(mx), 13, WARN if mx else MUTED, MONO)
    d.t(x, 424, str(kill), 13, MUTED, MONO)
d.t(XKILL, 368, "64", 13, BAD, MONO)
d.t(XKILL, 400, "—", 13, MUTED, MONO)
d.t(XKILL, 424, "—", 13, MUTED, MONO)
d.t(XAFTER, 368, "종료 뒤", 13, INK, KR)
d.t(XAFTER, 400, str(AFTER_MAX), 13, WARN, MONO)
d.t(XAFTER, 424, str(AFTER_KILL), 14, ACC, MONO, "middle", 600)
d.t(24, 368, "할당 MiB", 13, MUTED, KR, "start")
d.t(24, 400, "max", 12, MUTED, MONO, "start")
d.t(24, 424, "oom_kill", 12, MUTED, MONO, "start")

d.legend(444, [("memory.current", INFO), ("상한 · max 횟수", WARN), ("강제 종료", BAD), ("주목 값", ACC)])
out = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-02.memory-timeline.svg")
d.save(out)
print("ok gen-04-02.memory-timeline")
