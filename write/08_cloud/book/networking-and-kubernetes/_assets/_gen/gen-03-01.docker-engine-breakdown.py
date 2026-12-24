# 03-01.docker-engine-breakdown — runc 는 떠나고 shim 이 남는다
# 본문 요구: 시작 호출 docker run 과 다섯 부품(dockerd · containerd · containerd-shim-runc-v2(shim) · runc · 컨테이너)의
#           호출 순서, runc 기동 후 종료(daemonless, 레일 절단)와 shim 부모 잔류(stdio·종료 상태 보고)
# 타입 스펙: type-sequence.md — 레인의 '끝나는 지점'이 요점이므로 runc 레일만 기동 완료 지점에서 X 로 절단하고
#           shim 은 부모로 끝까지 잇는다(뒤 점선 비침 제거). 존속하는 막대 하나가 이 도식의 focal.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, Seq, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 748
d = Seq(W, H, "DOCKER ENGINE · RUNC LEAVES, SHIM STAYS",
        "runc 는 컨테이너를 띄우고 떠나고, containerd-shim 이 부모로 남는다",
        "시작 호출 docker run 뒤 dockerd, containerd, containerd-shim-runc-v2(shim), runc, 컨테이너 다섯 레인의 호출 순서. "
        "runc 레일만 기동 완료 후 X 표시로 완전히 끊기고(daemonless), shim 은 부모로 끝까지 남아 입출력(stdio)과 종료 상태 보고를 맡는다.",
        lead="시작: docker run — runc 레일은 기동 직후 완전히 끊기고(daemonless) shim 이 부모로 끝까지 남는다")

# 5레인 배치 (좌측에 docker run 진입 화살표 공간 확보, 4px 배수)
LANES = [
    ("dockerd", "요청 수신", 156, 148),
    ("containerd", "생애주기 관리", 332, 148),
    ("containerd-shim-runc-v2", "shim · 부모로 잔류", 512, 180),
    ("runc", "기동 후 종료", 692, 148),
    ("컨테이너", "프로세스", 868, 148),
]
LANE_H, Y0 = 52, 104
LX = {}
for nm, sub, x, lw in LANES:
    LX[nm] = x
    d.box(x - lw // 2, Y0, lw, LANE_H, PAPER2, RULE, 1.0, 6)
    nm_mono = all(ord(ch) < 128 for ch in nm)
    nm_sz = 11 if len(nm) > 16 else (12 if nm_mono else 13)
    d.t(x, Y0 + 22, ddx.fit(nm, nm_sz, lw - 12, nm),
        nm_sz, INK, MONO if nm_mono else KR, "middle", 600)
    d.t(x, Y0 + 42, ddx.fit(sub, 13, lw - 12, sub), 13, MUTED, KR)

LANE_TOP = Y0 + LANE_H  # 156
DK, CT, SH, RC, PR = (
    LX["dockerd"], LX["containerd"], LX["containerd-shim-runc-v2"], LX["runc"], LX["컨테이너"]
)

SEGS = [
    (172, 344, "시작: docker run — 위임 · shim 기동"),
    (360, 476, "컨테이너 생성 — runc 호출 · 커널 격리"),
    (492, 656, "runc 종료(daemonless) · shim 부모 잔류"),
]
Y_END = 672
for a, b, lab in SEGS:
    ddx.band(d, a, b, lab)

# 레일 그리기
# 1) dockerd · containerd · 컨테이너: 끝까지 존속
for x in (DK, CT, PR):
    d.line(x, LANE_TOP + 6, x, Y_END, RULE, 1.0, "3 6")

# 2) shim: 기동 시점(y=320) 전까지만 점선 → 이후 불투명한 focal 막대로 이어 뒤 점선 비침 제거
SH_START = 320
d.line(SH, LANE_TOP + 6, SH, SH_START, RULE, 1.0, "3 6")
d.o.append(
    f'<rect x="{SH-5}" y="{SH_START}" width="10" height="{Y_END-SH_START}" rx="3" '
    f'fill="{ACC}38" stroke="{ACC}" stroke-width="1.2"/>'
)

# 3) runc: 호출 시점(y=404) 전까지만 점선 → 활성 막대(404..536) → 기동 완료 직후 X 로 완전 절단
RC_START, RC_END = 404, 536
d.line(RC, LANE_TOP + 6, RC, RC_START, RULE, 1.0, "3 6")
d.o.append(
    f'<rect x="{RC-4}" y="{RC_START}" width="8" height="{RC_END-RC_START}" rx="2" '
    f'fill="{INFO}28" stroke="{INFO}" stroke-width="1.0"/>'
)
# 절단 표시 (붉은 X + 아래 점선 없음)
X_CY = 552
d.line(RC - 9, X_CY - 9, RC + 9, X_CY + 9, BAD, 2.2)
d.line(RC + 9, X_CY - 9, RC - 9, X_CY + 9, BAD, 2.2)
d.t(RC, 580, "runc 종료 (daemonless)", 13, BAD, KR, "middle", 600)

# 시작 호출: docker run 진입 화살표 (좌측 트리거 → dockerd, Band 1 제목 y=192 와 충분한 간격)
d.o.append(f'<circle cx="44" cy="236" r="4" fill="{INFO}"/>')
d.path(f"M 48 236 L {DK - 12} 236", INFO, 1.6, m="info")
d.t(96, 222, "docker run", 12, INFO, MONO, "middle", 600)
d.t(96, 256, "사용자 요청", 13, MUTED, KR, "middle")

def msg(a, b, y, label, c, mk, dash=None):
    dirn = 1 if b > a else -1
    d.path(f"M {a+10*dirn} {y} L {b-12*dirn} {y}", c, 1.5, m=mk, dash=dash)
    d.t((a + b) // 2, y - 12, label, 13, c, KR, "middle", 600)

msg(DK, CT, 276, "1 실행 요청 위임", INFO, "info")
msg(CT, SH, SH_START, "2 shim 기동", INFO, "info")
msg(SH, RC, RC_START, "3 runc 호출", INFO, "info")
msg(RC, PR, 452, "4 cgroup·ns 생성", INFO, "info")
msg(RC, SH, RC_END, "5 runc 완료 · 종료", MUTED, "ar", "6 5")
msg(SH, PR, 632, "6 부모 유지 · stdio · 종료 상태", ACC, "acc")

d.legend(692, [
    ("호출", INFO),
    ("끝까지 남는 부모 (focal)", ACC),
    ("기동 후 종료 (runc)", BAD),
])
d.save("03-01.docker-engine-breakdown.svg")
print("ok docker-engine-breakdown")
