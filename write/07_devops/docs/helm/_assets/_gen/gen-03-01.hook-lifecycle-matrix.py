# 타입 스펙: type-swimlane
# 2절 릴리스 명령 5종(install · upgrade · rollback · uninstall · test)별 pre·post Hook 실행 시점 비교
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W = 960
LANE_X = 16
LANE_W = 144

# 4개 단계 열 좌표 (모두 4의 배수, 열 간격 32px)
COLS = [
    (188, 156, "사전 Hook", "pre-*"),
    (376, 180, "릴리스 리소스", "생성 · 패치 · 제거"),
    (588, 156, "사후 Hook", "post-*"),
    (776, 160, "완료 · 별도 검증", "deployed · test"),
]

HDR_Y = 92
HDR_H = 44
LANE_Y0 = 148
LANE_H = 56
LANE_STRIDE = 64

# 각 레인: (명령, 부제, [(열 인덱스, 라벨, 색, is_mono, focal), ...], arrow_dash_from_lane)
LANES = [
    (
        "helm install",
        "신규 설치",
        [
            (0, "pre-install", INFO, True, False),
            (1, "리소스 생성", None, False, False),
            (2, "post-install", OK, True, False),
            (3, "릴리스 deployed", OK, False, False),
        ],
        False,
    ),
    (
        "helm upgrade",
        "버전 갱신",
        [
            (0, "pre-upgrade", ACC, True, True),
            (1, "리소스 패치", None, False, False),
            (2, "post-upgrade", OK, True, False),
        ],
        False,
    ),
    (
        "helm rollback",
        "리비전 복구",
        [
            (0, "pre-rollback", INFO, True, False),
            (1, "이전 revision 재적용", None, False, False),
            (2, "post-rollback", OK, True, False),
        ],
        False,
    ),
    (
        "helm uninstall",
        "릴리스 삭제",
        [
            (0, "pre-delete", WARN, True, False),
            (1, "리소스 제거", None, False, False),
            (2, "post-delete", WARN, True, False),
        ],
        False,
    ),
    (
        "helm test",
        "별도 검증 실행",
        [
            (3, "test 훅 Job", INFO, False, False),
        ],
        True,
    ),
]

LANES_BOTTOM = LANE_Y0 + (len(LANES) - 1) * LANE_STRIDE + LANE_H
LEG_Y = LANES_BOTTOM + 20
H = LEG_Y + 48

d = D(
    W,
    H,
    "HELM HOOKS · LIFECYCLE SWIMLANES",
    "릴리스 명령별 pre · post Hook 실행 시점 비교",
    "helm install, upgrade, rollback, uninstall, test 5개 명령의 사전 Hook, 릴리스 리소스 변경, 사후 Hook, 완료 및 test 훅 실행 시점을 레인별로 비교한 도식",
    lead="4개 릴리스 명령은 리소스 변경 앞뒤에 pre · post Hook 을 두고, helm test 는 독립적으로 test 훅만 실행합니다",
)

# ── 1. 열 헤더 ───────────────────────────────────────────────────────────
d.box(LANE_X, HDR_Y, LANE_W, HDR_H, PAPER2, RULE, 0.9, 6)
d.t(LANE_X + LANE_W // 2, HDR_Y + 20, "Helm 명령", 13, INK, KR, "middle", 600)
d.t(LANE_X + LANE_W // 2, HDR_Y + 36, "실행 주체", 12, MUTED, KR, "middle")

for cx, cw, title, sub in COLS:
    d.box(cx, HDR_Y, cw, HDR_H, PAPER2, RULE, 0.9, 6)
    d.t(cx + cw // 2, HDR_Y + 20, title, 13, INK, KR, "middle", 600)
    sub_fam = MONO if not any("가" <= ch <= "힣" for ch in sub) else KR
    d.t(cx + cw // 2, HDR_Y + 36, sub, 12, MUTED, sub_fam, "middle")

# ── 2. 5개 명령 스윔레인 ─────────────────────────────────────────────────
for i, (cmd, sub, steps, dash_first) in enumerate(LANES):
    ly = LANE_Y0 + i * LANE_STRIDE
    cy = ly + LANE_H // 2
    box_y = ly + 8
    box_h = 40

    # 레인 구분선
    if i > 0:
        d.line(LANE_X, ly - 4, COLS[-1][0] + COLS[-1][1], ly - 4, RULE, 0.8)

    # 왼쪽 레인 라벨 상자
    d.box(LANE_X, box_y, LANE_W, box_h, PAPER2, RULE, 0.9, 6)
    d.t(LANE_X + LANE_W // 2, box_y + 18, cmd, 13, INK, MONO, "middle", 600)
    d.t(LANE_X + LANE_W // 2, box_y + 34, sub, 12, MUTED, KR, "middle")

    # 레인 헤더 → 첫 단계 화살표
    first_col_idx = steps[0][0]
    first_x = COLS[first_col_idx][0]
    d.arrow(
        [(LANE_X + LANE_W + 2, cy), (first_x - 4, cy)],
        MUTED,
        "ar",
        1.2,
        dash="5 4" if dash_first else None,
    )

    # 단계 상자 및 단계 간 화살표
    for s_idx, (col_idx, label, col, is_mono, focal) in enumerate(steps):
        sx, sw, _, _ = COLS[col_idx]
        if col is None:
            d.box(sx, box_y, sw, box_h, PAPER2, RULE, 1.0, 6)
            txt_col = INK
            weight = 500
        else:
            op = "18" if focal else "12"
            sw_stroke = 1.4 if focal else 1.1
            d.tone(sx, box_y, sw, box_h, col, 6, op, sw_stroke)
            txt_col = col
            weight = 600

        fam = MONO if is_mono else KR
        d.t(sx + sw // 2, cy + 5, label, 13, txt_col, fam, "middle", weight)

        # 다음 단계로 화살표
        if s_idx + 1 < len(steps):
            next_col_idx = steps[s_idx + 1][0]
            next_x = COLS[next_col_idx][0]
            arr_col = ACC if focal else MUTED
            arr_mk = "acc" if focal else "ar"
            d.arrow([(sx + sw + 2, cy), (next_x - 4, cy)], arr_col, arr_mk, 1.3)

# ── 3. 범례 ──────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("사전 Hook", INFO),
        ("사후 · 완료", OK),
        ("삭제 Hook", WARN),
        ("실습 초점 (pre-upgrade)", ACC),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "03-01.hook-lifecycle-matrix.svg")
)
d.save(out_path)
print("ok gen-03-01.hook-lifecycle-matrix")
