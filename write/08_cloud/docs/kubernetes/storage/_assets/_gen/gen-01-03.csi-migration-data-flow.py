#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 구 NFS CSI(data-app-old·pv-old Retain 패치)에서 전환 작업 레인(워크로드 정지 → 단일 focal rsync Job → /src·/dst 동시 마운트 무결성 검증)을 거쳐 신규 Trident PVC(data-app-new·pv-new)로 데이터가 이동하고, 구 NFS 레인의 안정화 정리(5a)와 신규 쓰기 전 롤백 복구(5b)로 갈리는 데이터 흐름도.
"""NFS CSI → Trident PVC 데이터 이전 및 롤백 경계 흐름도 생성기.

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
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W = 920
LABEL_W = 104
HDR_Y, HDR_H = 92, 40
LANE_Y0 = 140
LANE_H = 132
NODE_PAD = 28
NODE_H = LANE_H - NODE_PAD * 2  # 76
N_LANES = 3

LANES_BOT = LANE_Y0 + N_LANES * LANE_H  # 536
LEG_Y = LANES_BOT + 16                  # 552
H = LEG_Y + 48                          # 600 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 4열(Steps): 열 폭 164px, 열 간격 44px 균일 (x=116..904)
COLS = [
    (116, 164, "1 사전 준비", False),
    (324, 164, "2 데이터 복사", True),    # focal step
    (532, 164, "3 검증 · 전환", False),
    (740, 164, "4 롤백 · 정리", False),
]
COL_CXS = [x + w // 2 for x, w, _, _ in COLS]  # 198, 406, 614, 822
LANE_YS = [LANE_Y0 + k * LANE_H for k in range(N_LANES)]  # 140, 272, 404
NODE_YS = [y + NODE_PAD for y in LANE_YS]                 # 168, 300, 432
MID_YS = [y + NODE_H // 2 for y in NODE_YS]               # 206, 338, 470

d = D13(
    W,
    H,
    "DATA-FLOW · 01-03 §4",
    "NFS CSI에서 Trident PVC로의 데이터 이전과 롤백 경계",
    "구 NFS CSI PV(pv-old)를 Retain으로 패치하고 신규 StorageClass·PVC(data-app-new)를 준비한 뒤 워크로드를 정지하고, rsync Job 복사 후 /src·/dst를 함께 마운트해 검증·전환하며 안정화 뒤 구 NFS 자원 정리(5a) 또는 신규 쓰기 전 롤백 복구(5b)로 갈리는 데이터 흐름도.",
    lead="시작: 구 PV를 Retain으로 패치하고 신규 PVC 준비·쓰기 정지 뒤 단계별로 전환합니다",
)

# ── 1. 레인 구분선 및 배경 띠 (stroke-width 0.9로 범례 구분선 0.8과 분리) ──
for k in range(N_LANES):
    if k % 2 == 0:
        d.o.append(
            f'<rect x="12" y="{LANE_YS[k]}" width="{W - 28}" height="{LANE_H}" '
            f'fill="{INK}" fill-opacity="0.02"/>'
        )
    d.line(12, LANE_YS[k], W - 16, LANE_YS[k], RULE, 0.9)
d.line(12, LANES_BOT, W - 16, LANES_BOT, RULE, 0.9)
d.line(LABEL_W, HDR_Y, LABEL_W, LANES_BOT, RULE, 0.9)

# ── 2. 상단 단계 헤더 (Col 1 = focal ACC) ──────────────────────────────────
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
    ("구 NFS CSI", "nfs-csi", WARN),
    ("전환 · 검증", "Job · 앱", ACC),
    ("신규 Trident", "trident-nas", OK),
]
for k, (top_txt, sub_txt, col) in enumerate(LANE_LABELS):
    cx = (12 + LABEL_W) // 2  # 58
    my = MID_YS[k]
    d.t(cx, my - 4, top_txt, 13, col, KR, "middle", 700)
    d.t(cx, my + 16, sub_txt, 12, MUTED, MONO, "middle", 400)

# ── 4. 직각 화살표 (노드보다 먼저 그려 z-order 확보, 교차 0건) ──────────────
# (A) Lane 0 Retain 원본 보존 경계 (L0,C0 → L0,C3 구 자원 정리까지 점선 유지)
d.arrow([(280, MID_YS[0] - 20), (736, MID_YS[0] - 20)], WARN, "warn", 1.3, dash="4 3")
d.t(510, MID_YS[0] - 30, "Retain 원본 보존 (정리 전 유지)", 13, WARN, KR, "middle", 600)

# (B) 3 /src 검증 마운트: (L0,C0) → (L1,C2) 무결성 검증
d.arrow([(280, MID_YS[0]), (COL_CXS[2], MID_YS[0]), (COL_CXS[2], NODE_YS[1] - 2)], WARN, "warn", 1.5)
d.t((COL_CXS[1] + COL_CXS[2]) // 2, MID_YS[0] + 22, "3 /src 검증", 13, WARN, KR, "middle", 600)

# (C) 1: (L0,C0) → (L1,C1) rsync Job (/src 읽기)
d.arrow([(280, MID_YS[0] + 20), (COL_CXS[1], MID_YS[0] + 20), (COL_CXS[1], NODE_YS[1] - 2)], WARN, "warn", 1.5)
d.t(344, MID_YS[0] + 40, "1 /src 읽기", 13, WARN, KR, "middle", 600)

# (D) 쓰기 정지 트리거: (L1,C0) → (L1,C1) 점선
d.arrow([(280, MID_YS[1]), (COLS[1][0] - 4, MID_YS[1])], INFO, "info", 1.3, dash="4 3")
d.t(302, MID_YS[1] - 12, "정지", 12, INFO, KR, "middle", 600)

# (E) 신규 PVC 사전 생성: (L2,C0) → (L2,C1) 점선
d.arrow([(280, MID_YS[2]), (COLS[1][0] - 4, MID_YS[2])], INFO, "info", 1.3, dash="4 3")
d.t(302, MID_YS[2] - 12, "생성", 12, INFO, KR, "middle", 600)

# (F) 2: Focal 화살표 (L1,C1) rsync Job → (L2,C1) data-app-new (/dst 복사)
d.arrow([(COL_CXS[1], NODE_YS[1] + NODE_H), (COL_CXS[1], NODE_YS[2] - 2)], ACC, "acc", 1.6)
d.t(COL_CXS[1] - 12, LANE_YS[2] + 20, "2 /dst 복사", 13, ACC, KR, "end", 700)

# (G) 3: (L2,C1) data-app-new → (L1,C2) 무결성 검증 (3 검증 마운트)
GAP12_X = 510
d.arrow(
    [(COLS[1][0] + COLS[1][1], MID_YS[2]), (GAP12_X, MID_YS[2]), (GAP12_X, MID_YS[1]), (COLS[2][0] - 4, MID_YS[1])],
    INFO,
    "info",
    1.5,
)
d.t(GAP12_X - 8, LANE_YS[2] - 8, "3 검증 마운트", 13, INFO, KR, "end", 700)

# (H) 4: (L1,C2) 무결성 검증 → (L2,C2) 워크로드 전환
d.arrow([(COL_CXS[2], NODE_YS[1] + NODE_H), (COL_CXS[2], NODE_YS[2] - 2)], OK, "ok", 1.5)
d.t(COL_CXS[2] + 12, LANE_YS[2] + 20, "4 통과", 13, OK, KR, "start", 600)

# (I) 5a: (L2,C2) 워크로드 전환 → (L0,C3) 구 자원 정리 (구 NFS 레인으로 이동)
GAP23_X = 718
d.arrow(
    [(COLS[2][0] + COLS[2][1], MID_YS[2] - 14), (GAP23_X, MID_YS[2] - 14), (GAP23_X, MID_YS[0] + 18), (COLS[3][0] - 4, MID_YS[0] + 18)],
    OK,
    "ok",
    1.5,
)
d.t(GAP23_X - 10, MID_YS[0] + 40, "5a 정리", 13, OK, KR, "end", 700)

# (J) 5b: (L2,C2) 워크로드 전환 → (L1,C3) 롤백 복구 (빈 L2,C3 하단 우회, 교차 0건)
d.arrow(
    [(COLS[2][0] + COLS[2][1], MID_YS[2] + 14), (COL_CXS[3], MID_YS[2] + 14), (COL_CXS[3], NODE_YS[1] + NODE_H + 2)],
    BAD,
    "bad",
    1.5,
    dash="4 3",
)
d.t(COL_CXS[3], MID_YS[2] + 36, "5b 이상 시 롤백", 13, BAD, KR, "middle", 600)


# ── 5. 노드 그리기 헬퍼 (빈 셀은 그리지 않음) ───────────────────────────────
def draw_card(col_idx, row_idx, title, lines, col, tinted=False, focal=False):
    x, w, _, _ = COLS[col_idx]
    y = NODE_YS[row_idx]
    cx = x + w // 2
    if focal:
        d.tone(x, y, w, NODE_H, ACC, r=6, op="16", sw=1.6)
    elif tinted:
        d.tone(x, y, w, NODE_H, col, r=6, op="12", sw=1.2)
    else:
        d.box(x, y, w, NODE_H, PAPER2, col, 1.0, r=6)
    is_ko_t = any("가" <= ch <= "힣" for ch in title)
    title_col = ACC if focal else (col if tinted else INK)
    if len(lines) == 1:
        d.t(cx, y + 30, title, 13, title_col, KR if is_ko_t else MONO, "middle", 700)
        s0, c0, m0 = lines[0]
        d.t(cx, y + 54, s0, 12 if m0 else 13, c0, MONO if m0 else KR, "middle", 500)
    else:
        d.t(cx, y + 22, title, 13, title_col, KR if is_ko_t else MONO, "middle", 700)
        s0, c0, m0 = lines[0]
        s1, c1, m1 = lines[1]
        d.t(cx, y + 44, s0, 12 if m0 else 13, c0, MONO if m0 else KR, "middle", 500)
        d.t(cx, y + 64, s1, 12 if m1 else 13, c1, MONO if m1 else KR, "middle", 400)


# Col 0: 사전 준비
draw_card(0, 0, "data-app-old", [("pv-old · Retain", WARN, True), ("Delete → Retain", MUTED, True)], WARN, tinted=True)
draw_card(0, 1, "워크로드 정지", [("scale --replicas=0", INFO, True), ("쓰기 차단 · YAML 백업", MUTED, False)], INFO)
draw_card(0, 2, "신규 SC · PVC 준비", [("trident-nas 생성", INFO, False), ("여유 공간 사전 확인", MUTED, False)], INFO)

# Col 1: 데이터 복사 (Focal Node = rsync Job)
draw_card(1, 1, "rsync Job", [("-aHAX --numeric-ids", INK, True), ("--delete · 스냅샷 제외", MUTED, False)], ACC, focal=True)
draw_card(1, 2, "data-app-new", [("pv-new · Bound", INFO, True), ("trident-nas", MUTED, True)], INFO)

# Col 2: 검증 · 전환
draw_card(2, 1, "무결성 검증", [("rsync -n · sha256", INK, True), ("find · du · UID·GID", MUTED, True)], OK)
draw_card(2, 2, "워크로드 전환", [("pv-new 마운트", OK, False), ("앱 기동 · 스모크", MUTED, False)], OK, tinted=True)

# Col 3: 롤백 · 정리 (구 자원 정리는 구 NFS 레인 0, 롤백 복구는 앱 전환 레인 1)
draw_card(3, 0, "구 자원 정리", [("PVC → PV → SC → CSI", OK, True), ("안정화 확인 후", MUTED, False)], OK, tinted=True)
draw_card(3, 1, "롤백 복구", [("data-app-old 재연결", BAD, False), ("신규 쓰기 전 즉시", MUTED, False)], BAD, tinted=True)

# ── 6. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("Retain 구 PV", WARN),
        ("정지 · 신규 준비", INFO),
        ("rsync 복사 (핵심)", ACC),
        ("검증 · 전환 · 정리", OK),
        ("롤백 분기", BAD),
    ],
)

out = d.save("01-03.csi-migration-data-flow.svg")
print("saved:", out)
