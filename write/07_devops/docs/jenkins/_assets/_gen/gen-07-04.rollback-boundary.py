# 타입 스펙: type-flowchart
# 07-04 §4 Jenkins 업그레이드 장애 시 롤백 범위와 forward-fix 판단 흐름
"""07-04 업그레이드 장애 시 롤백 범위와 forward-fix 판단 흐름 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-04.rollback-boundary.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    PAPER2,
    INK,
    MUTED,
    SOFT,
    RULE,
    ACC,
    OK,
    BAD,
    INFO,
    KR,
    MONO,
)

W = 960
CX = 228
DW, DH = 352, 72  # 마름모 x: 52..404
RX, RW, RH = 508, 420, 56  # 결과 카드 x: 508..928 (우측 여백 32)
START_Y = 104
START_H = 44
STRIDE = 112
Q_Y = [220, 332, 444, 556]
END_Y = 632
END_H = 56
LEG_Y = 716
H = LEG_Y + 48  # 764 (하단 여유 24px >= 16px)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


def draw_diamond(d, cx, cy, label, focal=False):
    pts = f"{cx},{cy - DH // 2} {cx + DW // 2},{cy} {cx},{cy + DH // 2} {cx - DW // 2},{cy}"
    stroke = ACC if focal else RULE
    sw = 1.4 if focal else 1.0
    fill = f"{ACC}14" if focal else PAPER2
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    d.t(cx, cy + 5, label, 13, ACC if focal else INK, KR, "middle", 600)


def draw_action(d, y, title, sub, color, focal=False):
    d.o.append(f'<rect x="{RX}" y="{y - RH // 2}" width="{RW}" height="{RH}" rx="6" fill="{PAPER}"/>')
    d.tone(RX, y - RH // 2, RW, RH, color, 6, "1C" if focal else "14", 1.5 if focal else 1.1)
    d.t(RX + 16, y - 4, title, 14, color, KR if is_kr(title) else MONO, "start", 600)
    d.t(RX + 16, y + 17, sub, 13, MUTED, KR if is_kr(sub) else MONO, "start", 400)


d = D(
    W,
    H,
    "JENKINS · UPGRADE ROLLBACK BOUNDARY",
    "Jenkins 업그레이드 장애 시 롤백 범위와 forward-fix 판단 흐름",
    "업그레이드 중 또는 직후 장애가 발생했을 때 plugins/와 XML 변경 여부, 컷오버 후 신규 쓰기 누적 여부, "
    "플러그인 로딩만 되살리면 되는지 여부, Cold 스냅샷과 전체 JENKINS_HOME 백업 보유 여부에 따라 "
    "단순 이미지 복귀·forward-fix·이미지+plugins/ 복원·전체 JENKINS_HOME 복원으로 분기하는 흐름도",
    lead="예는 오른쪽 조치로, 아니오는 아래 갈림길로 내려가며 에이전트 Java 21 은 유지합니다",
)

# 1. 시작 타원 (rx=20)
d.o.append(
    f'<rect x="{CX - 136}" y="{START_Y}" width="272" height="{START_H}" rx="20" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(CX, START_Y + 27, "시작: 업그레이드 장애 감지", 14, INK, KR, "middle", 600)
d.arrow([(CX, START_Y + START_H), (CX, Q_Y[0] - DH // 2 - 2)], SOFT, "soft", 1.3)

# 2. 네 갈림길 (마름모 -> 오른쪽 '예' / 아래 '아니오')
questions = [
    ("1 plugins/·XML 변경 전?", False),
    ("2 컷오버 후 신규 쓰기 누적?", True),
    ("3 플러그인 로딩만 되살리면 되나?", False),
    ("4 Cold 스냅샷·전체 백업 보유?", False),
]
outcomes = [
    ("1a 이미지·WAR 단순 복귀", "상태 미변경 · 이전 태그·WAR 재기동", OK, False),
    ("2a forward-fix 수정·패치", "복원 시 신규 빌드·자격증명·Job 유실", ACC, True),
    ("3a 이미지 + plugins/ 복원", "requiredCore 해소 · users/ 등 새 코어 흔적은 남음", INFO, False),
    ("4a Cold 스냅샷·전체 복원", "legacyIds·users/ 일괄 복귀 · Agent JDK 유지", OK, False),
]

for i, (q_txt, is_focal) in enumerate(questions):
    y = Q_Y[i]
    # 화살표 먼저 (z-order)
    r_col, r_mk = (ACC, "acc") if is_focal else (SOFT, "soft")
    d.arrow([(CX + DW // 2, y), (RX - 2, y)], r_col, r_mk, 1.5 if is_focal else 1.3)
    d.t(CX + DW // 2 + 52, y - 10, "예", 13, ACC if is_focal else MUTED, KR, "middle", 600 if is_focal else 400)

    nxt_y = Q_Y[i + 1] - DH // 2 - 2 if i < 3 else END_Y - 2
    d_col, d_mk = (BAD, "bad") if i == 3 else (SOFT, "soft")
    d.arrow([(CX, y + DH // 2), (CX, nxt_y)], d_col, d_mk, 1.4 if i == 3 else 1.3)
    d.t(CX + 14, y + DH // 2 + 24, "아니오", 13, BAD if i == 3 else MUTED, KR, "start", 600 if i == 3 else 400)

    draw_diamond(d, CX, y, q_txt, focal=False)
    draw_action(d, y, *outcomes[i])

# 3. 최하단 종결 타원 (4b 롤백 불가)
d.o.append(
    f'<rect x="{CX - 176}" y="{END_Y}" width="352" height="{END_H}" rx="20" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.3"/>'
)
d.t(CX, END_Y + 24, "4b 롤백 불가 · forward-fix", 14, BAD, KR, "middle", 600)
d.t(CX, END_Y + 44, "사전 백업 부재 · 현재 코어 원인 수정", 13, MUTED, KR, "middle")

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("안전 복원", OK),
        ("플러그인 세트 복원", INFO),
        ("forward-fix 전환", ACC),
        ("롤백 불가", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-04.rollback-boundary.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
