# 03-02 §6 부모 차트와 서브차트 값 전달 — YAML 필드 연결도(type-er).
# 본문: 부모 parent-app/values.yaml 의 서브차트 이름 키(sub-backend:)는 해당 서브차트 로컬 값만 덮어쓰고,
#       global: 영역(environment, clusterDomain)은 sub-backend 와 형제 서브차트 모두에 전파된다.
# 필드 순서: 원문 parent-app/values.yaml(§6) 순서를 그대로 유지한다.
# 값 출처: parent-app/values.yaml 은 03-02 §6 본문 코드, sub-backend 기본값(포트 80·복제본 1)과
#         렌더 결과(port: 8080, replicas: 3, env: production)도 §6 본문 실측에서 가져왔다.
# 타입 스펙: type-er — 엔티티(파일·유효 .Values)·필드·관계(값 전달). 쌍마다 색 하나, 양 끝 필드에 같은 색 테두리.
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, ACC, OK, WARN, INFO, MUTED, INK, PAPER2, RULE, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색."""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# ---- 필드 쌍 강조 스타일 (diagram-draw.md 확정 값) ----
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

PARENT_YAML = """
sub-backend:
  replicaCount: 3
  service:
    port: 8080
global:
  environment: production
  clusterDomain: cluster.local
"""

SUB_A_YAML = """
replicaCount: 3  # default: 1
service:
  port: 8080  # default: 80
global:
  environment: production
  clusterDomain: cluster.local
"""

SUB_B_YAML = """
global:
  environment: production
  clusterDomain: cluster.local
"""


def rc(by, n):
    """행 n(1부터) 의 중심 y."""
    return by + HEAD + (n - 1) * ROW + ROW // 2


def box_width(yaml_txt, title):
    """상자 폭 = (들여쓰기 + 글자 수) x 글자폭 최댓값 + 좌우 여백. 4의 배수로 올림."""
    rows = yaml_txt.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    tw = sum(12.0 if ord(ch) > 127 else 7.4 for ch in title)
    raw = int(max(w, tw) + 2 * TEXT_X)
    return ((raw + 3) // 4) * 4


def box_height(yaml_txt):
    return HEAD + len(yaml_txt.strip("\n").split("\n")) * ROW + BOT


PX, PY = 24, 140
PW = box_width(PARENT_YAML, "parent-app/values.yaml")
PR = PX + PW

SY1 = 108
SH1 = box_height(SUB_A_YAML)
SY2 = ((SY1 + SH1 + 28 + 3) // 4) * 4
SH2 = box_height(SUB_B_YAML)

RX = ((PR + 124 + 44 + 3) // 4) * 4
RW = max(
    box_width(SUB_A_YAML, "sub-backend · 유효 .Values"),
    box_width(SUB_B_YAML, "형제 서브차트 · 유효 .Values"),
)

W = ((RX + RW + 48 + 3) // 4) * 4
LEGEND_Y = ((max(PY + box_height(PARENT_YAML), SY2 + SH2) + 28 + 3) // 4) * 4
H = LEGEND_Y + 48

d = D(
    W,
    H,
    "HELM · 03-02 §6",
    "부모 values.yaml 이 서브차트로 전달되는 필드 연결",
    "부모 차트 values.yaml 의 서브차트 이름 키(sub-backend)는 해당 서브차트 로컬 값만 덮어쓰고, "
    "global 영역은 모든 서브차트에 함께 전달되는 필드 연결도.",
    lead="같은 색 테두리가 한 쌍입니다. 화살표는 부모 values.yaml 에서 서브차트 유효 .Values 로 향합니다",
)

C_SCOPE, C_LOCAL, C_ENV, C_DOM = (
    mix(c, PAPER2, HL_STROKE_MIX) for c in (ACC, INFO, OK, WARN)
)
MK = {}
for _c, _n in ((C_SCOPE, "scope"), (C_LOCAL, "local"), (C_ENV, "env"), (C_DOM, "dom")):
    MK[_c] = "p_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" '
        f'markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )


def hl(bx, cy, bw, col):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" '
        f'width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" '
        f'fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>'
    )


def res(bx, by, bw, title, yaml_txt, marks, title_fam=MONO, title_hl=None):
    rows = yaml_txt.strip("\n").split("\n")
    h = HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    hdr_cy = by + 17
    if title_hl:
        hl(bx, hdr_cy, bw, title_hl)
    d.t(bx + TEXT_X, hdr_cy + 4, title, 12, INK, title_fam, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        ind = len(txt) - len(txt.lstrip())
        d.t(
            round(bx + TEXT_X + ind * CW, 1),
            cy + 4,
            txt.lstrip(),
            FS,
            INK if col else MUTED,
            MONO,
            "start",
        )
    return h


def link(pts, col):
    d.arrow(pts, col, MK[col], ARROW_SW)


def branch(x_start, y_start, x_mid, targets, col):
    """한 필드에서 여러 서브차트 필드로 직각 분기한다."""
    d.line(x_start, y_start, x_mid, y_start, col, ARROW_SW)
    d.o.append(f'<circle cx="{x_mid}" cy="{y_start}" r="2.5" fill="{col}"/>')
    for x_end, y_end in targets:
        d.arrow([(x_mid, y_start), (x_mid, y_end), (x_end, y_end)], col, MK[col], ARROW_SW)


res(
    PX,
    PY,
    PW,
    "parent-app/values.yaml",
    PARENT_YAML,
    {1: C_SCOPE, 2: C_LOCAL, 4: C_LOCAL, 6: C_ENV, 7: C_DOM},
    title_fam=MONO,
)
res(
    RX,
    SY1,
    RW,
    "sub-backend · 유효 .Values",
    SUB_A_YAML,
    {1: C_LOCAL, 3: C_LOCAL, 5: C_ENV, 6: C_DOM},
    title_fam=KR,
    title_hl=C_SCOPE,
)
res(
    RX,
    SY2,
    RW,
    "형제 서브차트 · 유효 .Values",
    SUB_B_YAML,
    {2: C_ENV, 3: C_DOM},
    title_fam=KR,
)

RL = RX
HDR1 = SY1 + 17

# 주황: sub-backend: 키 -> sub-backend 서브차트 스코프 매칭
link(
    [(PR - HL_INSET, rc(PY, 1)), (PR + 28, rc(PY, 1)), (PR + 28, HDR1), (RL + HL_INSET - 2, HDR1)],
    C_SCOPE,
)
# 파랑: 서브차트 로컬 오버라이드 (replicaCount, service.port) -> sub-backend 에만 적용
link(
    [(PR - HL_INSET, rc(PY, 2)), (PR + 52, rc(PY, 2)), (PR + 52, rc(SY1, 1)), (RL + HL_INSET - 2, rc(SY1, 1))],
    C_LOCAL,
)
link(
    [(PR - HL_INSET, rc(PY, 4)), (PR + 76, rc(PY, 4)), (PR + 76, rc(SY1, 3)), (RL + HL_INSET - 2, rc(SY1, 3))],
    C_LOCAL,
)
# 초록: global.environment -> sub-backend 와 형제 서브차트 모두에 전파
branch(
    PR - HL_INSET,
    rc(PY, 6),
    PR + 100,
    [(RL + HL_INSET - 2, rc(SY1, 5)), (RL + HL_INSET - 2, rc(SY2, 2))],
    C_ENV,
)
# 노랑: global.clusterDomain -> sub-backend 와 형제 서브차트 모두에 전파
branch(
    PR - HL_INSET,
    rc(PY, 7),
    PR + 124,
    [(RL + HL_INSET - 2, rc(SY1, 6)), (RL + HL_INSET - 2, rc(SY2, 3))],
    C_DOM,
)

d.legend(
    LEGEND_Y,
    [
        ("서브차트 키", C_SCOPE),
        ("로컬 오버라이드", C_LOCAL),
        ("global 환경", C_ENV),
        ("global 도메인", C_DOM),
    ],
)
d.save("03-02.subchart-values-flow.svg")
print("ok", W, H, PW, RW, RX)
