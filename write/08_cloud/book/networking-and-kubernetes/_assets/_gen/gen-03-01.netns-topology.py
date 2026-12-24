# 03-01.netns-topology — 책의 L2 브리지 예제 vs docker0 기본·조건부 CNI 브리지 구조 대조
# 본문 요구: root netns 존과 net1/컨테이너 netns 존 경계에 veth–브리지–물리 NIC·IP·기본 경로를 배치하고,
#           트랙 A(책 L2 브리지 예제: enp0s8 편입, 서브넷 밖 목적지는 같은 서브넷 게이트웨이 .100 또는 br0 IP 가 L3 라우팅)와
#           트랙 B(docker0 기본 · isGateway/ipMasq 켠 CNI bridge: 브리지 게이트웨이 172.17.0.1/16 +
#           커널 계층 L3 라우팅·NAT(MASQUERADE) → 호스트 물리 NIC eth0)를 상하 트랙으로 대조한다.
# 타입 스펙: type-architecture.md — 실행·네트워크 경계 존(net1/컨테이너 netns vs root netns vs 외부 라우터)과
#           직각 번호 화살표(A1~A3 vs B1~B3, veth 쌍 양방향 표기)로 대조한다.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 688
d = D(W, H, "ARCHITECTURE · L2 BRIDGE VS DOCKER0 NAT",
      "배선 구조 — 책의 L2 브리지 예제와 docker0·CNI 브리지 대조",
      "시작: 컨테이너 패킷 송신. 트랙 A 는 enp0s8 을 br0 에 편입하는 L2 브리지 예제이며 서브넷 밖 목적지는 같은 서브넷 게이트웨이 .100(외부 라우터 또는 br0 IP)으로 L2 전달 뒤 L3 라우팅한다. "
      "트랙 B 는 docker0(172.17.0.1/16)과 조건부 CNI bridge 가 커널 L3 라우팅·NAT(MASQUERADE)를 거쳐 호스트 물리 NIC eth0 로 송출하는 구조다.",
      lead="시작: 컨테이너 패킷 송신 — L2 브리지·게이트웨이 .100(A) vs docker0 게이트웨이·커널 L3 라우팅·NAT(B)")

# 양방향 veth 쌍 표기용 시작 화살촉 마커 추가 (기존 <defs> 안쪽 끝)
defs_end = d.o.index("</defs>")
d.o.insert(
    defs_end,
    f'<marker id="info-rev" viewBox="0 0 8 8" refX="1" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">'
    f'<path d="M8 0 L0 4 L8 8 z" fill="{INFO}"/></marker>'
)

BOX_H = 108

def draw_zone(x, y, w, h, label, col):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{col}06" stroke="{col}" stroke-width="1.2" stroke-dasharray="6 5"/>'
    )
    d.t(x + 12, y + 22, label, 13, col, KR, "start", 600)

def draw_node(x, y, w, h, title, sub1, sub2, col=None, focal=False, dashed=False):
    cx = x + w // 2
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}14" stroke="{ACC}" stroke-width="1.5"/>'
        )
        tc = ACC
    elif dashed:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{PAPER2}" stroke="{col or RULE}" stroke-width="1.2" stroke-dasharray="5 4"/>'
        )
        tc = col or INK
    else:
        d.box(x, y, w, h, PAPER2, col or RULE, 1.1, 6)
        tc = col or INK
    t_mono = all(ord(ch) < 128 for ch in title)
    d.t(cx, y + 28, ddx.fit(title, 13, w - 12, title), 13, tc, MONO if t_mono else KR, "middle", 600)
    s1_mono = all(ord(ch) < 128 or ch in "·/." for ch in sub1)
    s1_sz = 11 if (s1_mono and len(sub1) >= 14) else (11.5 if s1_mono else 13)
    d.t(cx, y + 58, ddx.fit(sub1, s1_sz, w - 12, sub1),
        s1_sz, INK if focal else MUTED, MONO if s1_mono else KR)
    s2_mono = all(ord(ch) < 128 or ch in "·/." for ch in sub2)
    s2_sz = 11 if (s2_mono and len(sub2) >= 18) else (11.5 if s2_mono else 13)
    d.t(cx, y + 86, ddx.fit(sub2, s2_sz, w - 12, sub2),
        s2_sz, col or SOFT, MONO if s2_mono else KR)

def draw_bi_arrow(x1, x2, y, col, mk_start, mk_end):
    d.o.append(
        f'<path d="M {x1} {y} L {x2} {y}" fill="none" stroke="{col}" stroke-width="1.5" '
        f'marker-start="url(#{mk_start})" marker-end="url(#{mk_end})"/>'
    )

# 공통 좌측 존 (4px 그리드)
LZ_X, LZ_W = 36, 188      # x=36..224
B0_X, B0_W = 44, 172      # x=44..216
RZ_X = 284                # 존 간격: 224..284 (60px, 중심 254)

# ── 트랙 A: 책의 L2 브리지 예제 (물리 NIC 편입 + 같은 서브넷 게이트웨이 .100) ──
YA, BHA = 104, 256
ddx.band(d, YA, YA + BHA, "A 책 L2 브리지 예제 · 물리 NIC 편입 · 게이트웨이 .100")

ZYA, ZHA = YA + 36, 176
draw_zone(LZ_X, ZYA, LZ_W, ZHA, "net1 (컨테이너 netns)", INFO)
draw_zone(RZ_X, ZYA, 412, ZHA, "root netns (호스트 · L2 브리지)", WARN)  # 284..696

NYA = ZYA + 44
CYA = NYA + BOX_H // 2

# 트랙 A 박스 좌표 (4px 배수)
A1_X, A1_W = 292, 96      # 292..388
A2_X, A2_W = 432, 124     # 432..556
A3_X, A3_W = 600, 88      # 600..688
A4_X, A4_W = 792, 164     # 792..956 (root netns 바깥 같은 서브넷 게이트웨이 라우터)

# 트랙 A 화살표 (노드보다 먼저 그림)
draw_bi_arrow(B0_X + B0_W + 6, A1_X - 6, CYA, INFO, "info-rev", "info")
d.t(254, CYA - 14, "A1", 13, INFO, MONO, "middle", 600)
d.t(254, CYA + 24, "veth 쌍", 13, INFO, KR, "middle")

d.path(f"M {A1_X + A1_W + 4} {CYA} L {A2_X - 6} {CYA}", MUTED, 1.5, m="ar")
d.t((A1_X + A1_W + A2_X) // 2, CYA - 14, "A2", 13, MUTED, MONO, "middle", 600)

d.path(f"M {A2_X + A2_W + 4} {CYA} L {A3_X - 6} {CYA}", WARN, 1.5, m="warn")
d.t((A2_X + A2_W + A3_X) // 2, CYA - 14, "A3", 13, WARN, MONO, "middle", 600)
d.t((A2_X + A2_W + A3_X) // 2, CYA + 24, "L2", 12, WARN, MONO, "middle", 600)

d.path(f"M {A3_X + A3_W + 4} {CYA} L {A4_X - 6} {CYA}", WARN, 1.5, m="warn", dash="5 4")
d.t(744, CYA - 14, "L2", 12, WARN, MONO, "middle", 600)
d.t(744, CYA + 24, "게이트웨이로", 13, WARN, KR, "middle")

# 트랙 A 5노드
draw_node(B0_X, NYA, B0_W, BOX_H, "veth1 (net1)", "192.168.1.101/24", "default via .100", INFO)
draw_node(A1_X, NYA, A1_W, BOX_H, "veth0", "master br0", "호스트 쪽 끝", INFO)
draw_node(A2_X, NYA, A2_W, BOX_H, "br0 (L2 브리지)", "물리 NIC 편입", "L2 전달·IP 선택", WARN)
draw_node(A3_X, NYA, A3_W, BOX_H, "enp0s8", "물리 NIC", "master br0", WARN)
draw_node(A4_X, NYA, A4_W, BOX_H, "외부 라우터", "192.168.1.100", "같은 서브넷 게이트웨이", WARN, dashed=True)

d.t(620, YA + BHA - 16, "서브넷 밖 목적지 → .100(외부 라우터·br0 IP)에 넘겨 L3 라우팅", 13, WARN, KR, "middle")

# ── 트랙 B: docker0 기본 · isGateway·ipMasq 켠 CNI bridge ─────────────────────
YB, BHB = 376, 232
ddx.band(d, YB, YB + BHB, "B docker0 기본 · 조건부 CNI bridge · L3 라우팅·NAT")

ZYB, ZHB = YB + 36, 176
draw_zone(LZ_X, ZYB, LZ_W, ZHB, "컨테이너 netns", INFO)
draw_zone(RZ_X, ZYB, 672, ZHB, "root netns (호스트 · 커널 L3 라우팅 + NAT)", OK)  # 284..956

NYB = ZYB + 44
CYB = NYB + BOX_H // 2

# 트랙 B 박스 좌표 (4px 배수)
B1_X, B1_W = 292, 112     # 292..404
B2_X, B2_W = 452, 164     # 452..616 (docker0 focal)
B3_X, B3_W = 764, 180     # 764..944 (호스트 물리 NIC eth0, B2→B3 간격 148px = 커널 L3·NAT 구간)

# 트랙 B 화살표 (노드보다 먼저 그림)
draw_bi_arrow(B0_X + B0_W + 6, B1_X - 6, CYB, INFO, "info-rev", "info")
d.t(254, CYB - 14, "B1", 13, INFO, MONO, "middle", 600)
d.t(254, CYB + 24, "veth 쌍", 13, INFO, KR, "middle")

d.path(f"M {B1_X + B1_W + 4} {CYB} L {B2_X - 6} {CYB}", ACC, 1.5, m="acc")
d.t((B1_X + B1_W + B2_X) // 2, CYB - 14, "B2", 13, ACC, MONO, "middle", 600)

# B3: 커널 계층 L3 라우팅 · NAT(MASQUERADE) — 호스트 eth0 박스 밖 화살표 구간에 배치
B3_MID = (B2_X + B2_W + B3_X) // 2  # 690
d.path(f"M {B2_X + B2_W + 6} {CYB} L {B3_X - 8} {CYB}", OK, 1.6, m="ok")
d.t(B3_MID, CYB - 14, "B3 · 커널 L3 라우팅", 13, OK, KR, "middle", 600)
d.t(B3_MID, CYB + 22, "NAT(MASQUERADE)", 11.5, OK, MONO, "middle", 600)
d.t(B3_MID, CYB + 42, "ip_forward=1", 11, MUTED, MONO, "middle")

# 트랙 B 4노드
draw_node(B0_X, NYB, B0_W, BOX_H, "컨테이너 eth0", "172.17.0.2/16", "default via 172.17.0.1", INFO)
draw_node(B1_X, NYB, B1_W, BOX_H, "vethX", "master docker0", "호스트 쪽 끝", INFO)
draw_node(B2_X, NYB, B2_W, BOX_H, "docker0 (게이트웨이)", "172.17.0.1/16", "NIC 미편입", ACC, focal=True)
draw_node(B3_X, NYB, B3_W, BOX_H, "호스트 eth0", "물리 NIC", "외부 망 송출", OK)

d.legend(628, [
    ("네임스페이스 · veth", INFO),
    ("L2 브리지 · 게이트웨이 .100", WARN),
    ("게이트웨이 (focal)", ACC),
    ("L3 라우팅·NAT", OK),
])
d.save("03-01.netns-topology.svg")
print("ok netns-topology")
