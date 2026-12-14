#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 환경 X·Y 자가구축 특이점 — 바스티온 HAProxy 가 API(:9443)·서비스(:443)·DB(:13000, 환경 X) 진입을 받아
# 클러스터 안 apiserver(:6443)와 마스터 NodePort(31443·32000)로 넘긴다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 420,
      "PROXY · LAYER 1 · SELF-BUILT",
      "환경 X·Y — 바스티온 HAProxy 가 API·서비스·DB 진입을 받는다",
      "자가구축 클러스터의 API 로드밸런서. 바스티온 HAProxy 가 API(:9443)·서비스(:443)·DB(:13000) 진입을 받아 클러스터로 넘긴다.",
      "바스티온 HAProxy 가 API(:9443)·서비스(:443)·DB(:13000, 환경 X)를 받아 클러스터로 넘긴다.")


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 20, name, 13, INK, KR, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 38, sub, 13, MUTED, MONO)


def zone(x, y, w, h, label, size=12, c=MUTED):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.9" stroke-dasharray="5 4"/>')
    kr = any('가' <= ch <= '힣' for ch in str(label))
    tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
    d.o.append(f'<rect x="{x + 12}" y="{y - size * 0.75}" width="{tw}" height="{size * 1.5}" fill="{PAPER}"/>')
    d.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


def alabel(x, y, txt, c=MUTED):
    w = len(txt) * 7.2 + 12
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, MONO, "middle", 600)


# zone first (z-order: bg -> zone -> arrows -> nodes)
zone(664, 100, 304, 256, "CLUSTER")

# arrows (behind boxes)
d.arrow([(172, 184), (312, 184)], MUTED, "ar", 1.5)          # kubectl -> HAProxy
d.arrow([(172, 248), (312, 248)], MUTED, "ar", 1.5)          # 사용자 -> HAProxy
d.arrow([(172, 312), (312, 312)], MUTED, "ar", 1.5)          # DB 접속 -> HAProxy
d.arrow([(488, 184), (688, 184)], ACC, "acc", 1.7)           # HAProxy -> apiserver (:6443)
d.arrow([(488, 248), (688, 248)], ACC, "acc", 1.7)           # HAProxy -> 서비스 (NodePort 31443)
d.arrow([(488, 312), (688, 312)], ACC, "acc", 1.7)           # HAProxy -> DB (NodePort 32000)

# nodes
node(32, 160, 140, 48, "kubectl", "관리자")
node(32, 224, 140, 48, "사용자", "브라우저")
node(32, 288, 140, 48, "DB 접속", "환경 X")

d.tone(312, 100, 176, 256, ACC, op="14", sw=1.4)             # focal: bastion HAProxy
d.t(400, 124, "바스티온 HAProxy", 13, INK, KR, "middle", 600)
d.t(400, 144, "systemd 서비스", 13, MUTED, MONO)
d.chip(400, 184, ":9443", MUTED)
d.chip(400, 248, ":443", MUTED)
d.chip(400, 312, ":13000 환경 X", MUTED)

node(688, 160, 256, 48, "apiserver", ":6443 ×3")
node(688, 224, 256, 48, "서비스", ":31443")
node(688, 288, 256, 48, "DB", ":32000")

# arrow labels on top
alabel(242, 172, "L4 :9443")
alabel(242, 236, "L4 :443")
alabel(242, 300, ":13000")
alabel(576, 172, "6443", ACC)
alabel(576, 236, "NodePort 31443", ACC)
alabel(576, 300, "NodePort 32000", ACC)

d.legend(376, [("바스티온 HAProxy — API·서비스·DB 진입", ACC), ("클러스터 경계", INFO)])
d.save(str(Path(__file__).resolve().parent.parent / "01-05.bastion-haproxy.svg"))
print("saved 01-05.bastion-haproxy.svg")
