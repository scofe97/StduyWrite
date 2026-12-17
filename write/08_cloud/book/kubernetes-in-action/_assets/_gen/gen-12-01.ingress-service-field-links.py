# 12-01 §4 Ingress·Service·EndpointSlice YAML 필드 연결도.
# 값 출처: 12-01 §4(kiada-example-com Ingress), 11-01(kiada Service·EndpointSlice).
# 필드 순서: 원문 매니페스트 순서 그대로 유지.
# 타입 스펙: type-er
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, INFO, MUTED, INK, PAPER2, RULE, MONO

W = 1000
ING = """
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: kiada-example-com
spec:
  ingressClassName: nginx
  rules:
  - host: kiada.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: kiada
            port:
              number: 80
"""

SVC = """
apiVersion: v1
kind: Service
metadata:
  name: kiada
spec:
  type: ClusterIP
  selector:
    app: kiada
  ports:
  - name: http
    port: 80
    targetPort: 8080
"""

EPS = """
kind: EndpointSlice
metadata:
  labels:
    service-name: kiada
ports:
- port: 8080
endpoints:
- addresses: ["10.244.1.15"]
"""

HL_INSET = 8
TEXT_X = 20
ROW = 22
HL_H = ROW - 4      # 18
HEAD = ROW + 10     # 32
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW = 13, 7.8


def box_h(yaml):
    return HEAD + len(yaml.strip("\n").split("\n")) * ROW + BOT


PX, PY = 32, 100
SY = 100
ih_est = box_h(ING)
sh_est = box_h(SVC)
EY = SY + sh_est + 20
eh_est = box_h(EPS)
H = ((max(PY + ih_est, EY + eh_est) + 60 + 3) // 4) * 4
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §4",
    "Ingress 필드가 Service와 파드 IP로 이어지는 길",
    "Ingress의 backend.service.name·port.number가 "
    "Service 이름·포트·selector를 거쳐 EndpointSlice 파드 IP로 연결되는 필드 연결도.",
    "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다",
)


def mix(c, bg, t):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


C_SVC, C_PORT, C_EP = (mix(c, PAPER2, HL_STROKE_MIX) for c in (ACC, INFO, OK))
MK = {}
for _c, _n in ((C_SVC, "svc"), (C_PORT, "port"), (C_EP, "ep")):
    MK[_c] = "p_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
        f'markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


def width(yaml, kind):
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(kind) * 7.8) + 2 * TEXT_X)


def hl(bx, cy, bw, col):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" '
        f'height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>'
    )


def res(bx, by, bw, kind, yaml, marks):
    rows = yaml.strip("\n").split("\n")
    h = HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, kind, 13, INK, MONO, "start", 600)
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


PW = width(ING, "Ingress · kiada-example-com")
RX = 516
RW = max(
    width(SVC, "Service · kiada"),
    width(EPS, "EndpointSlice · kiada-d8q22"),
    412,
)
assert PX + PW + 110 < RX, (PX + PW, RX)
assert RX + RW + 44 <= W, (RX + RW, W)

ih = res(PX, PY, PW, "Ingress · kiada-example-com", ING, {15: C_SVC, 17: C_PORT})
sh = res(RX, SY, RW, "Service · kiada", SVC, {4: C_SVC, 8: C_EP, 11: C_PORT})
eh = res(RX, EY, RW, "EndpointSlice · kiada-d8q22", EPS, {4: C_SVC, 8: C_EP})
assert max(PY + ih, EY + eh) + 56 <= H, (PY + ih, EY + eh, H)

PR, RL, RR = PX + PW, RX, RX + RW

# Ingress backend.service.name -> Service metadata.name
link([(PR - HL_INSET, rc(PY, 15)), (PR + 40, rc(PY, 15)), (PR + 40, rc(SY, 4)), (RL + HL_INSET - 2, rc(SY, 4))], C_SVC)
# Ingress backend.service.port.number -> Service spec.ports[].port
link([(PR - HL_INSET, rc(PY, 17)), (PR + 76, rc(PY, 17)), (PR + 76, rc(SY, 11)), (RL + HL_INSET - 2, rc(SY, 11))], C_PORT)
# EndpointSlice labels.service-name -> Service metadata.name (오른쪽 여백 안쪽 채널)
link([(RR - HL_INSET, rc(EY, 4)), (RR + 16, rc(EY, 4)), (RR + 16, rc(SY, 4)), (RR - HL_INSET + 2, rc(SY, 4))], C_SVC)
# Service selector -> EndpointSlice addresses (오른쪽 여백 바깥쪽 채널)
link([(RR - HL_INSET, rc(SY, 8)), (RR + 36, rc(SY, 8)), (RR + 36, rc(EY, 8)), (RR - HL_INSET + 2, rc(EY, 8))], C_EP)

d.legend(H - 44, [("Service 이름", C_SVC), ("Service 포트", C_PORT), ("selector → 파드 IP", C_EP)])
d.save("12-01.ingress-service-field-links.svg")
print("ok field-links", PW, RW, EY + eh)
