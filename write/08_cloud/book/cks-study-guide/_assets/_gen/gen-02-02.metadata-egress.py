# 02-02 §1 — 예시 네임스페이스 a12 의 파드에 건 egress 정책 하나가 목적지 셋(클러스터 밖 IPv4·클러스터 안·메타데이터 서버)에 내는 결과.
# 근거 문장: "Pods in the namespace a12 should not be able to reach the metadata endpoints anymore."
#           (NetworkPolicy 의 egress 규칙은 ipBlock 0.0.0.0/0 에서 169.254.169.254/32 를 except 로 뺀다)
#           클러스터 안 대상: "By default, ipBlock rules in NetworkPolicy do not match intra-cluster IPs"
#           (docs.cilium.io 「Kubernetes 네트워크 정책」)
# 타입 스펙: type-architecture — 신뢰 경계(네임스페이스 / 연결 목적지)와 그 경계를 넘는 연결이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, BAD, OK, WARN, INK, PAPER, PAPER2, RULE, KR, MONO


def _kr(txt):
    """한글이 섞인 라벨은 한글 스택으로 — mono 에 넣으면 자간이 벌어진다(스타일 계약 §타이포그래피)."""
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


W, H = 880, 476
d = D(W, H, "CKS STUDY GUIDE · 02-02 §1",
      "egress 정책이 메타데이터 서버를 except 로 뺀다",
      "예시 네임스페이스 a12 의 침해된 파드에 NetworkPolicy default-deny-egress-metadata-server 하나가 걸리면 "
      "클러스터 밖 IPv4 는 허용되고 169.254.169.254/32 는 except 로 차단된다. "
      "클러스터 안 파드·DNS·노드는 네트워크 플러그인 설정에 따라 갈린다.",
      "이 정책 하나만 걸렸을 때이며, 클러스터 안 대상은 플러그인 설정에 따라 갈립니다")


def zone(x, y, w, h, label):
    """12px muted 한글 영역 라벨을 경계 안쪽 상단에 배치해 테두리 겹침을 피한다."""
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}08" stroke="{RULE}" '
               f'stroke-width="0.9" stroke-dasharray="5 4"/>')
    d.t(x + 16, y + 22, label, 12, MUTED, KR, "start", 600)


def node(x, y, w, h, lines, tone=None):
    """lines: [(텍스트, 크기, 색, 굵기, 오프셋y)]"""
    if tone:
        d.tone(x, y, w, h, tone)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0)
    cx = x + w / 2
    for txt, size, col, wt, dy in lines:
        d.t(cx, y + dy, txt, size, col, _kr(txt), "middle", wt)


# 1) 경계
zone(16, 96, 524, 308, "네임스페이스 a12 (예시)")
zone(632, 96, 232, 308, "연결 목적지")

# 2) 연결선 (직각 경로, 노드 뒤 레이어)
# 1: 침해된 파드 → NetworkPolicy (간격 72px 로 라벨 여백 확보)
d.arrow([(196, 260), (264, 260)], MUTED, "ar", 1.5)
d.t(230, 246, "1 egress", 11, MUTED, MONO, "middle", 600)

# 2a: NetworkPolicy → 클러스터 밖 IPv4 (허용)
d.arrow([(528, 232), (558, 232), (558, 176), (646, 176)], OK, "ok", 1.6)
d.t(566, 166, "2a 허용", 12, OK, KR, "start", 600)

# 2b: NetworkPolicy → 파드 · DNS · 노드 (조건부)
d.arrow([(528, 260), (646, 260)], WARN, "warn", 1.6, dash="3 3")
d.t(566, 248, "2b 조건부", 12, WARN, KR, "start", 600)

# 2c: NetworkPolicy → 메타데이터 서버 (차단, X 를 경계선 앞쪽 빈틈에 배치)
d.path("M 528 288 L 558 288 L 558 344 L 610 344", BAD, 1.6, dash="5 4")
d.line(610, 338, 622, 350, BAD, 2.0)
d.line(610, 350, 622, 338, BAD, 2.0)
d.t(566, 332, "2c 차단", 12, BAD, KR, "start", 600)

# 3) 노드
node(28, 216, 168, 88, [
    ("침해된 파드", 14, INK, 600, 34),
    ("namespace: a12 (예시)", 12, MUTED, 400, 58),
])

node(268, 196, 260, 128, [
    ("NetworkPolicy", 14, INK, 600, 28),
    ("default-deny-egress-metadata-server", 11, MUTED, 400, 50),
    ("podSelector: {}", 12, INK, 600, 76),
    ("전체 허용 + 1건 제외", 12, ACC, 600, 102),
], tone=ACC)

node(650, 140, 198, 72, [
    ("클러스터 밖 IPv4", 14, INK, 600, 30),
    ("0.0.0.0/0 (전체 IPv4)", 12, OK, 400, 54),
], tone=OK)

node(650, 224, 198, 72, [
    ("파드 · DNS · 노드", 14, INK, 600, 30),
    ("플러그인 설정에 따름", 12, WARN, 400, 54),
], tone=WARN)

node(650, 308, 198, 72, [
    ("메타데이터 서버", 14, INK, 600, 30),
    ("169.254.169.254/32", 12, BAD, 400, 54),
], tone=BAD)

d.legend(428, [("허용 경로", OK), ("설정에 따라", WARN), ("차단 경로", BAD), ("정책 객체", ACC)])
d.save("02-02.metadata-egress.svg")
