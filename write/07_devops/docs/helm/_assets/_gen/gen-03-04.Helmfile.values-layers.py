# 타입 스펙: type-data-flow
# 3절 환경과 값 계층 — 환경 파일에서 Helm -f 적용까지 replicaCount 덮어쓰기 흐름
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

# ── 1. 파라미터 계약 (type-data-flow) ──────────────────────
LANES = [
    ("ENV",  "환경 상태",   "ENV"),
    ("TMPL", "gotmpl 렌더", "TMPL"),
    ("HELM", "Helm CLI",    "HELM"),
]

STEPS = [
    ("01", "환경 파일",   False),
    ("02", "공통 values", False),
    ("03", "앱별 values", False),
    ("04", "최종 -f 적용", True),
]

# ── 2. 레이아웃 공식 (전부 4의 배수) ───────────────────────
X_LEFT = 12
LABEL_COL_W = 112
STEP_SLOT_W = 192
RIGHT_PAD = 28
W = X_LEFT + LABEL_COL_W + len(STEPS) * STEP_SLOT_W + RIGHT_PAD  # 920

HEADER_Y = 88
HEADER_H = 52
LANE_H = 88
NODE_W = 148
NODE_H = 72
LEG_Y = HEADER_Y + HEADER_H + len(LANES) * LANE_H + 12  # 416
H = LEG_Y + 48  # 464

def lane_top(k):
    return HEADER_Y + HEADER_H + k * LANE_H

def lane_mid(k):
    return lane_top(k) + LANE_H // 2

def step_cx(j):
    return X_LEFT + LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2

def node_x(j):
    return step_cx(j) - NODE_W // 2

def node_y(k):
    return lane_top(k) + (LANE_H - NODE_H) // 2

d = D(W, H,
      "HELMFILE · VALUES LAYERS DATA FLOW",
      "환경 값 주입과 -f 파일 순서에 따른 replicaCount 덮어쓰기 흐름",
      "환경 파일의 .Values 가 공통·앱별 gotmpl 로 렌더되어 임시 -f 파일로 Helm 에 전달되고 최종 replicaCount 가 결정되는 데이터 흐름",
      lead="환경 파일이 .Values 를 주입하고, 각 gotmpl 이 임시 -f 파일로 렌더된 뒤 오른쪽 -f 가 앞 값을 덮어씀")

# ── 3. 배경 구획과 레인·스텝 헤더 ─────────────────────────
GRID_X0 = X_LEFT
GRID_X1 = W - RIGHT_PAD
GRID_Y0 = HEADER_Y + HEADER_H
GRID_Y1 = HEADER_Y + HEADER_H + len(LANES) * LANE_H

# 레인 배경 교차 음영 및 구분선
for k, (code, name, _) in enumerate(LANES):
    yt = lane_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="{GRID_X0}" y="{yt}" width="{GRID_X1 - GRID_X0}" height="{LANE_H}" fill="{PAPER2}" opacity="0.45"/>')
    d.line(GRID_X0, yt, GRID_X1, yt, RULE, 0.8)
    lx = X_LEFT + LABEL_COL_W // 2
    d.t(lx, lane_mid(k) - 6, code, 12, SOFT, MONO, "middle", 600)
    d.t(lx, lane_mid(k) + 14, name, 13, MUTED, KR, "middle", 600)

d.line(GRID_X0, GRID_Y1, GRID_X1, GRID_Y1, RULE, 0.8)
d.line(X_LEFT + LABEL_COL_W, GRID_Y0, X_LEFT + LABEL_COL_W, GRID_Y1, RULE, 0.8)

# 스텝 헤더 (01..04)
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    chip_c = ACC if is_focal else INFO
    d.o.append(f'<rect x="{cx - 18}" y="{HEADER_Y + 2}" width="36" height="18" rx="9" fill="{chip_c}24" stroke="{chip_c}" stroke-width="1.0"/>')
    d.t(cx, HEADER_Y + 15, num, 11, chip_c, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 36, label, 13, ACC if is_focal else INK, KR, "middle", 600)

# ── 4. 화살표 (노드보다 먼저 그려 z-order 유지, 직각 꺾임만) ──
# A1: (ENV,0) -> (TMPL,1)  .Values 주입
x_e0_r = node_x(0) + NODE_W
y_e0_m = lane_mid(0)
x_t1_c = step_cx(1)
y_t1_t = node_y(1) - 2
d.arrow([(x_e0_r, y_e0_m), (x_t1_c, y_e0_m), (x_t1_c, y_t1_t)], INFO, "info", 1.3)

# A2: (TMPL,1) -> (TMPL,2)  -f #1 다음 -f #2 생성 순서
x_t1_r = node_x(1) + NODE_W
x_t2_l = node_x(2) - 2
y_t_m = lane_mid(1)
d.arrow([(x_t1_r, y_t_m), (x_t2_l, y_t_m)], MUTED, "ar", 1.3)
d.t((x_t1_r + x_t2_l) // 2, y_t_m - 8, "다음 -f", 12, MUTED, KR, "middle", 600)

# A3: (HELM,0) -> (HELM,3)  차트 기본값 -> helm upgrade
x_h0_r = node_x(0) + NODE_W
x_h3_l = node_x(3) - 2
y_h_m = lane_mid(2)
d.arrow([(x_h0_r, y_h_m), (x_h3_l, y_h_m)], MUTED, "ar", 1.3, dash="4 3")

# A4 (FOCAL): (TMPL,2) -> (HELM,3)  -f #1 -f #2 전달
x_t2_r = node_x(2) + NODE_W
x_h3_c = step_cx(3)
y_h3_t = node_y(2) - 2
d.arrow([(x_t2_r, y_t_m), (x_h3_c, y_t_m), (x_h3_c, y_h3_t)], ACC, "acc", 1.6)

# Focal 화살표 라벨 (paper 마스크 rect 뒤)
lbl_x = (x_t2_r + x_h3_c) // 2 + 8
lbl_y = y_t_m - 12
d.o.append(f'<rect x="{lbl_x - 46}" y="{lbl_y - 12}" width="92" height="18" rx="4" fill="{PAPER}"/>')
d.t(lbl_x, lbl_y + 1, "-f #1 -f #2", 11, ACC, MONO, "middle", 600)

# ── 5. 노드 배치 (빈 셀은 그리지 않음) ────────────────────
def draw_node(k, j, title, val, sub, color, focal=False):
    nx, ny = node_x(j), node_y(k)
    cx = step_cx(j)
    if focal:
        d.tone(nx, ny, NODE_W, NODE_H, ACC, 6, "18", 1.5)
    elif color:
        d.tone(nx, ny, NODE_W, NODE_H, color, 6, "12", 1.1)
    else:
        d.box(nx, ny, NODE_W, NODE_H, PAPER2, RULE, 1.0, 6)
    title_c = ACC if focal else (color if color else INK)
    d.t(cx, ny + 21, title, 12, title_c, MONO, "middle", 600)
    d.t(cx, ny + 42, val, 12, INK if focal else (color if color else MUTED), MONO, "middle", 600 if focal else 400)
    d.t(cx, ny + 60, sub, 12, MUTED, KR, "middle")

# (ENV, 0): 환경 파일
draw_node(0, 0, "prod.yaml", "defaultReplicas: 2", ".Values 주입", INFO)

# (TMPL, 1): 공통 values
draw_node(1, 1, "common.yaml.gotmpl", "replicaCount: 2", "임시 -f #1", INFO)

# (TMPL, 2): 앱별 values
draw_node(1, 2, "api.yaml.gotmpl", "replicaCount: 3", "임시 -f #2", WARN)

# (HELM, 0): 차트 기본값
draw_node(2, 0, "chart/values.yaml", "replicaCount: 1", "차트 기본값", None)

# (HELM, 3): 최종 Helm 적용 (FOCAL)
draw_node(2, 3, "helm upgrade", "replicaCount: 3", "최종 확정값", ACC, focal=True)

# ── 6. 범례 ────────────────────────────────────────────────
d.legend(LEG_Y, [
    ("환경·공통 값", INFO),
    ("앱별 덮어쓰기", WARN),
    ("최종 -f 적용", ACC),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "03-04.Helmfile.values-layers.svg")
d.save(out_path)
print("ok gen-Helmfile.values-layers")
