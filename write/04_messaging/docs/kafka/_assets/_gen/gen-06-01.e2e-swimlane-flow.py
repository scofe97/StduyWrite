# -*- coding: utf-8 -*-
# 타입 스펙: type-swimlane
"""06-01 §5 HTTP·Kafka 전 구간 Swimlane과 Baseline Fallback 흐름 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 560

d = D(
    W, H,
    "END-TO-END SWIMLANE · 06-01",
    "HTTP·Kafka 전 구간 Swimlane과 Baseline Fallback",
    "Canary 레인의 요청이 Order v2와 Kafka를 거쳐 v2가 미배포된 Inventory v1에서 Baseline fallback으로 처리되되 "
    "x-swimlane 헤더를 보존해 Payment v2로 복귀하는 경로와 일반 Baseline 경로를 대조한다.",
    lead="중간 서비스에 v2가 없어도 Baseline v1이 헤더를 보존해 다음 홉에서 Canary 레인으로 복귀한다"
)

# ── 3개 수평 레인 구분선 (z-order 1)
# Lane 1 (Canary): 96..228, Lane 2 (공유 경계): 228..360, Lane 3 (Baseline): 360..492
d.box(16, 96, 968, 396, PAPER, RULE, 0.9, 8)
d.line(16, 228, 984, 228, RULE, 1.0)
d.line(16, 360, 984, 360, RULE, 1.0)
d.line(116, 96, 116, 492, RULE, 1.0)

# 레인 머리 라벨 (좌측 여백)
d.t(28, 156, "Canary", 14, OK, MONO, "start", 600)
d.t(28, 178, "v2 레인", 13, MUTED, KR, "start")

d.t(28, 288, "공유 경계", 14, INK, KR, "start", 600)
d.t(28, 310, "VS · Kafka", 12, MUTED, MONO, "start")

d.t(28, 420, "Baseline", 14, INFO, MONO, "start", 600)
d.t(28, 442, "v1 기본", 13, MUTED, KR, "start")

# ── 화살표 (z-order 2: 모든 교차 0건, 직각 단일·이중 꺾임)
# 1. Ingress -> Order v2 (Canary) / Order v1 (Baseline)
d.path("M 194 256 V 168 Q 194 160 202 160 H 292", OK, 1.6, m="ok")
d.path("M 194 328 V 420 Q 194 428 202 428 H 292", INFO, 1.3, m="info", dash="4 3")

# 2. Order v2 / v1 -> Kafka orders.created
d.path("M 424 160 H 524 Q 532 160 532 168 V 256", OK, 1.6, m="ok")
d.path("M 424 428 H 524 Q 532 428 532 420 V 328", INFO, 1.3, m="info", dash="4 3")

# 3. Kafka -> Inventory v1 (Canary Fallback = ACC focal / Baseline = INFO dashed)
d.path("M 604 276 H 712 Q 720 276 720 284 V 392", ACC, 1.8, m="acc")
d.path("M 604 308 H 684 Q 692 308 692 316 V 392", INFO, 1.3, m="info", dash="4 3")

# 4. Inventory v1 -> Payment v2 (Canary 복귀 = ACC focal) / Payment v1 (Baseline = INFO dashed)
d.path("M 780 412 H 804 Q 812 412 812 404 V 168 Q 812 160 820 160 H 860", ACC, 1.8, m="acc")
d.path("M 780 444 H 860", INFO, 1.3, m="info", dash="4 3")

# ── 단계 노드 (z-order 3)
# Col 1: Ingress (Lane 2)
d.box(132, 256, 124, 72, PAPER2, INFO, 1.1, 6)
d.t(194, 286, "Ingress (VS)", 13, INK, MONO, "middle", 600)
d.t(194, 308, "헤더 분기", 13, MUTED, KR)

# Col 2: Order v2 (Lane 1) & Order v1 (Lane 3)
d.tone(292, 124, 132, 72, OK, 6, "14", 1.3)
d.t(358, 154, "Order v2", 14, OK, MONO, "middle", 600)
d.t(358, 176, "subset: v2", 12, MUTED, MONO)

d.box(292, 392, 132, 72, PAPER2, INFO, 1.0, 6)
d.t(358, 422, "Order v1", 14, INFO, MONO, "middle", 600)
d.t(358, 444, "subset: v1", 12, MUTED, MONO)

# Col 3: Kafka Topic (Lane 2)
d.tone(460, 256, 144, 72, INFO, 6, "14", 1.2)
d.t(532, 286, "Kafka Topic", 14, INFO, MONO, "middle", 600)
d.t(532, 308, "orders.created", 12, MUTED, MONO)

# Col 4: Inventory v2 미배포 (Lane 1 점선 빈 슬롯) & Inventory v1 Fallback (Lane 3 focal)
d.o.append(
    f'<rect x="644" y="124" width="136" height="72" rx="6" '
    f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="4 3"/>'
)
d.t(712, 154, "Inventory v2", 13, MUTED, MONO, "middle", 600)
d.t(712, 176, "미배포", 13, MUTED, KR)

d.tone(644, 392, 136, 72, ACC, 6, "14", 1.5)
d.t(712, 416, "Inventory v1", 14, ACC, MONO, "middle", 600)
d.t(712, 436, "Fallback 처리", 13, INK, KR)
d.t(712, 456, "헤더 보존", 13, MUTED, KR)

# Col 5: Payment v2 (Lane 1) & Payment v1 (Lane 3)
d.tone(860, 124, 112, 72, OK, 6, "14", 1.3)
d.t(916, 154, "Payment v2", 13, OK, MONO, "middle", 600)
d.t(916, 176, "Canary 복귀", 13, MUTED, KR)

d.box(860, 392, 112, 72, PAPER2, INFO, 1.0, 6)
d.t(916, 422, "Payment v1", 13, INFO, MONO, "middle", 600)
d.t(916, 444, "기본 처리", 13, MUTED, KR)

# ── 화살표 라벨 (z-order 4: 선·박스에서 16px 이상 이격)
d.t(210, 214, "x-swimlane=canary", 12, OK, MONO, "start")
d.t(210, 382, "일반 요청", 13, INFO, KR, "start")

d.t(480, 144, "헤더 부착", 13, OK, KR)
d.t(480, 450, "기본 발행", 13, INFO, KR)

d.t(676, 260, "Fallback 소비", 13, ACC, KR, "middle", 600)
d.t(676, 344, "기본 소비", 13, INFO, KR, "end")

d.t(828, 282, "x-swimlane=canary", 12, ACC, MONO, "start", 600)
d.t(828, 304, "헤더 보존 → v2 복귀", 13, ACC, KR, "start", 600)

# ── 범례
d.legend(512, [
    ("Canary 경로", OK),
    ("Fallback · 복귀", ACC),
    ("Baseline 경로", INFO),
])

out = pathlib.Path(__file__).parent.parent / "06-01.e2e-swimlane-flow.svg"
d.save(out)
print(f"생성 완료: {out.name}")
