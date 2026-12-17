# 12-01 §2 — 서비스마다 LB N개 배치에서 LB 1개 + L7 프록시 + ClusterIP N개 배치로의 증감.
# 값 출처: 12-01 §2 (kiada · quote · quiz, 공인 IP 3개 -> 1개, 규칙 3줄).
# 타입 스펙: type-architecture-delta
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 980, 488
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §2",
    "LB 셋에서 LB 하나 + L7 프록시로",
    "서비스마다 LoadBalancer를 두는 구조(Before)와 LoadBalancer 하나 뒤에 L7 프록시와 "
    "규칙을 두는 구조(After)의 구성요소 증감 비교.",
    "kiada · quote · quiz 세 서비스를 외부로 노출할 때의 증감",
)

PY, PH, PW = 100, 320, 344
BX = (24, 612)
LX, LW = 384, 212
YS = (180, 260, 340)
SVCS = ("kiada", "quote", "quiz")

# Before 패널 (서비스마다 LB)
x0 = BX[0]
d.box(x0, PY, PW, PH, PAPER, RULE, 0.9, 8)
d.t(x0 + 16, PY + 28, "Before · 서비스마다 LB", 13, SOFT, KR, "start", 600)

for i, (svc, cy) in enumerate(zip(SVCS, YS)):
    lb_x, sv_x = x0 + 16, x0 + 216
    # 연결선 먼저
    d.path(f"M {lb_x + 156} {cy} L {sv_x - 4} {cy}", MUTED, 1.4, m="ar")
    # LB 상자 (1번은 CHANGED, 2·3번은 REMOVED 점선)
    if i == 0:
        d.box(lb_x, cy - 26, 156, 52, PAPER2, WARN, 1.2, 6)
        d.t(lb_x + 78, cy - 4, "LB 1", 13, WARN, MONO, "middle", 600)
        d.t(lb_x + 78, cy + 16, "공인 IP 1", 12, MUTED, KR)
        d.o.append(f'<circle cx="{lb_x + 144}" cy="{cy - 14}" r="8" fill="{PAPER}" stroke="{WARN}" stroke-width="1.1"/>')
        d.t(lb_x + 144, cy - 10, "Δ", 11, WARN, MONO, "middle", 600)
    else:
        d.o.append(
            f'<rect x="{lb_x}" y="{cy - 26}" width="156" height="52" rx="6" '
            f'fill="{PAPER2}" stroke="{BAD}" stroke-width="1.2" stroke-dasharray="5 4"/>'
        )
        d.t(lb_x + 78, cy - 4, f"LB {i + 1}", 13, BAD, MONO, "middle", 600)
        d.t(lb_x + 78, cy + 16, f"공인 IP {i + 1}", 12, MUTED, KR)
        d.o.append(f'<circle cx="{lb_x + 144}" cy="{cy - 14}" r="8" fill="{PAPER}" stroke="{BAD}" stroke-width="1.1"/>')
        d.t(lb_x + 144, cy - 10, "-", 12, BAD, MONO, "middle", 600)
    # ClusterIP 서비스 (변화 없음 — 조용한 중립 테두리)
    d.box(sv_x, cy - 26, 112, 52, PAPER2, RULE, 1.0, 6)
    d.t(sv_x + 56, cy - 4, svc, 13, INK, MONO, "middle", 600)
    d.t(sv_x + 56, cy + 16, "ClusterIP", 11, MUTED, MONO)

# After 패널 (LB 1 + L7 프록시 + ClusterIP 3)
x1 = BX[1]
d.box(x1, PY, PW, PH, PAPER, RULE, 0.9, 8)
d.t(x1 + 16, PY + 28, "After · LB 1 + L7 프록시", 13, ACC, KR, "start", 600)

lb1_x, prx_x, sv1_x = x1 + 10, x1 + 108, x1 + 226
# 연결선 먼저 (REWIRED: LB 1 -> L7 프록시 -> 3 SVC)
d.path(f"M {lb1_x + 80} 260 L {prx_x - 4} 260", ACC, 1.5, m="acc", dash="6 4")
for cy in YS:
    d.path(f"M {prx_x + 98} {cy} L {sv1_x - 4} {cy}", ACC, 1.5, m="acc", dash="6 4")

# LB 1 (CHANGED)
d.box(lb1_x, 232, 80, 56, PAPER2, WARN, 1.2, 6)
d.t(lb1_x + 40, 256, "LB 1", 13, WARN, MONO, "middle", 600)
d.t(lb1_x + 40, 276, "IP 1개", 12, MUTED, KR)
d.o.append(f'<circle cx="{lb1_x + 68}" cy="244" r="8" fill="{PAPER}" stroke="{WARN}" stroke-width="1.1"/>')
d.t(lb1_x + 68, 248, "Δ", 11, WARN, MONO, "middle", 600)

# L7 프록시 (ADDED + focal)
d.tone(prx_x, 140, 98, 228, ACC, r=6, op="14", sw=1.4)
d.o.append(f'<circle cx="{prx_x + 86}" cy="152" r="8" fill="{PAPER}" stroke="{OK}" stroke-width="1.1"/>')
d.t(prx_x + 86, 156, "+", 12, OK, MONO, "middle", 600)
d.t(prx_x + 49, 180, "L7 프록시", 12, ACC, KR, "middle", 600)
for ry, rule in zip((220, 268, 316), ("kiada", "/quote", "/questions")):
    d.t(prx_x + 49, ry, rule, 11, INK, MONO)

# ClusterIP 서비스 (동일 y 좌표 유지 — 조용한 중립 테두리)
for svc, cy in zip(SVCS, YS):
    d.box(sv1_x, cy - 26, 108, 52, PAPER2, RULE, 1.0, 6)
    d.t(sv1_x + 54, cy - 4, svc, 13, INK, MONO, "middle", 600)
    d.t(sv1_x + 54, cy + 16, "ClusterIP", 11, MUTED, MONO)

# 가운데 변경 목록 (Ledger)
d.t(LX + LW // 2, PY + 28, "변경 목록", 13, SOFT, KR, "middle", 600)
LEDGER = [
    ("ADDED", OK, "L7 프록시", "규칙 3줄 추가"),
    ("REMOVED", BAD, "LB 2·3", "공인 IP 2개 제거"),
    ("CHANGED", WARN, "LB 1", "단일 진입점"),
    ("REWIRED", ACC, "라우팅", "LB 1→프록시→3 SVC"),
]
for i, (word, c, obj, desc) in enumerate(LEDGER):
    y = PY + 52 + i * 68
    if i:
        d.line(LX, y - 10, LX + LW, y - 10, RULE, 0.8)
    d.t(LX, y + 10, word, 12, c, MONO, "start", 600)
    d.t(LX + 76, y + 10, obj, 12, INK, KR, "start", 600)
    d.t(LX, y + 34, desc, 12, MUTED, KR, "start")

d.legend(440, [("ADDED", OK), ("REMOVED", BAD), ("CHANGED", WARN), ("REWIRED", ACC)])
d.save("12-01-lb-plus-proxy-stacking.svg")
print("ok lb-plus-proxy-stacking")
