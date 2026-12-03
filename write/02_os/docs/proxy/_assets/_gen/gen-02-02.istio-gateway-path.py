#!/usr/bin/env python3
# 타입 스펙: type-data-flow
# 환경 X·Y Istio 전체 경로 — 바스티온 HAProxy(L4) → NodePort 31443 → istio-gateway(L7) → VirtualService → 서비스.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, MONO, KR

d = D(1000, 464,
      "PROXY · LAYER 2 · DATA-FLOW",
      "환경 X·Y — L4 HAProxy 에서 L7 Istio Gateway 로 이어지는 전체 경로",
      "바스티온 HAProxy 가 *:443 으로 받은 트래픽을 마스터 NodePort 31443 으로 넘기고, istio-gateway 가 VirtualService 로 라우팅한다.",
      "Helm 이 istiod 와 gateway 를 관리하며, Ingress 리소스 없이 VirtualService 가 라우팅을 담당한다.")


def node(x, y, w, h, name, sub=None, fill=PAPER2, stroke=RULE, sw=0.9):
    d.box(x, y, w, h, fill, stroke, sw)
    if sub:
        d.t(x + w / 2, y + 26, name, 13, INK, KR, "middle", 600)
        d.t(x + w / 2, y + 46, sub, 11.5, MUTED, KR if any('가' <= c <= '힣' for c in sub) else MONO)
    else:
        d.t(x + w / 2, y + 36, name, 13, INK, KR, "middle", 600)


def alabel(x, y, txt, c=MUTED):
    is_ko = any('가' <= ch <= '힣' for ch in txt)
    w = len(txt) * (11.0 if is_ko else 7.2) + 8
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, KR if is_ko else MONO, "middle", 600)


# Step chips header
steps = [
    ("01", "L4 진입", False),
    ("02", "노드 포트", False),
    ("03", "L7 진입", True),
    ("04", "규칙 분기", False),
    ("05", "백엔드", False),
]

step_centers = [202, 378, 550, 722, 894]

for (num, slab, is_focal), cx in zip(steps, step_centers):
    c = ACC if is_focal else MUTED
    bg = f"{ACC}22" if is_focal else f"{MUTED}18"
    d.o.append(f'<rect x="{cx - 18}" y="96" width="36" height="18" rx="9" fill="{bg}" stroke="{c}" stroke-width="0.9"/>')
    d.t(cx, 109, num, 11, c, MONO, "middle", 600)
    d.t(cx, 128, slab, 12, c if is_focal else INK, KR, "middle", 600)

# Lanes background & divider
d.line(116, 96, 116, 396, RULE, 0.8)
d.line(24, 236, 968, 236, RULE, 0.8)
d.line(24, 396, 968, 396, RULE, 0.8)

# Lane labels
d.t(60, 172, "CONTROL", 11, SOFT, MONO, "middle", 600)
d.t(60, 192, "관리 평면", 12, MUTED, KR, "middle", 600)

d.t(60, 308, "DATA PLANE", 11, SOFT, MONO, "middle", 600)
d.t(60, 328, "데이터 평면", 12, MUTED, KR, "middle", 600)

NW0 = 164 # Node 0 width for two environments
HW0 = 82
NW = 108  # standard node width
HW = 54
FW = 120  # focal node width
FHW = 60

# Arrows (behind boxes)
# Control plane arrows
d.arrow([(378 + HW, 180), (550 - HW, 180)], MUTED, "ar", 1.4, dash="4 3")
d.arrow([(378, 212), (378, 244), (524, 244), (524, 268)], MUTED, "ar", 1.4, dash="4 3")
# istiod -> istio-gateway config
d.arrow([(564, 212), (564, 268)], ACC, "acc", 1.6)

# Data plane flow
d.arrow([(202 + HW0, 314), (378 - HW, 314)], MUTED, "ar", 1.5)
d.arrow([(378 + HW, 314), (550 - FHW, 314)], ACC, "acc", 1.6)
d.arrow([(550 + FHW, 314), (722 - HW, 314)], ACC, "acc", 1.6)
d.arrow([(722 + HW, 314), (894 - HW, 314)], MUTED, "ar", 1.5)

# Control plane nodes
node(378 - HW, 148, NW, 64, "Helm 차트", "Istio 1.27.4")
node(550 - HW, 148, NW, 64, "istiod 파드", "control plane")

# Data plane nodes
node(202 - HW0, 276, NW0, 76, "HAProxy *:443", "X 바스티온 · Y deploy")
node(378 - HW, 276, NW, 76, "마스터 NodePort", "포트 31443")

# Focal: istio-gateway
d.tone(550 - FHW, 268, FW, 88, ACC, op="14", sw=1.4)
d.t(550, 294, "istio-gateway", 13, INK, KR, "middle", 600)
d.t(550, 314, "Envoy 파드 · L7", 12, MUTED, KR)
d.chip(550, 338, "Deployment 3/3", ACC, 11)

node(722 - HW, 276, NW, 76, "VirtualService", "Host · 경로 분기")
node(894 - HW, 276, NW, 76, "백엔드 서비스", "최종 목적지 파드")

# Small note: Ingress 리소스 없음
d.chip(722, 372, "Ingress 리소스 없음", WARN, 11)

# Arrow labels
alabel(464, 168, "배포")
alabel(440, 234, "배포 관리")
alabel(612, 240, "라우팅 설정", ACC)

alabel(306, 302, "L4")
alabel(461, 302, "31443", ACC)
alabel(639, 302, "L7", ACC)
alabel(808, 302, "전달")

# Legend
d.legend(412, [("istio-gateway — Envoy L7 프록시 · 2단 진입", ACC), ("Ingress 부재 — VirtualService 가 1차 자료", WARN)])

out_path = Path(__file__).resolve().parent.parent / "02-02.istio-gateway-path.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
