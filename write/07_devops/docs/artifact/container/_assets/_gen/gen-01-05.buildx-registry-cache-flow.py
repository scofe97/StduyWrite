# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
# 01-05.buildx-registry-cache-flow — 소스·BuildKit·원격 레지스트리 캐시 입출력·PV GC 흐름
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 488
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 01-05 DATA FLOW",
    "Buildx 원격 레지스트리 캐시 입출력 흐름",
    "package-lock.json 과 소스가 docker-container BuildKit 으로 들어가고 Harbor·Nexus 원격 캐시와 주고받은 뒤 PV·GC 로 회수되는 흐름",
    lead="입력 → --cache-from 조회 → BuildKit LLB 적중 → --push · --cache-to → PV·GC 회수",
)

LANE_X, LANE_W = 16, 112
COL_X0, SLOT, CARD_W, CARD_H = 140, 164, 136, 68
STEP_Y = 96
LANE_Y0, LANE_STRIDE = 148, 92

STEPS = [
    ("01", "입력", False),
    ("02", "캐시 조회", False),
    ("03", "LLB 빌드", True),
    ("04", "내보내기", False),
    ("05", "PV·GC", False),
]

LANES = [
    ("CI 작업", "CLI·소스"),
    ("BuildKit", "container"),
    ("레지스트리", "Harbor·Nexus"),
]


def col_x(c):
    return COL_X0 + SLOT * c


def col_cx(c):
    return col_x(c) + CARD_W // 2


def lane_y(r):
    return LANE_Y0 + LANE_STRIDE * r + 8


# 1. Background lane dividers & alternating tints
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
    d.box(cx - 56, STEP_Y, 112, 28, fill, stroke, 1.4 if is_focal else 0.9, 14)
    d.t(cx, STEP_Y + 18, f"{num} {label}", 13, ACC if is_focal else INK, KR, "middle", 600)

# 3. Lane labels
for r, (nm, sub) in enumerate(LANES):
    y = LANE_Y0 + LANE_STRIDE * r + 4
    d.box(LANE_X, y, LANE_W, LANE_STRIDE - 8, PAPER2, RULE, 0.9, 6)
    nm_kr = any("가" <= c <= "힣" for c in nm)
    sub_kr = any("가" <= c <= "힣" for c in sub)
    d.t(LANE_X + LANE_W // 2, y + 36, nm, 13, INK, KR if nm_kr else MONO, "middle", 600)
    d.t(LANE_X + LANE_W // 2, y + 56, sub, 12, MUTED, KR if sub_kr else MONO, "middle")

# 4. Arrows (drawn before nodes; right-angle bends only; only focal arrow labeled)
y0 = lane_y(0) + CARD_H // 2
y1 = lane_y(1) + CARD_H // 2
y2 = lane_y(2) + CARD_H // 2

# (CI, 0) -> (BK, 2) top entry
d.arrow([(col_x(0) + CARD_W, y0), (col_cx(2), y0), (col_cx(2), lane_y(1) - 2)], INFO, "info", 1.4)

# (REG, 1) -> (BK, 2) bottom entry (FOCAL cross-lane handoff)
d.arrow([(col_x(1) + CARD_W, y2), (col_cx(2), y2), (col_cx(2), lane_y(1) + CARD_H + 2)], ACC, "acc", 1.6)
lbl_x, lbl_y = col_cx(2) + 8, y2 - 12
d.o.append(f'<rect x="{lbl_x - 4}" y="{lbl_y - 14}" width="76" height="20" rx="4" fill="{PAPER}"/>')
d.t(lbl_x, lbl_y, "캐시 레이어", 13, ACC, KR, "start", 600)

# (BK, 2) -> (BK, 3) same lane
d.arrow([(col_x(2) + CARD_W, y1), (col_x(3) - 2, y1)], INFO, "info", 1.4)

# (BK, 3) -> (REG, 3) downward same step
d.arrow([(col_cx(3), lane_y(1) + CARD_H), (col_cx(3), lane_y(2) - 2)], OK, "ok", 1.5)

# (REG, 3) -> (REG, 4) same lane
d.arrow([(col_x(3) + CARD_W, y2), (col_x(4) - 2, y2)], WARN, "warn", 1.4)

# 5. Nodes (empty cells invisible)
NODES = [
    (0, 0, "소스·lockfile", "package-lock", INFO, False),
    (2, 1, "원격 캐시 조회", "--cache-from", INFO, False),
    (1, 2, "LLB 빌드", "mode=max 적중", ACC, False),
    (1, 3, "결과 내보내기", "--push · cache", INFO, False),
    (2, 3, "이미지·캐시", "manifest·blob", OK, False),
    (2, 4, "보존·GC 회수", "untagged 삭제", WARN, False),
]

for r, c, title, sub, tone, focal_flag in NODES:
    x = col_x(c)
    y = lane_y(r)
    is_focal = tone == ACC
    d.tone(x, y, CARD_W, CARD_H, tone, 6, "18" if is_focal else "12", 1.6 if is_focal else 1.1)
    d.t(x + CARD_W // 2, y + 26, title, 13, tone, KR, "middle", 600)
    sub_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(x + CARD_W // 2, y + 48, sub, 12.5 if sub_kr else 12, INK if is_focal else MUTED, KR if sub_kr else MONO, "middle")

LEG_Y = 440
d.legend(
    LEG_Y,
    [
        ("입력·조회", INFO),
        ("LLB 적중", ACC),
        ("푸시·저장", OK),
        ("GC 회수", WARN),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-05.buildx-registry-cache-flow.svg")
d.save(out_path)
print("ok gen-01-05.buildx-registry-cache-flow")
