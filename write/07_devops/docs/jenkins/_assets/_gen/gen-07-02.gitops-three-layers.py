# 타입 스펙: type-layers
# 07-02 §4 GitOps 3계층 순서 의존성과 파이프라인 계층 경계
"""07-02 GitOps 3계층 의존성 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-02.gitops-three-layers.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 468
d = D(
    W,
    H,
    "JENKINS · GITOPS LAYER DEPENDENCY",
    "GitOps 3계층 순서 의존성과 파이프라인 경계",
    "인프라, 바이너리·플러그인, JCasC 전역 설정의 3계층 순서 의존성과 JCasC 범위 밖인 파이프라인 계층",
    lead="아래 계층이 먼저 준비되어야 위 계층이 동작하며, L2 plugins.txt 와 L3 jenkins.yaml 은 같은 커밋으로 묶습니다",
)

# ── Left-margin dependency arrow (horizontal label, no rotate transform) ─────
d.arrow([(52, 384), (52, 120)], MUTED, "ar", 1.4)
d.t(52, 108, "ORDER", 8, SOFT, MONO, "middle", 600)

# ── Layer stack (4 bands, stride 76, height 64) ──────────────────────────────
LX, LW, LH = 104, 824, 64
Y0, STRIDE = 104, 76

layers = [
    ("L4", "CI/CD 파이프라인 로직", "Jenkinsfile · 저장소별 SCM (JCasC 범위 밖)", OK, False),
    ("L3", "전역 시스템 설정 (JCasC)", "jenkins.yaml · 설치된 플러그인 Descriptor 매핑", ACC, True),
    ("L2", "바이너리 · 플러그인", "Helm Chart · plugins.txt (L3 와 같은 Git 커밋)", INFO, False),
    ("L1", "인프라 · 영속 볼륨", "Terraform · VM · 네트워크 · PVC (빌드 이력)", MUTED, False),
]

for i, (tag, name, sub, col, is_focal) in enumerate(layers):
    y = Y0 + i * STRIDE
    if is_focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(LX, y, LW, LH, PAPER2, col if col != MUTED else RULE, 1.1, 6)

    # Index tag box on left
    d.box(LX + 16, y + 18, 44, 28, f"{col}1F" if col != MUTED else "rgba(139,152,169,0.14)", col, 0.9, 4)
    d.t(LX + 38, y + 36, tag, 11, col, MONO, "middle", 600)

    # Layer name (center-left)
    d.t(LX + 84, y + 38, name, 15, ACC if is_focal else INK, KR, "start", 600)

    # Right sublabel
    d.t(LX + LW - 20, y + 37, sub, 13, INK if is_focal else MUTED, KR, "end")

# ── Coupling brace / note between L2 and L3 (orthogonal indicator) ───────────
d.legend(
    420,
    [
        ("JCasC 전역 설정 (핵심)", ACC),
        ("선행 플러그인 계층 (동시 커밋)", INFO),
        ("JCasC 범위 밖 · SCM", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-02.gitops-three-layers.svg"
d.save(str(out_path))
print("saved", out_path)
