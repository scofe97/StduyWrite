"""폐쇄망 모델·엔진·파서 교체 검증과 롤백 절차."""
# 타입 스펙: type-process
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 504
d = D(
    W, H,
    "AIR-GAPPED MODEL REFRESH · WORKFLOW",
    "폐쇄망 모델·엔진 교체 4영역 점검과 롤백 흐름",
    "네 가지 연쇄 변경 영역을 반입 검역부터 스테이징 선교체, 평가 회귀, 운영 전환과 롤백까지 검증하는 절차",
    lead="가중치 파일만 바꾸면 도구 호출과 파서 색인이 어긋나므로 스테이징 선검증과 즉시 롤백 경로를 고정합니다",
)

COL_X = 180
COL_W = 152
STEP_W = 140
LANES_Y = [152, 240, 328]
LANE_H = 76
BOX_H = 60

STEPS = [
    ("01", "반입 · 검역", False),
    ("02", "스테이징 선교체", True),
    ("03", "업무 평가 · 부하", False),
    ("04", "운영 전환", False),
    ("05", "감시 · 롤백", False),
]

LANES = [
    ("DEP", "변경 4영역"),
    ("VER", "검증 관문"),
    ("OPS", "반영 · 복구"),
]

# 레인 배경 및 좌측 라벨
for idx, (key, label) in enumerate(LANES):
    ly = LANES_Y[idx]
    d.box(24, ly, W - 48, LANE_H, PAPER, RULE, 0.8, r=6)
    d.t(40, ly + 32, key, 11, SOFT, MONO, "start", 600)
    d.t(40, ly + 54, label, 13, INK, KR, "start", 600)

# 단계 헤더 칩
for j, (num, title, focal) in enumerate(STEPS):
    cx = COL_X + j * COL_W + STEP_W // 2
    chip_c = ACC if focal else INFO
    d.tone(cx - 18, 104, 36, 20, chip_c, r=10, op="22", sw=1.1)
    d.t(cx, 118, num, 11, chip_c, MONO, "middle", 600)
    d.t(cx, 140, title, 13, ACC if focal else INK, KR, "middle", 600)

def cell(step_j, lane_i, title, sub, tone_c=None, focal=False):
    x = COL_X + step_j * COL_W
    y = LANES_Y[lane_i] + 8
    if focal:
        d.tone(x, y, STEP_W, BOX_H, ACC, r=6, op="1A", sw=1.5)
        tc = ACC
    elif tone_c:
        d.tone(x, y, STEP_W, BOX_H, tone_c, r=6, op="12", sw=1.1)
        tc = tone_c
    else:
        d.box(x, y, STEP_W, BOX_H, PAPER2, RULE, 1.0, r=6)
        tc = INK
    d.t(x + STEP_W / 2, y + 25, title, 13, tc, KR, "middle", 600)
    d.t(x + STEP_W / 2, y + 46, sub, 13, MUTED, KR, "middle")
    return x, y

def cx_of(j):
    return COL_X + j * COL_W + STEP_W // 2

def cy_of(i):
    return LANES_Y[i] + 8 + BOX_H // 2

# 직교 화살표 먼저 (z-order)
d.arrow([(COL_X + STEP_W, cy_of(1)), (COL_X + COL_W, cy_of(1))], ACC, "acc", 1.4)
d.arrow([(COL_X + COL_W + STEP_W, cy_of(1)), (COL_X + 2 * COL_W, cy_of(1))], ACC, "acc", 1.4)
d.arrow([(COL_X + 2 * COL_W + STEP_W, cy_of(1)), (cx_of(3) - 24, cy_of(1)), (cx_of(3) - 24, LANES_Y[2] + 8)], OK, "ok", 1.4)
d.arrow([(COL_X + 3 * COL_W + STEP_W, cy_of(2)), (COL_X + 4 * COL_W, cy_of(2))], BAD, "bad", 1.4, dash="4 3")

# 셀 배치
# DEP 레인: 본문 §4 의 네 영역. 화살표 x 는 받는 검증 상자 안에 둔다
AREA_W, AREA_GAP = 108, 12
AREAS = [
    ("대용량 반입", "가중치 · 이미지", cx_of(0) - 18, MUTED, "ar"),
    ("GPU · 엔진 설정", "TP · 양자화", cx_of(1) - 44, INFO, "info"),
    ("도구 호출 규약", "템플릿 · 파서", cx_of(1) + 44, INFO, "info"),
    ("파서 · 색인", "청킹 · 벡터 차원", cx_of(2) + 38, INFO, "info"),
]
for i, (title, sub, ax, color, marker) in enumerate(AREAS):
    x = COL_X + i * (AREA_W + AREA_GAP)
    y = LANES_Y[0] + 8
    d.arrow([(ax, y + BOX_H), (ax, LANES_Y[1] + 8)], color, marker, 1.3)
    d.tone(x, y, AREA_W, BOX_H, INFO, r=6, op="12", sw=1.1)
    d.t(x + AREA_W / 2, y + 25, title, 13, INFO, KR, "middle", 600)
    d.t(x + AREA_W / 2, y + 46, sub, 13, MUTED, KR, "middle")

cell(0, 1, "체크섬 · 스캔", "쿼터 · 해시 대조", None)
cell(1, 1, "스테이징 선교체", "운영 동일 GPU", focal=True)
cell(2, 1, "Golden Set 회귀", "도구호출 · TTFT", WARN)

cell(3, 2, "단계적 전환", "이전 볼륨 보존", OK)
cell(4, 2, "즉시 롤백", "OOM · 회귀 복구", BAD)

Y_LEG = 456
d.legend(Y_LEG, [
    ("4영역 입력", INFO),
    ("스테이징 (focal)", ACC),
    ("회귀 관문", WARN),
    ("운영 전환", OK),
    ("즉시 롤백", BAD),
])

d.save(str(_HERE.parent / "01-01.airgap-model-refresh.svg"))
