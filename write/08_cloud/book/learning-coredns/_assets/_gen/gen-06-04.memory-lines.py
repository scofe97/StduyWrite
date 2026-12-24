# 06-04 §2 「켜지 않는 이유가 둘」 — 두 모드의 메모리 선이 객체 수가 늘수록 벌어진다.
# 근거: Scaling_CoreDNS.md 추정식(MB) — default(insecure·disabled) = (Pods + Services)/1000 + 54,
#       autopath(pods verified) = (Pods + Services)/250 + 56.
#       2절 표의 기준 규모 계산점: 26k(파드 25k + 서비스 1k) → 80 / 160 MB, 52k(파드 50k + 서비스 2k) → 106 / 264 MB.
#       면접 문항의 32k 점은 답을 미리 보여 주지 않으려 찍지 않는다.
# 타입 스펙: type-line — 연속 x(객체 수)에 대한 두 계열의 추이와 그 사이 간격이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, RULE, INFO, KR, MONO

W, H = 880, 528
d = D(W, H, "LEARNING COREDNS · 06-04 §2",
      "객체가 늘수록 두 모드의 메모리가 벌어진다",
      "가로축은 파드와 서비스를 더한 객체 수, 세로축은 CoreDNS 인스턴스 하나의 메모리(MB)다. "
      "두 선은 2절 표의 기준 규모 계산점(26k·52k)을 지나며, pods verified 의 기울기가 네 배라서 차이가 벌어진다.",
      "주황 괄호가 52,000 개에서 벌어진 158 MB 차이입니다")

PX0, PX1, PY0, PY1 = 108, 756, 132, 404
XMAX, YMAX = 60, 300


def X(k):
    return PX0 + k * (PX1 - PX0) / XMAX


def Y(v):
    return PY1 - v * (PY1 - PY0) / YMAX


for g in (0, 100, 200, 300):
    d.line(PX0, Y(g), PX1, Y(g), RULE, 0.8)
    d.t(PX0 - 12, Y(g) + 4, str(g), 12, SOFT, MONO, "end")
d.t(PX0 - 12, Y(300) - 18, "MB", 12, SOFT, MONO, "end")
for k in (0, 10, 20, 30, 40, 50, 60):
    d.t(X(k), PY1 + 20, f"{k}k", 12, SOFT, MONO)
d.t(PX1, PY1 + 40, "파드 + 서비스 (개)", 12, MUTED, KR, "end")

# 기준 규모 26k · 52k 세로 보조선과 라벨
for k, top_v in ((26, 160), (52, 264)):
    d.line(X(k), Y(top_v) + 6, X(k), PY1, RULE, 0.9, "3 4")
    d.t(X(k) + 6, PY1 - 10, f"{k}k", 12, MUTED, MONO, "start", 600)

d.path(f"M {X(0)} {Y(54)} L {X(60)} {Y(60 + 54)}", INFO, 2.0)
d.path(f"M {X(0)} {Y(56)} L {X(60)} {Y(240 + 56)}", MUTED, 2.0)

for k, v, c in ((26, 80, INFO), (52, 106, INFO), (26, 160, INK), (52, 264, INK)):
    d.o.append(f'<circle cx="{X(k)}" cy="{Y(v)}" r="5" fill="{PAPER}" stroke="{c}" stroke-width="2"/>')
    if c == INK:
        d.t(X(k) - 10, Y(v) - 12, f"{v} MB", 12, c, MONO, "end", 600)
    elif v == 80:
        d.t(X(k) - 10, Y(v) + 22, f"{v} MB", 12, c, MONO, "end", 600)
    else:
        d.t(X(k) - 10, Y(v) - 12, f"{v} MB", 12, c, MONO, "end", 600)

bx = X(52) + 40
d.path(f"M {bx - 8} {Y(264)} L {bx} {Y(264)} L {bx} {Y(106)} L {bx - 8} {Y(106)}", ACC, 1.4)
d.t(bx + 10, (Y(264) + Y(106)) / 2 + 5, "158 MB 차이", 13, ACC, KR, "start", 600)

d.t(X(36) - 10, Y(4 * 36 + 56) - 24, "pods verified · 1,000개당 4 MB", 12, INK, KR, "end", 600)
d.t(X(42), Y(42 + 54) + 34, "pods insecure · disabled · 1,000개당 1 MB", 12, INFO, KR, "middle", 600)

d.t(20, 468, "점 넷 · 2절 표의 기준 규모 계산점(26k·52k) · 선 · Scaling_CoreDNS.md 추정식(MB)", 13, MUTED, KR, "start")

d.legend(488, [("pods verified", MUTED), ("pods insecure · disabled", INFO), ("벌어진 차이", ACC)])
d.save("06-04.memory-lines.svg")
