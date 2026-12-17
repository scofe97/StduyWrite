#!/usr/bin/env python3
# 타입 스펙: type-process
# 01-05 §5 — Day-2 무중단 스키마 변경(orders.user_name → customer_name)을 4단계(Expand·Dual-write·Backfill·Contract)로 나누는 프로세스.
# 본문 근거: 01-05 §5, Danilo Sato / Martin Fowler Parallel Change, Argo CD v3.6.7 sync-waves.md.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 920
LABEL_W = 112
GUTTER = 12
CW = 180
CGAP = 20
STRIDE = CW + CGAP  # 200
COLS = [LABEL_W + GUTTER + j * STRIDE for j in range(4)]  # 124, 324, 524, 724

STEPS = [
    ("1", "Expand", False),
    ("2", "Dual-write", True),
    ("3", "Backfill", False),
    ("4", "Contract", False),
]

LANES = [
    ("JOB", "마이그레이션", "PreSync · Job"),
    ("DB", "DB 스키마", "orders 테이블"),
    ("APP", "앱 서비스", "v1 · v2 · v3"),
]

HEADER_Y = 96
LANE_TOP0 = 148
LH = 108
NH = 84
NPAD = (LH - NH) // 2  # 12
LEG = LANE_TOP0 + len(LANES) * LH + 20  # 492
H = LEG + 48  # 540


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


def lane_y(k):
    return LANE_TOP0 + k * LH


def node_y(k):
    return lane_y(k) + NPAD


def lane_cy(k):
    return lane_y(k) + LH // 2


def col_cx(j):
    return COLS[j] + CW // 2


d = D(
    W,
    H,
    "GITOPS · 01-05 · PROCESS",
    "Day-2 무중단 스키마 변경 4단계 (Expand and Contract)",
    "orders.user_name 컬럼을 customer_name 으로 바꾸는 Day-2 절차. 1단계 Expand 는 PreSync 로 NULL 허용 신컬럼을 추가하고, 2단계 Dual-write(focal) 에서 v1 과 v2 가 공존하며 양쪽에 기록한다. 3단계 Backfill 은 별도 배치 Job 으로 과거 행을 채운 뒤 v3 읽기를 전환하고, 4단계 Contract 는 v1·v2 파드 0개와 롤백 창 종료를 확인한 뒤 후속 배포에서 구컬럼을 삭제한다.",
    "예시: orders.user_name → customer_name 변경. 2단계 Dual-write 가 구·신버전 공존과 롤백 안전망을 만듭니다.",
)

# 레인 배경 줄무늬 및 구분선
for k, (key, title, sub) in enumerate(LANES):
    yt = lane_y(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="{LABEL_W}" y="{yt}" width="{W - LABEL_W - 12}" height="{LH}" fill="#F5F5F308" stroke="none"/>')
    d.line(12, yt, W - 12, yt, RULE, 0.8)
    d.t(LABEL_W // 2, yt + 42, title, 13, INK, KR, "middle", 600)
    d.t(LABEL_W // 2, yt + 62, sub, 12, MUTED, fam(sub), "middle")
d.line(12, LANE_TOP0 + len(LANES) * LH, W - 12, LANE_TOP0 + len(LANES) * LH, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_TOP0 + len(LANES) * LH, RULE, 1.0)

# 상단 단계 칩 + 라벨
for j, (num, label, focal) in enumerate(STEPS):
    cx = col_cx(j)
    if focal:
        d.o.append(f'<rect x="{cx - 12}" y="{HEADER_Y}" width="24" height="22" rx="11" fill="{ACC}28" stroke="{ACC}" stroke-width="1.2"/>')
        d.t(cx, HEADER_Y + 15, num, 12, ACC, MONO, "middle", 700)
        d.t(cx, HEADER_Y + 38, label, 13, ACC, MONO, "middle", 600)
    else:
        d.o.append(f'<rect x="{cx - 12}" y="{HEADER_Y}" width="24" height="22" rx="11" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>')
        d.t(cx, HEADER_Y + 15, num, 12, INK, MONO, "middle", 600)
        d.t(cx, HEADER_Y + 38, label, 13, MUTED, MONO, "middle", 600)

# ── 화살표 (노드보다 먼저 그리는 z-order 규칙, 직각·단일 꺾임만 허용) ────────
# 1) (JOB, 0) ↓ (DB, 0)
d.arrow([(col_cx(0), node_y(0) + NH), (col_cx(0), node_y(1) - 2)], INFO, "info", 1.4)
# 2) (DB, 0) →↓ (APP, 1) focal-in (단일 90도 꺾임, Q-bezier r=8)
rx0 = COLS[0] + CW
cy1 = lane_cy(1)
cx1 = col_cx(1)
top_app1 = node_y(2) - 2
d.path(f"M {rx0} {cy1} H {cx1 - 8} Q {cx1} {cy1} {cx1} {cy1 + 8} V {top_app1}", ACC, 1.6, m="acc")
# 3) (APP, 0) → (APP, 1) focal-in
d.arrow([(COLS[0] + CW, lane_cy(2)), (COLS[1] - 2, lane_cy(2))], ACC, "acc", 1.6)
# 4) (APP, 1) → (APP, 2) focal-out
d.arrow([(COLS[1] + CW, lane_cy(2)), (COLS[2] - 2, lane_cy(2))], ACC, "acc", 1.6)
# 5) (JOB, 2) ↓ (DB, 2)
d.arrow([(col_cx(2), node_y(0) + NH), (col_cx(2), node_y(1) - 2)], WARN, "warn", 1.4)
# 6) (DB, 2) ↓ (APP, 2) dashed trigger (0 NULL 확인 뒤 v3 읽기 전환)
d.arrow([(col_cx(2), node_y(1) + NH), (col_cx(2), node_y(2) - 2)], MUTED, "ar", 1.3, dash="4 3")
# 7) (APP, 2) v3 읽기 전환 → (JOB, 3) Contract DDL (col 2-3 빈 세로 통로 경유, 조건부 트리거)
rx2 = COLS[2] + CW
mx23 = rx2 + CGAP // 2
cy2 = lane_cy(2)
cy0 = lane_cy(0)
d.path(
    f"M {rx2} {cy2} H {mx23 - 5} Q {mx23} {cy2} {mx23} {cy2 - 5} V {cy0 + 5} Q {mx23} {cy0} {mx23 + 5} {cy0} H {COLS[3] - 2}",
    MUTED,
    1.3,
    m="ar",
    dash="4 3",
)
# 8) (JOB, 3) ↓ (DB, 3)
d.arrow([(col_cx(3), node_y(0) + NH), (col_cx(3), node_y(1) - 2)], BAD, "bad", 1.4)

# ── 노드 (활성 셀만 렌더, 빈 셀은 비워 둔다) ────────────────────────────────
NODES = [
    (0, 0, "JOB", "PreSync Expand", "ADD customer_name", None, INFO, False),
    (1, 0, "DB", "확장 스키마", "구 + 신 NULL 공존", None, OK, False),
    (2, 0, "APP", "v1 운영 유지", "user_name 읽기·쓰기", None, None, False),
    (2, 1, "APP", "v1 → v2 롤링", "양쪽 쓰기 · 신→구 읽기", None, ACC, True),
    (0, 2, "JOB", "배치 Backfill", "별도 Job 과거 행 채움", None, WARN, False),
    (1, 2, "DB", "정합성 검증", "NULL 0건 확인", None, OK, False),
    (2, 2, "APP", "v3 읽기 전환", "customer_name 전용", None, OK, False),
    (0, 3, "JOB", "Contract DDL", "DROP user_name", "v1·v2 0개·롤백 창 종료 후", BAD, False),
    (1, 3, "DB", "수축 스키마", "신컬럼 단독 운영", None, OK, False),
]

for lane_i, step_j, badge, title, sub, cond, col, focal in NODES:
    x = COLS[step_j]
    y = node_y(lane_i)
    cx = col_cx(step_j)
    if focal:
        d.tone(x, y, CW, NH, ACC, 6, "1A", 1.6)
        bc = ACC
        tc = INK
    elif col is not None:
        d.tone(x, y, CW, NH, col, 6, "12", 1.0)
        bc = col
        tc = col
    else:
        d.box(x, y, CW, NH, PAPER2, RULE, 1.0, 6)
        bc = MUTED
        tc = INK

    # 좌상단 레인 역할 배지 (ASCII 9px MONO)
    d.o.append(f'<rect x="{x + 6}" y="{y + 6}" width="28" height="14" rx="3" fill="{bc}24" stroke="none"/>')
    d.t(x + 20, y + 16, badge, 9, bc, MONO, "middle", 700)

    if cond:
        d.t(cx, y + 36, title, 13, tc, fam(title), "middle", 600)
        d.t(cx, y + 54, sub, 12, MUTED, fam(sub), "middle")
        d.t(cx, y + 72, cond, 12, BAD, fam(cond), "middle")
    else:
        d.t(cx, y + 43, title, 13, tc, fam(title), "middle", 600)
        d.t(cx, y + 64, sub, 12, MUTED, fam(sub), "middle")

d.legend(
    LEG,
    [
        ("확장 PreSync", INFO),
        ("공존·안전", OK),
        ("Dual-write", ACC),
        ("배치 Job", WARN),
        ("수축 DDL", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-05.expand-and-contract.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
