# 타입 스펙: type-swimlane
"""02-01. vCPU 오버커밋 시 단일 vCPU 선점이 JVM GC Safepoint 전체 정지로 번지는 흐름."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 980, 552
d = D(
    W,
    H,
    "VCPU OVERCOMMIT · SAFEPOINT STALL",
    "vCPU 선점이 JVM GC Safepoint 전체 정지로 번지는 흐름",
    "호스트 16코어·32 vCPU 오버커밋(가상 예시)에서 JVM GC Safepoint 요청(1) 후 vCPU 0~2는 즉시 도달(2)하지만, 이웃 VM 선점·CPU 제한(3a)으로 vCPU 3이 호스트 실행 큐에서 대기(3b, %st 상승)해 JVM 전체가 수백 ms 정지(4)했다가 코어 재할당·도달(5a→5b) 뒤에야 GC를 시작(5c)하는 스윔레인 도식.",
    "16코어·32 vCPU 오버커밋(가상 예시)에서 vCPU 1개 선점이 %st 상승과 JVM 전체 정지로 확산",
)

# 레이아웃 상수 (모두 4의 배수, stride = 96px, BOX_H = 48px → 상하 여백 24px 확보)
LX0, LX_DIV, RX = 16, 184, 964
LANE_Y0, LANE_H = 104, 96
BOX_H = 48
LANES = [
    ("호스트 스케줄러", "16코어 · 32 vCPU", MUTED),
    ("VM1 vCPU 0~2", "실행 중", OK),
    ("VM1 vCPU 3", "큐 대기 · %st", BAD),
    ("JVM GC Safepoint", "STW 동기화", ACC),
]


def lane_y(idx):
    return LANE_Y0 + idx * LANE_H


def box_y(idx):
    return lane_y(idx) + (LANE_H - BOX_H) // 2


def step_card(x, idx, w, badge, title, sub, color, focal=False, tsz=13):
    """스윔레인 단계 카드 (번호 뱃지가 상자 테두리·텍스트와 >8px 여백 유지)."""
    y = box_y(idx)
    bw = 22 if len(badge) == 1 else 26
    d.tone(x, y, w, BOX_H, color, 6, "18" if focal else "14", 1.5 if focal else 1.2)
    d.o.append(
        f'<rect x="{x + 10}" y="{y + 14}" width="{bw}" height="20" rx="10" '
        f'fill="{color}28" stroke="{color}" stroke-width="1.1"/>'
    )
    d.t(x + 10 + bw / 2, y + 28, badge, 11, color, MONO, "middle", 700)
    tx = x + 10 + bw + 10
    d.t(tx, y + 21, title, tsz, INK, KR, "start", 600)
    d.t(tx, y + 39, sub, 12, ACC if focal else MUTED, KR, "start", 400)


# 1. 스윔레인 구분선 · 좌측 레인 라벨
for i in range(len(LANES) + 1):
    y = lane_y(i)
    sw = 1.0 if i in (0, len(LANES)) else 0.8
    d.line(LX0, y, RX, y, RULE, sw)
d.line(LX_DIV, LANE_Y0, LX_DIV, lane_y(len(LANES)), RULE, 1.0)

for i, (name, sub, sub_c) in enumerate(LANES):
    cy = lane_y(i) + LANE_H // 2
    d.t(LX0 + 10, cy - 6, name, 13, INK, KR, "start", 600)
    d.t(LX0 + 10, cy + 16, sub, 12, sub_c, KR, "start", 400)

# 2. 연결선 (노드 뒤에 그려 z-order 유지, 전부 직각 경로)
# 1 (Lane 4) → 2 (Lane 2): Safepoint 요청 전파
d.arrow([(264, box_y(3)), (264, lane_y(1) + 48), (296, lane_y(1) + 48)], INFO, "info", 1.5)

# 1 (Lane 4) → 3b (Lane 3): 얇은 요청 점선 (vCPU 3에도 동시 요청 전달)
d.arrow([(264, lane_y(2) + 48), (440, lane_y(2) + 48)], INFO, "info", 1.1, dash="3 3")
d.t(316, lane_y(2) + 38, "동시 요청", 12, INFO, KR, "middle", 600)

# 1 (Lane 4) → 4 (Lane 4): 전 스레드 대기 진입
d.arrow([(352, lane_y(3) + 48), (484, lane_y(3) + 48)], MUTED, "ar", 1.3, dash="4 3")
d.t(418, lane_y(3) + 68, "전 스레드 대기", 12, MUTED, KR, "middle", 600)

# 2 (Lane 2) → 4 (Lane 4): vCPU 0~2 도달 완료 후 대기
d.arrow([(384, box_y(1) + BOX_H), (384, lane_y(3) + 32), (484, lane_y(3) + 32)], OK, "ok", 1.3, dash="4 3")
d.t(374, lane_y(2) + 18, "도달 완료", 12, OK, KR, "end", 600)

# 3a (Lane 1) → 3b (Lane 3): 외부 부하 코어 선점 → vCPU 3 실행 큐 밀림
d.arrow([(528, box_y(0) + BOX_H), (528, box_y(2))], WARN, "warn", 1.5)
d.t(538, lane_y(1) + 52, "코어 선점", 12, WARN, KR, "start", 600)

# 3b (Lane 3) → 4 (Lane 4): 핵심 병목 핸드오프 (Coral ACC) + 미도달 대기 라벨
d.arrow([(584, box_y(2) + BOX_H), (584, box_y(3))], ACC, "acc", 1.8)
d.t(594, lane_y(3) + 18, "미도달 대기", 12, ACC, KR, "start", 600)

# 3a (Lane 1) → 5a (Lane 1): 타임슬라이스 종료 후 코어 반환
d.arrow([(636, lane_y(0) + 48), (736, lane_y(0) + 48)], MUTED, "ar", 1.3, dash="4 3")
d.t(686, lane_y(0) + 36, "코어 반환", 12, MUTED, KR, "middle", 600)

# 3b (Lane 3) → 5b (Lane 3): 호스트 실행 큐 대기 지속 + 코어 확보 대기 라벨
d.arrow([(632, lane_y(2) + 48), (736, lane_y(2) + 48)], BAD, "bad", 1.3, dash="4 3")
d.t(684, lane_y(2) + 36, "코어 확보 대기", 12, BAD, KR, "middle", 600)

# 5a (Lane 1) → 5b (Lane 3): vCPU 3 코어 재할당 · 실행 재개
d.arrow([(816, box_y(0) + BOX_H), (816, box_y(2))], OK, "ok", 1.5)
d.t(826, lane_y(1) + 52, "실행 재개", 12, OK, KR, "start", 600)

# 5b (Lane 3) → 5c (Lane 4): vCPU 3 Safepoint 도달
d.arrow([(852, box_y(2) + BOX_H), (852, box_y(3))], OK, "ok", 1.5)

# 4 (Lane 4) → 5c (Lane 4): 전체 정지 해제 → GC 시작
d.arrow([(688, lane_y(3) + 48), (784, lane_y(3) + 48)], ACC, "acc", 1.5)

# 3. 단계 상자 (각 주체의 단일 레인 내부에만 배치)
# Lane 1: 호스트 스케줄러 (3a 외부 부하·CPU 제한 포함)
step_card(412, 0, 224, "3a", "이웃 VM 선점 · CPU 제한", "외부 부하", WARN, tsz=12)
step_card(736, 0, 168, "5a", "코어 재할당", "vCPU 3 스케줄", OK)

# Lane 2: VM1 vCPU 0~2
step_card(296, 1, 168, "2", "즉시 도달 · 대기", "Safepoint 정지", OK)

# Lane 3: VM1 vCPU 3
step_card(440, 2, 192, "3b", "실행 큐 대기", "강제 대기 (%st↑)", BAD)
step_card(736, 2, 168, "5b", "Safepoint 도달", "vCPU 3 재개", OK)

# Lane 4: JVM GC Safepoint
step_card(196, 3, 156, "1", "Safepoint 요청", "GC 트리거", INFO)
step_card(484, 3, 204, "4", "JVM 전체 정지", "미도달 · 수백 ms", ACC, focal=True)
step_card(784, 3, 172, "5c", "GC 작업 시작", "도달 완료", OK)

# 4. 범례
d.legend(
    508,
    [
        ("요청 시작", INFO),
        ("도달 · 재개", OK),
        ("코어 선점", WARN),
        ("큐 대기 · %st", BAD),
        ("전체 정지 (핵심)", ACC),
    ],
)

d.save("02-01.vcpu-safepoint-stall.svg")
