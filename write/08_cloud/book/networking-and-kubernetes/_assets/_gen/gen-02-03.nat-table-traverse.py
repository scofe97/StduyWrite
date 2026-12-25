# 02-03.nat-table-traverse — Pod 발신(PREROUTING)과 노드 발신(OUTPUT)의 nat·POSTROUTING 경로
# 본문 요구: Pod 발신은 PREROUTING, 노드 발신은 OUTPUT 으로 진입해 KUBE-SERVICES → KUBE-SVC → KUBE-SEP 를
#           지나고, mark 0x4000/0x4000 이 라우팅 판단을 넘어 POSTROUTING 의 KUBE-POSTROUTING 으로 이어진다.
# 타입 스펙: type-swimlane — 진입 훅 분리(PREROUTING / OUTPUT) → 점프 스택 → 라우팅 판단(focal) → POSTROUTING.
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 824
d = D(W, H, "nat TABLE · PREROUTING/OUTPUT TO POSTROUTING",
      "nat 테이블 경로 — Pod(PREROUTING)와 노드(OUTPUT)",
      "Pod 발신은 PREROUTING, 노드 발신은 OUTPUT 으로 진입해 KUBE-SERVICES→SVC→SEP 를 지난다. "
      "Pod 대역 밖 출발지와 헤어핀만 mark 0x4000/0x4000 을 붙여 POSTROUTING 에서 MASQUERADE 된다.",
      lead="진입 훅 분리(PREROUTING vs OUTPUT) · mark 0x4000/0x4000 이 POSTROUTING 연결 (kind v1.35.0)")

# ── 상단: 진입 훅 2갈래 ──
EY, EH = 104, 64
d.tone(24, EY, 420, EH, INFO, 6, "10", 1.2)
d.t(40, EY + 24, "PREROUTING (Pod 발신)", 13, INFO, KR, "start", 600)
d.t(40, EY + 46, "10.244.1.11 → 10.96.192.224:8080", 11, INK, MONO, "start")

d.tone(476, EY, 420, EH, WARN, 6, "10", 1.2)
d.t(492, EY + 24, "OUTPUT (노드 발신)", 13, WARN, KR, "start", 600)
d.t(492, EY + 46, "172.21.0.2 → 10.96.192.224:8080", 11, INK, MONO, "start")

d.path(f"M 236 {EY + EH} L 236 196", INFO, 1.5, m="info")
d.path(f"M 684 {EY + EH} L 684 184 L 380 184 L 380 196", WARN, 1.5, m="warn")

# ── 중단: 공유 체인 점프 스택 + 우측 패킷 상태 ──
SX, SW = 616, 280
X0, Y0, BW, BH = 24, 200, 468, 60
STEP_X, STEP_Y = 44, 88


def cell(x, y, name, rule, focal=False, w=BW, h=BH):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        c = ACC
    else:
        d.box(x, y, w, h, PAPER2, INFO, 1.1, 6)
        c = INFO
    d.t(x + 16, y + 24, ddx.fit(name, 13, w - 32, name), 13, c, MONO, "start", 600)
    is_mono = all(ord(ch) < 128 or ch in '·→/' for ch in rule)
    d.t(x + 16, y + 46, ddx.fit(rule, 11 if is_mono else 12, w - 32, rule),
        11 if is_mono else 12, INK if focal else MUTED, MONO if is_mono else KR, "start")


def state(cy, txt, val, c=MUTED):
    d.box(SX, cy - 28, SW, 56, PAPER2, c, 1.2 if c is ACC else 1.1, 6)
    d.t(SX + 16, cy - 5, txt, 12, c, KR, "start", 600)
    is_mono = all(ord(ch) < 128 or ch in '·→/' for ch in val)
    d.t(SX + 16, cy + 16, ddx.fit(val, 11 if is_mono else 12, SW - 32, val),
        11 if is_mono else 12, ACC if c is ACC else MUTED, MONO if is_mono else KR, "start")


cell(X0, Y0, "KUBE-SERVICES", "-d 10.96.192.224/32 --dport 8080")
cell(X0 + STEP_X, Y0 + STEP_Y, "KUBE-SVC-LOLE4…",
     "! -s 10.244.0.0/16 → MARK 0x4000/0x4000 · 확률 1/3")
cell(X0 + STEP_X * 2, Y0 + STEP_Y * 2, "KUBE-SEP-2MJG…",
     "-s 10.244.1.66/32(헤어핀) · -j DNAT 10.244.1.66:8080", focal=True)

for i in range(2):
    xa, ya = X0 + STEP_X * i + 28, Y0 + STEP_Y * i + BH
    xb, yb = X0 + STEP_X * (i + 1) + 28, Y0 + STEP_Y * (i + 1)
    mid = ya + 14
    d.path(f"M {xa} {ya} L {xa} {mid} L {xb} {mid} L {xb} {yb - 4}", MUTED, 1.4, m="ar")
    d.t(xb + 12, mid + 4, "-j", 12, INFO, MONO, "start")

state(Y0 + 30, "헤더 그대로", "체인만 이동")
state(Y0 + STEP_Y + 30, "mark 분기", "Pod 0x0 / 노드 0x4000", WARN)
state(Y0 + STEP_Y * 2 + 30, "DNAT 교체", "dst → 10.244.1.66:8080", ACC)

# ── 라우팅 판단 (focal 경계) ──
RY = 464
d.path(f"M {X0 + STEP_X * 2 + 40} {Y0 + STEP_Y * 2 + BH} L {X0 + STEP_X * 2 + 40} {RY - 4}", ACC, 1.6, m="acc")
d.o.append(f'<rect x="24" y="{RY}" width="872" height="48" rx="8" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(40, RY + 29, "라우팅 판단 · OUTPUT 재라우팅 → veth 결정", 12, ACC, KR, "start", 600)
d.t(880, RY + 29, "연결 고리: mark 0x4000/0x4000", 12, WARN, KR, "end", 600)
d.path(f"M 460 {RY + 48} L 460 544", ACC, 1.6, m="acc")

# ── 하단: POSTROUTING · nat ──
PY = 548
ddx.band(d, PY, 744, "POSTROUTING · nat", x=24, w=872)

cell(40, PY + 60, "KUBE-POSTROUTING", "! --mark 0x4000/0x4000", w=260, h=64)

d.path(f"M 304 {PY + 92} L 340 {PY + 92}", INFO, 1.4)
for i, (title, sub, c, mk) in enumerate((
    ("-j RETURN", "mark 없음(Pod) · src 10.244.1.11 유지", MUTED, "ar"),
    ("--xor-mark 0x4000 → MASQUERADE --random-fully",
     "mark 있음(노드·헤어핀) · src → 10.244.1.1:39387", WARN, "warn"),
)):
    y = PY + 36 + i * 76
    d.box(384, y, 496, 60, PAPER2, c, 1.2 if c is WARN else 1.1, 6)
    d.t(400, y + 24, ddx.fit(title, 11, 464, title), 11, c, MONO, "start", 600)
    d.t(400, y + 46, ddx.fit(sub, 12, 464, sub), 12, MUTED, KR, "start")
    d.path(f"M 340 {PY + 92} L 340 {y + 30} L 378 {y + 30}", c, 1.4, m=mk)

d.legend(764, [("PREROUTING · 공유 체인", INFO), ("DNAT · 라우팅", ACC),
               ("OUTPUT · mark 0x4000 · MASQ", WARN)])
d.save("02-03.nat-table-traverse.svg")
print("ok nat-table-traverse")
