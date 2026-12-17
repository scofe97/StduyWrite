# 12-01 §5 — 같은 호스트 아래 pathType(Exact·Prefix)에 따른 경로 분기.
# 값 출처: 12-01 §5 (api.example.com, /quote Exact -> quote, /questions Prefix -> quiz, /quotes 미매칭).
# 타입 스펙: type-flowchart
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, BAD, MUTED, INK, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 488
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §5",
    "한 호스트 아래에서 경로와 pathType이 가른다",
    "api.example.com으로 들어온 요청을 L7 프록시가 path와 pathType으로 판정해 "
    "quote·quiz 서비스로 보내거나 미매칭 처리한다.",
    "host: api.example.com — 최장 일치 우선, 길이가 같으면 Exact 우선",
)

REQS = [
    ("GET /quote", "정확 일치 대상", 148),
    ("GET /questions/5", "하위 요소 포함", 244),
    ("GET /quotes", "복수형 오타", 340),
]
for t, s, y in REQS:
    d.box(24, y - 32, 200, 64, PAPER2, INFO, 1.1, 6)
    d.t(124, y - 6, t, 12, INFO, MONO, "middle", 600)
    d.t(124, y + 16, s, 12, MUTED, KR)
    d.path(f"M 224 {y} L 260 {y}", MUTED, 1.4)

d.path(f"M 260 {REQS[0][2]} L 260 {REQS[-1][2]}", MUTED, 1.4)
d.path("M 260 244 L 300 244", MUTED, 1.5, m="ar")

# L7 프록시
d.box(304, 200, 168, 88, PAPER2, RULE, 1.1, 6)
d.t(388, 236, "L7 프록시", 14, INK, KR, "middle", 600)
d.t(388, 260, "경로 규칙 판정", 12, MUTED, KR)

# 분기선
d.path("M 472 244 L 512 244", MUTED, 1.3)
d.path(f"M 512 {REQS[0][2]} L 512 {REQS[-1][2]}", MUTED, 1.3)

RULES = [
    ("path: /quote", "Exact", "quote", OK, 148),
    ("path: /questions", "Prefix", "quiz", OK, 244),
    (None, None, "미매칭 → 404·defaultBackend", BAD, 340),
]
for t, pt, svc, c, y in RULES:
    if t:
        d.path(f"M 512 {y} L 556 {y}", c, 1.4, m="ok")
        d.box(560, y - 32, 184, 64, PAPER2, c, 1.1, 6)
        d.t(652, y - 6, t, 12, c, MONO, "middle", 600)
        d.t(652, y + 16, f"pathType: {pt}", 11, MUTED, MONO)
        d.path(f"M 744 {y} L 788 {y}", c, 1.4, m="ok")
        d.box(792, y - 32, 144, 64, PAPER2, c, 1.1, 6)
        d.t(864, y - 6, svc, 13, c, MONO, "middle", 600)
        d.t(864, y + 16, "ClusterIP", 12, MUTED, MONO)
    else:
        d.path(f"M 512 {y} L 556 {y}", c, 1.4, m="bad", dash="5 4")
        d.box(560, y - 28, 376, 56, PAPER2, c, 1.1, 6)
        d.t(748, y + 5, svc, 13, c, KR, "middle", 600)

ddx.focal_tag(d, 388, 396, "최장 일치 우선 · 동률 시 Exact", 280)

d.legend(440, [("요청 경로", INFO), ("매칭 서비스", OK), ("미매칭", BAD), ("우선순위 기준", ACC)])
d.save("12-01-path-based-routing.svg")
print("ok path-based-routing")
