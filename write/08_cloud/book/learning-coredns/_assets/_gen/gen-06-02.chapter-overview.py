# 06-02 학습 목표 뒤 전체 지도 — 질의 여섯 종류가 기본 Corefile 의 어느 줄에서 어떻게 끝나는가.
# 본문 근거: 이 노트 §1 · §2 · §3 · §4 · §5 · §6.
# 원서 근거: 원서 6장 p.16-23 (CoreDNS/Kubernetes integration, Default Configuration Example 6-11, Stub Domains Example 6-13).
# 타입 스펙: type-dp-security-matrix — 질의(행) × 받는 줄·결과(열) 격자가 논지다.
#           2026-10-03 절 제목을 이은 노드 사슬에서 실제 이름이 든 격자로 다시 그렸다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 880, 640
d = D(W, H, "LEARNING COREDNS · 06-02",
      "질의 하나가 기본 Corefile 의 어느 줄에서 끝나는가",
      "클러스터 안 이름, 헤드리스, 서비스 IP 와 외부 IP 의 PTR, 외부 이름, 사내 이름을 기본 Corefile 에 차례로 물었을 때 "
      "처음 받는 줄과 결과를 적었다. 이 편의 절은 이 여섯 줄을 하나씩 설명한다.",
      "주황 행이 나머지를 설명하는 사실입니다")


def fam(txt):
    return KR if any("가" <= c <= "힣" for c in txt) else MONO


COLS = [(20, 276, "질의"), (306, 174, "받는 줄"), (490, 286, "결과"), (786, 74, "절")]
rows = [
    (("orders.default.svc.cluster.local", "A · 서비스"), ("kubernetes", "Services 메모리"),
     ("즉석 응답 (kubeadm 미캐시)", "비-kubeadm 도 cache 실익 작음"), "§1 · §2"),
    (("nginx.default.svc.cluster.local", "A · 헤드리스"), ("kubernetes", "EndpointSlice watch"),
     ("파드 IP 여럿", "noendpoints 면 NXDOMAIN(없음)"), "§3"),
    (("10.7.240.10 의 PTR", "역방향(IP→이름) · 서비스 CIDR"), ("kubernetes", "역방향 존"),
     ("서비스 이름", ""), "§4"),
    (("8.8.8.8 의 PTR", "역방향(IP→이름) · 클러스터 밖"), ("forward", "fallthrough 로 넘어옴"),
     ("상류의 PTR 응답", "fallthrough 없으면 NXDOMAIN(없음)"), "§4"),
    (("www.example.org", "A · 외부 이름"), ("forward", "/etc/resolv.conf"),
     ("상류 응답", "cache 30 이 실제로 일함"), "§2 · §4"),
    (("host.corp.example.com", "A · 사내 이름"), ("corp.example.com:53", "최장 일치 블록"),
     ("10.0.0.10 의 응답", ""), "§5"),
]
FOCAL = 0
Y0, PITCH, RH = 132, 64, 56

for x, w, head in COLS:
    d.t(x + 12, 118, head, 12, SOFT, KR, "start", 600)

for i, cells in enumerate(rows):
    y = Y0 + i * PITCH
    if i == FOCAL:
        d.tone(16, y - 2, 848, RH + 4, ACC, 8, "12", 1.4)
    for k, (x, w, _) in enumerate(COLS):
        if i != FOCAL:
            d.box(x, y, w, RH, PAPER2, RULE, 1.0, 6)
        cell = cells[k]
        if k == 3:
            d.t(x + w / 2, y + 34, cell, 13, ACC if i == FOCAL else MUTED, KR)
            continue
        main, sub = cell
        if fam(main) == MONO:
            size = 12 if (k == 0 or len(main) >= 18) else 13
        else:
            size = 13 if len(main) >= 14 else 14
        col = ACC if (i == FOCAL and k == 0) else INK
        if sub:
            d.t(x + 12, y + 24, main, size, col, fam(main), "start", 600)
            d.t(x + 12, y + 44, sub, 12, MUTED, fam(sub) if not sub.startswith("/") else MONO, "start")
        else:
            d.t(x + 12, y + 34, main, size, col, fam(main), "start", 600)

d.t(20, 544, "1~3절 · 메모리 응답·감시 비용 · 4절 · Corefile 11줄", 13, MUTED, KR, "start")
d.t(20, 568, "5절 · 스텁 도메인 · 6절 · 없는 federation", 13, MUTED, KR, "start")

d.legend(592, [("레코드를 쌓아 두지 않는다", ACC)])
d.save("06-02.chapter-overview.svg")
