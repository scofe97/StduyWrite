# 05-01 §5 메시를 떠나는 요청이 통과하는 판단.
# 본문 근거: 05-01 §5 ("목적지가 내부 서비스 레지스트리에 있으면 나간다. 없으면 outboundTrafficPolicy 가 가른다").
# 값 근거: ch05 §5.5 (ALLOW_ANY, REGISTRY_ONLY, HTTP block_all 502 / TCP·TLS BlackHoleCluster, ServiceEntry).
# 타입 스펙: type-flowchart — 판단 마름모 둘(≤3 출구), 행동 사각형, 병합점. 예=오른쪽, 아니오=아래. 초점은 ServiceEntry 하나.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, ACC, OK, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += round(w) + 48


W, H = 960, 668
d = D13(
    W, H, "ISTIO IN ACTION · 05-01 §5",
    "메시를 떠나는 요청이 통과하는 판단",
    "사이드카가 목적지를 Istio 내부 서비스 레지스트리에서 찾는다. 있으면 통과. 없으면 outboundTrafficPolicy 가 ALLOW_ANY 면 통과, REGISTRY_ONLY 면 HTTP 리스너 포트는 block_all 502, 미등록 TCP·TLS 포트는 BlackHoleCluster 로 차단한다. 운영자가 ServiceEntry 를 등록하면 다음 요청부터 레지스트리에서 통과한다.",
    "기본값은 ALLOW_ANY · REGISTRY_ONLY 로 막힌 대상은 ServiceEntry 로 연다",
)

CX = 256
# 시작 타원
d.o.append(f'<rect x="{CX - 112}" y="104" width="224" height="40" rx="20" fill="{PAPER2}" stroke="{RULE}" stroke-width="1"/>')
d.t(CX, 129, "메시 밖으로 가는 요청", 13, INK, KR, "middle", 600)
d.path(f"M {CX} 144 V 178", MUTED, 1.4, m="ar")

# 마름모 1 — 레지스트리에 있는가
y1, hw, hh = 236, 152, 56
d.o.append(f'<polygon points="{CX},{y1 - hh} {CX + hw},{y1} {CX},{y1 + hh} {CX - hw},{y1}" fill="{PAPER2}" stroke="{RULE}" stroke-width="1"/>')
d.t(CX, y1 - 4, "내부 서비스 레지스트리에", 13, INK, KR, "middle", 600)
d.t(CX, y1 + 16, "목적지가 있는가", 13, INK, KR)

# 예 → 오른쪽 통과
d.path(f"M {CX + hw} {y1} H 612", OK, 1.4, m="ok")
d.t((CX + hw + 612) / 2, y1 - 12, "예", 13, OK, KR)
d.o.append(f'<rect x="616" y="{y1 - 22}" width="224" height="44" rx="22" fill="{OK}22" stroke="{OK}" stroke-width="1.2"/>')
d.t(728, y1 + 5, "통과 — 밖으로 나간다", 13, OK, KR, "middle", 600)

# 아니오 → 아래 마름모 2
d.path(f"M {CX} {y1 + hh} V 344", MUTED, 1.4, m="ar")
d.t(CX + 12, 326, "아니오", 13, MUTED, KR, "start")

y2 = 400
d.o.append(f'<polygon points="{CX},{y2 - hh} {CX + hw},{y2} {CX},{y2 + hh} {CX - hw},{y2}" fill="{PAPER2}" stroke="{RULE}" stroke-width="1"/>')
d.t(CX, y2 - 4, "outboundTrafficPolicy", 12, INK, MONO, "middle", 600)
d.t(CX, y2 + 14, "mode ?", 12, INK, MONO)

# ALLOW_ANY → 오른쪽 위로 통과 상자 하단 중앙으로 연결
d.path(f"M {CX + hw} {y2} H 720 Q 728 {y2} 728 {y2 - 8} V {y1 + 24}", OK, 1.4, m="ok")
d.t(564, y2 - 12, "ALLOW_ANY (기본값)", 13, OK, KR)

# REGISTRY_ONLY → 아래 차단
d.path(f"M {CX} {y2 + hh} V 484", BAD, 1.4, m="bad")
d.t(CX + 12, 472, "REGISTRY_ONLY", 12, BAD, MONO, "start")
d.o.append(f'<rect x="{CX - 180}" y="488" width="360" height="56" rx="20" fill="{BAD}22" stroke="{BAD}" stroke-width="1.2"/>')
d.t(CX, 510, "차단 — 알 수 없는 목적지", 13, BAD, KR, "middle", 600)
d.t(CX, 531, "HTTP 502(block_all) · TCP/TLS BlackHoleCluster", 11, BAD, MONO, "middle", 600)

# ServiceEntry — 운영자 등록 경로(점선). 차단 노드 우변(436) -> ServiceEntry 좌변(616)
d.path("M 436 516 H 612", ACC, 1.4, m="acc", dash="4 3")
d.t(524, 502, "열려면 (운영자 등록)", 13, ACC, KR)
d.o.append(f'<rect x="616" y="480" width="304" height="72" rx="8" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(768, 506, "ServiceEntry", 14, ACC, MONO, "middle", 600)
d.t(768, 530, "예: DNS · MESH_EXTERNAL", 13, ACC, KR)

# 등록 후 귀환 점선 — 아래·좌측 외곽(교차 0)으로 돌아 마름모 1 좌측 꼭짓점(104, 236)에 정확히 접촉
d.path(
    f"M 768 552 V 572 Q 768 580 760 580 H 44 Q 36 580 36 572 V {y1 + 8} Q 36 {y1} 44 {y1} H {CX - hw - 2}",
    ACC, 1.3, m="acc", dash="4 3",
)
d.t(402, 598, "레지스트리 등록 후 다음 요청부터 '예' 경로로 통과", 13, ACC, KR)

LGY = 620
d.legend(LGY, [("통과", OK), ("차단", BAD), ("레지스트리에 넣는 항목", ACC)])
assert LGY + 24 + 16 <= H, (LGY, H)
d.save(os.path.join(ASSETS, "05-01.egress-decision.svg"))
