#!/usr/bin/env python3
# 사실 출처: Chaos Mesh v2.8.10 공식 문서(overview, simulate-network/stress/io/dns/pod-chaos, configure-enabled-namespace) 및 pkg/chaosdaemon 소스
# 타입 스펙: type-architecture
"""Chaos Mesh 컨트롤 플레인이 mTLS gRPC 로 노드별 Chaos Daemon 을 호출해 대상 Pod 커널 네임스페이스에 장애를 주입하고 비대상 Pod 를 격리하는 구조."""
import importlib.util
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
if not os.path.exists(os.path.join(ASSETS, "dd.py")):
    _p = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    if _p.exists():
        _spec = importlib.util.spec_from_file_location("dd", _p)
        _mod = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        sys.modules["dd"] = _mod

from dd import D, PAPER2, INK, MUTED, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 532
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "CHAOS MESH · CONTROL PLANE TO KERNEL NS",
    "Chaos Mesh 아키텍처와 네임스페이스 장애 주입",
    "Dashboard 또는 kubectl 로 제출한 Chaos CRD 가 Kubernetes API Server 를 거쳐 Chaos Controller Manager 로 전달된다. Controller Manager 는 Admission Webhook 검증과 Finalizer 관리를 수행하며, mTLS gRPC(31767) 로 워커 노드의 Chaos Daemon(특권 DaemonSet) 을 호출한다. Chaos Daemon 은 대상 Pod 의 NetNS(tc/netem, iptables), cgroup(stress-ng, memStress), MountNS(toda FUSE), DNS(/etc/resolv.conf) 에 장애를 주입하며, NS 필터에서 제외된 비대상 Pod 는 영향을 받지 않는다.",
    lead="CRD 선언이 Controller Manager 를 거쳐 노드별 Chaos Daemon 의 gRPC 호출로 대상 Pod 커널에 주입됩니다",
)

# ── 1. Zones (drawn first) ──────────────────────────────────────────────────
d.zone(16, 108, 224, 352, "CONTROL PLANE", size=12, c=MUTED)
d.zone(316, 108, 628, 232, "NODE A · 대상", size=13, c=MUTED)
d.zone(316, 360, 628, 100, "NODE B · 격리", size=13, c=MUTED)

# ── 2. Orthogonal Connectors (drawn before boxes) ───────────────────────────
d.arrow([(128, 200), (128, 234)], INFO, "info")
d.arrow([(128, 296), (128, 330)], INFO, "info")
d.arrow([(224, 384), (276, 384), (276, 224), (330, 224)], ACC, "acc")
d.arrow([(508, 224), (562, 224)], BAD, "bad")

# ── 3. Left Zone: Control Plane Nodes ───────────────────────────────────────
d.tone(32, 136, 192, 64, INFO, r=6, op="12", sw=1.1)
d.t(128, 162, "Dashboard · kubectl", 12, INFO, MONO, weight=600)
d.t(128, 184, "CRD YAML", 12, INK, MONO)

d.box(32, 236, 192, 60, PAPER2, INFO, sw=1.1, r=6)
d.t(128, 260, "K8s API Server", 12, INK, MONO, weight=600)
d.t(128, 282, "Watch", 12, MUTED, MONO)

# Chaos Controller Manager (Focal 1)
d.tone(32, 332, 192, 108, ACC, r=8, op="12", sw=1.4)
d.t(128, 362, "Controller Manager", 12, ACC, MONO, weight=600)
d.t(128, 390, "Webhook · Finalizer", 11, INK, MONO)
d.t(128, 418, "pod-kill", 11, MUTED, MONO)

# Connector label for mTLS gRPC (well clear of y=224 horizontal arrow)
d.t(276, 192, "mTLS gRPC", 11, ACC, MONO, weight=600)
d.t(276, 208, ":31767", 11, MUTED, MONO)

# ── 4. Right-Top Zone: Worker Node A (Target) ───────────────────────────────
d.tone(332, 152, 176, 144, WARN, r=6, op="12", sw=1.2)
d.t(420, 188, "Chaos Daemon", 12, WARN, MONO, weight=600)
d.t(420, 224, "DaemonSet · 특권", 13, INK, KR)
d.t(420, 260, "CRI → PID", 12, MUTED, MONO)

d.t(536, 210, "NS 진입", 13, BAD, KR, weight=600)

# Target Pod Container Box
d.tone(564, 136, 364, 188, BAD, r=8, op="0D", sw=1.2)
d.t(746, 158, "대상 Pod", 13, BAD, KR, weight=600)

# 4 Injection Mechanism Cells inside Target Pod (2x2 grid, stride x=172, y=72)
d.box(580, 172, 160, 64, PAPER2, BAD, sw=1.0, r=6)
d.t(660, 196, "NetNS", 12, BAD, MONO, weight=600)
d.t(660, 220, "tc/netem · iptables", 11, INK, MONO)

d.box(752, 172, 160, 64, PAPER2, BAD, sw=1.0, r=6)
d.t(832, 196, "cgroup", 12, BAD, MONO, weight=600)
d.t(832, 220, "stress-ng · memStress", 11, INK, MONO)

d.box(580, 248, 160, 64, PAPER2, BAD, sw=1.0, r=6)
d.t(660, 272, "MountNS", 12, BAD, MONO, weight=600)
d.t(660, 296, "toda FUSE", 11, INK, MONO)

d.box(752, 248, 160, 64, PAPER2, BAD, sw=1.0, r=6)
d.t(832, 272, "DNS", 12, BAD, MONO, weight=600)
d.t(832, 296, "resolv.conf", 11, INK, MONO)

# ── 5. Right-Bottom Zone: Worker Node B (Isolated Non-Target) ───────────────
d.box(332, 388, 176, 56, PAPER2, INFO, sw=1.0, r=6)
d.t(420, 420, "Daemon 대기", 13, INFO, KR, weight=600)

d.tone(564, 388, 364, 56, OK, r=6, op="12", sw=1.1)
d.t(746, 412, "비대상 Pod", 13, OK, KR, weight=600)
d.t(746, 434, "NS 필터 제외", 13, MUTED, KR)

# ── 6. Legend ───────────────────────────────────────────────────────────────
d.legend(
    488,
    [
        ("제어 핵심", ACC),
        ("API·대기", INFO),
        ("특권 실행", WARN),
        ("장애 주입", BAD),
        ("격리 유지", OK),
    ],
)

out = os.path.join(ASSETS, "01-01.chaos-mesh-architecture.svg")
d.save(out)
print("wrote", out)
