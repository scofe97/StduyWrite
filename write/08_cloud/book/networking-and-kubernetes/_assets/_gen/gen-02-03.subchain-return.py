# 02-03.subchain-return — 종결은 어디까지인가: ACCEPT 는 테이블 순회를 끝내고, RETURN 만 부모로 돌아간다
# 본문 요구: ACCEPT 는 서브체인에서 걸려도 부모 체인 남은 규칙을 건너뛰고 그 테이블 순회를 끝낸다(같은 훅의 뒤 테이블은 계속 평가).
#           RETURN 은 이 체인만 멈추고 부모 체인의 다음 규칙으로 돌아간다.
# 타입 스펙: type-sequence — 참여자 셋(부모 INPUT · 서브 incoming-ssh · filter 테이블 밖)과 시간축.
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 944
d = D(W, H, "SUBCHAIN · WHERE A VERDICT STOPS",
      "서브체인의 ACCEPT 는 테이블 순회를 끝내고, RETURN 만 부모로 돌아간다",
      "왼쪽이 부모 INPUT, 가운데가 서브체인 incoming-ssh, 오른쪽이 filter 테이블 밖이다. "
      "위 구간 ACCEPT 는 부모의 남은 규칙을 건너뛰고 테이블을 나가며, 아래 구간 RETURN 만 부모로 복귀한다.",
      lead="아래로 갈수록 시간 · 위 = ACCEPT (테이블 순회 끝) · 아래 = RETURN 가정 (부모 복귀)")

LX = {"parent": 224, "sub": 500, "out": 776}
LANE_W, LANE_Y = 232, 108
RAIL_TOP, RAIL_BOT = LANE_Y + 44 + 8, 636
STRIDE = 60


def lane(key, name, sub, mono=True):
    x = LX[key]
    d.box(x - LANE_W // 2, LANE_Y, LANE_W, 44, PAPER2, RULE, 1.0)
    d.t(x, LANE_Y + 20, name, 13, INK, MONO if mono else KR, "middle", 600)
    d.t(x, LANE_Y + 37, sub, 12, MUTED, KR)


def msg(a, b, label, y, sub, c=MUTED, mk="ar"):
    x1, x2 = LX[a], LX[b]
    sign = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 12 * sign} {y} L {x2 - 14 * sign} {y}", c, 1.6, m=mk)
    mx = (x1 + x2) // 2
    d.t(mx, y - 10, label, 12, c, MONO if all(ord(ch) < 128 for ch in label) else KR, "middle", 600)
    d.t(mx, y + 18, sub, 12, MUTED, KR)


def selfmsg(key, label, y, sub, c=MUTED, mk="ar", side=1):
    x = LX[key]
    a, b = x + 12 * side, x + 52 * side
    d.path(f"M {a} {y - 14} L {b} {y - 14} L {b} {y + 14} L {x + 14 * side} {y + 14}", c, 1.5, m=mk)
    tx, anchor = x + 64 * side, ("start" if side > 0 else "end")
    d.t(tx, y - 6, label, 12, c, MONO if all(ord(ch) < 128 or ch == '·' for ch in label) else KR, anchor, 600)
    d.t(tx, y + 14, sub, 12, MUTED, KR, anchor)


lane("parent", "INPUT", "부모 · 내장 체인")
lane("sub", "incoming-ssh", "서브 · 사용자 체인")
lane("out", "filter 테이블 밖", "뒤 테이블·훅 계속 평가", mono=False)
for x in LX.values():
    d.line(x, RAIL_TOP, x, RAIL_BOT, RULE, 1.0, "3 6")

# ── 위 구간 — ACCEPT (색 통일: ACC) ──
Y1 = 212
ddx.bracket(d, 20, Y1 - 24, Y1 + STRIDE * 2 + 28, "ACCEPT", ACC, size=12)
msg("parent", "sub", "-j incoming-ssh", Y1, "포트 22 · 서브체인 점프")
selfmsg("sub", "-s 10.0.0.1 -j ACCEPT", Y1 + STRIDE, "이 테이블 판정 확정", ACC, mk="acc", side=1)
msg("sub", "out", "테이블 순회 끝", Y1 + STRIDE * 2, "부모 남은 규칙 건너뜀", ACC, mk="acc")

GX, GW, GY = LX["parent"] - 92, 184, Y1 + STRIDE * 2 - 22
d.o.append(f'<rect x="{GX}" y="{GY}" width="{GW}" height="44" rx="6" fill="{PAPER}" '
           f'stroke="{SOFT}" stroke-width="1.0" stroke-dasharray="5 4"/>')
d.t(LX["parent"], GY + 18, "점프 뒤 -j REJECT", 12, SOFT, KR, "middle")
d.t(LX["parent"], GY + 36, "만나지 않음", 12, SOFT, KR)

# ── 아래 구간 — RETURN (가정) ──
Y2 = 448
ddx.bracket(d, 20, Y2 - 24, Y2 + STRIDE * 3 + 24, "RETURN(가정)", INFO, size=12)
msg("parent", "sub", "-j incoming-ssh", Y2, "포트 22 · 서브체인 점프")
selfmsg("sub", "-j RETURN", Y2 + STRIDE, "판정 없이 체인 종료", INFO, mk="info", side=1)
msg("sub", "parent", "부모로 복귀", Y2 + STRIDE * 2, "점프 다음 줄부터 계속", INFO, mk="info")
selfmsg("parent", "점프 뒤 -j REJECT", Y2 + STRIDE * 3, "안 걸리면 policy 판정", MUTED, side=1)

# ── 하단 대조표: 타깃별 멈추는 범위 ──
BY, RH, RG, BW1, BW2 = 708, 48, 8, 252, 588
d.t(32, BY - 14, "타깃", 12, SOFT, KR, "start", 600)
d.t(300, BY - 14, "멈추는 범위", 12, SOFT, KR, "start", 600)
for i, (verdict, what, c) in enumerate((
    ("DROP · REJECT", "패킷 전체 종료 · DROP 조용히 폐기 / REJECT 사유 회신", BAD),
    ("ACCEPT", "이 테이블 순회 끝 · 부모 남은 규칙 건너뜀 · 뒤 테이블 평가", ACC),
    ("RETURN · 체인 끝", "이 체인만 종료 · 부모 다음 줄로 복귀 · 내장이면 policy", INFO),
)):
    y = BY + i * (RH + RG)
    d.box(32, y, BW1, RH, PAPER2, c, 1.4 if c is ACC else 1.1, 6)
    is_mono = all(ord(ch) < 128 or ch == '·' for ch in verdict)
    d.t(32 + BW1 // 2, y + 30, verdict, 13, c, MONO if is_mono else KR, "middle", 600)
    d.box(300, y, BW2, RH, PAPER2, RULE, 1.1, 6)
    d.t(316, y + 30, ddx.fit(what, 12, BW2 - 32, what), 12, INK if c is ACC else MUTED, KR, "start")

d.legend(888, [("테이블 순회 끝 — ACCEPT", ACC), ("부모로 복귀 — RETURN", INFO), ("패킷 종료 — DROP·REJECT", BAD)])
d.save("02-03.subchain-return.svg")
print("ok subchain-return")
