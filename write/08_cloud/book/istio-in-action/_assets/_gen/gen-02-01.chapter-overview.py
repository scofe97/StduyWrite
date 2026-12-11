# 02-01 본문 정리 앞 전체 지도 — 절 여섯을 읽는 순서로 잇는다.
# 본문: "칸마다 절 번호와 그 절의 요점 하나를 적었습니다", "색이 붙은 칸이 이 장의 결론이 놓이는 자리".
#       「설치에서 다크 런치까지」: "앞의 네 절은 … 차례로 보입니다. 뒤의 두 절이 배포와 릴리스를 가르는 결론과 그 실습입니다."
# 타입 스펙: type-process — 절마다 같은 의미 슬롯(번호 · 이름 · 요점)이 반복되고 화살표가 읽는 순서를 나른다.
#           축약: 주체(lane)가 없는 단계 지도라 레인 대신 묶음 두 개(준비 넷 / 결론·실습)로 행을 가른다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W = 960
X0, GAP = 48, 20
# 묶음 1: 준비 넷을 한 행에, 묶음 2: 결론과 실습을 넓은 두 칸에.
CW1 = (W - 2 * X0 - 3 * GAP) / 4
CW2 = (W - 2 * X0 - GAP) / 2
CH = 104
Z1Y, Z2Y = 128, 128 + CH + 40 + 72          # 묶음 테두리 위쪽 y
R1Y, R2Y = Z1Y + 24, Z2Y + 24               # 카드 y
prep = [
    ("§1", "설치가 남기는 것", "데이터 플레인은 아직 없음"),
    ("§2", "컨트롤 플레인 아홉 책임", "istiod 한곳에 위임"),
    ("§3", "의도에서 Envoy 설정까지", "의도 → 프록시별 설정 번역"),
    ("§4", "블랙박스 관측의 경계", "추적 헤더 전파는 앱 몫"),
]
tail = [
    ("§5", "배포와 릴리스를 가른다", "올리기 ≠ 트래픽 흘리기 · 유료 고객은 마지막", True),
    ("§6", "릴리스 전 상태의 매니페스트", "전량 v1 고정 subset + 헤더 매칭 다크 런치", False),
]
LEGY = R2Y + CH + 24 + 40
H = LEGY + 40

d = D(W, H, "ISTIO IN ACTION · 02-01",
      "배포와 릴리스를 가르는 첫 실습 — 읽는 순서",
      "2장 노트의 절 여섯을 읽는 순서로 이은 지도. 위 묶음의 네 절은 설치 뒤 무엇이 서고 무엇을 istiod 에 맡기며 "
      "관측이 어디까지인지를 세우는 준비이고, 아래 묶음의 §5 가 배포와 릴리스를 가르는 결론, §6 이 그 구분을 매니페스트로 만드는 실습이다.",
      "위의 넷은 준비이고 §5 가 이 장이 세우려는 구분입니다")

def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{INK}05" '
               f'stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    tw = len(label) * 12 + 16
    d.o.append(f'<rect x="{x + 12}" y="{y - 10}" width="{tw}" height="20" fill="{PAPER}"/>')
    d.t(x + 20, y + 5, label, 13, MUTED, KR, "start", 600)

def card(x, y, w, num, title, point, focal=False):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{CH}" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, w, CH, PAPER2, RULE, 1.0, 8)
    d.t(x + 16, y + 26, num, 12, ACC if focal else MUTED, MONO, "start", 600)
    d.t(x + 16, y + 54, title, 14, ACC if focal else INK, KR, "start", 600)
    d.t(x + 16, y + 82, point, 12, MUTED, KR, "start")

zone(X0 - 16, Z1Y, W - 2 * X0 + 32, CH + 48, "준비 — 무엇이 서고 무엇을 맡기는가")
zone(X0 - 16, Z2Y, W - 2 * X0 + 32, CH + 48, "결론과 실습 — 무엇을 아직 흘리지 않는가")

for i, (num, title, point) in enumerate(prep):
    x = X0 + i * (CW1 + GAP)
    card(x, R1Y, CW1, num, title, point)
    if i < len(prep) - 1:
        d.arrow([(x + CW1, R1Y + CH / 2), (x + CW1 + GAP - 2, R1Y + CH / 2)], MUTED, "ar", 1.4)

# §4 → §5: §4 아래에서 내려와 §5 위로 들어간다.
x4 = X0 + 3 * (CW1 + GAP) + CW1 / 2
# 아래 묶음 이름 글자를 관통하지 않도록 §5 의 오른쪽 끝 가까이로 들어간다.
x5 = X0 + CW2 - 48
my = Z1Y + CH + 48 + (Z2Y - (Z1Y + CH + 48)) / 2
d.path(f"M {x4} {R1Y + CH} L {x4} {my} L {x5} {my} L {x5} {R2Y - 2}", MUTED, 1.4, m="ar")

for j, (num, title, point, focal) in enumerate(tail):
    x = X0 + j * (CW2 + GAP)
    card(x, R2Y, CW2, num, title, point, focal)
d.arrow([(X0 + CW2, R2Y + CH / 2), (X0 + CW2 + GAP - 2, R2Y + CH / 2)], MUTED, "ar", 1.4)

d.legend(LEGY, [("이 장이 세우려는 구분", ACC)])
d.save("02-01.chapter-overview.svg")
