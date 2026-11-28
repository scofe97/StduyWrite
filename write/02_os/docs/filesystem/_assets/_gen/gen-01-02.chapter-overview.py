# 01-02 학습 목표 뒤 전체 지도 — 자리, 링크, 순서 세 절을 읽는 순서로 잇는다.
# 타입 스펙: type-process — 절마다 같은 의미 슬롯(번호 · 이름 · 핵심)이 반복되고 화살표가 읽는 순서를 나른다.
#           축약: 주체(lane)가 없는 단계 지도라 카드 한 줄 stride 로 놓는다(저장소 chapter-overview 관례).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 880, 316
d = D(W, H, "02_OS · FILESYSTEM · 01-02",
      "단위 파일이 놓이고 켜지기까지",
      "1절의 네 자리에서 출발해 2절의 .wants/ 링크를 거쳐 3절의 target 그래프에서 켜지는 전체 흐름 지도.",
      "자리에 놓인 단위가 링크로 target 에 걸리고 그래프의 순서대로 켜집니다")

CW, CH, GAP, X0, Y0 = 248, 148, 36, 28, 108
cards = [
    ("§1", "단위 파일의 네 자리", ["패키지 · 직접 빌드", "관리자 · 런타임"]),
    ("§2", "target 과 .wants/ 링크", ["enable · 링크 만들기", "start · 지금 켜기"]),
    ("§3", "부팅 target 과 순서", ["Wants · 끌어오기", "After · 순서 정하기"]),
]
for i in range(2):
    x = X0 + i * (CW + GAP) + CW
    d.arrow([(x, Y0 + CH // 2), (x + GAP - 2, Y0 + CH // 2)], MUTED, "ar", 1.4)
for i, (num, title, subs) in enumerate(cards):
    x = X0 + i * (CW + GAP); focal = (i == 1)
    if focal:
        d.o.append(f'<rect x="{x}" y="{Y0}" width="{CW}" height="{CH}" rx="8" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, Y0, CW, CH, PAPER2, RULE, 1.0, 8)
    d.t(x + 20, Y0 + 32, num, 12, ACC if focal else SOFT, MONO, "start", 600)
    d.t(x + 20, Y0 + 64, title, 16, ACC if focal else INK, KR, "start", 600)
    d.t(x + 20, Y0 + 96, subs[0], 13, MUTED, KR, "start")
    d.t(x + 20, Y0 + 118, subs[1], 13, MUTED, KR, "start")
d.legend(272, [("enable 대 start 가 갈리는 곳", ACC)])
d.save("01-02.chapter-overview.svg")
