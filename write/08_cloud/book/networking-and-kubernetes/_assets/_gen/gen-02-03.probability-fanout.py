# 02-03.probability-fanout — KUBE-SVC 위에서부터 평가되는 규칙과 조건부 확률 계산
# 본문 요구: 첫 마킹 규칙은 비종결(계속 평가, WARN)이고, 확률 1/3 → 1/2 → 무조건이 곱셈으로 각각 1/3 몫이 된다.
# 타입 스펙: type-nested — KUBE-SVC 경계와 KUBE-SEP 경계(focal ACC) 대조.
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 688
d = D(W, H, "KUBE-SVC · PROBABILITY FANOUT",
      "KUBE-SVC 체인을 위에서부터 — 마킹은 계속, 확률은 조건부",
      "첫 마킹 규칙은 비종결이라 통과 후 아래 확률 규칙이 이어진다. "
      "조건부 확률 1/3, 남은 2/3×1/2, 마지막 1/3이 모여 세 백엔드가 1/3씩 받는다.",
      lead="첫 마킹 줄은 비종결(계속 평가) · 확률은 달라도 누적 몫은 셋 다 1/3")

LW, LH, RW, RH = 340, 60, 344, 60
LX, RX = 224, 688
LEFT  = (32, 152, 384, 444)       # 내부 박스 54..394, 여유 22px
RIGHT = (492, 248, 392, 348)      # 내부 박스 516..860, 여유 24px
LCY = [228, 324, 420, 516]        # stride 96, gap 36, 세로 화살표 30px
RCY = LCY[1:]


def bx(cx, cy, w, h, t, s, tag, c=None, focal=False):
    x, y = cx - w // 2, cy - h // 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc = ACC
    else:
        d.box(x, y, w, h, PAPER2, c or RULE, 1.1, 6)
        tc = c or INK
    d.t(x + 14, cy - 6, ddx.fit(t, 12, w // 2 + 12, t), 12, tc, KR, "start", 600)
    is_mono_s = all(ord(ch) < 128 or ch in '·!' for ch in s)
    d.t(x + 14, cy + 16, ddx.fit(s, 11 if is_mono_s else 12, w - 120, s),
        11 if is_mono_s else 12, MUTED, MONO if is_mono_s else KR, "start")
    is_mono_tag = all(ord(ch) < 128 or ch in '·-×=/' for ch in tag)
    d.t(x + w - 14, cy + 4, ddx.fit(tag, 11 if is_mono_tag else 12, w // 2, tag),
        11 if is_mono_tag else 12, ACC if focal else (c or SOFT),
        MONO if is_mono_tag else KR, "end", 600 if focal else 400)


ddx.band(d, 100, 616, "확률이 다른 이유 · 앞 규칙에서 탈락한 몫만 다음 규칙이 나눔", x=20, w=880)

for (rx, ry, rw, rh), lab, c in [
    (LEFT,  "KUBE-SVC-LOLE4… — 위에서부터 평가", INFO),
    (RIGHT, "KUBE-SEP 체인 — DNAT 목적지 교체", ACC),
]:
    d.o.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" '
               f'fill="{c}06" stroke="{c}" stroke-width="1.2" stroke-dasharray="7 6"/>')
    lw = ddx.textw_tight(lab, 12) + 20
    d.o.append(f'<rect x="{rx+14}" y="{ry+1}" width="{lw:.0f}" height="20" fill="{PAPER}"/>')
    d.t(rx + 24, ry + 15, lab, 12, c, KR, "start", 600)

# 첫 규칙: 조건부 마킹 (비종결 — WARN 으로 분리)
bx(LX, LCY[0], LW, LH, "첫 규칙 · 마킹(계속 평가)", "! -s 10.244.0.0/16", "KUBE-MARK-MASQ", WARN)
for cy, (t, s, tag) in zip(LCY[1:], [
    ("규칙 1", "--probability 0.33333333349", "-j SEP-2MJG…"),
    ("규칙 2", "--probability 0.50000000000", "-j SEP-R4KM…"),
    ("규칙 3", "확률 조건 없음 (나머지 전부)", "-j SEP-MIOV…"),
]):
    bx(LX, cy, LW, LH, t, s, tag)

# 세로 화살표 (30px >= 가로 112px / 4 = 28px → short advice 0건)
for a, b in zip(LCY, LCY[1:]):
    d.path(f"M {LX} {a + LH // 2 + 2} L {LX} {b - LH // 2 - 4}", MUTED, 1.4, m="ar")

for cy, (t, s, tag) in zip(RCY, [
    ("KUBE-SEP-2MJG…", "10.244.1.66:8080", "1 × 1/3 = 1/3"),
    ("KUBE-SEP-R4KM…", "10.244.1.67:8080", "2/3 × 1/2 = 1/3"),
    ("KUBE-SEP-MIOV…", "10.244.1.8:8080",  "1/3 × 1 = 1/3"),
]):
    bx(RX, cy, RW, RH, t, s, tag, ACC, focal=True)

for lcy, rcy, lab in zip(LCY[1:], RCY, ["1/3 적중", "남은 절반", "마지막 몫"]):
    d.path(f"M {LX + LW // 2 + 4} {lcy} L {RX - RW // 2 - 6} {rcy}", MUTED, 1.4, m="ar")
    d.t((LEFT[0] + LEFT[2] + RIGHT[0]) // 2, lcy - 12, lab, 12, MUTED, KR)

d.legend(632, [("평가 순서", INFO), ("비종결 마킹 · 계속 평가", WARN), ("DNAT 목적지 교체", ACC)])
d.save("02-03.probability-fanout.svg")
print("ok probability-fanout")
