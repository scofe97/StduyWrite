# 12-02 §1 — API 단계는 무조건 통과하고 최종 차단은 클러스터 밖에서 일어난다
# API 서버 2단계는 무조건 통과(OK), 컨트롤러·프록시 2단계는 구현별 상이(WARN), 최종 차단은 브라우저 접속(focal)이다.
# 타입 스펙: type-flowchart — 관문 다섯을 차례로 지나며 판정하는 사슬. 앞 둘은 무조건 통과, 다음 둘은 구현별 상이, 마지막에서만 최종 차단된다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, MUTED, SOFT, PAPER2, KR, MONO

W, H = 920, 384
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-02",
    "최종 검증 주체가 클러스터 밖에 있다",
    "API 서버는 인증서 SAN 과 host 규칙의 일치를 보지 않는다. 컨트롤러 처리는 구현마다 다르며, "
    "최종 차단은 브라우저가 SAN 과 신뢰 체인을 대조할 때 일어난다.",
    "인증서 SAN 은 *.example.com, host 규칙은 kiada.other.com",
)

STEPS = [
    ("kubectl apply", ["성공"], MONO, OK),
    ("kubectl get ing", ["정상 표시"], MONO, OK),
    ("Ingress 컨트롤러", ["구현별 상이", "경고·기본 cert 대체"], KR, WARN),
    ("L7 프록시 응답", ["불일치 cert 또는", "기본 cert 제시"], KR, WARN),
]
BW, BH, GP = 152, 88, 20
X0, Y0 = 24, 128
CX = [X0 + BW // 2 + i * (BW + GP) for i in range(4)]

for cx, (t, subs, fam, col) in zip(CX, STEPS):
    d.box(cx - BW // 2, Y0, BW, BH, PAPER2, col, 1.1, 6)
    if len(subs) == 1:
        d.t(cx, Y0 + 36, t, 13, col, fam, "middle", 600)
        d.t(cx, Y0 + 60, subs[0], 12, MUTED, KR, "middle")
    else:
        d.t(cx, Y0 + 26, t, 13, col, fam, "middle", 600)
        d.t(cx, Y0 + 50, subs[0], 12, MUTED, KR, "middle")
        d.t(cx, Y0 + 70, subs[1], 12, MUTED, KR, "middle")

MID_Y = Y0 + BH // 2  # 172
for a, b in zip(CX, CX[1:]):
    d.path(f"M {a + BW // 2 + 4} {MID_Y} L {b - BW // 2 - 6} {MID_Y}", MUTED, 1.4, m="ar")

# 마지막 관문(브라우저 접속, focal)
FX = X0 + 4 * (BW + GP)  # 712
FW = W - 24 - FX         # 184
d.path(f"M {CX[3] + BW // 2 + 4} {MID_Y} L {FX - 6} {MID_Y}", ACC, 1.5, m="acc")
d.o.append(
    f'<rect x="{FX}" y="{Y0 - 6}" width="{FW}" height="{BH + 12}" rx="6" '
    f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
)
FCX = FX + FW // 2
d.t(FCX, Y0 + 20, "브라우저 접속", 13, ACC, KR, "middle", 600)
d.t(FCX, Y0 + 42, "ERR_CERT_", 11, ACC, MONO, "middle")
d.t(FCX, Y0 + 58, "COMMON_NAME_INVALID", 11, ACC, MONO, "middle")
d.t(FCX, Y0 + 78, "또는 신뢰 실패 차단", 12, MUTED, KR, "middle")

# 앞 두 관문(API 서버)과 중간 두 관문(컨트롤러·프록시)을 각각 묶는 수평 대괄호
BY = Y0 + BH + 16  # 232
B1X1, B1X2 = X0, CX[1] + BW // 2             # 24..348
B2X1, B2X2 = CX[2] - BW // 2, CX[3] + BW // 2  # 368..692
d.path(f"M {B1X1} {BY} L {B1X1} {BY + 10} L {B1X2} {BY + 10} L {B1X2} {BY}", OK, 1.2)
d.t((B1X1 + B1X2) // 2, BY + 32, "API 서버: SAN 미검증", 12, MUTED, KR, "middle")
d.path(f"M {B2X1} {BY} L {B2X1} {BY + 10} L {B2X2} {BY + 10} L {B2X2} {BY}", WARN, 1.2)
d.t((B2X1 + B2X2) // 2, BY + 32, "컨트롤러·프록시: 구현별 상이", 12, MUTED, KR, "middle")

d.legend(H - 52, [("API 단계 무조건 통과", OK), ("구현별 상이(경고·대체 가능)", WARN), ("최종 차단 자리 (focal)", ACC)])
d.save("12-02-cert-host-mismatch-silent-failure.svg")
print("ok")
