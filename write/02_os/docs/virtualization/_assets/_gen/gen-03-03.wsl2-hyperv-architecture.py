#!/usr/bin/env python3
# 타입 스펙: type-architecture
# Windows WSL2 경량 유틸리티 VM 구조와 ext4.vhdx 네이티브 경로 vs /mnt/c 9P 크로스 OS 경계 대비
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 608
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-03 · ARCHITECTURE",
    "WSL2 경량 유틸리티 VM과 파일시스템 경계",
    "Windows 호스트(NT·NTFS plan9 서버·Docker CLI)와 Hyper-V 위 WSL2 경량 유틸리티 VM(docker-desktop·사용자 배포판이 공유 Linux 커널·VFS 위에서 ext4.vhdx 또는 /mnt/c 9P로 분기)의 요청·파일 경계를 대비한다.",
    "두 배포판은 공유 커널 위에서 ext4.vhdx로 빠르게 접근할 수도 있고, /mnt/c 9P 경계를 넘어 느리게 접근할 수도 있습니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 좌표 공식 (전부 4의 배수)
# 좌우 두 Flat Zone (중앙 복도 268..380 = 112px, 중앙 x=324)
LZ_X, LZ_Y, LZ_W, LZ_H = 20, 156, 248, 316    # 끝 268, 바닥 472
RZ_X, RZ_Y, RZ_W, RZ_H = 380, 156, 560, 316   # 끝 940, 바닥 472

# 좌측 노드 (폭 216, x=36..252, cx=144)
LNW, NH = 216, 60
LX = 36
LCX = LX + LNW // 2  # 144

# 우측 노드 (1행·3행 2열, 폭 224, 2행 공유 커널 띠 폭 520)
RNW = 224
RX1 = 400            # 400..624, cx=512
RX2 = 696            # 696..920, cx=808
RCX1 = RX1 + RNW // 2  # 512
RCX2 = RX2 + RNW // 2  # 808

Y1 = 188             # 1행 (mid=218, 하단 248)
KY = 288             # 2행 공유 커널 띠 (높이 48, 하단 336)
KH = 48
Y3 = 392             # 3행 (mid=422, 하단 452)
M1 = Y1 + NH // 2    # 218
M3 = Y3 + NH // 2    # 422

# 시작 트리거 칩 (존 라벨 x=32..191 우측인 x=208에 화살표 정렬, y=92..120)
TRIG_AX = 208
TRIG_W, TRIG_H = 192, 28
TRIG_X, TRIG_Y = TRIG_AX - TRIG_W // 2, 92    # 112..304

# 하단 Hyper-V 플랫폼 띠 (y=492..536)
HV_X, HV_Y, HV_W, HV_H = 20, 492, 920, 44

# 1) Zones 먼저 그림 (z-order: zones -> arrows -> nodes)
# 제목 길이: "Windows 호스트" 11자 -> (248-28)//13 = 16자 이하, 마스크 끝 x=191 < TRIG_AX=220
d.zone(LZ_X, LZ_Y, LZ_W, LZ_H, "Windows 호스트", 13, INFO)
d.zone(RZ_X, RZ_Y, RZ_W, RZ_H, "WSL2 유틸리티 VM (Linux)", 13, OK)

# 시작 트리거 칩
d.tone(TRIG_X, TRIG_Y, TRIG_W, TRIG_H, INFO, r=14, op="18", sw=1.1)
d.t(TRIG_AX, TRIG_Y + 19, "시작: 컨테이너 파일·소켓", 13, INFO, KR, "middle", 600)

# 2) 연결 화살표 (z-order: 노드 상자보다 먼저 그림)
# 시작 -> Docker CLI · IDE (수직 직선, 존 라벨 우측 x=220 통과)
d.arrow([(TRIG_AX, TRIG_Y + TRIG_H), (TRIG_AX, Y1 - 2)], INFO, "info", 1.4)

# 1: Docker CLI · IDE -> docker-desktop (수평 직선, 중앙 x=326)
d.arrow([(LX + LNW, M1), (RX1 - 2, M1)], INFO, "info", 1.5)
d.t(326, M1 - 12, "1 CLI · 프록시", 13, INFO, KR, "middle", 600)

# 두 배포판 -> 공유 Linux 커널 띠 (정적 기반 연결, 번호 없음)
d.arrow([(RCX1, Y1 + NH), (RCX1, KY - 2)], OK, "ok", 1.4)
d.arrow([(RCX2, Y1 + NH), (RCX2, KY - 2)], OK, "ok", 1.4)

# 2a: 공유 커널 -> ext4.vhdx (권장 빠른 경로, 수직 직선 길이 54px)
d.arrow([(RCX2, KY + KH), (RCX2, Y3 - 2)], OK, "ok", 1.5)
d.t(RCX2 + 12, (KY + KH + Y3) // 2 + 4, "2a 빠른 ext4", 13, OK, KR, "start", 600)

# 2b: 공유 커널 -> 9P (/mnt/c) (병목 경로, 수직 직선 길이 54px)
d.arrow([(RCX1, KY + KH), (RCX1, Y3 - 2)], ACC, "acc", 1.6)
d.t(RCX1 + 12, (KY + KH + Y3) // 2 + 4, "2b /mnt/c 접근", 13, ACC, KR, "start", 600)

# 3: 9P (/mnt/c) -> NTFS plan9 서버 (점선 좌향, 중앙 x=326)
d.arrow([(RX1, M3), (LX + LNW + 2, M3)], WARN, "warn", 1.6, dash="4 3")
d.t(326, M3 - 12, "3 9P 경계", 13, WARN, KR, "middle", 600)

# 3) 노드 상자
NODES = [
    # (x, y, w, h, title, sub, color, focal)
    (LX, Y1, LNW, NH, "Docker CLI / IDE", "localhost 프록시", INFO, False),
    (LX, Y3, LNW, NH, "NTFS (C:\\) · plan9 서버", "Windows 디스크", WARN, False),
    (RX1, Y1, RNW, NH, "docker-desktop", "dockerd · 컨테이너", OK, False),
    (RX2, Y1, RNW, NH, "사용자 배포판", "Ubuntu · 리눅스 앱", OK, False),
    (RX1, Y3, RNW, NH, "9P (/mnt/c)", "크로스 OS 병목", ACC, True),
    (RX2, Y3, RNW, NH, "ext4.vhdx", "네이티브 ext4 (가상 디스크)", OK, False),
]

for x, y, nw, nh, title, sub, c, focal in NODES:
    cx = x + nw // 2
    if focal:
        d.tone(x, y, nw, nh, ACC, r=6, op="14", sw=1.4)
    else:
        d.tone(x, y, nw, nh, c, r=6, op="0E", sw=1.1)
    d.t(cx, y + 25, title, 13, ACC if focal else INK, fam_of(title), "middle", 600)
    d.t(cx, y + 46, sub, 13, ACC if focal else MUTED, fam_of(sub), "middle", 600 if focal else 400)

# 2행 공유 Linux 커널 · VFS 띠 (양쪽 배포판 공통 기반)
d.tone(RX1, KY, (RX2 + RNW) - RX1, KH, OK, r=6, op="12", sw=1.2)
d.t((RX1 + RX2 + RNW) // 2, KY + 29, "공유 Linux 커널 · VFS (단일 유틸리티 VM 커널)", 13, INK, KR, "middle", 600)

# 하단 Hyper-V 플랫폼 띠
d.box(HV_X, HV_Y, HV_W, HV_H, PAPER2, RULE, 1.0, r=6)
d.t(HV_X + HV_W // 2, HV_Y + 27, "Hyper-V 하이퍼바이저 · Virtual Machine Platform (VT-x, AMD-V)", 13, INK, KR, "middle", 600)

# 4) 범례 (y=560, 바닥 여백 24px >= 16px)
d.legend(
    560,
    [
        ("Windows 호스트", INFO),
        ("WSL2 네이티브", OK),
        ("9P 경계 (점선)", WARN),
        ("/mnt/c 병목 (핵심)", ACC),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-03.wsl2-hyperv-architecture.svg"))
print("wrote:", out)
