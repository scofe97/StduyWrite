# 타입 스펙: type-flowchart
# 3절 실무 CRD 배포 4대 패턴 선택 분기와 선행 적용 순서
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 900, 560

d = D(W, H, "HELM · CRD DEPLOYMENT PATTERNS",
      "실무 CRD 배포 4대 패턴 선택 흐름",
      "GitOps 사용 여부, 클러스터 CRD 권한 분리, 파이프라인 선행 단계 가능 여부에 따른 4대 CRD 배포 패턴 선택 분기",
      lead="공통 원칙: CRD 를 앱 리소스보다 먼저 적용하고, 릴리스 삭제가 CRD 를 건드리지 않게 분리")

CX = 196
BOX_X = 436
BOX_W = 432
BOX_H = 60

# ── 시작 노드 ────────────────────────────────────────────────────────────
Y0 = 104
d.o.append(f'<rect x="{CX - 96}" y="{Y0 - 16}" width="192" height="32" rx="16" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>')
d.t(CX, Y0 + 4, "CRD 포함 차트 배포", 13, INK, KR, "middle", 600)

# ── 분기 1: Argo CD GitOps 운영 여부 ─────────────────────────────────────
Y1 = 184
d.arrow([(CX, Y0 + 16), (CX, Y1 - 28)], MUTED, "ar", 1.2)
d.o.append(f'<path d="M {CX} {Y1 - 28} L {CX + 116} {Y1} L {CX} {Y1 + 28} L {CX - 116} {Y1} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y1 + 4, "Argo CD GitOps 운영?", 12, INK, KR, "middle")

d.arrow([(CX + 116, Y1), (BOX_X - 4, Y1)], INFO, "info", 1.4)
d.t(374, Y1 - 8, "예", 12, INFO, KR, "middle", 600)
d.tone(BOX_X, Y1 - BOX_H // 2, BOX_W, BOX_H, INFO, 6, "12", 1.2)
d.t(BOX_X + 16, Y1 - 6, "패턴 4: Argo CD Sync Wave + SSA", 13, INFO, KR, "start", 600)
d.t(BOX_X + 16, Y1 + 16, "Sync Wave -1 CRD → ServerSideApply=true → 앱", 12, MUTED, MONO, "start")

# ── 분기 2: 클러스터 CRD 권한 분리 필요 여부 ─────────────────────────────
Y2 = 276
d.arrow([(CX, Y1 + 28), (CX, Y2 - 28)], MUTED, "ar", 1.2)
d.t(CX + 16, (Y1 + 28 + Y2 - 28) // 2 + 4, "아니오", 12, MUTED, KR, "start")

d.o.append(f'<path d="M {CX} {Y2 - 28} L {CX + 116} {Y2} L {CX} {Y2 + 28} L {CX - 116} {Y2} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y2 + 4, "CRD · 앱 권한 분리?", 12, INK, KR, "middle")

d.arrow([(CX + 116, Y2), (BOX_X - 4, Y2)], OK, "ok", 1.4)
d.t(374, Y2 - 8, "예", 12, OK, KR, "middle", 600)
d.tone(BOX_X, Y2 - BOX_H // 2, BOX_W, BOX_H, OK, 6, "12", 1.2)
d.t(BOX_X + 16, Y2 - 6, "패턴 1: CRD 전용 차트 분리", 13, OK, KR, "start", 600)
d.t(BOX_X + 16, Y2 + 16, "플랫폼팀 CRD 차트 선행 → 앱팀 차트 독립 배포", 12, MUTED, KR, "start")

# ── 분기 3: 파이프라인 선행 단계 가능 여부 (Focal) ───────────────────────
Y3 = 368
d.arrow([(CX, Y2 + 28), (CX, Y3 - 28)], MUTED, "ar", 1.2)
d.t(CX + 16, (Y2 + 28 + Y3 - 28) // 2 + 4, "아니오", 12, MUTED, KR, "start")

d.o.append(f'<path d="M {CX} {Y3 - 28} L {CX + 116} {Y3} L {CX} {Y3 + 28} L {CX - 116} {Y3} Z" fill="{PAPER2}" stroke="{ACC}" stroke-width="1.4"/>')
d.t(CX, Y3 + 4, "CI 선행 단계 가능?", 12, ACC, KR, "middle", 600)

d.arrow([(CX + 116, Y3), (BOX_X - 4, Y3)], ACC, "acc", 1.4)
d.t(374, Y3 - 8, "예 (권장)", 12, ACC, KR, "middle", 600)
d.tone(BOX_X, Y3 - BOX_H // 2, BOX_W, BOX_H, ACC, 6, "16", 1.5)
d.t(BOX_X + 16, Y3 - 6, "패턴 2: SSA 선행 + --skip-crds", 13, ACC, KR, "start", 600)
d.t(BOX_X + 16, Y3 + 16, "kubectl apply --server-side → helm upgrade --skip-crds", 11, INK, MONO, "start")

# ── 종료 박스: 패턴 3 (단일 릴리스 강제) ─────────────────────────────────
Y4 = 464
d.arrow([(CX, Y3 + 28), (CX, Y4 - 28)], WARN, "warn", 1.4)
d.t(CX + 16, (Y3 + 28 + Y4 - 28) // 2 + 4, "아니오 (단일 릴리스)", 12, WARN, KR, "start")

d.tone(36, Y4 - 28, 320, 56, WARN, 6, "12", 1.2)
d.t(CX, Y4 - 6, "패턴 3: Helm Hook + Job 적용", 13, WARN, KR, "middle", 600)
d.t(CX, Y4 + 14, "pre-upgrade Job · 클러스터 RBAC 확대 주의", 12, MUTED, KR, "middle")

# ── 범례 ────────────────────────────────────────────────────────────────
LEG_Y = 512
d.legend(LEG_Y, [
    ("표준 권장 (SSA)", ACC),
    ("권한 분리 안정", OK),
    ("GitOps 연계", INFO),
    ("권한 확대 주의", WARN),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-01.crd-patterns.svg")
d.save(out_path)
print("ok gen-04-01.crd-patterns")
