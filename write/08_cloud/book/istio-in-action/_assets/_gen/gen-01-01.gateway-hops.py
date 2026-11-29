# 01-01 §6 내부 호출 하나의 경로 — API 게이트웨이를 거칠 때(두 홉)와 메시(프록시가 서비스 자리, 중앙 홉 없음, 지연은 남음).
# 타입 스펙: type-deployment — 같은 호출을 두 배치로 놓고 네트워크를 건너는 횟수를 센다. 초점 1(메시 경로).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, WARN, MUTED, SOFT, INK, KR, MONO

d = D(1000, 380, "ISTIO IN ACTION · 01-01 §6", "내부 호출 하나가 건너는 홉",
      "게이트웨이를 내부 API 에 쓰면 게이트웨이까지 한 번, 서비스까지 한 번 건넌다. 메시는 프록시가 서비스 자리에 있어 "
      "중앙 홉이 없지만 요청은 두 프록시를 지난다.",
      "굵은 화살표 하나가 네트워크를 건너는 홉 하나입니다")

def node(x, y, w, name, sub=None, c=None):
    if c: d.tone(x, y, w, 64, c)
    else: d.box(x, y, w, 64)
    if sub:
        d.t(x + w / 2, y + 28, name, 14, INK, KR, "middle", 600)
        d.t(x + w / 2, y + 49, sub, 13, c if c else MUTED)
    else:
        d.t(x + w / 2, y + 37, name, 14, INK, KR, "middle", 600)

d.t(24, 108, "내부 API 에 쓴 API 게이트웨이", 13, MUTED, KR, "start", 600)
node(24, 124, 176, "서비스 A")
node(404, 124, 192, "API 게이트웨이", "중앙 시스템", WARN)
node(800, 124, 176, "서비스 B")
d.arrow([(200, 156), (404, 156)], WARN, "warn", 2.2); d.t(302, 144, "홉 1", 13, WARN)
d.arrow([(596, 156), (800, 156)], WARN, "warn", 2.2); d.t(698, 144, "홉 2", 13, WARN)

d.t(24, 236, "서비스 메시", 13, ACC, KR, "start", 600)
def pod(x):
    d.o.append(f'<rect x="{x}" y="252" width="304" height="96" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
pod(24); pod(672)
node(40, 268, 136, "서비스 A")
node(176, 268, 136, "프록시", "처리 지연", ACC)
node(688, 268, 136, "프록시", "처리 지연", ACC)
node(824, 268, 136, "서비스 B")
d.arrow([(312, 300), (688, 300)], ACC, "acc", 2.2)
d.t(500, 288, "홉 1 · 중앙 게이트웨이 없음", 13, ACC)
d.save("01-01.gateway-hops.svg")
