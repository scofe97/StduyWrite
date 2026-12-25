# 02-03.conntrack-return-path — 요청 1~3·응답 4~6 왕복과 conntrack 생성·기록·확정 분리
# 본문 요구: 2번에서 conntrack(-200) 항목 생성 → DNAT(-100) 변환 기록 → 끝단(POSTROUTING/INPUT) 확정(confirm).
#           응답(4~6)은 nat 규칙을 보지 않고 역방향 기대 튜플로 출발지를 ClusterIP 로 되돌린다.
# 타입 스펙: type-sequence — 참여자 셋(클라이언트 Pod · 노드 커널 · 백엔드 Pod)과 시간축 1~6.
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 800
d = D(W, H, "CONNTRACK · ONE ENTRY, TWO DIRECTIONS",
      "규칙을 보는 것은 첫 패킷뿐 — 응답은 conntrack 항목으로 되돌아온다",
      "1~3 요청, 4~6 응답. 2번에서 conntrack(-200)이 항목을 만들고 DNAT(-100)가 변환을 적은 뒤 "
      "끝단에서 확정(confirm)한다. 5번 응답은 규칙을 보지 않고 역방향 튜플로 역-DNAT 한다.",
      lead="아래로 갈수록 시간 · 1~3 요청 · 4~6 응답 · nat 규칙 평가는 2번 한 번뿐")

LX = {"cli": 180, "node": 480, "be": 780}
LANE_W, LANE_Y = 240, 104
RAIL_TOP, RAIL_BOT = LANE_Y + 44 + 8, 560
Y0, STRIDE = 204, 64


def lane(key, name, sub):
    x = LX[key]
    d.box(x - LANE_W // 2, LANE_Y, LANE_W, 44, PAPER2, RULE, 1.0)
    d.t(x, LANE_Y + 20, name, 13, INK, KR, "middle", 600)
    d.t(x, LANE_Y + 37, sub, 11, MUTED, MONO)


def step(n, y, c=MUTED):
    d.chip(96, y, str(n), c)


def msg(a, b, label, y, sub, c=MUTED, mk="ar"):
    x1, x2 = LX[a], LX[b]
    sign = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 12 * sign} {y} L {x2 - 14 * sign} {y}", c, 1.6, m=mk)
    mx = (x1 + x2) // 2
    d.t(mx, y - 10, label, 12, c, MONO, "middle", 600)
    d.t(mx, y + 18, sub, 12, MUTED, KR)


def selfmsg(key, label, y, sub, c=MUTED, mk="ar"):
    x = LX[key]
    d.path(f"M {x + 12} {y - 14} L {x + 56} {y - 14} L {x + 56} {y + 14} L {x + 14} {y + 14}", c, 1.5, m=mk)
    d.t(x + 64, y - 6, label, 12, c, MONO if all(ord(ch) < 128 or ch in '→-()' for ch in label) else KR, "start", 600)
    d.t(x + 64, y + 14, sub, 12, MUTED, KR, "start")


lane("cli", "클라이언트 Pod", "10.244.1.11:43346")
lane("node", "노드 커널", "conntrack + nat")
lane("be", "백엔드 Pod", "10.244.1.66:8080")
for x in LX.values():
    d.line(x, RAIL_TOP, x, RAIL_BOT, RULE, 1.0, "3 6")

# ── 요청 (1~3) ──
ddx.bracket(d, 20, Y0 - 24, Y0 + STRIDE * 2 + 24, "요청", INFO, size=12)
step(1, Y0, INFO)
msg("cli", "node", "dst 10.96.192.224:8080", Y0, "ClusterIP 로 보낸 첫 패킷", INFO, mk="info")
step(2, Y0 + STRIDE, INFO)
selfmsg("node", "ct(-200) 생성 → DNAT(-100)", Y0 + STRIDE, "변환 기록 · 끝단 확정(confirm)", INFO, mk="info")
step(3, Y0 + STRIDE * 2, INFO)
msg("node", "be", "dst 10.244.1.66:8080", Y0 + STRIDE * 2, "바뀐 목적지로 도착", INFO, mk="info")

# ── 응답 (4~6) ──
ddx.bracket(d, 20, Y0 + STRIDE * 3 - 24, Y0 + STRIDE * 5 + 24, "응답", ACC, size=12)
step(4, Y0 + STRIDE * 3)
msg("be", "node", "src 10.244.1.66:8080", Y0 + STRIDE * 3, "Pod 자기 주소로 응답")
step(5, Y0 + STRIDE * 4, ACC)
selfmsg("node", "conntrack 조회 → 역-DNAT", Y0 + STRIDE * 4, "nat 규칙 미평가 · 항목 적용", ACC, mk="acc")
step(6, Y0 + STRIDE * 5, ACC)
msg("node", "cli", "src 10.96.192.224:8080", Y0 + STRIDE * 5, "보낸 주소로 복원 · 소켓 수신", ACC, mk="acc")

# ── 하단 conntrack 항목 (kind v1.35.0 실측값) ──
ddx.band(d, 588, 724, "conntrack 항목 하나 · 2에서 생성·기록·확정, 5에서 조회 (kind v1.35.0 실측)", x=20, w=880)
for i, (title, tup, note, c) in enumerate((
    ("원방향 튜플", "src=10.244.1.11:43346  dst=10.96.192.224:8080", "클라이언트가 보낸 그대로", MUTED),
    ("역방향 기대 튜플", "src=10.244.1.66:8080  dst=10.244.1.11:43346", "DNAT 결과를 뒤집어 기록", ACC),
)):
    x = 36 + i * 432
    d.box(x, 628, 416, 76, PAPER2, c, 1.1, 6)
    d.t(x + 16, 652, title, 12, c, KR, "start", 600)
    d.t(x + 16, 674, ddx.fit(tup, 11, 384, tup), 11, MUTED, MONO, "start")
    d.t(x + 16, 694, note, 12, SOFT, KR, "start")

d.legend(744, [("요청 — conntrack 생성·DNAT·확정", INFO), ("응답 — 항목만 조회해 역-DNAT", ACC)])
d.save("02-03.conntrack-return-path.svg")
print("ok conntrack-return-path")
