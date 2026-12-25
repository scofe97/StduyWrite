#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""이미지 업로드·격리 검증·비동기 변환·CDN 서빙 파이프라인 데이터 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 688
LABEL_W = 100
STEP_W = 176
RIGHT_PAD = 20
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 44
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 120
NODE_W = 132
NODE_H = 76
NODE_PAD = (LANE_H - NODE_H) // 2  # 22
Y_END = Y_LANES + N_LANES * LANE_H  # 620
LEG_Y = 640
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · IMAGE UPLOAD PIPELINE",
    "이미지 업로드·격리 검증·변환·CDN 서빙 흐름",
    "클라이언트가 Upload API에서 Presigned POST URL을 발급받아 15 MB 원본을 비공개 Quarantine 버킷에 직접 올리면, "
    "S3 이벤트가 검증·스캔 워커를 깨워 매직 바이트 검사·EXIF 제거·안티바이러스·모더레이션을 통과한 건만 큐에 발행하고, "
    "변환 워커가 40 KB WebP와 3종 썸네일을 만들어 Public 버킷에 승격한 뒤 CDN 엣지가 95% 읽기 트래픽을 캐시 서빙한다.",
    lead="원본은 격리 버킷에서 검증·EXIF 제거를 통과한 뒤에만 변환해 공개 버킷과 CDN 엣지로 내보냅니다",
)

# 1. 단계 헤더 (01..05, 03 VERIFY 가 유일한 Focal)
steps = [
    ("01", "UPLOAD", False),
    ("02", "QUARANTINE", False),
    ("03", "VERIFY", True),
    ("04", "TRANSFORM", False),
    ("05", "SERVE", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 12, num, 11, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 32, lab, 11, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경·구분선·라벨 (x1=16 으로 범례 구분선 x1=12 와 분리)
lanes = [
    ("사용자·CDN", "EDGE", INFO),
    ("API·저장소", "STORE", WARN),
    ("보안·작업 큐", "VERIFY", ACC),
    ("변환 워커", "WORKER", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2 + 4, ly + 48, code, 11, col, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 4, ly + 72, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order: 노드 사각형보다 먼저, 직각 경로만)
x00, y00, w00, h00 = node_rect(0, 0)
x04, y04, w04, h04 = node_rect(0, 4)
x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x14, y14, w14, h14 = node_rect(1, 4)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)
x33, y33, w33, h33 = node_rect(3, 3)

# 1: Client -> Upload API (Presigned POST 발급)
d.arrow([(step_cx(0), y00 + h00), (step_cx(0), y10)], INFO, "info", 1.5)
d.t(step_cx(0) + 10, Y_LANES + LANE_H - 7, "1 URL 발급", 13, INFO, KR, "start", 600)

# 2: Client -> Quarantine 버킷 (15 MB 원본 POST 직행)
d.arrow([(x00 + w00, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y11)], WARN, "warn", 1.5)
d.t((x00 + w00 + step_cx(1)) // 2, lane_cy(0) - 14, "2 POST 15 MB", 12, WARN, MONO, "middle", 600)

# 3 (Focal arrow): Quarantine -> 검증·스캔 워커 (S3 Event Notification)
d.arrow([(x11 + w11, lane_cy(1)), (step_cx(2), lane_cy(1)), (step_cx(2), y22)], ACC, "acc", 1.8)
d.t((x11 + w11 + step_cx(2)) // 2, lane_cy(1) - 14, "3 Event·검증", 13, ACC, KR, "middle", 600)

# 4: 검증·스캔 워커 -> 변환 작업 큐
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], INFO, "info", 1.5)
d.t((x22 + w22 + x23) // 2, lane_cy(2) - 14, "4 통과", 13, INFO, KR, "middle", 600)

# 5: 변환 작업 큐 -> 변환 워커
d.arrow([(step_cx(3), y23 + h23), (step_cx(3), y33)], INFO, "info", 1.5)
d.t(step_cx(3) + 10, Y_LANES + 3 * LANE_H - 7, "5 소비", 13, INFO, KR, "start", 600)

# 6: 변환 워커 -> Public 버킷 (40 KB WebP 승격)
d.arrow([(x33 + w33, lane_cy(3)), (step_cx(4), lane_cy(3)), (step_cx(4), y14 + h14)], OK, "ok", 1.5)
d.t((x33 + w33 + step_cx(4)) // 2, lane_cy(3) - 14, "6 승격 40 KB", 13, OK, KR, "middle", 600)

# 7: Public 버킷 -> CDN 엣지
d.arrow([(step_cx(4), y14), (step_cx(4), y04 + h04)], OK, "ok", 1.5)
d.t(step_cx(4) - 10, Y_LANES + LANE_H - 7, "7 엣지 캐시", 13, OK, KR, "end", 600)

# 4. 노드 정의 (빈 셀은 그리지 않음)
nodes = [
    (0, 0, "시작: 업로드", "photo.jpg", "15 MB 원본", False, INFO),
    (1, 0, "Upload API", "Presigned POST", "≤20 MB · image/*", False, INFO),
    (1, 1, "Quarantine 버킷", "비공개 격리", "15 MB 원본", False, WARN),
    (2, 2, "검증·스캔 워커", "매직·EXIF 제거", "AV · 모더레이션", True, ACC),
    (2, 3, "변환 작업 큐", "SQS · 멱등 키", "검증 통과 건만", False, INFO),
    (3, 3, "변환 워커", "S·M·L 3종", "40 KB WebP", False, OK),
    (1, 4, "Public 버킷", "공개 승격", "WebP·AVIF·JPEG", False, OK),
    (0, 4, "CDN 엣지", "원본 부하 95%↓", "40 KB 캐시 서빙", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == WARN:
        d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.1)
        t_col = WARN
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = OK if col == OK else INK

    d.t(cx, y + 22, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 44, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 64, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("발급·작업 큐", INFO),
        ("격리 원본 저장", WARN),
        ("검증·스캔 관문", ACC),
        ("변환·공개·CDN", OK),
    ],
)

out = ASSETS / "01-01.image-upload-pipeline.svg"
d.save(str(out))
print("wrote", out.name)
