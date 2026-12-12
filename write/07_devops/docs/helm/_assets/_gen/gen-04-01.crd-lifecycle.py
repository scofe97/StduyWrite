# 타입 스펙: type-dp-security-matrix
# 1·2절 CRD 배치 방식별 생명주기 결과 비교 (crds/ vs templates/ vs templates/ + keep)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

LEFT_PAD = 12
RIGHT_PAD = 48
COMP_W = 208
GAP_CR = 12
COL_W = 200
COL_GAP = 16
HEADER_Y = 92
HEADER_H = 52
ROW_H = 56
ROW_STRIDE = 64

COLS = [
    ("crds/ 디렉터리", "설치 전용 · 미추적"),
    ("templates/ 일반", "릴리스 소유권 포함"),
    ("templates/ + keep", "resource-policy: keep"),
]

ROWS = [
    ("helm install", "최초 배포"),
    ("helm upgrade", "spec.size 추가"),
    ("helm uninstall", "릴리스 삭제"),
    ("다른 이름 재설치", "rel-keep-2"),
]

# (row, col): (value, sub, color, is_focal)
CELLS = {
    (0, 0): ("CRD 생성", "릴리스 매니페스트 제외", OK, False),
    (0, 1): ("CRD 생성", "소유권 어노테이션 등록", OK, False),
    (0, 2): ("CRD 생성", "keep 주석 함께 등록", OK, False),

    (1, 0): ("미반영 (무시)", "color 만 유지 · size 누락", WARN, False),
    (1, 1): ("스키마 반영", "spec.size 필드 추가", OK, False),
    (1, 2): ("스키마 반영", "spec.size 필드 추가", OK, False),

    (2, 0): ("CRD · CR 유지", "sample-1 생존", OK, False),
    (2, 1): ("CRD · CR 전소", "sample-1 연쇄 삭제", ACC, True),
    (2, 2): ("CRD · CR 유지", "sample-1 생존", OK, False),

    (3, 0): ("기존 CRD 유지", "설치 정상 진행", INFO, False),
    (3, 1): ("신규 CRD 생성", "기존 CR 이미 유실", BAD, False),
    (3, 2): ("소유권 충돌 실패", "release-name 불일치", BAD, False),
}

W = LEFT_PAD + COMP_W + GAP_CR + len(COLS) * COL_W + (len(COLS) - 1) * COL_GAP + RIGHT_PAD
ROWS_TOP = HEADER_Y + HEADER_H + 16
ROWS_BOTTOM = ROWS_TOP + (len(ROWS) - 1) * ROW_STRIDE + ROW_H
LEG_Y = ROWS_BOTTOM + 24
H = LEG_Y + 48

d = D(W, H, "HELM · CRD LIFECYCLE MATRIX",
      "CRD 배치 방식별 Helm 생명주기 결과 비교",
      "crds/, templates/, templates/ + keep 방식에서 install, upgrade, uninstall, 재설치 시 widgets.demo.example.io 와 CR sample-1 의 생존 결과 비교",
      lead="widgets.demo.example.io · CR sample-1 실측 기준 (Helm v4.1.4 + K8s v1.36.5)")

# ── 헤더 행 ──────────────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
d.t(LEFT_PAD + COMP_W / 2, HEADER_Y + 23, "생명주기 동작", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W / 2, HEADER_Y + 41, "실측 시나리오", 12, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
    d.box(cx, HEADER_Y, COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    d.t(cx + COL_W / 2, HEADER_Y + 23, name, 13, INK, MONO, "middle", 600)
    d.t(cx + COL_W / 2, HEADER_Y + 41, sub, 12, MUTED, KR, "middle")

# ── 데이터 행 ────────────────────────────────────────────────────────────
for i, (rname, rhint) in enumerate(ROWS):
    ry = ROWS_TOP + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 6)
    fam = MONO if rname.startswith("helm ") else KR
    d.t(LEFT_PAD + 14, ry + 24, rname, 13, INK, fam, "start", 600)
    d.t(LEFT_PAD + 14, ry + 43, rhint, 12, MUTED, MONO if "." in rhint or "-" in rhint else KR, "start")

    for j in range(len(COLS)):
        cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
        val, sub, col, focal = CELLS[(i, j)]
        sw = 1.6 if focal else 1.1
        op = "18" if focal else "12"
        d.tone(cx, ry, COL_W, ROW_H, col, 6, op, sw)
        d.t(cx + COL_W / 2, ry + 24, val, 13, col, KR, "middle", 600)
        d.t(cx + COL_W / 2, ry + 43, sub, 12, INK if focal else MUTED, KR, "middle")

# ── 범례 ────────────────────────────────────────────────────────────────
d.legend(LEG_Y, [
    ("유지·반영", OK),
    ("변경 미반영", WARN),
    ("CR 전소 위험", ACC),
    ("충돌·유실", BAD),
    ("중립 진행", INFO),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-01.crd-lifecycle.svg")
d.save(out_path)
print("ok gen-04-01.crd-lifecycle")
