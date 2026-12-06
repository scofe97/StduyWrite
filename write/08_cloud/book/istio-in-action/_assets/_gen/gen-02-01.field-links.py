# 02-01 §6 2장 실습 매니페스트가 서로 찾아가는 필드 — 매니페스트 전체를 보이는 판.
# 본문: 저자는 DestinationRule 로 버전을 가르고 VirtualService 로 전량 v1 에 묶는다. 그 리소스들이
#       이름·라벨로 서로를 찾아간다. 화살표는 찾는 쪽 -> 찾아지는 쪽이다.
# 값 출처: catalog Service·Deployment(v1)·DestinationRule·catalog VirtualService 는 원문 2장 PDF 매니페스트,
#       Gateway·webapp VirtualService·catalog-v2 Deployment 는 PDF 에 본문이 없어 책 소스 저장소
#       istioinaction/book-source-code(088fbcc) 의 ch2/ingress-gateway.yaml, services/catalog/kubernetes/catalog-deployment-v2.yaml.
#       Gateway 이름만 책 본문 로그의 coolstore-gateway 를 쓴다(저장소는 outfitters-gateway).
#       들여쓰기는 저장소 관례(2칸)로 맞췄고, 값은 바꾸지 않았다.
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(이름·라벨 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
#           coral 은 헤드라인 하나(subset 연결).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 1000, 1240
d = D(W, H, "ISTIO IN ACTION · 02-01 §6",
      "이름과 라벨로 서로를 찾아가는 필드",
      "2장 실습 매니페스트 전체에서 어느 필드가 어느 필드를 이름이나 라벨로 찾아가는지 보여 주는 필드 연결도. "
      "같은 색 테두리가 한 쌍이고 화살표는 찾는 쪽에서 찾아지는 쪽으로 향한다.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

# 색이 다섯이라 INK 선에는 전용 마커가 필요하다. D 는 ink 마커를 정의하지 않는다.
i = d.o.index("</defs>")
d.o.insert(i, f'<marker id="ink" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{INK}"/></marker>')

C_GW, C_HOST, C_SUB, C_VER, C_SEL = INFO, OK, ACC, WARN, INK
MK = {INFO: "info", OK: "ok", ACC: "acc", WARN: "warn", INK: "ink"}
HEAD, ROW, FS, CW = 26, 14, 11, 6.6   # 코드 11px mono: 글자 폭 6.6


def rc(by, n):
    """행 n(1부터) 의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2


def res(bx, by, bw, kind, yaml, marks):
    """리소스 상자. yaml = 매니페스트 전문, marks = {행번호: 색}. 연결된 행은 상자 가장자리까지 색 테두리로 채운다."""
    rows = yaml.strip("\n").split("\n")
    h = HEAD + len(rows) * ROW + 8
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + 10, by + 18, kind, 12, INK, MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            d.o.append(f'<rect x="{bx + 1}" y="{cy - ROW // 2}" width="{bw - 2}" height="{ROW}" fill="{col}22" stroke="{col}" stroke-width="1.2"/>')
        ind = len(txt) - len(txt.lstrip())
        d.t(round(bx + 10 + ind * CW, 1), cy + 4, txt.lstrip(), FS, INK if col else MUTED, MONO, "start")
    return h


def link(pts, col, dash=None):
    d.arrow(pts, col, MK[col], 1.6, dash)


AX, BX, CX, BW, CWD = 20, 347, 674, 278, 306
A_R, B_L, B_R, C_L = AX + BW, BX, BX + BW, CX

GATEWAY = """
apiVersion: networking.istio.io/v1alpha3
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
apiVersion: networking.istio.io/v1alpha3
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
apiVersion: networking.istio.io/v1alpha3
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
apiVersion: networking.istio.io/v1alpha3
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

# 왼쪽 열 — 바깥에서 들어오는 길과 catalog 의 라우팅
GY, WY, CY = 100, 372, 672
res(AX, GY, BW, "Gateway", GATEWAY, {4: C_GW})
res(AX, WY, BW, "VirtualService · webapp", WEBAPP_VS, {10: C_GW})
res(AX, CY, BW, "VirtualService · catalog", CATALOG_VS, {15: C_HOST, 16: C_SUB, 20: C_SUB})

# 가운데 열 — Service 와 DestinationRule
SY, DY = 500, 760
res(BX, SY, BW, "Service · catalog", SERVICE, {6: C_HOST, 14: C_SEL})
res(BX, DY, BW, "DestinationRule · catalog", DEST_RULE, {8: C_SUB, 10: C_VER, 11: C_SUB, 13: C_VER})

# 오른쪽 열 — Deployment (spec.template.metadata.labels 가 Pod 라벨이 된다)
P1Y, P2Y = 100, 626
res(CX, P1Y, CWD, "Deployment · catalog", DEPLOY_V1, {17: C_SEL, 18: C_VER})
res(CX, P2Y, CWD, "Deployment · catalog-v2", DEPLOY_V2, {17: C_SEL, 18: C_VER})

# ① Gateway 이름 <- webapp VirtualService.gateways
link([(A_R, rc(WY, 10)), (308, rc(WY, 10)), (308, rc(GY, 4)), (A_R + 2, rc(GY, 4))], C_GW)

# ② catalog VirtualService host -> Service 이름
link([(A_R, rc(CY, 15)), (316, rc(CY, 15)), (316, rc(SY, 6)), (B_L - 2, rc(SY, 6))], C_HOST)

# ③ subset -> DestinationRule subsets[].name
link([(A_R, rc(CY, 16)), (324, rc(CY, 16)), (324, rc(DY, 11)), (B_L - 2, rc(DY, 11))], C_SUB)
link([(A_R, rc(CY, 20)), (332, rc(CY, 20)), (332, rc(DY, 8)), (B_L - 2, rc(DY, 8))], C_SUB)

# ④ DestinationRule labels.version -> Deployment template labels.version
link([(B_R, rc(DY, 10)), (653, rc(DY, 10)), (653, rc(P1Y, 18)), (C_L - 2, rc(P1Y, 18))], C_VER)
link([(B_R, rc(DY, 13)), (653, rc(DY, 13)), (653, rc(P2Y, 18)), (C_L - 2, rc(P2Y, 18))], C_VER)

# ⑤ Service selector.app -> 두 Deployment template labels.app
link([(B_R, rc(SY, 14)), (637, rc(SY, 14)), (637, rc(P1Y, 17)), (C_L - 2, rc(P1Y, 17))], C_SEL)
link([(637, rc(SY, 14)), (637, rc(P2Y, 17)), (C_L - 2, rc(P2Y, 17))], C_SEL)

# webapp -> catalog 호출은 점선 하나. catalog VirtualService 에는 gateways 가 없어 mesh 에서 적용된다.
wh = HEAD + 16 * ROW + 8
d.arrow([(AX + 140, WY + wh + 2), (AX + 140, CY - 2)], MUTED, "ar", 1.4, "4 4")
d.t(AX + 152, CY - 14, "webapp -> catalog 호출", 11, MUTED, MONO, "start")
ch = HEAD + 20 * ROW + 8
d.t(AX, CY + ch + 22, "gateways 없음 = mesh 안 호출", 11, SOFT, KR, "start")

d.legend(1196, [("gateways", INFO), ("host", OK), ("subset", ACC), ("version", WARN), ("selector", INK)])
d.save("02-01.field-links.svg")
