#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
# 01-07 §2 — Closed-loop(constant-vus, vus=50) vs Open-loop(constant-arrival-rate, 200/s) 요청 스케줄링 대조.
# 본문 근거: 01-07 §2 「Open·Closed 모델 비교」.
# 공식 근거: Grafana k6 Open and Closed Models · Constant Arrival Rate · Arrival-rate VU Allocation.
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 540
assert W <= 1000 and W % 4 == 0 and H % 4 == 0


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def ortho_u_return(x1, y1, x2, y2, mid_y, r=8):
    """아래로 돌아오는 직각 둥근 U자 회귀 경로 (수직 ↓ → 수평 ← → 수직 ↑)."""
    return (
        f"M {x1} {y1} "
        f"V {mid_y - r} "
        f"Q {x1} {mid_y} {x1 - r} {mid_y} "
        f"H {x2 + r} "
        f"Q {x2} {mid_y} {x2} {mid_y - r} "
        f"V {y2}"
    )


def draw_zone(d, x, y, w, h, label, col=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PAPER2}" '
        f'stroke="{RULE}" stroke-width="1.0" stroke-dasharray="5 4"/>'
    )
    d.t(x + 16, y + 22, label, 12, col, MONO, "start", 600)


def draw_node(d, x, y, w, h, title, sub, col=RULE, focal=False):
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        tc = ACC
    elif col == RULE:
        d.box(x, y, w, h, PAPER, RULE, 1.0, 6)
        tc = INK
    else:
        d.tone(x, y, w, h, col, r=6, op="12", sw=1.2)
        tc = col
    t_sz = 14 if has_kr(title) else 13
    s_sz = 13 if has_kr(sub) else 12
    d.t(x + w // 2, y + 28, title, t_sz, tc, KR if has_kr(title) else MONO, "middle", 600)
    d.t(x + w // 2, y + 52, sub, s_sz, INK if focal else MUTED, KR if has_kr(sub) else MONO, "middle")


d = D(
    W,
    H,
    "GITOPS · 01-07 · ARCHITECTURE",
    "Closed-loop vs Open-loop 요청 스케줄링",
    "상단 Closed-loop(constant-vus, vus=50)은 앞 요청이 끝나야 다음 요청을 보내므로 SUT 응답이 500ms로 느려지면 실제 RPS가 100/s로 반토막 나 p99 지연이 왜곡되는 Coordinated Omission이 발생한다. 하단 Open-loop(constant-arrival-rate, 200/s)은 응답 지연과 무관하게 5ms 간격으로 요청을 발행하고 preAllocatedVUs=50, maxVUs=200 풀에서 활성 100 VU를 투입해 큐 대기와 실제 p99를 드러낸다.",
    lead="SUT 응답이 500ms 로 느려질 때 Closed-loop 은 RPS 가 하락하지만 Open-loop 은 200/s 를 유지합니다",
)

# ── 1. 구역 (Zones) — 2개 flat zone, 노드 위 여백 ≥ 16px ───────────────
ZX, ZW = 16, 928
Z1_Y, Z1_H = 100, 176   # 100..276
Z2_Y, Z2_H = 296, 152   # 296..448
draw_zone(d, ZX, Z1_Y, ZW, Z1_H, "CLOSED-LOOP · constant-vus (vus=50)", WARN)
draw_zone(d, ZX, Z2_Y, ZW, Z2_H, "OPEN-LOOP · constant-arrival-rate (200/s)", OK)

# ── 2. 노드 X·Y 좌표 (전부 4의 배수, 동일 stride 236) ──────────────────
BW, BH = 188, 72
GAP = 48
STRIDE = BW + GAP  # 236
XS = [32 + i * STRIDE for i in range(4)]  # [32, 268, 504, 740]

Y1 = 140  # Top zone boxes: y=140..212 (zone label y=122 → 18px gap)
Y2 = 340  # Bottom zone boxes: y=340..412 (zone label y=318 → 22px gap)
CY1 = Y1 + BH // 2  # 176
CY2 = Y2 + BH // 2  # 376

# ── 3. 연결선 (Connectors) — z-order 상 노드보다 먼저 그림 ─────────────
# Top zone: left -> right
d.arrow([(XS[0] + BW, CY1), (XS[1], CY1)], WARN, "warn", 1.4)
d.arrow([(XS[1] + BW, CY1), (XS[2], CY1)], BAD, "bad", 1.4)
d.arrow([(XS[2] + BW, CY1), (XS[3], CY1)], BAD, "bad", 1.4)

# Top zone: closed feedback loop (Box 1 bottom -> Box 0 bottom)
RET_Y = 236  # 24px below box bottom (212)
d.path(
    ortho_u_return(XS[1] + BW // 2, Y1 + BH, XS[0] + BW // 2, Y1 + BH + 2, RET_Y, r=8),
    c=WARN,
    sw=1.3,
    m="warn",
    dash="4 3",
)
d.t((XS[0] + XS[1] + BW) // 2, 260, "응답 완료 후 발행", 13, WARN, KR, "middle", 600)

# Bottom zone: left -> right
d.arrow([(XS[0] + BW, CY2), (XS[1], CY2)], ACC, "acc", 1.6)
d.arrow([(XS[1] + BW, CY2), (XS[2], CY2)], INFO, "info", 1.4)
d.arrow([(XS[2] + BW, CY2), (XS[3], CY2)], OK, "ok", 1.4)

# ── 4. 노드 (Components) ───────────────────────────────────────────────
# Top zone: Closed-loop
draw_node(d, XS[0], Y1, BW, BH, "VU 풀 (vus=50)", "순차 루프 실행", INFO)
draw_node(d, XS[1], Y1, BW, BH, "SUT 지연 500ms", "처리 속도 저하", WARN)
draw_node(d, XS[2], Y1, BW, BH, "RPS 100/s 하락", "50 ÷ 0.5s", BAD)
draw_node(d, XS[3], Y1, BW, BH, "p99 과소평가", "Coordinated Omission", BAD)

# Bottom zone: Open-loop (Focal 1곳: 도착 스케줄러)
draw_node(d, XS[0], Y2, BW, BH, "도착 스케줄러", "200/s · 5ms 간격", ACC, focal=True)
draw_node(d, XS[1], Y2, BW, BH, "VU 풀 확장", "pre=50 · max=200", INFO)
draw_node(d, XS[2], Y2, BW, BH, "SUT 지연 500ms", "활성 100 VU · 큐 누적", WARN)
draw_node(d, XS[3], Y2, BW, BH, "실제 p99 노출", "목표 200/s 유지", OK)

# ── 5. 범례 ────────────────────────────────────────────────────────────
LEG_Y = 480  # 32px below Z2 bottom (448), H - (480 + 24) = 36px >= 16px
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("도착 스케줄러(Focal)", ACC),
        ("VU 풀 · 투입", INFO),
        ("SUT 지연 · 대기", WARN),
        ("RPS 하락 · 왜곡", BAD),
        ("실측 유지", OK),
    ],
)

out = ASSETS / "01-07.open-vs-closed-loop.svg"
d.save(str(out))
print("ok", out.name, W, H)
