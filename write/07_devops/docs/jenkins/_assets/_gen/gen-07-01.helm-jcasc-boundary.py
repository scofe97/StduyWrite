# 타입 스펙: type-deployment
# 07-01 §2 Helm 차트와 JCasC 의 역할 경계 및 중첩 지점(defaultConfig · agent.*)
"""07-01 Helm 차트와 JCasC 경계 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.helm-jcasc-boundary.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 508
d = D(
    W,
    H,
    "JENKINS · HELM & JCASC BOUNDARY",
    "Helm 차트와 JCasC 의 역할 경계",
    "Helm 차트가 배포하는 Kubernetes 오브젝트와 JCasC YAML 설정의 경계, 그리고 agent.* 값이 기본 JCasC 로 번역되는 중첩 지점",
    lead="Helm 은 Kubernetes 오브젝트를 배포하고, agent.* 값은 기본 JCasC YAML 로 번역되어 configScripts 와 합쳐집니다",
)


def zone(x, y, w, h, label, stroke=RULE):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{stroke}" stroke-width="0.9" stroke-dasharray="4 4"/>'
    )
    d.t(x + 14, y + 18, label, 8, SOFT, MONO, "start", 600)


# ── 1. Zones (z-order: zones → arrows → boxes) ───────────────────────────────
zone(24, 100, 252, 336, "HELM VALUES · INPUT")
zone(332, 100, 604, 336, "KUBERNETES CLUSTER · JENKINS NAMESPACE")

# ── 2. Arrows (orthogonal only) ──────────────────────────────────────────────
# 오브젝트 값 → StatefulSet
d.arrow([(264, 176), (348, 176)], INFO, "info", 1.5)
d.t(306, 166, "배포", 13, INFO, KR, weight=600)

# defaultConfig · agent.* → ConfigMap
d.arrow([(264, 276), (348, 276)], ACC, "acc", 1.6)
d.t(306, 266, "번역", 13, ACC, KR, weight=600)

# configScripts → ConfigMap
d.arrow([(264, 376), (348, 376)], OK, "ok", 1.5)
d.t(306, 366, "추가", 13, OK, KR, weight=600)

# ConfigMap → Controller 기동 적용
d.arrow([(612, 328), (664, 328)], ACC, "acc", 1.6)

# ── 3. Zone 1 Boxes: Helm Values Input ───────────────────────────────────────
d.box(36, 136, 228, 80, PAPER2, INFO, 1.1, 6)
d.t(150, 164, "오브젝트 설정 값", 14, INK, KR, weight=600)
d.t(150, 190, "persistence · rbac · service", 11, MUTED, MONO)

# Focal: 중첩 지점 (agent.* → defaultConfig)
d.tone(36, 232, 228, 88, ACC, r=6, op="14", sw=1.4)
d.t(150, 260, "defaultConfig · agent.*", 13, ACC, MONO, weight=600)
d.t(150, 282, "containerCap · jenkinsTunnel", 11, INK, MONO)
d.t(150, 304, "차트와 JCasC 중첩 지점", 13, MUTED, KR)

d.box(36, 336, 228, 80, PAPER2, OK, 1.1, 6)
d.t(150, 364, "JCasC.configScripts", 13, OK, MONO, weight=600)
d.t(150, 390, "차트 밖 전역 YAML 선언", 13, MUTED, KR)

# ── 4. Zone 2 Boxes: Kubernetes Objects (top row) ────────────────────────────
d.box(348, 136, 180, 80, PAPER2, INFO, 1.1, 6)
d.t(360, 154, "STS", 8, INFO, MONO, "start", 600)
d.t(516, 154, "x1", 8, MUTED, MONO, "end", 600)
d.t(438, 178, "Controller Pod", 14, INK, KR, weight=600)
d.t(438, 200, "numExecutors: 0", 11, MUTED, MONO)

d.box(544, 136, 180, 80, PAPER2, INFO, 1.1, 6)
d.t(556, 154, "PVC", 8, INFO, MONO, "start", 600)
d.t(634, 178, "JENKINS_HOME", 13, INK, MONO, weight=600)
d.t(634, 200, "빌드 이력 · 영속 파일", 13, MUTED, KR)

d.box(740, 136, 180, 80, PAPER2, INFO, 1.1, 6)
d.t(752, 154, "SVC · RBAC", 8, INFO, MONO, "start", 600)
d.t(830, 178, "Agent 접속 · 권한", 13, INK, KR, weight=600)
d.t(830, 200, "TCP 50000 · pods Role", 11, MUTED, MONO)

# ── 5. Zone 2 Boxes: JCasC ConfigMap & Startup Apply (bottom row) ────────────
d.box(348, 240, 264, 176, PAPER2, ACC, 1.1, 6)
d.t(360, 260, "CONFIGMAP", 8, ACC, MONO, "start", 600)
d.t(480, 280, "JCasC YAML 묶음", 14, INK, KR, weight=600)

d.box(364, 296, 232, 48, PAPER, ACC, 0.9, 4)
d.t(480, 316, "jcasc-default-config.yaml", 11, ACC, MONO, weight=600)
d.t(480, 335, "agent.* 자동 렌더링", 13, MUTED, KR)

d.box(364, 356, 232, 48, PAPER, OK, 0.9, 4)
d.t(480, 376, "configScripts/*.yaml", 11, OK, MONO, weight=600)
d.t(480, 395, "사용자 추가 선언", 13, MUTED, KR)

d.box(664, 240, 256, 176, PAPER2, OK, 1.1, 6)
d.t(676, 260, "POD STARTUP", 8, OK, MONO, "start", 600)
d.t(792, 280, "Controller 기동 적용", 14, INK, KR, weight=600)

d.box(680, 296, 224, 48, PAPER, RULE, 0.9, 4)
d.t(792, 316, "config-reload-init", 12, INK, MONO, weight=600)
d.t(792, 335, "casc_configs/ 복사", 13, MUTED, KR)

d.box(680, 356, 224, 48, PAPER, RULE, 0.9, 4)
d.t(792, 376, "JCasC 플러그인", 13, OK, KR, weight=600)
d.t(792, 395, "Descriptor 주입 · 재적용", 13, MUTED, KR)

# ── 6. Legend ────────────────────────────────────────────────────────────────
d.legend(
    460,
    [
        ("Helm 오브젝트 계층", INFO),
        ("Helm → JCasC 중첩 지점", ACC),
        ("사용자 JCasC 선언 · 적용", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-01.helm-jcasc-boundary.svg"
d.save(str(out_path))
print("saved", out_path)
