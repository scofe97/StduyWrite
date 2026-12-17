# 12-01 §7 — 노드·존 경계 안 L7 프록시 파드 경유 배치 대 L4 직통 배치.
# 값 출처: 12-01 §7 (규칙 없는 defaultBackend Ingress vs LoadBalancer Service).
# 타입 스펙: type-deployment
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, KR, MONO

W, H = 960, 488
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §7",
    "L4 직통 배치와 L7 프록시 중간 배치",
    "LoadBalancer 직통 배치와 규칙 없는 defaultBackend Ingress 배치를 노드·존 경계와 "
    "파드 복제본 기준으로 대조한 배포도.",
    "트래픽은 양쪽 다 HTTP이지만 클러스터 안에 L7 프록시 파드가 서느냐가 다릅니다",
)


def zone(x, y, w, h, title, col=RULE):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{PAPER2}" fill-opacity="0.35" stroke="{col}" stroke-width="1.0" stroke-dasharray="5 4"/>'
    )
    tw = len(title) * 7.2 + 16
    d.o.append(f'<rect x="{x + 12}" y="{y - 9}" width="{tw:.0f}" height="18" fill="{PAPER}"/>')
    d.t(x + 20, y + 4, title, 11, MUTED, MONO, "start", 600)


def node_box(x, y, w, h, tag, title, rep, chip_l, chip_r, focal=False, col=INFO):
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="14", sw=1.4)
        tc = ACC
    else:
        d.box(x, y, w, h, PAPER2, col, 1.1, 6)
        tc = INK
    # 타입 태그 (좌상단 사각 박스)
    d.o.append(f'<rect x="{x + 10}" y="{y + 10}" width="38" height="18" rx="2" fill="{PAPER}" stroke="{tc}" stroke-width="0.9"/>')
    d.t(x + 29, y + 23, tag, 10, tc, MONO, "middle", 600)
    # 복제본 배지 (우상단)
    if rep:
        d.o.append(f'<rect x="{x + w - 38}" y="{y + 10}" width="28" height="18" rx="2" fill="{PAPER}" stroke="{MUTED}" stroke-width="0.8"/>')
        d.t(x + w - 24, y + 23, rep, 10, MUTED, MONO, "middle", 600)
    d.t(x + 56, y + 24, title, 13, tc, KR, "start", 600)
    # 아티팩트 칩
    cx, cy, cw = x + 10, y + 40, w - 20
    d.o.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="28" rx="4" fill="{PAPER}" stroke="{RULE}" stroke-width="0.9"/>')
    d.t(cx + 10, cy + 18, chip_l, 12, INK, MONO if all(ord(c) < 128 or c in "·:" for c in chip_l) else KR, "start")
    d.t(cx + cw - 10, cy + 18, chip_r, 11, MUTED, MONO, "end")


# 상단: LoadBalancer L4 직통 배치
d.t(24, 110, "A. LoadBalancer 직통 배치", 13, SOFT, KR, "start", 600)
zone(24, 124, 240, 120, "EDGE / L4", RULE)
zone(324, 124, 612, 120, "CLUSTER / WORKER NODE", INFO)

# 경계 통과 경로 (L4 TCP 직통)
d.path("M 244 188 L 692 188", INFO, 1.5, m="info")
d.t(468, 176, "TCP:80 · L4 직통", 12, INFO, KR)

node_box(40, 148, 204, 80, "LB", "LoadBalancer", None, "11.22.33.44", ":80", False, INFO)
node_box(696, 148, 224, 80, "POD", "웹 앱 파드", "x2", "web-app", "HTTP:8080", False, OK)

# 하단: 규칙 없는 Ingress (L7 프록시 중간 배치)
d.t(24, 274, "B. 규칙 없는 Ingress 배치 (defaultBackend)", 13, ACC, KR, "start", 600)
zone(24, 288, 240, 120, "EDGE / L4", RULE)
zone(324, 288, 612, 120, "CLUSTER / WORKER NODE", ACC)

# 경계 통과 + 내부 경로
d.path("M 244 352 L 348 352", INFO, 1.5, m="info")
d.t(294, 340, "HTTP:80", 11, INFO, MONO)
d.path("M 608 352 L 692 352", ACC, 1.5, m="acc")
d.t(650, 340, "HTTP:8080", 11, ACC, MONO)

node_box(40, 312, 204, 80, "LB", "LoadBalancer", None, "11.22.33.44", ":80", False, INFO)
node_box(352, 312, 256, 80, "POD", "L7 프록시 파드", "x2", "TLS·인증·재시도", "L7", True, ACC)
node_box(696, 312, 224, 80, "POD", "웹 앱 파드", "x2", "web-app", "HTTP:8080", False, OK)

d.legend(440, [("외부 L4 경로", INFO), ("L7 중간자 배치", ACC), ("앱 백엔드 파드", OK)])
d.save("12-01-l7-middleman-without-rules.svg")
print("ok l7-middleman-without-rules")
