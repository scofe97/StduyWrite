# 01-02 §3 부팅 target 그래프에서 timers.target 의 자리 (bootup(7) 구조도에서 줄기만 남김).
# 타입 스펙: type-flowchart — 먼저 도달하는 target 에서 나중 target 으로 가는 방향 그래프를 세로로 편다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 880, 560
d = D(W, H, "SYSTEMD · BOOT TARGETS",
      "부팅 target 그래프에서 timers.target 의 자리",
      "sysinit.target 에서 basic.target 을 거쳐 multi-user.target 과 graphical.target 으로 가는 줄기와, basic.target 이 순서 없이 끌어오는 timers.target 의 위치.",
      "timers.target 은 basic.target 앞이 아니라 basic.target 이 순서 없이 끌어옵니다")

NW, NH = 208, 44
CX = 440
XS = [200, 440, 680]
Y1, Y2, Y3, Y4, Y5 = 100, 188, 276, 364, 452

def node(cx, y, name, col=None, focal=False):
    x = cx - NW // 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    elif col:
        d.tone(x, y, NW, NH, col, r=6, op="12", sw=1.1)
    else:
        d.box(x, y, NW, NH, PAPER2, RULE, 1.0, 6)
    d.t(cx, y + 28, name, 13, ACC if focal else INK, MONO, "middle", 600)

# 커넥터 먼저
d.path(f"M {CX} {Y1 + NH} L {CX} {Y1 + NH + 22}", MUTED, 1.4)
d.path(f"M {XS[0]} {Y1 + NH + 22} L {XS[2]} {Y1 + NH + 22}", MUTED, 1.4)
for x in XS:
    d.arrow([(x, Y1 + NH + 22), (x, Y2 - 2)], MUTED, "ar", 1.4)
# basic.target 앞에서 순서를 거는 것은 paths·sockets 뿐이다(units/basic.target 의 After=). timers 는 Wants= 만.
for x in XS[:2]:
    d.path(f"M {x} {Y2 + NH} L {x} {Y2 + NH + 22}", MUTED, 1.4)
d.path(f"M {XS[0]} {Y2 + NH + 22} L {XS[1]} {Y2 + NH + 22}", MUTED, 1.4)
d.arrow([(CX, Y2 + NH + 22), (CX, Y3 - 2)], MUTED, "ar", 1.4)
d.arrow([(CX, Y3 + NH), (CX, Y4 - 2)], MUTED, "ar", 1.4)
d.arrow([(CX, Y4 + NH), (CX, Y5 - 2)], MUTED, "ar", 1.4)

node(CX, Y1, "sysinit.target", INFO)
node(XS[0], Y2, "paths.target")
node(XS[1], Y2, "sockets.target")
node(XS[2], Y2, "timers.target", focal=True)
node(CX, Y3, "basic.target", INFO)

# basic.target 이 timers.target 을 Wants= 로 끌어온다 — 순서는 걸지 않는 점선
d.path(f"M {CX + NW // 2} {Y3 + NH // 2} L {XS[2]} {Y3 + NH // 2} L {XS[2]} {Y2 + NH + 2}", MUTED, 1.4, m="ar", dash="5 4")
d.t(XS[2] + 12, Y2 + NH + 38, "Wants= · 순서 없음", 13, MUTED, KR, "start")
node(CX, Y4, "multi-user.target", OK)
node(CX, Y5, "graphical.target", OK)

# default.target: 둘 중 하나의 별칭
DX, DW = 624, 208
d.box(DX, Y4, DW, NH, PAPER2, RULE, 1.0, 6)
d.t(DX + DW // 2, Y4 + 28, "default.target", 13, INK, MONO, "middle", 600)
d.arrow([(DX - 2, Y4 + NH // 2), (CX + NW // 2 + 2, Y4 + NH // 2)], MUTED, "ar", 1.4, "5 4")
DXC = DX + DW // 2
d.path(f"M {DXC} {Y4 + NH} L {DXC} {Y5 + NH // 2} L {CX + NW // 2 + 2} {Y5 + NH // 2}", MUTED, 1.4, m="ar", dash="5 4")
d.t(DXC + 12, Y4 + 86, "둘 중 하나의 별칭", 13, MUTED, KR, "start")

d.legend(520, [("먼저 도달하는 target", INFO), ("부팅 목표 target", OK), ("2절의 타이머가 걸리는 곳", ACC)])
d.save("01-02.boot-targets.svg")
