#!/usr/bin/env python3
# 타입 스펙: type-deployment
"""03-02 워커 노드 위 Kata Containers CRI·microVM 배치 구조."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 580
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-02 · DEPLOYMENT",
    "Kata Containers 워커 노드 배치와 경로",
    "워커 노드 호스트의 kubelet, containerd(CRI), containerd-shim-kata-v2, virtiofsd가 KVM 하드웨어 경계 안의 microVM(게스트 커널, kata-agent, Pod 컨테이너 2개)과 vsock 제어 경로·virtio-fs 루트파일시스템 공유 경로로 연결되는 배치.",
    "Pod당 shim과 경량 VM 1대가 뜨고, virtio-fs 공유 뒤 OCI 컨테이너를 생성합니다(Dragonball은 내장 inline-virtio-fs).",
)


def infra_node(x, y, w, h, tag, title, sub, c, focal=False):
    """type-deployment 인프라 노드 박스 + 좌상단 타입 태그."""
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.4)
    else:
        d.tone(x, y, w, h, c, 6, "0E", 1.1)
    tag_w = len(tag) * 7 + 12
    d.o.append(
        f'<rect x="{x + 10}" y="{y + 8}" width="{tag_w}" height="16" rx="2" '
        f'fill="{c}24" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(x + 10 + tag_w / 2, y + 19, tag, 10, c, MONO, "middle", 600)
    kr = any("가" <= ch <= "힣" for ch in title)
    d.t(x + 10 + tag_w + 10, y + 23, title, 13 if kr else 12, INK, KR if kr else MONO, "start", 600)
    sub_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(x + 14, y + h - 13, sub, 13 if sub_kr else 11, ACC if focal else MUTED, KR if sub_kr else MONO, "start")


def artifact_chip(x, y, w, name, role, c):
    """type-deployment 아티팩트 칩 (이름 + 역할 태그)."""
    d.box(x, y, w, 32, PAPER2, c, 1.0, 4)
    d.t(x + 10, y + 20, name, 12, INK, MONO, "start", 600)
    d.t(x + w - 10, y + 20, role, 11, MUTED, MONO, "end")


# 1) Zones (z-order: zones drawn first)
d.zone(16, 104, 928, 412, "WORKER NODE", 12, MUTED)
d.zone(468, 136, 460, 368, "MICROVM (KVM)", 12, OK)

# 2) Orthogonal paths (z-order: drawn before nodes)
# 1: kubelet -> containerd (CRI gRPC)
d.arrow([(176, 184), (176, 228)], INFO, "info", 1.4)
d.t(188, 210, "1 CRI", 11, INFO, MONO, "start", 600)

# 2: containerd -> shim-kata-v2 (shim v2)
d.arrow([(176, 284), (176, 328)], INFO, "info", 1.4)
d.t(188, 310, "2 shim v2", 11, INFO, MONO, "start", 600)

# shim-kata-v2 -> virtiofsd (per-VM FS daemon spawn)
d.arrow([(176, 392), (176, 436)], WARN, "warn", 1.3, dash="4 3")
d.t(188, 418, "FS 데몬 기동", 13, WARN, KR, "start", 600)

# 3: shim-kata-v2 -> Guest Kernel (vsock) -> kata-agent (FOCAL ACC: vsock, ttRPC)
d.path("M 320,356 H 440 V 452 H 486", ACC, 1.6, m="acc")
d.box(328, 328, 116, 20, PAPER, PAPER, 0.5, r=4)
d.t(386, 342, "3 vsock, ttRPC", 11, ACC, MONO, "middle", 600)

# Guest Kernel -> kata-agent (vsock ttRPC delivery)
d.arrow([(588, 436), (588, 392)], ACC, "acc", 1.5)
d.t(598, 418, "vsock 전달", 13, ACC, KR, "start", 600)

# 4: virtiofsd -> Guest Kernel (virtio-fs rootfs/volume share BEFORE OCI spawn)
d.arrow([(320, 476), (486, 476)], WARN, "warn", 1.5, dash="4 3")
d.box(336, 448, 100, 20, PAPER, PAPER, 0.5, r=4)
d.t(386, 462, "4 virtio-fs", 11, WARN, MONO, "middle", 600)

# Guest Kernel -> kata-agent (kataShared mount)
d.arrow([(756, 436), (756, 392)], WARN, "warn", 1.4, dash="4 3")
d.t(768, 418, "kataShared", 11, WARN, MONO, "start", 600)

# 5: kata-agent -> POD containers (OCI spawn AFTER rootfs mount)
d.arrow([(696, 328), (696, 264)], OK, "ok", 1.5)
d.t(708, 300, "5 OCI 생성", 13, OK, KR, "start", 600)

# 3) Host-side infrastructure nodes (left column: x=32, w=288)
infra_node(32, 128, 288, 56, "NODE", "kubelet", "시작: RunPodSandbox", INFO)
infra_node(32, 228, 288, 56, "CRI", "containerd", "handler: kata", INFO)
infra_node(32, 328, 288, 64, "SHIM", "containerd-shim-kata-v2", "runtime-rs, VMM", ACC, focal=True)
infra_node(32, 436, 288, 56, "FS", "virtiofsd", "OCI rootfs 공유", WARN)

# 4) MicroVM-side infrastructure nodes (right zone: x=488, w=420)
d.tone(488, 164, 420, 100, INFO, 6, "10", 1.2)
d.o.append(f'<rect x="498" y="172" width="40" height="16" rx="2" fill="{INFO}24" stroke="{INFO}" stroke-width="0.9"/>')
d.t(518, 183, "POD", 10, INFO, MONO, "middle", 600)
d.t(548, 186, "Pod 컨테이너", 13, INK, KR, "start", 600)
d.o.append(f'<rect x="864" y="172" width="32" height="16" rx="2" fill="{PAPER}" stroke="{INFO}" stroke-width="0.9"/>')
d.t(880, 183, "x2", 10, INFO, MONO, "middle", 600)

artifact_chip(502, 202, 188, "app", "OCI", INFO)
artifact_chip(706, 202, 188, "sidecar", "OCI", INFO)
d.t(698, 252, "게스트 NS·cgroup", 13, MUTED, KR, "middle")

# Middle: kata-agent (AGENT tag instead of VM)
infra_node(488, 328, 420, 64, "AGENT", "kata-agent", "Rust · 컨테이너 제어", OK)

# Bottom: Guest Kernel
infra_node(488, 436, 420, 56, "KERN", "게스트 커널", "vsock, virtio-fs", OK)

# 5) Legend (y=532, H=580 -> 48px margin)
d.legend(
    532,
    [
        ("CRI · Pod", INFO),
        ("shim · vsock", ACC),
        ("microVM · 게스트", OK),
        ("virtio-fs 공유", WARN),
    ],
)

out = d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03-02.kata-cri-pod-sandbox.svg"))
print("wrote:", out)
