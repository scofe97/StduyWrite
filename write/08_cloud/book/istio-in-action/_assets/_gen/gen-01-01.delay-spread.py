# 01-01 §1 ACME — 서비스 B 가 느려지면 서비스 A 도 특정 요청에서 함께 느려진다.
# 타입 스펙: type-architecture — 요청 두 갈래 · 서비스 A · 서비스 B. 초점은 번지는 경로(bad).
import sys; sys.path.insert(0, ".")
from dd import D, MUTED, INK, BAD, KR

d = D(1000, 320, "ISTIO IN ACTION · 01-01 §1", "B 의 지연이 A 로 번지는 모양",
      "서비스 B 가 느려지면 서비스 A 도 특정 요청에서 함께 느려진다.",
      "붉은 경로가 B 의 지연이 거슬러 올라오는 길입니다")

d.box(48, 112, 176, 56); d.t(136, 145, "특정 요청", 14, INK, KR, "middle", 600)
d.box(48, 216, 176, 56); d.t(136, 249, "다른 요청", 14, INK, KR, "middle", 600)
d.box(400, 112, 200, 160); d.t(500, 196, "서비스 A", 15, INK, KR, "middle", 600)
d.tone(776, 112, 176, 56, BAD)
d.t(864, 136, "서비스 B", 14, INK, KR, "middle", 600)
d.t(864, 156, "느려짐", 13, BAD)

d.arrow([(224, 140), (400, 140)], BAD, "bad", 1.8)
d.t(312, 128, "함께 느려짐", 13, BAD, KR, "middle", 600)
d.arrow([(600, 140), (776, 140)], BAD, "bad", 1.8)
d.t(688, 128, "B 호출", 13, BAD)
d.arrow([(224, 244), (400, 244)], MUTED, "ar", 1.4)
d.save("01-01.delay-spread.svg")
