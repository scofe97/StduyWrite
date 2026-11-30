# 02-02 §1 — 네임스페이스의 Pod 에 건 egress 정책 하나가 목적지 셋(클러스터 밖 IPv4·클러스터 안·메타데이터 서버)에 내는 결과.
# 근거 문장: "Pods in the namespace a12 should not be able to reach the metadata endpoints anymore."
#           (NetworkPolicy 의 egress 규칙은 ipBlock 0.0.0.0/0 에서 169.254.169.254/32 를 except 로 뺀다)
#           클러스터 안 대상: "By default, ipBlock rules in NetworkPolicy do not match intra-cluster IPs"
#           (docs.cilium.io 「Kubernetes 네트워크 정책」)
# 타입 스펙: type-architecture — 신뢰 경계(네임스페이스 / 클러스터 밖)와 그 경계를 넘는 연결이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, BAD, OK, WARN, INK, PAPER, PAPER2, RULE, SOFT, KR, MONO


def _kr(txt):
    """한글이 섞인 라벨은 한글 스택으로 — mono 에 넣으면 자간이 벌어진다(스타일 계약 §타이포그래피)."""
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


W, H = 880, 468
d = D(W, H, "CKS STUDY GUIDE · 02-02 §1",
      "egress 정책이 메타데이터 서버를 except 로 뺀다",
      "NAMESPACE a12 의 Pod 에 NetworkPolicy default-deny-egress-metadata-server 하나가 걸리면 "
      "클러스터 밖 IPv4 는 허용되고 169.254.169.254/32 는 except 로 차단된다. "
      "클러스터 안 대상은 네트워크 플러그인 설정에 따라 갈린다.",
      "이 정책 하나만 걸렸을 때이며, 클러스터 안 대상은 플러그인 설정에 따라 갈립니다")


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}08" stroke="{RULE}" '
               f'stroke-width="0.9" stroke-dasharray="5 4"/>')
    lw = len(label) * 7.2 + 16
    d.o.append(f'<rect x="{x + 14}" y="{y - 7}" width="{lw}" height="14" rx="2" fill="{PAPER}"/>')
    d.t(x + 22, y + 4, label, 9, SOFT, MONO, "start")


def node(x, y, w, h, lines, tone=None):
    """lines: [(텍스트, 크기, 색, 굵기)] 위에서 아래로. 첫 줄이 제목."""
    if tone:
        d.tone(x, y, w, h, tone)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0)
    cx = x + w / 2
    ys = {2: (28, 52), 3: (26, 50, 70)}[len(lines)] if h >= 90 else (28, 50)
    for (txt, size, col, wt), dy in zip(lines, ys):
        d.t(cx, y + dy, txt, size, col, _kr(txt), "middle", wt)


# 1) 경계 → 2) 연결선 → 3) 노드 (연결선이 노드 뒤로 들어가도록)
zone(24, 100, 548, 288, "NAMESPACE a12")
zone(628, 100, 236, 288, "DESTINATIONS")

# Pod → NetworkPolicy (egress)
d.arrow([(220, 247), (290, 247)], MUTED, "ar", 1.5)
d.t(255, 238, "egress", 11, MUTED, MONO)

# NetworkPolicy → 클러스터 밖 IPv4 (허용)
d.path("M 550 223 H 576 Q 584 223 584 215 V 167 Q 584 159 592 159 H 656", OK, 1.6, m="ok")
d.t(592, 180, "허용", 12, OK, KR, "start", 600)

# NetworkPolicy → 클러스터 안 대상 (플러그인 설정에 따라)
d.path("M 550 247 H 656", WARN, 1.6, m="warn", dash="2 3")
d.t(592, 238, "조건부", 12, WARN, KR, "start", 600)

# NetworkPolicy → 메타데이터 서버 (차단: 화살촉 대신 ✕)
d.path("M 550 271 H 576 Q 584 271 584 279 V 327 Q 584 335 592 335 H 628", BAD, 1.6, dash="5 4")
d.line(630, 329, 642, 341, BAD, 1.8)
d.line(630, 341, 642, 329, BAD, 1.8)
d.t(592, 318, "차단", 12, BAD, KR, "start", 600)

node(40, 199, 180, 96, [("침해된 Pod", 13, INK, 600), ("podSelector: {}", 11, MUTED, 400)])
node(290, 199, 260, 96, [("NetworkPolicy", 13, INK, 600),
                         ("default-deny-egress-metadata-server", 11, MUTED, 400),
                         ("0.0.0.0/0 except 메타데이터", 11, ACC, 400)], tone=ACC)
node(660, 124, 188, 70, [("클러스터 밖 IPv4", 13, INK, 600), ("0.0.0.0/0 에 포함", 11, MUTED, 400)])
node(660, 212, 188, 70, [("Pod · DNS · 노드", 13, INK, 600), ("플러그인 설정에 따름", 11, WARN, 400)], tone=WARN)
node(660, 300, 188, 70, [("메타데이터 서버", 13, INK, 600), ("169.254.169.254/32", 11, BAD, 400)], tone=BAD)

d.legend(420, [("허용 경로", OK), ("설정에 따라", WARN), ("차단 경로", BAD), ("정책 객체", ACC)])
d.save("02-02.metadata-egress.svg")
