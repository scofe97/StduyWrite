# 03-01.netns-topology — 책의 L2 브리지 예제 vs docker0 기본·조건부 CNI 브리지 구조 대조
# 본문 요구: root netns 존과 net1 존 경계에 veth0–veth1–br0–호스트 NIC·IP·기본 경로를 배치하고,
#           책의 L2 브리지 예제(물리 NIC 편입, 서브넷 밖은 .100 게이트웨이 L3 라우팅 필요)와
#           docker0 기본 구성·isGateway/ipMasq 켠 CNI bridge(브리지 IP + L3 라우팅·NAT)를 상하 트랙으로 대조한다.
# 타입 스펙: type-architecture.md — 실행·네트워크 경계 존(net1/컨테이너 netns vs root netns)과 직각 번호 화살표(A1~A3 vs B1~B3)로 대조.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 668
d = D(W, H, "ARCHITECTURE · L2 BRIDGE VS DOCKER0 NAT",
      "배선 구조 — 책의 L2 브리지 예제와 docker0·CNI 브리지 대조",
      "트랙 A 는 물리 NIC(enp0s8)를 br0 에 편입하는 L2 예제(서브넷 밖은 .100 게이트웨이 L3 라우팅 필요), "
      "트랙 B 는 docker0 기본 구성과 isGateway·ipMasq 를 켠 CNI bridge 의 L3 라우팅·NAT(MASQUERADE) 구조다.",
      lead="같은 서브넷 L2 전달(A) vs L3 라우팅·NAT(B) — 트랙 A 의 서브넷 밖 송신은 .100 게이트웨이가 맡는다")

# 공통 가로 그리드 (4px 배수)
# 좌측 netns 존: x=36..264 (w=228) / 존 간격: 84px (x=264..348) / 우측 root netns 존: x=348..964 (w=616)
LEFT_ZONE_X, LEFT_ZONE_W = 36, 228
RIGHT_ZONE_X, RIGHT_ZONE_W = 348, 616
B0_X, B0_W = 48, 204        # x=48..252 (center 150)
B1_X, B1_W = 364, 160       # x=364..524 (center 444)
B2_X, B2_W = 576, 160       # x=576..736 (center 656)
B3_X, B3_W = 788, 160       # x=788..948 (center 868)
BOX_H = 108

def draw_zone(x, y, w, h, label, col):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{col}06" stroke="{col}" stroke-width="1.2" stroke-dasharray="6 5"/>'
    )
    d.t(x + 14, y + 22, label, 13, col, KR, "start", 600)

def draw_node(x, y, w, h, title, sub1, sub2, col=None, focal=False):
    cx = x + w // 2
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}14" stroke="{ACC}" stroke-width="1.5"/>'
        )
        tc = ACC
    else:
        d.box(x, y, w, h, PAPER2, col or RULE, 1.1, 6)
        tc = col or INK
    d.t(cx, y + 28, ddx.fit(title, 13, w - 12, title), 13, tc, KR, "middle", 600)
    s1_mono = all(ord(ch) < 128 or ch in "·/." for ch in sub1)
    d.t(cx, y + 58, ddx.fit(sub1, 11.5 if s1_mono else 13, w - 12, sub1),
        11.5 if s1_mono else 13, INK if focal else MUTED, MONO if s1_mono else KR)
    s2_mono = all(ord(ch) < 128 or ch in "·/." for ch in sub2)
    d.t(cx, y + 86, ddx.fit(sub2, 11.5 if s2_mono else 13, w - 12, sub2),
        11.5 if s2_mono else 13, col or SOFT, MONO if s2_mono else KR)

def draw_track(band_y, band_label, left_zone_lab, right_zone_lab, right_zone_col,
               nodes, arrows, note=None):
    bh = 244 if note else 220
    zh = 196 if note else 172
    ddx.band(d, band_y, band_y + bh, band_label)
    zy = band_y + 36
    draw_zone(LEFT_ZONE_X, zy, LEFT_ZONE_W, zh, left_zone_lab, INFO)
    draw_zone(RIGHT_ZONE_X, zy, RIGHT_ZONE_W, zh, right_zone_lab, right_zone_col)

    ny = zy + 44
    cy = ny + BOX_H // 2

    # 화살표 (노드보다 먼저 그림, 직각 수평)
    edges = [
        (B0_X + B0_W + 6, B1_X - 8, 306),
        (B1_X + B1_W + 6, B2_X - 8, 550),
        (B2_X + B2_W + 6, B3_X - 8, 762),
    ]
    for (x1, x2, mx), (num, sub, col, mk) in zip(edges, arrows):
        d.path(f"M {x1} {cy} L {x2} {cy}", col, 1.5, m=mk)
        d.t(mx, cy - 12, num, 13, col, MONO, "middle", 600)
        if sub:
            d.t(mx, cy + 24, sub, 13, col, KR, "middle")

    # 4노드
    xs_ws = [(B0_X, B0_W), (B1_X, B1_W), (B2_X, B2_W), (B3_X, B3_W)]
    for (nx, nw), (t, s1, s2, col, focal) in zip(xs_ws, nodes):
        draw_node(nx, ny, nw, BOX_H, t, s1, s2, col, focal)

    if note:
        d.t(RIGHT_ZONE_X + RIGHT_ZONE_W // 2, zy + zh - 16, note, 13, WARN, KR, "middle")

# ── 트랙 A: 책의 L2 브리지 예제 (물리 NIC 편입) ───────────────────────────────
draw_track(
    104,
    "A 책의 L2 브리지 예제 — 같은 서브넷 L2 전달 (물리 NIC 편입)",
    "net1 (컨테이너 netns)",
    "root netns (호스트 · L2 브리지)",
    WARN,
    [
        ("veth1 (net1)", "192.168.1.101/24", "default via .100", INFO, False),
        ("veth0", "master br0", "호스트 쪽 끝", INFO, False),
        ("br0 (L2 브리지)", "물리 NIC 편입", "L2 전달 · IP 선택", WARN, False),
        ("enp0s8 (물리 NIC)", "master br0", "같은 L2 대역", WARN, False),
    ],
    [
        ("A1", "veth 쌍", INFO, "info"),
        ("A2", None, MUTED, "ar"),
        ("A3", "L2", WARN, "warn"),
    ],
    note="서브넷 밖: .100 소유자(br0 IP 또는 외부 라우터)의 L3 라우팅 필요",
)

# ── 트랙 B: docker0 기본 · isGateway·ipMasq 켠 CNI bridge ─────────────────────
draw_track(
    368,
    "B docker0 기본 · isGateway·ipMasq 켠 CNI bridge — L3 라우팅·NAT",
    "컨테이너 netns",
    "root netns (호스트 · L3 라우팅 + NAT)",
    OK,
    [
        ("eth0 (컨테이너)", "172.17.0.2/16", "default via .0.1", INFO, False),
        ("vethX", "master docker0", "호스트 쪽 끝", INFO, False),
        ("docker0 (게이트웨이)", "172.17.0.1/16", "NIC 미편입", ACC, True),
        ("eth0 (물리 NIC)", "L3 라우팅", "NAT(MASQUERADE)", OK, False),
    ],
    [
        ("B1", "veth 쌍", INFO, "info"),
        ("B2", None, ACC, "acc"),
        ("B3", None, OK, "ok"),
    ],
)

d.legend(612, [
    ("네임스페이스 · veth", INFO),
    ("책 예제 (NIC 편입)", WARN),
    ("브리지 게이트웨이 (focal)", ACC),
    ("L3 라우팅·NAT (조건부)", OK),
])
d.save("03-01.netns-topology.svg")
print("ok netns-topology")
