# 12-01 §2 — 컨트롤러(설정 동기화)와 L7 프록시(트래픽 집행)의 역할 분리.
# 값 출처: 12-01 §2 (Ingress·Service·EndpointSlice, nginx.conf/xDS, GET /quote, 10.244.1.10:80).
# 타입 스펙: type-architecture
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 536
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §2",
    "설정을 만드는 쪽과 트래픽을 나르는 쪽",
    "Ingress 컨트롤러는 API 서버를 watch해 프록시 설정을 생성하고, L7 프록시는 그 설정으로 "
    "클라이언트 HTTP 요청을 파드 IP로 라우팅한다.",
    "11장 Service와 같은 분업 — 선언 · 감시자 · 집행자",
)

# 제어 평면 밴드
ddx.band(d, 100, 256, "제어 평면 · 설정 동기화", x=24, w=912)
d.box(48, 140, 240, 80, PAPER2, INFO, 1.1, 6)
d.t(168, 170, "API 서버", 14, INFO, KR, "middle", 600)
d.t(168, 194, "Ingress·Service·EndpointSlice", 11, MUTED, MONO)

d.box(360, 140, 240, 80, PAPER2, RULE, 1.1, 6)
d.t(480, 170, "Ingress 컨트롤러", 14, INK, KR, "middle", 600)
d.t(480, 194, "규칙 → 프록시 설정 변환", 12, MUTED, KR)

d.box(672, 140, 240, 80, PAPER2, RULE, 1.1, 6)
d.t(792, 170, "프록시 설정", 14, INK, KR, "middle", 600)
d.t(792, 194, "nginx.conf · xDS API", 12, MUTED, MONO)

d.path("M 288 180 L 356 180", MUTED, 1.5, m="ar")
d.t(322, 166, "watch", 12, SOFT, MONO)
d.path("M 600 180 L 668 180", MUTED, 1.5, m="ar")
d.t(634, 166, "반영", 12, SOFT, KR)

# 데이터 평면 밴드
ddx.band(d, 312, 472, "데이터 평면 · 요청 처리", x=24, w=912)
d.box(48, 352, 240, 80, PAPER2, RULE, 1.1, 6)
d.t(168, 382, "클라이언트", 14, INK, KR, "middle", 600)
d.t(168, 406, "GET /quote", 12, MUTED, MONO)

d.tone(360, 352, 240, 80, ACC, r=6, op="14", sw=1.4)
d.t(480, 382, "L7 프록시", 14, ACC, KR, "middle", 600)
d.t(480, 406, "HTTP 파싱·라우팅", 12, ACC, KR)

d.box(672, 352, 240, 80, PAPER2, OK, 1.1, 6)
d.t(792, 382, "백엔드 파드", 14, OK, KR, "middle", 600)
d.t(792, 406, "10.244.1.10:80", 12, MUTED, MONO)

d.path("M 288 392 L 356 392", MUTED, 1.5, m="ar")
d.path("M 600 392 L 668 392", OK, 1.5, m="ok")
d.t(634, 378, "직통", 12, OK, KR)

# 설정 -> 프록시 반영 화살표 (밴드 사이 여유 공간 통과)
d.path("M 792 220 L 792 292 L 480 292 L 480 348", ACC, 1.5, m="acc", dash="6 4")
d.t(636, 280, "동적 갱신 · reload", 12, ACC, KR)

d.legend(492, [("API 선언물", INFO), ("트래픽 집행자", ACC), ("파드 목적지", OK)])
d.save("12-01-ingress-controller-role.svg")
print("ok ingress-controller-role")
