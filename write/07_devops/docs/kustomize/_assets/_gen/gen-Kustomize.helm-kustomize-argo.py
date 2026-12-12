# 타입 스펙: type-architecture
# 4절 Helm(외부 OSS) · Kustomize(우리 앱 오버레이) 역할 분리, ArgoCD 수렴 및 post-renderer 결합 경로
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 468

d = D(W, H, "KUSTOMIZE · HELM · ARGOCD ARCHITECTURE",
      "Helm 과 Kustomize 의 역할 분리 및 ArgoCD 연동",
      "외부 OSS 는 Helm 차트로, 우리 팀 앱은 Kustomize overlay 로 관리해 ArgoCD 로 수렴시켜 클러스터에 동기화하며 필요 시 Helm post-renderer 로 Kustomize 패치를 결합하는 구조",
      lead="외부 OSS 는 Helm · 우리 앱 환경 차이는 Kustomize · 동기화는 ArgoCD, 필요 시 post-renderer 로 결합")

# ── 영역 존 (z-order: 최하단) ────────────────────────────────────
# Zone 1: 매니페스트 소스 계층
d.o.append(f'<rect x="24" y="96" width="396" height="304" rx="8" fill="rgba(245,245,243,0.02)" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 3"/>')
d.t(40, 118, "SOURCE · 매니페스트 선언", 13, MUTED, KR, "start", 600)

# Zone 2: GitOps 동기화 및 클러스터
d.o.append(f'<rect x="468" y="96" width="468" height="304" rx="8" fill="rgba(245,245,243,0.02)" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 3"/>')
d.t(484, 118, "GITOPS · 동기화 및 클러스터", 13, MUTED, KR, "start", 600)

# ── 좌표 상수 (4의 배수) ─────────────────────────────────────────
SX, SW, SH = 44, 344, 92
Y_HELM = 136
Y_KUST = 296
CY_HELM = Y_HELM + SH // 2  # 182
CY_KUST = Y_KUST + SH // 2  # 342

AX, AY, AW, AH = 492, 196, 200, 128  # cy = 260
KX, KY, KW, KH = 740, 196, 176, 128  # cy = 260
CY_MAIN = AY + AH // 2  # 260

# ── 화살표 (z-order: 존 위, 노드 뒤) ─────────────────────────────
MID_X = 444
# Helm -> ArgoCD
d.arrow([(SX + SW, CY_HELM), (MID_X, CY_HELM), (MID_X, 236), (AX - 4, 236)], INFO, "info", 1.4)
# Kustomize -> ArgoCD
d.arrow([(SX + SW, CY_KUST), (MID_X, CY_KUST), (MID_X, 284), (AX - 4, 284)], WARN, "warn", 1.4)
# Helm -> Kustomize (선택적 post-renderer 결합)
PR_X = 96
d.arrow([(PR_X, Y_HELM + SH), (PR_X, Y_KUST - 4)], WARN, "warn", 1.2, dash="4 3")
d.t(PR_X + 16, 256, "--post-renderer (선택 결합)", 13, WARN, KR, "start", 600)
d.t(PR_X + 16, 276, "렌더 stdin → Kustomize 패치", 13, MUTED, KR, "start")
# ArgoCD -> K8s 클러스터
d.arrow([(AX + AW, CY_MAIN), (KX - 4, CY_MAIN)], OK, "ok", 1.5)

# ── 노드: Zone 1 (Helm · Kustomize) ──────────────────────────────
# Helm
d.tone(SX, Y_HELM, SW, SH, INFO, 6, "14", 1.2)
d.t(SX + 16, Y_HELM + 28, "Helm", 15, INFO, MONO, "start", 600)
d.t(SX + 16, Y_HELM + 54, "외부 OSS 패키지 설치 · 버전 관리", 13, INK, KR, "start", 600)
d.t(SX + 16, Y_HELM + 76, "차트 · values.yaml", 13, MUTED, KR, "start")

# Kustomize
d.tone(SX, Y_KUST, SW, SH, WARN, 6, "14", 1.2)
d.t(SX + 16, Y_KUST + 28, "Kustomize", 15, WARN, MONO, "start", 600)
d.t(SX + 16, Y_KUST + 54, "우리 팀 앱 환경별 오버레이", 13, INK, KR, "start", 600)
d.t(SX + 16, Y_KUST + 76, "base + overlays/dev · prod", 12, MUTED, MONO, "start")

# ── 노드: Zone 2 (ArgoCD · K8s 클러스터) ─────────────────────────
# ArgoCD (Focal)
d.tone(AX, AY, AW, AH, ACC, 6, "14", 1.4)
d.t(AX + AW // 2, AY + 30, "ArgoCD", 15, ACC, MONO, "middle", 600)
d.t(AX + AW // 2, AY + 54, "Git 상태 지속 동기화", 13, INK, KR, "middle", 600)
d.line(AX + 16, AY + 68, AX + AW - 16, AY + 68, RULE, 0.8)
d.t(AX + AW // 2, AY + 90, "Helm 소스 지원", 13, MUTED, KR, "middle")
d.t(AX + AW // 2, AY + 112, "Kustomize 소스 지원", 13, MUTED, KR, "middle")

# K8s 클러스터
d.tone(KX, KY, KW, KH, OK, 6, "14", 1.2)
d.t(KX + KW // 2, KY + 32, "K8s 클러스터", 15, OK, KR, "middle", 600)
d.t(KX + KW // 2, KY + 58, "선언 상태 반영", 13, INK, KR, "middle", 600)
d.t(KX + KW // 2, KY + 86, "공용 플랫폼 +", 13, MUTED, KR, "middle")
d.t(KX + KW // 2, KY + 108, "우리 팀 앱", 13, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────
d.legend(420, [
    ("Helm (OSS)", INFO),
    ("Kustomize · 패치", WARN),
    ("ArgoCD (핵심)", ACC),
    ("K8s 클러스터", OK),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "Kustomize.helm-kustomize-argo.svg")
d.save(out_path)
print("ok gen-Kustomize.helm-kustomize-argo")
