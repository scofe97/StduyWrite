#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""OpenShift image.config.openshift.io/cluster 설정이 MCO 를 거쳐 RHCOS 노드 CRI-O 로 전파되는 구조."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 548
d = D(
    W, H,
    "OPENSHIFT · IMAGE CR TO CRI-O PROPAGATION",
    "OpenShift 레지스트리 설정의 MCO·CRI-O 전파",
    "openshift-config 의 CA ConfigMap 과 image.config.openshift.io/cluster 설정을 Machine Config Operator 가 감지해 각 RHCOS 노드의 registries.conf 와 certs.d 에 반영하고 CRI-O 가 이미지 pull 에 사용하는 구조이다.",
    "노드 설정을 손으로 고치지 않고 클러스터 CR 을 패치하면 MCO 가 불변 OS 노드로 순차 전파한다",
)

# Top Zone: Control Plane
d.box(20, 92, 920, 140, PAPER2, INFO, sw=0.9, r=8)
d.t(36, 114, "CONTROL PLANE · 선언과 렌더링", 13, INFO, KR, anchor="start", weight=600)

# Bottom Left Zone: RHCOS Node
d.box(20, 272, 672, 204, PAPER2, RULE, sw=0.9, r=8)
d.t(36, 294, "RHCOS NODE · 불변 OS", 13, MUTED, KR, anchor="start", weight=600)

# Arrows drawn before boxes for clean z-order (orthogonal only)
# 1 -> 2
d.arrow([(284, 170), (336, 170)], INFO, "info")
# 2 -> 3
d.arrow([(608, 170), (660, 170)], ACC, "acc")
# 3 (MCO) -> 4 (node files wrapper at x=288, safely right of zone label x=36..196)
d.arrow([(792, 212), (792, 252), (288, 252), (288, 304)], INFO, "info")
# 4 -> 5 (CRI-O)
d.arrow([(352, 384), (432, 384)], MUTED, "ar")
# 5 (CRI-O) -> 6 (Registry)
d.arrow([(668, 384), (724, 384)], OK, "ok")

# Top Zone Nodes
d.tone(36, 128, 248, 84, OK, r=6, op="12", sw=1.1)
d.t(160, 152, "1. CA ConfigMap", 13, OK, KR, weight=600)
d.t(160, 175, "openshift-config", 12, INK, MONO)
d.t(160, 198, "키: host 또는 host..port", 12, MUTED, KR)

d.tone(340, 128, 268, 84, ACC, r=6, op="14", sw=1.4)
d.t(474, 152, "2. image/cluster CR", 13, ACC, KR, weight=600)
d.t(474, 175, "registrySources · additionalTrustedCA", 11, INK, MONO)
d.t(474, 198, "oc patch --type=merge", 12, MUTED, MONO)

d.tone(664, 128, 256, 84, INFO, r=6, op="12", sw=1.1)
d.t(792, 152, "3. Machine Config Operator", 13, INFO, KR, weight=600)
d.t(792, 175, "MachineConfig 렌더", 13, INK, KR)
d.t(792, 198, "MCP 순차 드레인·반영", 12, MUTED, KR)

# 4. Node files wrapper
d.box(36, 308, 316, 152, PAPER, RULE, sw=1.0, r=6)
d.t(48, 328, "4. MCO 동기화 파일", 13, INK, KR, anchor="start", weight=600)

d.tone(48, 340, 292, 50, WARN, r=6, op="14", sw=1.1)
d.t(194, 360, "/etc/containers/registries.conf", 11, WARN, MONO, weight=600)
d.t(194, 380, "[[registry]] insecure = true · 미러", 12, MUTED, KR)

d.tone(48, 400, 292, 50, OK, r=6, op="12", sw=1.1)
d.t(194, 420, "/etc/docker/certs.d/<host>/", 11, OK, MONO, weight=600)
d.t(194, 440, "사설 CA 인증서 배치", 12, MUTED, KR)

# 5. CRI-O
d.tone(436, 340, 232, 88, INFO, r=6, op="12", sw=1.1)
d.t(552, 366, "5. CRI-O 런타임", 13, INFO, KR, weight=600)
d.t(552, 390, "registries.conf · CA 로드", 13, INK, KR)
d.t(552, 414, "Pod 이미지 pull 실행", 12, MUTED, KR)

# 6. Private Registry (outside node zone)
d.tone(728, 340, 212, 88, OK, r=6, op="12", sw=1.1)
d.t(834, 366, "6. 사설 레지스트리", 13, OK, KR, weight=600)
d.t(834, 390, "HTTPS (사설 CA 검증)", 13, INK, KR)
d.t(834, 414, "HTTP · 검증 우회(예외)", 12, MUTED, KR)

d.legend(500, [
    ("클러스터 CR(핵심)", ACC),
    ("MCO·CRI-O 처리", INFO),
    ("CA 신뢰 경로", OK),
    ("insecure 예외", WARN),
])

out = os.path.join(ASSETS, "03-01.mco-registries.svg")
d.save(out)
print("wrote", out)
