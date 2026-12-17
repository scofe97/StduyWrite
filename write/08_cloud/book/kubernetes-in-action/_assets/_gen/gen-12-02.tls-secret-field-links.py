# 12-02 §1 TLS Secret 연결 구조 — Ingress 의 spec.tls·rules 가 Secret 과 인증서 SAN 을 찾아가는 필드 연결도
# 본문: Ingress.spec.tls[].secretName 이 같은 네임스페이스의 kubernetes.io/tls Secret 을 찾고,
#       spec.tls[].hosts 가 tls.crt 인증서의 SAN 과 일치해야 하며, spec.rules[].host 가 tls[].hosts 패턴에 매칭된다.
# 값 출처: 12-02 §1 본문 YAML(tls-example-com, *.example.com, kiada.example.com)과 Kubernetes 공식 Ingress TLS 스펙(kubernetes.io/tls, tls.crt, tls.key).
# 타입 스펙: type-er — 리소스(엔티티)·필드·참조 관계. 같은 색 테두리가 한 쌍이고 화살표는 찾는 쪽 -> 찾아지는 쪽이다.
#           선 교차를 없애기 위해 Ingress.spec.tls 는 본문 YAML 순서(secretName 먼저, hosts 뒤)를 쓰고, Secret.metadata 는 namespace 를 name 위로 배치했다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, INK, PAPER2, RULE, KR, MONO

def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))

# ---- 필드 쌍 강조 스타일 (09-04 secret 생성기 확정값 준수) ----
HL_INSET = 8
TEXT_X = 20
ROW = 22
HL_H = ROW - 4        # 18 (이웃 줄 테두리 사이 틈 4)
HEAD = ROW + 10       # 32
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW = 12, 7.2      # 코드 12px mono

W, H = 920, 668
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-02 §1",
    "Ingress.spec.tls 가 Secret 과 인증서 SAN 을 연결하는 구조",
    "Ingress 의 metadata.namespace, spec.tls[].secretName, spec.tls[].hosts, spec.rules[].host 가 "
    "kubernetes.io/tls Secret 과 tls.crt 내부 SAN 필드에 어떻게 연결되는지 보여 주는 필드 연결도입니다.",
    lead="같은 색 테두리가 한 쌍이며 화살표는 참조하는 쪽에서 대상 필드로 향합니다",
)

C_NS, C_NAME, C_SAN, C_HOST = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN))
MK = {}
for _c, _n in ((C_NS, "ns"), (C_NAME, "name"), (C_SAN, "san"), (C_HOST, "host")):
    MK[_c] = "p_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
        f'markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )

def rc(by, n):
    """행 n(1부터) 의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2

def width(yaml, kind):
    """상자 폭 = (들여쓰기 + 글자 수) x 글자폭 최댓값 + 좌우 여백"""
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(kind) * 7.6) + 2 * TEXT_X)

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

INGRESS = """
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: kiada
  namespace: default
spec:
  tls:
  - secretName: tls-example-com
    hosts:
    - "*.example.com"
  rules:
  - host: kiada.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: kiada
            port: { name: http }
"""

SECRET = """
apiVersion: v1
kind: Secret
metadata:
  namespace: default
  name: tls-example-com
type: kubernetes.io/tls
data:
  tls.crt: LS0tLS1CRUdJTi...
  tls.key: LS0tLS1CRUdJTi...
"""

CERT = """
subjectAltName (SAN):
  DNS: *.example.com
public key:
  tls.key(개인 키)와 짝
"""

PX, PY = 48, 100
PW = width(INGRESS, "Ingress · kiada")
RX = 516
RW = max(width(SECRET, "Secret · tls-example-com"), width(CERT, "X.509 인증서 (tls.crt)"), 368)
SY = 100

ih = res(PX, PY, PW, "Ingress · kiada", INGRESS, {5: C_NS, 8: C_NAME, 10: C_SAN, 12: C_HOST})
sh = res(RX, SY, RW, "Secret · tls-example-com", SECRET, {4: C_NS, 5: C_NAME, 8: C_SAN})
CY = SY + sh + 64
ch = res(RX, CY, RW, "X.509 인증서 (tls.crt)", CERT, {2: C_SAN})

PR, RL = PX + PW, RX
assert PR + 100 < RL, (PR, RL)
assert max(PY + ih, CY + ch) + 28 < H - 52, (PY + ih, CY + ch)

# 1. 노랑: 같은 Ingress 안에서 rules[].host -> tls[].hosts 패턴 매칭 (왼쪽 여백 우회)
link([(PX + HL_INSET, rc(PY, 12)), (PX - 20, rc(PY, 12)), (PX - 20, rc(PY, 10)), (PX + HL_INSET - 2, rc(PY, 10))], C_HOST)
# 2. 파랑: 같은 네임스페이스 계약 (Ingress.namespace -> Secret.namespace, 교차 없음)
link([(PR - HL_INSET, rc(PY, 5)), (PR + 44, rc(PY, 5)), (PR + 44, rc(SY, 4)), (RL + HL_INSET - 2, rc(SY, 4))], C_NS)
# 3. 초록: Secret 이름 참조 (spec.tls[].secretName -> Secret.metadata.name, 교차 없음)
link([(PR - HL_INSET, rc(PY, 8)), (PR + 76, rc(PY, 8)), (PR + 76, rc(SY, 5)), (RL + HL_INSET - 2, rc(SY, 5))], C_NAME)
# 4. 주황(focal): 인증서 SAN 일치 계약 (spec.tls[].hosts -> tls.crt 내부 SAN, 교차 없음)
link([(PR - HL_INSET, rc(PY, 10)), (PR + 108, rc(PY, 10)), (PR + 108, rc(CY, 2)), (RL + HL_INSET - 2, rc(CY, 2))], C_SAN)
# 5. 주황(점선): Secret data.tls.crt -> X.509 인증서 복호화 내용
d.arrow([(RX + RW // 2, SY + sh), (RX + RW // 2, CY - 2)], C_SAN, MK[C_SAN], 1.2, "4 3")
d.t(RX + RW // 2 + 12, SY + sh + 36, "base64 디코드 · PEM", 12, MUTED, KR, "start")

d.legend(H - 52, [
    ("같은 네임스페이스", INFO),
    ("Secret 이름", OK),
    ("인증서 SAN (focal)", ACC),
    ("rules 호스트 매칭", WARN),
])

d.save("12-02.tls-secret-field-links.svg")
print("ok", PW, RW, PR, RL)
