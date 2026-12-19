#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""개선 전후 EXPLAIN (ANALYZE, BUFFERS) 실행 계획 핵심 수치 대조 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D = _dd.D
    PAPER2, INK, MUTED, RULE = _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.RULE
    ACC, OK, WARN, BAD, KR, MONO = _dd.ACC, _dd.OK, _dd.WARN, _dd.BAD, _dd.KR, _dd.MONO

W, H = 900, 568
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "EXPLAIN (ANALYZE, BUFFERS) · BEFORE VS AFTER",
    "실행 계획 해부 대조 — Seq Scan vs Index Only Scan",
    "복합 커버링 인덱스 적용 전 Seq Scan의 추정 행 괴리·디스크 버퍼 읽기·필터 제거·412ms 지연과 적용 후 Index Only Scan의 20행·캐시 히트 4·Heap Fetches 0·0.8ms 응답을 대조한다",
    lead="추정 행 괴리·물리 버퍼 읽기·필터 제거 행 수를 커버링 인덱스 적용 전후 수치로 대조합니다",
)

# ── 좌표 상수 (모두 4의 배수, 좌우 그리드 12..852 로 범례 구분선과 정렬) ──
Z_Y, Z_H = 104, 404
LZ_X, Z_W = 12, 392         # 좌측 존: 12..404
RZ_X = 460                  # 우측 존: 460..852 (가운데 간격 56px)

BX_PAD = 20
BW = Z_W - BX_PAD * 2       # 352
LBX = LZ_X + BX_PAD         # 32
RBX = RZ_X + BX_PAD         # 480
LCX = LBX + BW // 2         # 208
RCX = RBX + BW // 2         # 656

BH = 64
STEP = 96                   # 상자 64 + 화살표 32
Y0 = 136                    # 존 상단(104)에서 32px 아래
YS = [Y0 + i * STEP for i in range(4)]  # [136, 232, 328, 424]

# ── 1. z-order: zones -> arrows -> boxes ──
d.zone(LZ_X, Z_Y, Z_W, Z_H, "개선 전 · 문제 계획", size=12, c=MUTED)
d.zone(RZ_X, Z_Y, Z_W, Z_H, "개선 후 · 커버링 인덱스", size=12, c=MUTED)

# 세로 흐름 화살표 (길이 30px 통일)
for i in range(3):
    y_top = YS[i] + BH
    y_bot = YS[i + 1] - 2
    d.arrow([(LCX, y_top), (LCX, y_bot)], BAD if i != 1 else WARN, "bad" if i != 1 else "warn", sw=1.4)
    d.arrow([(RCX, y_top), (RCX, y_bot)], ACC if i == 0 else OK, "acc" if i == 0 else "ok", sw=1.4)

# 존 전환 화살표 (좌 -> 우, 404 -> 458, 길이 54px)
MID_Y = YS[0] + BH // 2  # 168
d.arrow([(LZ_X + Z_W, MID_Y), (RZ_X - 2, MID_Y)], ACC, "acc", sw=1.5)
d.t((LZ_X + Z_W + RZ_X) // 2, MID_Y - 12, "개선", 12, ACC, KR, "middle", 600)

# ── 2. 좌측 박스 (개선 전) ──
# 1) 스캔 방식
d.tone(LBX, YS[0], BW, BH, BAD, r=6, op="14", sw=1.2)
d.t(LCX, YS[0] + 25, "Seq Scan on orders", 13, BAD, MONO, "middle", 600)
d.t(LCX, YS[0] + 47, "전체 테이블 스캔", 12, MUTED, KR)

# 2) 추정 vs 실제 행 수
d.tone(LBX, YS[1], BW, BH, WARN, r=6, op="14", sw=1.2)
d.t(LCX, YS[1] + 25, "est=100 vs actual=98,400", 13, WARN, MONO, "middle", 600)
d.t(LCX, YS[1] + 47, "통계 괴리 984배", 12, MUTED, KR)

# 3) 버퍼 읽기 · 필터 제거
d.tone(LBX, YS[2], BW, BH, BAD, r=6, op="14", sw=1.2)
d.t(LCX, YS[2] + 25, "Buffers read=4,200", 13, BAD, MONO, "middle", 600)
d.t(LCX, YS[2] + 47, "Rows Removed by Filter=98,380", 12, INK, MONO)

# 4) 최종 실행 시간
d.tone(LBX, YS[3], BW, BH, BAD, r=6, op="14", sw=1.2)
d.t(LCX, YS[3] + 25, "412 ms", 14, BAD, MONO, "middle", 600)
d.t(LCX, YS[3] + 47, "98,400행 전체 정렬", 12, MUTED, KR)

# ── 3. 우측 박스 (개선 후) ──
# 1) 스캔 방식 (Focal 1곳: ACC)
d.tone(RBX, YS[0], BW, BH, ACC, r=6, op="14", sw=1.4)
d.t(RCX, YS[0] + 25, "Index Only Scan", 13, ACC, MONO, "middle", 600)
d.t(RCX, YS[0] + 47, "(status, created_at) 커버링", 12, INK, MONO)

# 2) 추정 vs 실제 행 수
d.tone(RBX, YS[1], BW, BH, OK, r=6, op="14", sw=1.2)
d.t(RCX, YS[1] + 25, "est=20 vs actual=20", 13, OK, MONO, "middle", 600)
d.t(RCX, YS[1] + 47, "추정 일치 · loops=1", 12, MUTED, KR)

# 3) 버퍼 히트 · 힙 접근 0
d.tone(RBX, YS[2], BW, BH, OK, r=6, op="14", sw=1.2)
d.t(RCX, YS[2] + 25, "Buffers hit=4", 13, OK, MONO, "middle", 600)
d.t(RCX, YS[2] + 47, "Heap Fetches=0", 12, INK, MONO)

# 4) 최종 실행 시간
d.tone(RBX, YS[3], BW, BH, OK, r=6, op="14", sw=1.2)
d.t(RCX, YS[3] + 25, "0.8 ms", 14, OK, MONO, "middle", 600)
d.t(RCX, YS[3] + 47, "약 515배 단축", 12, MUTED, KR)

# ── 4. 범례 (구분선 524, 524+24=548, 여유 20px) ──
d.legend(
    524,
    [
        ("병목 · 물리 I/O", BAD),
        ("통계 괴리", WARN),
        ("커버링 인덱스 (Focal)", ACC),
        ("개선 후 실측", OK),
    ],
)

out = d.save("02-02.explain-analyze-anatomy.svg")
print("wrote", out)
