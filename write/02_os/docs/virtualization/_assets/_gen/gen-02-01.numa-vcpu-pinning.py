#!/usr/bin/env python3
# 타입 스펙: type-deployment
"""02-01. 멀티 소켓 NUMA 호스트에서 vcpupin 로컬 접근 vs 소켓 횡단 원격 접근 배치."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER2, INK, MUTED, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 488
d = D(
    W,
    H,
    "KVM HOST · NUMA DEPLOYMENT",
    "멀티 소켓 NUMA 노드 배치와 vCPU pinning",
    "듀얼 소켓 물리 호스트의 NUMA Node 0과 Node 1에서 vcpupin으로 로컬 RAM과 같은 소켓에 고정된 vCPU 0~3(짧은 로컬 접근)과 다른 소켓으로 옮겨 간 미고정 vCPU 4~7(QPI/UPI·Infinity Fabric 경유 원격 접근 지연 증가)을 대비한 배치도.",
    "vcpupin·numatune으로 같은 소켓에 고정하면 로컬 접근이지만, 소켓을 넘으면 인터커넥트 원격 지연이 증가",
)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def infra_node(x, y, w, h, tag, title, rep, chip_name, chip_ver, c, focal=False):
    """인프라 노드 + 타입 태그 + 복제본 뱃지 + 아티팩트 칩."""
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.4)
    else:
        d.tone(x, y, w, h, c, 6, "0E", 1.1)
    tw = len(tag) * 7 + 12
    d.o.append(
        f'<rect x="{x + 10}" y="{y + 10}" width="{tw}" height="18" rx="2" '
        f'fill="{c}24" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(x + 10 + tw / 2, y + 23, tag, 10, c, MONO, "middle", 600)
    d.t(x + 10 + tw + 10, y + 24, title, 13 if has_kr(title) else 12, INK, KR if has_kr(title) else MONO, "start", 600)
    if rep:
        d.o.append(
            f'<rect x="{x + w - 42}" y="{y + 10}" width="32" height="18" rx="2" '
            f'fill="{PAPER2}" stroke="{c}" stroke-width="0.9"/>'
        )
        d.t(x + w - 26, y + 23, rep, 10, c, MONO, "middle", 600)
    # 아티팩트 칩
    cy = y + 40
    d.box(x + 12, cy, w - 24, 30, PAPER2, c, 0.9, 4)
    d.t(x + 22, cy + 19, chip_name, 12 if has_kr(chip_name) else 11, INK, KR if has_kr(chip_name) else MONO, "start", 600)
    d.t(x + w - 22, cy + 19, chip_ver, 12 if has_kr(chip_ver) else 11, MUTED, KR if has_kr(chip_ver) else MONO, "end")


# 1. Zones (z-order: 외곽 물리 호스트 → 내부 NUMA Node 0 / Node 1)
d.zone(16, 100, 888, 324, "PHYSICAL HOST · DUAL SOCKET", 12, MUTED)
d.zone(32, 132, 360, 276, "NUMA NODE 0", 12, OK)
d.zone(528, 132, 360, 276, "NUMA NODE 1", 12, WARN)

# 2. 경로 먼저 그리기 (전부 직각)
# Path 1: Node 0 내부 로컬 접근 (OK solid)
d.arrow([(212, 240), (212, 308)], OK, "ok", 1.6)
d.t(224, 278, "1 로컬 접근 (저지연)", 12, OK, KR, "start", 600)

# Path 2: Node 1 미고정 vCPU → Node 0 로컬 RAM 원격 접근 (ACC dashed, focal #2)
d.arrow([(544, 198), (420, 198), (420, 350), (376, 350)], ACC, "acc", 1.6, dash="5 4")
d.t(476, 188, "2 원격 접근", 12, ACC, KR, "middle", 600)
d.t(432, 268, "QPI/UPI·IF", 11, WARN, MONO, "start", 600)
d.t(432, 288, "원격 지연↑", 12, ACC, KR, "start", 600)

# 3. Node 0 인프라 노드 (x=48, w=328)
infra_node(48, 156, 328, 84, "CPU", "vCPU 0~3", "x4", "vcpupin", "소켓 0 고정", OK)
infra_node(48, 308, 328, 84, "RAM", "로컬 RAM (Node 0)", None, "JVM 힙", "numatune", INFO)

# 4. Node 1 인프라 노드 (x=544, w=328)
infra_node(544, 156, 328, 84, "CPU", "vCPU 4~7", "x4", "미고정 vCPU", "스케줄러 이동", ACC, focal=True)
infra_node(544, 308, 328, 84, "RAM", "로컬 RAM (Node 1)", None, "타 소켓 RAM", "미할당", INFO)

# 5. 범례
d.legend(
    440,
    [
        ("로컬 접근 · 고정", OK),
        ("원격 접근 · 지연↑", ACC),
        ("메모리 백킹", INFO),
        ("소켓 · 인터커넥트", WARN),
    ],
)

d.save("02-01.numa-vcpu-pinning.svg")
