# 타입 스펙: type-dp-security-matrix
# 2절 불변 필드(spec.selector 등) 충돌 시 3가지 우회 방식 비교
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

LEFT_PAD = 12
RIGHT_PAD = 48
COMP_W = 192
GAP_CR = 12
COL_W = 212
COL_GAP = 16
HEADER_Y = 92
HEADER_H = 52
ROW_H = 56
ROW_STRIDE = 64

COLS = [
    ("--force-replace", "Helm 3 --force · PUT 교체"),
    ("--cascade=orphan", "Pod 유지 → Deployment 재생성"),
    ("병행 리소스 전환", "Blue/Green 이름 분리"),
]

ROWS = [
    ("spec.selector 변경", "불변 필드 충돌"),
    ("서비스 다운타임", "기존 Pod 유지 여부"),
    ("Helm 4 SSA 호환", "기본 적용 경로"),
    ("적합한 대상", "운영 워크로드 기준"),
]

# (row, col): (value, sub, color, is_focal)
CELLS = {
    (0, 0): ("PUT 거부 (실패)", "spec.selector immutable", BAD, False),
    (0, 1): ("우회 성공", "새 Deployment 가 RS 인수", ACC, True),
    (0, 2): ("우회 성공", "신규 리소스 별도 생성", OK, False),

    (1, 0): ("다운타임 위험", "교체·삭제 시 Pod 중단", BAD, False),
    (1, 1): ("무중단 (Pod 유지)", "라벨 부분집합 조건 필수", OK, False),
    (1, 2): ("무중단 전환", "Service selector 로 절체", OK, False),

    (2, 0): ("SSA 병행 불가", "--server-side=false 필요", WARN, False),
    (2, 1): ("SSA 그대로 호환", "삭제 후 일반 upgrade", OK, False),
    (2, 2): ("SSA 그대로 호환", "독립 리소스/릴리스 배포", OK, False),

    (3, 0): ("비운영 · 교체 허용", "ConfigMap 등 비상태", INFO, False),
    (3, 1): ("Deployment 라벨 축소", "기존 Pod 재사용 가능 시", INFO, False),
    (3, 2): ("StatefulSet · ClusterIP", "인수 불가·데이터 보호 시", INFO, False),
}

W = LEFT_PAD + COMP_W + GAP_CR + len(COLS) * COL_W + (len(COLS) - 1) * COL_GAP + RIGHT_PAD
ROWS_TOP = HEADER_Y + HEADER_H + 16
ROWS_BOTTOM = ROWS_TOP + (len(ROWS) - 1) * ROW_STRIDE + ROW_H
LEG_Y = ROWS_BOTTOM + 24
H = LEG_Y + 48

d = D(W, H, "HELM · IMMUTABLE FIELD BYPASS",
      "불변 필드 충돌 시 3가지 우회 방식 비교",
      "spec.selector immutable 충돌에서 --force-replace, --cascade=orphan, 병행 리소스(Blue/Green) 전환의 성공 여부, 다운타임, Helm 4 SSA 호환성, 적합 대상 비교",
      lead="Deployment.spec.selector 실측 기준 (Helm v4.1.4 + K8s v1.36.5)")

# ── 헤더 행 ──────────────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
d.t(LEFT_PAD + COMP_W / 2, HEADER_Y + 23, "비교 기준", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W / 2, HEADER_Y + 41, "판단 축", 12, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
    d.box(cx, HEADER_Y, COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    fam = MONO if name.startswith("--") else KR
    d.t(cx + COL_W / 2, HEADER_Y + 23, name, 13, INK, fam, "middle", 600)
    d.t(cx + COL_W / 2, HEADER_Y + 41, sub, 12, MUTED, KR, "middle")

# ── 데이터 행 ────────────────────────────────────────────────────────────
for i, (rname, rhint) in enumerate(ROWS):
    ry = ROWS_TOP + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 6)
    d.t(LEFT_PAD + 14, ry + 24, rname, 13, INK, KR, "start", 600)
    d.t(LEFT_PAD + 14, ry + 43, rhint, 12, MUTED, KR, "start")

    for j in range(len(COLS)):
        cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
        val, sub, col, focal = CELLS[(i, j)]
        sw = 1.6 if focal else 1.1
        op = "18" if focal else "12"
        d.tone(cx, ry, COL_W, ROW_H, col, 6, op, sw)
        d.t(cx + COL_W / 2, ry + 24, val, 13, col, KR, "middle", 600)
        sub_fam = MONO if sub.startswith("--") or "spec." in sub else KR
        d.t(cx + COL_W / 2, ry + 43, sub, 12, INK if focal else MUTED, sub_fam, "middle")

# ── 범례 ────────────────────────────────────────────────────────────────
d.legend(LEG_Y, [
    ("무중단·호환", OK),
    ("핵심 우회 (실측)", ACC),
    ("제약 주의", WARN),
    ("실패·중단 위험", BAD),
    ("적용 범위", INFO),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-03.immutable-bypass.svg")
d.save(out_path)
print("ok gen-04-03.immutable-bypass")
