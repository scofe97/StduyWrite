# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""사이드카 파드의 가로채기 전체 지도 — 인바운드(PREROUTING)·아웃바운드(OUTPUT) 두 길과 Envoy 리스너.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
좌표는 모두 4의 배수다. 가로 두 줄(인바운드·아웃바운드)로 펴서 화살표를 전부 직각으로 둔다.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 500

d = D(
    W, H,
    "SIDECAR INTERCEPTION · NAT TABLE MAP",
    "사이드카 파드의 두 가로채기 길 — 인바운드 15006 · 아웃바운드 15001",
    "바깥에서 들어오는 패킷은 PREROUTING 에서 ISTIO_INBOUND 를 거쳐 Envoy 15006 으로, "
    "앱이 내보내는 패킷은 OUTPUT 에서 ISTIO_OUTPUT 을 거쳐 Envoy 15001 로 가고, 각 체인의 RETURN 으로 빠지는 예외가 있다",
    lead="두 길 모두 파드 네트워크 네임스페이스 안의 nat 테이블 체인이 목적지 포트를 Envoy 리스너로 바꿉니다",
)


def node(x, y, w, h, name, sub, c, mono=True, tone=False, focal=False):
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.4"/>'
        )
    elif tone:
        d.tone(x, y, w, h, c, 6, "14", 1.2)
    else:
        d.box(x, y, w, h, PAPER2, c, 1.0, 6)
    d.t(x + w // 2, y + 20, name, 12 if mono else 13, ACC if focal else INK, MONO if mono else KR, "middle", 600)
    d.t(x + w // 2, y + 38, sub, 12, MUTED, KR, "middle")


ROW_A, ROW_B, NH = 132, 300, 48

# ── 파드 네트워크 네임스페이스 구역 ──
Z_X, Z_Y, Z_W, Z_H = 140, 96, 844, 316
d.o.append(
    f'<rect x="{Z_X}" y="{Z_Y}" width="{Z_W}" height="{Z_H}" rx="8" '
    f'fill="none" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="5 4"/>'
)
d.o.append(f'<rect x="{Z_X + 16}" y="{Z_Y - 8}" width="196" height="18" rx="2" fill="{PAPER}"/>')
d.t(Z_X + 16 + 98, Z_Y + 5, "파드 네트워크 네임스페이스", 12, MUTED, KR, "middle")

# ── Envoy 구역 ──
E_X, E_Y, E_W, E_H = 804, 108, 176, 292
d.tone(E_X, E_Y, E_W, E_H, OK, 8, "0F", 1.0)
d.t(E_X + E_W // 2, 244, "istio-proxy", 12, OK, MONO, "middle", 600)
d.t(E_X + E_W // 2, 264, "Envoy · UID 1337", 12, MUTED, KR, "middle")

# ── 열 좌표 ──
C0_X, C0_W = 156, 120   # 앱
C1_X, C1_W = 296, 112   # 훅
C2_X, C2_W = 436, 152   # 첫 체인
C3_X, C3_W = 616, 168   # 둘째 체인
C4_X, C4_W = 820, 144   # Envoy 리스너


def hop(x1, x2, y, c):
    d.arrow([(x1, y), (x2, y)], c, "info" if c == INFO else "ok", 1.4)


# ── 인바운드 줄 ──
d.box(16, ROW_A, 108, NH, PAPER, INFO, 1.0, 6)
d.t(70, ROW_A + 20, "파드 밖", 13, INK, KR, "middle", 600)
d.t(70, ROW_A + 38, "호출자", 12, MUTED, KR, "middle")
node(C1_X, ROW_A, C1_W, NH, "PREROUTING", "TCP 전부", INFO)
node(C2_X, ROW_A, C2_W, NH, "ISTIO_INBOUND", "제외 포트 판정", INFO)
node(C3_X, ROW_A, C3_W, NH, "ISTIO_IN_REDIRECT", "REDIRECT", INFO)
node(C4_X, ROW_A, C4_W, NH, ":15006", "인바운드 리스너", OK, tone=True)
mid_a = ROW_A + NH // 2
hop(124, C1_X, mid_a, INFO)
hop(C1_X + C1_W, C2_X, mid_a, INFO)
hop(C2_X + C2_W, C3_X, mid_a, INFO)
hop(C3_X + C3_W, C4_X, mid_a, INFO)

# 인바운드 예외 칩
d.arrow([(C2_X + C2_W // 2, ROW_A + NH), (C2_X + C2_W // 2, 212)], OK, "ok", 1.2, "4 4")
d.box(C2_X, 216, 340, 32, PAPER, OK, 1.0, 4)
d.t(C2_X + 170, 237, "RETURN · 15008 15090 15021 15020", 12, OK, MONO, "middle")

# ── 아웃바운드 줄 ──
node(C0_X, ROW_B, C0_W, NH, "앱 컨테이너", "UID ≠ 1337", INFO, mono=False)
node(C1_X, ROW_B, C1_W, NH, "OUTPUT", "nat 훅", INFO)
node(C2_X, ROW_B, C2_W, NH, "ISTIO_OUTPUT", "예외 먼저 판정", INFO, focal=True)
node(C3_X, ROW_B, C3_W, NH, "ISTIO_REDIRECT", "REDIRECT", INFO)
node(C4_X, ROW_B, C4_W, NH, ":15001", "아웃바운드 리스너", OK, tone=True)
mid_b = ROW_B + NH // 2
hop(C0_X + C0_W, C1_X, mid_b, INFO)
hop(C1_X + C1_W, C2_X, mid_b, INFO)
hop(C2_X + C2_W, C3_X, mid_b, INFO)
hop(C3_X + C3_W, C4_X, mid_b, INFO)

# 아웃바운드 예외 칩
d.arrow([(C2_X + C2_W // 2, ROW_B + NH), (C2_X + C2_W // 2, 372)], OK, "ok", 1.2, "4 4")
d.box(C2_X, 376, 340, 32, PAPER, OK, 1.0, 4)
d.t(C2_X + 170, 397, "RETURN · UID 1337 · 127.0.0.6 · localhost", 12, OK, MONO, "middle")

d.legend(444, [
    ("iptables 가로채기 경로", INFO),
    ("RETURN 으로 빠지는 예외", OK),
    ("focal · 평가 순서가 곧 동작인 체인", ACC),
])

d.save(pathlib.Path(__file__).parent.parent / "01-01.chapter-overview.svg")
print("생성 완료: 01-01.chapter-overview.svg")
