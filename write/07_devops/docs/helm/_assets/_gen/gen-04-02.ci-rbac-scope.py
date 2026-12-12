# 타입 스펙: type-architecture
# 4절 CI 실행 주체(hl-ci-deployer)의 최소 RBAC 허용 경계와 차단 영역
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 444

d = D(W, H, "HELM · CI SERVICEACCOUNT LEAST-PRIVILEGE RBAC",
      "CI 실행 주체의 최소 권한 RBAC 경계",
      "CI 파이프라인의 ServiceAccount hl-ci-deployer 가 hl-sec-lab 네임스페이스 RoleBinding 으로 앱 리소스와 릴리스 secrets CRUD 만 허용받고, 타 네임스페이스와 ClusterRole 전역 권한은 차단되는 구조",
      lead="네임스페이스 Role 로 앱 리소스 + 릴리스 secrets CRUD 만 허용 · 타 네임스페이스와 ClusterRole 전역 권한 차단")

# ── 좌측: CI 실행 주체 ──────────────────────────────────────────────
S_X, S_Y, S_W, S_H = 24, 176, 188, 128
d.tone(S_X, S_Y, S_W, S_H, INFO, 6, "14", 1.2)
d.t(S_X + S_W // 2, S_Y + 34, "CI 실행 주체", 14, INFO, KR, "middle", 600)
d.t(S_X + S_W // 2, S_Y + 64, "hl-ci-deployer", 12, INK, MONO, "middle", 600)
d.t(S_X + S_W // 2, S_Y + 92, "ServiceAccount", 12, MUTED, MONO, "middle")

# ── 중앙 존: 허용 네임스페이스 (hl-sec-lab) ─────────────────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 264, 100, 412, 272
d.box(Z1_X, Z1_Y, Z1_W, Z1_H, PAPER2, OK, 1.1, 8)
d.t(Z1_X + 16, Z1_Y + 26, "허용 경계 · namespace: hl-sec-lab", 13, OK, KR, "start", 600)

# RoleBinding + Role (좌측 서브박스)
RB_X, RB_Y, RB_W, RB_H = Z1_X + 16, Z1_Y + 84, 136, 104
d.box(RB_X, RB_Y, RB_W, RB_H, PAPER, RULE, 1.0, 6)
d.t(RB_X + RB_W // 2, RB_Y + 34, "hl-ci-role", 12, INK, MONO, "middle", 600)
d.t(RB_X + RB_W // 2, RB_Y + 60, "RoleBinding", 12, MUTED, MONO, "middle")
d.t(RB_X + RB_W // 2, RB_Y + 86, "단일 NS 한정", 13, OK, KR, "middle")

# 허용 대상 1: 앱 리소스
A1_X, A1_Y, A1_W, A1_H = Z1_X + 188, Z1_Y + 48, 208, 96
d.tone(A1_X, A1_Y, A1_W, A1_H, OK, 6, "14", 1.2)
d.t(A1_X + 16, A1_Y + 30, "앱 리소스 허용", 14, OK, KR, "start", 600)
d.t(A1_X + 16, A1_Y + 56, "ConfigMap · Deploy", 11, INK, MONO, "start")
d.t(A1_X + 16, A1_Y + 80, "차트 대상만 부여", 13, MUTED, KR, "start")

# 허용 대상 2: 릴리스 Secret (focal ACC)
A2_X, A2_Y, A2_W, A2_H = Z1_X + 188, Z1_Y + 160, 208, 96
d.tone(A2_X, A2_Y, A2_W, A2_H, ACC, 6, "14", 1.4)
d.t(A2_X + 16, A2_Y + 30, "릴리스 secrets CRUD", 13, ACC, MONO, "start", 600)
d.t(A2_X + 16, A2_Y + 56, "sh.helm.release.v1.*", 11, INK, MONO, "start")
d.t(A2_X + 16, A2_Y + 80, "누락 시 install 실패", 13, INK, KR, "start")

# ── 우측 존: 차단 영역 ──────────────────────────────────────────────
Z2_X, Z2_Y, Z2_W, Z2_H = 716, 100, 220, 272
d.box(Z2_X, Z2_Y, Z2_W, Z2_H, PAPER2, BAD, 1.1, 8)
d.t(Z2_X + 16, Z2_Y + 26, "차단 영역 (403)", 13, BAD, KR, "start", 600)

B1_X, B1_Y, B1_W, B1_H = Z2_X + 16, Z2_Y + 48, 188, 96
d.tone(B1_X, B1_Y, B1_W, B1_H, BAD, 6, "14", 1.2)
d.t(B1_X + 16, B1_Y + 30, "타 네임스페이스", 14, BAD, KR, "start", 600)
d.t(B1_X + 16, B1_Y + 56, "kube-system · prod", 11, INK, MONO, "start")
d.t(B1_X + 16, B1_Y + 80, "접근 차단", 13, MUTED, KR, "start")

B2_X, B2_Y, B2_W, B2_H = Z2_X + 16, Z2_Y + 160, 188, 96
d.tone(B2_X, B2_Y, B2_W, B2_H, BAD, 6, "14", 1.2)
d.t(B2_X + 16, B2_Y + 30, "ClusterRole", 13, BAD, MONO, "start", 600)
d.t(B2_X + 16, B2_Y + 56, "cluster-admin 금지", 12, INK, MONO, "start")
d.t(B2_X + 16, B2_Y + 80, "CRD·노드 권한 분리", 13, MUTED, KR, "start")

# ── 직각 화살표 ─────────────────────────────────────────────────────
# CI -> RoleBinding
d.arrow([(S_X + S_W + 4, RB_Y + RB_H // 2), (RB_X - 4, RB_Y + RB_H // 2)], INFO, "info", 1.4)

# RoleBinding -> 앱 리소스 / 릴리스 secrets
d.arrow([(RB_X + RB_W + 4, RB_Y + 32), (Z1_X + 168, RB_Y + 32), (Z1_X + 168, A1_Y + A1_H // 2), (A1_X - 4, A1_Y + A1_H // 2)], OK, "ok", 1.4)
d.arrow([(RB_X + RB_W + 4, RB_Y + 72), (Z1_X + 168, RB_Y + 72), (Z1_X + 168, A2_Y + A2_H // 2), (A2_X - 4, A2_Y + A2_H // 2)], ACC, "acc", 1.4)

# 허용 경계 -> 차단 영역 (점선 차단)
d.arrow([(Z1_X + Z1_W + 4, Z1_Y + Z1_H // 2), (Z2_X - 4, Z2_Y + Z2_H // 2)], BAD, "bad", 1.4, dash="5 4")

# ── 범례 ────────────────────────────────────────────────────────────
d.legend(396, [
    ("실행 주체", INFO),
    ("허용 리소스", OK),
    ("릴리스 secrets 필수", ACC),
    ("차단 영역", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-02.ci-rbac-scope.svg")
d.save(out_path)
print("ok gen-04-02.ci-rbac-scope")
