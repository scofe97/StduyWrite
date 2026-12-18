"""Prometheus 멀티 타깃 스크레이프 relabel_configs 3단계 라벨 변환 흐름.

# 타입 스펙: type-data-flow
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D = _dd.D
    PAPER, PAPER2, INK, MUTED = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED
    RULE, ACC, OK, INFO, KR, MONO = _dd.RULE, _dd.ACC, _dd.OK, _dd.INFO, _dd.KR, _dd.MONO

W, H = 960, 488
LABEL_W = 128
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 3
STEP_W = (W - LABEL_W - RIGHT_PAD) // N_STEPS  # 204
Y_START = 100
HEADER_H = 36
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 92
NODE_W, NODE_H = 176, 68


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


d = D(
    W,
    H,
    "PROMETHEUS · MULTI-TARGET RELABELING",
    "멀티 타깃 relabel_configs 라벨 변환 흐름",
    "초기 타깃 주소 __address__가 relabel_configs 3규칙을 거쳐 __param_target, instance, 최종 접속 주소 blackbox:9115로 변환되는 데이터 흐름",
    lead="타깃 주소를 쿼리 파라미터와 instance 라벨로 보존한 뒤 접속 주소 __address__만 Blackbox로 교체합니다",
)

# 1. 단계 헤더
steps = [
    ("01", "TARGET", False),
    ("02", "RULE 1", False),
    ("03", "RULE 2", False),
    ("04", "RULE 3 · SCRAPE", True),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    col = ACC if focal else MUTED
    d.o.append(
        f'<rect x="{cx - 20}" y="{Y_START + 2}" width="40" height="16" rx="8" '
        f'fill="{col}22" stroke="{col}" stroke-width="1.0"/>'
    )
    d.t(cx, Y_START + 14, num, 11, col, MONO, "middle", 600)
    d.t(cx, Y_START + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경·구분선·라벨
lanes = [
    ("ADDR", "접속 주소", ACC),
    ("PARAM", "쿼리 인자", INFO),
    ("LABEL", "저장 라벨", OK),
]
for k, (code, name, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" '
            f'height="{LANE_H}" fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 36, code, 9, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 56, name, 13, INK, KR, "middle", 600)

d.line(16, Y_LANES + N_LANES * LANE_H, W - RIGHT_PAD, Y_LANES + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_LANES + N_LANES * LANE_H, RULE, 0.8)

# 3. 화살표 (z-order: 노드 사각형보다 먼저 그림, 직각 경로만 사용)
x0, y0 = step_cx(0), lane_cy(0)
x1, y1 = step_cx(1), lane_cy(1)
x2, y2 = step_cx(2), lane_cy(2)
x3, y3_0 = step_cx(3), lane_cy(0)
y3_1 = lane_cy(1)
y3_2 = lane_cy(2)
hw, hh = NODE_W // 2, NODE_H // 2

# Rule 3 (Focal): (0,0) -> (0,3) __address__ 치환
d.arrow([(x0 + hw, y0), (x3 - hw, y3_0)], ACC, "acc", 1.6)
mid_x = (x0 + x3) // 2
d.o.append(f'<rect x="{mid_x - 46}" y="{y0 - 24}" width="92" height="16" rx="3" fill="{PAPER}"/>')
d.t(mid_x, y0 - 12, "replacement", 10, ACC, MONO, "middle", 600)

# Rule 1: (0,0) -> (1,1) __address__ -> __param_target
d.arrow([(x0, y0 + hh), (x0, y1), (x1 - hw, y1)], INFO, "info", 1.4)

# Rule 2: (1,1) -> (2,2) __param_target -> instance
d.arrow([(x1, y1 + hh), (x1, y2), (x2 - hw, y2)], OK, "ok", 1.4)

# (1,1) -> (1,3) __param_target -> /probe?target=...
d.arrow([(x1 + hw, y1), (x3 - hw, y3_1)], INFO, "info", 1.4)

# (2,2) -> (2,3) instance -> TSDB 라벨 (직각 경유로 길이 균형 유지)
d.arrow([(x2 + hw, y2), (x3 - hw, y3_2)], OK, "ok", 1.4)

# (0,3) -> (1,3) 접속 호스트와 /probe 경로 결합
d.arrow([(x3, y3_0 + hh), (x3, y3_1 - hh)], MUTED, "ar", 1.2, "3 3")

# 4. 노드 사각형 (빈 셀은 그리지 않음)
nodes = [
    (0, 0, "__address__", '"https://api.example.com"', "static_configs", False, INFO),
    (1, 1, "__param_target", '"https://api.example.com"', "source: __address__", False, INFO),
    (2, 2, "instance", '"https://api.example.com"', "source: __param_target", False, OK),
    (0, 3, "__address__", '"blackbox:9115"', "Blackbox Exporter", True, ACC),
    (1, 3, "GET /probe?target=", "https://api.example.com", "&module=http_2xx", False, INFO),
    (2, 3, "instance=", '"https://api.example.com"', "probe_success 1", False, OK),
]

for k, j, l1, l2, l3, focal, col in nodes:
    cx, cy = step_cx(j), lane_cy(k)
    x, y = cx - hw, cy - hh
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.4)
        d.t(cx, y + 20, l1, 11, ACC, MONO, "middle", 600)
        d.t(cx, y + 38, l2, 11, INK, MONO, "middle", 600)
        d.t(cx, y + 56, l3, 10, MUTED, MONO, "middle")
    else:
        d.box(x, y, NODE_W, NODE_H, fill=PAPER2, stroke=col, sw=1.0, r=6)
        d.t(cx, y + 20, l1, 11, col, MONO, "middle", 600)
        d.t(cx, y + 38, l2, 10, INK, MONO, "middle")
        d.t(cx, y + 56, l3, 10, MUTED, MONO, "middle")

# 5. 범례
d.legend(
    436,
    [
        ("접속 주소 치환 (Focal)", ACC),
        ("주소·쿼리 전달", INFO),
        ("시계열 라벨 보존", OK),
    ],
)

d.save("02-01.relabel-multitarget.svg")
