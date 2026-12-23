# 타입 스펙: type-data-flow
# 02-01.api-ingress-lb-paths — API 서버 경로와 인그레스 경로의 로드밸런서 분리
# 선언: 레인 = 트래픽 경로 둘(관리·사용자), 단계 = 진입·로드밸런서·수신 노드·백엔드.
# 방향: 화살표는 모두 요청 트래픽의 진행 방향(클라이언트 → 백엔드)이다.
# 값: 6443·2379·443 은 쿠버네티스·etcd 공식 문서의 기본 포트 예시이다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, PAPER, INK, MUTED, SOFT, ACC, OK, WARN, INFO, RULE, KR, MONO


class D13(D):
    """dd.py 수정 없이 13px 한글 가독성(kr-ratio >= 1.3%)을 맞추는 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def chip(s, cx, cy, txt, c=MUTED, size=13, pad=6):
        is_kr = any("가" <= ch <= "힣" for ch in str(txt))
        w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt)) + pad * 2
        s.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - 11}" width="{w:.1f}" height="22" '
            f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
        )
        s.t(cx, cy + 4.5, txt, size, c, KR if is_kr else MONO)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)


W, H = 1000, 488
LBL_W, SLOT_W, NODE_W, NODE_H = 100, 220, 152, 88
HEAD_Y, LANE_TOP, LANE_H = 104, 136, 144
LEG_Y = LANE_TOP + LANE_H * 2 + 20

d = D13(
    W, H, "TRAFFIC PATHS · 02-01",
    "API 서버와 인그레스는 로드밸런서를 따로 둔다",
    "운영자·워커 kubelet 의 관리 요청과 외부 사용자의 서비스 요청은 서로 다른 로드밸런서를 거쳐 서로 다른 노드에 닿는다.",
    lead="화살표는 요청 방향이다 · 관리·사용자 로드밸런서는 분리하고 etcd 앞에는 두지 않는다",
)


def cx(j):
    return LBL_W + SLOT_W * j + SLOT_W / 2


# 단계 머리글
STEPS = [("01", "진입"), ("02", "로드밸런서"), ("03", "수신 노드"), ("04", "백엔드")]
FOCAL = 1
for j, (num, lab) in enumerate(STEPS):
    c = ACC if j == FOCAL else MUTED
    d.o.append(
        f'<rect x="{cx(j) - 60}" y="{HEAD_Y - 14}" width="120" height="26" '
        f'rx="4" fill="{c}22" stroke="{c}" stroke-width="1.0"/>'
    )
    d.t(cx(j), HEAD_Y + 4, f"{num} · {lab}", 13, c, KR, "middle", 600)

# 레인 구분선과 라벨 열
for k in range(3):
    d.line(12, LANE_TOP + LANE_H * k, W - 20, LANE_TOP + LANE_H * k, RULE, 0.8)
d.line(LBL_W, LANE_TOP, LBL_W, LANE_TOP + LANE_H * 2, RULE, 0.8)

LANES = [
    (
        "관리 경로", "사설망", INFO,
        [
            ("운영자 · 워커", "kubectl (VPN)", "워커 kubelet"),
            ("API 서버 LB", "사설망 전용", "외부 미노출"),
            ("컨트롤 플레인 ×3", "kube-apiserver", "AZ a · b · c"),
            ("etcd ×3", "멤버 목록 직접", "전용 배치 기준"),
        ],
        [("6443", "예시", MUTED), ("6443", "예시", MUTED), ("2379", "LB 없음", WARN)],
    ),
    (
        "사용자 경로", "공개", OK,
        [
            ("외부 사용자", "웹 · API 호출", "인터넷 경유"),
            ("인그레스 LB", "모든 앱 트래픽 공용", "API LB와 분리"),
            ("인그레스 노드 풀", "인그레스 컨트롤러", "역할 기반 풀"),
            ("워크로드 파드", "라우팅 규칙", "앱 컨테이너"),
        ],
        [("443", "HTTPS", MUTED), ("내부 포트", "노드 전달", MUTED), ("앱 포트", "파드 전달", MUTED)],
    ),
]

for k, (name, sub, c, nodes, links) in enumerate(LANES):
    top = LANE_TOP + LANE_H * k
    cy = top + LANE_H / 2
    d.t(LBL_W / 2, cy - 2, name, 13, c, KR, "middle", 600)
    d.t(LBL_W / 2, cy + 20, sub, 13, MUTED)
    for j, (title, l2, l3) in enumerate(nodes):
        x = cx(j) - NODE_W / 2
        y = cy - NODE_H / 2
        d.tone(x, y, NODE_W, NODE_H, c, 6, "10", 1.1)
        d.t(cx(j), y + 24, title, 13, c, KR, "middle", 600)
        is_mono2 = l2.startswith("kube")
        d.t(cx(j), y + 48, l2, 13, MUTED, MONO if is_mono2 else KR)
        if l3:
            is_mono3 = l3.startswith("AZ")
            d.t(cx(j), y + 72, l3, 13, MUTED, MONO if is_mono3 else KR)
    for j, (top_lbl, note, note_c) in enumerate(links):
        x1 = cx(j) + NODE_W / 2 + 4
        x2 = cx(j + 1) - NODE_W / 2 - 4
        mx = (x1 + x2) / 2
        d.path(f"M {x1} {cy} L {x2} {cy}", c, 1.5, m="info" if c == INFO else "ok")
        if top_lbl.isdigit():
            d.chip(mx, cy - 22, top_lbl, c, 13, pad=6)
        else:
            d.t(mx, cy - 12, top_lbl, 13, c, KR, "middle", 600)
        if note:
            is_kr = any("가" <= ch <= "힣" for ch in note)
            d.t(mx, cy + 22, note, 13, note_c, KR if is_kr else MONO)

d.legend(
    LEG_Y,
    [
        ("관리 경로 · 사설망", INFO),
        ("사용자 경로 · 공개", OK),
        ("로드밸런서 열", ACC),
        ("LB 미사용 구간", WARN),
    ],
)
d.save(str(Path(__file__).resolve().parent.parent / "02-01.api-ingress-lb-paths.svg"))
print("ok 02-01.api-ingress-lb-paths")
