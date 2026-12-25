#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
# 사실 출처: Docker Engine v23.0 Release Notes (API 1.42) · Docker CLI Reference (rm, run, system/prune, volume/prune, builder/prune, buildx/prune) · docker/cli system/prune.go · moby/buildkit cache/manager.go
"""Docker 정리 명령 6종 × 디스크 점유 대상 6종 삭제·보존 비교 행렬."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

LEFT_PAD = 16
RIGHT_PAD = 16
COMP_W = 192
GAP_CR = 12
COL_W = 114
COL_GAP = 8
HEADER_Y = 96
HEADER_H = 52
ROW_H = 48
ROW_STRIDE = 56

COLS = [
    ("쓰기 계층", "중지 컨테이너"),
    ("이미지", "미사용 레이어"),
    ("빌드 캐시", "BuildKit"),
    ("익명 볼륨", "anonymous"),
    ("이름 볼륨", "named"),
    ("실행 로그", "*-json.log"),
]

ROWS = [
    ("docker rm", "중지 지정"),
    ("docker rm -v", "docker run --rm"),
    ("system prune", "기본 옵션"),
    ("system prune", "-a --volumes"),
    ("volume prune", "v23+ 기본"),
    ("builder prune", "기본 옵션"),
]

# (row, col): (value, sub_or_None, color, is_focal)
# OK=보존, WARN=부분·지정 삭제, BAD=일괄 삭제, INFO=대상 외, ACC=핵심 경계(focal 1곳)
CELLS = {
    (0, 0): ("지정 삭제", None, WARN, False),
    (0, 1): ("보존", None, OK, False),
    (0, 2): ("보존", None, OK, False),
    (0, 3): ("보존", None, OK, False),
    (0, 4): ("보존", None, OK, False),
    (0, 5): ("미대상", None, INFO, False),

    (1, 0): ("지정 삭제", None, WARN, False),
    (1, 1): ("보존", None, OK, False),
    (1, 2): ("보존", None, OK, False),
    (1, 3): ("연결 삭제", None, WARN, False),
    (1, 4): ("보존", None, OK, False),
    (1, 5): ("미대상", None, INFO, False),

    (2, 0): ("일괄 삭제", None, BAD, False),
    (2, 1): ("dangling만", None, WARN, False),
    (2, 2): ("미사용 삭제", "내부·공유 제외", WARN, False),
    (2, 3): ("보존", None, OK, False),
    (2, 4): ("보존", None, OK, False),
    (2, 5): ("미대상", None, INFO, False),

    (3, 0): ("일괄 삭제", None, BAD, False),
    (3, 1): ("전체 삭제", None, BAD, False),
    (3, 2): ("전체 삭제", None, BAD, False),
    (3, 3): ("일괄 삭제", None, BAD, False),
    (3, 4): ("보존", None, OK, False),
    (3, 5): ("미대상", None, INFO, False),

    (4, 0): ("보존", None, OK, False),
    (4, 1): ("보존", None, OK, False),
    (4, 2): ("보존", None, OK, False),
    (4, 3): ("일괄 삭제", None, BAD, False),
    (4, 4): ("보존", "--all 시 삭제", ACC, True),
    (4, 5): ("미대상", None, INFO, False),

    (5, 0): ("보존", None, OK, False),
    (5, 1): ("보존", None, OK, False),
    (5, 2): ("미사용 삭제", "내부·공유 제외", WARN, False),
    (5, 3): ("보존", None, OK, False),
    (5, 4): ("보존", None, OK, False),
    (5, 5): ("미대상", None, INFO, False),
}

W = LEFT_PAD + COMP_W + GAP_CR + len(COLS) * COL_W + (len(COLS) - 1) * COL_GAP + RIGHT_PAD  # 960
ROWS_TOP = HEADER_Y + HEADER_H + 16  # 164
ROWS_BOTTOM = ROWS_TOP + (len(ROWS) - 1) * ROW_STRIDE + ROW_H  # 492
LEG_Y = ROWS_BOTTOM + 24  # 516
H = LEG_Y + 48  # 564
assert W % 4 == 0 and H % 4 == 0 and W <= 1000 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 05-01 MATRIX",
    "정리 명령 6종과 디스크 점유 대상 6종의 삭제·보존 경계",
    "docker rm, rm -v, system prune, system prune -a --volumes, volume prune, builder prune 6종이 "
    "쓰기 계층, 이미지, 빌드 캐시, 익명 볼륨, 이름 볼륨, 실행 중 json-file 로그를 삭제·보존하는 경계 행렬",
    lead="v23.0+ 기준 · system·builder 기본 빌드 캐시는 동일(internal·frontend·shared 제외) · 실행 로그는 6종 미대상",
)

# 1. Header row
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 22, "정리 명령", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 40, "점유 대상 6종", 12.5, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
    d.box(cx, HEADER_Y, COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    d.t(cx + COL_W // 2, HEADER_Y + 22, name, 13, INK, KR, "middle", 600)
    sub_kr = any("가" <= c <= "힣" for c in sub)
    d.t(cx + COL_W // 2, HEADER_Y + 40, sub, 11.5 if not sub_kr else 12.5, MUTED, KR if sub_kr else MONO, "middle")

# 2. Data rows (no connectors per matrix spec)
for i, (rname, rhint) in enumerate(ROWS):
    ry = ROWS_TOP + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 6)
    d.t(LEFT_PAD + 14, ry + 20, rname, 12.5, INK, MONO, "start", 600)
    hint_kr = any("가" <= c <= "힣" for c in rhint)
    d.t(LEFT_PAD + 14, ry + 38, rhint, 12.5 if hint_kr else 11.5, MUTED, KR if hint_kr else MONO, "start")

    for j in range(len(COLS)):
        cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
        val, sub, col, focal = CELLS[(i, j)]
        d.tone(cx, ry, COL_W, ROW_H, col, 6, "18" if focal else "12", 1.6 if focal else 1.1)
        if sub:
            d.t(cx + COL_W // 2, ry + 20, val, 13, col, KR, "middle", 700)
            d.t(cx + COL_W // 2, ry + 38, sub, 12.5, INK, KR, "middle", 500)
        else:
            d.t(cx + COL_W // 2, ry + 28, val, 13, col, KR, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("안전 보존", OK),
        ("부분·지정 삭제", WARN),
        ("일괄 삭제", BAD),
        ("핵심 경계", ACC),
        ("명령 미대상", INFO),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "05-01.docker-prune-scope.svg")
d.save(out_path)
print(f"ok {pathlib.Path(out_path).name}")
