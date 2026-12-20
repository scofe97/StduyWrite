# 타입 스펙: type-swimlane
"""02-01. vCPU 오버커밋 시 단일 vCPU 선점이 JVM GC Safepoint 전체 정지로 번지는 흐름."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 980, 520
d = D(
    W,
    H,
    "VCPU OVERCOMMIT · SAFEPOINT STALL",
    "vCPU 선점이 JVM GC Safepoint 전체 정지로 번지는 흐름",
    "호스트 16코어·32 vCPU 오버커밋 환경에서 JVM GC Safepoint 요청(1) 후 vCPU 0~2는 즉시 도달(2)하지만, 이웃 VM(Noisy Neighbor) 선점(3a)으로 vCPU 3이 호스트 실행 큐에서 대기(3b, %st 상승)해 JVM 전체가 수백 ms 정지(4)했다가 코어 재할당·도달(5a→5b) 뒤에야 GC를 시작(5c)하는 스윔레인 도식.",
    "16코어·32 vCPU 오버커밋에서 vCPU 1개 선점이 %st 상승과 JVM 전체 정지(Reaching safepoint)로 확산",
)

# 레이아웃 상수 (모두 4의 배수, stride = 88px)
LX0, LX_DIV, RX = 16, 188, 964
LANE_Y0, LANE_H = 104, 88
BOX_H = 52
LANES = [
    ("호스트 스케줄러", "16코어 · 32 vCPU", MUTED),
    ("VM1 vCPU 0~2", "실행 중", OK),
    ("VM1 vCPU 3", "호스트 큐 대기 · %st", BAD),
    ("JVM GC Safepoint", "STW 동기화", ACC),
]


def lane_y(idx):
    return LANE_Y0 + idx * LANE_H


def box_y(idx):
    return lane_y(idx) + (LANE_H - BOX_H) // 2


def step_card(x, idx, w, badge, title, sub, color, focal=False):
    """스윔레인 단계 카드 (번호 뱃지가 상자 테두리·텍스트와 >8px 여백 유지)."""
    y = box_y(idx)
    bw = 22 if len(badge) == 1 else 26
    d.tone(x, y, w, BOX_H, color, 6, "18" if focal else "14", 1.5 if focal else 1.2)
    d.o.append(
        f'<rect x="{x + 10}" y="{y + 16}" width="{bw}" height="20" rx="10" '
        f'fill="{color}28" stroke="{color}" stroke-width="1.1"/>'
    )
    d.t(x + 10 + bw / 2, y + 30, badge, 11, color, MONO, "middle", 700)
    tx = x + 10 + bw + 10
    d.t(tx, y + 23, title, 13, INK, KR, "start", 600)
    d.t(tx, y + 42, sub, 13, ACC if focal else MUTED, KR, "start", 400)


# 1. 스윔레인 구분선 · 좌측 레인 라벨
for i in range(len(LANES) + 1):
    y = lane_y(i)
    sw = 1.0 if i in (0, len(LANES)) else 0.8
    d.line(LX0, y, RX, y, RULE, sw)
d.line(LX_DIV, LANE_Y0, LX_DIV, lane_y(len(LANES)), RULE, 1.0)

for i, (name, sub, sub_c) in enumerate(LANES):
    cy = lane_y(i) + LANE_H // 2
    d.t(LX0 + 10, cy - 6, name, 13, INK, KR, "start", 600)
    d.t(LX0 + 10, cy + 16, sub, 13, sub_c, KR, "start", 400)

# 2. 연결선 (노드 뒤에 그려 z-order 유지, 전부 직각 경로 · 교차 없음)
# 1 (Lane 4) → 2 (Lane 2): Safepoint 요청 전파
d.arrow([(280, box_y(3)), (280, lane_y(1) + 44), (308, lane_y(1) + 44)], INFO, "info", 1.5)

# 1 (Lane 4) → 4 (Lane 4): 전 스레드 대기 진입
d.arrow([(364, lane_y(3) + 44), (484, lane_y(3) + 44)], MUTED, "ar", 1.3, dash="4 3")
d.t(424, lane_y(3) + 64, "전 스레드 대기", 13, MUTED, KR, "middle", 600)

# 2 (Lane 2) → 4 (Lane 4): vCPU 0~2 도달 완료 후 대기
d.arrow([(396, box_y(1) + BOX_H), (396, lane_y(3) + 28), (484, lane_y(3) + 28)], OK, "ok", 1.3, dash="4 3")
d.t(386, lane_y(2) + 48, "도달 완료", 13, OK, KR, "end", 600)

# 3a (Lane 1) → 3b (Lane 3): 이웃 VM 선점 → vCPU 3 실행 큐 밀림
d.arrow([(528, box_y(0) + BOX_H), (528, box_y(2))], WARN, "warn", 1.5)
d.t(538, lane_y(1) + 48, "코어 선점", 13, WARN, KR, "start", 600)

# 3b (Lane 3) → 4 (Lane 4): 핵심 병목 핸드오프 (Coral ACC)
d.arrow([(584, box_y(2) + BOX_H), (584, box_y(3))], ACC, "acc", 1.8)

# 3a (Lane 1) → 5a (Lane 1): 타임슬라이스 종료 후 코어 반환
d.arrow([(596, lane_y(0) + 44), (720, lane_y(0) + 44)], MUTED, "ar", 1.3, dash="4 3")
d.t(658, lane_y(0) + 32, "코어 반환", 13, MUTED, KR, "middle", 600)

# 3b (Lane 3) → 5b (Lane 3): 호스트 실행 큐 대기 지속
d.arrow([(656, lane_y(2) + 44), (720, lane_y(2) + 44)], BAD, "bad", 1.3, dash="4 3")

# 5a (Lane 1) → 5b (Lane 3): vCPU 3 코어 재할당 · 실행 재개
d.arrow([(804, box_y(0) + BOX_H), (804, box_y(2))], OK, "ok", 1.5)
d.t(814, lane_y(1) + 48, "실행 재개", 13, OK, KR, "start", 600)

# 5b (Lane 3) → 5c (Lane 4): vCPU 3 Safepoint 도달
d.arrow([(840, box_y(2) + BOX_H), (840, box_y(3))], OK, "ok", 1.5)

# 4 (Lane 4) → 5c (Lane 4): 전체 정지 해제 → GC 시작
d.arrow([(696, lane_y(3) + 44), (776, lane_y(3) + 44)], ACC, "acc", 1.5)

# 3. 단계 상자 (각 주체의 단일 레인 내부에만 배치)
# Lane 1: 호스트 스케줄러
step_card(432, 0, 164, "3a", "이웃 VM 선점", "Noisy Neighbor", WARN)
step_card(720, 0, 168, "5a", "코어 재할당", "vCPU 3 스케줄", OK)

# Lane 2: VM1 vCPU 0~2
step_card(308, 1, 168, "2", "즉시 도달 · 대기", "Safepoint 정지", OK)

# Lane 3: VM1 vCPU 3
step_card(448, 2, 208, "3b", "실행 큐 대기", "%st 상승 · HLT 아님", BAD)
step_card(720, 2, 168, "5b", "Safepoint 도달", "vCPU 3 재개", OK)

# Lane 4: JVM GC Safepoint
step_card(200, 3, 164, "1", "Safepoint 요청", "JVM GC 트리거", INFO)
step_card(484, 3, 212, "4", "JVM 전체 정지", "미도달 · 수백 ms 대기", ACC, focal=True)
step_card(776, 3, 180, "5c", "GC 작업 시작", "전체 도달 완료", OK)

# 4. 범례
d.legend(
    476,
    [
        ("요청 시작", INFO),
        ("도달 · 재개", OK),
        ("코어 선점", WARN),
        ("큐 대기 · %st", BAD),
        ("전체 정지 (핵심)", ACC),
    ],
)

d.save("02-01.vcpu-safepoint-stall.svg")
