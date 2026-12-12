# 타입 스펙: type-dp-security-matrix
# 2절 배포 도구 4종(kubectl apply · Helm · Kustomize · Operator) 4축 비교 행렬
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

LEFT_PAD = 12
RIGHT_PAD = 48
COMP_W = 196
GAP_CR = 12
COL_W = 164
COL_GAP = 12
HEADER_Y = 92
HEADER_H = 52
ROW_H = 56
ROW_STRIDE = 64

COLS = [
    ("kubectl apply", "단순 매니페스트 적용"),
    ("Helm", "패키지·릴리스 관리"),
    ("Kustomize", "패치·환경 오버레이"),
    ("Operator", "CRD·조정 루프"),
]

ROWS = [
    ("패키징 · 배포 공유", "버전·의존성 묶음"),
    ("버전 · 롤백 이력", "리비전 스냅샷"),
    ("환경별 오버레이", "dev · prod 분기"),
    ("지속적 조정 루프", "장애 복구·Day-2"),
]

# (row, col): (value, sub, color, is_focal)
CELLS = {
    (0, 0): ("미지원", "YAML 파일 직접 관리", BAD, False),
    (0, 1): ("기본 제공", "Chart · OCI · 의존성", ACC, True),
    (0, 2): ("부분 지원", "원격 base 참조 수준", WARN, False),
    (0, 3): ("설치 자체는 별도", "대개 Helm으로 배포", INFO, False),

    (1, 0): ("미지원", "배포 묶음 이력 없음", BAD, False),
    (1, 1): ("기본 제공", "sh.helm.release.v1.*", OK, False),
    (1, 2): ("미지원", "Git 커밋·Argo CD 의존", WARN, False),
    (1, 3): ("CR 상태 관리", "애플리케이션별 구현", INFO, False),

    (2, 0): ("파일 복제", "환경마다 YAML 복사", BAD, False),
    (2, 1): ("Values 주입", "-f values-prod.yaml", OK, False),
    (2, 2): ("핵심 강점", "base + overlay 패치", OK, False),
    (2, 3): ("CR 스펙 분기", "환경별 CR 필드 선언", INFO, False),

    (3, 0): ("없음", "실행 시점 1회 적용", BAD, False),
    (3, 1): ("없음", "CLI 실행 시점만 반영", WARN, False),
    (3, 2): ("없음", "렌더링 도구 전용", WARN, False),
    (3, 3): ("핵심 강점", "Reconcile 상시 감시", OK, False),
}

W = LEFT_PAD + COMP_W + GAP_CR + len(COLS) * COL_W + (len(COLS) - 1) * COL_GAP + RIGHT_PAD
ROWS_TOP = HEADER_Y + HEADER_H + 16
ROWS_BOTTOM = ROWS_TOP + (len(ROWS) - 1) * ROW_STRIDE + ROW_H
LEG_Y = ROWS_BOTTOM + 24
H = LEG_Y + 48

d = D(
    W, H,
    "KUBERNETES DEPLOYMENT TOOLS · 4-AXIS MATRIX",
    "배포 도구 4종 선택 기준 비교",
    "kubectl apply, Helm, Kustomize, Kubernetes Operator를 패키징, 버전과 롤백, 환경별 오버레이, 지속적 조정 루프 4축으로 비교한 행렬",
    lead="패키징은 Helm, YAML 오버레이는 Kustomize, 상시 Day-2 자동화는 Operator로 역할을 나눕니다"
)

# ── 헤더 행 ──────────────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 23, "비교 축", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 41, "선택 판단 기준", 12, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
    d.box(cx, HEADER_Y, COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    d.t(cx + COL_W // 2, HEADER_Y + 23, name, 13, INK, MONO, "middle", 600)
    d.t(cx + COL_W // 2, HEADER_Y + 41, sub, 12, MUTED, KR, "middle")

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
        d.t(cx + COL_W // 2, ry + 24, val, 13, col, KR, "middle", 600)
        sub_fam = MONO if any(k in sub for k in (".", "-", "*")) and not any('가' <= ch <= '힣' for ch in sub) else KR
        d.t(cx + COL_W // 2, ry + 43, sub, 12, INK if focal else MUTED, sub_fam, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────
d.legend(LEG_Y, [
    ("핵심 강점·기본 제공", OK),
    ("Helm 핵심 차별점", ACC),
    ("부분 지원·외부 의존", WARN),
    ("미지원", BAD),
    ("별도 설계·CR 의존", INFO),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-01.tool-choice-matrix.svg")
d.save(out_path)
print("ok gen-01-01.tool-choice-matrix")
