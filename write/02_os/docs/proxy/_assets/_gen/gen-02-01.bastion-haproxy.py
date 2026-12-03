#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 환경 X·Y 자가구축 특이점 — 바스티온 HAProxy 가 API·서비스·DB 진입을 받고
# 서비스는 L4 통과로 NodePort → Istio(L7) 2단 처리.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 384,
      "PROXY · LAYER 1 · SELF-BUILT",
      "환경 X·Y — 바스티온 HAProxy 가 API·서비스 진입을 받는다",
      "자가구축 클러스터의 API 로드밸런서. HAProxy 가 L4 로 받아 서비스는 클러스터 안 Istio(L7)로 2단 처리한다.",
      "kubectl·사용자가 바스티온으로 모이고, 서비스 트래픽만 NodePort 로 Istio 에 넘어간다.")


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 22, name, 13, INK, KR, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 40, sub, 13, MUTED, MONO)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.8" stroke-dasharray="5 4"/>')
    lw = len(label) * 6 + 14
    d.o.append(f'<rect x="{x + 16}" y="{y + 4}" width="{lw}" height="12" rx="2" fill="{PAPER}"/>')
    d.t(x + 16 + lw / 2, y + 13, label, 8, SOFT, MONO, "middle")


def alabel(x, y, txt, c=MUTED):
    w = len(txt) * 7.2 + 12
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, MONO, "middle", 600)


# zone first (z-order: bg -> zone -> arrows -> nodes)
zone(600, 96, 372, 216, "CLUSTER")

# arrows (behind boxes)
d.arrow([(172, 144), (320, 144)], MUTED, "ar", 1.5)          # kubectl -> HAProxy
d.arrow([(172, 260), (320, 260)], MUTED, "ar", 1.5)          # 사용자 -> HAProxy
d.arrow([(488, 146), (632, 146)], ACC, "acc", 1.7)           # HAProxy -> apiserver
d.arrow([(488, 242), (632, 242)], ACC, "acc", 1.7)           # HAProxy -> istio (NodePort)
d.arrow([(784, 242), (828, 242)], MUTED, "ar", 1.5)          # istio -> 서비스

# nodes
node(32, 120, 140, 48, "kubectl", "관리자")
node(32, 236, 140, 48, "사용자", "브라우저")
d.tone(320, 120, 168, 160, ACC, op="14", sw=1.4)             # focal: bastion HAProxy
d.t(404, 150, "바스티온 HAProxy", 13, INK, KR, "middle", 600)
d.t(404, 170, "systemd 서비스", 13, MUTED, MONO)
d.chip(404, 202, ":9443", MUTED)
d.chip(404, 230, ":443", MUTED)
d.chip(404, 258, ":13000 환경 X", MUTED)
node(632, 120, 152, 52, "apiserver", ":6443 ×3")
node(632, 216, 152, 52, "istio-gateway", "Envoy · L7")
node(828, 216, 120, 52, "서비스", None)

# arrow labels on top
alabel(246, 132, "L4 :9443")
alabel(246, 248, "L4 :443")
alabel(560, 134, "6443", ACC)
alabel(544, 230, "NodePort", ACC)
alabel(806, 230, "L7")

d.legend(320, [("바스티온 HAProxy — API·서비스 진입", ACC), ("클러스터 경계", INFO)])
d.save(str(Path(__file__).resolve().parent.parent / "02-01.bastion-haproxy.svg"))
print("saved 02-01.bastion-haproxy.svg")
