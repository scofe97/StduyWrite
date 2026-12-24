# 03-01.cgroup-namespace-primitives — 두 축 대비 (쓰는 양 / 보는 범위)
# 본문 요구: runc 가 생성 시점에 둘 다 만들고, 그 둘이 컨테이너 프로세스를 규정한다.
#           cgroup v2 컨트롤러는 cpu·memory·io·pids·cpuset 이며 네트워크는 eBPF 가 맡는다.
# 타입 스펙: type-nested.md 의 커널 경계 링 + 두 갈래. 두 축이 대비되는 게 요점이라
#           나란히 같은 크기로 놓고 한 줄 요약을 서로 반대말로 맞춘다.
import sys
sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 684
d = D(W, H, "RUNC · TWO KERNEL PRIMITIVES",
      "runc 가 만드는 두 커널 프리미티브 — 쓰는 양과 보는 범위",
      "cgroup(cpu·memory·io·pids·cpuset, 네트워크는 eBPF)은 얼마나 쓸 수 있는가를, namespace(8종)는 무엇을 볼 수 있는가를 정한다. 게스트 OS 는 없고 호스트 커널을 그대로 쓴다.",
      lead="cgroup 은 얼마나 쓸 수 있는가 · namespace 는 무엇을 볼 수 있는가")

RUNC = (500, 188)
RING = (80, 276, 840, 200)
CG, NS = (290, 396), (710, 396)
PROC = (500, 556)
BW, BH = 340, 104
PW, PH = 360, 84

def box(cx, cy, w, h, t, s, tag, c=None):
    d.box(cx - w // 2, cy - h // 2, w, h, PAPER2, c or RULE, 1.1, 6)
    t_mono = all(ord(ch) < 128 for ch in t)
    s_mono = all(ord(ch) < 128 or ch in "·" for ch in s)
    d.t(cx, cy - 20, ddx.fit(t, 14, w - 20, t), 14, c or INK,
        MONO if t_mono else KR, "middle", 600)
    d.t(cx, cy + 4, ddx.fit(s, 12 if s_mono else 13, w - 18, s),
        12 if s_mono else 13, MUTED, MONO if s_mono else KR)
    d.t(cx, cy + 28, ddx.fit(tag, 13, w - 16, tag), 13, c or SOFT, KR)

ddx.band(d, 104, 616, "게스트 OS 없음 · 호스트 커널 기능 둘로 격리")
rx, ry, rw, rh = RING
d.o.append(
    f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" '
    f'fill="{INFO}06" stroke="{INFO}" stroke-width="1.2" stroke-dasharray="7 6"/>'
)
# 영역 이름은 점선 테두리 안쪽 좌상단에 충분한 여백을 두고 배치한다 (border 겹침 및 화살표 교차 회피)
d.t(rx + 20, ry + 24, "Linux 커널 프리미티브", 13, INFO, KR, "start", 600)

box(*RUNC, PW, PH, "runc", "생성 시점에 둘 다 설정", "OCI low-level 런타임", ACC)
box(*CG, BW, BH, "cgroup", "cpu·memory·io·pids·cpuset", "쓰는 양 · 네트워크는 eBPF", WARN)
box(*NS, BW, BH, "namespace", "8종 · PID·Net·Mount·User 외", "보는 범위 격리", INFO)
box(*PROC, PW, PH, "컨테이너 프로세스", "호스트 커널을 공유", "게스트 OS 없음")

COL = {CG[0]: 412, NS[0]: 588}
for (cx, cy) in (CG, NS):
    x = COL[cx]
    d.path(f"M {x} {RUNC[1]+PH//2+6} L {x} {cy-BH//2-8}", ACC, 1.5, m="acc")
    d.path(f"M {x} {cy+BH//2+6} L {x} {PROC[1]-PH//2-8}", MUTED, 1.5, m="ar")

# 화살표 라벨은 링 테두리 바깥의 빈 구간(y=260, y=498)에 충분한 여백으로 둔다
d.t(400, 260, "생성", 13, ACC, KR, "end", 600)
d.t(600, 260, "생성", 13, ACC, KR, "start", 600)
d.t(400, 498, "제한", 13, MUTED, KR, "end")
d.t(600, 498, "가림", 13, MUTED, KR, "start")

d.legend(632, [("만드는 쪽", ACC), ("쓰는 양", WARN), ("보는 범위", INFO)])
d.save("03-01.cgroup-namespace-primitives.svg")
print("ok cgroup-namespace-primitives")
