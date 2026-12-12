# 타입 스펙: type-data-flow
# 2절 base 공통 매니페스트에 환경별 overlay 를 덧씌워 kubectl apply -k 로 배포하는 흐름
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 444

d = D(W, H, "KUSTOMIZE · BASE & OVERLAY DATA FLOW",
      "base 매니페스트와 환경별 overlay 적용 흐름",
      "공통 base 원본 매니페스트를 dev 와 prod overlay 로 각각 변형해 kubectl apply -k 로 환경별 클러스터에 배포하는 흐름",
      lead="공통 base 원본은 유지하고 환경별 overlay 가 차이만 덧씌워 kubectl apply -k 로 배포")

# ── 단계 헤더 (3단계: BASE → OVERLAY → APPLY) ────────────────────
STEPS = [
    (150, "01", "BASE", INFO),
    (480, "02", "OVERLAY", ACC),
    (810, "03", "APPLY", OK),
]
for cx, num, lab, col in STEPS:
    d.o.append(f'<rect x="{cx - 96}" y="96" width="192" height="24" rx="4" fill="{col}18" stroke="{col}" stroke-width="0.9"/>')
    d.t(cx, 112, f"{num}  {lab}", 12, col, MONO, "middle", 600)

# ── 좌표 상수 (4의 배수) ─────────────────────────────────────────
C1_X, C1_W = 24, 252
C2_X, C2_W = 340, 280
C3_X, C3_W = 684, 252

Y1, BH = 140, 104
Y2 = 268
CY1 = Y1 + BH // 2  # 192
CY2 = Y2 + BH // 2  # 320

BY, BH_BASE = 188, 136  # y=188..324, cy=256

# ── 화살표 (z-order: 노드 뒤) ────────────────────────────────────
MID_X = 308
d.arrow([(C1_X + C1_W, 232), (MID_X, 232), (MID_X, CY1), (C2_X - 4, CY1)], WARN, "warn", 1.4)
d.arrow([(C1_X + C1_W, 280), (MID_X, 280), (MID_X, CY2), (C2_X - 4, CY2)], ACC, "acc", 1.5)
d.arrow([(C2_X + C2_W, CY1), (C3_X - 4, CY1)], OK, "ok", 1.4)
d.arrow([(C2_X + C2_W, CY2), (C3_X - 4, CY2)], OK, "ok", 1.4)

# ── 01 BASE: 공통 원본 매니페스트 ────────────────────────────────
d.tone(C1_X, BY, C1_W, BH_BASE, INFO, 6, "14", 1.2)
d.t(C1_X + C1_W // 2, BY + 28, "base/", 15, INFO, MONO, "middle", 600)
d.t(C1_X + C1_W // 2, BY + 50, "공통 원본 매니페스트", 13, INK, KR, "middle", 600)
d.line(C1_X + 16, BY + 64, C1_X + C1_W - 16, BY + 64, RULE, 0.8)
d.t(C1_X + C1_W // 2, BY + 84, "deployment.yaml", 12, MUTED, MONO, "middle")
d.t(C1_X + C1_W // 2, BY + 104, "service.yaml", 12, MUTED, MONO, "middle")
d.t(C1_X + C1_W // 2, BY + 124, "kustomization.yaml", 12, MUTED, MONO, "middle")

# ── 02 OVERLAY: dev / prod ───────────────────────────────────────
# dev overlay
d.tone(C2_X, Y1, C2_W, BH, WARN, 6, "14", 1.2)
d.t(C2_X + 16, Y1 + 30, "overlays/dev", 14, WARN, MONO, "start", 600)
d.t(C2_X + 16, Y1 + 58, "replicas: 1 · env: dev", 12, INK, MONO, "start")
d.t(C2_X + 16, Y1 + 84, "dev 도메인", 13, MUTED, KR, "start")

# prod overlay (Focal)
d.tone(C2_X, Y2, C2_W, BH, ACC, 6, "14", 1.4)
d.t(C2_X + 16, Y2 + 30, "overlays/prod", 14, ACC, MONO, "start", 600)
d.t(C2_X + 16, Y2 + 58, "replicas: 3 · newTag: 1.2.3", 12, INK, MONO, "start")
d.t(C2_X + 16, Y2 + 84, "리소스 강화 · prod 도메인", 13, MUTED, KR, "start")

# ── 03 APPLY: kubectl apply -k ───────────────────────────────────
# dev apply
d.tone(C3_X, Y1, C3_W, BH, OK, 6, "14", 1.2)
d.t(C3_X + C3_W // 2, Y1 + 32, "dev 클러스터 적용", 14, OK, KR, "middle", 600)
d.t(C3_X + C3_W // 2, Y1 + 60, "kubectl apply -k", 12, INK, MONO, "middle", 600)
d.t(C3_X + C3_W // 2, Y1 + 84, "overlays/dev", 12, MUTED, MONO, "middle")

# prod apply
d.tone(C3_X, Y2, C3_W, BH, OK, 6, "14", 1.2)
d.t(C3_X + C3_W // 2, Y2 + 32, "prod 클러스터 적용", 14, OK, KR, "middle", 600)
d.t(C3_X + C3_W // 2, Y2 + 60, "kubectl apply -k", 12, INK, MONO, "middle", 600)
d.t(C3_X + C3_W // 2, Y2 + 84, "overlays/prod", 12, MUTED, MONO, "middle")

# ── 범례 ─────────────────────────────────────────────────────────
d.legend(396, [
    ("공통 base 원본", INFO),
    ("dev overlay", WARN),
    ("prod overlay (핵심)", ACC),
    ("클러스터 적용", OK),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "Kustomize.base-overlay.svg")
d.save(out_path)
print("ok gen-Kustomize.base-overlay")
