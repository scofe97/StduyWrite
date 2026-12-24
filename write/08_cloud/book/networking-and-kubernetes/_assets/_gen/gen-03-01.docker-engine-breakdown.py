# 03-01.docker-engine-breakdown — runc 는 떠나고 shim 이 남는다
# 본문 요구: 다섯 부품(dockerd · containerd · containerd-shim · runc · 컨테이너)의 호출 순서와
#           runc 종료 · containerd-shim 부모 잔류
# 타입 스펙: type-sequence.md — 레인의 '끝나는 지점'이 요점이므로 runc 레일만 중간에서 끊고
#           shim 은 부모로 끝까지 잇는다. 존속하는 막대 하나가 이 도식의 focal.
import sys
sys.path.insert(0, ".")
import dd, ddx
from dd import D, Seq, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 716
d = Seq(W, H, "DOCKER ENGINE · RUNC LEAVES, SHIM STAYS",
        "runc 는 컨테이너를 띄우고 떠나고, containerd-shim 이 부모로 남는다",
        "dockerd, containerd, containerd-shim, runc, 컨테이너 다섯 레인의 호출 순서. runc 레일만 가운데서 끊기고 shim 은 부모로 끝까지 남아 입출력(stdio)과 종료 상태 보고를 맡는다.",
        lead="시작: docker run — runc 레일만 가운데서 끊기고 shim 은 부모로 끝까지 남는다")

# 5레인 직접 배치 (한글 13px 확보, 폭 168 · 간격 22 · 중심 108, 298, 488, 678, 868)
LANES = [
    ("dockerd", "요청 수신"),
    ("containerd", "생애주기 관리"),
    ("containerd-shim", "부모로 잔류"),
    ("runc", "생성 후 종료"),
    ("컨테이너", "프로세스"),
]
LANE_W, LANE_H, Y0 = 168, 48, 104
SPAN = (W - 48 - 24) - LANE_W  # 760
LX = {}
for i, (nm, sub) in enumerate(LANES):
    x = int(24 + LANE_W / 2 + SPAN * i / (len(LANES) - 1))
    LX[nm] = x
    d.box(x - LANE_W // 2, Y0, LANE_W, LANE_H, PAPER2, RULE, 1.0, 6)
    nm_mono = all(ord(ch) < 128 for ch in nm)
    d.t(x, Y0 + 21, ddx.fit(nm, 12 if nm_mono else 13, LANE_W - 14, nm),
        12 if nm_mono else 13, INK, MONO if nm_mono else KR, "middle", 600)
    d.t(x, Y0 + 40, ddx.fit(sub, 13, LANE_W - 14, sub), 13, MUTED, KR)

LANE_TOP = Y0 + LANE_H  # 152
DK, CT, SH, RC, PR = (LX[k] for k in ("dockerd", "containerd", "containerd-shim", "runc", "컨테이너"))

SEGS = [
    (168, 312, "시작: docker run — 위임과 shim 기동"),
    (328, 452, "컨테이너 생성 — runc 호출과 커널 격리"),
    (468, 624, "runc 종료 · shim 잔류"),
]
Y_END = 640
for a, b, lab in SEGS:
    ddx.band(d, a, b, lab)

# 레일 그리기 — runc 만 기동 완료 지점(RC_END=532)에서 절단한다.
RC_END = 532
for x in (DK, CT, SH, PR):
    d.line(x, LANE_TOP + 6, x, Y_END, RULE, 1.0, "3 6")
d.line(RC, LANE_TOP + 6, RC, RC_END, RULE, 1.0, "3 6")
d.line(RC - 16, RC_END, RC + 16, RC_END, BAD, 2.0)
d.t(RC, RC_END + 22, "runc 종료", 13, BAD, KR, "middle", 600)

# containerd-shim 만 기동 시점(y=282)부터 끝까지 존속한다 (focal)
d.o.append(
    f'<rect x="{SH-4}" y="282" width="8" height="{Y_END-282}" rx="3" '
    f'fill="{ACC}33" stroke="{ACC}" stroke-width="1.0"/>'
)

def msg(a, b, y, label, c, mk, dash=None):
    dirn = 1 if b > a else -1
    d.path(f"M {a+10*dirn} {y} L {b-12*dirn} {y}", c, 1.5, m=mk, dash=dash)
    d.t((a + b) // 2, y - 12, label, 13, c, KR, "middle", 600)

msg(DK, CT, 226, "1 실행 요청 위임", INFO, "info")
msg(CT, SH, 282, "2 shim 기동", INFO, "info")
msg(SH, RC, 376, "3 runc 호출", INFO, "info")
msg(RC, PR, 428, "4 cgroup·ns 생성", INFO, "info")
msg(RC, SH, 512, "5 완료 후 종료", MUTED, "ar", "6 5")
msg(SH, PR, 598, "6 부모 유지 · 입출력(stdio)", ACC, "acc")

d.legend(664, [("호출", INFO), ("끝까지 남는 부모", ACC), ("여기서 종료", BAD)])
d.save("03-01.docker-engine-breakdown.svg")
print("ok docker-engine-breakdown")
