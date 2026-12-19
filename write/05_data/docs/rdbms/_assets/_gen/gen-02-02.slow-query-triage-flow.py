#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""운영 DB 슬로우쿼리 수집·EXPLAIN ANALYZE 원인 분기·안전 적용 진단 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D = _dd.D
    PAPER, PAPER2, INK, MUTED, RULE = _dd.PAPER, _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.RULE
    ACC, OK, WARN, INFO, KR, MONO = _dd.ACC, _dd.OK, _dd.WARN, _dd.INFO, _dd.KR, _dd.MONO

W, H = 900, 772
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "RDBMS · SLOW QUERY TRIAGE FLOW",
    "운영 DB 슬로우쿼리 진단 및 안전 적용 흐름",
    "DB CPU와 지연이 급증할 때 Digest 집계와 slow_query_log로 대상을 뽑고 EXPLAIN (ANALYZE, BUFFERS)로 통계 노후화·스캔 과다·락 대기를 분기해 무중단으로 적용하고 재측정하는 흐름도",
    lead="단일 지연 로그보다 누적 비용 상위를 먼저 뽑고, 실측 실행 계획으로 원인을 분기한 뒤 안전하게 적용합니다",
)

# ── 좌표 상수 (모두 4의 배수, 우측 정렬 기준 852 = W-48) ──
CX = 224          # 왼쪽 주 줄기 중심
RX = 620          # 오른쪽 조치 열 중심
RW = 296          # 오른쪽 조치 박스 폭 (472..768)
RX0 = RX - RW // 2  # 472
BUS_X = 824       # 오른쪽 합류 버스 x

# 세로 배치 (stride 고정, 세로 화살표 >= 32px 확보)
START_Y, START_H = 104, 40     # 104..144
STEP1_Y, STEP1_H = 176, 48     # 176..224
STEP2_Y, STEP2_H = 256, 48     # 256..304

D1_CY = 376                    # Diamond 1 중심 (340..412)
D2_CY = 480                    # Diamond 2 중심 (444..516)
D3_CY = 584                    # Diamond 3 중심 (548..620)
DHW, DHH = 136, 36             # Diamond 반폭·반높이 (88..360)

ACT_H = 52
ACT1_Y = D1_CY - ACT_H // 2    # 350
ACT2_Y = D2_CY - ACT_H // 2    # 454
ACT3_Y = D3_CY - ACT_H // 2    # 558

MERGE_Y = 656                  # 합류점 y
END_Y, END_H = 676, 40         # 676..716
LEG_Y = 728                    # 범례 구분선 (772 - (728+24) = 20px 여유)


def diamond(cx, cy, hw, hh, color):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{color}14" stroke="{color}" stroke-width="1.2"/>'
    )


# ── 1. 연결선 먼저 그리기 (z-order: arrows -> nodes) ──
# 주 줄기 수직 연결 (길이 30~34px)
d.arrow([(CX, START_Y + START_H), (CX, STEP1_Y - 2)], MUTED, "ar", sw=1.4)
d.arrow([(CX, STEP1_Y + STEP1_H), (CX, STEP2_Y - 2)], INFO, "info", sw=1.4)
d.arrow([(CX, STEP2_Y + STEP2_H), (CX, D1_CY - DHH - 2)], ACC, "acc", sw=1.4)

# Diamond -> 다음 Diamond ("아니오", 길이 30px)
d.arrow([(CX, D1_CY + DHH), (CX, D2_CY - DHH - 2)], MUTED, "ar", sw=1.4)
d.arrow([(CX, D2_CY + DHH), (CX, D3_CY - DHH - 2)], MUTED, "ar", sw=1.4)

# D3 "아니오" -> 합류점 -> 종료 Oval (길이 54px)
d.arrow([(CX, D3_CY + DHH), (CX, END_Y - 2)], MUTED, "ar", sw=1.4)

# Diamond -> 오른쪽 조치 박스 ("예", 길이 110px — 110/30 = 3.67 < 4)
for dcy in (D1_CY, D2_CY, D3_CY):
    d.arrow([(CX + DHW, dcy), (RX0 - 2, dcy)], WARN, "warn", sw=1.4)

# 오른쪽 조치 박스 -> 합류 버스 -> 합류점 (직각 꺾임 폴리라인)
for ay in (ACT1_Y, ACT2_Y, ACT3_Y):
    ym = ay + ACT_H // 2
    d.line(RX0 + RW, ym, BUS_X, ym, OK, 1.4)
d.line(BUS_X, D1_CY, BUS_X, D3_CY, OK, 1.4)
d.arrow([(BUS_X, D3_CY), (BUS_X, MERGE_Y), (CX + 8, MERGE_Y)], OK, "ok", sw=1.4)

# 갈래 라벨 (선에서 충분히 띄워 배치, 세로선은 end 정렬)
for dcy in (D1_CY, D2_CY, D3_CY):
    d.t(CX + DHW + 56, dcy - 12, "예", 12, WARN, KR, "middle", 600)
d.t(CX - 16, D1_CY + DHH + 20, "아니오", 12, MUTED, KR, "end")
d.t(CX - 16, D2_CY + DHH + 20, "아니오", 12, MUTED, KR, "end")
d.t(CX - 16, D3_CY + DHH + 22, "아니오 · 호출 점검", 12, MUTED, KR, "end")

# ── 2. 노드 그리기 ──
# Start Oval (rx=20)
START_W = 248
d.box(CX - START_W // 2, START_Y, START_W, START_H, PAPER2, RULE, 1.1, r=20)
d.t(CX, START_Y + 25, "DB CPU · 지연 급증", 13, INK, KR, "middle", 600)

# Step 1: 수집 (INFO)
S_W = 328
d.tone(CX - S_W // 2, STEP1_Y, S_W, STEP1_H, INFO, r=6, op="14", sw=1.2)
d.t(CX, STEP1_Y + 20, "누적 비용 상위 추출", 13, INK, KR, "middle", 600)
d.t(CX, STEP1_Y + 39, "Digest(total_time) · slow_query_log", 12, INFO, MONO)

# Step 2: EXPLAIN ANALYZE (Focal 1곳: ACC)
d.tone(CX - S_W // 2, STEP2_Y, S_W, STEP2_H, ACC, r=6, op="14", sw=1.4)
d.t(CX, STEP2_Y + 20, "EXPLAIN (ANALYZE, BUFFERS)", 13, ACC, MONO, "middle", 600)
d.t(CX, STEP2_Y + 39, "실측 시간 · 버퍼 I/O · 행 수 확보", 12, INK, KR)

# Decision Diamonds (WARN)
diamond(CX, D1_CY, DHW, DHH, WARN)
d.t(CX, D1_CY + 5, "추정 ≠ 실제 행?", 13, WARN, KR, "middle", 600)

diamond(CX, D2_CY, DHW, DHH, WARN)
d.t(CX, D2_CY + 5, "Seq Scan · Filter?", 13, WARN, MONO, "middle", 600)

diamond(CX, D3_CY, DHW, DHH, WARN)
d.t(CX, D3_CY + 5, "Lock 대기 누적?", 13, WARN, KR, "middle", 600)

# Action Boxes (OK)
d.tone(RX0, ACT1_Y, RW, ACT_H, OK, r=6, op="14", sw=1.2)
d.t(RX, ACT1_Y + 22, "ANALYZE 통계 갱신", 13, OK, KR, "middle", 600)
d.t(RX, ACT1_Y + 42, "옵티마이저 카디널리티 보정", 12, MUTED, KR)

d.tone(RX0, ACT2_Y, RW, ACT_H, OK, r=6, op="14", sw=1.2)
d.t(RX, ACT2_Y + 22, "쿼리 · 인덱스 개선", 13, OK, KR, "middle", 600)
d.t(RX, ACT2_Y + 42, "형변환 제거 · 복합 인덱스 · Keyset", 12, MUTED, KR)

d.tone(RX0, ACT3_Y, RW, ACT_H, OK, r=6, op="14", sw=1.2)
d.t(RX, ACT3_Y + 22, "트랜잭션 · 락 진단", 13, OK, KR, "middle", 600)
d.t(RX, ACT3_Y + 42, "장기 트랜잭션 · 격리 수준 점검", 12, MUTED, KR)

# Merge Dot (r=4 filled ink dot — flowchart 규약)
d.o.append(f'<circle cx="{CX}" cy="{MERGE_Y}" r="4" fill="{INK}"/>')

# End Oval (rx=20, OK)
END_W = 368
d.tone(CX - END_W // 2, END_Y, END_W, END_H, OK, r=20, op="14", sw=1.2)
d.t(CX, END_Y + 25, "CONCURRENTLY·INPLACE 적용 · 재측정", 13, INK, KR, "middle", 600)

# ── 3. 범례 ──
d.legend(
    LEG_Y,
    [
        ("대상 수집", INFO),
        ("실측 해부 (Focal)", ACC),
        ("원인 분기", WARN),
        ("개선 · 재측정", OK),
    ],
)

out = d.save("02-02.slow-query-triage-flow.svg")
print("wrote", out)
