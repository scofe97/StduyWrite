# 13-03 전체 지도 — 게이트웨이 가시성 사다리와 네 독립 축
# 타입 스펙: type-dp-security-matrix
# 1차원 가시성 스펙트럼(상단 3구간)과 독립된 4개 장 축(하단 4카드)을 화살표 없이 격자 대비한다.
# 모든 좌표는 4의 배수이며, viewBox 폭 920 으로 본문 한글 가독성을 확보한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 444
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-03",
    "게이트웨이 가시성 사다리와 네 확장 축",
    "게이트웨이가 이해하는 프로토콜 계층에 따라 라우팅 범위가 달라지는 가시성 사다리와 13-03 편의 독립된 네 확장 축을 정리한 개요 도식입니다.",
    lead="위 사다리는 계층별 가시성 스펙트럼이고, 아래 네 칸은 서로 독립된 13-03 의 네 주제입니다",
)

# 1. 상단 1차원 가시성 스펙트럼 (L7 가시 -> SNI -> L4 불투명)
d.box(24, 96, 872, 160, PAPER, RULE, 0.9, 8)
d.t(40, 118, "가시성 사다리 — 게이트웨이가 읽는 계층", 12, MUTED, KR, "start", 600)
d.t(880, 118, "L7 가시  <--->  L4 불투명", 11, SOFT, KR, "end")

RUNGS = [
    ("HTTP · gRPC 가시", "Terminate · Re-encrypt", "경로 · 헤더 · 메서드 라우팅", OK),
    ("SNI 호스트명만 가시", "TLS Passthrough", "호스트명 라우팅 · 가중치", WARN),
    ("페이로드 비가시", "TCP · UDP", "포트 전달 · 가중치 분할", INFO),
]

CARD_W, CARD_H, GAP = 264, 104, 24
START_X = 40
for i, (head, sub, scope, col) in enumerate(RUNGS):
    x = START_X + i * (CARD_W + GAP)
    cx = x + CARD_W // 2
    d.box(x, 136, CARD_W, CARD_H, PAPER2, col, 1.2, 6)
    d.t(cx, 164, head, 14, col, KR, "middle", 600)
    d.t(cx, 190, sub, 12, INK, MONO, "middle")
    d.t(cx, 218, scope, 12, MUTED, KR, "middle")

# 2. 하단 4개 독립 축 (순서 없음 — 화살표 생략, §3 크로스 NS 정본 focal 1곳)
d.t(24, 284, "13-03 네 축 (독립 주제)", 12, MUTED, KR, "start", 600)

AXES = [
    ("1절 · TLS 3패턴", "Terminate · Passthrough", "BackendTLSPolicy", OK, False),
    ("2절 · 멀티 프로토콜", "TCP · UDP · gRPC", "조용한 실패 3양상", WARN, False),
    ("3절 · 크로스 NS", "allowedRoutes", "ReferenceGrant v1", ACC, True),
    ("4절 · GAMMA 메시", "parentRefs: Service", "동서 L7 라우팅", INFO, False),
]

AX_W, AX_H, AX_GAP = 208, 84, 12
for i, (title, line1, line2, col, is_focal) in enumerate(AXES):
    x = 24 + i * (AX_W + AX_GAP)
    cx = x + AX_W // 2
    if is_focal:
        d.tone(x, 296, AX_W, AX_H, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(x, 296, AX_W, AX_H, PAPER2, col, 1.1, 6)
    d.t(cx, 322, title, 13, col, KR, "middle", 600)
    d.t(cx, 346, line1, 11, INK, MONO, "middle")
    d.t(cx, 368, line2, 12, MUTED, KR, "middle")

d.legend(396, [("L7 가시 · TLS", OK), ("SNI · 프로토콜", WARN), ("L4 · 동서 메시", INFO), ("경계 허가 핵심", ACC)])
d.save("13-03.chapter-overview.svg")
print("ok")
