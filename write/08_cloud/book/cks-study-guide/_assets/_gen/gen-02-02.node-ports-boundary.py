# 02-02 §1 — 컨트롤 플레인과 워커 노드가 여는 기본 8개 포트와 방화벽 허용 출발지(Used By) 배치.
# 근거 문장: Kubernetes 공식 문서 「Ports and Protocols」 Control plane(6443·2379-2380·10250·10259·10257) 및
#           Worker node(s)(10250·10256·30000-32767) Inbound 표와 Used By 열.
# 타입 스펙: type-deployment — 노드가 놓인 네트워크 경계(접근 출발지 / 컨트롤 플레인 / 워커)와 호스트별 리스닝 포트가 논지다.
#           (최대 3존 · 직각 경로 · 아티팩트 칩 8개 · focal 1곳)
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, BAD, INFO, MUTED, INK, PAPER2, RULE, KR, MONO


def _kr(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


W, H = 920, 576
d = D(W, H, "CKS STUDY GUIDE · 02-02 §1",
      "노드 기본 포트와 방화벽 허용 출발지",
      "사내망·VPN, 공용 인터넷, 로드 밸런서에서 컨트롤 플레인(6443·2379-2380·10250·10259·10257)과 "
      "워커 노드(10250·10256·30000-32767)로 향하는 인바운드 경로와 허용 대상(Used By)을 보여 준다.",
      "공식 Ports and Protocols 기준(Inbound)이며, CNI 플러그인 포트는 별도로 확인합니다")


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}08" stroke="{RULE}" '
               f'stroke-width="0.9" stroke-dasharray="5 4"/>')
    d.t(x + 16, y + 22, label, 12, MUTED, KR, "start", 600)


def card(x, y, w, h, lines, tone=None, sw=1.2):
    if tone:
        d.tone(x, y, w, h, tone, 6, "18", sw)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0)
    cx = x + w / 2
    for txt, size, col, wt, dy in lines:
        d.t(cx, y + dy, txt, size, col, _kr(txt), "middle", wt)


# 1) 존 3개 (접근 출발지 / 컨트롤 플레인 / 워커)
zone(16, 96, 208, 408, "접근 출발지 (방화벽 밖)")
zone(316, 96, 588, 192, "컨트롤 플레인 노드")
zone(316, 340, 588, 164, "워커 노드")

# 2) 직각 네트워크 경로 (노드 뒤 레이어)
# 사내망·VPN → kube-apiserver (TCP 6443)
d.arrow([(208, 164), (328, 164)], INFO, "info", 1.6)
d.t(268, 152, "TCP 6443", 11, INFO, MONO, "middle", 600)

# 공용 인터넷 → 방화벽 차단 (X)
d.path("M 208 244 L 284 244", BAD, 1.6, dash="5 4")
d.line(284, 238, 296, 250, BAD, 2.0)
d.line(284, 250, 296, 238, BAD, 2.0)
d.t(268, 230, "방화벽 차단", 12, BAD, KR, "middle", 600)

# kube-apiserver → etcd (2379)
d.arrow([(528, 162), (568, 162)], OK, "ok", 1.5)
d.t(548, 150, "2379", 11, OK, MONO, "middle", 600)

# kube-apiserver → 워커 kubelet API (TCP 10250)
d.arrow([(430, 200), (430, 320), (764, 320), (764, 380)], OK, "ok", 1.6)
d.t(596, 310, "TCP 10250 (제어 → 워커)", 12, OK, KR, "middle", 600)

# 로드 밸런서 → 워커 kube-proxy (TCP 10256)
d.arrow([(208, 402), (328, 402)], WARN, "warn", 1.6)
d.t(268, 392, "TCP 10256", 11, WARN, MONO, "middle", 600)

# 로드 밸런서 → 워커 NodePort (30000-32767)
d.arrow([(208, 430), (256, 430), (256, 464), (328, 464)], WARN, "warn", 1.6)
d.t(288, 454, "30000+", 11, WARN, MONO, "middle", 600)

# 3) 왼쪽 존: 접근 출발지 노드 3개
card(32, 132, 176, 64, [
    ("사내망 · VPN", 13, INK, 600, 26),
    ("kubectl 관리자", 12, INFO, 400, 48),
], tone=INFO)

card(32, 214, 176, 60, [
    ("공용 인터넷", 13, INK, 600, 25),
    ("미인가 외부 요청", 12, BAD, 400, 46),
], tone=BAD)

card(32, 376, 176, 68, [
    ("로드 밸런서", 13, INK, 600, 28),
    ("헬스체크 · 서비스", 12, WARN, 400, 50),
], tone=WARN)

# 4) 상단 오른쪽 존: 컨트롤 플레인 아티팩트 칩 5개
card(332, 132, 196, 68, [
    ("kube-apiserver", 13, INK, 600, 24),
    ("TCP 6443", 12, ACC, 600, 44),
    ("All (사내망 제한)", 12, MUTED, 400, 61),
], tone=ACC, sw=1.4)

card(572, 130, 152, 68, [
    ("etcd", 13, INK, 600, 22),
    ("TCP 2379-2380", 11, OK, 600, 41),
    ("API · etcd", 11, MUTED, 400, 59),
])

card(736, 130, 152, 68, [
    ("kubelet API", 13, INK, 600, 22),
    ("TCP 10250", 11, INK, 400, 41),
    ("Self · CP", 11, MUTED, 400, 59),
])

card(572, 206, 152, 68, [
    ("kube-scheduler", 12, INK, 600, 22),
    ("TCP 10259", 11, INK, 400, 41),
    ("Self 전용", 12, MUTED, 400, 59),
])

card(736, 206, 152, 68, [
    ("controller-mgr", 12, INK, 600, 22),
    ("TCP 10257", 11, INK, 400, 41),
    ("Self 전용", 12, MUTED, 400, 59),
])

# 5) 하단 오른쪽 존: 워커 노드 아티팩트 칩 3개
card(332, 376, 244, 52, [
    ("kube-proxy · TCP 10256", 12, INK, 600, 21),
    ("Self · Load balancers", 11, WARN, 400, 41),
], tone=WARN)

card(332, 438, 244, 52, [
    ("NodePort · TCP/UDP 30000-32767", 11, INK, 600, 21),
    ("All (외부 서비스 진입)", 12, WARN, 400, 41),
], tone=WARN)

card(640, 384, 248, 76, [
    ("kubelet API", 13, INK, 600, 24),
    ("TCP 10250", 12, OK, 600, 46),
    ("Self · Control plane", 11, MUTED, 400, 65),
], tone=OK)

d.legend(528, [
    ("API 진입 (6443)", ACC),
    ("사내망", INFO),
    ("제어 통신", OK),
    ("LB · 서비스", WARN),
    ("방화벽 차단", BAD),
])
d.save("02-02.node-ports-boundary.svg")
