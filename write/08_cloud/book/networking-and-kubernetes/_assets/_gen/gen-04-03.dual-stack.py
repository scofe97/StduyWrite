# 04-03.dual-stack — 서비스의 ipFamilyPolicy 와 클러스터 스택이 만나 결과가 정해진다
# 본문 요구: "기본값이 SingleStack 인 이유 … dual-stack 을 켜도 서비스가 저절로 주소 둘을 갖지 않게 하려는 것 …
#           옮겨 다닐 매니페스트라면 PreferDualStack … RequireDualStack 은 dual-stack 이라는 것을 아는 자리에서만"
# 타입 스펙: type-dp-security-matrix — 행이 ipFamilyPolicy 셋, 열이 클러스터 스택 둘. "어느 조합이 되고 안 되는가".
#           칸 색은 결과를 뜻한다(주소 하나 · 주소 둘 · 생성 실패). 손으로 쓴 SVG 를 2026-09-15 생성기로 옮겼다.
import re
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 472
d = D(W, H, "DUAL STACK · TWO LAYERS DECIDE TOGETHER",
      "서비스가 어느 계열로 뜨는지는 두 층이 함께 정한다",
      "클러스터가 dual-stack 인지와 서비스의 ipFamilyPolicy 가 무엇인지가 만나 결과가 정해지며, "
      "기본값 SingleStack 은 명시해서 고르기 전까지 서비스 동작을 바꾸지 않으려는 값이다.",
      lead="클러스터에 IPv6 를 켜는 결정과 서비스 하나의 계열 선택은 다른 층")

X0, GAP = 32, 16
COLS = [(280, "서비스가 고른 값"), (304, "클러스터가 단일 스택이면"), (304, "클러스터가 dual-stack 이면")]
HY, RY0, RH = 136, 152, 72
XS = []; x = X0
for i, (w, name) in enumerate(COLS):
    XS.append((x, w))
    d.t(x + w // 2, HY, name, 13, SOFT, KR, "middle", 600)
    x += w + GAP

ROWS = [("SingleStack", "기본값", OK, [("주소 하나", OK), ("주소 하나", OK)]),
        ("PreferDualStack", "옮겨 다닐 매니페스트", INFO, [("주소 하나|SingleStack 처럼 동작", OK), ("주소 둘", INFO)]),
        ("RequireDualStack", "dual-stack 확인된 자리", BAD, [("생성 실패|selector 없는 headless 는 예외", BAD), ("주소 둘", INFO)])]

for r, (pol, sub, pc, cells) in enumerate(ROWS):
    y = RY0 + r * (RH + GAP)
    cx0, cw = XS[0]
    d.box(cx0, y, cw, RH, PAPER2, RULE, 1.0, 6)
    d.t(cx0 + 20, y + 30, pol, 13, INK, MONO, "start", 600)
    d.t(cx0 + 20, y + 52, sub, 13, MUTED, KR, "start")
    for i, (txt, c) in enumerate(cells, 1):
        cx0, cw = XS[i]
        d.o.append(f'<rect x="{cx0}" y="{y}" width="{cw}" height="{RH}" rx="6" fill="{c}12" stroke="{c}" stroke-width="1.1"/>')
        main, _, note = txt.partition("|")
        if note:
            d.t(cx0 + cw // 2, y + 34, main, 13, c, KR, "middle", 600)
            d.t(cx0 + cw // 2, y + 56, note, 13, MUTED, KR, "middle")
        else:
            d.t(cx0 + cw // 2, y + 41, main, 13, c, KR, "middle", 600)

d.legend(424, [("주소 하나", OK), ("주소 둘", INFO), ("생성 실패", BAD)])
# dd.py·ddx.py 가 11~12px 로 찍는 부제·범례·띠 머리의 한글도 13px 로 올린다(공용 파일은 고치지 않는다)
d.o = [re.sub(r'font-size="1[0-2]"', 'font-size="13"', x) if re.search(r'>[^<]*[가-힣][^<]*</text>', x) else x
       for x in d.o]
d.save("04-03.dual-stack.svg")
print("ok dual-stack")
