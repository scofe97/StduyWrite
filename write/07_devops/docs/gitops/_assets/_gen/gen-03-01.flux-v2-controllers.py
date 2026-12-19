#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 03-01 §2 — Flux v2 GitOps Toolkit 컨트롤러 분업(source·kustomize·helm·notification)과 아티팩트·이벤트 흐름.
# 본문 근거: 03-01 §2 「Flux v2 컨트롤러 분업 구조」.
# 공식 근거: Flux v2.10.2 Core Concepts, GitOps Toolkit Components, Source/Kustomize/Helm/Notification Controller Specs.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 496


def ortho_elbow(x1, y1, x2, y2, mid_x, r=8):
    """두 번 꺾이는 직각 둥근 경로 (수평 → 수직 → 수평)."""
    dy = 1 if y2 > y1 else -1
    dx1 = 1 if mid_x > x1 else -1
    dx2 = 1 if x2 > mid_x else -1
    if abs(y2 - y1) < 2 * r:
        return f"M {x1} {y1} L {x2} {y2}"
    return (
        f"M {x1} {y1} "
        f"H {mid_x - dx1 * r} "
        f"Q {mid_x} {y1} {mid_x} {y1 + dy * r} "
        f"V {y2 - dy * r} "
        f"Q {mid_x} {y2} {mid_x + dx2 * r} {y2} "
        f"H {x2}"
    )


def ortho_l(x1, y1, x2, y2, horiz_first=True, r=8):
    """한 번 꺾이는 직각 둥근 L자 경로."""
    dx = 1 if x2 > x1 else -1
    dy = 1 if y2 > y1 else -1
    if horiz_first:
        return f"M {x1} {y1} H {x2 - dx * r} Q {x2} {y1} {x2} {y1 + dy * r} V {y2}"
    return f"M {x1} {y1} V {y2 - dy * r} Q {x1} {y2} {x1 + dx * r} {y2} H {x2}"


def zone(d, x, y, w, h, label):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PAPER2}" '
        f'stroke="{RULE}" stroke-width="0.9" stroke-dasharray="5 4"/>'
    )
    d.t(x + 12, y + 20, label, 12, MUTED, MONO, "start", 600)


d = D(
    W,
    H,
    "GITOPS · 03-01 · ARCHITECTURE",
    "Flux v2 GitOps Toolkit 컨트롤러 분업",
    "원격 GitRepository, OCIRepository, HelmRepository 소스를 source-controller 가 수집해 tarball 아티팩트로 저장한다. "
    "kustomize-controller 는 Kustomization CR 과 SOPS 복호화, dependsOn 순서로 Kubernetes API Server 에 Server-Side Apply 를 수행하고, "
    "helm-controller 는 HelmRelease CR 을 Helm SDK 로 릴리스·drift 감지·자동 롤백한다. "
    "notification-controller 는 외부 Webhook 을 받아 source-controller 조정을 촉발하고 컨트롤러 이벤트를 Alert 로 송신한다.",
    "원격 소스를 tarball 아티팩트로 분리한 뒤 전용 컨트롤러가 독립 조정합니다",
)

# ── 1. 구역 (Zones) — 최대 3개 flat zone, 노드 위 여백 ≥ 16px ────────────
# Zone 2 우측 변(x=712)과 Zone 3 좌측 변(x=776) 사이 64px 여백에 라벨 배치
zone(d, 16, 96, 172, 240, "EXTERNAL SOURCES")
zone(d, 220, 96, 492, 328, "FLUX-SYSTEM (GITOPS TOOLKIT)")
zone(d, 776, 96, 168, 328, "CLUSTER & ALERT")

# ── 2. 연결선 (Connectors) — z-order 상 박스보다 먼저 그린다 ────────────
# (a) 원격 소스 3종 → source-controller
d.path(ortho_elbow(172, 160, 236, 200, 204), c=INFO, sw=1.4, m="info")
d.path("M 172 224 H 236", c=INFO, sw=1.4, m="info")
d.path(ortho_elbow(172, 288, 236, 248, 204), c=OK, sw=1.4, m="ok")

# (b) source-controller → kustomize-controller / helm-controller (tarball 소비)
d.path(ortho_elbow(408, 204, 468, 172, 438), c=ACC, sw=1.5, m="acc")
d.path(ortho_elbow(408, 244, 468, 272, 438), c=ACC, sw=1.5, m="acc")

# (c) kustomize-controller / helm-controller → K8s API Server
d.path(ortho_elbow(696, 172, 788, 204, 744), c=INFO, sw=1.4, m="info")
d.t(744, 158, "SSA", 12, INFO, MONO, "middle", 600)

d.path(ortho_elbow(696, 272, 788, 244, 744), c=OK, sw=1.4, m="ok")
d.t(744, 294, "SDK", 12, OK, MONO, "middle", 600)

# (d) toolkit 컨트롤러 → notification-controller (Event 발행)
d.path("M 582 312 V 344", c=WARN, sw=1.3, m="warn")
d.t(594, 332, "Event", 12, WARN, MONO, "start", 600)

# (e) Webhook → notification-controller (수신, 점선) & Alert 송신 (실선)
# 라벨은 x=744 중앙(712~776 열린 64px 여백 안)에 배치해 zone 변과 겹치지 않음
d.path("M 788 364 H 696", c=WARN, sw=1.2, m="warn", dash="4 3")
d.t(744, 354, "Webhook", 11, WARN, MONO, "middle", 600)

d.path("M 696 392 H 788", c=WARN, sw=1.4, m="warn")
d.t(744, 412, "Alert", 12, WARN, MONO, "middle", 600)

# (f) notification-controller → source-controller (Receiver 즉시 조정 촉발, L자 점선)
d.path(ortho_l(468, 376, 322, 268, horiz_first=True), c=WARN, sw=1.2, m="warn", dash="4 3")
d.t(310, 332, "조정 트리거", 13, WARN, KR, "end", 600)

# ── 3. 컴포넌트 노드 (Components) ────────────────────────────────────────
# Zone 1: External Sources
d.box(28, 136, 144, 48, fill=PAPER, stroke=INFO, sw=1.0, r=6)
d.t(100, 156, "GitRepository", 13, INK, MONO, "middle", 600)
d.t(100, 175, "Git 매니페스트", 13, MUTED, KR, "middle")

d.box(28, 200, 144, 48, fill=PAPER, stroke=INFO, sw=1.0, r=6)
d.t(100, 220, "OCIRepository", 13, INK, MONO, "middle", 600)
d.t(100, 239, "OCI 아티팩트", 13, MUTED, KR, "middle")

d.box(28, 264, 144, 48, fill=PAPER, stroke=OK, sw=1.0, r=6)
d.t(100, 284, "HelmRepository", 13, INK, MONO, "middle", 600)
d.t(100, 303, "Helm 차트", 13, MUTED, KR, "middle")

# Zone 2: Flux Controllers
# Focal 1곳: source-controller
d.tone(236, 180, 172, 88, ACC, r=6, op="14", sw=1.5)
d.t(322, 206, "source-controller", 13, ACC, MONO, "middle", 600)
d.t(322, 229, "tarball 아티팩트", 13, INK, KR, "middle", 500)
d.t(322, 251, "revision·digest", 12, MUTED, MONO, "middle")

# kustomize-controller
d.tone(468, 132, 228, 80, INFO, r=6, op="12", sw=1.2)
d.t(582, 156, "kustomize-controller", 13, INFO, MONO, "middle", 600)
d.t(582, 178, "Kustomization·SOPS", 12, INK, MONO, "middle")
d.t(582, 199, "dependsOn·SSA 적용", 13, MUTED, KR, "middle")

# helm-controller
d.tone(468, 232, 228, 80, OK, r=6, op="12", sw=1.2)
d.t(582, 256, "helm-controller", 13, OK, MONO, "middle", 600)
d.t(582, 278, "HelmRelease·Helm SDK", 12, INK, MONO, "middle")
d.t(582, 299, "drift 감지·자동 롤백", 13, MUTED, KR, "middle")

# notification-controller
d.tone(468, 344, 228, 64, WARN, r=6, op="12", sw=1.2)
d.t(582, 368, "notification-controller", 13, WARN, MONO, "middle", 600)
d.t(582, 390, "Receiver·Alert·Provider", 12, MUTED, MONO, "middle")

# Zone 3: Cluster & External
d.box(788, 172, 144, 104, fill=PAPER, stroke=INFO, sw=1.1, r=6)
d.t(860, 200, "K8s API Server", 13, INK, MONO, "middle", 600)
d.t(860, 225, "SSA·Helm 릴리스", 13, MUTED, KR, "middle")
d.t(860, 249, "클러스터 상태 조정", 13, MUTED, KR, "middle")

d.box(788, 344, 144, 64, fill=PAPER, stroke=WARN, sw=1.0, r=6)
d.t(860, 368, "Webhook·Alert", 13, INK, MONO, "middle", 600)
d.t(860, 391, "Git 이벤트·Slack", 13, MUTED, KR, "middle")

# ── 4. 범례 ────────────────────────────────────────────────────────────
d.legend(
    448,
    [
        ("아티팩트 허브", ACC),
        ("매니페스트·SSA", INFO),
        ("Helm 릴리스", OK),
        ("이벤트·Webhook", WARN),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "03-01.flux-v2-controllers.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)
