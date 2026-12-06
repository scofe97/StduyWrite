# 타입 스펙: type-architecture
# 07-02 §2 공식 Jenkins Helm 차트에서 파드 재기동 시 JCasC 재적용과 덮어쓰기 경계
"""07-02 파드 재기동 시 JCasC 재적용 구조 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-02.jcasc-startup-reapply.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 528
d = D(
    W,
    H,
    "JENKINS · JCASC STARTUP REAPPLY",
    "파드 재기동 시 JCasC 참조와 덮어쓰기 구조",
    "Kubernetes Secret 과 ConfigMap 이 Pod 안 경로로 마운트되고, 기동 때 JCasC 가 치환해 선언 항목만 PVC 에 다시 쓰는 구조",
    lead="Secret 과 ConfigMap 두 갈래가 기동 시 합쳐지며, YAML 에 선언된 항목만 덮이고 미선언 항목은 PVC 에 남습니다",
)

# ── Zones (z-order: zones → arrows → boxes) ──────────────────────────────────
d.box(16, 96, 240, 244, "rgba(245,245,243,0.02)", RULE, 0.9, 8)
d.t(28, 114, "K8S RESOURCES", 8, SOFT, MONO, "start", 600)

d.box(288, 96, 392, 244, "rgba(245,245,243,0.02)", RULE, 0.9, 8)
d.t(300, 114, "CONTROLLER POD", 8, SOFT, MONO, "start", 600)

d.box(736, 96, 208, 360, "rgba(63,185,140,0.03)", OK, 0.9, 8)
d.t(748, 114, "PVC · /var/jenkins_home", 8, OK, MONO, "start", 600)

# ── Arrows (orthogonal only, drawn before boxes) ─────────────────────────────
d.arrow([(244, 176), (296, 176)], INFO, "info", 1.4)
d.t(270, 166, "items", 11, INFO, MONO)

d.arrow([(244, 280), (296, 280)], INFO, "info", 1.4)
d.t(270, 270, "sync", 11, INFO, MONO)

d.arrow([(480, 176), (498, 176), (498, 188), (512, 188)], INFO, "info", 1.4)
d.arrow([(480, 280), (498, 280), (498, 232), (512, 232)], INFO, "info", 1.4)

# Focal: 기동 적용 → PVC 선언 항목
d.arrow([(668, 184), (744, 184)], ACC, "acc", 1.8)
d.t(706, 172, "덮어쓰기", 13, ACC, KR, weight=600)

# UI 변경 → PVC (dashed WARN)
d.arrow([(668, 404), (708, 404), (708, 224), (744, 224)], WARN, "warn", 1.4, dash="4 3")

# StatefulSet 재기동 → Controller Pod (dashed MUTED)
d.arrow([(244, 404), (368, 404), (368, 344)], MUTED, "ar", 1.3, dash="4 3")
d.t(306, 392, "재기동", 13, MUTED, KR)

# ── Boxes: Zone 1 (K8S Resources) ────────────────────────────────────────────
d.box(28, 132, 216, 88, PAPER2, INFO, 1.2)
d.t(136, 156, "Kubernetes Secret", 13, INK, MONO, weight=600)
d.t(136, 178, "jenkins-admin-user", 11, MUTED, MONO)
d.t(136, 198, "jenkins-admin-password", 11, INFO, MONO)

d.box(28, 236, 216, 88, PAPER2, INFO, 1.2)
d.t(136, 260, "ConfigMap (JCasC)", 13, INK, MONO, weight=600)
d.t(136, 282, "jcasc-default-config.yaml", 11, MUTED, MONO)
d.t(136, 302, "${chart-admin-password}", 11, INFO, MONO)

d.box(28, 364, 216, 80, PAPER2, RULE, 1.1)
d.t(136, 388, "StatefulSet 파드 교체", 13, INK, KR, weight=600)
d.t(136, 410, "set env · rollout restart", 11, MUTED, MONO)
d.t(136, 430, "spec.template 변경", 13, MUTED, KR)

# ── Boxes: Zone 2 (Controller Pod) ───────────────────────────────────────────
d.box(300, 132, 180, 88, PAPER2, INFO, 1.2)
d.t(390, 156, "Projected Secret (ro)", 12, INK, MONO, weight=600)
d.t(390, 178, "/run/secrets/additional", 11, MUTED, MONO)
d.t(390, 198, "chart-admin-password", 11, INFO, MONO)

d.box(300, 236, 180, 88, PAPER2, INFO, 1.2)
d.t(390, 260, "config-reload-init", 12, INK, MONO, weight=600)
d.t(390, 282, "casc_configs/ 복사", 13, MUTED, KR)
d.t(390, 302, "*.yaml 동기화", 13, INFO, KR)

# Focal: jenkins 기동 · JCasC 적용
d.tone(516, 152, 152, 116, ACC, r=6, op="14", sw=1.4)
d.t(592, 180, "jenkins 기동", 14, INK, KR, weight=600)
d.t(592, 204, "JCasC 치환", 13, ACC, KR, weight=600)
d.t(592, 228, "SECRETS", 11, MUTED, MONO)
d.t(592, 248, "CASC_JENKINS_CONFIG", 10.5, MUTED, MONO)

d.box(460, 364, 208, 80, PAPER2, WARN, 1.2)
d.t(564, 388, "Jenkins UI 변경", 13, INK, KR, weight=600)
d.t(564, 410, "PVC 파일만 갱신", 13, WARN, KR)
d.t(564, 430, "Secret · YAML 미변경", 13, MUTED, KR)

# ── Boxes: Zone 3 (PVC /var/jenkins_home) ────────────────────────────────────
d.box(748, 136, 184, 116, PAPER2, WARN, 1.2)
d.t(840, 162, "선언 항목 (덮임)", 13, INK, KR, weight=600)
d.t(840, 186, "admin_*/config.xml", 11, MUTED, MONO)
d.t(840, 210, "선언 PodTemplate", 13, ACC, KR, weight=600)
d.t(840, 234, "YAML · Secret 값 복귀", 13, WARN, KR)

d.box(748, 344, 184, 96, PAPER2, OK, 1.2)
d.t(840, 370, "미선언 항목 (보존)", 13, INK, KR, weight=600)
d.t(840, 396, "기타 users/*/config.xml", 13, MUTED, KR)
d.t(840, 420, "PVC 값 그대로 유지", 13, OK, KR, weight=600)

# ── Legend ───────────────────────────────────────────────────────────────────
d.legend(
    480,
    [
        ("선언 · 마운트 경로", INFO),
        ("기동 시 JCasC 재적용", ACC),
        ("UI 변경 · 덮어쓰기 대상", WARN),
        ("PVC 영속 보존", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-02.jcasc-startup-reapply.svg"
d.save(str(out_path))
print("saved", out_path)
