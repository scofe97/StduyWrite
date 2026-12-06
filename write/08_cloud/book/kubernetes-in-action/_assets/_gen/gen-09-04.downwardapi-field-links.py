# 09-04 §3 downwardAPI 볼륨 — Pod 가 자기 자신의 필드를 찾아 파일로 쓰는 길을 보이는 필드 연결도.
# 본문: items[].fieldRef.fieldPath 는 같은 Pod 의 metadata 필드를, resourceFieldRef 의 containerName·resource 는
#       그 컨테이너의 resources 값을 찾는다. items[].path 는 마운트 경로 안 파일 이름이 된다. 화살표는 찾는 쪽 -> 찾아지는 쪽이다.
# 값 출처: 09-04 §3 본문의 두 YAML 조각(name.txt 조각, cpu_limit 조각)을 한 Pod 로 합쳤다. `limits.cpu: 250m` 은 본문 확인 문장의 값이다.
#       본문에 없는 줄은 둘이다: metadata.name 값(downward-demo)과 image 줄(busybox). 둘 다 필드 연결과 무관한 자리 채움 값이다.
# 타입 스펙: type-er — 엔티티(Pod)·필드·관계(이름·경로 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
# 실행: _assets 폴더에서 `python3 _gen/gen-09-04.downwardapi-field-links.py` (dd.py 가 _assets 에 있다).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))

# ---- 필드 쌍 강조 스타일 (secret 필드 연결도 gen-09-04.secret-field-links.py 와 같은 값) ----
HL_INSET = 8        # 색 테두리가 상자 가장자리에서 안쪽으로 들어간 거리
TEXT_X = 20         # 글자 시작 x (상자 왼쪽 가장자리 기준)
ROW = 22            # 줄 간격(행 피치)
HL_H = ROW - 4      # 색 테두리 높이 -> 이웃 줄 테두리 사이 틈 4
HEAD = ROW + 10     # 상자 제목 영역 높이
BOT = ROW // 2     # 마지막 행 아래 여백
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4

W, H = 760, 785
d = D(W, H, "KUBERNETES IN ACTION · 09-04 §3",
      "downwardAPI 볼륨이 파드 자신을 찾아가는 필드",
      "한 Pod 매니페스트 안에서 fieldRef 는 metadata 필드를, resourceFieldRef 는 컨테이너 resources 값을 찾고, "
      "items 의 path 는 마운트 경로 안 파일 이름이 되는 관계를 보여 주는 필드 연결도. "
      "같은 색 테두리가 한 쌍이고 화살표는 찾는 쪽에서 찾아지는 쪽으로 향한다.",
      "같은 색 테두리가 한 쌍입니다. 화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다")

C_MNT, C_NAME, C_RES, C_PATH, C_DIR = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN, INK))
MK = {}
for _c, _n in ((C_MNT, "mnt"), (C_NAME, "name"), (C_RES, "res"), (C_PATH, "path"), (C_DIR, "dir")):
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
  name: downward-demo
spec:
  volumes:
  - name: metadata
    downwardAPI:
      items:
      - path: name.txt
        fieldRef:
          fieldPath: metadata.name
      - path: cpu_limit
        resourceFieldRef:
          containerName: foo
          resource: limits.cpu
          divisor: 1m
  containers:
  - name: foo
    image: busybox
    resources:
      limits:
        cpu: 250m
    volumeMounts:
    - name: metadata
      mountPath: /etc/pod
"""
FILES = ("name.txt", "cpu_limit")
FTITLE = "컨테이너 파일  /etc/pod"

PX, PY = 96, 100
PW = width(POD, "Pod · downward-demo")
RX = PX + PW + 110                         # 오른쪽 열 x
RW = width("\n".join(FILES), FTITLE) + 20
FY = 290

# 행 번호: 4 name · 7 volumes.name · 10 path · 12 fieldPath · 13 path · 15 containerName · 16 resource
#          19 containers.name · 23 limits.cpu · 25 volumeMounts.name · 26 mountPath
res(PX, PY, PW, "Pod · downward-demo", POD,
    {4: C_NAME, 12: C_NAME, 7: C_MNT, 25: C_MNT, 15: C_RES, 19: C_RES, 16: C_RES, 23: C_RES,
     10: C_PATH, 13: C_PATH, 26: C_DIR})

# 파일 상자: 제목 줄이 mountPath 의 도착점, 파일 이름 두 줄이 path 의 도착점
fh = HEAD + len(FILES) * ROW + BOT
d.box(RX, FY, RW, fh, PAPER2, RULE, 1.0, 6)
HDR = FY + 17                              # 제목 행 중심 y
hl(RX, HDR, RW, C_DIR)
d.t(RX + TEXT_X, HDR + 4, FTITLE, 12, INK, KR, "start", 600)
for n, nm in enumerate(FILES, 1):
    cy = rc(FY, n)
    hl(RX, cy, RW, C_PATH)
    d.t(RX + TEXT_X, cy + 4, nm, FS, INK, MONO, "start")

PR, RL, RR = PX + PW, RX, RX + RW

# 왼쪽 여백으로 돌아가는 같은 Pod 안 참조. 안쪽부터 짧은 구간 순으로 바깥 x 를 준다.
# 초록: fieldRef.fieldPath -> metadata.name
link([(PX + HL_INSET, rc(PY, 12)), (PX - 14, rc(PY, 12)), (PX - 14, rc(PY, 4)), (PX + HL_INSET - 2, rc(PY, 4))], C_NAME)
# 빨강(ACC): resourceFieldRef.containerName -> containers[].name
link([(PX + HL_INSET, rc(PY, 15)), (PX - 28, rc(PY, 15)), (PX - 28, rc(PY, 19)), (PX + HL_INSET - 2, rc(PY, 19))], C_RES)
# 빨강(ACC): resourceFieldRef.resource -> containers[].resources.limits.cpu
link([(PX + HL_INSET, rc(PY, 16)), (PX - 42, rc(PY, 16)), (PX - 42, rc(PY, 23)), (PX + HL_INSET - 2, rc(PY, 23))], C_RES)
# 파랑: volumeMounts[].name -> volumes[].name
link([(PX + HL_INSET, rc(PY, 25)), (PX - 56, rc(PY, 25)), (PX - 56, rc(PY, 7)), (PX + HL_INSET - 2, rc(PY, 7))], C_MNT)

# 노랑: items[].path -> 마운트 경로 안 파일 이름
link([(PR - HL_INSET, rc(PY, 10)), (PR + 30, rc(PY, 10)), (PR + 30, rc(FY, 1)), (RL + HL_INSET - 2, rc(FY, 1))], C_PATH)
link([(PR - HL_INSET, rc(PY, 13)), (PR + 60, rc(PY, 13)), (PR + 60, rc(FY, 2)), (RL + HL_INSET - 2, rc(FY, 2))], C_PATH)
# 흰색: mountPath -> 컨테이너 안 디렉터리. 파일 상자 오른쪽으로 돌아 제목 줄에 닿는다.
link([(PR - HL_INSET, rc(PY, 26)), (RR + 22, rc(PY, 26)), (RR + 22, HDR), (RR - HL_INSET + 2, HDR)], C_DIR)

d.legend(H - 50, [("volume 이름", C_MNT), ("파드 이름", C_NAME), ("컨테이너 이름·리소스", C_RES), ("파일 이름", C_PATH), ("mountPath", C_DIR)])
d.save("09-04-downwardapi-field-links.svg")
print("ok", PW, RW)
