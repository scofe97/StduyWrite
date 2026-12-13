# 09-01 §8 CUSTOM 인가 정책과 extensionProviders 가 필드로 이어지는 길 — 필드 연결도.
# 본문: AuthorizationPolicy(action: CUSTOM) 의 selector 가 webapp 파드를 고르고, provider.name 이
#       istio ConfigMap 의 extensionProviders[].name 을 가리킨다. 그 안의 service·port 가 실제
#       ext-authz 쿠버네티스 Service 이름·네임스페이스·포트로 이어진다. 화살표는 찾는 쪽 -> 찾아지는 쪽이다.
# 값 출처: 원문 9.5.2~9.5.3 매니페스트. apiVersion 은 현행 Istio 1.32 의 security.istio.io/v1,
#       envoyExtAuthzHttp 의 deprecated includeHeadersInCheck 는 현행 includeRequestHeadersInCheck 로,
#       port 는 uint32(8000)로 맞췄다. 필드 순서는 원문 그대로다.
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(라벨·provider 이름·서비스 주소·포트 참조). 선마다 색 하나, 양 끝 같은 색 테두리.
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

AUTHZ_CUSTOM = """
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: ext-authz
  namespace: istioinaction
spec:
  selector:
    matchLabels:
      app: webapp
  action: CUSTOM
  provider:
    name: sample-ext-authz-http
  rules:
  - to:
    - operation:
        paths: ["/"]
"""

POD_WEBAPP = """
apiVersion: v1
kind: Pod
metadata:
  name: webapp-...
  namespace: istioinaction
  labels:
    app: webapp
"""

CM_ISTIO = """
apiVersion: v1
kind: ConfigMap
metadata:
  name: istio
  namespace: istio-system
data:
  mesh: |-
    extensionProviders:
    - name: "sample-ext-authz-http"
      envoyExtAuthzHttp:
        service: "ext-authz.istioinaction.svc.cluster.local"
        port: 8000
        includeRequestHeadersInCheck: ["x-ext-authz"]
"""

SVC_EXT = """
apiVersion: v1
kind: Service
metadata:
  name: ext-authz
  namespace: istioinaction
spec:
  ports:
  - name: http
    port: 8000
  - name: grpc
    port: 9000
"""


def nrows(yaml):
    return len(yaml.strip("\n").split("\n"))


def height(yaml):
    return HEAD + nrows(yaml) * ROW + BOT


def width(yaml, kind):
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(kind) * 7.4) + 2 * TEXT_X)


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


K_AP = "AuthorizationPolicy · ext-authz"
K_POD = "Pod · webapp"
K_CM = "ConfigMap · istio (meshConfig)"
K_SVC = "Service · ext-authz"

LW = max(width(AUTHZ_CUSTOM, K_AP), width(POD_WEBAPP, K_POD))
RW = max(width(CM_ISTIO, K_CM), width(SVC_EXT, K_SVC))

W = 940
LX = 28
LR = LX + LW
RX = LR + 68                  # 왼쪽-오른쪽 사이: 세로선 둘(LR+20, LR+40)이 지나는 폭
assert RX + RW <= W - 48, (RX + RW, W)   # 오른쪽 바깥 여백 48px: ConfigMap -> Service 연결선 자리

TOP = 104
AP_Y = TOP
POD_Y = AP_Y + height(AUTHZ_CUSTOM) + 32

# 오른쪽: ConfigMap 은 name 행(9)이 AP provider.name 행(12)과 같은 높이(직선 연결)가 되도록 배치
CM_Y = AP_Y + (rc(0, 12) - rc(0, 9))
SVC_Y = CM_Y + height(CM_ISTIO) + 32

H = max(POD_Y + height(POD_WEBAPP), SVC_Y + height(SVC_EXT)) + 32 + 44
LEGY = H - 44

d = D(W, H, "ISTIO IN ACTION · 09-01 §8",
      "CUSTOM 정책이 외부 인가 서비스까지 찾아가는 필드",
      "AuthorizationPolicy 의 selector 가 webapp 파드를 고르고, provider.name 이 istio ConfigMap 의 "
      "extensionProviders 이름으로 이어진 뒤, service 와 port 가 ext-authz Service 를 가리키는 필드 연결도.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

C_SEL, C_PROV, C_SVC, C_PORT = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, ACC, OK, WARN))
MK = {}
for _c, _n in ((C_SEL, "sel"), (C_PROV, "prov"), (C_SVC, "svc"), (C_PORT, "port")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"),
               f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">'
               f'<path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')


def hl(bx, cy, bw, col):
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" '
               f'fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


def res(bx, by, bw, kind, yaml, marks):
    rows = yaml.strip("\n").split("\n")
    h = height(yaml)
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, kind, 12, INK, MONO, "start", 600)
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


res(LX, AP_Y, LW, K_AP, AUTHZ_CUSTOM, {9: C_SEL, 12: C_PROV})
res(LX, POD_Y, LW, K_POD, POD_WEBAPP, {7: C_SEL})
res(RX, CM_Y, RW, K_CM, CM_ISTIO, {9: C_PROV, 11: C_SVC, 12: C_PORT})
res(RX, SVC_Y, RW, K_SVC, SVC_EXT, {4: C_SVC, 5: C_SVC, 9: C_PORT})

IN_L = LR - HL_INSET
IN_R = RX + HL_INSET - 2
RR = RX + RW
IN_RR = RR - HL_INSET

# 파랑: AuthorizationPolicy selector.matchLabels.app -> Pod metadata.labels.app (같은 왼쪽 열, 왼쪽 여백으로 우회)
link([(LX + HL_INSET, rc(AP_Y, 9)), (LX - 14, rc(AP_Y, 9)), (LX - 14, rc(POD_Y, 7)), (LX + HL_INSET - 2, rc(POD_Y, 7))], C_SEL)

# 주황(focal): AuthorizationPolicy provider.name -> ConfigMap extensionProviders[].name (직선 연결)
link([(IN_L, rc(AP_Y, 12)), (IN_R, rc(CM_Y, 9))], C_PROV)

# 초록: ConfigMap service -> Service name · namespace (오른쪽 여백으로 우회)
link([(IN_RR, rc(CM_Y, 11)), (RR + 16, rc(CM_Y, 11)), (RR + 16, rc(SVC_Y, 4)), (IN_RR + 2, rc(SVC_Y, 4))], C_SVC)
link([(RR + 16, rc(SVC_Y, 4)), (RR + 16, rc(SVC_Y, 5)), (IN_RR + 2, rc(SVC_Y, 5))], C_SVC)

# 노랑: ConfigMap port -> Service ports[].port (오른쪽 바깥 두 번째 레인)
link([(IN_RR, rc(CM_Y, 12)), (RR + 32, rc(CM_Y, 12)), (RR + 32, rc(SVC_Y, 9)), (IN_RR + 2, rc(SVC_Y, 9))], C_PORT)

d.legend(LEGY, [("selector -> Pod", C_SEL), ("provider.name", C_PROV), ("service FQDN", C_SVC), ("port", C_PORT)])
d.save("09-01.extauthz-field-links.svg")
print("ok", W, H, "L/R 폭", LW, RW)
