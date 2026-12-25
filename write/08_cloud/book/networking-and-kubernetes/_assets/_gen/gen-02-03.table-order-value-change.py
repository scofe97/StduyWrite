# 02-03.table-order-value-change — 한 훅(OUTPUT) 안에서 서로 다른 세 체인이 값을 바꾸고 판정한다
# 본문 요구: 노드의 프로세스가 ClusterIP 로 보낸 패킷이 OUTPUT 훅에서
#           mangle OUTPUT → nat OUTPUT(DNAT·경로 재조회) → filter OUTPUT 순으로 지나는 값 변화를 보인다.
# 타입 스펙: type-state — 테이블이 전이(입력), 패킷 스냅숏이 상태.
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 800
d = D(W, H, "OUTPUT HOOK · THREE SEPARATE CHAINS",
      "한 훅(OUTPUT) 안에서 — 서로 다른 세 체인",
      "노드 프로세스가 ClusterIP 로 보낸 패킷이 OUTPUT 훅의 mangle·nat·filter 세 체인을 지나는 동안 "
      "표식과 목적지가 먼저 바뀌고 filter 가 바뀐 값으로 판정한다.",
      lead="값을 바꾸는 mangle·nat 체인이 먼저, 그 값으로 판정하는 filter 체인이 나중")

SX, SW, SH = 40, 384, 100
CY = [184, 344, 504, 664]
LX = 472
AVAIL = W - LX - 28

d.t(SX, 124, "결과 — 각 체인을 지난 직후 패킷", 12, SOFT, KR, "start", 600)
d.t(LX, 124, "전이 — 서로 다른 세 체인의 규칙", 12, SOFT, KR, "start", 600)

STATES = [
    ("프로세스가 만든 패킷", "dst 10.96.192.224:8080", "mark 0x0", None, None),
    ("mangle OUTPUT 통과 후", "dst 10.96.192.224:8080", "mark 0x1", INFO, "mark"),
    ("nat OUTPUT 통과 후", "dst 10.244.1.66:8080", "mark 0x1", INFO, "dst"),
    ("filter OUTPUT 판정", "-d 10.244.1.66", "→ ACCEPT", ACC, "both"),
]
MX = SX + 20 + 216
for (name, dst, mark, c, changed), cy in zip(STATES, CY):
    if c is None:
        d.box(SX, cy - SH // 2, SW, SH, PAPER2, RULE, 1.1, 8)
        tc = INK
    else:
        d.o.append(f'<rect x="{SX}" y="{cy-SH//2}" width="{SW}" height="{SH}" rx="8" '
                   f'fill="{c}12" stroke="{c}" stroke-width="{1.4 if c is ACC else 1.1}"/>')
        tc = c
    d.t(SX + 20, cy - 16, ddx.fit(name, 13, SW - 40, name), 13, tc, KR, "start", 600)
    dc = c if changed in ("dst", "both") else MUTED
    mc = c if changed in ("mark", "both") else MUTED
    d.t(SX + 20, cy + 18, ddx.fit(dst, 12, 208, dst), 12, dc, MONO, "start",
        600 if dc is not MUTED else 400)
    d.t(MX, cy + 18, ddx.fit(mark, 12, SW - 236 - 16, mark), 12, mc, MONO, "start",
        600 if mc is not MUTED else 400)

for i in (0, 1, 2):
    d.path(f"M {SX+SW//2} {CY[i]+SH//2} L {SX+SW//2} {CY[i+1]-SH//2-6}", MUTED, 1.5, m="ar")

TRANS = [
    ("mangle · OUTPUT (-150)", "-j MARK --set-mark 0x1", "순서 예시 표식 부착 · 주소 그대로", INFO, 264),
    ("nat · OUTPUT (-100)", "-j DNAT --to-destination 10.244.1.66:8080", "목적지 교체 · 직후 경로 재조회", INFO, 424),
    ("filter · OUTPUT (0)", "-d 10.244.1.66 -j ACCEPT", "바뀐 목적지로 최종 판정", ACC, 584),
]
for title, rule, why, c, y in TRANS:
    d.t(LX, y - 24, title, 12, c, MONO, "start", 600)
    d.t(LX, y, ddx.fit(rule, 11, AVAIL, rule), 11, INK, MONO, "start")
    d.t(LX, y + 24, ddx.fit(why, 12, AVAIL, why), 12, MUTED, KR, "start")
    d.path(f"M {SX+SW+10} {y-4} L {LX-10} {y-4}", c if c is ACC else RULE,
           1.2 if c is ACC else 1.0, dash="4 4")

d.legend(744, [("값이 바뀐 체인", INFO), ("바뀐 값으로 판정", ACC)])
d.save("02-03.table-order-value-change.svg")
print("ok table-order-value-change")
