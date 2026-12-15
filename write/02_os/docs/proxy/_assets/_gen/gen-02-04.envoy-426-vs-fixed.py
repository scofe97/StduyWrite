#!/usr/bin/env python3
# 타입 스펙: type-data-flow
# HAProxy HTTP/1.0 헬스체크가 사이드카 Envoy 에서 426 으로 거절돼 DOWN 되는 흐름과 HTTP/1.1 게이트웨이 readiness 로 고친 뒤 흐름 비교.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, MONO, KR

W, H = 960, 444
d = D(W, H,
      "PROXY · 02-04 · DATA-FLOW",
      "HTTP/1.0 프로브 426 장애와 HTTP/1.1 게이트웨이 헬스체크 비교",
      "HAProxy 기본 HTTP/1.0 프로브가 사이드카 Envoy 에 426 으로 거절돼 DOWN 되는 경로와, HTTP/1.1 로 게이트웨이 15021 /healthz/ready 를 확인해 UP 을 유지하는 경로를 나란히 비교한다.",
      "버전 생략 시 HTTP/1.0 으로 보내는 HAProxy 와 기본값으로 HTTP/1.0 을 거절하는 Envoy 가 만나면 백엔드가 전부 DOWN 된다.")


def node(x, y, w, h, name, sub, stroke=RULE, sw=1.0, fill=PAPER2, sub2=None):
    d.box(x, y, w, h, fill, stroke, sw)
    is_ko_n = any('가' <= c <= '힣' for c in name)
    is_ko_s = any('가' <= c <= '힣' for c in sub)
    if sub2 is None:
        d.t(x + w / 2, y + 24, name, 13, INK, KR if is_ko_n else MONO, "middle", 600)
        d.t(x + w / 2, y + 45, sub, 13 if is_ko_s else 12, MUTED, KR if is_ko_s else MONO)
    else:
        is_ko_s2 = any('가' <= c <= '힣' for c in sub2)
        d.t(x + w / 2, y + 22, name, 13, INK, KR if is_ko_n else MONO, "middle", 600)
        d.t(x + w / 2, y + 42, sub, 13 if is_ko_s else 12, MUTED, KR if is_ko_s else MONO)
        d.t(x + w / 2, y + 62, sub2, 13 if is_ko_s2 else 12, MUTED, KR if is_ko_s2 else MONO)


def alabel(x, y, txt, c=MUTED):
    is_ko = any('가' <= ch <= '힣' for ch in txt)
    sz = 13 if is_ko else 11
    w = len(txt) * (12.5 if is_ko else 7.2) + 10
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 2, txt, sz, c, KR if is_ko else MONO, "middle", 600)


# Vertical lane label divider & horizontal lane separator
d.line(124, 96, 124, 384, RULE, 0.8)
d.line(24, 240, 936, 240, RULE, 0.8)

# Lane labels
d.t(72, 148, "BEFORE", 11, BAD, MONO, "middle", 600)
d.t(72, 168, "장애 흐름", 13, INK, KR, "middle", 600)
d.t(72, 188, "HTTP/1.0", 12, MUTED, MONO, "middle", 400)

d.t(72, 296, "AFTER", 11, OK, MONO, "middle", 600)
d.t(72, 316, "개선 흐름", 13, INK, KR, "middle", 600)
d.t(72, 336, "HTTP/1.1", 12, MUTED, MONO, "middle", 400)

# --- TOP LANE: BEFORE (426 -> DOWN) ---
Y1 = 112
BH = 60
# 4 boxes: x = 148 (w=148), 368 (w=136), 564 (w=136), 760 (w=168)
x_b1, w_b1 = 148, 148
x_b2, w_b2 = 368, 136
x_b3, w_b3 = 564, 136
x_b4, w_b4 = 760, 168

# Forward arrows (top lane)
d.arrow([(x_b1 + w_b1, Y1 + 28), (x_b2, Y1 + 28)], BAD, "bad", 1.5)
d.arrow([(x_b2 + w_b2, Y1 + 28), (x_b3, Y1 + 28)], MUTED, "ar", 1.4)
d.arrow([(x_b3 + w_b3, Y1 + 28), (x_b4, Y1 + 28)], ACC, "acc", 1.5)

# Return arrow (orthogonal, below top boxes)
ry1 = Y1 + BH + 32  # 204
d.arrow([(x_b4 + w_b4 / 2, Y1 + BH + 4), (x_b4 + w_b4 / 2, ry1), (x_b1 + w_b1 / 2 + 44, ry1), (x_b1 + w_b1 / 2 + 44, Y1 + BH + 4)], BAD, "bad", 1.5, dash="5 3")

# Boxes (top lane)
node(x_b1, Y1, w_b1, BH, "HAProxy", "option httpchk")
node(x_b2, Y1, w_b2, BH, "앱 NodePort", ":30080")
node(x_b3, Y1, w_b3, BH, "파드 iptables", "→ :15006 가로채기")

# Focal box: Envoy sidecar
d.tone(x_b4, Y1 - 4, w_b4, BH + 8, ACC, op="14", sw=1.4)
d.t(x_b4 + w_b4 / 2, Y1 + 22, "사이드카 Envoy", 13, INK, KR, "middle", 600)
d.t(x_b4 + w_b4 / 2, Y1 + 44, "accept_http_10=false", 12, ACC, MONO, "middle", 600)

# Labels (top lane)
alabel((x_b1 + w_b1 + x_b2) / 2, Y1 + 12, "HTTP/1.0", BAD)
alabel((x_b2 + w_b2 + x_b3) / 2, Y1 + 12, "DNAT", MUTED)
alabel((x_b3 + w_b3 + x_b4) / 2, Y1 + 12, "15006", ACC)
alabel(556, ry1 - 12, "426 Upgrade Required (low_version)", BAD)
d.chip(x_b1 + 48, ry1, "Backend DOWN", BAD, 11)

# --- BOTTOM LANE: AFTER (200 -> UP) ---
Y2 = 264
# 3 boxes: x = 148 (w=152), 440 (w=172), 720 (w=208)
x_a1, w_a1 = 148, 152
x_a2, w_a2 = 440, 172
x_a3, w_a3 = 720, 208

# Forward arrows (bottom lane)
d.arrow([(x_a1 + w_a1, Y2 + 28), (x_a2, Y2 + 28)], OK, "ok", 1.5)
d.arrow([(x_a2 + w_a2, Y2 + 28), (x_a3, Y2 + 28)], OK, "ok", 1.5)

# Return arrow (orthogonal, below bottom boxes)
ry2 = Y2 + BH + 32  # 356
d.arrow([(x_a3 + w_a3 / 2, Y2 + BH + 8), (x_a3 + w_a3 / 2, ry2), (x_a1 + w_a1 / 2 + 48, ry2), (x_a1 + w_a1 / 2 + 48, Y2 + BH + 4)], OK, "ok", 1.5, dash="5 3")

# Boxes (bottom lane)
node(x_a1, Y2, w_a1, BH, "HAProxy", "http-check send", OK, 1.1)
node(x_a2, Y2, w_a2, BH, "Gateway NodePort", "check port 31021", OK, 1.1)
node(x_a3, Y2 - 8, w_a3, BH + 16, "게이트웨이 Envoy", ":15021 /healthz/ready", OK, 1.1, sub2="→ pilot-agent :15020 판정")

# Labels (bottom lane)
alabel((x_a1 + w_a1 + x_a2) / 2, Y2 + 12, "HTTP/1.1 + Host", OK)
alabel((x_a2 + w_a2 + x_a3) / 2, Y2 + 12, "→ :15021", OK)
alabel(560, ry2 - 12, "200 OK (Envoy 준비 완료)", OK)
d.chip(x_a1 + 48, ry2, "Backend UP", OK, 11)

# Legend
d.legend(396, [
    ("사이드카 Envoy — HTTP/1.0 거절 지점", ACC),
    ("426 거절 · DOWN 판정", BAD),
    ("HTTP/1.1 · 200 OK · UP 유지", OK),
])

out_path = Path(__file__).resolve().parent.parent / "02-04.envoy-426-vs-fixed.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
