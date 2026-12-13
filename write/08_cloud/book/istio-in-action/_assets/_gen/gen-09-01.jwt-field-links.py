# 09-01 §7 JWT 검증과 인가 정책이 필드로 서로를 찾아가는 길 — 필드 연결도.
# 본문: RequestAuthentication 이 selector 로 인그레스 게이트웨이를 고르고 jwtRules.issuer 로 토큰 발급자를
#       검증해 필터 메타데이터(iss/sub, claims)에 담는다. AuthorizationPolicy 는 그 requestPrincipals 와
#       when 조건(request.auth.claims[group])으로 권한을 가른다. 화살표는 찾는 쪽 -> 찾아지는 쪽이다.
# 값 출처: RequestAuthentication(jwt-token-request-authn)과 AuthorizationPolicy(allow-mesh-all-ops-admin)는
#       원문 9.4.3 매니페스트이며 apiVersion 만 현행 Istio 1.32 의 security.istio.io/v1 로 맞췄다.
#       JWT Payload 의 iss·group·sub 꼴은 원문 9.4.1·9.4.3 의 admin 토큰 규격이다.
#       필드 순서는 원문 그대로다.
# 타입 스펙: type-er — 엔티티(리소스·토큰)·필드·관계(라벨·발급자·클레임 참조). 선마다 색 하나, 양 끝 같은 색 테두리.
# 스타일 상수는 kubernetes-in-action 09-04 secret-field-links 기준 생성기(2026-12-07 확정)와 같다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# ---- 필드 쌍 강조 스타일 (2026-12-07 확정 기준값) ----
HL_INSET = 8
TEXT_X = 20
ROW = 22
HL_H = 18
HEAD = 32
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW = 11, 6.6

REQ_AUTHN = """
apiVersion: security.istio.io/v1
kind: RequestAuthentication
metadata:
  name: jwt-token-request-authn
  namespace: istio-system
spec:
  selector:
    matchLabels:
      app: istio-ingressgateway
  jwtRules:
  - issuer: "auth@istioinaction.io"
    jwks: |
      { "keys": [ ... ] }
"""

AUTHZ_ADMIN = """
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: allow-mesh-all-ops-admin
  namespace: istio-system
spec:
  rules:
  - from:
    - source:
        requestPrincipals:
        - "auth@istioinaction.io/*"
    when:
    - key: request.auth.claims[group]
      values: ["admin"]
"""

POD_GW = """
apiVersion: v1
kind: Pod
metadata:
  name: istio-ingressgateway-...
  namespace: istio-system
  labels:
    app: istio-ingressgateway
"""

JWT_PAYLOAD = """
{
  "iss": "auth@istioinaction.io",
  "sub": "9b792b56-...",
  "group": "admin"
}
"""


def nrows(yaml):
    return len(yaml.strip("\n").split("\n"))


def height(yaml):
    return HEAD + nrows(yaml) * ROW + BOT


def width(yaml, kind):
    """상자 폭 = (들여쓰기 + 글자 수) x 글자폭 의 최댓값 + 좌우 여백. 제목 폭도 함께 본다."""
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(kind) * 7.4) + 2 * TEXT_X)


def rc(by, n):
    """행 n(1부터) 의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2


K_RA = "RequestAuthentication · jwt-token-request-authn"
K_AP = "AuthorizationPolicy · allow-mesh-all-ops-admin"
K_POD = "Pod · istio-ingressgateway"
K_JWT = "JWT Payload (Bearer 토큰 디코드)"

LW = max(width(REQ_AUTHN, K_RA), width(AUTHZ_ADMIN, K_AP))
RW = max(width(POD_GW, K_POD), width(JWT_PAYLOAD, K_JWT))

W = 920
LX = 28
LR = LX + LW
RX = LR + 76                 # 왼쪽-오른쪽 사이: 세로선 셋(LR+20, LR+38, LR+56)이 지나는 폭
assert RX + RW <= W - 20, (RX + RW, W)

TOP = 104
RA_Y = TOP
AP_Y = RA_Y + height(REQ_AUTHN) + 32

# 오른쪽: Pod 는 app 라벨(7)이 RA 의 app 라벨(9)과 비슷한 높이에,
# JWT Payload 는 iss(2) 가 RA issuer(11) 와 AP requestPrincipals(11) 사이에 놓이도록 배치한다.
POD_Y = TOP + (rc(0, 9) - rc(0, 7))
JWT_Y = AP_Y + 48

H = max(AP_Y + height(AUTHZ_ADMIN), JWT_Y + height(JWT_PAYLOAD)) + 32 + 44
LEGY = H - 44

d = D(W, H, "ISTIO IN ACTION · 09-01 §7",
      "JWT 검증과 인가 정책이 필드로 이어지는 길",
      "RequestAuthentication 이 selector 로 인그레스 게이트웨이를 고르고 issuer 로 토큰을 검증한 뒤, "
      "AuthorizationPolicy 가 requestPrincipals 와 request.auth.claims 로 권한을 가르는 필드 연결도.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

C_SEL, C_ISS, C_CLM = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, ACC, OK))
MK = {}
for _c, _n in ((C_SEL, "sel"), (C_ISS, "iss"), (C_CLM, "clm")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"),
               f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">'
               f'<path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')


def hl(bx, cy, bw, col):
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" '
               f'fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


def res(bx, by, bw, kind, yaml, marks, kfam=MONO):
    rows = yaml.strip("\n").split("\n")
    h = height(yaml)
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, kind, 12, INK, kfam, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        ind = len(txt) - len(txt.lstrip())
        d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, txt.lstrip(), FS, INK if col else MUTED, MONO, "start")
    return h


def link(pts, col):
    d.arrow(pts, col, MK[col], ARROW_SW)


res(LX, RA_Y, LW, K_RA, REQ_AUTHN, {9: C_SEL, 11: C_ISS})
res(LX, AP_Y, LW, K_AP, AUTHZ_ADMIN, {11: C_ISS, 13: C_CLM, 14: C_CLM})
res(RX, POD_Y, RW, K_POD, POD_GW, {7: C_SEL})
res(RX, JWT_Y, RW, K_JWT, JWT_PAYLOAD, {2: C_ISS, 3: C_ISS, 4: C_CLM}, kfam=KR)

IN_L = LR - HL_INSET
IN_R = RX + HL_INSET - 2
X1, X2, X3 = LR + 20, LR + 38, LR + 56

# 파랑: RequestAuthentication selector.matchLabels.app -> Pod metadata.labels.app
link([(IN_L, rc(RA_Y, 9)), (IN_R, rc(POD_Y, 7))], C_SEL)

# 주황(focal): RequestAuthentication jwtRules[].issuer -> JWT "iss"
link([(IN_L, rc(RA_Y, 11)), (X3, rc(RA_Y, 11)), (X3, rc(JWT_Y, 2)), (IN_R, rc(JWT_Y, 2))], C_ISS)

# 주황(focal): AuthorizationPolicy requestPrincipals ("iss/*") -> JWT "iss" · "sub"
link([(IN_L, rc(AP_Y, 11)), (X2, rc(AP_Y, 11)), (X2, rc(JWT_Y, 3)), (IN_R, rc(JWT_Y, 3))], C_ISS)

# 초록: AuthorizationPolicy when (request.auth.claims[group]: admin) -> JWT "group": "admin"
link([(IN_L, rc(AP_Y, 13)), (X1, rc(AP_Y, 13)), (X1, rc(JWT_Y, 4)), (IN_R, rc(JWT_Y, 4))], C_CLM)
link([(IN_L, rc(AP_Y, 14)), (X1, rc(AP_Y, 14)), (X1, rc(JWT_Y, 4)), (IN_R, rc(JWT_Y, 4))], C_CLM)

d.legend(LEGY, [("selector -> Pod", C_SEL), ("issuer · requestPrincipals", C_ISS), ("when 클레임", C_CLM)])
d.save("09-01.jwt-field-links.svg")
print("ok", W, H, "L/R 폭", LW, RW)
