#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 아웃바운드 격리 — forward proxy vs 내부 미러
# 폐쇄망의 외부 통제 패턴: 왼쪽은 통제된 문으로 나가는 forward proxy,
# 오른쪽은 외부 문을 닫고 레지스트리를 안으로 복제해 들이는 내부 미러.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, MONO, KR

d = D(1000, 396,
      "PROXY · LAYER 3 · OUTBOUND ISOLATION",
      "아웃바운드 격리 — forward proxy vs 내부 미러",
      "폐쇄망에서 외부로 나가는 두 가지 아키텍처 패턴. 왼쪽은 통제된 문으로 나가는 forward proxy, 오른쪽은 외부 경로를 닫고 내부 레지스트리로 pull 하는 내부 미러.",
      "forward proxy 는 프록시 한 곳으로 통제해 나가고, 내부 미러는 외부 길을 닫고 내부 레지스트리로 pull 한다.")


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
    size = 12
    kr = is_kr(label)
    lw = round(text_width(label, size) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 4}" width="{lw}" height="20" rx="3" fill="{PAPER}"/>')
    d.t(x + 12 + lw / 2, y + 18, label, size, MUTED, KR if kr else MONO, "middle", 600)


def alabel(x, y, txt, c=MUTED):
    kr = is_kr(txt)
    size = 13 if kr else 11
    w = round(text_width(txt, size) + 8)
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 13}" width="{w}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, size, c, fam=KR if kr else MONO, anchor="middle", weight=600)


# 1. zones (z-order: bg -> zones -> arrows -> nodes)
zone(24, 96, 464, 236, "FORWARD PROXY")
zone(512, 96, 464, 236, "INTERNAL MIRROR")

# 2. arrows behind boxes
# [Left panel: forward proxy]
# 클러스터 노드 -> squid (HTTP_PROXY)
d.arrow([(148, 182), (228, 182)], WARN, "warn", 1.5)
# squid -> 외부 망 (통제·감사)
d.arrow([(324, 182), (400, 182)], WARN, "warn", 1.5)
# 클러스터 노드 -> 내부 대역 (NO_PROXY 직통, orthogonal)
d.arrow([(92, 208), (92, 286), (228, 286)], INFO, "info", 1.4)

# [Right panel: internal mirror]
# 클러스터 노드 -> Nexus·Harbor (요청/pull 방향)
d.arrow([(624, 182), (704, 182)], ACC, "acc", 1.7)
# 외부 망 -> Nexus·Harbor (사전 복제, dashed)
d.arrow([(900, 182), (828, 182)], MUTED, "ar", 1.4, dash="4 3")
# 클러스터 노드 -> 외부 방향 차단 경로 (orthogonal)
d.path("M 574 208 L 574 286 L 764 286", BAD, 1.4, dash="5 4")

# 3. nodes
# [Left panel nodes]
node(40, 156, 108, 52, "클러스터 노드", "런타임 설정")
node(228, 156, 96, 52, "squid", "프록시 서버")
node(400, 156, 72, 52, "외부 망", "원격지")
node(228, 260, 144, 52, "내부 대역", ".svc · CIDR")

# [Right panel nodes]
node(524, 156, 100, 52, "클러스터 노드", "직접·미러")
# Focal node: Nexus·Harbor 내부 레지스트리
d.tone(704, 152, 124, 60, ACC, op="14", sw=1.4)
d.t(766, 176, "Nexus·Harbor", 13, INK, KR, "middle", 600)
d.t(766, 196, "내부 레지스트리", 13, MUTED, KR)
node(900, 156, 64, 52, "외부 망", "원격지")

# Block marker on blocked path
d.chip(788, 286, "차단", BAD)

# 4. arrow labels on top
alabel(188, 162, "HTTP_PROXY", WARN)
alabel(362, 162, "통제·감사", WARN)
alabel(160, 266, "NO_PROXY", INFO)

alabel(664, 162, "내부 pull", ACC)
alabel(864, 162, "미리 복제", MUTED)
alabel(670, 266, "외부 차단", BAD)

# 5. legend
d.legend(352, [
    ("Nexus·Harbor (focal)", ACC),
    ("통제 통과", WARN),
    ("직통 대역", INFO),
    ("외부 차단", BAD),
])

d.save(str(Path(__file__).resolve().parent.parent / "02-03.forward-proxy-vs-mirror.svg"))
print("saved 02-03.forward-proxy-vs-mirror.svg")
