# 12-03 §2 Ingress · IngressClass · IngressClassParams YAML 필드 연결도.
# 본문: Ingress.spec.ingressClassName 이 IngressClass.metadata.name 을 찾고,
#       IngressClass.spec.parameters(apiGroup/kind/name) 가 AWS IngressClassParams 를 가리킨다.
# 값 출처: 12-03 §2 본문 YAML 및 AWS Load Balancer Controller 공식 문서(elbv2.k8s.aws/v1beta1, IngressClassParams, ingress.k8s.aws/alb).
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(이름 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
#           화살표는 찾는 쪽 -> 찾아지는 쪽. 필드 순서는 원문 YAML 그대로 유지하며 3열 수평 배치로 선 교차 0건을 달성했다.
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, INK, PAPER2, RULE, KR, MONO

def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))

# ---- 필드 쌍 강조 스타일 (09-03/09-04 표준 상수 유지) ----
HL_INSET = 8
TEXT_X = 16
ROW = 22
HL_H = ROW - 4          # 18
HEAD = ROW + 10         # 32
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW = 12, 7.2        # 3열 수평 배치용 12px mono

ING = """
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: internal-api
spec:
  ingressClassName: alb-internal
  rules:
  - host: api.internal
"""

IC = """
apiVersion: networking.k8s.io/v1
kind: IngressClass
metadata:
  name: alb-internal
spec:
  controller: ingress.k8s.aws/alb
  parameters:
    apiGroup: elbv2.k8s.aws
    kind: IngressClassParams
    name: internal-params
"""

ICP = """
apiVersion: elbv2.k8s.aws/v1beta1
kind: IngressClassParams
metadata:
  name: internal-params
spec:
  scheme: internal
  ipAddressType: ipv4
"""

def rc(by, n):
    """행 n(1부터) 의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2

def box_w(yaml, title):
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(title) * 7.2) + 2 * TEXT_X + 6)

def box_h(yaml):
    return HEAD + len(yaml.strip("\n").split("\n")) * ROW + BOT

# 3열 수평 배치 계산 — 교차 0건
W1 = max(box_w(ING, "Ingress · internal-api"), 268)
W2 = max(box_w(IC, "IngressClass · alb-internal"), 276)
W3 = max(box_w(ICP, "IngressClassParams"), 276)
X1 = 24
X2 = X1 + W1 + 52       # 344
X3 = X2 + W2 + 76       # 696
W = 1000
assert X3 + W3 <= W - 20, (X3 + W3, W)

# 수직 정렬: ING row6 == IC row4, IC row8 == ICP row1, IC row9 == ICP row2
Y2 = 104                # IngressClass 위쪽
Y1 = Y2 - 2 * ROW       # row6 을 IC row4 에 맞추면 Y1 = 60 -> 헤더 침범! 대신 Y2 = 148, Y1 = 104 로 맞춤
Y1 = 104
Y2 = Y1 + 2 * ROW       # 148 -> rc(Y1, 6) == rc(Y2, 4) == 257!
Y3 = Y2 + 7 * ROW       # 302 -> rc(Y2, 8) == rc(Y3, 1) == 345, rc(Y2, 9) == rc(Y3, 2) == 367!
H_BOT = max(Y1 + box_h(ING), Y2 + box_h(IC), Y3 + box_h(ICP))
LEG_Y = ((H_BOT + 28 + 3) // 4) * 4
H = LEG_Y + 52
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 12-03",
      "IngressClass 가 이름과 parameters 로 리소스를 잇는다",
      "Ingress 의 ingressClassName 이 IngressClass 의 metadata.name 을 찾고, "
      "parameters 의 apiGroup·kind·name 이 AWS IngressClassParams 를 가리키는 YAML 필드 연결도.",
      "같은 색 테두리가 한 쌍이며 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

C_CLS, C_GRP, C_KIND, C_NAME = (mix(c, PAPER2, HL_STROKE_MIX) for c in (ACC, INFO, WARN, OK))
MK = {}
for _c, _n in ((C_CLS, "cls"), (C_GRP, "grp"), (C_KIND, "kind"), (C_NAME, "name")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"),
               f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
               f'markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')

def hl(bx, cy, bw, col):
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" '
               f'height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')

def res(bx, by, bw, title, yaml, marks):
    rows = yaml.strip("\n").split("\n")
    h = box_h(yaml)
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, title, 12, INK, MONO, "start", 600)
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

res(X1, Y1, W1, "Ingress · internal-api", ING, {6: C_CLS})
res(X2, Y2, W2, "IngressClass · alb-internal", IC, {4: C_CLS, 8: C_GRP, 9: C_KIND, 10: C_NAME})
res(X3, Y3, W3, "IngressClassParams", ICP, {1: C_GRP, 2: C_KIND, 4: C_NAME})

# 1) Ingress.spec.ingressClassName -> IngressClass.metadata.name (완전 수평 직선)
assert rc(Y1, 6) == rc(Y2, 4)
link([(X1 + W1 - HL_INSET, rc(Y1, 6)), (X2 + HL_INSET - 2, rc(Y2, 4))], C_CLS)

# 2) parameters.apiGroup -> apiVersion (완전 수평 직선)
assert rc(Y2, 8) == rc(Y3, 1)
link([(X2 + W2 - HL_INSET, rc(Y2, 8)), (X3 + HL_INSET - 2, rc(Y3, 1))], C_GRP)

# 3) parameters.kind -> kind (완전 수평 직선)
assert rc(Y2, 9) == rc(Y3, 2)
link([(X2 + W2 - HL_INSET, rc(Y2, 9)), (X3 + HL_INSET - 2, rc(Y3, 2))], C_KIND)

# 4) parameters.name -> metadata.name (한 번 꺾임, 교차 0)
mx = X2 + W2 + 36
link([(X2 + W2 - HL_INSET, rc(Y2, 10)), (mx, rc(Y2, 10)), (mx, rc(Y3, 4)), (X3 + HL_INSET - 2, rc(Y3, 4))], C_NAME)

d.legend(LEG_Y, [("클래스 이름", C_CLS), ("API 그룹", C_GRP), ("리소스 종류", C_KIND), ("파라미터 이름", C_NAME)])
d.save("12-03.ingressclass-field-links.svg")
print("ok 12-03.ingressclass-field-links", W, H)
