# 13-03 §1 — TLS 세 방식(Terminate · Passthrough · Re-encrypt) 경로 비교
# 타입 스펙: type-flowchart
# 클라이언트 HTTPS 요청이 리스너 프로토콜과 BackendTLSPolicy 유무에 따라 세 경로로 갈라지는 흐름을 상하 트랙으로 대조한다.
# 모든 좌표는 4의 배수이며, viewBox 폭 920 으로 본문 가독성을 유지한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 524
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-03",
    "TLS 종료 · 패스스루 · 재암호화 경로 비교",
    "클라이언트 HTTPS 요청이 Terminate, Passthrough, BackendTLSPolicy Re-encrypt 세 경로에서 어느 지점에 복호화되고 어떤 Route 로 이어지는지 비교합니다.",
    lead="게이트웨이가 어디서 암호화를 풀고 다시 맺는지에 따라 리스너 프로토콜과 Route · Policy 조합이 갈립니다",
)

# 시작 트리거
d.tone(24, 88, 224, 28, INFO, r=14, op="14", sw=1.1)
d.t(136, 106, "시작: 클라이언트 HTTPS 요청", 12, INFO, KR, "middle", 600)

TRACKS = [
    (
        132,
        "A. Terminate   (protocol: HTTPS · tls.mode: Terminate)",
        ("A1 TLS", "A2 평문", "A3 HTTP"),
        ("게이트웨이", "TLS 종료 · HTTP 파싱", OK, False),
        ("HTTPRoute", "경로 · 헤더 라우팅", OK, False),
        ("백엔드 파드", "평문 HTTP 수신", OK),
        "ok",
    ),
    (
        248,
        "B. Passthrough   (protocol: TLS · tls.mode: Passthrough)",
        ("B1 TLS", "B2 SNI", "B3 원본 TLS"),
        ("게이트웨이", "복호화 생략 · SNI 판독", WARN, False),
        ("TLSRoute", "SNI 호스트 라우팅", WARN, False),
        ("백엔드 파드", "직접 TLS 종료", WARN),
        "warn",
    ),
    (
        364,
        "C. Re-encrypt   (protocol: HTTPS + BackendTLSPolicy)",
        ("C1 TLS", "C2 L7", "C3 새 TLS"),
        ("게이트웨이", "1차 종료 · L7 처리", OK, False),
        ("BackendTLSPolicy", "HTTPRoute · SAN 검증", ACC, True),
        ("백엔드 파드", "재암호화 TLS 수신", OK),
        "acc",
    ),
]

for ty, header, arrows, gw, route, backend, mk in TRACKS:
    d.box(24, ty, 872, 100, PAPER, RULE, 0.9, 8)
    d.t(40, ty + 22, header, 12, MUTED, MONO, "start", 600)

    ny = ty + 34
    nh = 54
    cy = ny + nh // 2  # ty + 61

    # 1) 클라이언트 (oval rx=18)
    d.box(40, ny, 128, nh, PAPER2, INFO, 1.1, 18)
    d.t(104, ny + 24, "클라이언트", 13, INFO, KR, "middle", 600)
    d.t(104, ny + 42, "HTTPS", 11, MUTED, MONO, "middle")

    # 화살표 1
    d.path(f"M 168 {cy} L 236 {cy}", INFO, 1.4, m="info")
    d.t(202, cy - 8, arrows[0], 11, INFO, MONO, "middle", 600)

    # 2) 게이트웨이
    gw_t, gw_s, gw_c, _ = gw
    d.box(240, ny, 184, nh, PAPER2, gw_c, 1.1, 6)
    d.t(332, ny + 24, gw_t, 13, gw_c, KR, "middle", 600)
    d.t(332, ny + 42, gw_s, 12, MUTED, KR, "middle")

    # 화살표 2
    ac2 = OK if mk == "ok" else (WARN if mk == "warn" else ACC)
    d.path(f"M 424 {cy} L 492 {cy}", ac2, 1.4, m=mk)
    d.t(458, cy - 8, arrows[1], 11, ac2, KR, "middle", 600)

    # 3) Route / Policy (Track C focal 1곳)
    rt_t, rt_s, rt_c, rt_focal = route
    if rt_focal:
        d.tone(496, ny, 176, nh, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(496, ny, 176, nh, PAPER2, rt_c, 1.1, 6)
    d.t(584, ny + 24, rt_t, 13, rt_c, MONO, "middle", 600)
    d.t(584, ny + 42, rt_s, 12, MUTED, KR, "middle")

    # 화살표 3
    d.path(f"M 672 {cy} L 740 {cy}", ac2, 1.4, m=mk)
    d.t(706, cy - 8, arrows[2], 11, ac2, KR, "middle", 600)

    # 4) 백엔드 파드
    bk_t, bk_s, bk_c = backend
    d.box(744, ny, 136, nh, PAPER2, bk_c, 1.1, 6)
    d.t(812, ny + 24, bk_t, 13, bk_c, KR, "middle", 600)
    d.t(812, ny + 42, bk_s, 12, MUTED, KR, "middle")

d.legend(476, [("클라이언트", INFO), ("L7 가시 · 종료", OK), ("SNI만 · 통과", WARN), ("재암호화 정책", ACC)])
d.save("13-03-tls-terminate-vs-passthrough.svg")
print("ok")
