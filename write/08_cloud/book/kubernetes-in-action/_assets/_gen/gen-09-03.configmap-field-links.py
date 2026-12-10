# 09-03 §1 configMap 볼륨이 ConfigMap 을 찾아가고 파일로 나타나는 길 — 매니페스트 전체를 보이는 필드 연결도.
# 본문: Pod 의 volumes[].configMap.name 이 ConfigMap 이름을 찾고, items[].key 가 data 의 키를 고르며,
#       items[].path 가 마운트 안 파일 이름이 된다. volumeMounts[].name 은 volumes[].name 을 찾는다.
# 값 출처: Pod 는 대상 문서 본문의 두 YAML(kiada-ssl 전체 + items 조각)을 합쳤다. 문서에 ConfigMap 매니페스트가
#       없어 ConfigMap 은 책 예제 저장소 luksa/kubernetes-in-action-2nd-edition 커밋 a511b9e 의
#       Chapter09/cm.kiada-ssl-config.yaml(9장 원문, 68줄)에서 가져왔고, envoy.yaml 본문(8~68행)을 한 줄로, status-message 값 뒤쪽을 …로 줄였다.
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(이름 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
#           화살표는 찾는 쪽 -> 찾아지는 쪽. 필드 순서는 원문 그대로(선 교차를 줄이려고 바꾸지 않음).
#           마운트 경로 선이 파일 이름 선과 한 번 만나는 것은 두 선의 출발 순서(파일 이름이 위)와
#           도착 순서(마운트 경로가 위)가 엇갈려서 생기며, 순서를 지키는 한 피할 수 없다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 1000, 640
d = D(W, H, "KUBERNETES IN ACTION · 09-03 §1",
      "configMap 볼륨은 이름과 키로 ConfigMap 을 찾는다",
      "Pod 매니페스트의 어느 필드가 ConfigMap 의 이름과 data 키를 찾고 컨테이너 안 파일 이름이 되는지 보여 주는 "
      "필드 연결도. 같은 색 테두리가 한 쌍이고 화살표는 찾는 쪽에서 찾아지는 쪽으로 향한다.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))

# ---- 필드 쌍 강조 스타일 (09-04 secret 생성기와 같은 값) ----
HL_INSET = 8        # 색 테두리가 상자 가장자리에서 안쪽으로 들어간 거리
TEXT_X = 20         # 글자 시작 x (상자 왼쪽 가장자리 기준)
ROW = 22            # 줄 간격(행 피치)
HL_H = ROW - 4      # 색 테두리 높이 -> 이웃 줄 테두리 사이 틈 4
HEAD = ROW + 10     # 상자 제목 영역 높이
BOT = 11            # 마지막 행 아래 여백 (ROW/2)
HL_SW = 1.0         # 테두리 선 두께
HL_STROKE_MIX = 0.55  # 테두리 선: 원색 55% + 상자 바탕 45%
HL_FILL_ALPHA = "18"  # 채움 투명도(0x18 = 약 9%)
ARROW_SW = 1.4      # 연결선 두께

C_VOL, C_NAME, C_KEY, C_PATH, C_MNT = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN, INK))
MK = {}
for _c, _n in ((C_VOL, "vol"), (C_NAME, "name"), (C_KEY, "key"), (C_PATH, "path"), (C_MNT, "mnt")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"), f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')
FS, CW = 13, 7.8   # 코드 13px mono: 글자 폭 7.8 (본문 폭 렌더에서 1.3% 목표)


def rc(by, n):
    """행 n(1부터) 의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2


def width(yaml, kind):
    """상자 폭 = (들여쓰기 + 글자 수) x 글자폭 의 최댓값 + 좌우 여백. 제목 폭도 함께 본다."""
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(kind) * 7.4) + 2 * TEXT_X)


def hl(bx, cy, bw, col):
    """행 중심 cy 에 색 테두리 하나"""
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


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


POD = """
apiVersion: v1
kind: Pod
metadata:
  name: kiada-ssl
spec:
  volumes:
  - name: envoy-config
    configMap:
      name: kiada-ssl-config
      items:
      - key: envoy.yaml
        path: envoy.yaml
  containers:
  - name: envoy
    image: luksa/kiada-ssl-proxy:0.1
    volumeMounts:
    - name: envoy-config
      mountPath: /etc/envoy
"""
CM = """
apiVersion: v1
kind: ConfigMap
metadata:
  name: kiada-ssl-config
data:
  status-message: "This status message is set in …"
  envoy.yaml: |
    # envoy 설정 본문 (생략)
"""
FILES = """
/etc/envoy/
  envoy.yaml
"""

PX, PY = 52, 110
RX = 520                                   # 오른쪽 열 x (마지막 연결선 세로 x = PR + 130 보다 커야 한다)
PW = width(POD, "Pod · kiada-ssl")
RW = max(width(CM, "ConfigMap · kiada-ssl-config"), width(FILES, "컨테이너 envoy 안"), 360)
CMY = 110
ph = res(PX, PY, PW, "Pod · kiada-ssl", POD,
         {7: C_VOL, 17: C_VOL, 9: C_NAME, 11: C_KEY, 12: C_PATH, 18: C_MNT})
ch_ = res(RX, CMY, RW, "ConfigMap · kiada-ssl-config", CM, {4: C_NAME, 7: C_KEY})
FY = CMY + ch_ + 60
res(RX, FY, RW, "컨테이너 envoy 안", FILES, {1: C_MNT, 2: C_PATH})

PR, RL = PX + PW, RX
assert PR + 130 < RL, (PR, RL)
# 같은 상자 안 쌍: volumeMounts[].name -> volumes[].name. 왼쪽 여백으로 돌아 나간다.
link([(PX + HL_INSET, rc(PY, 17)), (PX - 16, rc(PY, 17)), (PX - 16, rc(PY, 7)), (PX + HL_INSET - 2, rc(PY, 7))], C_VOL)
# 상자 사이 쌍
link([(PR - HL_INSET, rc(PY, 9)), (PR + 40, rc(PY, 9)), (PR + 40, rc(CMY, 4)), (RL + HL_INSET - 2, rc(CMY, 4))], C_NAME)
link([(PR - HL_INSET, rc(PY, 11)), (PR + 70, rc(PY, 11)), (PR + 70, rc(CMY, 7)), (RL + HL_INSET - 2, rc(CMY, 7))], C_KEY)
link([(PR - HL_INSET, rc(PY, 12)), (PR + 100, rc(PY, 12)), (PR + 100, rc(FY, 2)), (RL + HL_INSET - 2, rc(FY, 2))], C_PATH)
link([(PR - HL_INSET, rc(PY, 18)), (PR + 130, rc(PY, 18)), (PR + 130, rc(FY, 1)), (RL + HL_INSET - 2, rc(FY, 1))], C_MNT)


d.legend(H - 50, [("볼륨 이름", C_VOL), ("ConfigMap 이름", C_NAME), ("data 키", C_KEY), ("파일 이름", C_PATH), ("마운트 경로", C_MNT)])
d.save("09-03.configmap-field-links.svg")
print("ok", PW, RW)
