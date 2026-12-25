# 13-03 §3 — ReferenceGrant 의 반대 방향 허가 구조
# 타입 스펙: type-architecture
# 참조는 발신 네임스페이스에서 대상 네임스페이스로 뻗고, ReferenceGrant 허가는 대상 소유자 네임스페이스에서 반대 방향으로 발행됨을 보여 준다.
# 모든 좌표는 4의 배수이며, viewBox 폭 920 으로 본문 가독성을 유지한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 920, 436
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-03",
    "참조 방향과 소유자 허가 방향",
    "Route 나 Gateway 가 다른 네임스페이스의 Service 나 Secret 을 참조할 때, 소유자가 대상 네임스페이스에 ReferenceGrant 를 두어 반대 방향으로 허가하는 구조입니다.",
    lead="자기 자원을 소유한 네임스페이스에 ReferenceGrant 를 세워 무단 참조와 외부 노출을 차단합니다",
)

# 두 네임스페이스 존
d.box(24, 104, 372, 256, PAPER, RULE, 0.9, 8)
d.t(44, 128, "namespace: kiada (참조 발신)", 12, MUTED, KR, "start", 600)

d.box(524, 104, 372, 256, PAPER, RULE, 0.9, 8)
d.t(544, 128, "namespace: payments (대상 · 소유자)", 12, MUTED, KR, "start", 600)

# 상단 참조 발신 / 대상 노드
d.box(52, 148, 316, 68, PAPER2, INFO, 1.2, 6)
d.t(210, 176, "HTTPRoute · Gateway", 13, INFO, MONO, "middle", 600)
d.t(210, 198, "backendRefs · certificateRefs", 11, MUTED, MONO, "middle")

d.box(552, 148, 316, 68, PAPER2, OK, 1.2, 6)
d.t(710, 176, "Service · Secret", 13, OK, MONO, "middle", 600)
d.t(710, 198, "대상 자원 (소유자 관리)", 12, MUTED, KR, "middle")

# 1 참조 화살표 (좌 -> 우)
d.path("M 368 182 L 548 182", INFO, 1.6, m="info")
d.t(458, 168, "1 참조 요청", 12, INFO, KR, "middle", 600)

# 하단 ReferenceGrant (focal 1곳)
d.tone(552, 256, 316, 76, ACC, r=6, op="14", sw=1.4)
d.t(710, 284, "ReferenceGrant (v1)", 14, ACC, MONO, "middle", 600)
d.t(710, 308, "from: kiada  ·  to: Service / Secret", 11, INK, MONO, "middle")

# 2 허가 화살표 (우 -> 좌 직각 L자)
d.path("M 552 294 L 210 294 L 210 220", ACC, 1.6, m="acc")
d.t(458, 280, "2 소유자 허가", 12, ACC, KR, "middle", 600)
d.t(210, 326, "허가 부재 시 RefNotPermitted", 12, MUTED, KR, "middle")

d.legend(384, [("참조 발신", INFO), ("참조 대상", OK), ("소유자 허가", ACC)])
d.save("13-03-reference-grant-direction.svg")
print("ok")
