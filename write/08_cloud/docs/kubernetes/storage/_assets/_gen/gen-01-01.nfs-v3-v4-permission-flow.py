#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 3개 요청 경로(A: 앱 파드 NFSv3, B: 앱 파드 NFSv4 sec=sys, C: initContainer·kubelet UID 0)가 신원 전달을 거쳐 단일 focal NFS 서버 판정으로 수렴한 뒤 허용·UID 불일치 거부·표시만 nobody·마운트 실패·쓰기 실패로 갈리는 데이터 흐름도.
"""NFSv3·v4 신원 전달과 root_squash 권한 판정 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 36 + tw


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W = 976
LABEL_W = 104
HDR_Y, HDR_H = 92, 40
LANE_Y0 = 140
LANE_H = 136
NODE_PAD = 12
NODE_H = LANE_H - NODE_PAD * 2   # 112
SUB_GAP = 8
SUB_H = (NODE_H - SUB_GAP) // 2  # 52
N_LANES = 3

LANES_BOT = LANE_Y0 + N_LANES * LANE_H  # 548
LEG_Y = LANES_BOT + 16                  # 564
H = LEG_Y + 48                          # 612 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 4열(Steps): x=116..956
# Col 0→1, Col 1→2 간격 40px 균일 / Col 2→3 분기 화살표 간격 72px
COLS = [
    (116, 136, "1 요청 주체", False),
    (292, 168, "2 신원 전달", False),
    (500, 164, "3 서버 판정", True),   # focal step
    (736, 220, "4 권한 결과", False),
]
LANE_YS = [LANE_Y0 + k * LANE_H for k in range(N_LANES)]          # 140, 276, 412
NODE_YS = [y + NODE_PAD for y in LANE_YS]                         # 152, 288, 424
MID_YS = [y + NODE_H // 2 for y in NODE_YS]                       # 208, 344, 480

d = D13(
    W,
    H,
    "DATA-FLOW · 01-01 §3",
    "NFSv3·v4 신원 전달과 root_squash 권한 판정",
    "앱 파드의 NFSv3(A)와 NFSv4 sec=sys(B) 요청이 모두 AUTH_SYS 숫자 UID·GID로 전달되어 서버 판정을 거친 뒤 일치 허용·불일치 거부·도메인 불일치 시 표시만 nobody로 갈리고, initContainer·kubelet의 UID 0 요청(C)은 root_squash로 65534 강등돼 초기화·마운트 실패와 마운트 후 쓰기 실패로 나뉘는 흐름도.",
    lead="시작: 파드 쓰기·chown 요청이 AUTH_SYS 숫자 신원 판정과 root_squash로 갈립니다",
)

# ── 1. 레인 구분선 및 배경 띠 (stroke-width 0.9로 범례 구분선 0.8과 분리) ──
for k in range(N_LANES):
    if k % 2 == 0:
        d.o.append(
            f'<rect x="12" y="{LANE_YS[k]}" width="{W - 32}" height="{LANE_H}" '
            f'fill="{INK}" fill-opacity="0.02"/>'
        )
    d.line(12, LANE_YS[k], W - 20, LANE_YS[k], RULE, 0.9)
d.line(12, LANES_BOT, W - 20, LANES_BOT, RULE, 0.9)
d.line(LABEL_W, HDR_Y, LABEL_W, LANES_BOT, RULE, 0.9)

# ── 2. 상단 단계 헤더 (Col 2 = focal ACC) ──────────────────────────────────
for x, w, label, is_focal in COLS:
    cx = x + w // 2
    if is_focal:
        d.tone(x + 8, HDR_Y + 4, w - 16, HDR_H - 8, ACC, r=6, op="18", sw=1.2)
        d.t(cx, HDR_Y + 25, label, 13, ACC, KR, "middle", 700)
    else:
        d.box(x + 8, HDR_Y + 4, w - 16, HDR_H - 8, PAPER2, RULE, 0.9, r=6)
        d.t(cx, HDR_Y + 25, label, 13, INK, KR, "middle", 600)

# ── 3. 왼쪽 레인 라벨 ──────────────────────────────────────────────────────
LANE_LABELS = [
    ("A · NFSv3", "sec=sys", INFO),
    ("B · NFSv4", "sec=sys", WARN),
    ("C · UID 0", "root 요청", BAD),
]
for k, (top_txt, sub_txt, col) in enumerate(LANE_LABELS):
    cx = (12 + LABEL_W) // 2  # 58
    my = MID_YS[k]
    is_ko_sub = any("가" <= ch <= "힣" for ch in sub_txt)
    d.t(cx, my - 4, top_txt, 13, col, MONO, "middle", 700)
    d.t(cx, my + 16, sub_txt, 13 if is_ko_sub else 12, MUTED, KR if is_ko_sub else MONO, "middle", 500)

# ── 4. 직각 화살표 (노드보다 먼저 그려 z-order 확보) ────────────────────────
STRAIGHT_ARROWS = [
    # (row_idx, col_from, col_to, color, marker, step_tag)
    (0, 0, 1, INFO, "info", "A1"),
    (0, 1, 2, INFO, "info", "A2"),
    (1, 0, 1, INFO, "info", "B1"),
    (1, 1, 2, INFO, "info", "B2"),
    (2, 0, 1, BAD,  "bad",  "C1"),
    (2, 1, 2, BAD,  "bad",  "C2"),
]
for r_idx, c_from, c_to, col, mk, tag in STRAIGHT_ARROWS:
    x1 = COLS[c_from][0] + COLS[c_from][1]
    x2 = COLS[c_to][0] - 2
    y = MID_YS[r_idx]
    d.arrow([(x1, y), (x2, y)], col, mk, 1.5)
    d.t((x1 + x2) // 2, y - 12, tag, 11, col, MONO, "middle", 700)

# Col 2 → Col 3 직각 분기 화살표 (각 레인의 상단 a / 하단 b 결과 카드로 분기)
FORK_ARROWS = [
    # (row_idx, top_col, top_mk, top_tag, bot_col, bot_mk, bot_tag)
    (0, OK,   "ok",   "A3a", BAD,  "bad",  "A3b"),
    (1, OK,   "ok",   "B3a", WARN, "warn", "B3b"),
    (2, BAD,  "bad",  "C3a", WARN, "warn", "C3b"),
]
X_SRC = COLS[2][0] + COLS[2][1]  # 664
X_MID = X_SRC + 24               # 688
X_DST = COLS[3][0] - 2           # 734
for r_idx, t_col, t_mk, t_tag, b_col, b_mk, b_tag in FORK_ARROWS:
    my = MID_YS[r_idx]
    ty = NODE_YS[r_idx] + SUB_H // 2
    by = NODE_YS[r_idx] + SUB_H + SUB_GAP + SUB_H // 2
    d.arrow([(X_SRC, my), (X_MID, my), (X_MID, ty), (X_DST, ty)], t_col, t_mk, 1.5)
    d.arrow([(X_SRC, my), (X_MID, my), (X_MID, by), (X_DST, by)], b_col, b_mk, 1.5)
    tx = (X_MID + X_DST) // 2
    d.t(tx, ty - 10, t_tag, 11, t_col, MONO, "middle", 700)
    d.t(tx, by - 10, b_tag, 11, b_col, MONO, "middle", 700)


# ── 5. 노드 그리기 헬퍼 ────────────────────────────────────────────────────
def draw_card(col_idx, row_idx, title, lines, col, tinted=False):
    x, w, _, _ = COLS[col_idx]
    y = NODE_YS[row_idx]
    cx = x + w // 2
    if tinted:
        d.tone(x, y, w, NODE_H, col, r=6, op="14", sw=1.2)
    else:
        d.box(x, y, w, NODE_H, PAPER2, col, 1.0, r=6)
    is_ko_t = any("가" <= ch <= "힣" for ch in title)
    if len(lines) == 1:
        d.t(cx, y + 46, title, 13, col if tinted else INK, KR if is_ko_t else MONO, "middle", 700)
        s0, c0, m0 = lines[0]
        d.t(cx, y + 72, s0, 13 if not m0 else 12, c0, MONO if m0 else KR, "middle", 500)
    else:
        d.t(cx, y + 32, title, 13, col if tinted else INK, KR if is_ko_t else MONO, "middle", 700)
        s0, c0, m0 = lines[0]
        s1, c1, m1 = lines[1]
        d.t(cx, y + 60, s0, 13 if not m0 else 12, c0, MONO if m0 else KR, "middle", 500)
        d.t(cx, y + 84, s1, 13 if not m1 else 12, c1, MONO if m1 else KR, "middle", 500)


def draw_sub_card(row_idx, slot, title, sub, col, sub_col=MUTED, sub_mono=False):
    """Col 3 의 상단(slot=0) 또는 하단(slot=1) 분기 결과 카드."""
    x, w, _, _ = COLS[3]
    y = NODE_YS[row_idx] + slot * (SUB_H + SUB_GAP)
    cx = x + w // 2
    d.tone(x, y, w, SUB_H, col, r=6, op="14", sw=1.2)
    is_ko_t = any("가" <= ch <= "힣" for ch in title)
    d.t(cx, y + 21, title, 13, col, KR if is_ko_t else MONO, "middle", 700)
    d.t(cx, y + 41, sub, 12 if sub_mono else 13, sub_col, MONO if sub_mono else KR, "middle", 500)


# Col 0: 요청 주체
draw_card(0, 0, "앱 파드", [("UID 1000 · 타 UID", MUTED, False)], INFO, tinted=False)
draw_card(0, 1, "앱 파드", [("UID 1000 쓰기", MUTED, False)], INFO, tinted=False)
draw_card(0, 2, "init · kubelet", [("UID 0 · chown", BAD, True)], BAD, tinted=True)

# Col 1: 프로토콜 · 신원 전달
draw_card(1, 0, "AUTH_SYS", [("숫자 UID · GID", INK, False), ("보조 그룹 ≤16", MUTED, False)], INFO, tinted=False)
draw_card(1, 1, "NFSv4 · sec=sys", [("AUTH_SYS 숫자 UID", INK, False), ("속성: user@domain", WARN, False)], WARN, tinted=True)
draw_card(1, 2, "v3 · v4 공통", [("UID 0 (root)", BAD, True)], BAD, tinted=True)

# Col 2: 단일 Focal 노드 (NFS 서버 판정, 3개 레인 수렴)
FX, FW, _, _ = COLS[2]
FY = NODE_YS[0]
FH = (NODE_YS[2] + NODE_H) - NODE_YS[0]  # 384
FCX = FX + FW // 2
d.tone(FX, FY, FW, FH, ACC, r=8, op="14", sw=1.6)

# Track A 영역 (y=208)
d.t(FCX, MID_YS[0] - 12, "export 1000 대조", 13, INK, KR, "middle", 600)
d.t(FCX, MID_YS[0] + 12, "POSIX · ACL 검사", 13, MUTED, KR, "middle", 400)

# Track B 영역 (y=344) — sec=sys 도 AUTH_SYS 숫자로 권한 판정
d.t(FCX, MID_YS[1] - 24, "NFS 서버 판정", 14, ACC, KR, "middle", 700)
d.t(FCX, MID_YS[1] + 0,  "숫자 UID 권한 판정", 13, INK, KR, "middle", 600)
d.t(FCX, MID_YS[1] + 24, "속성만 idmap 처리", 13, MUTED, KR, "middle", 400)

# Track C 영역 (y=480) — root_squash 기본을 C 행으로 배치
d.t(FCX, MID_YS[2] - 12, "root_squash 기본", 13, BAD, KR, "middle", 700)
d.t(FCX, MID_YS[2] + 12, "UID 0 → 65534 강등", 13, MUTED, KR, "middle", 500)

# Col 3: 분기 권한 결과 (A: 일치 허용 / 불일치 거부, B: 정상 / 표시만 nobody, C: 마운트 실패 / 쓰기 실패)
draw_sub_card(0, 0, "쓰기 허용", "UID 1000 일치", OK, MUTED)
draw_sub_card(0, 1, "쓰기 거부", "UID 불일치 · 16그룹 초과", BAD, MUTED)

draw_sub_card(1, 0, "쓰기 · 표시 정상", "disable=1 숫자 일치", OK, MUTED)
draw_sub_card(1, 1, "표시만 nobody · chown 거부", "도메인 불일치 · 쓰기 유지", WARN, MUTED)

draw_sub_card(2, 0, "초기화 · 마운트 실패", "init · uid/gid · 0700 막힘", BAD, MUTED)
draw_sub_card(2, 1, "마운트 후 쓰기 실패", "0755 fsGroup EPERM 무시", WARN, MUTED)

# ── 6. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("요청 전달", INFO),
        ("속성 주의 · 부분 실패", WARN),
        ("서버 판정 (focal)", ACC),
        ("쓰기 허용", OK),
        ("거부 · 실패", BAD),
    ],
)

out = d.save("01-01.nfs-v3-v4-permission-flow.svg")
print("saved:", out)
