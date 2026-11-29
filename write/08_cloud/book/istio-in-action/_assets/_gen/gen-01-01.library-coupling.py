# 01-01 §3 라이브러리 방식의 세 제약 — JVM 구속, 언어를 바꿀 때의 재탐색, 여러 구현의 일관성.
# 본문: Hystrix → Ribbon(대개 함께) → Eureka(레지스트리 필요). NodeJS 라면 resilient·hystrixjs 같은 대응물을 찾고, 못 찾는 조합도 생긴다.
# 타입 스펙: type-dependency — 하나를 고르면 무엇이 따라오는가를 가로 사슬로 놓는다. 팬인 배지는 달지 않는다.
import sys; sys.path.insert(0, ".")
from dd import D, MUTED, SOFT, INK, BAD, WARN, KR

d = D(1000, 360, "ISTIO IN ACTION · 01-01 §3", "라이브러리 하나에 딸려 오는 것",
      "JVM 서비스가 Hystrix 를 고르면 Ribbon 과 Eureka 가 따라올 수 있다. NodeJS 서비스는 대응 패키지를 다시 찾아야 하고 "
      "대응물이 없는 조합도 생긴다. 여러 언어의 구현을 일관되게 유지하는 부담이 남는다.",
      "화살표는 하나를 고를 때 따라오는 다음 선택입니다")

def node(x, y, w, name, sub, c=None, dash=False):
    if dash:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="64" rx="6" fill="none" stroke="{c}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    elif c:
        d.tone(x, y, w, 64, c)
    else:
        d.box(x, y, w, 64)
    d.t(x + w / 2, y + 27, name, 14, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 48, sub, 13, c if c else MUTED)

d.t(32, 108, "첫째 · JVM 구속", 13, MUTED, KR, "start", 600)
node(32, 120, 168, "새 서비스", "Java·JVM 전제")
node(240, 120, 168, "Hystrix", "서킷 브레이킹")
node(448, 120, 168, "Ribbon", "로드밸런싱")
node(656, 120, 168, "Eureka", "서비스 레지스트리")
for a in (200, 408, 616):
    d.arrow([(a, 152), (a + 40, 152)], MUTED, "ar", 1.4)

d.t(32, 232, "둘째 · 언어 변경", 13, MUTED, KR, "start", 600)
node(32, 244, 168, "NodeJS 서비스", "사용자 대면 API")
node(240, 244, 376, "대응 패키지 다시 탐색·검증", "resilient · hystrixjs 같은 패키지")
node(656, 244, 168, "빈 조합", "대응물 없음", BAD, True)
d.arrow([(200, 276), (240, 276)], MUTED, "ar", 1.4)
d.arrow([(616, 276), (656, 276)], BAD, "bad", 1.4)

d.tone(856, 120, 112, 188, WARN)
d.t(912, 188, "셋째", 13, WARN, KR, "middle", 600)
d.t(912, 216, "모든 구현의", 13, INK, KR, "middle", 600)
d.t(912, 238, "일관성 유지", 13, INK, KR, "middle", 600)
d.save("01-01.library-coupling.svg")
