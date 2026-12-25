# 02-03.chain-comes-alive — 사용자 체인은 선언·규칙·호출 세 줄이 다 있어야 산다
# 본문 요구: 내장 체인은 커널이 부르지만 사용자 체인은 선언(-N)·규칙(-A)·호출(-j)이 다 있어야 실행된다.
#           선언(-N) 누락 시 미생성, 호출(-j) 누락 시 목록에는 보여도 패킷이 닿지 않는 죽은 코드가 된다.
# 타입 스펙: type-process — 단계마다 [역할 · 명령 · 빠지면] 의미 슬롯 반복.
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 584
d = D(W, H, "iptables · BUILT-IN vs USER CHAIN",
      "체인은 어떻게 존재하게 되는가",
      "내장 체인은 커널이 부르지만 사용자 체인은 선언(-N)·규칙(-A)·호출(-j) 세 줄이 다 있어야 실행된다. "
      "선언이 없으면 체인이 생기지 않고, 호출이 빠지면 목록엔 보여도 아무 패킷도 닿지 않는다.",
      lead="선언(-N) 없으면 미생성 · 호출(-j) 없으면 목록엔 보여도 죽은 코드")

# 상단 대조 띠 — [패킷:바이트] 카운터 한글 풀이 포함
BY, BH, HALFW = 96, 80, 424
for i, (lab, dump, note, col) in enumerate([
    ("내장 체인 5개", ":PREROUTING ACCEPT [93:5148]", "정책 있음 · [패킷:바이트] · 커널 호출", INFO),
    ("사용자 체인", ":KUBE-SERVICES - [0:0]", "정책 자리 - · [패킷:바이트] · 끝나면 복귀", MUTED),
]):
    x = 24 + i * (HALFW + 24)
    d.box(x, BY, HALFW, BH, PAPER2, RULE, 1.0)
    d.t(x + 16, BY + 24, ddx.fit(lab, 13, 200, f"band {lab}"), 13, col, KR, "start", 600)
    d.t(x + 16, BY + 46, ddx.fit(dump, 12, HALFW - 32, f"dump {dump}"), 12, INK, MONO, "start")
    d.t(x + 16, BY + 68, ddx.fit(note, 12, HALFW - 32, f"note {note}"), 12, MUTED, KR, "start")

d.t(24, BY + BH + 28, "사용자 체인에 필요한 세 줄", 13, SOFT, KR, "start", 600)

STAGES = [
    ("선언", "이름만 있는 빈 체인", "-N KUBE-SERVICES", "체인 자체가 미생성", False),
    ("규칙", "체인 안에 넣는 줄", "-A KUBE-SERVICES -d ... -j SVC", "들어와도 할 일 없음", False),
    ("호출", "내장 체인에서 점프", "-A PREROUTING -j KUBE-SERVICES", "목록엔 보여도 죽은 코드", True),
]
SLOTS = ["역할", "명령", "빠지면"]
SX0, SW, SGAP, SY, SH = 24, 272, 28, 220, 292

for i, (title, makes, line, miss, focal) in enumerate(STAGES):
    x = SX0 + i * (SW + SGAP)
    col = ACC if focal else INK
    if focal:
        d.tone(x, SY, SW, SH, ACC, 8, "0E", 1.4)
    else:
        d.box(x, SY, SW, SH, PAPER2, RULE, 1.0, 8)
    d.t(x + 16, SY + 26, f"단계 {i+1}", 12, ACC if focal else MUTED, KR, "start", 600)
    d.t(x + 16, SY + 52, ddx.fit(title, 15, SW - 32, f"title {title}"), 15, col, KR, "start", 600)
    vals = [(makes, KR, 12, INK), (line, MONO, 11, INK), (miss, KR, 12, ACC if focal else MUTED)]
    for j, (slot, (val, fam, size, vc)) in enumerate(zip(SLOTS, vals)):
        sy = SY + 76 + j * 72
        d.line(x + 16, sy, x + SW - 16, sy, RULE, 0.8)
        d.t(x + 16, sy + 20, slot, 12, MUTED, KR, "start")
        d.t(x + 16, sy + 46, ddx.fit(val, size, SW - 32, f"{title}/{slot}"), size, vc, fam, "start")
    if i < len(STAGES) - 1:
        d.path(f"M {x+SW+4} {SY+SH/2} L {x+SW+SGAP-6} {SY+SH/2}", SOFT, 1.5, m="soft")

d.legend(528, [("내장 체인 — 커널이 호출", INFO), ("빠지면 죽은 코드", ACC)])
d.save("02-03.chain-comes-alive.svg")
print("ok chain-comes-alive")
