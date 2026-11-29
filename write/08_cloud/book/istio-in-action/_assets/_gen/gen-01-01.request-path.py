# 01-01 §4 사이드카 형태의 요청 경로 — 앱 → Envoy → (네트워크) → Envoy → 상류 앱.
# 타입 스펙: type-deployment — Pod 둘에 무엇이 놓이고 요청이 어디를 지나는가. 초점 1(보내는 쪽 Envoy).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, KR, MONO

d = D(1000, 340, "ISTIO IN ACTION · 01-01 §4", "요청이 두 사이드카를 지나는 길",
      "애플리케이션은 요청을 같은 Pod 의 Envoy 에 넘기고, Envoy 가 상류와의 통신을 처리한다.",
      "네트워킹 기능은 애플리케이션 프로세스 밖의 Envoy 에 있습니다")

def pod(x, label):
    d.o.append(f'<rect x="{x}" y="112" width="408" height="192" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    d.o.append(f'<rect x="{x + 12}" y="105" width="52" height="14" fill="{PAPER}"/>')
    d.t(x + 18, 115, label, 8, SOFT, MONO, "start", 600)

pod(24, "POD A"); pod(568, "POD B")
d.box(44, 148, 136, 120); d.t(112, 213, "애플리케이션", 14, INK, KR, "middle", 600)
d.tone(236, 148, 176, 120, ACC)
d.t(324, 176, "Envoy", 15, INK, KR, "middle", 600)
for i, s in enumerate(["재시도·타임아웃", "서킷 브레이킹", "로드밸런싱·보안", "메트릭 수집"]):
    d.t(324, 200 + i * 19, s, 13, MUTED)
d.box(588, 148, 176, 120)
d.t(676, 213, "Envoy", 15, INK, KR, "middle", 600)
d.box(820, 148, 136, 120)
d.t(888, 206, "상류 서비스", 14, INK, KR, "middle", 600)
d.t(888, 228, "애플리케이션", 13, MUTED)

d.arrow([(180, 208), (236, 208)], MUTED, "ar", 1.6)
d.arrow([(412, 208), (588, 208)], ACC, "acc", 1.8)
d.arrow([(764, 208), (820, 208)], MUTED, "ar", 1.6)
d.t(500, 194, "네트워크", 13, MUTED)
d.save("01-01.request-path.svg")
