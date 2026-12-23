# 04-02.cilium-hybrid-migration — 기존 CNI 에서 하이브리드 병존을 거쳐 Cilium 으로 전환하는 구조 증감
# 본문 요구: "기존 CNI 와 다른 IP 대역·캡슐화 포트로 Cilium 을 함께 올려(Cluster Pool IPAM 필수), 노드를 하나씩 cordon → 이전 → 재부팅(drain 권장) …
#           BGP·기존 NetworkPolicy·IP 패밀리 변경·chained 미검증, 이전 중 정책 강제 꺼짐 … Operator·Agent·CNI·신규 설치 cilium-envoy 포함"
# 타입 스펙: type-architecture-delta — Before(기존 CNI) · Changes(하이브리드 병존·전환 원장) · After(Cilium 완료) 3패널을
#           전역 좌표(transform 미사용)로 동기화 대조한다. focal 은 하이브리드 이중 오버레이(신 CIDR·별도 포트·Cluster Pool IPAM).
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, PAPER2, KR, MONO

W, H = 1000, 660
d = D(W, H, "ARCHITECTURE DELTA · CILIUM HYBRID MIGRATION",
      "기존 CNI 에서 Cilium 으로의 하이브리드 이전 구조 비교",
      "기존 CNI(구 CIDR·구 포트)에서 신 CIDR·별도 포트(Cluster Pool IPAM 필수)의 하이브리드 병존을 거쳐 노드별 cordon·이전·재부팅(drain 권장)으로 "
      "Cilium(Operator·Agent·CNI·cilium-envoy)으로 전환하는 구조 증감이다. 이전 중에는 정책 강제가 꺼지며 BGP·기존 정책 제공자·IP 패밀리 변경·chained 는 미검증이다.",
      lead="같은 클러스터 안에서 이중 오버레이로 통신을 유지하며 노드 단위로 Cilium 으로 갈아 끼운다")

# 3패널 좌표 (좌 296 · 중 336 · 우 296 · 간격 16 · 좌우 여백 20 → 20+296+16+336+16+296+20 = 1000)
LX, PW = 20, 296
MX, MW = 332, 336
RX = 684

HDR_Y, HDR_H = 96, 36
BODY_Y, BODY_H = 140, 452

# 상단 3패널 헤더
for px, pw, title, col in (
    (LX, PW, "BEFORE · 기존 CNI", BAD),
    (MX, MW, "CHANGES · 하이브리드 이전", INK),
    (RX, PW, "AFTER · Cilium 완료", OK),
):
    d.box(px, HDR_Y, pw, HDR_H, PAPER2, RULE, 1.0, 6)
    d.t(px + pw // 2, HDR_Y + 23, ddx.fit(title, 13, pw - 12, title), 13, col, KR, "middle", 600)

# 3패널 외곽 프레임
for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, BODY_Y, pw, BODY_H, "#ffffff04", RULE, 1.0, 8)

# 동기화 Tier Y 좌표
Y1, H1 = 156, 84   # Tier 1: 클러스터 제어/관리
Y2, H2 = 276, 156  # Tier 2: 워커 노드 데이터플레인
Y3, H3 = 468, 108  # Tier 3: 정책 · 서비스 프록시
IN_W = PW - 24     # 272

# 화살표 (노드보다 먼저 그림, 수직 직각)
bx_mid = LX + PW // 2
ax_mid = RX + PW // 2
d.arrow([(bx_mid, Y1 + H1), (bx_mid, Y2 - 4)], BAD, "bad", 1.4, "5 4")
d.arrow([(bx_mid, Y2 + H2), (bx_mid, Y3 - 4)], MUTED, "ar", 1.4)
d.arrow([(ax_mid, Y1 + H1), (ax_mid, Y2 - 4)], OK, "ok", 1.5)
d.arrow([(ax_mid, Y2 + H2), (ax_mid, Y3 - 4)], OK, "ok", 1.5)

# ── BEFORE 패널 ────────────────────────────────────────────────────────────
d.o.append(
    f'<rect x="{LX+12}" y="{Y1}" width="{IN_W}" height="{H1}" rx="6" '
    f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.2" stroke-dasharray="5 4"/>'
)
d.t(bx_mid, Y1 + 30, "− 기존 CNI", 13, BAD, KR, "middle", 600)
d.t(bx_mid, Y1 + 56, "구 CIDR · 구 포트", 13, MUTED, KR, "middle")

d.box(LX + 12, Y2, IN_W, H2, PAPER2, RULE, 1.0, 6)
d.t(bx_mid, Y2 + 28, "워커 노드 (구 망)", 13, INK, KR, "middle", 600)
d.o.append(
    f'<rect x="{LX+24}" y="{Y2+44}" width="{IN_W-24}" height="44" rx="5" '
    f'fill="{BAD}10" stroke="{BAD}" stroke-width="1.1" stroke-dasharray="4 4"/>'
)
d.t(bx_mid, Y2 + 71, "− 기존 에이전트·플러그인", 13, BAD, KR, "middle", 600)
d.box(LX + 24, Y2 + 100, IN_W - 24, 42, PAPER2, RULE, 0.9, 5)
d.t(bx_mid, Y2 + 126, "구 CIDR Pod", 13, MUTED, KR, "middle")

d.box(LX + 12, Y3, IN_W, H3, PAPER2, RULE, 1.0, 6)
d.t(bx_mid, Y3 + 32, "정책 · 프록시", 13, INK, KR, "middle", 600)
d.t(bx_mid, Y3 + 58, "기존 CNI 정책", 13, MUTED, KR, "middle")
d.t(bx_mid, Y3 + 80, "kube-proxy (iptables)", 12, SOFT, MONO, "middle")

# ── AFTER 패널 ─────────────────────────────────────────────────────────────
d.tone(RX + 12, Y1, IN_W, H1, OK, 6, "12", 1.2)
d.t(ax_mid, Y1 + 30, "+ Cilium Operator", 13, OK, KR, "middle", 600)
d.t(ax_mid, Y1 + 56, "클러스터 1회 관리", 13, MUTED, KR, "middle")

d.tone(RX + 12, Y2, IN_W, H2, OK, 6, "0A", 1.2)
d.t(ax_mid, Y2 + 28, "워커 노드 (신 CIDR)", 13, OK, KR, "middle", 600)
d.tone(RX + 24, Y2 + 44, IN_W - 24, 44, OK, 5, "14", 1.1)
d.t(ax_mid, Y2 + 71, "+ agent · cilium-cni", 12, OK, MONO, "middle", 600)
d.box(RX + 24, Y2 + 100, IN_W - 24, 42, PAPER2, OK, 1.0, 5)
d.t(ax_mid, Y2 + 126, "+ cilium-envoy (L7)", 13, INK, KR, "middle", 600)

d.tone(RX + 12, Y3, IN_W, H3, OK, 6, "12", 1.2)
d.t(ax_mid, Y3 + 32, "Δ L3·L4 eBPF · L7 Envoy", 13, OK, KR, "middle", 600)
d.t(ax_mid, Y3 + 58, "정책 재활성 · dbg 점검", 13, MUTED, KR, "middle")
d.t(ax_mid, Y3 + 80, "kubeProxyReplacement=false", 11, SOFT, MONO, "middle")

# ── CENTER 패널: 변화 원장 ──────────────────────────────────────────────────
CX = MX + 12
CW = MW - 24     # 312
CM = CX + CW // 2

ENTRIES = [
    ("ADDED · 이중 오버레이", "신 CIDR · 별도 포트 · Cluster Pool", ("IPAM 필수 · 양쪽 통신 유지",), ACC, 156, 92, True),
    ("CHANGED · 순차 전환", "노드별 cordon → 이전 → 재부팅", ("drain 권장(생략 시 단절)",), WARN, 260, 92, False),
    ("ADDED · Cilium 부품", "Operator · Agent · CNI · dbg", ("신규 설치 시 cilium-envoy",), OK, 364, 92, False),
    ("REMOVED · 이전 중 정책", "이전 완료 전 정책 강제 중지", ("미검증: BGP · IP 패밀리 변경", "· chained · 기존 정책 제공자"), BAD, 468, 108, False),
]

for head, sub1, sub2_lines, col, ey, eh, focal in ENTRIES:
    d.tone(CX, ey, CW, eh, col, 6, "1A" if focal else "10", 1.6 if focal else 1.1)
    if len(sub2_lines) == 1:
        d.t(CM, ey + 25, ddx.fit(head, 13, CW - 14, head), 13, col, KR, "middle", 600)
        d.t(CM, ey + 51, ddx.fit(sub1, 13, CW - 14, sub1), 13, INK, KR, "middle")
        d.t(CM, ey + 75, ddx.fit(sub2_lines[0], 13, CW - 14, sub2_lines[0]), 13, MUTED, KR, "middle")
    else:
        d.t(CM, ey + 24, ddx.fit(head, 13, CW - 14, head), 13, col, KR, "middle", 600)
        d.t(CM, ey + 47, ddx.fit(sub1, 13, CW - 14, sub1), 13, INK, KR, "middle")
        d.t(CM, ey + 72, ddx.fit(sub2_lines[0], 13, CW - 14, sub2_lines[0]), 13, MUTED, KR, "middle")
        d.t(CM, ey + 94, ddx.fit(sub2_lines[1], 13, CW - 14, sub2_lines[1]), 13, MUTED, KR, "middle")

d.legend(608, [("기존 제거 · 제약", BAD), ("이중 오버레이 (focal)", ACC), ("노드 순차 전환", WARN), ("Cilium 전환 완료", OK)])
d.save("04-02.cilium-hybrid-migration.svg")
print("ok cilium-hybrid-migration")
