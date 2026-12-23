# 02-01 §3 — Ingress·Secret·Service·Deployment 가 이름·포트·라벨 필드로 서로 찾아가는 필드 연결도.
# 본문 근거: 이 노트 §3 「백엔드와 TLS Secret」·「Ingress 객체」(ns: t75).
# 원문 필드 순서: 본문 YAML 의 필드 순서를 그대로 보존한다. Secret 은 kubectl create secret tls 결과 모양이다.
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(이름·포트·라벨 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, INK, PAPER2, RULE, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# 필드 쌍 강조 스타일 (diagram-draw.md 확정 상수)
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

INGRESS = """
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: accounting-ingress
  namespace: t75
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - accounting.example.com
    secretName: accounting-secret
  rules:
  - host: accounting.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: accounting-service
            port:
              number: 80
"""

SECRET = """
apiVersion: v1
kind: Secret
metadata:
  name: accounting-secret
  namespace: t75
type: kubernetes.io/tls
data:
  tls.crt: LS0tLS1CRUdJTi...
  tls.key: LS0tLS1CRUdJTi...
"""

SERVICE = """
apiVersion: v1
kind: Service
metadata:
  name: accounting-service
  namespace: t75
spec:
  selector:
    app: nginx
  ports:
  - protocol: TCP
    port: 80
    targetPort: 80
"""

DEPLOYMENT = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
  namespace: t75
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx:1.29.0
        ports:
        - containerPort: 80
"""


def box_w(yaml, kind):
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(kind) * 7.4) + 2 * TEXT_X)


def box_h(yaml):
    return HEAD + len(yaml.strip("\n").split("\n")) * ROW + BOT


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


LX = 48
LW = max(box_w(INGRESS, "Ingress · accounting-ingress"), box_w(SECRET, "Secret · accounting-secret"))
RX = LX + LW + 84
RW = max(box_w(SERVICE, "Service · accounting-service"), box_w(DEPLOYMENT, "Deployment · nginx-deployment"))
W = max(900, RX + RW + 56)

IY = 100
SY = IY + box_h(INGRESS) + 28
SVY = 100
DY = SVY + box_h(SERVICE) + 28
BOTTOM = max(SY + box_h(SECRET), DY + box_h(DEPLOYMENT))
LEG_Y = BOTTOM + 28
H = LEG_Y + 48

d = D(W, H, "CKS STUDY GUIDE · 02-01 §3",
      "Ingress·Secret·Service·Deployment 필드 연결",
      "t75 네임스페이스의 Ingress 가 secretName 으로 Secret 을, backend.service.name 과 port 로 Service 를 찾고, "
      "Service 가 selector 의 app=nginx 라벨로 Deployment 파드를 찾아가는 필드 연결도다.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

C_SEC = mix(OK, PAPER2, HL_STROKE_MIX)
C_SVC = mix(INFO, PAPER2, HL_STROKE_MIX)
C_PORT = mix(WARN, PAPER2, HL_STROKE_MIX)
C_LBL = mix(ACC, PAPER2, HL_STROKE_MIX)

MK = {}
for _c, _n in ((C_SEC, "sec"), (C_SVC, "svc"), (C_PORT, "port"), (C_LBL, "lbl")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"),
               f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')


def hl(bx, cy, bw, col):
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


def res(bx, by, bw, kind, yaml, marks):
    rows = yaml.strip("\n").split("\n")
    h = HEAD + len(rows) * ROW + BOT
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


res(LX, IY, LW, "Ingress · accounting-ingress", INGRESS, {11: C_SEC, 20: C_SVC, 22: C_PORT})
res(LX, SY, LW, "Secret · accounting-secret", SECRET, {4: C_SEC})
res(RX, SVY, RW, "Service · accounting-service", SERVICE, {4: C_SVC, 8: C_LBL, 11: C_PORT})
res(RX, DY, RW, "Deployment · nginx-deployment", DEPLOYMENT, {14: C_LBL})

LR = LX + LW
RR = RX + RW

# 초록: Ingress secretName -> Secret metadata.name (왼쪽 여백 경유)
link([(LX + HL_INSET, rc(IY, 11)), (LX - 24, rc(IY, 11)), (LX - 24, rc(SY, 4)), (LX + HL_INSET - 2, rc(SY, 4))], C_SEC)
# 파랑: Ingress service.name -> Service metadata.name (가운데 통로 안쪽)
link([(LR - HL_INSET, rc(IY, 20)), (LR + 28, rc(IY, 20)), (LR + 28, rc(SVY, 4)), (RX + HL_INSET - 2, rc(SVY, 4))], C_SVC)
# 노랑: Ingress service.port.number -> Service port (가운데 통로 바깥쪽)
link([(LR - HL_INSET, rc(IY, 22)), (LR + 52, rc(IY, 22)), (LR + 52, rc(SVY, 11)), (RX + HL_INSET - 2, rc(SVY, 11))], C_PORT)
# 주황: Service selector app: nginx -> Deployment template.metadata.labels app: nginx (오른쪽 여백 경유)
link([(RR - HL_INSET, rc(SVY, 8)), (RR + 28, rc(SVY, 8)), (RR + 28, rc(DY, 14)), (RR - HL_INSET + 2, rc(DY, 14))], C_LBL)

d.legend(LEG_Y, [
    ("Secret 이름", mix(OK, PAPER2, HL_STROKE_MIX)),
    ("Service 이름", mix(INFO, PAPER2, HL_STROKE_MIX)),
    ("Service 포트", mix(WARN, PAPER2, HL_STROKE_MIX)),
    ("파드 라벨", mix(ACC, PAPER2, HL_STROKE_MIX)),
])
d.save("02-01.ingress-resource-links.svg")
