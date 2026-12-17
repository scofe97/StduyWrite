# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
# 01-05.layer-vs-mount-cache — 빌드 캐시 5종 × 저장·중간층·원격 내보내기·최종 이미지 포함 행렬
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

LEFT_PAD = 16
RIGHT_PAD = 16
COMP_W = 196
GAP_CR = 12
COL_W = 168
COL_GAP = 16
HEADER_Y = 96
HEADER_H = 52
ROW_H = 48
ROW_STRIDE = 56

COLS = [
    ("저장 위치", "보관 장소"),
    ("중간 스테이지", "builder 층"),
    ("원격 내보내기", "--cache-to"),
    ("최종 이미지", "런타임 포함"),
]

ROWS = [
    ("레이어 캐시", "COPY · RUN"),
    ("캐시 마운트", "--mount=cache"),
    ("inline", "type=inline"),
    ("registry max", "type=registry"),
    ("local", "type=local"),
]

# (row, col): (value, sub_or_None, color, is_focal)
CELLS = {
    (0, 0): ("빌더 로컬", None, INFO, False),
    (0, 1): ("보관", None, OK, False),
    (0, 2): ("가능", None, OK, False),
    (0, 3): ("최종만 포함", None, INFO, False),

    (1, 0): ("빌더 로컬", None, INFO, False),
    (1, 1): ("공유 유지", None, OK, False),
    (1, 2): ("미지원", "로컬 전용", ACC, True),
    (1, 3): ("미포함", None, OK, False),

    (2, 0): ("이미지 내부", None, INFO, False),
    (2, 1): ("불가(min)", None, BAD, False),
    (2, 2): ("이미지 동반", None, WARN, False),
    (2, 3): ("메타만 포함", None, WARN, False),

    (3, 0): ("별도 태그", None, INFO, False),
    (3, 1): ("전부 보관", None, OK, False),
    (3, 2): ("지원(max)", None, OK, False),
    (3, 3): ("미포함", None, OK, False),

    (4, 0): ("로컬 폴더", None, INFO, False),
    (4, 1): ("지원(max)", None, OK, False),
    (4, 2): ("폴더 출력", None, WARN, False),
    (4, 3): ("미포함", None, OK, False),
}

W = LEFT_PAD + COMP_W + GAP_CR + len(COLS) * COL_W + (len(COLS) - 1) * COL_GAP + RIGHT_PAD  # 960
ROWS_TOP = HEADER_Y + HEADER_H + 16  # 164
ROWS_BOTTOM = ROWS_TOP + (len(ROWS) - 1) * ROW_STRIDE + ROW_H  # 436
LEG_Y = ROWS_BOTTOM + 24  # 460
H = LEG_Y + 48  # 508
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 01-05 MATRIX",
    "빌드 캐시 5종의 저장 위치와 원격 내보내기 경계",
    "레이어 캐시, 캐시 마운트, inline, registry max, local 5종의 저장 위치·중간 스테이지·원격 내보내기·최종 이미지 포함 여부 비교 행렬",
    lead="캐시 마운트는 로컬 빌드에만 남으며 --cache-to=type=registry 로 자동 내보내기 되지 않습니다",
)

# 1. Header row
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 22, "캐시 방식", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 40, "비교 축 4종", 12, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
    d.box(cx, HEADER_Y, COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    d.t(cx + COL_W // 2, HEADER_Y + 22, name, 13, INK, KR, "middle", 600)
    sub_kr = any("가" <= c <= "힣" for c in sub)
    d.t(cx + COL_W // 2, HEADER_Y + 40, sub, 12, MUTED, KR if sub_kr else MONO, "middle")

# 2. Data rows (no connectors per matrix spec)
for i, (rname, rhint) in enumerate(ROWS):
    ry = ROWS_TOP + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 6)
    name_kr = any("가" <= c <= "힣" for c in rname)
    d.t(LEFT_PAD + 14, ry + 20, rname, 13, INK, KR if name_kr else MONO, "start", 600)
    d.t(LEFT_PAD + 14, ry + 38, rhint, 12, MUTED, MONO, "start")

    for j in range(len(COLS)):
        cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
        val, sub, col, focal = CELLS[(i, j)]
        d.tone(cx, ry, COL_W, ROW_H, col, 6, "18" if focal else "12", 1.6 if focal else 1.1)
        if sub:
            d.t(cx + COL_W // 2, ry + 20, val, 13, col, KR, "middle", 700)
            d.t(cx + COL_W // 2, ry + 38, sub, 12, INK, KR, "middle", 500)
        else:
            d.t(cx + COL_W // 2, ry + 28, val, 13, col, KR, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("지원·분리", OK),
        ("제약·수동", WARN),
        ("핵심 경계", ACC),
        ("불가", BAD),
        ("위치·포함", INFO),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-05.layer-vs-mount-cache.svg")
d.save(out_path)
print("ok gen-01-05.layer-vs-mount-cache")
