# 00-03 §7 검증된 신원이 두 자리에 담기고 그것으로 판정한다.
# 값 근거(본문 00-03 §7, Istio 1.32.0 pilot/pkg/security/authz/model·authn/policy_applier.go, Envoy rbac_filter.cc):
#   - 필터 둘: JWT 인증 필터(envoy.filters.http.jwt_authn, RequestAuthentication 이 설정), 피어 인증 필터(PeerAuthentication 이 설정, 인바운드 mTLS).
#   - 위치: 요청이 지나는 홉 순서 — JWT 는 인그레스 게이트웨이, 피어 인증은 게이트웨이와 webapp 사이(본문 §7).
#   - 담기는 자리 1: filter metadata(jwt_authn 페이로드) — Request principal, Request authentication claims(예: exp·group·iat·iss·sub).
#   - 담기는 자리 2: mTLS 연결의 피어 인증서 — Principal(SAN URI), Namespace(그 URI 의 ns/ 구간). 인가 필터(Envoy RBAC)가 연결에서 직접 읽는다.
#   - 소비: 인가 필터가 순서대로 평가(1. 커스텀 → 2. 거부 → 3. 허용 → 4. catch-all).
#   - 관측: istioctl proxy-config log ... --level rbac:debug — 로그의 ssl(피어 인증서)·dynamicMetadata(JWT).
# 타입 스펙: type-data-flow — 데이터가 단계를 지나며 담기고 마지막에 소비되는 것이 논점이다.
#           흐름 칸과 그 아래 담기는 자리 둘을 함께 그린다.
#           축약: 인가 필터 넷은 한 칸 안에 순서대로 적어 흐름 칸 수를 늘리지 않는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, PAPER2, RULE, KR, MONO

W, H = 1000, 694
d = D(W, H, "ISTIO IN ACTION · 00-03 §7",
      "인가 필터는 신원을 직접 검증하지 않는다",
      "신원 조건은 앞 단계가 검증해 남긴 JWT 메타데이터와 피어 인증서만 인가 필터가 읽는다. 그래서 정책이 맞아도 그 값이 비면 "
      "걸릴 근거가 없다. 색이 붙은 상자가 요청 신원이 담기는 자리다.",
      "신원 조건이 기대대로 안 걸리면 정책보다 이 두 자리를 먼저 봅니다")

BW, BH, BY = 260, 104, 140
B1X, B2X = 64, 372


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def stage(x, label, cfg, flt, where):
    d.box(x, BY, BW, BH, PAPER2, RULE, 1.0, 6)
    d.t(x + BW / 2, BY + 28, label, 14, INK, KR, "middle", 600)
    d.t(x + BW / 2, BY + 52, cfg, 12, MUTED, kr(cfg), "middle")
    d.t(x + BW / 2, BY + 72, flt, 12, MUTED, kr(flt), "middle")
    d.t(x + BW / 2, BY + 94, where, 13, SOFT, KR, "middle", 600)


stage(B1X, "JWT 인증 필터", "RequestAuthentication 이 설정", "envoy.filters.http.jwt_authn", "인그레스 게이트웨이")
stage(B2X, "피어 인증 필터", "PeerAuthentication 이 설정", "인바운드 필터 체인의 mTLS", "게이트웨이 → webapp 홉")

MY = BY + BH / 2
d.arrow([(18, MY), (B1X - 2, MY)], MUTED, "ar", 1.4)
d.t(40, MY - 12, "요청", 13, MUTED, KR, "middle", 600)
d.arrow([(B1X + BW + 2, MY), (B2X - 2, MY)], MUTED, "ar", 1.4)
d.arrow([(B2X + BW + 2, MY), (690, MY)], MUTED, "ar", 1.4)

# 신원이 담기는 자리 둘
SY, SH = 320, 176
A_X, A_W = 28, 330
P_X, P_W = 372, 260

# 자리 1 — filter metadata (JWT)
d.tone(A_X, SY, A_W, SH, ACC, 6, "14", 1.4)
d.t(48, SY + 28, "filter metadata", 14, ACC, MONO, "start", 600)
d.t(48, SY + 60, "Request principal", 12, INK, MONO, "start", 600)
d.t(48, SY + 84, "Request authentication claims", 12, INK, MONO, "start", 600)
d.line(48, SY + 100, A_X + A_W - 20, SY + 100, RULE, 0.8, "3 4")
d.t(48, SY + 122, "예: JWT 클레임", 12, SOFT, KR, "start")
d.t(48, SY + 144, "auth@istioinaction.io", 12, MUTED, MONO, "start")
d.t(48, SY + 164, "exp · group · iat · iss · sub", 12, MUTED, MONO, "start")

# 자리 2 — 연결의 피어 인증서 (mTLS)
d.tone(P_X, SY, P_W, SH, ACC, 6, "14", 1.4)
d.t(P_X + 20, SY + 28, "연결의 피어 인증서", 14, ACC, KR, "start", 600)
d.t(P_X + 20, SY + 60, "Principal", 12, INK, MONO, "start", 600)
d.t(P_X + 100, SY + 60, "인증서의 SAN URI", 13, MUTED, KR, "start")
d.t(P_X + 20, SY + 84, "Namespace", 12, INK, MONO, "start", 600)
d.t(P_X + 100, SY + 84, "그 URI 의 ns/ 구간", 13, MUTED, KR, "start")
d.line(P_X + 20, SY + 100, P_X + P_W - 14, SY + 100, RULE, 0.8, "3 4")
d.t(P_X + 20, SY + 122, "예: 호출자 신원", 12, SOFT, KR, "start")
d.t(P_X + 20, SY + 144, "spiffe://cluster.local", 12, MUTED, MONO, "start")
d.t(P_X + 20, SY + 164, "/ns/istioinaction/sa/catalog", 12, MUTED, MONO, "start")

# 필터 -> 자리 (값이 담기는 방향)
d.arrow([(B1X + BW / 2, BY + BH), (B1X + BW / 2, SY - 2)], ACC, "acc", 1.4)
d.t(B1X + BW / 2 + 14, 276, "뽑아서 담는다", 13, ACC, KR, "start", 600)
d.arrow([(B2X + BW / 2, BY + BH), (B2X + BW / 2, SY - 2)], ACC, "acc", 1.4)
d.t(B2X + BW / 2 + 14, 276, "연결에 남는다", 13, ACC, KR, "start", 600)

# 소비하는 쪽
AX = 692
d.tone(AX, BY, 280, 316, INFO, 6, "14", 1.2)
d.t(AX + 20, BY + 28, "인가 필터", 14, INFO, KR, "start", 600)
d.t(AX + 20, BY + 52, "읽기만 한다", 13, MUTED, KR, "start")
ORDER = ["1. 커스텀", "2. 거부", "3. 허용", "4. catch-all"]
for i, o in enumerate(ORDER):
    y = BY + 84 + i * 56
    d.box(AX + 20, y, 240, 34, PAPER2, RULE, 1.0, 4)
    d.t(AX + 36, y + 22, o, 13, INK, KR, "start", 600)
    if i < len(ORDER) - 1:
        d.arrow([(AX + 140, y + 34), (AX + 140, y + 54)], MUTED, "ar", 1.2)

# 두 자리 -> 인가 필터 (값을 읽는 방향). 아래 띠에서 합쳐 인가 필터 밑면으로 올라간다.
BUS = SY + SH + 24
d.path(f"M {A_X + A_W / 2} {SY + SH} L {A_X + A_W / 2} {BUS} L {AX + 140} {BUS} L {AX + 140} {BY + 316 + 2}",
       INFO, 1.4, m="info")
d.path(f"M {P_X + P_W / 2} {SY + SH} L {P_X + P_W / 2} {BUS}", INFO, 1.4)
d.t(AX - 40, BUS - 8, "읽는다", 13, INFO, KR, "start", 600)

d.t(28, 556, "관측: istioctl proxy-config log ... --level rbac:debug 의 ssl · dynamicMetadata", 13, MUTED, KR, "start")
d.t(28, 580, "회색 화살표는 요청이 가는 방향, 주황은 값이 담기는 방향, 파랑은 값을 읽는 방향이다", 13, MUTED, KR, "start")
d.legend(610, [("요청 신원이 담기는 자리", ACC), ("그것을 읽기만 하는 쪽", INFO)])
d.save("00-03.filter-metadata.svg")
print("ok filter-metadata")
