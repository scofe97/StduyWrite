# 04-02.four-cni-compare — 4대 CNI 는 NetworkPolicy 강제 여부라는 첫 관문에서 갈린다
# 본문 요구: "Cilium·Calico 는 정책을 직접 강제하고 Flannel 은 flanneld 가 강제하지 않아 Helm 차트의 netpol.enabled 같은
#           별도 컨트롤러가 필요 … Weave Net 은 저장소가 아카이브 … Cilium 은 기본 VXLAN 터널 또는 라우팅에 eBPF 처리"
# 타입 스펙: type-dp-security-matrix — 행이 CNI, 열이 판정 축. 첫 관문 열만 행 색으로 칠해 판정 축임을 드러낸다.
#           Weave Net 은 후보에서 빠진 행이라 격자 아래 띠로 내리고 오른쪽 끝을 표와 맞춘다.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, OK, WARN, PAPER, PAPER2, KR

W, H = 1000, 528
d = D(W, H, "FOUR CNIs · THE GATE AND THE WIRING",
      "4대 CNI 는 첫 관문에서 갈린다",
      "NetworkPolicy 를 직접 강제하는가가 첫 기준이고, 그다음 배선 방식과 데이터플레인 처리 방식이 갈린다. "
      "Cilium 은 VXLAN 터널(기본) 또는 라우팅을 eBPF 로 처리하며 L7 은 Envoy 로 넘긴다. Flannel 은 VXLAN·host-gw 를 지원하고 Helm netpol.enabled 로 정책을 보완한다.",
      lead="정책을 직접 강제하는지가 첫 관문 · 배선 방식은 그다음 축")

X0, GAP = 24, 12
COLS = [(148, "이름"), (252, "NetworkPolicy 강제 · 첫 관문"), (308, "배선 · 데이터플레인"), (208, "상태 저장소")]
# 합계: 148 + 252 + 308 + 208 + 3*12 = 952 (X0=24 ~ 976)
TOTAL_W = sum(w for w, _ in COLS) + GAP * (len(COLS) - 1)
HY, RY0, RH = 128, 144, 76
XS = []
x = X0
for w, name in COLS:
    XS.append((x, w))
    d.t(x + w // 2, HY, name, 13, SOFT, KR, "middle", 600)
    x += w + GAP

ROWS = [
    ("Cilium", OK, [("직접 강제", "L3·L4 eBPF · L7 Envoy"), ("VXLAN 터널(기본)·라우팅", "eBPF 커널 처리"), ("Kubernetes CRD", "etcd 는 선택")]),
    ("Calico", OK, [("직접 강제", "L3·L4 기본"), ("라우팅 또는 캡슐화", "BGP · VXLAN · IP-in-IP"), ("Kubernetes API", "또는 etcd")]),
    ("Flannel", WARN, [("flanneld 강제 안 함", "Helm netpol.enabled"), ("L3 네트워크(기본 VXLAN)", "host-gw · IPv6 지원"), ("Kubernetes API", "또는 etcd")]),
]

for r, (name, rc, cells) in enumerate(ROWS):
    y = RY0 + r * (RH + GAP)
    nx, nw = XS[0]
    d.o.append(f'<rect x="{nx}" y="{y}" width="{nw}" height="{RH}" rx="6" fill="{rc}12" stroke="{rc}" stroke-width="1.2"/>')
    d.t(nx + nw // 2, y + 44, name, 15, rc, KR, "middle", 600)
    for i, (t, s) in enumerate(cells, 1):
        cx0, cw = XS[i]
        gate = i == 1
        d.o.append(f'<rect x="{cx0}" y="{y}" width="{cw}" height="{RH}" rx="6" '
                   f'fill="{rc + "12" if gate else PAPER2}" stroke="{rc if gate else RULE}" stroke-width="{1.2 if gate else 1.0}"/>')
        tc = rc if gate else INK
        if s:
            d.t(cx0 + 16, y + 32, ddx.fit(t, 13, cw - 32, t), 13, tc, KR, "start", 600)
            d.t(cx0 + 16, y + 56, ddx.fit(s, 13, cw - 32, s), 13, MUTED, KR, "start")
        else:
            d.t(cx0 + 16, y + 44, ddx.fit(t, 13, cw - 32, t), 13, tc, KR, "start", 600)

# 후보에서 빠진 행 — 표와 오른쪽 끝 정확히 일치 (TOTAL_W = 952)
WY = RY0 + 3 * (RH + GAP) + 4
d.box(X0, WY, TOTAL_W, 44, PAPER, RULE, 0.9, 6)
d.t(X0 + 18, WY + 27, "Weave Net", 13, SOFT, KR, "start", 600)
d.t(X0 + 136, WY + 27, "저장소 아카이브(2024-06) · 마지막 릴리스 v2.8.1(2021-01)", 13, SOFT, KR, "start")

d.legend(480, [("직접 강제", OK), ("별도 구성요소 필요", WARN), ("후보에서 빠짐", SOFT)])
d.save("04-02.four-cni-compare.svg")
print("ok four-cni-compare")
