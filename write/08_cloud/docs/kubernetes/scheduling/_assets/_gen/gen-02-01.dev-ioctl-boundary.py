# -*- coding: utf-8 -*-
"""비권한 GPU 파드의 /dev/nvidia0 ioctl 경로와 공유 커널 탈출 경계.

# 타입 스펙: type-architecture
"""
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 536
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "TRUST BOUNDARY · DEV IOCTL ESCAPE",
    "비권한 GPU 파드도 공유 커널 드라이버에 닿습니다",
    "Container Toolkit이 마운트한 /dev/nvidia0 문자 장치로 보낸 ioctl이 namespace·cgroup 경계를 건너 호스트 커널 드라이버에 직통하는 구조입니다.",
    lead="privileged 없이도 /dev/nvidia0 창구가 호스트 커널과 직결됩니다",
)

# 2 flat zones: Container Sandbox (left) & Host OS / Kernel (right)
d.zone(24, 108, 428, 324, "CONTAINER SANDBOX (UNPRIVILEGED)", size=12, c=MUTED)
d.zone(492, 108, 444, 324, "HOST OS KERNEL (SHARED)", size=12, c=BAD)

# Boundary wall at x=472
d.line(472, 108, 472, 432, ACC, 1.4, "6,4")
d.t(472, 456, "점선 = namespace · cgroup 경계", 12, ACC, KR, "middle", 600)

# Left boxes (Container)
APP   = (52, 168, 176, 80)   # center x=140, y=208
LIB   = (52, 296, 176, 80)   # center x=140, y=336
DEVF  = (268, 224, 160, 96)  # center x=348, y=272 (FOCAL)

# Right boxes (Host Kernel)
VFS   = (520, 224, 172, 96)  # center x=606, y=272
DRV   = (724, 168, 188, 112) # center x=818, y=224
HOST  = (724, 316, 188, 92)  # center x=818, y=362

# Connectors (z-order)
# App -> libcuda.so
d.arrow([(140, 248), (140, 294)], INFO, "info", 1.4)
# libcuda.so -> /dev/nvidia0
d.path("M 228 336 H 340 Q 348 336 348 328 V 322", INFO, 1.4, m="info")
# /dev/nvidia0 -> VFS ioctl (crosses trust boundary!)
d.arrow([(428, 272), (518, 272)], ACC, "acc", 1.6)
# VFS -> NVIDIA Kernel Driver
d.path("M 692 260 H 712 Q 720 260 720 252 V 232 Q 720 224 722 224", BAD, 1.5, m="bad")
# Driver flaw -> Host Kernel Privilege Escalation
d.arrow([(818, 280), (818, 314)], BAD, "bad", 1.6)

# Boxes
ax, ay, aw, ah = APP
d.box(ax, ay, aw, ah, PAPER2, INFO, sw=1.1, r=6)
d.t(ax + aw // 2, ay + 32, "컨테이너 프로세스", 13, INK, KR, "middle", 600)
d.t(ax + aw // 2, ay + 54, "privileged: false", 12, OK, MONO, "middle", 500)

lx, ly, lw, lh = LIB
d.box(lx, ly, lw, lh, PAPER2, INFO, sw=1.1, r=6)
d.t(lx + lw // 2, ly + 32, "마운트된 libcuda.so", 13, INK, KR, "middle", 600)
d.t(lx + lw // 2, ly + 54, "유저 공간 CUDA API", 12, MUTED, KR, "middle", 400)

fx, fy, fw, fh = DEVF
d.tone(fx, fy, fw, fh, ACC, r=6, op="16", sw=1.4)
d.t(fx + fw // 2, fy + 34, "/dev/nvidia0", 14, INK, MONO, "middle", 600)
d.t(fx + fw // 2, fy + 56, "Major 195 · Minor 0", 12, ACC, MONO, "middle", 600)
d.t(fx + fw // 2, fy + 76, "커널 드라이버 창구", 12, MUTED, KR, "middle", 400)

vx, vy, vw, vh = VFS
d.box(vx, vy, vw, vh, PAPER2, WARN, sw=1.1, r=6)
d.t(vx + vw // 2, vy + 36, "커널 VFS · 장치 분기", 13, INK, KR, "middle", 600)
d.t(vx + vw // 2, vy + 58, "ioctl(fd, cmd, arg)", 12, WARN, MONO, "middle", 600)

rx, ry, rw, rh = DRV
d.box(rx, ry, rw, rh, PAPER2, BAD, sw=1.1, r=6)
d.t(rx + rw // 2, ry + 32, "NVIDIA 커널 드라이버", 13, INK, KR, "middle", 600)
d.t(rx + rw // 2, ry + 54, "예: OOB Write · UAF", 12, BAD, KR, "middle", 600)
d.t(rx + rw // 2, ry + 78, "드라이버 입력 처리 결함", 12, MUTED, KR, "middle", 400)

hx, hy, hw, hh = HOST
d.tone(hx, hy, hw, hh, BAD, r=6, op="14", sw=1.2)
d.t(hx + hw // 2, hy + 36, "악용 시 권한 상승", 13, BAD, KR, "middle", 600)
d.t(hx + hw // 2, hy + 58, "컨테이너 탈출 가능성", 12, MUTED, KR, "middle", 400)

# Edge chip
d.t(450, 262, "ioctl", 12, ACC, MONO, "middle", 600)

LEG_Y = 484
d.legend(LEG_Y, [
    ("유저 공간 호출", INFO),
    ("장치 파일 진입점", ACC),
    ("커널 IOCTL 분기", WARN),
    ("커널 메모리 침해", BAD),
])

d.save("02-01.dev-ioctl-boundary.svg")
