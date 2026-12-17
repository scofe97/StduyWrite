# -*- coding: utf-8 -*-
# 타입 스펙: type-process
# 01-05.harbor-vs-nexus-gc — Harbor 2단계 vs Nexus 3단계 PV 용량 회수 절차 비교
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 428
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 01-05 PROCESS",
    "Harbor 와 Nexus 의 단계별 PV 용량 회수 절차",
    "Harbor 의 Tag Retention 과 GC 2단계, Nexus 의 Cleanup Policy 와 Delete unused manifests, Compact blob store 3단계 PV 회수 절차 비교",
    lead="태그 정리만으로는 디스크가 줄지 않으며 실제 PV 공간은 3단계 회수 작업에서 반환됩니다",
)

LANE_X, LANE_W = 16, 112
COL_X0, SLOT, CARD_W, CARD_H = 148, 200, 164, 68
STEP_Y = 96
LANE_Y0, LANE_STRIDE = 152, 104

STEPS = [
    ("1", "태그 정리", False),
    ("2", "참조 제거", False),
    ("3", "디스크 회수", True),
    ("4", "PV 반환", False),
]

LANES = [
    ("Harbor", "2단계 회수"),
    ("Nexus 3", "3단계 Task"),
]


def col_x(c):
    return COL_X0 + SLOT * c


def col_cx(c):
    return col_x(c) + CARD_W // 2


def lane_y(r):
    return LANE_Y0 + LANE_STRIDE * r + 16


# 1. Lane dividers & alternating tint
for r in range(len(LANES)):
    y = LANE_Y0 + LANE_STRIDE * r
    if r % 2 == 0:
        d.o.append(f'<rect x="{LANE_X + LANE_W}" y="{y}" width="{W - LANE_X - LANE_W - 16}" height="{LANE_STRIDE}" fill="#F5F5F306"/>')
    d.line(LANE_X, y, W - 16, y, RULE, 0.8)
d.line(LANE_X, LANE_Y0 + len(LANES) * LANE_STRIDE, W - 16, LANE_Y0 + len(LANES) * LANE_STRIDE, RULE, 0.8)

# 2. Step header pills
for idx, (num, label, is_focal) in enumerate(STEPS):
    cx = col_cx(idx)
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 64, STEP_Y, 128, 28, fill, stroke, 1.4 if is_focal else 0.9, 14)
    d.t(cx, STEP_Y + 18, f"{num} · {label}", 13, ACC if is_focal else INK, KR, "middle", 600)

# 3. Lane labels
for r, (nm, sub) in enumerate(LANES):
    y = LANE_Y0 + LANE_STRIDE * r + 8
    d.box(LANE_X, y, LANE_W, LANE_STRIDE - 16, PAPER2, RULE, 0.9, 6)
    d.t(LANE_X + LANE_W // 2, y + 36, nm, 13, INK, MONO, "middle", 600)
    d.t(LANE_X + LANE_W // 2, y + 58, sub, 12.5, MUTED, KR, "middle")

# 4. Arrows (z-order before nodes; horizontal same-lane only)
y0 = lane_y(0) + CARD_H // 2
y1 = lane_y(1) + CARD_H // 2

# Harbor: Col 0 -> Col 2 (skips separate step 2; untagged handled inside GC) -> Col 3
d.arrow([(col_x(0) + CARD_W, y0), (col_x(2) - 2, y0)], ACC, "acc", 1.5)
d.arrow([(col_x(2) + CARD_W, y0), (col_x(3) - 2, y0)], OK, "ok", 1.4)

# Nexus 3: Col 0 -> Col 1 -> Col 2 -> Col 3
d.arrow([(col_x(0) + CARD_W, y1), (col_x(1) - 2, y1)], INFO, "info", 1.4)
d.arrow([(col_x(1) + CARD_W, y1), (col_x(2) - 2, y1)], WARN, "warn", 1.4)
d.arrow([(col_x(2) + CARD_W, y1), (col_x(3) - 2, y1)], OK, "ok", 1.4)

# 5. Nodes (Col 1 in Harbor lane intentionally empty)
NODES = [
    (0, 0, "Tag Retention", "보존 외 태그 해제", INFO, True),
    (0, 2, "Harbor GC", "untagged 허용 ON", ACC, True),
    (0, 3, "PV 용량 확보", "2시간 유예 제외", OK, False),
    (1, 0, "Cleanup Policy", "태그 soft delete", INFO, True),
    (1, 1, "Delete unused", "고아 레이어 표시", WARN, True),
    (1, 2, "Compact blob", ".bytes 영구 삭제", WARN, True),
    (1, 3, "PV 용량 확보", "디스크 공간 반환", OK, False),
]

for r, c, title, sub, tone, title_mono in NODES:
    x = col_x(c)
    y = lane_y(r)
    is_focal = tone == ACC
    d.tone(x, y, CARD_W, CARD_H, tone, 6, "18" if is_focal else "12", 1.6 if is_focal else 1.1)
    d.t(x + CARD_W // 2, y + 26, title, 13, tone, MONO if title_mono else KR, "middle", 600)
    d.t(x + CARD_W // 2, y + 48, sub, 12.5, INK if is_focal else MUTED, KR, "middle")

LEG_Y = 380
d.legend(
    LEG_Y,
    [
        ("정책·태그 해제", INFO),
        ("Harbor 일괄 GC", ACC),
        ("Nexus 2·3단계", WARN),
        ("PV 회수 완료", OK),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-05.harbor-vs-nexus-gc.svg")
d.save(out_path)
print("ok gen-01-05.harbor-vs-nexus-gc")
