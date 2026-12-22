#!/usr/bin/env python3
# 타입 스펙: type-architecture
# Windows WSL2 경량 유틸리티 VM 구조와 단일 공유 커널 기준 파일 경로 분기(ext4.vhdx vs /mnt/c 9P) 대비
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 668
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-03 · ARCHITECTURE",
    "WSL2 경량 유틸리티 VM과 파일시스템 경계",
    "Windows 호스트(Docker CLI named pipe 접속·NTFS plan9 서버·ext4.vhdx 가상 디스크 보관)와 Hyper-V 위 WSL2 경량 유틸리티 VM에서 docker-desktop·사용자 배포판이 단일 공유 Linux 커널 한 점으로 모인 뒤 파일 경로(~ ext4.vhdx vs /mnt/c 9P)로 분기하는 구조.",
    "두 배포판이 단일 공유 커널로 모인 뒤 파일 경로(~ ext4.vhdx 블록 직결 vs /mnt/c 9P 번역)에 따라 속도가 갈립니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 좌표 공식 (전부 4의 배수)
# 좌우 두 Flat Zone (중앙 복도 276..384 = 108px, 중앙 x=330)
LZ_X, LZ_Y, LZ_W, LZ_H = 20, 152, 256, 396    # 20..276, 바닥 548 (NTFS 디스크까지 포함)
RZ_X, RZ_Y, RZ_W, RZ_H = 384, 152, 556, 324   # 384..940, 바닥 476

# 좌측 노드 (폭 224, x=36..260, cx=148)
LNW, NH = 224, 56
LX = 36
LCX = LX + LNW // 2  # 148

# 우측 노드 (1행·3행 2열 폭 212, 2행 중앙 공유 커널 허브 폭 356)
RNW = 212
RX1 = 404              # 404..616, cx=510
RX2 = 708              # 708..920, cx=814
RCX1 = RX1 + RNW // 2  # 510
RCX2 = RX2 + RNW // 2  # 814
RCX = (RCX1 + RCX2) // 2  # 662 (중앙 합류·분기점)

Y1 = 184               # 1행 (mid=212, 바닥=240)
M1 = Y1 + NH // 2      # 212

KX, KW = 484, 356      # 484..840, cx=662
KY, KH = 276, 52       # 276..328

Y3 = 404               # 3행 (mid=432, 바닥=460)
M3 = Y3 + NH // 2      # 432

# 좌측 하단 Windows 디스크(ext4.vhdx 보관 위치) 노드
DK_Y, DK_H = 488, 48   # 488..536, mid=512
DK_M = DK_Y + DK_H // 2  # 512

# 시작 트리거 칩 (Zone 1 라벨 마스크 32..191 우측인 x=212에 화살표 정렬)
TRIG_AX = 212
TRIG_W, TRIG_H = 224, 28
TRIG_X, TRIG_Y = TRIG_AX - TRIG_W // 2, 92    # 100..324, 92..120

# 하단 Hyper-V 플랫폼 띠 (y=564..604)
HV_X, HV_Y, HV_W, HV_H = 20, 564, 920, 40

# 1) Zones 먼저 그림 (z-order: zones -> arrows -> nodes)
d.zone(LZ_X, LZ_Y, LZ_W, LZ_H, "Windows 호스트", 13, INFO)
d.zone(RZ_X, RZ_Y, RZ_W, RZ_H, "WSL2 유틸리티 VM (Linux)", 13, OK)

# 시작 트리거 칩
d.tone(TRIG_X, TRIG_Y, TRIG_W, TRIG_H, INFO, r=14, op="18", sw=1.1)
d.t(TRIG_AX, TRIG_Y + 19, "시작: 컨테이너 실행 · 파일 접근", 13, INFO, KR, "middle", 600)

# 2) 연결 화살표 (z-order: 노드 상자보다 먼저 그림)
# 시작 -> Docker CLI / IDE (수직 직선, 존 라벨 32..191 우측 x=212 통과)
d.arrow([(TRIG_AX, TRIG_Y + TRIG_H), (TRIG_AX, Y1 - 2)], INFO, "info", 1.4)

# 1: Docker CLI / IDE -> docker-desktop (수평 직선, 중앙 x=330, Windows named pipe)
d.arrow([(LX + LNW, M1), (RX1 - 2, M1)], INFO, "info", 1.5)
d.t(330, M1 - 12, "1 named pipe", 13, INFO, KR, "middle", 600)

# 두 배포판 -> 중앙 단일 공유 Linux 커널 한 점(x=646·678)으로 합류 (열 고정 오독 제거)
MERGE_Y = 256
d.arrow([(RCX1, Y1 + NH), (RCX1, MERGE_Y), (RCX - 16, MERGE_Y), (RCX - 16, KY - 2)], OK, "ok", 1.4)
d.arrow([(RCX2, Y1 + NH), (RCX2, MERGE_Y), (RCX + 16, MERGE_Y), (RCX + 16, KY - 2)], OK, "ok", 1.4)

# 중앙 단일 커널(x=662) -> 파일 경로 기준 2a(빠름) / 2b(느림) 분기
SPLIT_Y = 360
# 2b: 파일 경로 /mnt/c -> 9P (/mnt/c) (ACC 병목 경로)
d.arrow([(RCX, KY + KH), (RCX, SPLIT_Y), (RCX1, SPLIT_Y), (RCX1, Y3 - 2)], ACC, "acc", 1.6)
d.t(RCX1 + 12, 390, "2b /mnt/c (느림)", 13, ACC, KR, "start", 600)

# 2a: 파일 경로 ~ -> ext4.vhdx (OK 네이티브 빠른 경로)
d.arrow([(RCX, KY + KH), (RCX, SPLIT_Y), (RCX2, SPLIT_Y), (RCX2, Y3 - 2)], OK, "ok", 1.5)
d.t(RCX2 - 12, 390, "2a 리눅스 ~ (빠름)", 13, OK, KR, "end", 600)

# 3: 9P (/mnt/c) -> NTFS plan9 서버 (점선 좌향, 중앙 x=330)
d.arrow([(RX1, M3), (LX + LNW + 2, M3)], WARN, "warn", 1.6, dash="4 3")
d.t(330, M3 - 12, "3 9P 경계", 13, WARN, KR, "middle", 600)

# ext4.vhdx -> Windows 디스크(NTFS) 가상 디스크 파일 블록 직결 (WSL2 존 아래 y=512 통과, 교차 0)
d.arrow([(RCX2, Y3 + NH), (RCX2, DK_M), (LX + LNW + 2, DK_M)], OK, "ok", 1.4)
d.t(560, DK_M - 12, "가상 디스크 블록 직결 (9P 미경유)", 13, OK, KR, "middle", 600)

# 3) 노드 상자
NODES = [
    # (x, y, w, h, title, sub, color, focal)
    (LX, Y1, LNW, NH, "Docker CLI / IDE", "named pipe 접속", INFO, False),
    (LX, Y3, LNW, NH, "NTFS (C:\\) · plan9 서버", "Windows 파일 9P 중계", WARN, False),
    (RX1, Y1, RNW, NH, "docker-desktop", "dockerd · 컨테이너", OK, False),
    (RX2, Y1, RNW, NH, "사용자 배포판", "Ubuntu · 리눅스 앱", OK, False),
    (RX1, Y3, RNW, NH, "9P (/mnt/c)", "크로스 OS 병목", ACC, True),
    (RX2, Y3, RNW, NH, "ext4.vhdx 마운트", "네이티브 ext4 (고속)", OK, False),
]

for x, y, nw, nh, title, sub, c, focal in NODES:
    cx = x + nw // 2
    if focal:
        d.tone(x, y, nw, nh, ACC, r=6, op="14", sw=1.4)
    else:
        d.tone(x, y, nw, nh, c, r=6, op="0E", sw=1.1)
    d.t(cx, y + 23, title, 13, ACC if focal else INK, fam_of(title), "middle", 600)
    d.t(cx, y + 44, sub, 13, ACC if focal else MUTED, fam_of(sub), "middle", 600 if focal else 400)

# 좌측 하단 Windows 디스크 노드 (ext4.vhdx 가상 디스크 실물 위치)
d.tone(LX, DK_Y, LNW, DK_H, INFO, r=6, op="0E", sw=1.1)
d.t(LCX, DK_Y + 20, "Windows 디스크 (NTFS)", 13, INK, KR, "middle", 600)
d.t(LCX, DK_Y + 40, "ext4.vhdx 가상 디스크 파일", 13, MUTED, KR, "middle", 400)

# 2행 중앙 단일 공유 Linux 커널 · VFS 허브
d.tone(KX, KY, KW, KH, OK, r=6, op="12", sw=1.2)
d.t(RCX, KY + 22, "공유 Linux 커널 · VFS", 13, INK, KR, "middle", 600)
d.t(RCX, KY + 42, "단일 커널 합류 · 파일 경로 기준 분기", 13, MUTED, KR, "middle", 400)

# 하단 Hyper-V 플랫폼 띠
d.box(HV_X, HV_Y, HV_W, HV_H, PAPER2, RULE, 1.0, r=6)
d.t(HV_X + HV_W // 2, HV_Y + 25, "Hyper-V 하이퍼바이저 · Virtual Machine Platform (VT-x, AMD-V)", 13, INK, KR, "middle", 600)

# 4) 범례 (y=620, 바닥 여백 24px >= 16px)
d.legend(
    620,
    [
        ("Windows 호스트", INFO),
        ("WSL2 네이티브", OK),
        ("9P 경계 (점선)", WARN),
        ("/mnt/c 병목 (핵심)", ACC),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-03.wsl2-hyperv-architecture.svg"))
print("wrote:", out)
