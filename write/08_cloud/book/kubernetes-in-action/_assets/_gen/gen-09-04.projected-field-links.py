# 09-04 §4 projected 볼륨 — sources[] 의 configMap·secret·downwardAPI·serviceAccountToken 이 무엇을 찾아가는지 보이는 필드 연결도.
# 본문: kiada-ssl 파드의 projected 볼륨이 sources[].configMap.name 으로 ConfigMap 을, sources[].secret.name 으로 Secret 을 찾고,
#       items[].key 로 data 키를 고르며 items[].path 로 /etc/envoy 안 파일 이름을 정한다. §1 의 secret 볼륨은 secretName 이었지만
#       projected 안에서는 name 이다. kube-api-access 볼륨은 같은 모양에 serviceAccountToken·downwardAPI 소스가 더해진다.
#       화살표는 찾는 쪽 -> 찾아지는 쪽이다.
# 값 출처: 위 Pod(kiada-ssl)와 kube-api-access 조각은 09-04 §4 본문 YAML 이다. 줄인 것은 행말 주석뿐이다.
#       ConfigMap kiada-ssl-config·kube-root-ca.crt 와 Secret kiada-tls 는 §4 본문에 매니페스트가 없어 이름·키만 본문 값을 쓰고
#       나머지 줄(apiVersion·kind·type·긴 값 생략 표기)은 09-03 §1 도식과 §1 secret 도식의 모양을 따랐다.
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(이름·키 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))

# ---- 필드 쌍 강조 스타일 (gen-09-04.secret-field-links.py 와 같은 값) ----
HL_INSET = 8        # 색 테두리가 상자 가장자리에서 안쪽으로 들어간 거리
TEXT_X = 20         # 글자 시작 x (상자 왼쪽 가장자리 기준) -> 테두리 안쪽 좌우 여백 12
ROW = 22            # 줄 간격(행 피치)
HL_H = ROW - 4      # 색 테두리 높이 -> 이웃 줄 테두리 사이 틈 4
HEAD = ROW + 10     # 상자 제목 영역 높이
BOT = ROW // 2      # 마지막 행 아래 여백
HL_SW = 1.0         # 테두리 선 두께
HL_STROKE_MIX = 0.55  # 테두리 선: 원색 55% + 상자 바탕 45%
HL_FILL_ALPHA = "18"  # 채움: 선색 위에 얹는 투명도(16진 0x18 = 약 9%)
ARROW_SW = 1.4      # 연결선 두께
FS, CW = 11, 6.6    # 코드 11px mono: 글자 폭 6.6


def width(yaml, kind):
    """상자 폭 = (들여쓰기 + 글자 수) x 글자폭 의 최댓값 + 좌우 여백. 제목 폭도 함께 본다."""
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW      # len(r) 은 들여쓰기를 포함한다
    return int(max(w, len(kind) * 7.4) + 2 * TEXT_X)


def box_h(n):
    return HEAD + n * ROW + BOT


# ---- 레이아웃 (D 를 만들기 전에 캔버스 높이를 정해야 한다) ----
POD_N, CM_N, SEC_N, KUBE_N, CA_N = 31, 6, 8, 18, 6
PX, PY = 24, 112
RX = 430
CMY = PY + 126
SY = CMY + box_h(CM_N) + 30
FY = SY + box_h(SEC_N) + 30
BY = PY + box_h(POD_N) + 64
SAY = BY + HEAD + 5 * ROW + ROW // 2 - (HEAD + ROW // 2)   # 소스 6행 중심에 1행 중심을 맞춘다
CAY = SAY + box_h(1) + 30
NSY = CAY + box_h(CA_N) + 30
W, H = 1000, NSY + box_h(1) + 70

d = D(W, H, "KUBERNETES IN ACTION · 09-04 §4",
      "projected 볼륨의 sources[] 가 찾아가는 필드",
      "projected 볼륨의 sources 항목인 configMap·secret·downwardAPI·serviceAccountToken 이 각각 어떤 리소스 이름과 키를 찾는지 보여 주는 필드 연결도. "
      "같은 색 테두리가 한 쌍이고 화살표는 찾는 쪽에서 찾아지는 쪽으로 향한다.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

C_VOL, C_NAME, C_KEY, C_PATH, C_DIR, C_SELF = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN, INK, MUTED))
MK = {}
for _c, _n in ((C_VOL, "vol"), (C_NAME, "name"), (C_KEY, "key"), (C_PATH, "path"), (C_DIR, "dir"), (C_SELF, "self")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"), f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')


def rc(by, n):
    """행 n(1부터) 의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2


def hl(bx, cy, bw, col):
    """행 중심 cy 에 색 테두리 하나"""
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


def res(bx, by, bw, kind, yaml, marks):
    rows = yaml.strip("\n").split("\n")
    h = box_h(len(rows))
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


def plain(bx, by, bw, kind, rows, marks, head_col=None):
    """한 줄이 한 항목인 상자(파일 목록·파드 자신의 값). 제목 줄도 색 칠할 수 있다."""
    h = box_h(len(rows))
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    if head_col:
        hl(bx, by + 17, bw, head_col)
    d.t(bx + TEXT_X, by + 21, kind, 12, INK, KR, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        d.t(bx + TEXT_X, cy + 4, txt, FS, INK if col else MUTED, MONO if txt.isascii() else KR, "start")
    return h


def link(pts, col, dash=None):
    d.arrow(pts, col, MK[col], ARROW_SW, dash)


POD = """
apiVersion: v1
kind: Pod
metadata:
  name: kiada-ssl
spec:
  securityContext:
    fsGroup: 101
  volumes:
  - name: etc-envoy
    projected:
      sources:
      - configMap:
          name: kiada-ssl-config
          items:
          - key: envoy.yaml
            path: envoy.yaml
      - secret:
          name: kiada-tls
          items:
          - key: tls.crt
            path: example-com.crt
          - key: tls.key
            path: example-com.key
            mode: 0640
  containers:
  - name: envoy
    image: envoyproxy/envoy:v1.14.1
    volumeMounts:
    - name: etc-envoy
      mountPath: /etc/envoy
      readOnly: true
"""
CM = """
apiVersion: v1
kind: ConfigMap
metadata:
  name: kiada-ssl-config
data:
  envoy.yaml: |
    # envoy 설정 본문 (생략)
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
KUBE = """
volumes:
- name: kube-api-access-gc7lf
  projected:
    defaultMode: 420
    sources:
      - serviceAccountToken:
          expirationSeconds: 3607
          path: token
      - configMap:
          items:
            - key: ca.crt
              path: ca.crt
          name: kube-root-ca.crt
      - downwardAPI:
          items:
            - fieldRef:
                fieldPath: metadata.namespace
              path: namespace
"""
CA = """
apiVersion: v1
kind: ConfigMap
metadata:
  name: kube-root-ca.crt
data:
  ca.crt: LS0tLS1CRUdJTi...
"""

# ── 위 칸: 내가 정의한 projected 볼륨 ─────────────────────────────
PW = width(POD, "Pod · kiada-ssl")
RW = max(width(CM, "ConfigMap · kiada-ssl-config"), width(SECRET, "Secret · kiada-tls"), 320)
d.t(PX, PY - 10, "A. 직접 정의한 projected 볼륨 — kiada-ssl", 12, MUTED, KR, "start", 600)

# 같은 Secret 이 §1 에서는 secretName, 여기서는 name 이라는 점을 초록(리소스 이름 쌍)과 같은 색으로 짚는다.
d.o.append(f'<rect x="{RX}" y="{PY}" width="{RW}" height="92" rx="6" fill="{C_NAME}{HL_FILL_ALPHA}" stroke="{C_NAME}" stroke-width="{HL_SW}"/>')
d.t(RX + TEXT_X, PY + 22, "같은 Secret 을 가리키는 필드 이름", 12, INK, KR, "start", 600)
d.t(RX + TEXT_X, PY + 46, "§1  volumes[].secret.secretName: kiada-tls", FS, MUTED, MONO, "start")
d.t(RX + TEXT_X, PY + 64, "§4  sources[].secret.name:       kiada-tls", FS, INK, MONO, "start")
d.t(RX + TEXT_X, PY + 82, "configMap 소스 · name", 11, MUTED, KR, "start")

res(PX, PY, PW, "Pod · kiada-ssl", POD, {9: C_VOL, 29: C_VOL, 13: C_NAME, 18: C_NAME, 15: C_KEY, 20: C_KEY, 22: C_KEY,
                                        16: C_PATH, 21: C_PATH, 23: C_PATH, 30: C_DIR})
res(RX, CMY, RW, "ConfigMap · kiada-ssl-config", CM, {4: C_NAME, 6: C_KEY})
res(RX, SY, RW, "Secret · kiada-tls", SECRET, {4: C_NAME, 7: C_KEY, 8: C_KEY})
plain(RX, FY, RW, "컨테이너 envoy 의 /etc/envoy", ["envoy.yaml", "example-com.crt", "example-com.key"],
      {1: C_PATH, 2: C_PATH, 3: C_PATH}, head_col=C_DIR)

PR, RL = PX + PW, RX
assert PR + 126 < RL, (PR, RL)
HDR = FY + 17                              # 제목 행 중심 y
# 파랑: volumeMounts[].name -> volumes[].name (같은 Pod 안, 왼쪽 여백으로 돌아간다)
link([(PX + HL_INSET, rc(PY, 29)), (PX - 16, rc(PY, 29)), (PX - 16, rc(PY, 9)), (PX + HL_INSET - 2, rc(PY, 9))], C_VOL)
# 초록: sources[].configMap.name / secret.name -> 리소스 metadata.name
link([(PR - HL_INSET, rc(PY, 13)), (PR + 14, rc(PY, 13)), (PR + 14, rc(CMY, 4)), (RL + HL_INSET - 2, rc(CMY, 4))], C_NAME)
link([(PR - HL_INSET, rc(PY, 18)), (PR + 28, rc(PY, 18)), (PR + 28, rc(SY, 4)), (RL + HL_INSET - 2, rc(SY, 4))], C_NAME)
# 주황: items[].key -> data 키
link([(PR - HL_INSET, rc(PY, 15)), (PR + 42, rc(PY, 15)), (PR + 42, rc(CMY, 6)), (RL + HL_INSET - 2, rc(CMY, 6))], C_KEY)
link([(PR - HL_INSET, rc(PY, 20)), (PR + 56, rc(PY, 20)), (PR + 56, rc(SY, 7)), (RL + HL_INSET - 2, rc(SY, 7))], C_KEY)
link([(PR - HL_INSET, rc(PY, 22)), (PR + 70, rc(PY, 22)), (PR + 70, rc(SY, 8)), (RL + HL_INSET - 2, rc(SY, 8))], C_KEY)
# 노랑: items[].path -> /etc/envoy 안 파일 이름
link([(PR - HL_INSET, rc(PY, 16)), (PR + 84, rc(PY, 16)), (PR + 84, rc(FY, 1)), (RL + HL_INSET - 2, rc(FY, 1))], C_PATH)
link([(PR - HL_INSET, rc(PY, 21)), (PR + 98, rc(PY, 21)), (PR + 98, rc(FY, 2)), (RL + HL_INSET - 2, rc(FY, 2))], C_PATH)
link([(PR - HL_INSET, rc(PY, 23)), (PR + 112, rc(PY, 23)), (PR + 112, rc(FY, 3)), (RL + HL_INSET - 2, rc(FY, 3))], C_PATH)
# 흰색: mountPath -> 컨테이너 안 디렉터리
link([(PR - HL_INSET, rc(PY, 30)), (PR + 126, rc(PY, 30)), (PR + 126, HDR), (RL + HL_INSET - 2, HDR)], C_DIR)

# ── 아래 칸: 모든 파드에 붙는 kube-api-access 볼륨 ───────────────
BW = width(KUBE, "Pod · volumes (kubectl get pod -o yaml)")
d.t(PX, BY - 10, "B. 파드마다 자동으로 붙는 kube-api-access 볼륨", 12, MUTED, KR, "start", 600)
res(PX, BY, BW, "Pod · volumes (kubectl get pod -o yaml)", KUBE, {13: C_NAME, 11: C_KEY, 6: C_SELF, 17: C_SELF})
BR = PX + BW
assert BR + 56 < RL, (BR, RL)

# 오른쪽 열은 소스 행에 맞춰 세로로 놓는다. serviceAccountToken 은 찾을 리소스가 없고 파드의 값을 쓴다.
plain(RX, SAY, RW, "이 Pod 의 ServiceAccount", ["토큰"], {1: C_SELF})
res(RX, CAY, RW, "ConfigMap · kube-root-ca.crt", CA, {4: C_NAME, 6: C_KEY})
plain(RX, NSY, RW, "이 Pod 의 metadata", ["namespace"], {1: C_SELF})

# 점선 회색: 찾을 리소스 없이 파드 자신의 값을 쓰는 소스
link([(BR - HL_INSET, rc(BY, 6)), (BR + 14, rc(BY, 6)), (BR + 14, rc(SAY, 1)), (RL + HL_INSET - 2, rc(SAY, 1))], C_SELF, "4 4")
link([(BR - HL_INSET, rc(BY, 17)), (BR + 28, rc(BY, 17)), (BR + 28, rc(NSY, 1)), (RL + HL_INSET - 2, rc(NSY, 1))], C_SELF, "4 4")
# 초록·주황: configMap.name -> ConfigMap 이름, items[].key -> data 키
link([(BR - HL_INSET, rc(BY, 13)), (BR + 42, rc(BY, 13)), (BR + 42, rc(CAY, 4)), (RL + HL_INSET - 2, rc(CAY, 4))], C_NAME)
link([(BR - HL_INSET, rc(BY, 11)), (BR + 56, rc(BY, 11)), (BR + 56, rc(CAY, 6)), (RL + HL_INSET - 2, rc(CAY, 6))], C_KEY)

d.legend(H - 54, [("volume 이름", C_VOL), ("리소스 이름", C_NAME), ("데이터 키", C_KEY), ("파일 이름", C_PATH),
                  ("mountPath", C_DIR), ("파드 자신의 값", C_SELF)])
d.save("09-04-projected-field-links.svg")
print("ok", PW, BW, RW, "FY", FY, "NSY", NSY, "H", H)
