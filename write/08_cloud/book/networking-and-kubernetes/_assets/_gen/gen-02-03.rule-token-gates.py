# 02-03.rule-token-gates — 규칙 한 줄을 1~5 토큰으로 쪼개 관문과 타깃을 보인다
# 본문 요구: iptables -t nat -S KUBE-SEP-2MJG2J3URJK2NCRL 원본 한 줄을 1~5 번호로 나눠
#           -p tcp 만 조건 필터링, -m comment·-m tcp 는 항상 참(통과), 마지막 -j DNAT 만 헤더를 바꾼다.
# 타입 스펙: type-flowchart — 1~5 관문 흐름, 조건 불일치 분기(아래 왼쪽), DNAT 변환 결과(아래 오른쪽).
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 696
d = D(W, H, "ONE iptables RULE · GATES THEN ONE TARGET",
      "규칙 한 줄은 관문의 연속 — 조건 통과 후 타깃 하나만 패킷을 바꾼다",
      "맨 위 원본 한 줄의 1~5 토막이 아래 1~5 칸과 짝을 이룬다. "
      "2번만 조건으로 거르고 3·4번은 항상 참으로 통과하며, 5번 -j DNAT 만 목적지를 바꾼다.",
      lead="위 1~5 토막이 아래 1~5 칸과 대응 · 3·4번은 항상 참(통과) · 헤더 변경은 5번 -j 하나뿐")

BW, BH, GAP = 160, 100, 28
CX = [44 + BW // 2 + i * (BW + GAP) for i in range(5)]           # 124 312 500 688 876 (모두 4의 배수)
CY, SKIP_CY = 376, 552
STRIP_Y, CHIP_Y, BAR_Y = 204, 172, 216

ddx.band(d, 100, 624, "원본: iptables -t nat -S KUBE-SEP-2MJG…")

# ── 원본 한 줄 (1~5 중복 없이 분리) ──
SEG = [
    ("-A KUBE-SEP-2MJG…",                        "1", SOFT),
    ("-p tcp",                                    "2", INFO),
    ('-m comment --comment "…"',                  "3", SOFT),
    ("-m tcp",                                    "4", SOFT),
    ("-j DNAT --to-destination 10.244.1.66:8080", "5", ACC),
]

CW, SEG_GAP, X0 = 13 * 0.62, 18, 48
x = X0
for txt, num, c in SEG:
    w = len(txt) * CW
    d.o.append(f'<rect x="{x-6:.0f}" y="{BAR_Y-2}" width="{w+12:.0f}" height="3" rx="1.5" fill="{c}"/>')
    d.t(x, STRIP_Y, txt, 13, INK if c is ACC else MUTED, MONO, "start")
    d.chip(x + w / 2, CHIP_Y, num, c)
    x += w + SEG_GAP
assert x < W - 20, f"원본 한 줄 넘침: {x:.0f}px"

d.t(48, 148, "실제 규칙 한 줄 (토큰 1~5)", 13, SOFT, KR, "start", 600)

# ── 1~5 칸 ──
STAGE = ["속할 체인", "조건 검사", "항상 참(통과)", "항상 참(통과)", "패킷 변경"]
NODES = [
    ("-A KUBE-SEP-…", "규칙 배치 위치", "조건·동작 아님", False),
    ("-p tcp", "프로토콜 대조", "유일한 필터", False),
    ("-m comment", "사람용 메모", "항상 참(통과)", False),
    ("-m tcp", "추가 옵션 없음", "항상 참(통과)", False),
    ("-j DNAT", "목적지 교체", "10.244.1.66:8080", True),
]
for cx, s in zip(CX, STAGE):
    d.t(cx, 292, s, 13, SOFT, KR, "middle", 600)

for cx, (t, s, tag, focal), (_, num, c) in zip(CX, NODES, SEG):
    x0, y0 = cx - BW // 2, CY - BH // 2
    if focal:
        d.o.append(f'<rect x="{x0}" y="{y0}" width="{BW}" height="{BH}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc = ACC
    else:
        d.box(x0, y0, BW, BH, PAPER2, RULE, 1.1, 6)
        tc = INK
    d.chip(x0 + 18, y0 - 14, num, c)
    d.t(cx, CY - 18, ddx.fit(t, 12, BW - 14, t), 12, tc, MONO, "middle", 600)
    d.t(cx, CY + 6, ddx.fit(s, 13, BW - 12, s), 13, MUTED, KR)
    is_mono = all(ord(ch) < 128 or ch in '·-.:→' for ch in tag)
    d.t(cx, CY + 30, ddx.fit(tag, 12 if is_mono else 13, BW - 10, tag),
        12 if is_mono else 13, ACC if focal else SOFT, MONO if is_mono else KR)

for i in range(4):
    a, b = CX[i] + BW // 2, CX[i + 1] - BW // 2
    d.path(f"M {a+4} {CY} L {b-6} {CY}", MUTED, 1.4, m="ar")

# ── 분기 1: 2번 불일치 시 건너뜀 ──
d.box(CX[1] - 112, SKIP_CY - 44, 224, 88, PAPER2, RULE, 1.1, 6)
d.t(CX[1], SKIP_CY - 12, "규칙 전체 건너뜀", 13, MUTED, KR, "middle", 600)
d.t(CX[1], SKIP_CY + 10, "뒤 토큰 미평가", 13, MUTED, KR)
d.t(CX[1], SKIP_CY + 32, "헤더 불변 · 다음 줄로", 12, SOFT, KR)
d.path(f"M {CX[1]} {CY+BH//2+4} L {CX[1]} {SKIP_CY-44-8}", MUTED, 1.4, m="ar", dash="6 5")
d.t(CX[1] + 12, (CY + BH // 2 + SKIP_CY - 44) // 2 + 4, "TCP 아님", 13, MUTED, KR, "start")

# ── 분기 2: 5번 DNAT → 패킷 주소 변화 (5번 카드에서 아래 박스로 연결선 명시) ──
BX, BY, BBW, BGAP = 492, SKIP_CY, 200, 64
d.path(f"M {CX[4]} {CY+BH//2+4} L {CX[4]} {BY-44-8}", ACC, 1.6, m="acc")
d.t(CX[4] - 12, (CY + BH // 2 + BY - 44) // 2 + 4, "조건 충족", 13, ACC, KR, "end")

for i, (lab, val, c) in enumerate((
    ("규칙 적용 전", "dst 10.96.192.224:8080", MUTED),
    ("5번 DNAT 적용 후", "dst 10.244.1.66:8080", ACC),
)):
    x0 = BX + i * (BBW + BGAP)
    d.box(x0, BY - 44, BBW, 88, PAPER2, c if c is ACC else RULE, 1.2 if c is ACC else 1.1, 6)
    d.t(x0 + BBW // 2, BY - 12, lab, 13, c, KR, "middle", 600)
    d.t(x0 + BBW // 2, BY + 16, val, 12, c, MONO)
d.path(f"M {BX+BBW+6} {BY} L {BX+BBW+BGAP-8} {BY}", ACC, 1.6, m="acc")
d.t(BX + BBW + BGAP // 2, BY - 12, "-j DNAT", 11, ACC, MONO)

d.legend(644, [("패킷 변경 자리", ACC), ("유일한 조건", INFO), ("항상 참 · 자리 표시", SOFT)])
d.save("02-03.rule-token-gates.svg")
print("ok rule-token-gates")
