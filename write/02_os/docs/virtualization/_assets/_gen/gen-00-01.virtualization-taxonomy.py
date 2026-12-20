#!/usr/bin/env python3
# 타입 스펙: type-tree
# 가상화 4분류(하드웨어·OS 수준·NFV·VDI)의 추상화 층위와 시리즈 연결 경로 트리
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 556
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · TAXONOMY TREE",
    "가상화 4분류와 시리즈 연결 지도",
    "추상화 대상 기준으로 가상화를 하드웨어(서버) 가상화, OS 수준 가상화(컨테이너), 네트워크 기능 가상화(NFV), 데스크톱 가상화(VDI)로 나누고 각 갈래의 핵심 경계와 시리즈 연결 경로(작성 완료·예정·범위 밖)를 잇는다.",
    "무엇을 추상화하는지에 따라 4분류로 나뉘며, 이 시리즈는 서버·커널·클라우드 원리 중심으로 범위를 잡습니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 좌표 공식 (4의 배수, 폭 2종만 사용: Root 288, 노드 216)
ROOT_W, ROOT_H = 288, 56
ROOT_X, ROOT_Y = 336, 104  # 중심 480

COL_X0 = 24
COL_W = 216
COL_GAP = 16
COL_STRIDE = COL_W + COL_GAP  # 232 -> 끝 24 + 3*232 + 216 = 936
CX = [COL_X0 + i * COL_STRIDE + COL_W // 2 for i in range(4)]  # [132, 364, 596, 828]

BUS_Y = 184
T1_Y, T1_H = 208, 60  # 208..268
T2_Y, T2_H = 300, 64  # 300..364
T3_Y, T3_H = 396, 56  # 396..452

# 1) 직교 트리 연결선 (노드보다 먼저 그림)
d.line(480, ROOT_Y + ROOT_H, 480, BUS_Y, MUTED, 1.2)
d.line(CX[0], BUS_Y, CX[3], BUS_Y, MUTED, 1.2)

branch_colors = [
    (ACC, "acc"),
    (OK, "ok"),
    (INFO, "info"),
    (WARN, "warn"),
]
for i, cx in enumerate(CX):
    c, m = branch_colors[i]
    dash = "4 3" if i == 3 else None
    d.arrow([(cx, BUS_Y), (cx, T1_Y - 2)], c=c, m=m, sw=1.3, dash=dash)
    d.arrow([(cx, T1_Y + T1_H), (cx, T2_Y - 2)], c=c, m=m, sw=1.3, dash=dash)
    d.arrow([(cx, T2_Y + T2_H), (cx, T3_Y - 2)], c=c, m=m, sw=1.3, dash=dash)

# 2) Root 노드
d.box(ROOT_X, ROOT_Y, ROOT_W, ROOT_H, PAPER2, INK, 1.1, r=6)
d.t(480, ROOT_Y + 24, "가상화 (Virtualization)", 14, INK, KR, "middle", 600)
d.t(480, ROOT_Y + 44, "추상화 대상 기준 4분류", 13, MUTED, KR, "middle", 400)

# 3) Tier 1: 4분류 (focal 은 Col 0 단 1곳)
t1_nodes = [
    ("하드웨어(서버) 가상화", "물리 서버 분할", ACC, True),
    ("OS 수준 가상화", "컨테이너", OK, False),
    ("네트워크 기능 가상화", "NFV", INFO, False),
    ("데스크톱 가상화", "VDI", WARN, False),
]
for i, (title, sub, tc, focal) in enumerate(t1_nodes):
    x = COL_X0 + i * COL_STRIDE
    cx = CX[i]
    if focal:
        d.tone(x, T1_Y, COL_W, T1_H, ACC, r=6, op="14", sw=1.4)
    else:
        d.tone(x, T1_Y, COL_W, T1_H, tc, r=6, op="10", sw=1.0)
    d.t(cx, T1_Y + 26, title, 14, ACC if focal else INK, fam_of(title), "middle", 600)
    d.t(cx, T1_Y + 46, sub, 13, tc, fam_of(sub), "middle", 500)

# 4) Tier 2: 추상화 층위 · 핵심 경계
t2_nodes = [
    ("하이퍼바이저 · 게스트 OS", "CPU · 메모리 · I/O"),
    ("단일 호스트 커널 공유", "namespace · cgroup"),
    ("전용 미들박스 대체", "방화벽·로드밸런서·NAT"),
    ("원격 데스크톱 OS", "화면 프로토콜 전달"),
]
for i, (title, sub) in enumerate(t2_nodes):
    x = COL_X0 + i * COL_STRIDE
    cx = CX[i]
    d.box(x, T2_Y, COL_W, T2_H, PAPER2, RULE, 0.9, r=6)
    d.t(cx, T2_Y + 26, title, 13, INK, fam_of(title), "middle", 600)
    d.t(cx, T2_Y + 48, sub, 13, MUTED, fam_of(sub), "middle", 400)

# 5) Tier 3: 말단 노드 — 저장소 · 시리즈 연결 경로 (미작성 장 (예정) 명시)
t3_nodes = [
    ("시리즈 정본", "01~03장 · 05장(예정)", ACC),
    ("04장(예정) + 커널 연계", "02_os/docs/kernel/", OK),
    ("05장(예정) 층위 구분", "네트워크 책 04-04 연계", INFO),
    ("시리즈 범위 밖", "개념 경계만 명시", WARN),
]
for i, (title, sub, tc) in enumerate(t3_nodes):
    x = COL_X0 + i * COL_STRIDE
    cx = CX[i]
    d.tone(x, T3_Y, COL_W, T3_H, tc, r=6, op="0D", sw=0.8)
    d.t(cx, T3_Y + 24, title, 13, INK, fam_of(title), "middle", 600)
    d.t(cx, T3_Y + 44, sub, 13, tc, fam_of(sub), "middle", 500)

# 03장 경계 기술 보조 주석 (하드웨어 가상화 ↔ 컨테이너 사이 샌드박스·경량 VM 뉘앙스)
d.t(
    480,
    480,
    "※ 03장 경계 기술: microVM(03-01) · Kata/gVisor 샌드박스(03-02) · HVF/WSL2(03-03)",
    13,
    MUTED,
    KR,
    "middle",
    400,
)

# 범례 (y=508, 바닥 여백 24px >= 16px)
d.legend(
    508,
    [
        ("시리즈 핵심 (정본)", ACC),
        ("시리즈 포함·연계", OK),
        ("층위 구분 연계", INFO),
        ("범위 밖 (점선)", WARN),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.virtualization-taxonomy.svg"))
print("wrote:", out)
