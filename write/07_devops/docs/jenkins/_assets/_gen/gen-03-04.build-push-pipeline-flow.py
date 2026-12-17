# 타입 스펙: type-data-flow
# 03-04 §3 GitLab 체크아웃 → 격리 빌드·원격 캐시 → 불변 SHA 태그 등록 → post cleanup 데이터 흐름
"""03-04 컨테이너 빌드·이미지 등록 데이터 흐름(type-data-flow) — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-03-04.build-push-pipeline-flow.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    PAPER2,
    INK,
    MUTED,
    SOFT,
    RULE,
    ACC,
    OK,
    WARN,
    INFO,
    KR,
    MONO,
)

LABEL_COL_W = 132
STEP_SLOT_W = 160
RIGHT_PAD = 28
N_STEPS = 5
N_LANES = 4
W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 960

HEADER_TOP = 92
HEADER_H = 48
LANE_H = 100
NODE_W = 144
NODE_H = 80
GRID_TOP = HEADER_TOP + HEADER_H  # 140
GRID_BOT = GRID_TOP + N_LANES * LANE_H  # 540
LEG_Y = GRID_BOT + 24  # 564
H = LEG_Y + 48  # 612

LANES = [
    ("GITLAB", "SCM", "SCM"),
    ("BUILD", "AGENT", "AGT"),
    ("OCI", "REGISTRY", "REG"),
    ("POST", "CLEANUP", "CLN"),
]
LANE_IDX = {k: i for i, (_, _, k) in enumerate(LANES)}

STEPS = [
    ("01", "CHECKOUT", False),
    ("02", "ISOLATE", False),
    ("03", "BUILD", False),
    ("04", "PUSH SHA", True),
    ("05", "CLEANUP", False),
]


def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2


def lane_top(k):
    return GRID_TOP + LANE_IDX[k] * LANE_H


def node_xy(k, j):
    return step_cx(j) - NODE_W // 2, lane_top(k) + (LANE_H - NODE_H) // 2


d = D(
    W,
    H,
    "JENKINS · CONTAINER BUILD & REGISTRY PUSH FLOW",
    "컨테이너 격리 빌드와 불변 이미지 등록 흐름",
    "GitLab SCM 체크아웃, 격리 빌드 에이전트, withCredentials 와 buildx 원격 캐시, 불변 SHA 태그 레지스트리 등록, post cleanup 정리까지의 데이터 흐름",
    lead="격리된 DOCKER_CONFIG 와 원격 캐시로 빌드하고 불변 SHA 태그를 등록한 뒤 마지막에 정리합니다",
)

# 1. 배경 격자: 레인 띠, 구분선, 라벨 열 경계선 (선 폭 1.0 으로 범례 구분선 0.8 과 구분)
for i, (l1, l2, key) in enumerate(LANES):
    yt = GRID_TOP + i * LANE_H
    if i % 2 == 0:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{LANE_H}" fill="#F5F5F305"/>')
    d.line(16, yt, W - 16, yt, RULE, 1.0)
    ym = yt + LANE_H // 2
    d.t(16 + (LABEL_COL_W - 16) // 2, ym - 4, l1, 11, MUTED, MONO, "middle", 600)
    d.t(16 + (LABEL_COL_W - 16) // 2, ym + 12, l2, 11, SOFT, MONO, "middle", 600)

d.line(16, GRID_BOT, W - 16, GRID_BOT, RULE, 1.0)
d.line(LABEL_COL_W, GRID_TOP, LABEL_COL_W, GRID_BOT, RULE, 1.0)

# 2. 상단 스텝 칩
for j, (num, lab, focal) in enumerate(STEPS):
    cx = step_cx(j)
    bg = f"{ACC}28" if focal else PAPER2
    st = ACC if focal else RULE
    tc = ACC if focal else INK
    d.o.append(f'<rect x="{cx - 20}" y="{HEADER_TOP}" width="40" height="18" rx="8" fill="{bg}" stroke="{st}" stroke-width="0.9"/>')
    d.t(cx, HEADER_TOP + 13, num, 11, tc, MONO, "middle", 600)
    d.t(cx, HEADER_TOP + 34, lab, 11, ACC if focal else MUTED, MONO, "middle", 600)

# 3. 노드 정의 (빈 셀은 그리지 않음 — type-data-flow 규칙)
# (lane, step, title, sub, color, focal, chip_in, chip_out)
NODES = [
    ("SCM", 0, "Git 체크아웃", "SHA a1b2c3d", INFO, False, None, "SRC"),
    ("AGT", 1, "격리 에이전트", "docker · k8s Pod", INFO, False, "SRC", "ENV"),
    ("AGT", 2, "Buildx·로그인", "DOCKER_CONFIG", WARN, False, "ENV", "IMG"),
    ("REG", 2, "원격 캐시", "type=registry", INFO, False, "CAC", "CAC"),
    ("REG", 3, "불변 태그 등록", "Harbor · Nexus", ACC, True, "IMG", "DIG"),
    ("CLN", 4, "자격·공간 정리", "rm cfg · cleanWs", OK, False, "ENV", None),
]

# 4. 화살표 먼저 배치 (z-order: 모든 화살표는 노드 직사각형보다 먼저 그림, 직각 꺾임만 사용)
# (SCM,0) -> (AGT,1)
x0, y0 = node_xy("SCM", 0)
x1, y1 = node_xy("AGT", 1)
d.arrow([(x0 + NODE_W, y0 + NODE_H // 2), (x1 + NODE_W // 2, y0 + NODE_H // 2), (x1 + NODE_W // 2, y1)], MUTED, "ar", 1.4)

# (AGT,1) -> (AGT,2)
x2, y2 = node_xy("AGT", 2)
d.arrow([(x1 + NODE_W, y1 + NODE_H // 2), (x2, y2 + NODE_H // 2)], MUTED, "ar", 1.4)

# (REG,2) -> (AGT,2) 원격 캐시 조회 (점선 수직)
xr2, yr2 = node_xy("REG", 2)
d.arrow([(xr2 + NODE_W // 2, yr2), (x2 + NODE_W // 2, y2 + NODE_H)], INFO, "info", 1.4, dash="4 3")

# (AGT,2) -> (REG,3) 핵심 교차 레인 핸드오프 (focal accent, 유일한 라벨 화살표)
xr3, yr3 = node_xy("REG", 3)
d.arrow([(x2 + NODE_W, y2 + NODE_H // 2), (xr3 + NODE_W // 2, y2 + NODE_H // 2), (xr3 + NODE_W // 2, yr3)], ACC, "acc", 1.8)
# 라벨 배경 마스크 + 라벨 (노드 상자·선과 겹치지 않게 오른쪽 수평선 위)
lbl_x = xr3 + NODE_W // 2
lbl_y = y2 + NODE_H // 2 - 14
d.o.append(f'<rect x="{lbl_x - 52}" y="{lbl_y - 13}" width="104" height="18" rx="3" fill="{PAPER}"/>')
d.t(lbl_x, lbl_y, "sha-a1b2c3d", 12, ACC, MONO, "middle", 600)

# (REG,3) -> (CLN,4) post cleanup 흐름
xc4, yc4 = node_xy("CLN", 4)
d.arrow([(xr3 + NODE_W, yr3 + NODE_H // 2), (xc4 + NODE_W // 2, yr3 + NODE_H // 2), (xc4 + NODE_W // 2, yc4)], OK, "ok", 1.4, dash="4 3")

# 5. 노드 카드 배치
for lane, stp, title, sub, col, focal, c_in, c_out in NODES:
    nx, ny = node_xy(lane, stp)
    cx = nx + NODE_W // 2
    if focal:
        d.o.append(f'<rect x="{nx}" y="{ny}" width="{NODE_W}" height="{NODE_H}" rx="6" fill="{PAPER}"/>')
        d.tone(nx, ny, NODE_W, NODE_H, ACC, 6, "1E", 1.6)
    else:
        d.o.append(f'<rect x="{nx}" y="{ny}" width="{NODE_W}" height="{NODE_H}" rx="6" fill="{PAPER}"/>')
        d.tone(nx, ny, NODE_W, NODE_H, col, 6, "12", 1.1)

    # 역할 칩 (좌상단, ASCII mono)
    d.o.append(f'<rect x="{nx + 6}" y="{ny + 6}" width="32" height="14" rx="3" fill="{col}26"/>')
    d.t(nx + 22, ny + 16, lane, 9, col, MONO, "middle", 600)

    # 노드 제목·부제 (한글 13px / 12px)
    d.t(cx, ny + 38, title, 13, ACC if focal else INK, KR, "middle", 600)
    sub_fam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
    d.t(cx, ny + 56, sub, 12, MUTED, sub_fam, "middle")

    # 입출력 데이터 타입 칩 (좌하단 input, 우하단 output — ASCII mono)
    if c_in:
        d.o.append(f'<rect x="{nx + 6}" y="{ny + 63}" width="30" height="12" rx="3" fill="{PAPER2}" stroke="{RULE}" stroke-width="0.7"/>')
        d.t(nx + 21, ny + 72, c_in, 8, MUTED, MONO, "middle", 600)
    if c_out:
        d.o.append(f'<rect x="{nx + NODE_W - 36}" y="{ny + 63}" width="30" height="12" rx="3" fill="{PAPER2}" stroke="{RULE}" stroke-width="0.7"/>')
        d.t(nx + NODE_W - 21, ny + 72, c_out, 8, MUTED, MONO, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("SCM·캐시·격리", INFO),
        ("자격증명 격리", WARN),
        ("불변 이미지 등록", ACC),
        ("종료 후 정리", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "03-04.build-push-pipeline-flow.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
