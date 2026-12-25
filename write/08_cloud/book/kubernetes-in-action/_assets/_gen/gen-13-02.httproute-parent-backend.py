# 13-02 §1 — HTTPRoute 필드 연결도: parentRefs·hostnames·backendRefs가 Gateway와 Service에 연결되는 구조
# 타입 스펙: type-er
# 값 출처: 13-02 §1 본문 YAML(kiada, http, kiada.example.com, *.example.com, port 80, weight 1)
# 같은 색 테두리가 연결 쌍이며 화살표는 찾는 쪽(HTTPRoute) -> 찾아지는 쪽(Gateway·Service)이다.
# 선 교차를 없애기 위해 Gateway는 상단 우측, Service는 하단 우측에 두고 연결 통로를 분리했다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, INK, PAPER2, RULE, KR, MONO

def mix(c, bg, t):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))

HL_INSET = 8
TEXT_X = 20
ROW = 22
HL_H = ROW - 4      # 18
HEAD = ROW + 10     # 32
BOT = 12
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW = 12, 7.2

W, H = 920, 664
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-02 §1",
    "HTTPRoute가 Gateway와 Service를 잇는 필드 구조",
    "HTTPRoute의 parentRefs.name, sectionName, hostnames, backendRefs.name과 port가 "
    "Gateway 리스너와 Service 포트에 어떻게 매칭되는지 보여 주는 필드 연결도입니다.",
    lead="위쪽 parentRefs는 Gateway 리스너를, 아래쪽 backendRefs는 Service와 포트를 가리킵니다",
)

C_GW, C_SEC, C_HOST, C_SVC = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, WARN, ACC, OK))
MK = {}
for _c, _n in ((C_GW, "gw"), (C_SEC, "sec"), (C_HOST, "host"), (C_SVC, "svc")):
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
    fam = KR if any("가" <= c <= "힣" for c in kind) else MONO
    d.t(bx + TEXT_X, by + 21, kind, 13, INK, fam, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        ind = len(txt) - len(txt.lstrip())
        s = txt.lstrip()
        lfam = KR if any("가" <= c <= "힣" for c in s) else MONO
        d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, s, FS, INK if col else MUTED, lfam, "start")
    return h

def link(pts, col):
    d.arrow(pts, col, MK[col], ARROW_SW)

ROUTE_YAML = """
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: kiada
spec:
  parentRefs:
  - name: kiada
    sectionName: http
  hostnames:
  - kiada.example.com
  rules:
  - backendRefs:
    - name: kiada
      port: 80
      weight: 1
"""

GW_YAML = """
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: kiada
spec:
  listeners:
  - name: http
    port: 80
    hostname: "*.example.com"
"""

SVC_YAML = """
apiVersion: v1
kind: Service
metadata:
  name: kiada
spec:
  ports:
  - name: http
    port: 80
"""

PX, PY = 32, 100
PW = width(ROUTE_YAML, "HTTPRoute · kiada")
RX = 520
RW = max(width(GW_YAML, "Gateway · kiada"), width(SVC_YAML, "Service · kiada"), 360)
GY = 100

rh = res(PX, PY, PW, "HTTPRoute · kiada", ROUTE_YAML, {7: C_GW, 8: C_SEC, 10: C_HOST, 13: C_SVC, 14: C_SVC})
gh = res(RX, GY, RW, "Gateway · kiada", GW_YAML, {4: C_GW, 7: C_SEC, 9: C_HOST})
SY = GY + gh + 28
sh = res(RX, SY, RW, "Service · kiada", SVC_YAML, {4: C_SVC, 8: C_SVC})

PR, RL = PX + PW, RX
assert PR + 100 < RL, (PR, RL)
assert max(PY + rh, SY + sh) + 20 < H - 52, (PY + rh, SY + sh)

# 위쪽 연결 (교차 없음): Gateway name -> sectionName -> hostname 교집합(focal)
link([(PR - HL_INSET, rc(PY, 7)), (PR + 32, rc(PY, 7)), (PR + 32, rc(GY, 4)), (RL + HL_INSET - 2, rc(GY, 4))], C_GW)
link([(PR - HL_INSET, rc(PY, 8)), (PR + 64, rc(PY, 8)), (PR + 64, rc(GY, 7)), (RL + HL_INSET - 2, rc(GY, 7))], C_SEC)
link([(PR - HL_INSET, rc(PY, 10)), (PR + 96, rc(PY, 10)), (PR + 96, rc(GY, 9)), (RL + HL_INSET - 2, rc(GY, 9))], C_HOST)

# 아래쪽 연결 (교차 없음): Service name, Service port (CEL 필수)
link([(PR - HL_INSET, rc(PY, 13)), (PR + 64, rc(PY, 13)), (PR + 64, rc(SY, 4)), (RL + HL_INSET - 2, rc(SY, 4))], C_SVC)
link([(PR - HL_INSET, rc(PY, 14)), (PR + 32, rc(PY, 14)), (PR + 32, rc(SY, 8)), (RL + HL_INSET - 2, rc(SY, 8))], C_SVC)

# 카디널리티 표기 (1..N 관계)
d.t(PR + 16, rc(PY, 7) - 10, "N", 11, INFO, MONO, "middle", 600)
d.t(RL - 16, rc(GY, 4) - 10, "M", 11, INFO, MONO, "middle", 600)
d.t(PR + 16, rc(PY, 13) - 10, "N", 11, OK, MONO, "middle", 600)
d.t(RL - 16, rc(SY, 4) - 10, "M", 11, OK, MONO, "middle", 600)

d.legend(H - 52, [
    ("Gateway 이름", INFO),
    ("리스너 선택", WARN),
    ("호스트 교집합 (focal)", ACC),
    ("Service · 포트", OK),
])

d.save("13-02-httproute-parent-backend.svg")
print("ok", PW, RW, PR, RL)
