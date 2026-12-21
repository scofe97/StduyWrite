"""Kubernetes CronJob 기반 Playwright 브라우저 E2E 합성 모니터링 파이프라인.

# 타입 스펙: type-data-flow
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D = _dd.D
    PAPER, PAPER2, INK, MUTED = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED
    RULE, ACC, OK, WARN, BAD, INFO = _dd.RULE, _dd.ACC, _dd.OK, _dd.WARN, _dd.BAD, _dd.INFO
    KR, MONO = _dd.KR, _dd.MONO

W, H = 1000, 524
LABEL_W = 112
RIGHT_PAD = 8
N_STEPS = 4
N_LANES = 3
STEP_W = (W - LABEL_W - RIGHT_PAD) // N_STEPS  # 220
Y_START = 104
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 144
LANE_H = 100
NODE_W, NODE_H = 160, 76


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def badge(d, cx, cy, label, col):
    d.o.append(
        f'<circle cx="{cx}" cy="{cy}" r="11" fill="{PAPER}" stroke="{col}" stroke-width="1.2"/>'
    )
    d.t(cx, cy + 4, label, 11, col, MONO, "middle", 600)


d = D(
    W,
    H,
    "SYNTHETIC MONITORING · BROWSER E2E PIPELINE",
    "Playwright 브라우저 E2E 합성 모니터링 파이프라인",
    "Kubernetes CronJob이 주기적으로 /dev/shm 메모리 볼륨과 함께 Playwright Runner를 실행하고 성공·지연 메트릭은 Prometheus·Grafana 경보로, 실패 trace.zip과 스크린샷은 객체 스토리지와 알림 링크로 분기하는 데이터 흐름",
    lead="주기 실행 결과에서 성공·지연 메트릭과 실패 Trace 증거를 분리해 경보와 진단을 연결합니다",
)

# 1. 단계 헤더
steps = [
    ("01", "CRONJOB", False),
    ("02", "PLAYWRIGHT", True),
    ("03", "OUTPUT", False),
    ("04", "DELIVERY", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    col = ACC if focal else MUTED
    d.o.append(
        f'<rect x="{cx - 20}" y="{Y_START + 4}" width="40" height="16" rx="8" '
        f'fill="{col}22" stroke="{col}" stroke-width="1.0"/>'
    )
    d.t(cx, Y_START + 16, num, 11, col, MONO, "middle", 600)
    d.t(cx, Y_START + 34, lab, 11, col, MONO, "middle", 600)

# 2. 레인 배경·구분선·라벨
lanes = [
    ("METRIC", "메트릭 · 경보", OK),
    ("RUNNER", "실행 · 여정", INFO),
    ("TRACE", "증거 · 알림", WARN),
]
for k, (code, name, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" '
            f'height="{LANE_H}" fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 40, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 62, name, 13, INK, KR, "middle", 600)

d.line(16, Y_LANES + N_LANES * LANE_H, W - RIGHT_PAD, Y_LANES + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_LANES + N_LANES * LANE_H, RULE, 0.8)

# 3. 시작 요청 표기 (빈 셀 0,0 하단)
d.t(step_cx(0), lane_cy(0) + 28, "시작: 5분 주기 실행", 13, INFO, KR, "middle", 600)
d.arrow([(step_cx(0), lane_cy(0) + 36), (step_cx(0), lane_cy(1) - NODE_H // 2)], INFO, "info", 1.2, "3 3")

# 4. 화살표 (z-order: 노드 사각형보다 먼저 그림, 직각 경로만 사용)
x0, y0 = step_cx(0), lane_cy(0)
x1, y1 = step_cx(1), lane_cy(1)
x2, y2 = step_cx(2), lane_cy(2)
x3 = step_cx(3)
hw, hh = NODE_W // 2, NODE_H // 2

# 1 (Focal): CronJob -> Playwright Runner
d.arrow([(x0 + hw, y1), (x1 - hw, y1)], ACC, "acc", 1.6)
badge(d, (x0 + x1) // 2, y1 - 22, "1", ACC)

# 2a: Playwright Runner -> 단계별 지연 메트릭
d.arrow([(x1, y1 - hh), (x1, y0), (x2 - hw, y0)], OK, "ok", 1.4)
badge(d, (x1 + x2 - hw) // 2, y0 - 20, "2a", OK)

# 2b: Playwright Runner -> 실패 진단 아티팩트
d.arrow([(x1, y1 + hh), (x1, y2), (x2 - hw, y2)], BAD, "bad", 1.4)
badge(d, (x1 + x2 - hw) // 2, y2 - 20, "2b", BAD)

# 3a: 메트릭 -> Prometheus · Grafana 경보
d.arrow([(x2 + hw, y0), (x3 - hw, y0)], OK, "ok", 1.4)
badge(d, (x2 + x3) // 2, y0 - 20, "3a", OK)

# 3b: 실패 아티팩트 -> 객체 스토리지 · 알림 링크
d.arrow([(x2 + hw, y2), (x3 - hw, y2)], WARN, "warn", 1.4)
badge(d, (x2 + x3) // 2, y2 - 20, "3b", WARN)

# 5. 노드 사각형 (빈 셀은 그리지 않음)
nodes = [
    (1, 0, "K8s CronJob", MONO, "5분 주기 · Forbid", KR, "/dev/shm Memory", MONO, False, INFO),
    (1, 1, "Playwright Runner", MONO, "storageState 로드", KR, "핵심 여정 · shard", KR, True, ACC),
    (0, 2, "단계별 지연 메트릭", KR, "성공 여부 · 소요 시간", KR, "Pushgateway · OTel", MONO, False, OK),
    (0, 3, "Prometheus · Grafana", MONO, "시계열 수집 · 시각화", KR, "Alertmanager 경보", KR, False, OK),
    (2, 2, "실패 진단 아티팩트", KR, "retain-on-failure", MONO, "trace.zip · PNG", MONO, False, BAD),
    (2, 3, "객체 스토리지 · 알림", KR, "S3 · MinIO 업로드", KR, "알림에 Trace 링크", KR, False, WARN),
]

for k, j, l1, f1, l2, f2, l3, f3, focal, col in nodes:
    cx, cy = step_cx(j), lane_cy(k)
    x, y = cx - hw, cy - hh
    s1 = 11.5 if (f1 == MONO and len(l1) > 17) else 13
    s2 = 11 if f2 == MONO else 13
    s3 = 11 if f3 == MONO else 13
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.4)
        d.t(cx, y + 24, l1, s1, ACC, f1, "middle", 600)
        d.t(cx, y + 46, l2, s2, INK, f2, "middle", 400)
        d.t(cx, y + 66, l3, s3, MUTED, f3, "middle", 400)
    else:
        d.box(x, y, NODE_W, NODE_H, fill=PAPER2, stroke=col, sw=1.0, r=6)
        d.t(cx, y + 24, l1, s1, col, f1, "middle", 600)
        d.t(cx, y + 46, l2, s2, INK, f2, "middle", 400)
        d.t(cx, y + 66, l3, s3, MUTED, f3, "middle", 400)

# 6. 범례
d.legend(
    460,
    [
        ("실행 (Focal)", ACC),
        ("주기 기동", INFO),
        ("성공 메트릭", OK),
        ("실패 증거", BAD),
        ("알림 링크", WARN),
    ],
)

d.save("02-01.browser-synthetic-pipeline.svg")
