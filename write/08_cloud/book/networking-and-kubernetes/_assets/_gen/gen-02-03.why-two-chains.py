# 02-03.why-two-chains — 확률은 한 줄에서 한 번만 굴리고, 뽑힌 KUBE-SEP 안에서 두 줄을 순차 평가한다
# 본문 요구: KUBE-SVC 와 KUBE-SEP 으로 나눈 이유는 확률을 한 번만 추첨해 헤어핀 마킹(-s <epIP>/32)과
#           DNAT(--to-destination <epIP>:8080)가 항상 같은 백엔드에 걸리게 하려는 것이다.
#           주소는 본문 kind 사례(10.244.1.66:8080, 10.244.1.67:8080)로 통일한다.
# 타입 스펙: type-flowchart — 합친 설계 vs 실제 설계 짝 추적.
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 676
d = D(W, H, "kube-proxy · WHY TWO CHAINS",
      "확률은 한 줄에서 한 번만 굴러간다",
      "합친 설계는 같은 확률을 두 번 굴려 마킹 대상(10.244.1.66)과 DNAT 대상(10.244.1.67)이 어긋난다. "
      "실제 설계는 한 번 뽑아 KUBE-SEP 로 점프한 뒤 확률 재추첨 없이 헤어핀 검사와 DNAT 를 순차 실행한다.",
      lead="뽑은 뒤 할 일이 두 줄이라 KUBE-SEP 으로 점프 — 헤어핀 마킹(-s)과 DNAT 가 같은 백엔드를 가리킴")

COLW, CX = 424, (236, 684)
HDR = [("합쳤다면 (오류)", "확률 2회 독립 추첨", BAD),
       ("실제 설계 (KUBE-SEP)", "확률 1회 추첨 후 점프", ACC)]
HY, HH = 100, 44
for i, (lab, sub, col) in enumerate(HDR):
    x = 24 + i * (COLW + 24)
    d.box(x, HY, COLW, HH, PAPER2, RULE, 1.0)
    d.t(x + 16, HY + 28, ddx.fit(lab, 13, 200, f"hdr {lab}"), 13, col, KR, "start", 600)
    d.t(x + COLW - 16, HY + 28, ddx.fit(sub, 12, 200, f"sub {sub}"), 12, MUTED, KR, "end")

NW = 324


def oval(cx, cy, txt, col=INK, h=42):
    d.o.append(f'<rect x="{cx-NW/2}" y="{cy-h/2}" width="{NW}" height="{h}" rx="20" '
               f'fill="{PAPER2}" stroke="{col}" stroke-width="1.2"/>')
    d.t(cx, cy + 5, ddx.fit(txt, 12, NW - 24, f"oval {txt}"), 12, col, KR, "middle", 600)


def step(cx, cy, txt, sub=None, col=RULE, tc=INK, h=52):
    d.box(cx - NW / 2, cy - h / 2, NW, h, PAPER2, col, 1.1, 6)
    if sub:
        d.t(cx, cy - 3, ddx.fit(txt, 12, NW - 20, f"step {txt}"), 12, tc, KR, "middle", 600)
        d.t(cx, cy + 16, ddx.fit(sub, 11, NW - 20, f"sub {sub}"), 11, MUTED, MONO)
    else:
        d.t(cx, cy + 5, ddx.fit(txt, 12, NW - 20, f"step {txt}"), 12, tc, KR)


def diamond(cx, cy, txt, hw=120, hh=28):
    d.o.append(f'<path d="M {cx} {cy-hh} L {cx+hw} {cy} L {cx} {cy+hh} L {cx-hw} {cy} z" '
               f'fill="{WARN}12" stroke="{WARN}" stroke-width="1.3"/>')
    d.t(cx, cy + 4, ddx.fit(txt, 12, hw * 1.5, f"dia {txt}"), 12, WARN, KR)


def down(cx, y1, y2, label=None, c=SOFT):
    d.path(f"M {cx} {y1} L {cx} {y2}", c, 1.4, m="soft" if c == SOFT else "acc")
    if label:
        d.t(cx + 12, (y1 + y2) / 2 + 4, label, 12, c, KR, "start")


# 왼쪽 — 합쳤다면 (사례 IP: .66 vs .67)
L = CX[0]
oval(L, 184, "ClusterIP 10.96.192.224:8080 도착")
down(L, 206, 232)
diamond(L, 260, "확률 1/3 추첨 · 1회차")
down(L, 288, 312, ".66 당첨")
step(L, 338, "헤어핀 마킹 (백엔드 A)", "-s 10.244.1.66/32 -j KUBE-MARK-MASQ")
down(L, 364, 388)
diamond(L, 416, "확률 1/3 추첨 · 2회차")
down(L, 444, 468, ".67 당첨")
step(L, 494, "DNAT (백엔드 B)", "--to-destination 10.244.1.67:8080")
down(L, 520, 548)
oval(L, 572, ".66 마킹 · .67 전송 (어긋남)", BAD)

# 오른쪽 — 실제 설계
R = CX[1]
oval(R, 184, "ClusterIP 10.96.192.224:8080 도착")
down(R, 206, 232)
diamond(R, 260, "확률 1/3 추첨 · 1회뿐")
down(R, 288, 312, ".66 당첨", ACC)
step(R, 338, "KUBE-SEP-2MJG… 점프", "-j KUBE-SEP-2MJG2J3URJK2NCRL", ACC, ACC)
down(R, 364, 392, None, ACC)
d.tone(R - NW / 2, 392, NW, 108, ACC, 6, "0E", 1.3)
d.t(R, 414, "확률 재추첨 없음 (순차 평가)", 12, ACC, KR, "middle", 600)
d.t(R, 440, "-s 10.244.1.66/32 -j KUBE-MARK-MASQ", 11, INK, MONO)
d.t(R, 462, "(헤어핀 조건 일치 시에만 마킹)", 12, MUTED, KR)
d.t(R, 484, "-p tcp -j DNAT 10.244.1.66:8080", 11, INK, MONO)
down(R, 500, 548, None, ACC)
oval(R, 572, "마킹 · DNAT 모두 10.244.1.66 일치", ACC)

d.legend(620, [("확률 추첨 자리", WARN), ("한 번 뽑아 점프하는 실제 경로", ACC), ("어긋난 결과", BAD)])
d.save("02-03.why-two-chains.svg")
print("ok why-two-chains")
