# 09-04 §1 secret 볼륨 — Pod 와 Secret 이 서로 찾아가는 필드를 보이는 필드 연결도.
# 본문: Pod 의 secret 볼륨이 kiada-tls Secret 을 이름으로 찾고, items 의 key 로 Secret 의 data 키를 고르고,
#       path 로 컨테이너 /etc/certs 안 파일 이름을 정한다. 화살표는 찾는 쪽 -> 찾아지는 쪽이다.
# 값 출처: Pod 는 09-04 §1 본문 YAML 이다. 줄인 것은 행말 주석 두 개뿐이다(길기만 한 줄).
#       Secret 은 본문에 매니페스트가 없어 08-03 의 `kubectl create secret tls kiada-tls` 가 만드는 모양
#       (type: kubernetes.io/tls, data 키 tls.crt·tls.key)으로 그렸다. 인코딩된 값은 `...` 로 줄였다.
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(이름·키 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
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

W, H = 800, 653
d = D(W, H, "KUBERNETES IN ACTION · 09-04 §1",
      "secret 볼륨이 Secret 을 찾아가는 필드",
      "Pod 매니페스트의 어느 필드가 Secret 의 이름과 키, 컨테이너 안 파일 이름과 마운트 경로로 이어지는지 보여 주는 필드 연결도. "
      "같은 색 테두리가 한 쌍이고 화살표는 찾는 쪽에서 찾아지는 쪽으로 향한다.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

C_MNT, C_NAME, C_KEY, C_PATH, C_DIR = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN, INK))
MK = {}
for _c, _n in ((C_MNT, "mnt"), (C_NAME, "name"), (C_KEY, "key"), (C_PATH, "path"), (C_DIR, "dir")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"), f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')
FS, CW = 11, 6.6   # 코드 11px mono: 글자 폭 6.6


def rc(by, n):
    """행 n(1부터) 의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2


def width(yaml, kind):
    """상자 폭 = (들여쓰기 + 글자 수) x 글자폭 의 최댓값 + 좌우 여백. 제목 폭도 함께 본다."""
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW      # len(r) 은 들여쓰기를 포함한다
    return int(max(w, len(kind) * 7.4) + 2 * TEXT_X)


def hl(bx, cy, bw, col):
    """행 중심 cy 에 색 테두리 하나"""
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


POD = """
apiVersion: v1
kind: Pod
metadata:
  name: kiada-ssl
spec:
  volumes:
  - name: cert-and-key
    secret:
      secretName: kiada-tls
      items:
      - key: tls.crt
        path: example-com.crt
      - key: tls.key
        path: example-com.key
  containers:
  - name: envoy
    image: envoyproxy/envoy:v1.14.1
    volumeMounts:
    - name: cert-and-key
      mountPath: /etc/certs
      readOnly: true
"""
SECRET = """
apiVersion: v1
kind: Secret
metadata:
  name: kiada-tls
type: kubernetes.io/tls
data:
  tls.crt: LS0tLS1CRUdJTi...
  tls.key: LS0tLS1CRUdJTi...
"""
FILES = """
example-com.crt
example-com.key
"""

PX, PY = 44, 100
PW = width(POD, "Pod · kiada-ssl")
RX = 452                                   # 오른쪽 열 x (mountPath 연결선 세로 x = PR + 112 보다 커야 한다)
RW = max(width(SECRET, "Secret · kiada-tls"), width(FILES, "컨테이너 파일  /etc/certs"))
SY, FY = 100, 379

res(PX, PY, PW, "Pod · kiada-ssl", POD, {7: C_MNT, 19: C_MNT, 9: C_NAME, 11: C_KEY, 13: C_KEY, 12: C_PATH, 14: C_PATH, 20: C_DIR})
res(RX, SY, RW, "Secret · kiada-tls", SECRET, {4: C_NAME, 7: C_KEY, 8: C_KEY})
# 파일 상자: 제목이 헤더, 파일 이름 두 줄이 행
fh = HEAD + 2 * ROW + BOT
d.box(RX, FY, RW, fh, PAPER2, RULE, 1.0, 6)
HDR = FY + 17                              # 제목 행 중심 y
hl(RX, HDR, RW, C_DIR)
d.t(RX + TEXT_X, HDR + 4, "컨테이너 파일  /etc/certs", 12, INK, KR, "start", 600)
for n, nm in enumerate(("example-com.crt", "example-com.key"), 1):
    cy = rc(FY, n)
    hl(RX, cy, RW, C_PATH)
    d.t(RX + TEXT_X, cy + 4, nm, FS, INK, MONO, "start")

PR, RL = PX + PW, RX                       # Pod 오른쪽 끝, 오른쪽 열 왼쪽 끝

# 파랑: volumeMounts[].name -> volumes[].name (같은 Pod 안, 왼쪽 여백으로 돌아간다)
link([(PX + HL_INSET, rc(PY, 19)), (PX - 16, rc(PY, 19)), (PX - 16, rc(PY, 7)), (PX + HL_INSET - 2, rc(PY, 7))], C_MNT)
# 초록: secretName -> Secret metadata.name
link([(PR - HL_INSET, rc(PY, 9)), (PR + 22, rc(PY, 9)), (PR + 22, rc(SY, 4)), (RL + HL_INSET - 2, rc(SY, 4))], C_NAME)
# 주황: items[].key -> Secret data 키
link([(PR - HL_INSET, rc(PY, 11)), (PR + 40, rc(PY, 11)), (PR + 40, rc(SY, 7)), (RL + HL_INSET - 2, rc(SY, 7))], C_KEY)
link([(PR - HL_INSET, rc(PY, 13)), (PR + 58, rc(PY, 13)), (PR + 58, rc(SY, 8)), (RL + HL_INSET - 2, rc(SY, 8))], C_KEY)
# 노랑: items[].path -> /etc/certs 안 파일 이름
link([(PR - HL_INSET, rc(PY, 12)), (PR + 76, rc(PY, 12)), (PR + 76, rc(FY, 1)), (RL + HL_INSET - 2, rc(FY, 1))], C_PATH)
link([(PR - HL_INSET, rc(PY, 14)), (PR + 94, rc(PY, 14)), (PR + 94, rc(FY, 2)), (RL + HL_INSET - 2, rc(FY, 2))], C_PATH)
# 흰색: mountPath -> 컨테이너 안 디렉터리
link([(PR - HL_INSET, rc(PY, 20)), (PR + 112, rc(PY, 20)), (PR + 112, HDR), (RL + HL_INSET - 2, HDR)], C_DIR)

d.legend(H - 50, [("volume 이름", C_MNT), ("Secret 이름", C_NAME), ("Secret 키", C_KEY), ("파일 이름", C_PATH), ("mountPath", C_DIR)])
d.save("09-04-secret-field-links.svg")
print("ok", PW, RW)
