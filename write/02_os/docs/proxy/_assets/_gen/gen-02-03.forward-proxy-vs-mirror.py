#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 아웃바운드 격리 — forward proxy vs 내부 미러
# 폐쇄망의 외부 통제 패턴: 왼쪽은 통제된 문으로 나가는 forward proxy,
# 오른쪽은 외부 문을 닫고 레지스트리를 안으로 복제해 들이는 내부 미러.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, MONO, KR

d = D(1000, 384,
      "PROXY · LAYER 3 · OUTBOUND ISOLATION",
      "아웃바운드 격리 — forward proxy vs 내부 미러",
      "폐쇄망에서 외부로 나가는 두 가지 아키텍처 패턴. 왼쪽은 통제된 문으로 나가는 forward proxy, 오른쪽은 문을 닫고 레지스트리를 안으로 들이는 내부 미러.",
      "forward proxy 는 프록시 한 곳으로 통제해 나가고, 내부 미러는 외부 길을 닫고 레지스트리를 복제해 둔다.")


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 22, name, 13, INK, KR, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 40, sub, 13, MUTED, fam=KR if any('가' <= ch <= '힣' for ch in sub) else MONO)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.8" stroke-dasharray="5 4"/>')
    lw = len(label) * 6.5 + 16
    d.o.append(f'<rect x="{x + 16}" y="{y + 4}" width="{lw}" height="14" rx="2" fill="{PAPER}"/>')
    d.t(x + 16 + lw / 2, y + 14, label, 8, SOFT, MONO, "middle")


def alabel(x, y, txt, c=MUTED):
    is_kr = any('가' <= ch <= '힣' for ch in txt)
    w = sum(13.0 if '가' <= ch <= '힣' else 6.5 for ch in txt) + 8
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 2, txt, 13 if is_kr else 11, c, fam=KR if is_kr else MONO, anchor="middle", weight=600)


# 1. zones (z-order: bg -> zones -> arrows -> nodes)
zone(24, 96, 464, 224, "FORWARD PROXY")
zone(512, 96, 464, 224, "INTERNAL MIRROR")

# 2. arrows behind boxes
# [Left panel: forward proxy]
# 노드 -> squid (HTTP_PROXY)
d.arrow([(144, 170), (224, 170)], WARN, "warn", 1.5)
# squid -> 외부 (통제·감사)
d.arrow([(320, 170), (400, 170)], WARN, "warn", 1.5)
# 노드 -> 내부 대역 (NO_PROXY 직통, orthogonal)
d.arrow([(92, 196), (92, 270), (224, 270)], INFO, "info", 1.4)

# [Right panel: internal mirror]
# 외부 -> Nexus·Harbor (미리 복제)
d.arrow([(596, 170), (676, 170)], MUTED, "ar", 1.4, dash="4 3")
# 클러스터 노드 -> Nexus·Harbor (내부 주소 참조)
d.arrow([(872, 170), (804, 170)], ACC, "acc", 1.7)
# 클러스터 노드 -> 외부 방향 차단 경로 (orthogonal)
d.path("M 920 196 L 920 270 L 698 270", BAD, 1.4, dash="5 4")

# 3. nodes
# [Left panel nodes]
node(40, 144, 104, 52, "클러스터 노드", "HTTP_PROXY")
node(224, 144, 96, 52, "squid", "프록시 서버")
node(400, 144, 72, 52, "외부", "원격지")
node(224, 244, 120, 52, "내부 대역", "직통 통신")

# [Right panel nodes]
node(524, 144, 72, 52, "외부", "원격지")
# Focal node: Nexus·Harbor 내부 레지스트리
d.tone(676, 140, 128, 60, ACC, op="14", sw=1.4)
d.t(740, 164, "Nexus · Harbor", 13, INK, KR, "middle", 600)
d.t(740, 184, "내부 레지스트리", 13, MUTED, KR)
node(872, 144, 96, 52, "클러스터 노드", "내부 주소")

# Block marker on blocked path
d.chip(680, 270, "차단", BAD)

# 4. arrow labels on top
alabel(184, 156, "HTTP_PROXY", WARN)
alabel(360, 156, "통제·감사", WARN)
alabel(158, 256, "NO_PROXY", INFO)

alabel(636, 156, "미리 복제", MUTED)
alabel(838, 156, "내부 주소", ACC)
alabel(804, 256, "외부 차단", BAD)

# 5. legend
d.legend(338, [
    ("Nexus·Harbor (focal)", ACC),
    ("통제 통과", WARN),
    ("직통 대역", INFO),
    ("외부 차단", BAD),
])

d.save(str(Path(__file__).resolve().parent.parent / "02-03.forward-proxy-vs-mirror.svg"))
print("saved 02-03.forward-proxy-vs-mirror.svg")
