# 타입 스펙: type-data-flow
# 02-01.api-ingress-lb-paths — API 서버 경로와 인그레스 경로의 로드밸런서 분리
# 선언: 레인 = 트래픽 경로 둘(관리·사용자), 단계 = 진입·로드밸런서·수신 노드·백엔드. 레인 역할 열 대신 경로 이름 열을 쓴다.
# 방향: 화살표는 모두 요청 트래픽의 진행 방향(클라이언트 → 백엔드)이다.
# 값: 6443·2379·443 은 쿠버네티스·etcd 공식 문서의 기본 포트다(책에는 포트가 없다).
# 「접근 경로와 가용 영역 이중화」의 가용 영역 분산은 컨트롤 플레인 노드 한 칸의 `AZ a · b · c` 로 합쳤다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, INK, MUTED, SOFT, ACC, OK, WARN, INFO, RULE, KR, MONO

W, H = 1000, 456
LBL_W, SLOT_W, NODE_W, NODE_H = 140, 200, 148, 76
HEAD_Y, LANE_TOP, LANE_H = 100, 132, 132
LEG_Y = LANE_TOP + LANE_H * 2 + 16

d = D(W, H, "TRAFFIC PATHS · 02-01",
      "API 서버와 인그레스는 로드밸런서를 따로 둔다",
      "운영자의 관리 요청과 사용자의 서비스 요청은 서로 다른 로드밸런서를 거쳐 서로 다른 노드에 닿는다.",
      lead="화살표는 요청이 흐르는 방향이다")


def cx(j):
    return LBL_W + SLOT_W * j + SLOT_W / 2


# 단계 머리글
STEPS = [("01", "진입"), ("02", "로드밸런서"), ("03", "수신 노드"), ("04", "백엔드")]
FOCAL = 1
for j, (num, lab) in enumerate(STEPS):
    c = ACC if j == FOCAL else MUTED
    d.o.append(f'<rect x="{cx(j) - 56}" y="{HEAD_Y - 14}" width="112" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.0"/>')
    d.t(cx(j), HEAD_Y + 3, f"{num} · {lab}", 12, c, KR, "middle", 600)

# 레인 구분선과 라벨 열
for k in range(3):
    d.line(12, LANE_TOP + LANE_H * k, W - 48, LANE_TOP + LANE_H * k, RULE, 0.8)
d.line(LBL_W, LANE_TOP, LBL_W, LANE_TOP + LANE_H * 2, RULE, 0.8)

LANES = [
    ("관리 경로", "사설망", INFO, [
        ("운영자", "kubectl", "VPN 경유"),
        ("API 서버 LB", "공개하지 않음", ""),
        ("컨트롤 플레인 ×3", "kube-apiserver", "AZ a · b · c"),
        ("etcd", "API 서버가 직접 연결", ""),
    ], [("6443", ""), ("6443", ""), ("2379", "LB 없음")]),
    ("사용자 경로", "공개", OK, [
        ("사용자", "외부 클라이언트", ""),
        ("인그레스 LB", "하나가 전체 수신", ""),
        ("인그레스 노드 풀", "인그레스 컨트롤러", "역할 기반 풀"),
        ("워크로드 파드", "라우팅 규칙대로", ""),
    ], [("443", ""), ("", ""), ("", "")]),
]

for k, (name, sub, c, nodes, links) in enumerate(LANES):
    top = LANE_TOP + LANE_H * k
    cy = top + LANE_H / 2
    d.t(LBL_W / 2, cy - 2, name, 13, c, KR, "middle", 600)
    d.t(LBL_W / 2, cy + 18, sub, 12, MUTED)
    for j, (title, l2, l3) in enumerate(nodes):
        x = cx(j) - NODE_W / 2
        y = cy - NODE_H / 2
        d.tone(x, y, NODE_W, NODE_H, c, 6, "10", 1.1)
        d.t(cx(j), y + 24, title, 13, c, KR, "middle", 600)
        d.t(cx(j), y + 44, l2, 12, MUTED, MONO if l2.startswith("kube") or l2 == "kubectl" else KR)
        if l3:
            d.t(cx(j), y + 62, l3, 12, MUTED, MONO if l3.startswith("AZ") else KR)
    for j, (port, note) in enumerate(links):
        x1 = cx(j) + NODE_W / 2 + 4
        x2 = cx(j + 1) - NODE_W / 2 - 4
        d.path(f"M {x1} {cy} L {x2} {cy}", c, 1.5, m="info" if c == INFO else "ok")
        if port:
            d.chip((x1 + x2) / 2, cy - 20, port, c, 11)
        if note:
            d.t((x1 + x2) / 2, cy + 22, note, 12, WARN)

d.legend(LEG_Y, [("관리 경로 · 사설망", INFO), ("사용자 경로 · 공개", OK), ("로드밸런서 열", ACC), ("LB 를 두지 않는 구간", WARN)])
d.save(str(Path(__file__).resolve().parent.parent / "02-01.api-ingress-lb-paths.svg"))
print("ok 02-01.api-ingress-lb-paths")
