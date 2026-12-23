# 사실 출처: BIND 9 ARM, macOS resolver(5), systemd-resolved, Kubernetes Customizing DNS Service
# 타입 스펙: type-architecture
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 52


W, H = 960, 464
d = Canvas(
    W,
    H,
    "SPLIT DNS ROUTING",
    "개발자 PC 와 클러스터 Pod 의 Split DNS 질의 경로",
    "개발자 PC 의 로컬 스텁 리졸버와 클러스터의 CoreDNS 가 example.internal 과 하위 도메인은 사내 bind9 로, 외부 도메인은 상위 재귀·공용 DNS 로 분기해 전달한다.",
    "시작: 사내·외부 도메인 질의 — example.internal 은 bind9 로, 나머지는 상위 DNS 로 분기",
)

# Column coordinates (all multiples of 4)
C1_X, C1_W = 24, 168
C2_X, C2_W = 264, 224
C3_X, C3_W = 684, 252

TOP_Y, BOX_H = 104, 104
BOT_Y = 272

MID_EXT = 548
MID_INT = 604

# Arrows drawn before boxes for clean z-order
# 1. PC -> Local stub resolver
d.arrow([(C1_X + C1_W, TOP_Y + 52), (C2_X - 4, TOP_Y + 52)], MUTED, "ar")
d.t((C1_X + C1_W + C2_X) // 2, TOP_Y + 38, "1 질의", 13, MUTED)

# 1. Pod -> CoreDNS
d.arrow([(C1_X + C1_W, BOT_Y + 52), (C2_X - 4, BOT_Y + 52)], MUTED, "ar")
d.t((C1_X + C1_W + C2_X) // 2, BOT_Y + 38, "1 질의", 13, MUTED)

# 2a. Local stub -> bind9 (internal domain, straight)
d.arrow([(C2_X + C2_W, TOP_Y + 28), (C3_X - 4, TOP_Y + 28)], ACC, "acc", sw=1.6)
d.t((C2_X + C2_W + C3_X) // 2, TOP_Y + 14, "2a example.internal · *", 12, ACC, MONO)

# 3a. Local stub -> Upstream DNS (external domain, orthogonal down)
d.arrow([
    (C2_X + C2_W, TOP_Y + 80),
    (MID_EXT, TOP_Y + 80),
    (MID_EXT, BOT_Y + 36),
    (C3_X - 4, BOT_Y + 36),
], OK, "ok", sw=1.5)
d.t(MID_EXT - 12, 244, "3a 외부 도메인", 13, OK, KR, "end")

# Background halo bridge at crossing point (MID_EXT=548, BOT_Y+24=296)
d.line(MID_EXT - 10, BOT_Y + 24, MID_EXT + 10, BOT_Y + 24, PAPER, sw=8.0)

# 2b. CoreDNS -> bind9 (internal domain, orthogonal up over halo bridge)
d.arrow([
    (C2_X + C2_W, BOT_Y + 24),
    (MID_INT, BOT_Y + 24),
    (MID_INT, TOP_Y + 80),
    (C3_X - 4, TOP_Y + 80),
], ACC, "acc", sw=1.6)
d.t(MID_INT + 12, 244, "2b stub domain", 12, ACC, MONO, "start")

# 3b. CoreDNS -> Upstream DNS (external domain, straight)
d.arrow([(C2_X + C2_W, BOT_Y + 76), (C3_X - 4, BOT_Y + 76)], OK, "ok", sw=1.5)
d.t((C2_X + C2_W + C3_X) // 2, BOT_Y + 98, "3b forward .", 12, OK, MONO)

# 4. bind9 -> Upstream DNS (forwarders fallback, dashed vertical)
FWD_X = 760
d.arrow([(FWD_X, TOP_Y + BOX_H), (FWD_X, BOT_Y - 4)], INFO, "info", sw=1.3, dash="4 3")
d.t(FWD_X + 12, 232, "4 forwarders", 12, INFO, MONO, "start")
d.t(FWD_X + 12, 252, "외부 질의 직접 유입 시", 13, INFO, KR, "start")

# Boxes
# Column 1: Clients
d.box(C1_X, TOP_Y, C1_W, BOX_H, PAPER2, RULE, 1.0)
d.t(C1_X + C1_W // 2, TOP_Y + 32, "개발자 PC", 14, INK, KR, "middle", 600)
d.t(C1_X + C1_W // 2, TOP_Y + 58, "macOS · Linux", 12, MUTED, MONO)
d.t(C1_X + C1_W // 2, TOP_Y + 82, "사내망 · VPN", 13, MUTED)

d.box(C1_X, BOT_Y, C1_W, BOX_H, PAPER2, RULE, 1.0)
d.t(C1_X + C1_W // 2, BOT_Y + 32, "클러스터 Pod", 14, INK, KR, "middle", 600)
d.t(C1_X + C1_W // 2, BOT_Y + 58, "ClusterFirst", 12, MUTED, MONO)
d.t(C1_X + C1_W // 2, BOT_Y + 82, "/etc/resolv.conf", 11, MUTED, MONO)

# Column 2: Split DNS Routers
d.box(C2_X, TOP_Y, C2_W, BOX_H, PAPER2, RULE, 1.0)
d.t(C2_X + C2_W // 2, TOP_Y + 32, "로컬 스텁 리졸버", 14, INK, KR, "middle", 600)
d.t(C2_X + C2_W // 2, TOP_Y + 58, "/etc/resolver/", 12, MUTED, MONO)
d.t(C2_X + C2_W // 2, TOP_Y + 82, "systemd-resolved", 12, MUTED, MONO)

d.box(C2_X, BOT_Y, C2_W, BOX_H, PAPER2, RULE, 1.0)
d.t(C2_X + C2_W // 2, BOT_Y + 26, "CoreDNS", 14, INK, KR, "middle", 600)
d.t(C2_X + C2_W // 2, BOT_Y + 50, "example.internal:53", 12, ACC, MONO)
d.t(C2_X + C2_W // 2, BOT_Y + 72, "cluster.local(내부)", 13, MUTED, KR)
d.t(C2_X + C2_W // 2, BOT_Y + 92, ".:53(나머지)", 13, MUTED, KR)

# Column 3: Targets (bind9 = focal ACC, Upstream = OK)
d.tone(C3_X, TOP_Y, C3_W, BOX_H, ACC, r=6, op="12", sw=1.4)
d.t(C3_X + C3_W // 2, TOP_Y + 26, "사내 bind9 (10.0.0.53)", 14, INK, KR, "middle", 600)
d.t(C3_X + C3_W // 2, TOP_Y + 50, "example.internal · api", 12, ACC, MONO)
d.t(C3_X + C3_W // 2, TOP_Y + 72, "*.apps.example.internal", 11, MUTED, MONO)
d.t(C3_X + C3_W // 2, TOP_Y + 92, "→ 10.0.0.10", 12, MUTED, MONO)

d.tone(C3_X, BOT_Y, C3_W, BOX_H, OK, r=6, op="12", sw=1.2)
d.t(C3_X + C3_W // 2, BOT_Y + 32, "상위 · 공용 DNS", 14, INK, KR, "middle", 600)
d.t(C3_X + C3_W // 2, BOT_Y + 58, "사내 재귀 · 공용 DNS", 13, MUTED, KR)
d.t(C3_X + C3_W // 2, BOT_Y + 82, "github.com 등", 13, MUTED, KR)

d.legend(412, [
    ("사내 도메인 (bind9)", ACC),
    ("외부 도메인 (상위 DNS)", OK),
    ("bind9 forwarders", INFO),
])

d.save("02-01.split-dns-routing.svg")
