# 12-01 §1 — 같은 패킷, 다른 가시 범위 (L4 커널 vs L7 프록시).
# 값 출처: 12-01 §1 (src 203.0.113.7, dst 11.22.33.44:80, GET /quote, Host: api.example.com).
# 타입 스펙: type-layers
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 940, 480
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §1",
    "같은 패킷인데 보이는 층이 다르다",
    "커널은 IP와 TCP 헤더까지만 읽고, L7 프록시는 그 안의 HTTP 요청 줄과 Host 헤더까지 읽는다.",
    "api.example.com/quote 요청 한 장의 계층별 가시 범위",
)

LAY = [
    ("IP 헤더", "src 203.0.113.7 · dst 11.22.33.44"),
    ("TCP 헤더", "dst port 80"),
    ("HTTP", "GET /quote · Host: api.example.com"),
]


def stack(cx, title, lit, note, note_c):
    d.t(cx, 124, title, 13, ACC if lit == 3 else SOFT, KR, "middle", 600)
    bw = 384
    for i, (nm, val) in enumerate(LAY):
        y = 144 + i * 80
        on = i < lit
        if on and i == 2:
            d.tone(cx - bw // 2, y, bw, 68, ACC, r=6, op="14", sw=1.4)
            tc, vc = ACC, ACC
        elif on:
            d.box(cx - bw // 2, y, bw, 68, PAPER2, RULE, 1.1, 6)
            tc, vc = INK, MUTED
        else:
            d.box(cx - bw // 2, y, bw, 68, PAPER, RULE, 0.8, 6)
            tc, vc = SOFT, SOFT
        d.t(cx, y + 26, nm, 13, tc, KR, "middle", 600)
        d.t(cx, y + 48, val if on else "미열람 (커널 비가시 영역)", 12, vc, MONO if on else KR)
    d.t(cx, 404, note, 13, note_c, KR, "middle", 600)


stack(244, "커널이 읽는 범위 · L4", 2, "/quote · /questions 구분 불가", MUTED)
stack(696, "프록시가 읽는 범위 · L7", 3, "Host · 경로·쿠키 분기 가능", ACC)

d.legend(432, [("커널 가시 층 (L4)", MUTED), ("프록시 추가 가시 층 (L7)", ACC)])
d.save("12-01-l4-vs-l7-visibility.svg")
print("ok l4-vs-l7-visibility")
