# 04-02.kube-proxy-iptables-chains — ClusterIP 가 Pod 주소로 바뀌기까지
# 본문 요구: 네 단계 — 도착 / 진입 체인 / 서비스 체인 / 엔드포인트 둘로 갈림 (실측 IP 10.244.0.106 · 10.244.0.128)
# 타입 스펙: type-flowchart — 마지막에서 둘로 갈리므로 체인 셋 + 부채꼴 둘.
#           목적지가 실제로 바뀌는 자리에만 focal.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, INFO, PAPER2, KR, MONO

W, H = 1000, 548
d = D(W, H, "kube-proxy · ClusterIP TO POD",
      "ClusterIP 로 온 패킷이 실제 Pod 주소로 바뀌기까지의 체인",
      "앞의 두 체인은 어디로 갈지만 고르고, 목적지를 실제로 바꾸는 것은 마지막 KUBE-SEP 엔드포인트 체인이다. "
      "10.244.0.106:53 과 10.244.0.128:53 은 본문 kind 실측에서 확인한 kube-dns CoreDNS Pod 주소다.",
      lead="앞의 둘은 고르기만 하고, 목적지를 바꾸는 것은 마지막 KUBE-SEP 체인이다")

BW, BH, GAP = 160, 112, 48
EP_W = 248
CX = [28 + BW // 2 + i * (BW + GAP) for i in range(3)]           # 108 316 524
EP_X, EP_Y = 840, (240, 384)
CY = 264


def box(cx, cy, t, s, tag, c=None, w=BW, extra=None):
    x, y = cx - w // 2, cy - BH // 2
    d.box(x, y, w, BH, PAPER2, c or RULE, 1.1, 6)
    tc = c or INK
    tfam = KR if any("가" <= ch <= "힣" for ch in t) else MONO
    sfam = MONO if all(ord(ch) < 128 or ch in ':.…- ' for ch in s) else KR
    d.t(cx, cy - 24, ddx.fit(t, 13, w - 16, t), 13, tc, tfam, "middle", 600)
    d.t(cx, cy + 0, ddx.fit(s, 12 if sfam == MONO else 13, w - 14, s), 12 if sfam == MONO else 13, MUTED, sfam)
    d.t(cx, cy + (22 if extra else 28), ddx.fit(tag, 13, w - 12, tag), 13, SOFT, KR)
    if extra:
        d.t(cx, cy + 42, ddx.fit(extra, 13, w - 12, extra), 13, SOFT, KR)


ddx.band(d, 100, 484, "확률은 서비스 체인 · DNAT 는 엔드포인트 체인")
for cx, s in zip(CX + [EP_X], ["1 도착", "2 진입 체인", "3 서비스 체인", "4 엔드포인트 체인"]):
    d.t(cx, 160, s, 13, SOFT, KR, "middle", 600)

box(CX[0], CY, "패킷", "10.96.0.10:53", "kube-dns VIP", INFO)
box(CX[1], CY, "진입 체인", "KUBE-SERVICES", "서비스 주소 가름")
box(CX[2], CY, "서비스 체인", "KUBE-SVC-TCOU7…", "확률 규칙 자리", extra="외부 MASQ 표시")

# focal 은 한 곳 — 엔드포인트 둘을 한 묶음으로 감싸 "목적지가 바뀌는 자리" 하나로 센다
d.tone(EP_X - EP_W // 2 - 6, EP_Y[0] - BH // 2 - 10, EP_W + 12, EP_Y[1] - EP_Y[0] + BH + 20, ACC, 8, "0A", 1.4)
box(EP_X, EP_Y[0], "KUBE-SEP-Q5TM…", "DNAT 10.244.0.106:53", "먼저 평가되는 규칙", w=EP_W)
box(EP_X, EP_Y[1], "KUBE-SEP-F6PG…", "DNAT 10.244.0.128:53", "앞에서 안 걸린 나머지", w=EP_W)

for i, lab in enumerate(["도착", "매칭"]):
    a, b = CX[i] + BW // 2, CX[i + 1] - BW // 2
    d.path(f"M {a+6} {CY} L {b-8} {CY}", MUTED, 1.5, m="ar")
    d.t((a + b) // 2, CY - 14, ddx.fit(lab, 13, GAP - 4, lab), 13, MUTED, KR)

# 부채꼴 — 서비스 체인 오른쪽에서 EP A(직선)와 EP B(직각 꺾임)로 분기
A_X, B_X = CX[2] + BW // 2 + 6, EP_X - EP_W // 2 - 12
d.path(f"M {A_X} {EP_Y[0]} L {B_X} {EP_Y[0]}", ACC, 1.5, m="acc")
d.path(f"M {A_X} {CY+36} L 636 {CY+36} L 636 {EP_Y[1]} L {B_X} {EP_Y[1]}", ACC, 1.5, m="acc")
d.t(B_X - 2, EP_Y[0] - 12, "확률 0.5", 13, ACC, KR, "end", 600)
d.t(B_X - 2, EP_Y[1] + 20, "나머지 전부", 13, ACC, KR, "end", 600)

d.legend(500, [("들어오는 주소", INFO), ("목적지가 바뀌는 자리", ACC)])
d.save("04-02.kube-proxy-iptables-chains.svg")
print("ok kube-proxy-iptables-chains")
