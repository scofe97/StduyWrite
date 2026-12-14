# 사실 출처: BIND 9 ARM, macOS resolver(5), systemd-resolved, Kubernetes Customizing DNS Service
# 타입 스펙: type-architecture
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 448
d = D(
    W, H,
    "SPLIT DNS ROUTING",
    "개발자 PC 와 클러스터 Pod 의 Split DNS 질의 경로",
    "개발자 PC 의 로컬 스텁 리졸버와 클러스터의 CoreDNS 가 사내 도메인은 bind9 로, 외부 도메인은 상위 DNS 로 분기해 전달한다.",
    "사내 도메인(*.example.internal)은 bind9 로, 외부 도메인은 상위 DNS 로 분기",
)

# Column coordinates (all multiples of 4)
C1_X, C1_W = 24, 176
C2_X, C2_W = 272, 212
C3_X, C3_W = 684, 252

TOP_Y, BOX_H = 112, 88
BOT_Y = 260

MID_EXT = 564
MID_INT = 604

# Arrows drawn before boxes for clean z-order
# 1. PC -> Local stub resolver
d.arrow([(C1_X + C1_W, TOP_Y + 44), (C2_X - 4, TOP_Y + 44)], MUTED, "ar")
d.t((C1_X + C1_W + C2_X) // 2, TOP_Y + 32, "질의", 13, MUTED)

# 2. Pod -> CoreDNS
d.arrow([(C1_X + C1_W, BOT_Y + 44), (C2_X - 4, BOT_Y + 44)], MUTED, "ar")
d.t((C1_X + C1_W + C2_X) // 2, BOT_Y + 32, "질의", 13, MUTED)

# 3. Local stub -> bind9 (internal domain, straight)
d.arrow([(C2_X + C2_W, TOP_Y + 28), (C3_X - 4, TOP_Y + 28)], ACC, "acc", sw=1.6)
d.t((C2_X + C2_W + C3_X) // 2, TOP_Y + 16, "*.example.internal", 12, ACC, MONO)

# 4. CoreDNS -> bind9 (internal domain, orthogonal up)
d.arrow([
    (C2_X + C2_W, BOT_Y + 24),
    (MID_INT, BOT_Y + 24),
    (MID_INT, TOP_Y + 68),
    (C3_X - 4, TOP_Y + 68),
], ACC, "acc", sw=1.6)
d.t(MID_INT + 10, 232, "stub domain", 11, ACC, MONO, "start")

# 5. Local stub -> Upstream DNS (external domain, orthogonal down)
d.arrow([
    (C2_X + C2_W, TOP_Y + 68),
    (MID_EXT, TOP_Y + 68),
    (MID_EXT, BOT_Y + 48),
    (C3_X - 4, BOT_Y + 48),
], OK, "ok", sw=1.5)
d.t(MID_EXT - 10, 232, "외부 도메인", 13, OK, KR, "end")

# 6. CoreDNS -> Upstream DNS (external domain, straight)
d.arrow([(C2_X + C2_W, BOT_Y + 72), (C3_X - 4, BOT_Y + 72)], OK, "ok", sw=1.5)
d.t((C2_X + C2_W + C3_X) // 2, BOT_Y + 92, "forward .", 11, OK, MONO)

# 7. bind9 -> Upstream DNS (forwarders fallback, dashed vertical)
d.arrow([(C3_X + C3_W // 2, TOP_Y + BOX_H), (C3_X + C3_W // 2, BOT_Y - 4)], INFO, "info", sw=1.2, dash="4 3")
d.t(C3_X + C3_W // 2 + 12, (TOP_Y + BOX_H + BOT_Y) // 2 + 4, "forwarders", 11, INFO, MONO, "start")

# Boxes
# Column 1: Clients
d.box(C1_X, TOP_Y, C1_W, BOX_H, PAPER2, RULE, 1.0)
d.t(C1_X + C1_W // 2, TOP_Y + 32, "개발자 PC", 14, INK, KR, "middle", 600)
d.t(C1_X + C1_W // 2, TOP_Y + 54, "macOS · Linux", 12, MUTED, MONO)
d.t(C1_X + C1_W // 2, TOP_Y + 74, "사내망 · VPN", 13, MUTED)

d.box(C1_X, BOT_Y, C1_W, BOX_H, PAPER2, RULE, 1.0)
d.t(C1_X + C1_W // 2, BOT_Y + 32, "클러스터 Pod", 14, INK, KR, "middle", 600)
d.t(C1_X + C1_W // 2, BOT_Y + 54, "ClusterFirst", 12, MUTED, MONO)
d.t(C1_X + C1_W // 2, BOT_Y + 74, "/etc/resolv.conf", 11, MUTED, MONO)

# Column 2: Split DNS Routers
d.box(C2_X, TOP_Y, C2_W, BOX_H, PAPER2, RULE, 1.0)
d.t(C2_X + C2_W // 2, TOP_Y + 32, "로컬 스텁 리졸버", 14, INK, KR, "middle", 600)
d.t(C2_X + C2_W // 2, TOP_Y + 54, "/etc/resolver/", 12, MUTED, MONO)
d.t(C2_X + C2_W // 2, TOP_Y + 74, "systemd-resolved", 12, MUTED, MONO)

d.box(C2_X, BOT_Y, C2_W, BOX_H, PAPER2, RULE, 1.0)
d.t(C2_X + C2_W // 2, BOT_Y + 32, "CoreDNS", 14, INK, KR, "middle", 600)
d.t(C2_X + C2_W // 2, BOT_Y + 54, "example.internal:53", 11, MUTED, MONO)
d.t(C2_X + C2_W // 2, BOT_Y + 74, "cluster.local · .:53", 11, MUTED, MONO)

# Column 3: Targets (bind9 = focal ACC, Upstream = OK)
d.tone(C3_X, TOP_Y, C3_W, BOX_H, ACC, r=6, op="12", sw=1.4)
d.t(C3_X + C3_W // 2, TOP_Y + 30, "사내 bind9", 14, INK, KR, "middle", 600)
d.t(C3_X + C3_W // 2, TOP_Y + 52, "10.0.0.53:53", 12, ACC, MONO)
d.t(C3_X + C3_W // 2, TOP_Y + 74, "A · *.apps → 10.0.0.10", 11, MUTED, MONO)

d.tone(C3_X, BOT_Y, C3_W, BOX_H, OK, r=6, op="12", sw=1.2)
d.t(C3_X + C3_W // 2, BOT_Y + 30, "상위 · 공용 DNS", 14, INK, KR, "middle", 600)
d.t(C3_X + C3_W // 2, BOT_Y + 54, "ISP · 사내 재귀", 13, MUTED)
d.t(C3_X + C3_W // 2, BOT_Y + 74, "github.com 등", 13, MUTED)

d.legend(392, [
    ("사내 도메인", ACC),
    ("외부 도메인", OK),
    ("bind9 forwarders", INFO),
])

d.save("02-01.split-dns-routing.svg")
