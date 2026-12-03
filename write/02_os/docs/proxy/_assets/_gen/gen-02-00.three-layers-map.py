#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 세 계층 위치·방향 비교 — 계층 1·2는 클러스터 안으로, 계층 3은 노드에서 바깥으로 나간다.
# API LB 는 클러스터 경계선에 걸치게 배치(자가구축은 밖, 플랫폼은 안). 관리자에서 kubelet 분리.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 384,
      "PROXY · OVERVIEW · THREE LAYERS",
      "세 계층은 요청이 지나는 위치와 방향이 다르다",
      "쿠버네티스 세 프록시 계층의 위치와 트래픽 방향. 계층 1·2 는 클러스터 안으로, 계층 3 은 클러스터 밖으로 나간다.",
      "계층 1·2 는 인바운드로 제어 평면과 서비스에 들어가고, 계층 3 은 노드에서 바깥으로 나갑니다.")


def node(x, y, w, h, name, sub=None, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    if sub:
        d.t(x + w / 2, y + 22, name, 13, INK, KR, "middle", 600)
        d.t(x + w / 2, y + 40, sub, 12, MUTED, MONO if any(c.isascii() and c.isalnum() for c in sub) else KR)
    else:
        d.t(x + w / 2, y + 31, name, 13, INK, KR, "middle", 600)


def zone_path(x, y, w, h, label):
    r = 8
    p = (f"M {x + r} {y} H {x + w - r} A {r} {r} 0 0 1 {x + w} {y + r} "
         f"V {y + h - r} A {r} {r} 0 0 1 {x + w - r} {y + h} "
         f"H {x + r} A {r} {r} 0 0 1 {x} {y + h - r} "
         f"V {y + r} A {r} {r} 0 0 1 {x + r} {y} Z")
    d.o.append(f'<path d="{p}" fill="{INFO}08" stroke="{INFO}" stroke-width="0.8" stroke-dasharray="5 4"/>')
    lw = len(label) * 8.5 + 16
    d.o.append(f'<rect x="{x + 12}" y="{y + 4}" width="{lw}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x + 12 + lw / 2, y + 15, label, 10, SOFT, KR, "middle")


def alabel(x, y, txt, c=MUTED):
    is_ko = any('가' <= ch <= '힣' for ch in txt)
    w = len(txt) * (10.5 if is_ko else 7.2) + 12
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, KR if is_ko else MONO, "middle", 600)


# 1. zones first (z-order: bg -> zone -> arrows -> nodes)
# Left zone: 24..196, Cluster zone: 320..716 (API LB at 240..400 straddles left boundary x=320), Right zone: 740..976
zone_path(24, 96, 172, 224, "클러스터 밖 · 사용자·관리자")
zone_path(320, 96, 396, 224, "클러스터 · 제어 평면 · 서비스")
zone_path(740, 96, 236, 224, "클러스터 밖 · 외부 이미지·패키지")

# 2. arrows (behind boxes)
# 계층 1: 관리자 -> API LB -> apiserver
d.arrow([(168, 142), (240, 142)], MUTED, "ar", 1.5)
d.arrow([(400, 142), (552, 142)], MUTED, "ar", 1.5)

# 계층 2: 사용자 -> 진입 프록시 -> 서비스
d.arrow([(168, 210), (340, 210)], MUTED, "ar", 1.5)
d.arrow([(480, 210), (552, 210)], MUTED, "ar", 1.5)

# 계층 3: 노드 -> 외부 이미지·패키지 (바깥으로 역방향)
d.arrow([(480, 278), (760, 278)], ACC, "acc", 1.7)

# 3. nodes
# Row 1 (계층 1)
# (1) 관리자 (kubelet 분리)
node(36, 116, 132, 52, "관리자", "kubectl · L4")
# (2) API LB 상자가 클러스터 경계선(x=320)에 걸치도록 배치 (240..400, 중심 320)
node(240, 116, 160, 52, "API LB", "L4 로드밸런서")
node(552, 116, 144, 52, "apiserver", "제어 평면 · :6443")

# Row 2 (계층 2)
node(36, 184, 132, 52, "사용자", "브라우저 · L7")
node(340, 184, 140, 52, "진입 프록시", "L7 리버스 프록시")
node(552, 184, 144, 52, "서비스", "파드 워크로드")

# Row 3 (계층 3)
d.tone(340, 252, 140, 52, ACC, op="14", sw=1.4)  # focal: outbound starting node
d.t(410, 274, "노드", 13, INK, KR, "middle", 600)
d.t(410, 292, "클러스터 노드", 12, MUTED, KR)
node(760, 252, 196, 52, "외부 이미지·패키지", "레지스트리 · 미러")

# 4. arrow labels
alabel(204, 130, "L4 안으로")
alabel(476, 130, ":6443")
alabel(254, 198, "L7 안으로")
alabel(516, 198, "서비스")
alabel(620, 266, "바깥으로 (아웃바운드)", ACC)

d.legend(336, [("계층 3 아웃바운드 — 노드에서 바깥으로 나가는 흐름", ACC), ("클러스터 경계", INFO)])
out_path = Path(__file__).resolve().parent.parent / "02-00.three-layers-map.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
