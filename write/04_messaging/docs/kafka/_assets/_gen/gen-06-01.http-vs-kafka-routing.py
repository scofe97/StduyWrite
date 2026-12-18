# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""06-01 §1 HTTP L7 Push 라우팅과 Kafka Pull 격리 경계 대비 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 536

d = D(
    W, H,
    "KAFKA ROUTING GAP · 06-01",
    "HTTP L7 Push 라우팅과 Kafka Pull 격리 경계",
    "상단 HTTP/Istio 경계는 Envoy가 x-swimlane 헤더로 v2 subset에 Push 라우팅하고, "
    "하단 Kafka 경계는 Envoy kafka_broker가 레코드 헤더 분기를 못해 그룹 분리 후 앱 RecordFilterStrategy로 처리한다.",
    lead="프록시는 Kafka 레코드 헤더로 분기할 수 없어 그룹 분리와 앱 필터로 처리한다"
)


def interior_zone(x, y, w, h, label):
    """점선 경계 구역 — 테두리 마스크 rect 없이 안쪽 상단 텍스트로 라벨 배치."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(x + 16, y + 22, label, 13, MUTED, KR, "start", 600)


# ── 구역 배경 (z-order 1)
interior_zone(24, 96, 912, 156, "HTTP / Istio L7 — 무상태 Push 분기")
interior_zone(24, 268, 912, 208, "Kafka — Pull · 오프셋 연속성 · 앱 필터링")

# ── 화살표 (z-order 2: 박스보다 먼저 그려 경계 뒤로 배치)
# 상단: Client -> Envoy L7 -> v2 / v1
d.path("M 196 184 H 340", INFO, 1.5, m="info")
d.path("M 548 172 H 612 Q 620 172 620 164 V 158 Q 620 150 628 150 H 700", OK, 1.6, m="ok")
d.path("M 548 196 H 612 Q 620 196 620 204 V 210 Q 620 218 628 218 H 700", MUTED, 1.2, m="ar", dash="4 3")

# 하단: Producer -> Broker -> Envoy kafka_broker -> group-v2 / group-v1
d.path("M 188 384 H 260", INFO, 1.5, m="info")
d.path("M 396 384 H 460", MUTED, 1.4, m="ar")
d.path("M 632 368 H 656 Q 664 368 664 360 V 350 Q 664 342 672 342 H 700", OK, 1.6, m="ok")
d.path("M 632 400 H 656 Q 664 400 664 408 V 418 Q 664 426 672 426 H 700", WARN, 1.5, m="warn")

# ── 노드 (z-order 3)
# 상단 노드
d.box(40, 148, 156, 72, PAPER2, INFO, 1.1, 6)
d.t(118, 176, "클라이언트", 14, INK, KR, "middle", 600)
d.t(118, 198, "x-swimlane: canary", 12, INFO, MONO)

d.tone(340, 148, 208, 72, OK, 6, "14", 1.3)
d.t(444, 176, "Envoy L7 (Istio)", 14, OK, KR, "middle", 600)
d.t(444, 198, "VirtualService exact", 12, MUTED, MONO)

d.tone(700, 124, 220, 52, OK, 6, "14", 1.3)
d.t(810, 146, "Service v2 (Canary)", 13, OK, MONO, "middle", 600)
d.t(810, 166, "subset: v2 · Push", 12, MUTED, MONO)

d.box(700, 192, 220, 52, PAPER2, RULE, 1.0, 6)
d.t(810, 214, "Service v1 (Baseline)", 13, MUTED, MONO, "middle", 600)
d.t(810, 234, "subset: v1 · 미전달", 13, MUTED, KR)

# 하단 노드
d.box(40, 344, 148, 80, PAPER2, INFO, 1.1, 6)
d.t(114, 370, "Producer", 14, INK, MONO, "middle", 600)
d.t(114, 390, "RecordBatch 압축", 13, INFO, KR)
d.t(114, 410, "x-swimlane=canary", 11, MUTED, MONO)

d.tone(260, 344, 136, 80, INFO, 6, "14", 1.2)
d.t(328, 376, "Broker [P0]", 14, INFO, MONO, "middle", 600)
d.t(328, 400, "offset 41, 42", 12, MUTED, MONO)

# 단일 focal 강조 — Envoy kafka_broker 의 레코드 헤더 분기 불가
d.tone(460, 344, 172, 80, BAD, 6, "14", 1.5)
d.t(546, 368, "Envoy kafka_broker", 12, BAD, MONO, "middle", 600)
d.t(546, 390, "헤더 분기 불가 (X)", 13, BAD, KR, "middle", 600)
d.t(546, 412, "L4 통과 · 배치 무변조", 13, MUTED, KR)

d.tone(700, 308, 220, 68, OK, 6, "14", 1.3)
d.t(810, 330, "group-v2 (Canary)", 13, OK, MONO, "middle", 600)
d.t(810, 350, "RecordFilter 통과", 13, INK, KR)
d.t(810, 368, "offset 42 처리", 13, MUTED, KR)

d.tone(700, 392, 220, 68, WARN, 6, "14", 1.3)
d.t(810, 414, "group-v1 (Baseline)", 13, WARN, MONO, "middle", 600)
d.t(810, 434, "RecordFilter 폐기", 13, INK, KR)
d.t(810, 452, "ackDiscarded=true", 12, MUTED, MONO)

# ── 화살표 라벨 (z-order 4)
d.t(268, 170, "HTTP 요청", 13, INFO, KR)
d.t(656, 138, "매칭 Push", 13, OK, KR)
d.t(656, 236, "미매칭", 13, MUTED, KR)

d.t(224, 370, "Produce", 12, INFO, MONO)
d.t(428, 370, "Pull 전량", 13, MUTED, KR)

# ── 범례
d.legend(492, [
    ("요청 · 로그", INFO),
    ("Canary 처리", OK),
    ("폐기 후 커밋", WARN),
    ("프록시 분기 불가", BAD),
])

out = pathlib.Path(__file__).parent.parent / "06-01.http-vs-kafka-routing.svg"
d.save(out)
print(f"생성 완료: {out.name}")
