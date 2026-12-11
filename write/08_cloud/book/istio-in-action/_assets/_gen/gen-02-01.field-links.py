# 02-01 §6 2장 실습 매니페스트가 서로 찾아가는 필드 — 매니페스트 전체를 보이는 판.
# 본문: 저자는 DestinationRule 로 버전을 가르고 VirtualService 로 전량 v1 에 묶는다. 그 리소스들이
#       이름·라벨로 서로를 찾아간다. 화살표는 찾는 쪽 -> 찾아지는 쪽이다.
# 값 출처: catalog Service·Deployment(v1)·DestinationRule·catalog VirtualService 는 원문 2장 PDF 매니페스트,
#       Gateway·webapp VirtualService·catalog-v2 Deployment 는 PDF 에 본문이 없어 책 소스 저장소
#       istioinaction/book-source-code(088fbcc) 의 ch2/ingress-gateway.yaml, services/catalog/kubernetes/catalog-deployment-v2.yaml.
#       Gateway 이름만 책 본문 로그의 coolstore-gateway 를 쓴다(저장소는 outfitters-gateway).
#       apiVersion 은 책 원문이 networking.istio.io/v1alpha3 이지만 현재 레퍼런스의 v1 로 적었다(본문 각주 [^api-ver] 가 밝힌다).
#       들여쓰기는 저장소 관례(2칸)로 맞췄고, 그 밖의 값은 바꾸지 않았다. 필드 순서는 원문 그대로다.
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(이름·라벨 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
#           coral 은 헤드라인 하나(subset 연결).
# 스타일 상수는 kubernetes-in-action 09-04 secret-field-links 기준 생성기(2026-12-07 확정)와 같다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))

# ---- 필드 쌍 강조 스타일 (다른 필드 연결도에 그대로 옮길 값) ----
HL_INSET = 8        # 색 테두리가 상자 가장자리에서 안쪽으로 들어간 거리
TEXT_X = 20         # 글자 시작 x (상자 왼쪽 가장자리 기준) -> 테두리 안쪽 좌우 여백 12
ROW = 22            # 줄 간격(행 피치)
HL_H = 18           # 색 테두리 높이 -> 이웃 줄 테두리 사이 틈 4, 글자 위아래 여백 약 4
HEAD = 32           # 상자 제목 영역 높이
BOT = 11            # 마지막 행 아래 여백
HL_SW = 1.0         # 테두리 선 두께
HL_STROKE_MIX = 0.55  # 테두리 선: 원색 55% + 상자 바탕 45%
HL_FILL_ALPHA = "18"  # 채움: 선색 위에 얹는 투명도(16진 0x18 = 약 9%)
ARROW_SW = 1.4      # 연결선 두께
FS, CW = 11, 6.6    # 코드 11px mono: 글자 폭 6.6

GATEWAY = """
apiVersion: networking.istio.io/v1
kind: Gateway
metadata:
  name: coolstore-gateway
  namespace: istioinaction
spec:
  selector:
    istio: ingressgateway
  servers:
  - port:
      number: 80
      name: http
      protocol: HTTP
    hosts:
    - "*"
"""
WEBAPP_VS = """
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: webapp-virtualservice
  namespace: istioinaction
spec:
  hosts:
  - "*"
  gateways:
  - coolstore-gateway
  http:
  - route:
    - destination:
        host: webapp
        port:
          number: 80
"""
CATALOG_VS = """
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: catalog
spec:
  hosts:
  - catalog
  http:
  - match:
    - headers:
        x-dark-launch:
          exact: "v2"
    route:
    - destination:
        host: catalog
        subset: version-v2
  - route:
    - destination:
        host: catalog
        subset: version-v1
"""
SERVICE = """
apiVersion: v1
kind: Service
metadata:
  labels:
    app: catalog
  name: catalog
spec:
  ports:
  - name: http
    port: 80
    protocol: TCP
    targetPort: 3000
  selector:
    app: catalog
"""
DEST_RULE = """
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: catalog
spec:
  host: catalog
  subsets:
  - name: version-v1
    labels:
      version: v1
  - name: version-v2
    labels:
      version: v2
"""
DEPLOY_V1 = """
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    app: catalog
    version: v1
  name: catalog
spec:
  replicas: 1
  selector:
    matchLabels:
      app: catalog
      version: v1
  template:
    metadata:
      labels:
        app: catalog
        version: v1
    spec:
      containers:
      - env:
        - name: KUBERNETES_NAMESPACE
          valueFrom:
            fieldRef:
              fieldPath: metadata.namespace
        image: istioinaction/catalog:latest
        imagePullPolicy: IfNotPresent
        name: catalog
        ports:
        - containerPort: 3000
          name: http
          protocol: TCP
        securityContext:
          privileged: false
"""
DEPLOY_V2 = """
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    app: catalog
    version: v2
  name: catalog-v2
spec:
  replicas: 1
  selector:
    matchLabels:
      app: catalog
      version: v2
  template:
    metadata:
      labels:
        app: catalog
        version: v2
    spec:
      containers:
      - env:
        - name: KUBERNETES_NAMESPACE
          valueFrom:
            fieldRef:
              fieldPath: metadata.namespace
        - name: SHOW_IMAGE
          value: "true"
        image: istioinaction/catalog:latest
        imagePullPolicy: IfNotPresent
        name: catalog
        ports:
        - containerPort: 3000
          name: http
          protocol: TCP
        securityContext:
          privileged: false
"""


def nrows(yaml):
    return len(yaml.strip("\n").split("\n"))


def height(yaml):
    return HEAD + nrows(yaml) * ROW + BOT


def width(yaml, kind):
    """상자 폭 = (들여쓰기 + 글자 수) x 글자폭 의 최댓값 + 좌우 여백. 제목 폭도 함께 본다."""
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW      # len(r) 은 들여쓰기를 포함한다
    return int(max(w, len(kind) * 7.4) + 2 * TEXT_X)


def rc(by, n):
    """행 n(1부터) 의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2


# ---- 레이아웃부터 계산한다 (캔버스 높이가 상자 높이에 달려 있다) ----
K_GW, K_WVS, K_CVS = "Gateway", "VirtualService · webapp", "VirtualService · catalog"
K_SVC, K_DR = "Service · catalog", "DestinationRule · catalog"
K_D1, K_D2 = "Deployment · catalog", "Deployment · catalog-v2"

AW = max(width(GATEWAY, K_GW), width(WEBAPP_VS, K_WVS), width(CATALOG_VS, K_CVS))
BW = max(width(SERVICE, K_SVC), width(DEST_RULE, K_DR))
CWD = max(width(DEPLOY_V1, K_D1), width(DEPLOY_V2, K_D2))

W = 1000
AX = 16
A_R = AX + AW
BX = A_R + 52                  # A-B 사이: 연결선 세로 셋(A_R + 12·24·36)이 지나는 폭
B_R = BX + BW
CX = W - 16 - CWD              # B-C 사이: 연결선 세로 둘(B_R + 20·36)보다 커야 한다
C_R = CX + CWD
assert CX > B_R + 36 + 12, (CX, B_R)

TOP = 100
# 오른쪽 열 — Deployment 둘 (spec.template.metadata.labels 가 Pod 라벨이 된다)
P1Y = TOP
P2Y = P1Y + height(DEPLOY_V1) + 51
# 왼쪽 열 — 바깥에서 들어오는 길과 catalog 의 라우팅
GY = TOP
WY = GY + height(GATEWAY) + 30
CY = WY + height(WEBAPP_VS) + 44
# 가운데 열 — Service 와 DestinationRule.
# DestinationRule 은 version 행(13)이 v2 Deployment 의 template labels.version 행과 같은 높이가 되게 놓고,
# subset v2 행(11)은 catalog VirtualService 의 subset v2 행(16)과 같은 높이가 되게 놓는다 (직선 연결).
DY = CY + (rc(0, 16) - rc(0, 11))            # = rc(CY, 16) - rc(0, 11)
SY = DY - 30 - height(SERVICE)
assert rc(DY, 13) == rc(P2Y, 18), (rc(DY, 13), rc(P2Y, 18))

H = max(P2Y + height(DEPLOY_V2), CY + height(CATALOG_VS) + 30) + 32 + 44
LEGY = H - 44

d = D(W, H, "ISTIO IN ACTION · 02-01 §6",
      "이름과 라벨로 서로를 찾아가는 필드",
      "2장 실습 매니페스트 전체에서 어느 필드가 어느 필드를 이름이나 라벨로 찾아가는지 보여 주는 필드 연결도. "
      "같은 색 테두리가 한 쌍이고 화살표는 찾는 쪽에서 찾아지는 쪽으로 향한다.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

C_GW, C_HOST, C_SUB, C_VER, C_SEL = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN, INK))
MK = {}
for _c, _n in ((C_GW, "gw"), (C_HOST, "host"), (C_SUB, "sub"), (C_VER, "ver"), (C_SEL, "sel")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"), f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')


def hl(bx, cy, bw, col):
    """행 중심 cy 에 색 테두리 하나"""
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


def res(bx, by, bw, kind, yaml, marks):
    """리소스 상자. yaml = 매니페스트 전문, marks = {행번호: 색}."""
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


res(AX, GY, AW, K_GW, GATEWAY, {4: C_GW})
res(AX, WY, AW, K_WVS, WEBAPP_VS, {10: C_GW})
res(AX, CY, AW, K_CVS, CATALOG_VS, {15: C_HOST, 16: C_SUB, 20: C_SUB})
res(BX, SY, BW, K_SVC, SERVICE, {6: C_HOST, 14: C_SEL})
res(BX, DY, BW, K_DR, DEST_RULE, {8: C_SUB, 10: C_VER, 11: C_SUB, 13: C_VER})
res(CX, P1Y, CWD, K_D1, DEPLOY_V1, {17: C_SEL, 18: C_VER})
res(CX, P2Y, CWD, K_D2, DEPLOY_V2, {17: C_SEL, 18: C_VER})

# A 열 세로선 x (A_R 오른쪽 여백), B 열 세로선 x
X1, X2, X3 = A_R + 12, A_R + 24, A_R + 36
Y1, Y2 = B_R + 20, B_R + 36
IN_A = A_R - HL_INSET            # A 상자 안 테두리 오른쪽 끝
IN_B = BX + HL_INSET - 2         # 오른쪽 상자 테두리 왼쪽 끝에 닿는 화살표 끝
IN_C = CX + HL_INSET - 2

# ① webapp VirtualService.gateways -> Gateway 이름 (같은 열, 오른쪽 여백으로 돌아간다)
link([(IN_A, rc(WY, 10)), (X1, rc(WY, 10)), (X1, rc(GY, 4)), (IN_A + 2, rc(GY, 4))], C_GW)

# ② catalog VirtualService host -> Service 이름
link([(IN_A, rc(CY, 15)), (X2, rc(CY, 15)), (X2, rc(SY, 6)), (IN_B, rc(SY, 6))], C_HOST)

# ③ subset -> DestinationRule subsets[].name
link([(IN_A, rc(CY, 16)), (IN_B, rc(DY, 11))], C_SUB)
link([(IN_A, rc(CY, 20)), (X3, rc(CY, 20)), (X3, rc(DY, 8)), (IN_B, rc(DY, 8))], C_SUB)

# ④ DestinationRule labels.version -> Deployment template labels.version
link([(B_R - HL_INSET, rc(DY, 10)), (Y2, rc(DY, 10)), (Y2, rc(P1Y, 18)), (IN_C, rc(P1Y, 18))], C_VER)
link([(B_R - HL_INSET, rc(DY, 13)), (IN_C, rc(P2Y, 18))], C_VER)

# ⑤ Service selector.app -> 두 Deployment template labels.app
link([(B_R - HL_INSET, rc(SY, 14)), (Y1, rc(SY, 14)), (Y1, rc(P1Y, 17)), (IN_C, rc(P1Y, 17))], C_SEL)
link([(Y1, rc(SY, 14)), (Y1, rc(P2Y, 17)), (IN_C, rc(P2Y, 17))], C_SEL)

# webapp -> catalog 호출은 점선 하나. catalog VirtualService 에는 gateways 가 없어 mesh 에서 적용된다.
d.arrow([(AX + 60, WY + height(WEBAPP_VS) + 2), (AX + 60, CY - 2)], MUTED, "ar", ARROW_SW, "4 4")
d.t(AX + 72, CY - 14, "webapp -> catalog 호출", 11, MUTED, MONO, "start")
d.t(AX, CY + height(CATALOG_VS) + 22, "gateways 없음 = mesh 안 호출", 11, SOFT, KR, "start")

d.legend(LEGY, [("gateways", C_GW), ("host", C_HOST), ("subset", C_SUB), ("version", C_VER), ("selector", C_SEL)])
d.save("02-01.field-links.svg")
print("ok", W, H, "A/B/C 폭", AW, BW, CWD, "y", GY, WY, CY, SY, DY, P1Y, P2Y)
