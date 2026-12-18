#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 세 환경의 레지스트리 위치 — 클러스터 안과 밖
# 환경 X·Y·Z 세 환경 모두 forward proxy 없이 내부 미러를 택했으나,
# 레지스트리 위치가 갈린다: 환경 X 는 클러스터 안 올인원, 환경 Y 는 deploy 노드,
# 환경 Z 는 클러스터 밖 별도 VM.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, WARN, INFO, MONO, KR

d = D(1000, 544,
      "PROXY · LAYER 3 · REGISTRY PLACEMENT",
      "세 환경의 레지스트리 위치 — 클러스터 안과 밖",
      "세 환경 모두 forward proxy 없이 내부 미러를 택했다. 클러스터 노드가 pull 요청을 보내는 레지스트리 위치만 클러스터 안(환경 X)·deploy 노드(환경 Y)·별도 VM(환경 Z)으로 갈린다.",
      "클러스터 노드가 pull 요청을 보내는 레지스트리가 환경 X 는 클러스터 안, 환경 Y 는 deploy 노드, 환경 Z 는 별도 VM 에 있다.")


def is_kr(txt):
    return any('가' <= ch <= '힣' for ch in txt)


def text_width(txt, size):
    return sum(size if '가' <= ch <= '힣' else size * 0.62 for ch in txt)


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 22, name, 13, INK, KR, "middle", 600)
    if sub:
        kr = is_kr(sub)
        d.t(x + w / 2, y + 40, sub, 13 if kr else 12, MUTED, fam=KR if kr else MONO)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.8" stroke-dasharray="5 4"/>')
    size = 13
    kr = is_kr(label)
    lw = round(text_width(label, size) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 4}" width="{lw}" height="22" rx="3" fill="{PAPER}"/>')
    d.t(x + 12 + lw / 2, y + 20, label, size, MUTED, KR if kr else MONO, "middle", 600)


# Column headers (centers: 172, 500, 828)
d.t(172, 112, "환경 X · 올인원 구조", 14, INK, KR, "middle", 600)
d.t(500, 112, "환경 Y · deploy 노드", 14, INK, KR, "middle", 600)
d.t(828, 112, "환경 Z · 별도 VM", 14, INK, KR, "middle", 600)

# 1. zones (z-order: bg -> zones -> arrows -> nodes)
# All three cluster zones aligned identically in y and height (128..336)
zone(32, 128, 280, 208, "CLUSTER · 환경 X")
zone(360, 128, 280, 208, "CLUSTER · 환경 Y")
zone(688, 128, 280, 208, "CLUSTER · 환경 Z")

# 2. arrows behind boxes
# All three pull arrows unified in direction: 클러스터 노드 -> 레지스트리 (요청/pull)
# [Col 1: 환경 X]
# 클러스터 노드 -> GitLab·Harbor·Nexus (클러스터 안 레지스트리 pull)
d.arrow([(172, 224), (172, 272)], ACC, "acc", 1.6)
# 배스티온 (외부 인입점) -> 클러스터 내부 서비스 (점선 인입 화살표)
d.arrow([(172, 388), (172, 324)], WARN, "warn", 1.4, dash="4 3")

# [Col 2: 환경 Y]
# 클러스터 노드 -> deploy 노드 Nexus (클러스터 밖 레지스트리 pull)
d.arrow([(500, 224), (500, 388)], INFO, "info", 1.6)

# [Col 3: 환경 Z]
# 클러스터 노드 -> 클러스터 밖 별도 VM (클러스터 밖 레지스트리 pull)
d.arrow([(828, 224), (828, 388)], INFO, "info", 1.6)

# 3. nodes
# [Col 1: 환경 X nodes]
# Inside cluster: 클러스터 노드 (top, y=172..224, 18px below zone label pill bottom y=154)
node(44, 172, 256, 52, "클러스터 노드", "내부 Nexus 로 pull")
# Inside cluster: GitLab·Harbor·Nexus (focal, y=272..324)
d.tone(44, 272, 256, 52, ACC, op="14", sw=1.4)
d.t(172, 294, "GitLab · Harbor · Nexus", 13, INK, KR, "middle", 600)
d.t(172, 312, "클러스터 안 레지스트리", 13, MUTED, KR, "middle")
# Outside cluster: 배스티온 (외부 인입점 — 점선 경계로 레지스트리와 구분)
d.o.append(f'<rect x="32" y="388" width="280" height="56" rx="6" '
           f'fill="{PAPER}" stroke="{WARN}" stroke-width="1.1" stroke-dasharray="5 3"/>')
d.t(172, 410, "배스티온 (외부 인입점)", 13, WARN, KR, "middle", 600)
d.t(172, 430, "서비스 도메인 → 192.0.2.10", 13, MUTED, KR, "middle")

# [Col 2: 환경 Y nodes]
node(372, 172, 256, 52, "클러스터 노드", "deploy Nexus 로 pull")
node(360, 388, 280, 56, "deploy 노드 Nexus", "192.0.2.20:18081", fill=PAPER2, stroke=INFO, sw=1.1)

# [Col 3: 환경 Z nodes]
node(700, 172, 256, 52, "클러스터 노드", "별도 VM 으로 pull")
node(688, 388, 280, 56, "클러스터 밖 별도 VM", "별도 레지스트리", fill=PAPER2, stroke=INFO, sw=1.1)

# 4. arrow labels beside arrows (16px+ clearance from vertical arrows and boxes)
d.t(188, 252, "이미지 pull", 13, ACC, fam=KR, anchor="start", weight=600)
d.t(188, 368, "외부 인입", 13, WARN, fam=KR, anchor="start", weight=600)
d.t(516, 368, "의존성·이미지 pull", 13, INFO, fam=KR, anchor="start", weight=600)
d.t(844, 368, "이미지 pull", 13, INFO, fam=KR, anchor="start", weight=600)

# Bottom chips (common across all three; y=472 gives 18px below y=444 boxes)
d.chip(172, 472, "forward proxy 없음", MUTED)
d.chip(500, 472, "forward proxy 없음", MUTED)
d.chip(828, 472, "forward proxy 없음", MUTED)

# 5. legend (y=500 gives 18px below chip bottom y=482; H=544 gives 20px margin)
d.legend(500, [
    ("내부 레지스트리 (focal)", ACC),
    ("클러스터·pull 경로", INFO),
    ("외부 인입 (배스티온)", WARN),
    ("프록시 없음", MUTED),
])

d.save(str(Path(__file__).resolve().parent.parent / "02-03.registry-placement.svg"))
print("saved 02-03.registry-placement.svg")
