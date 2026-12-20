# 타입 스펙: type-layers
# 동일 Ring 0~3 수평 층 축에서 네이티브·링 강등(0/1/3)·동적 바이너리 변환(BT, 32비트 IA-32) 3개 배치를 대조
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 504
d = D(
    W,
    H,
    "PROTECTION RINGS · 01-01",
    "링 강등(0/1/3)과 동적 바이너리 변환",
    "네이티브 0/3 배치와 링 강등의 POPF 무음 실패 및 64비트 Ring 0~2 U/S=0 압축, 32비트 IA-32 동적 바이너리 변환(BT) 비교",
    "위 Ring 3(낮은 권한)에서 아래 Ring 0(최고 특권)으로 내려갈수록 권한이 높아집니다.",
)

# 좌표 공식 (4의 배수)
IDX_X = 16
IDX_W = 92
COL_XS = [124, 356, 712]
COL_WS = [212, 212, 232]

ROW_Y0 = 144
ROW_H = 56
ROW_GAP = 20
ROW_STRIDE = ROW_H + ROW_GAP  # 76 -> 마지막 바닥 144 + 3*76 + 56 = 428

# 왼쪽 권한 방향 표시 (회전 금지, 낮음 → 높음 방향 명시)
d.t(IDX_X + IDX_W // 2, 104, "권한", 13, MUTED, KR, "middle", 600)
d.t(IDX_X + IDX_W // 2, 122, "낮음→높음 ↓", 13, MUTED, KR, "middle", 600)

# 열 제목
col_headers = [
    ("네이티브 (0 / 3)", "", INK),
    ("링 강등 (0 / 1 / 3)", "", BAD),
    ("동적 바이너리 변환 (BT)", "32비트 IA-32", ACC),
]
for ci, (title, sub, tc) in enumerate(col_headers):
    cx = COL_XS[ci] + COL_WS[ci] // 2
    if sub:
        d.t(cx, 104, title, 13, tc, KR, "middle", 600)
        d.t(cx, 122, sub, 13, MUTED, KR, "middle", 500)
    else:
        d.t(cx, 116, title, 13, tc, KR, "middle", 600)

# 층 인덱스 태그 (Ring 3 → Ring 0)
rings = [
    ("Ring 3", "User"),
    ("Ring 2", "미사용"),
    ("Ring 1", "강등 층"),
    ("Ring 0", "최고 권한"),
]
for ri, (tag, sub) in enumerate(rings):
    y = ROW_Y0 + ri * ROW_STRIDE
    d.box(IDX_X, y, IDX_W, ROW_H, PAPER2, RULE, 0.9, r=6)
    d.t(IDX_X + IDX_W // 2, y + 24, tag, 13, INK, MONO, "middle", 600)
    d.t(IDX_X + IDX_W // 2, y + 44, sub, 13, MUTED, KR if any("가" <= ch <= "힣" for ch in sub) else MONO, "middle", 400)

# 셀 정의: (col, row, title, sub, sub_fam, tone_color, focal)
cells = [
    # 열 0: 네이티브
    (0, 0, "응용 프로그램", "User 직접 실행", KR, OK, False),
    (0, 1, "미사용", "", KR, None, False),
    (0, 2, "미사용", "", KR, None, False),
    (0, 3, "OS 커널", "하드웨어 독점", KR, INFO, False),
    # 열 1: 링 강등
    (1, 0, "게스트 앱", "User 직접 실행", KR, OK, False),
    (1, 1, "미사용", "", KR, None, False),
    (1, 2, "게스트 OS", "POPF IF 무시", KR, BAD, False),
    (1, 3, "VMM", "Supervisor", MONO, INFO, False),
    # 열 2: VMware BT (32비트 IA-32)
    (2, 0, "게스트 앱", "직접 실행", KR, OK, False),
    (2, 1, "미사용", "", KR, None, False),
    (2, 2, "게스트 OS (번역 캐시)", "치환 코드 실행", KR, WARN, False),
    (2, 3, "VMM · 바이너리 변환기", "기본 블록 스캔 · 치환", KR, ACC, True),
]

for ci, ri, title, sub, sub_fam, tc, focal in cells:
    x = COL_XS[ci]
    w = COL_WS[ci]
    y = ROW_Y0 + ri * ROW_STRIDE
    cx = x + w // 2
    if focal:
        d.tone(x, y, w, ROW_H, ACC, r=6, op="12", sw=1.4)
    elif tc:
        d.tone(x, y, w, ROW_H, tc, r=6, op="10", sw=1.0)
    else:
        d.box(x, y, w, ROW_H, PAPER2, RULE, 0.8, r=6)

    if sub:
        d.t(cx, y + 24, title, 13, INK if tc else MUTED, KR, "middle", 600 if tc else 400)
        d.t(cx, y + 44, sub, 13, tc if tc in (BAD, ACC, WARN, OK) else MUTED, sub_fam, "middle", 500 if tc in (BAD, ACC) else 400)
    else:
        d.t(cx, y + 33, title, 13, SOFT, KR, "middle", 400)

# 열 1 우측 세로 브래킷: 64비트에서 Ring 0~2 전체가 U/S=0 Supervisor 권한 공유
y_r2_top = ROW_Y0 + 1 * ROW_STRIDE          # 220
y_r0_bot = ROW_Y0 + 3 * ROW_STRIDE + ROW_H  # 428
y_mid = (y_r2_top + y_r0_bot) // 2          # 324
d.path(f"M 576 {y_r2_top} L 588 {y_r2_top} L 588 {y_r0_bot} L 576 {y_r0_bot}", BAD, 1.3)
d.path(f"M 588 {y_mid} L 600 {y_mid}", BAD, 1.3)
d.tone(600, y_mid - 24, 96, 48, BAD, r=6, op="10", sw=1.0)
d.t(648, y_mid - 4, "64비트", 13, BAD, KR, "middle", 600)
d.t(648, y_mid + 14, "U/S=0 공유", 13, INK, KR, "middle", 500)

# 열 2 내부 흐름: Ring 0 VMM 기본 블록 스캔·치환 → Ring 1 게스트 OS 번역 캐시 실행
bt_cx = COL_XS[2] + COL_WS[2] // 2
y_from = ROW_Y0 + 3 * ROW_STRIDE            # 372 (Ring 0 상단)
y_to = ROW_Y0 + 2 * ROW_STRIDE + ROW_H      # 352 (Ring 1 하단)
d.arrow([(bt_cx, y_from), (bt_cx, y_to)], c=ACC, m="acc", sw=1.6)

d.legend(
    456,
    [
        ("직접 실행", OK),
        ("커널·VMM", INFO),
        ("무음 실패·압축", BAD),
        ("번역 캐시", WARN),
        ("BT 변환 (핵심)", ACC),
    ],
)

d.save("01-01.ring-deprivilege-and-bt.svg")
