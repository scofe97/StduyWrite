#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process — 3개 실행 주체 레인(클러스터·NFS 서버·MinIO)과 5개 공정 열(1 정지 → 단일 focal 2 압축·검증 → 3a 보관·검증 → 3b 잔여 정리 → 4 오삭제 복구)로 Retain 잔여 정리·MinIO 원격 재다운로드 검증·자동 만료(ILM)·같은 이름 PVC 복구 절차를 보이는 공정도.
"""Retain 정리·MinIO 아카이빙·복구 4단계 공정도 생성기.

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
W = 996
LABEL_W = 84
HDR_Y, HDR_H = 92, 40
LANE_Y0 = 140
LANE_H = 140
NODE_PAD = 24
NODE_H = LANE_H - NODE_PAD * 2  # 92
N_LANES = 3

LANES_BOT = LANE_Y0 + N_LANES * LANE_H  # 560
LEG_Y = LANES_BOT + 16                  # 576
H = LEG_Y + 48                          # 624 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 5열(Steps): 열 폭 156px, 열 간격 28px 균일 (x=92..984)
COL_W = 156
COL_GAP = 28
COL_X0 = 92
STEP_DEFS = [
    ("1 정지", False),
    ("2 압축·검증", True),   # focal step
    ("3a 보관·검증", False),
    ("3b 잔여 정리", False),
    ("4 오삭제 복구", False),
]
COLS = [
    (COL_X0 + j * (COL_W + COL_GAP), COL_W, lab, is_focal)
    for j, (lab, is_focal) in enumerate(STEP_DEFS)
]
COL_CXS = [x + w // 2 for x, w, _, _ in COLS]  # 170, 354, 538, 722, 906
LANE_YS = [LANE_Y0 + k * LANE_H for k in range(N_LANES)]  # 140, 280, 420
NODE_YS = [y + NODE_PAD for y in LANE_YS]                 # 164, 304, 444
MID_YS = [y + NODE_H // 2 for y in NODE_YS]               # 210, 350, 490

d = D13(
    W,
    H,
    "PROCESS · 01-01 §4",
    "Retain 정리·MinIO 아카이빙·복구 4단계",
    "클러스터에서 whenScaled 정책 확인 후 워크로드를 정지하고 NFS 서버에서 tar·zstd 압축과 전체 tar -tf 검증·체크섬 생성을 마친 뒤, MinIO 업로드·재다운로드 검증 통과와 자동 만료(ILM, 기한 뒤 복구 불가) 설정 후 PVC·PV·NFS 잔여를 정리하며 오삭제 시 보관 기한 안에 내려받아 같은 이름 PVC 바인딩으로 복구하는 4단계 공정도.",
    lead="시작: Retain PV 정리 — 정지 → 압축·검증 → MinIO 원격 검증·정리 → 기한 내 복구",
)

# ── 1. 레인 구분선 및 배경 띠 (stroke-width 0.9로 범례 구분선 0.8과 분리) ──
for k in range(N_LANES):
    if k % 2 == 0:
        d.o.append(
            f'<rect x="12" y="{LANE_YS[k]}" width="{W - 24}" height="{LANE_H}" '
            f'fill="{INK}" fill-opacity="0.02"/>'
        )
    d.line(12, LANE_YS[k], W - 12, LANE_YS[k], RULE, 0.9)
d.line(12, LANES_BOT, W - 12, LANES_BOT, RULE, 0.9)
d.line(LABEL_W, HDR_Y, LABEL_W, LANES_BOT, RULE, 0.9)

# ── 2. 상단 단계 헤더 (Col 1 = focal ACC) ──────────────────────────────────
for x, w, label, is_focal in COLS:
    cx = x + w // 2
    if is_focal:
        d.tone(x + 4, HDR_Y + 4, w - 8, HDR_H - 8, ACC, r=6, op="18", sw=1.2)
        d.t(cx, HDR_Y + 25, label, 13, ACC, KR, "middle", 700)
    else:
        d.box(x + 4, HDR_Y + 4, w - 8, HDR_H - 8, PAPER2, RULE, 0.9, r=6)
        d.t(cx, HDR_Y + 25, label, 13, INK, KR, "middle", 600)

# ── 3. 왼쪽 실행 주체 레인 라벨 ────────────────────────────────────────────
LANE_LABELS = [
    ("클러스터", "kubectl", INFO),
    ("NFS 서버", "tar · rm", ACC),
    ("MinIO", "자동만료", OK),
]
for k, (top_txt, sub_txt, col) in enumerate(LANE_LABELS):
    cx = (12 + LABEL_W) // 2  # 48
    my = MID_YS[k]
    is_ko = any("가" <= ch <= "힣" for ch in top_txt)
    is_ko_sub = any("가" <= ch <= "힣" for ch in sub_txt)
    d.t(cx, my - 4, top_txt, 13, col, KR if is_ko else MONO, "middle", 700)
    d.t(cx, my + 16, sub_txt, 13 if is_ko_sub else 11, MUTED, KR if is_ko_sub else MONO, "middle", 400)

# ── 4. 직각 화살표 (노드보다 먼저 그려 z-order 확보, 교차 0건) ──────────────
# 1: (L0,C0) 워크로드 정지 → (L1,C1) 압축·전체 검증
d.arrow(
    [(COLS[0][0] + COL_W, MID_YS[0]), (COL_CXS[1], MID_YS[0]), (COL_CXS[1], NODE_YS[1] - 2)],
    INFO,
    "info",
    1.5,
)
d.t(304, MID_YS[0] - 12, "1 쓰기 중지", 13, INFO, KR, "middle", 600)

# 2 (focal-out): (L1,C1) 압축·전체 검증 → (L2,C2) MinIO 보관·원격 검증
d.arrow(
    [(COLS[1][0] + COL_W, MID_YS[1]), (COL_CXS[2], MID_YS[1]), (COL_CXS[2], NODE_YS[2] - 2)],
    ACC,
    "acc",
    1.6,
)
d.t(488, MID_YS[1] - 12, "2 tar -tf OK", 13, ACC, KR, "middle", 700)

# 3a: (L2,C2) MinIO 원격 재다운로드 검증 완료 → C2-C3 복도 상승 → (L0,C3) PVC·PV 삭제
GAP23_X = COLS[2][0] + COL_W + COL_GAP // 2  # 630
d.arrow(
    [(COLS[2][0] + COL_W, MID_YS[2] - 16), (GAP23_X, MID_YS[2] - 16), (GAP23_X, MID_YS[0]), (COLS[3][0] - 2, MID_YS[0])],
    WARN,
    "warn",
    1.5,
)
d.t(GAP23_X - 10, 228, "3a 원격 검증 OK", 13, WARN, KR, "end", 600)

# 3b: (L0,C3) PVC·PV 삭제 → (L1,C3) NFS 잔여 삭제
d.arrow(
    [(COL_CXS[3], NODE_YS[0] + NODE_H), (COL_CXS[3], NODE_YS[1] - 2)],
    BAD,
    "bad",
    1.5,
)
d.t(COL_CXS[3] + 12, 296, "3b 삭제", 13, BAD, KR, "start", 600)

# 4a (점선 복구 분기): (L2,C2) MinIO 아카이브 → 빈 하단 레인 경유 → (L1,C4) 추출
d.arrow(
    [(COLS[2][0] + COL_W, MID_YS[2] + 16), (COL_CXS[4], MID_YS[2] + 16), (COL_CXS[4], NODE_YS[1] + NODE_H + 2)],
    INFO,
    "info",
    1.5,
    dash="4 3",
)
d.t(762, MID_YS[2] + 38, "4a 기한 내 내려받기", 13, INFO, KR, "middle", 600)

# 4b: (L1,C4) 아카이브 추출 → (L0,C4) 같은 이름 PVC 복구·기동
d.arrow(
    [(COL_CXS[4], NODE_YS[1]), (COL_CXS[4], NODE_YS[0] + NODE_H + 2)],
    OK,
    "ok",
    1.5,
)
d.t(COL_CXS[4] + 12, 296, "4b 복구", 13, OK, KR, "start", 600)


# ── 5. 노드 그리기 헬퍼 (빈 셀은 그리지 않음) ───────────────────────────────
def draw_card(col_idx, row_idx, title, line1, line2, col, tinted=False, focal=False, m1=True, m2=False):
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
    d.t(cx, y + 25, title, 13, title_col, KR if is_ko_t else MONO, "middle", 700)
    d.t(cx, y + 50, line1, 11 if m1 else 13, INK, MONO if m1 else KR, "middle", 500)
    d.t(cx, y + 74, line2, 11 if m2 else 13, MUTED, MONO if m2 else KR, "middle", 400)


# Col 0: 1단계 워크로드 정지
draw_card(0, 0, "워크로드 정지", "whenScaled · scale 0", "PV · subDir 기록", INFO, m1=True, m2=False)

# Col 1: 2단계 압축·전체 검증 (단일 Focal 노드)
draw_card(1, 1, "zstd 압축 · 검증", "tar --numeric-owner", "tar -tf · sha256", ACC, focal=True, m1=True, m2=True)

# Col 2: 3a단계 MinIO 보관·원격 검증·ILM 만료
draw_card(2, 2, "MinIO · 자동만료", "재다운로드 sha256 OK", "기한 뒤 복구 불가", OK, tinted=True, m1=False, m2=False)

# Col 3: 3b단계 PV·PVC·NFS 잔여 삭제
draw_card(3, 0, "PVC · PV 삭제", "Retain 확인 · delete", "전체 PV 목록 대조", WARN, tinted=True, m1=False, m2=False)
draw_card(3, 1, "NFS 잔여 삭제", "rm -rf 잔여 경로", "공간 회수 완료", BAD, tinted=True, m1=False, m2=False)

# Col 4: 4단계 오삭제 복구
draw_card(4, 1, "아카이브 추출", "mc cp · sha256 -c", "tar -xp 새 경로 복원", INFO, m1=True, m2=False)
draw_card(4, 0, "같은 이름 PVC 복구", "claimRef · Bound", "원래 replicas · id", OK, tinted=True, m1=True, m2=False)

# ── 6. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("정지 · 추출", INFO),
        ("압축·검증 관문 (핵심)", ACC),
        ("MinIO 보관 · 복구", OK),
        ("PV·PVC 정리", WARN),
        ("NFS 영구 삭제", BAD),
    ],
)

out = d.save("01-01.retain-archive-recovery-flow.svg")
print("saved:", out)
