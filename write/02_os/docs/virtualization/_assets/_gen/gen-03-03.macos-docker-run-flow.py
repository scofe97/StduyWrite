#!/usr/bin/env python3
# 타입 스펙: type-swimlane
# macOS에서 docker run -v ./src:/app 요청이 3개 레인(호스트·VF/virtio 경계·리눅스 VM)을 건너는 실행 흐름
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 596
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-03 · SWIMLANE",
    "macOS docker run -v 요청·파일 경계 흐름",
    "macOS 호스트의 docker run -v ./src:/app 명령이 다리 1(vsock, 1~4단계)을 통해 Virtualization.framework 경계를 건너 리눅스 VM의 dockerd·containerd·runc와 커널에서 컨테이너를 만들고, 실행 중인 컨테이너 앱의 /app 접근이 다리 2(virtio-fs, 5~7단계)를 통해 호스트 APFS ./src와 왕복하는 7단계 흐름.",
    "다리 1(vsock, 1→4)은 컨테이너 생성 명령을 VM에 전달하고, 다리 2(virtio-fs, 5→7)는 실행 중 /app 파일 I/O를 호스트 APFS와 왕복합니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 좌표 공식 (전부 4의 배수)
DIV_X = 120
LABEL_CX = 60
N_COLS = 5
NODE_W = 144
NODE_H = 64
GAP = 24
STRIDE = NODE_W + GAP        # 168
X0 = 132
NX = [X0 + j * STRIDE for j in range(N_COLS)]   # [132, 300, 468, 636, 804] -> 끝 948
CX = [x + NODE_W // 2 for x in NX]              # [204, 372, 540, 708, 876]

# 상단 2축 다리 그룹 헤더 띠 (y=92..140, 높이 48)
GRP_Y, GRP_H = 92, 48
GRP1_X, GRP1_W = NX[0], (NX[3] + NODE_W) - NX[0]  # 132..780 (폭 648)
GRP2_X, GRP2_W = NX[4], NODE_W                    # 804..948 (폭 144)

LANE_H = 112
LANE_TOP = [196, 308, 420]                      # 바닥 = 532
NODE_Y = [t + 24 for t in LANE_TOP]             # [220, 332, 444]
NODE_MID = [y + NODE_H // 2 for y in NODE_Y]    # [252, 364, 476]

# 구간 경계 x (col 3과 col 4 사이: 780..804의 정중앙)
PHASE_X = 792

# 상단 2축 다리 그룹 헤더 (다리 1: 명령 전달 1→4 vs 다리 2: 파일 공유 5→7)
d.tone(GRP1_X, GRP_Y, GRP1_W, GRP_H, WARN, r=6, op="10", sw=1.1)
d.t(GRP1_X + GRP1_W // 2, GRP_Y + 20, "다리 1: 명령 전달 (1→4)", 13, WARN, KR, "middle", 600)
d.t(GRP1_X + GRP1_W // 2, GRP_Y + 40, "vsock · 컨테이너 생성 경로", 13, MUTED, KR, "middle", 400)

d.tone(GRP2_X, GRP_Y, GRP2_W, GRP_H, ACC, r=6, op="14", sw=1.2)
d.t(GRP2_X + GRP2_W // 2, GRP_Y + 20, "다리 2: 파일 공유", 13, ACC, KR, "middle", 600)
d.t(GRP2_X + GRP2_W // 2, GRP_Y + 40, "virtio-fs (5→7)", 12, ACC, MONO, "middle", 600)

# 시작 요청 트리거 칩 (노드 1의 CX[0]=204에 중앙 정렬, y=152..180)
TRIG_W, TRIG_H = 160, 28
TRIG_X, TRIG_Y = CX[0] - TRIG_W // 2, 152       # x=124..284
d.tone(TRIG_X, TRIG_Y, TRIG_W, TRIG_H, INFO, r=14, op="18", sw=1.1)
d.t(CX[0], TRIG_Y + 19, "시작: docker run -v", 13, INFO, KR, "middle", 600)

# 레인 구분선 및 구간 세로 점선 (상단 그룹 헤더부터 하단 레인까지 연속 구분)
d.line(DIV_X, LANE_TOP[0], DIV_X, LANE_TOP[2] + LANE_H, RULE, 0.9)
d.line(PHASE_X, GRP_Y, PHASE_X, LANE_TOP[2] + LANE_H, ACC, 0.9, dash="4 4")
for y_div in (LANE_TOP[0], LANE_TOP[1], LANE_TOP[2], LANE_TOP[2] + LANE_H):
    d.line(16, y_div, W - 16, y_div, RULE, 0.8)

# 레인 라벨
LANES = [
    ("macOS HOST", "호스트 · XNU", INFO),
    ("VF / VIRTIO", "가상화 경계", ACC),
    ("LINUX VM", "리눅스 커널", OK),
]
for k, (code, name, c) in enumerate(LANES):
    mid = LANE_TOP[k] + LANE_H // 2
    d.t(LABEL_CX, mid - 6, code, 12, c, MONO, "middle", 600)
    d.t(LABEL_CX, mid + 14, name, 13, MUTED, KR, "middle")

# 연결 화살표 (z-order: 노드 상자보다 먼저 그림)
# 트리거 -> 1
d.arrow([(CX[0], TRIG_Y + TRIG_H), (CX[0], NODE_Y[0] - 2)], INFO, "info", 1.3)

# 1(lane0, col0) -> 2(lane1, col1): 우측 출구 -> CX[1] 꺾어 하강 -> 2 상단
d.path(
    f"M {NX[0] + NODE_W},{NODE_MID[0]} H {CX[1] - 8} Q {CX[1]},{NODE_MID[0]} {CX[1]},{NODE_MID[0] + 8} V {NODE_Y[1] - 2}",
    WARN,
    1.4,
    m="warn",
)

# 2(lane1, col1) -> 3(lane2, col2): 우측 출구 -> CX[2] 꺾어 하강 -> 3 상단
d.path(
    f"M {NX[1] + NODE_W},{NODE_MID[1]} H {CX[2] - 8} Q {CX[2]},{NODE_MID[1]} {CX[2]},{NODE_MID[1] + 8} V {NODE_Y[2] - 2}",
    OK,
    1.4,
    m="ok",
)

# 3(lane2, col2) -> 4(lane2, col3): 수평 직선
d.arrow([(NX[2] + NODE_W, NODE_MID[2]), (NX[3] - 2, NODE_MID[2])], OK, "ok", 1.4)

# 4(lane2, col3) -> 5(lane2, col4): 수평 직선 (격리된 컨테이너 앱 실행)
d.arrow([(NX[3] + NODE_W, NODE_MID[2]), (NX[4] - 2, NODE_MID[2])], OK, "ok", 1.4)

# 5(lane2, col4) <-> 6(lane1, col4): /app I/O 왕복 (좌측 상승 요청, 우측 하강 응답)
d.arrow([(CX[4] - 12, NODE_Y[2]), (CX[4] - 12, NODE_Y[1] + NODE_H + 2)], ACC, "acc", 1.6)
d.arrow([(CX[4] + 12, NODE_Y[1] + NODE_H), (CX[4] + 12, NODE_Y[2] - 2)], ACC, "acc", 1.4, dash="4 3")

# 6(lane1, col4) <-> 7(lane0, col4): 호스트 APFS I/O 왕복 (좌측 상승 요청, 우측 하강 응답)
d.arrow([(CX[4] - 12, NODE_Y[1]), (CX[4] - 12, NODE_Y[0] + NODE_H + 2)], ACC, "acc", 1.6)
d.arrow([(CX[4] + 12, NODE_Y[0] + NODE_H), (CX[4] + 12, NODE_Y[1] - 2)], ACC, "acc", 1.4, dash="4 3")

# 7개 단계 노드 (아라비아 숫자 1~7)
NODES = [
    (0, 0, "1 Docker CLI", "docker.sock 전송", INFO, False),
    (1, 1, "2 소켓 포워딩", "vsock 경계 중계", WARN, False),
    (2, 2, "3 dockerd, runc", "containerd, OCI", OK, False),
    (2, 3, "4 리눅스 커널", "namespace, cgroup", OK, False),
    (2, 4, "5 컨테이너 앱", "/app 읽기 · 쓰기", OK, False),
    (1, 4, "6 virtio-fs", "/app 공유 왕복", ACC, True),
    (0, 4, "7 APFS ./src", "호스트 I/O 응답", INFO, False),
]

for lane, col, title, sub, c, focal in NODES:
    x, y, cx = NX[col], NODE_Y[lane], CX[col]
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="14", sw=1.4)
    else:
        d.tone(x, y, NODE_W, NODE_H, c, r=6, op="0E", sw=1.1)
    s_sz = 12 if fam_of(sub) == MONO else 13
    d.t(cx, y + 26, title, 13, ACC if focal else INK, fam_of(title), "middle", 600)
    d.t(cx, y + 48, sub, s_sz, ACC if focal else MUTED, fam_of(sub), "middle", 600 if focal else 400)

# 범례 (y=552, 바닥 여백 20px >= 16px)
d.legend(
    552,
    [
        ("macOS 호스트", INFO),
        ("소켓 중계", WARN),
        ("리눅스 VM", OK),
        ("virtio-fs I/O 왕복 (핵심)", ACC),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-03.macos-docker-run-flow.svg"))
print("wrote:", out)
