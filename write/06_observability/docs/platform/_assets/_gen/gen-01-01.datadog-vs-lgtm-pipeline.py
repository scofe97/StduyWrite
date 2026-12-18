#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Datadog SaaS 통합 수집·상관 경로와 Grafana LGTM 자가 운영 경로 대조 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 540
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "OBSERVABILITY PIPELINE · DATADOG VS LGTM",
    "수집·상관 경로 대조 — Datadog Agent vs Alloy·LGTM",
    "Datadog은 호스트 Agent와 env·service·version 태그로 SaaS에서 세 신호를 자동 상관하고, LGTM은 Alloy·OTel Collector가 Mimir·Loki·Tempo로 분기 전송한 뒤 Grafana에서 Exemplar와 Derived Field로 교차 연결한다.",
    lead="Datadog은 공통 태그로 SaaS 안에서 자동 상관하고, LGTM은 백엔드 셋을 나눠 저장한 뒤 Grafana 교차 링크로 잇습니다",
)

# ── z-order: zones → arrows → boxes ──
# 오른쪽 여백 48px 를 legend 구분선(x=12..W-48)과 일치시킨다.
Z1_X, Z1_Y, Z1_W, Z1_H = 12, 104, 860, 120
d.zone(Z1_X, Z1_Y, Z1_W, Z1_H, "Datadog SaaS 경로 · 단일 벤더 통합", size=12, c=MUTED)

Z2_X, Z2_Y, Z2_W, Z2_H = 12, 248, 860, 224
d.zone(Z2_X, Z2_Y, Z2_W, Z2_H, "Grafana LGTM 자가 운영 경로 · 신호별 백엔드 분리", size=12, c=MUTED)

# ── 상단 존 좌표 ──
Y1, H1 = 132, 76
Y1_MID = Y1 + H1 // 2  # 170

DD_APP_X, DD_APP_W = 28, 168
DD_AGT_X, DD_AGT_W = 344, 184
DD_SAAS_X, DD_SAAS_W = 664, 192

# 상단 화살표 (수평 직선)
d.arrow([(DD_APP_X + DD_APP_W, Y1_MID), (DD_AGT_X - 4, Y1_MID)], MUTED, "ar", sw=1.5)
d.t((DD_APP_X + DD_APP_W + DD_AGT_X) // 2, Y1_MID - 12, "env·service·version", 11, INK, MONO, "middle", 600)
d.t((DD_APP_X + DD_APP_W + DD_AGT_X) // 2, Y1_MID + 20, "Unified Tagging", 11, MUTED, MONO)

d.arrow([(DD_AGT_X + DD_AGT_W, Y1_MID), (DD_SAAS_X - 4, Y1_MID)], ACC, "acc", sw=1.5)
d.t((DD_AGT_X + DD_AGT_W + DD_SAAS_X) // 2, Y1_MID - 12, "HTTPS · 태그 부착", 12, ACC, KR, "middle", 600)
d.t((DD_AGT_X + DD_AGT_W + DD_SAAS_X) // 2, Y1_MID + 20, "공통 메타 전송", 12, MUTED, KR)

# ── 하단 존 좌표 ──
LG_APP_X, LG_APP_W, LG_APP_Y, LG_APP_H = 28, 136, 328, 76
LG_COL_X, LG_COL_W, LG_COL_Y, LG_COL_H = 268, 140, 328, 76
LG_MID = LG_APP_Y + LG_APP_H // 2  # 366

BK_X, BK_W, BK_H = 516, 108, 48
BK_Y = [280, 342, 404]  # Mimir, Loki, Tempo (mids: 304, 366, 428)
BK_MIDS = [y + BK_H // 2 for y in BK_Y]

GF_X, GF_W, GF_Y, GF_H = 740, 116, 316, 100

# 하단 화살표 1: App -> Alloy/OTel
d.arrow([(LG_APP_X + LG_APP_W, LG_MID), (LG_COL_X - 4, LG_MID)], MUTED, "ar", sw=1.5)
d.t((LG_APP_X + LG_APP_W + LG_COL_X) // 2, LG_MID - 12, "service.name", 11, INK, MONO, "middle", 600)
d.t((LG_APP_X + LG_APP_W + LG_COL_X) // 2, LG_MID + 20, "trace_id 주입", 12, MUTED, KR)

# 하단 화살표 2: Alloy/OTel -> Mimir / Loki / Tempo (직각 분기)
SPLIT_X = 424
d.arrow([(LG_COL_X + LG_COL_W, 344), (SPLIT_X, 344), (SPLIT_X, BK_MIDS[0]), (BK_X - 4, BK_MIDS[0])], OK, "ok", sw=1.4)
d.t((SPLIT_X + BK_X) // 2, BK_MIDS[0] - 10, "remote_write", 11, OK, MONO, "middle", 600)

d.arrow([(LG_COL_X + LG_COL_W, LG_MID), (BK_X - 4, BK_MIDS[1])], OK, "ok", sw=1.4)
d.t((LG_COL_X + LG_COL_W + BK_X) // 2, BK_MIDS[1] - 10, "loki.write", 11, OK, MONO, "middle", 600)

d.arrow([(LG_COL_X + LG_COL_W, 388), (SPLIT_X, 388), (SPLIT_X, BK_MIDS[2]), (BK_X - 4, BK_MIDS[2])], OK, "ok", sw=1.4)
d.t((SPLIT_X + BK_X) // 2, BK_MIDS[2] - 10, "OTLP gRPC", 11, OK, MONO, "middle", 600)

# 하단 화살표 3: Mimir / Loki / Tempo -> Grafana UI (직각 합류)
JOIN_X = 720
d.arrow([(BK_X + BK_W, BK_MIDS[0]), (JOIN_X, BK_MIDS[0]), (JOIN_X, 330), (GF_X - 4, 330)], WARN, "warn", sw=1.4)
d.t((BK_X + BK_W + JOIN_X) // 2, BK_MIDS[0] - 10, "Exemplar", 11, WARN, MONO, "middle", 600)

d.arrow([(BK_X + BK_W, BK_MIDS[1]), (GF_X - 4, LG_MID)], WARN, "warn", sw=1.4)
d.t((BK_X + BK_W + JOIN_X) // 2, BK_MIDS[1] - 10, "Derived Field", 11, WARN, MONO, "middle", 600)

d.arrow([(BK_X + BK_W, BK_MIDS[2]), (JOIN_X, BK_MIDS[2]), (JOIN_X, 402), (GF_X - 4, 402)], WARN, "warn", sw=1.4)
d.t((BK_X + BK_W + JOIN_X) // 2, BK_MIDS[2] - 10, "tracesToLogs", 11, WARN, MONO, "middle", 600)

# ── 상단 박스 ──
d.box(DD_APP_X, Y1, DD_APP_W, H1, PAPER2, RULE, 1.0)
d.t(DD_APP_X + DD_APP_W // 2, Y1 + 24, "App · Host", 13, INK, MONO, "middle", 600)
d.t(DD_APP_X + DD_APP_W // 2, Y1 + 44, "dd-trace · OTLP", 11, MUTED, MONO)
d.t(DD_APP_X + DD_APP_W // 2, Y1 + 62, ":8125 · :8126 · :4317", 11, MUTED, MONO)

d.tone(DD_AGT_X, Y1, DD_AGT_W, H1, INFO, r=6, op="14", sw=1.2)
d.t(DD_AGT_X + DD_AGT_W // 2, Y1 + 24, "Datadog Agent", 13, INK, MONO, "middle", 600)
d.t(DD_AGT_X + DD_AGT_W // 2, Y1 + 44, "Core · Trace · Logs", 11, INFO, MONO)
d.t(DD_AGT_X + DD_AGT_W // 2, Y1 + 62, "단일 Forwarder 전송", 12, MUTED, KR)

# Focal 1곳 (ACC): Datadog SaaS 통합 상관
d.tone(DD_SAAS_X, Y1, DD_SAAS_W, H1, ACC, r=6, op="14", sw=1.4)
d.t(DD_SAAS_X + DD_SAAS_W // 2, Y1 + 24, "Datadog SaaS", 13, ACC, MONO, "middle", 600)
d.t(DD_SAAS_X + DD_SAAS_W // 2, Y1 + 44, "Metrics · Logs · APM", 11, INK, MONO)
d.t(DD_SAAS_X + DD_SAAS_W // 2, Y1 + 62, "태그 기반 자동 상관", 12, ACC, KR)

# ── 하단 박스 ──
d.box(LG_APP_X, LG_APP_Y, LG_APP_W, LG_APP_H, PAPER2, RULE, 1.0)
d.t(LG_APP_X + LG_APP_W // 2, LG_APP_Y + 24, "App · Host", 13, INK, MONO, "middle", 600)
d.t(LG_APP_X + LG_APP_W // 2, LG_APP_Y + 44, "OTel · stdout", 11, MUTED, MONO)
d.t(LG_APP_X + LG_APP_W // 2, LG_APP_Y + 62, "OTLP :4317/:4318", 11, MUTED, MONO)

d.tone(LG_COL_X, LG_COL_Y, LG_COL_W, LG_COL_H, INFO, r=6, op="14", sw=1.2)
d.t(LG_COL_X + LG_COL_W // 2, LG_COL_Y + 24, "Alloy · OTel", 13, INK, MONO, "middle", 600)
d.t(LG_COL_X + LG_COL_W // 2, LG_COL_Y + 44, "수집 · 재라벨링", 12, INFO, KR)
d.t(LG_COL_X + LG_COL_W // 2, LG_COL_Y + 62, "신호별 라우팅", 12, MUTED, KR)

for y, name, sub in zip(BK_Y, ["Mimir", "Loki", "Tempo"], ["메트릭", "로그", "트레이스"]):
    d.tone(BK_X, y, BK_W, BK_H, OK, r=6, op="12", sw=1.2)
    d.t(BK_X + BK_W // 2, y + 20, name, 13, OK, MONO, "middle", 600)
    d.t(BK_X + BK_W // 2, y + 38, sub, 12, MUTED, KR)

d.tone(GF_X, GF_Y, GF_W, GF_H, WARN, r=6, op="12", sw=1.2)
d.t(GF_X + GF_W // 2, GF_Y + 28, "Grafana UI", 13, WARN, MONO, "middle", 600)
d.t(GF_X + GF_W // 2, GF_Y + 54, "교차 링크 설정", 12, INK, KR)
d.t(GF_X + GF_W // 2, GF_Y + 76, "수동 프로비저닝", 12, MUTED, KR)

# ── 범례 ──
d.legend(
    492,
    [
        ("SaaS 자동 상관", ACC),
        ("통합 수집 에이전트", INFO),
        ("LGTM 분리 저장소", OK),
        ("수동 상관 설정", WARN),
    ],
)

out = d.save("01-01.datadog-vs-lgtm-pipeline.svg")
print("wrote", out)
