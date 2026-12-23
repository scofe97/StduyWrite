#!/usr/bin/env python3
# 타입 스펙: type-architecture
# 환경 X·Y 자가구축 특이점 — 바스티온·deploy 의 HAProxy 가 API(:9443)·서비스(:443)·DB(:13000, 환경 X) 진입을 받아
# 클러스터 안 apiserver(:6443)와 마스터 NodePort(31443·32000)로 넘긴다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, MONO, KR

d = D(1000, 444,
      "KUBERNETES · API HA · SELF-BUILT",
      "환경 X·Y — 바스티온·deploy 의 HAProxy 가 API·서비스·DB 진입을 받는다",
      "자가구축 클러스터의 API 로드밸런서. 바스티온·deploy 의 HAProxy 가 관리자·노드 kubelet·웹·DB 진입을 받아 클러스터로 넘긴다.",
      lead=None)
d.t(12, 74, "바스티온·deploy 의 systemd HAProxy 가 API(:9443)·웹(:443)·DB(:13000, 환경 X)를 함께 맡습니다.", 13, MUTED, KR, "start")


def has_kr(txt):
    return any('가' <= ch <= '힣' for ch in str(txt))


def text_w(txt, size):
    return sum(size if '가' <= ch <= '힣' else size * 0.62 for ch in str(txt))


def node(x, y, w, h, name, sub, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    d.t(x + w / 2, y + 22, name, 13, INK, KR if has_kr(name) else MONO, "middle", 600)
    if sub:
        d.t(x + w / 2, y + 42, sub, 13 if has_kr(sub) else 12, MUTED, KR if has_kr(sub) else MONO)


def zone(x, y, w, h, label, c=INFO):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{c}0A" stroke="{c}" stroke-width="0.9" stroke-dasharray="5 4"/>')
    d.t(x + 16, y + 24, label, 13, c, KR, "start", 600)


def badge(cx, cy, txt, c=MUTED, size=13, pad=10):
    w = text_w(txt, size) + pad * 2
    d.o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" rx="9" '
               f'fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>')
    d.t(cx, cy + 5, txt, size, c, KR if has_kr(txt) else MONO, "middle", 600)


def alabel(x, y, txt, c=MUTED):
    sz = 13 if has_kr(txt) else 12
    w = text_w(txt, sz) + 12
    d.o.append(f'<rect x="{x - w / 2:.1f}" y="{y - 13}" width="{w:.1f}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if has_kr(txt) else MONO, "middle", 600)


def legend13(y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
        x += 44 + int(text_w(lab, 13))


# 1. 클러스터 경계 존 (라벨 내부 상단 배치 → 테두리 겹침 없음)
zone(660, 96, 316, 280, "클러스터 내부 (마스터 노드)", INFO)

# 2. 연결선 (Arrows behind boxes)
d.arrow([(204, 178), (312, 178)], MUTED, "ar", 1.5)
d.arrow([(204, 254), (312, 254)], MUTED, "ar", 1.5)
d.arrow([(204, 330), (312, 330)], MUTED, "ar", 1.5)

d.arrow([(520, 178), (676, 178)], ACC, "acc", 1.7)
d.arrow([(520, 254), (676, 254)], ACC, "acc", 1.7)
d.arrow([(520, 330), (676, 330)], ACC, "acc", 1.7)

# 3. 노드 (Nodes)
node(24, 152, 180, 52, "kubectl · kubelet", "관리자 · 노드 kubelet")
node(24, 228, 180, 52, "사용자 브라우저", "공통 (환경 X·Y)")
node(24, 304, 180, 52, "DB 클라이언트", "환경 X 전용")

# focal: 바스티온·deploy 의 HAProxy
d.tone(312, 96, 208, 280, ACC, op="14", sw=1.4)
d.t(416, 122, "바스티온·deploy 의 HAProxy", 13, INK, KR, "middle", 600)
d.t(416, 144, "systemd", 12, MUTED, MONO)
badge(416, 178, ":9443 공통", ACC, 13, 10)
badge(416, 254, ":443 공통", MUTED, 13, 10)
badge(416, 330, ":13000 환경 X", MUTED, 13, 10)

node(676, 152, 276, 52, "kube-apiserver", "마스터 3대 · :6443")
node(676, 228, 276, 52, "웹 서비스 진입", "마스터 NodePort :31443")
node(676, 304, 276, 52, "DB 서비스 (환경 X)", "마스터 NodePort :32000")

# 4. 화살표 라벨
alabel(258, 164, "L4 :9443")
alabel(258, 240, "L4 :443")
alabel(258, 316, "L4 :13000")

alabel(590, 164, "TCP :6443", ACC)
alabel(590, 240, "NodePort 31443", ACC)
alabel(590, 316, "NodePort 32000", ACC)

# 5. 범례
legend13(396, [
    ("바스티온·deploy 의 HAProxy — API·서비스·DB 진입", ACC),
    ("클러스터 경계 — 마스터 노드", INFO),
])

out_path = Path(__file__).resolve().parent.parent / "01-05.bastion-haproxy.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
