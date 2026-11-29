# 01-01 §1 Preference 가 Customer 를 부를 때 호출자가 보는 증상 하나와 원인 후보 여섯.
# 본문: 원인 후보 여섯 중 셋은 Customer 쪽, 셋은 둘 사이 네트워크 쪽이고 호출자는 구분하지 못한다.
# 타입 스펙: type-architecture — 호출자 · 상대 · 사이 네트워크. 원인은 놓이는 자리에 붙인다. 초점 1(호출자).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, BAD, PAPER2, RULE, KR, MONO

d = D(1000, 460, "ISTIO IN ACTION · 01-01 §1", "호출자에게 보이는 것은 느린 응답 하나",
      "Preference 서비스가 Customer 서비스를 호출했는데 응답이 느리다. 원인 후보는 네트워크 쪽 셋과 "
      "Customer 쪽 셋이며 호출자는 여섯을 구분하지 못한다.",
      "원인이 놓일 수 있는 자리는 둘, 후보는 여섯입니다")

d.tone(48, 112, 200, 72, ACC)
d.t(148, 142, "Preference 서비스", 14, INK, KR, "middle", 600)
d.t(148, 164, "여섯을 구분 못 함", 13, ACC)
d.box(752, 112, 200, 72)
d.t(852, 153, "Customer 서비스", 14, INK, KR, "middle", 600)

d.arrow([(248, 132), (752, 132)], MUTED, "ar", 1.4)
d.t(500, 122, "호출", 13, MUTED)
d.arrow([(752, 164), (248, 164)], BAD, "bad", 1.6)
d.t(500, 184, "느린 응답", 13, BAD, KR, "middle", 600)

def group(x, w, head, items, cx):
    d.line(cx, 196, cx, 228, SOFT, 1.0, "3 4")
    d.o.append(f'<rect x="{x}" y="228" width="{w}" height="196" rx="8" fill="none" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    d.t(x + 16, 250, head, 13, MUTED, KR, "start", 600)
    for i, s in enumerate(items):
        y = 264 + i * 52
        d.box(x + 16, y, w - 32, 40)
        d.t(x + w / 2, y + 25, s, 13, INK)

group(320, 360, "네트워크 쪽", ["방화벽의 트래픽 지연", "네트워크 혼잡", "하드웨어 장애로 우회 중"], 500)
group(720, 248, "Customer 쪽", ["과부하", "서비스 버그", "네트워크 카드 장애"], 852)
d.save("01-01.unknowable-cause.svg")
