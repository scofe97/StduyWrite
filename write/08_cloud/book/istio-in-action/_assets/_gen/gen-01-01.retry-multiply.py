# 01-01 §7 앱 재시도 2회(시도 3번)와 Istio 기본 재시도 2회(전송 3번)가 겹치면 하류 도달이 최대 9번.
# 두 쪽 재시도 조건에 모두 걸리는 실패라는 전제.
# 타입 스펙: type-tree — 요청 하나에서 앱 시도 셋, 시도마다 프록시 전송 셋으로 갈라진다. 초점 1(합계 9).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, KR

d = D(1000, 400, "ISTIO IN ACTION · 01-01 §7", "재시도가 곱해지는 모양",
      "애플리케이션이 세 번 시도하고 프록시가 시도마다 세 번 보내면 하류 서비스에는 최대 아홉 번 닿는다.",
      "두 쪽의 재시도 조건에 모두 걸리는 실패일 때의 최대치입니다")

d.t(280, 104, "애플리케이션의 시도", 13, MUTED, KR, "middle", 600)
d.t(588, 104, "시도마다 프록시의 전송", 13, MUTED, KR, "middle", 600)
d.box(24, 196, 112, 64); d.t(80, 233, "요청 1개", 14, INK, KR, "middle", 600)
for i, name in enumerate(["첫 시도", "앱 재시도 1", "앱 재시도 2"]):
    y = 120 + i * 84
    d.box(204, y, 152, 48); d.t(280, y + 29, name, 13, INK)
    d.path(f"M 136 228 L 168 228 L 168 {y + 24} L 202 {y + 24}", MUTED, 1.3, m="ar")
    d.arrow([(356, y + 24), (400, y + 24)], MUTED, "ar", 1.3)
    d.o.append(f'<rect x="400" y="{y - 4}" width="376" height="56" rx="8" fill="none" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    for j, s in enumerate(["첫 전송", "재시도 1", "재시도 2"]):
        x = 412 + j * 120
        d.box(x, y + 4, 112, 40); d.t(x + 56, y + 29, s, 13, INK)
    d.arrow([(776, y + 24), (820, y + 24)], ACC, "acc", 1.4)
d.tone(820, 116, 156, 224, ACC)
d.t(898, 196, "하류 서비스", 14, INK, KR, "middle", 600)
d.t(898, 232, "최대 3 × 3", 13, ACC)
d.t(898, 260, "9번 도달", 16, ACC, KR, "middle", 600)
d.save("01-01.retry-multiply.svg")
