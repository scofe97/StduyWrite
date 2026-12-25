# 13-01 §1 — Ingress 단일 오브젝트 집중 vs Gateway API Route 분리와 RBAC 경계
# 타입 스펙: type-dependency
# 여러 팀의 HTTPRoute 가 하나의 공유 Gateway 로 수렴(fan-in: 2 in)하고 각자 Service 에 의존하는 구조를
# Ingress 단일 오브젝트 의존 구조와 상하 트랙으로 대조한다.
# 모든 좌표는 4의 배수, viewBox 폭 920, 한글 라벨 12px 이상으로 가독성을 확보한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 512
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-01",
    "Ingress 단일 객체와 Gateway API 역할 분리",
    "Ingress는 호스트·TLS·경로 규칙이 한 오브젝트에 모여 RBAC을 나눌 수 없지만, "
    "Gateway API는 Gateway와 팀별 Route를 분리해 여러 Route가 한 Gateway로 수렴하는 의존 구조를 만듭니다.",
    lead="결정 주체와 변경 빈도가 다른 진입점과 경로 규칙을 분리해 RBAC 경계를 조직 경계와 맞춥니다",
)

# ---- 상단 트랙: Ingress (y=92..236) ----
d.box(24, 92, 872, 144, PAPER, RULE, 0.9, 8)
d.t(40, 114, "A. Ingress — 단일 오브젝트에 진입점·규칙 혼합", 12, WARN, KR, "start", 600)

# Ingress box
d.tone(44, 128, 296, 92, WARN, r=6, op="12", sw=1.2)
d.t(192, 150, "Ingress (단일 객체)", 13, WARN, KR, "middle", 600)
d.t(192, 170, "host: api.example.com · tls: secret", 11, INK, MONO, "middle")
d.t(192, 188, "/orders -> orders · /payments -> payments", 11, MUTED, MONO, "middle")
d.t(192, 208, "플랫폼 팀 + 앱 팀 권한 충돌", 12, WARN, KR, "middle")

# Fan-out arrows (Ingress -> 2 Services)
d.path("M 340 174 L 424 174", WARN, 1.4)
d.path("M 424 150 L 424 198", WARN, 1.4)
d.arrow([(424, 150), (478, 150)], WARN, "warn")
d.arrow([(424, 198), (478, 198)], WARN, "warn")

for nm, cy in (("orders", 150), ("payments", 198)):
    d.box(480, cy - 20, 144, 40, PAPER2, INFO, 1.1, 6)
    d.t(552, cy + 4, f"Service: {nm}", 12, INK, MONO, "middle", 600)

# 결과 배지
d.tone(660, 144, 216, 60, WARN, r=6, op="14", sw=1.1)
d.t(768, 168, "RBAC 단위 분리 불가", 13, WARN, KR, "middle", 600)
d.t(768, 190, "경로 수정 권한 = 전체 객체", 12, MUTED, KR, "middle")

# ---- 하단 트랙: Gateway API (y=252..444) ----
d.box(24, 252, 872, 192, PAPER, RULE, 0.9, 8)
d.t(40, 274, "B. Gateway API — Route 분리 · 공유 수렴 (fan-in)", 12, OK, KR, "start", 600)

# GatewayClass
d.box(44, 300, 128, 96, PAPER2, INFO, 1.1, 6)
d.t(108, 334, "GatewayClass", 12, INFO, MONO, "middle", 600)
d.t(108, 356, "istio", 12, INK, MONO, "middle")
d.t(108, 378, "인프라 제공자", 12, MUTED, KR, "middle")

# Gateway (shared dependency, 2 in fan-in badge)
d.box(204, 294, 168, 108, PAPER2, INFO, 1.2, 6)
d.o.append(f'<rect x="328" y="300" width="38" height="16" rx="3" fill="{ACC}22" stroke="{ACC}" stroke-width="0.9"/>')
d.t(347, 312, "2 in", 10, ACC, MONO, "middle", 600)
d.t(288, 332, "Gateway", 13, INFO, MONO, "middle", 600)
d.t(288, 354, "플랫폼 팀 소유", 12, INK, KR, "middle")
d.t(288, 376, "host · port · TLS · IP", 11, MUTED, MONO, "middle")

# Gateway -> GatewayClass
d.arrow([(204, 348), (174, 348)], INFO, "info")

# Two HTTPRoutes (focal ACC)
ROUTES = [
    ("HTTPRoute · orders ns", "주문 팀만 수정", "Service: orders", 318),
    ("HTTPRoute · payments ns", "결제 팀만 수정", "Service: payments", 386),
]
for title, team, svc, cy in ROUTES:
    d.path(f"M 436 {cy} L 396 {cy}", ACC, 1.4)
    d.tone(436, cy - 26, 196, 52, ACC, r=6, op="14", sw=1.4)
    d.t(534, cy - 4, title, 12, ACC, MONO, "middle", 600)
    d.t(534, cy + 16, team, 12, INK, KR, "middle")
    d.arrow([(632, cy), (670, cy)], OK, "ok")
    d.box(672, cy - 20, 136, 40, PAPER2, INFO, 1.1, 6)
    d.t(740, cy + 4, svc, 11, INK, MONO, "middle", 600)

# Fan-in vertical trunk into Gateway right edge
d.path("M 396 318 L 396 386", ACC, 1.4)
d.arrow([(396, 352), (374, 352)], ACC, "acc")
d.t(396, 430, "parentRefs", 11, ACC, MONO, "middle", 600)
d.t(652, 430, "backendRefs", 11, OK, MONO, "middle", 600)

# Right isolation badge
d.tone(820, 300, 64, 96, OK, r=6, op="14", sw=1.1)
d.t(852, 336, "RBAC", 12, OK, MONO, "middle", 600)
d.t(852, 358, "팀 격리", 12, OK, KR, "middle", 600)
d.t(852, 378, "NS 공유", 12, MUTED, KR, "middle")

d.legend(464, [
    ("인프라 · Service", INFO),
    ("분리된 Route (focal)", ACC),
    ("팀 격리 · 연결", OK),
    ("단일 객체 충돌", WARN),
])

d.save("13-01-ingress-vs-gateway-api.svg")
print("ok")
