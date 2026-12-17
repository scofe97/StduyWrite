# 12-01 §7 — 규칙에 안 맞은 요청의 분기 (컨트롤러 기본 처리 대 defaultBackend).
# 값 출처: 12-01 §7 (GET /quotes, 컨트롤러 기본 처리, fun404 서비스, 3대 활용).
# 타입 스펙: type-flowchart
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, WARN, MUTED, INK, PAPER2, RULE, KR, MONO

W, H = 960, 444
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §7",
    "규칙에서 떨어진 요청의 행선지",
    "어느 규칙에도 맞지 않는 요청은 defaultBackend가 없으면 컨트롤러 구현에 따라 처리되고(대개 기본 404), "
    "지정하면 fun404 같은 전용 서비스로 모인다.",
    "GET /quotes — 어느 host·path 규칙에도 안 맞는 요청",
)

# 입력 -> 규칙 판정
d.box(24, 184, 184, 72, PAPER2, INFO, 1.1, 6)
d.t(116, 212, "미매칭 요청", 13, INFO, KR, "middle", 600)
d.t(116, 236, "GET /quotes", 12, MUTED, MONO)

d.path("M 208 220 L 256 220", MUTED, 1.5, m="ar")

d.box(260, 184, 188, 72, PAPER2, RULE, 1.1, 6)
d.t(354, 212, "규칙 판정", 13, INK, KR, "middle", 600)
d.t(354, 236, "host·path 불일치", 12, MUTED, KR)

# 위 갈래: defaultBackend 미지정
d.path("M 448 202 L 496 202 L 496 144 L 580 144", WARN, 1.4, m="warn", dash="5 4")
d.t(538, 132, "미지정", 12, WARN, KR)

d.box(584, 108, 352, 72, PAPER2, WARN, 1.1, 6)
d.t(760, 136, "컨트롤러 기본 처리", 13, WARN, KR, "middle", 600)
d.t(760, 160, "대개 기본 404 · 기본 백엔드", 12, MUTED, KR)

# 아래 갈래: defaultBackend 지정 (focal)
d.path("M 448 238 L 496 238 L 496 284 L 580 284", ACC, 1.5, m="acc")
d.t(538, 272, "지정", 12, ACC, KR)

d.tone(584, 240, 352, 132, ACC, r=6, op="14", sw=1.4)
d.t(760, 268, "defaultBackend · fun404", 14, ACC, MONO, "middle", 600)
d.t(760, 294, "친절한 404 · 오타 리다이렉트", 12, INK, KR)
d.t(760, 318, "누락 라우팅 규칙 관측 집계", 12, MUTED, KR)
d.t(760, 348, "spec.rules 비면 필수 지정", 12, ACC, KR)

d.legend(396, [("미매칭 요청", INFO), ("컨트롤러 기본 처리", WARN), ("defaultBackend 지정", ACC)])
d.save("12-01-default-backend.svg")
print("ok default-backend")
