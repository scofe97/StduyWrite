# 06-03 §3 — DNS 서비스의 고정 IP 가 제어면 설정으로 파드 resolv.conf 에 전달되고, 런타임 질의가 Service 를 거쳐 CoreDNS 로 간다.
# 본문 근거: 이 노트 §3 「kube-dns 이름과 고정 IP」 — 제어면 설정 전달(점선)과 런타임 DNS 질의(실선) 2트랙 분리.
#            10.7.240.10 은 원서 Example 6-17 의 예제 값. Service 이름과 clusterIP 의 불변은 각주 serviceapi.
# 타입 스펙: type-data-flow — 설정 전달 경로와 런타임 질의 경로 두 트랙에서 같은 고정 IP 가 쓰이는 흐름이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, INFO, KR, MONO

W, H = 880, 560
d = D(W, H, "LEARNING COREDNS · 06-03 §3",
      "IP 하나가 모든 파드의 resolv.conf 까지 간다",
      "상단 점선은 제어면이 고정 DNS IP 를 kubelet 을 거쳐 파드 resolv.conf 에 적는 설정 전달이고, "
      "하단 실선은 런타임에 파드가 그 IP 로 질의해 kube-dns Service 를 거쳐 CoreDNS 에 닿는 경로다.",
      "주황 상자가 이름과 IP 를 바꿀 수 없는 자리입니다")

BW, BH, GAP, X0 = 220, 88, 90, 20


def draw_track(y_top, label, label_color, boxes, arrows, arrow_color, marker, dash=None):
    d.t(X0, y_top - 14, label, 13, label_color, KR, "start", 600)
    for i, (title, lines, focal) in enumerate(boxes):
        x = X0 + i * (BW + GAP)
        if focal:
            d.tone(x, y_top, BW, BH, ACC, 8, "12", 1.4)
        else:
            d.box(x, y_top, BW, BH, PAPER2, RULE, 1.0, 8)
        d.t(x + 16, y_top + 28, title, 14, ACC if focal else INK, KR, "start", 600)
        for j, (txt, fam) in enumerate(lines):
            d.t(x + 16, y_top + 52 + j * 20, txt, 12, INK if fam == MONO else MUTED, fam, "start")
        if i < len(arrows):
            ax1 = x + BW + 4
            ax2 = x + BW + GAP - 4
            ay = y_top + BH // 2
            d.path(f"M {ax1} {ay} L {ax2} {ay}", arrow_color, 1.4, m=marker, dash=dash)
            d.t((ax1 + ax2) // 2, ay - 12, arrows[i], 12, arrow_color, KR, "middle")


track1 = [
    ("1 클러스터 생성", [("DNS IP 고정 지정", KR), ("10.7.240.10", MONO)], False),
    ("2 kubelet", [("전달받은 DNS IP", KR), ("10.7.240.10", MONO)], False),
    ("3 파드 resolv.conf", [("nameserver", MONO), ("10.7.240.10", MONO)], False),
]
draw_track(136, "제어면 설정 전달 (점선 · 클러스터 생성 → 파드 기동)", INFO,
           track1, ["IP 전달", "파일 기록"], INFO, "info", dash="5 4")

track2 = [
    ("A 앱 파드 resolv.conf", [("nameserver 참조", KR), ("10.7.240.10", MONO)], False),
    ("B Service kube-dns", [("10.7.240.10", MONO), ("이름 · clusterIP 불변", KR)], True),
    ("C CoreDNS 파드", [("엔드포인트로", KR), ("DNS 질의 수신", KR)], False),
]
draw_track(288, "런타임 DNS 질의 (실선 · 파드 요청 시마다)", MUTED,
           track2, ["53/UDP·TCP", "패킷 전달"], MUTED, "ar", dash=None)

cx_svc = X0 + (BW + GAP) + BW // 2
d.chip(cx_svc, 404, "이름 불변", ACC, 12)
d.chip(cx_svc, 434, "clusterIP 불변", ACC, 12)

d.t(20, 476, "kubelet 마다 같은 고정 IP · ClusterFirst 파드의 DNS 주소", 13, MUTED, KR, "start")
d.t(20, 498, "10.7.240.10 은 예시 값 · 클러스터마다 다름", 12, SOFT, KR, "start")

d.legend(516, [("제어면 설정 전달", INFO), ("런타임 DNS 질의", MUTED), ("바꿀 수 없는 자리", ACC)])
d.save("06-03.fixed-ip-path.svg")
