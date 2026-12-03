#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 세 환경의 레지스트리 위치 — 클러스터 안과 밖
# 환경 X·Y·Z 세 환경 모두 forward proxy 없이 내부 미러를 택했으나,
# 레지스트리 위치가 갈린다: 환경 X 는 클러스터 안 올인원, 환경 Y 는 deploy 노드,
# 환경 Z 는 클러스터 밖 별도 VM.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 464,
      "PROXY · LAYER 3 · REGISTRY PLACEMENT",
      "세 환경의 레지스트리 위치 — 클러스터 안과 밖",
      "세 환경 모두 forward proxy 없이 내부 미러를 택했다. 레지스트리 위치만 클러스터 안(환경 X)과 밖 노드(환경 Y)·별도 VM(환경 Z)으로 갈린다.",
      "환경 X 는 클러스터 안 올인원, 환경 Y 는 deploy 노드, 환경 Z 는 별도 VM 에 레지스트리를 둔다.")


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 22, name, 13, INK, KR, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 40, sub, 13 if any('가' <= ch <= '힣' for ch in sub) else 12,
            MUTED, fam=KR if any('가' <= ch <= '힣' for ch in sub) else MONO)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.8" stroke-dasharray="5 4"/>')
    lw = len(label) * 6.5 + 16
    d.o.append(f'<rect x="{x + 16}" y="{y + 4}" width="{lw}" height="14" rx="2" fill="{PAPER}"/>')
    d.t(x + 16 + lw / 2, y + 14, label, 8, SOFT, MONO, "middle")


# Column headers
d.t(174, 114, "환경 X · 올인원 구조", 14, INK, KR, "middle", 600)
d.t(500, 114, "환경 Y · deploy 노드", 14, INK, KR, "middle", 600)
d.t(826, 114, "환경 Z · 별도 VM", 14, INK, KR, "middle", 600)

# 1. zones (z-order: bg -> zones -> arrows -> nodes)
# All three cluster zones aligned identically in y and height
zone(36, 216, 276, 160, "CLUSTER · 환경 X")
zone(362, 216, 276, 160, "CLUSTER · 환경 Y")
zone(688, 216, 276, 160, "CLUSTER · 환경 Z")

# 2. arrows behind boxes
# All three arrows unified in direction: Registry -> Node (downwards)
# [Col 1: 환경 X]
# GitLab·Harbor·Nexus (클러스터 안 레지스트리) -> 클러스터 노드
d.arrow([(174, 296), (174, 320)], ACC, "acc", 1.5)

# [Col 2: 환경 Y]
# deploy 노드 Nexus (클러스터 밖 레지스트리) -> 클러스터 노드
d.arrow([(500, 196), (500, 284)], INFO, "info", 1.5)

# [Col 3: 환경 Z]
# 별도 VM (클러스터 밖 레지스트리) -> 클러스터 노드
d.arrow([(826, 196), (826, 284)], MUTED, "ar", 1.5)

# 3. nodes
# [Col 1: 환경 X nodes]
# Outside cluster: 배스티온 (서비스 도메인 전부 인입)
d.box(36, 140, 276, 56, PAPER2, RULE, 0.9)
d.t(174, 162, "배스티온", 13, INK, KR, "middle", 600)
d.t(174, 180, "서비스 도메인 전부 → 192.0.2.10", 12, MUTED, KR, "middle")

# Inside cluster: GitLab·Harbor·Nexus (focal) & 클러스터 노드
# y=252 ensures 18px clearance from zone label bottom (y=234)
d.tone(48, 252, 252, 44, ACC, op="14", sw=1.4)
d.t(174, 270, "GitLab · Harbor · Nexus", 13, INK, KR, "middle", 600)
d.t(174, 286, "클러스터 안 레지스트리", 12, MUTED, KR, "middle")
node(48, 320, 252, 44, "클러스터 노드", "내부 Nexus 에서 이미지 수신")

# [Col 2: 환경 Y nodes]
# Outside cluster: deploy 노드 Nexus
node(362, 140, 276, 56, "deploy 노드 Nexus", "192.0.2.20:18081", fill=PAPER2, stroke=RULE)
# Inside cluster: 클러스터 노드
node(374, 284, 252, 56, "클러스터 노드", "빌드·배포 의존성 수신")

# [Col 3: 환경 Z nodes]
# Outside cluster: 별도 VM 레지스트리
node(688, 140, 276, 56, "클러스터 밖 별도 VM", "별도 레지스트리", fill=PAPER2, stroke=RULE)
# Inside cluster: 클러스터 노드
node(700, 284, 252, 56, "클러스터 노드", "레지스트리 이미지 수신")

# 4. arrow labels beside arrows (noun labels)
d.t(192, 312, "이미지", 12, ACC, fam=KR, anchor="start", weight=600)
d.t(516, 248, "의존성·이미지", 12, INFO, fam=KR, anchor="start", weight=600)
d.t(842, 248, "이미지", 12, MUTED, fam=KR, anchor="start", weight=600)

# Bottom chips (common across all three)
d.chip(174, 394, "forward proxy 없음", MUTED)
d.chip(500, 394, "forward proxy 없음", MUTED)
d.chip(826, 394, "forward proxy 없음", MUTED)

# 5. legend
d.legend(422, [
    ("클러스터 안 레지스트리 (focal)", ACC),
    ("클러스터 경계", INFO),
    ("forward proxy 없음 (공통)", MUTED),
])

d.save(str(Path(__file__).resolve().parent.parent / "02-03.registry-placement.svg"))
print("saved 02-03.registry-placement.svg")
