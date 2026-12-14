"""VRAM 3요소 분할과 추론 단계별 SLO 흐름."""
# 타입 스펙: type-architecture
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 536
d = D(
    W, H,
    "VRAM PARTITION & INFERENCE SLO",
    "VRAM 3요소 분할과 추론 단계별 SLO 흐름",
    "가중치 정밀도에 따른 KV 캐시 여유 변화와 Prefill(TTFT)·Decode(TPOT)의 KV 캐시 접근 흐름",
    lead="가중치 정밀도를 줄이면 남는 VRAM이 KV 캐시로 이동해 동시 처리량과 긴 컨텍스트 여유가 커집니다",
)

# 1. 상단 존: VRAM 메모리 분할 (80GB GPU 2장 TP=2 = 160GB 기준 비교)
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 108, 912, 176
d.zone(Z1_X, Z1_Y, Z1_W, Z1_H, "VRAM 3요소 (gpu-memory-utilization)", size=13)

BAR_X = 200
BAR_W = 708
BAR_H = 44

# 행 1: FP16 (70B 기준 TP=2 필요, 가중치 ~140GB)
Y_R1 = 144
d.t(40, Y_R1 + 20, "70B FP16 (TP=2)", 13, INK, MONO, "start", 600)
d.t(40, Y_R1 + 38, "총 160GB (H100x2)", 13, MUTED, KR, "start")

w1_wt = 516
w1_kv = 112
w1_ov = BAR_W - w1_wt - w1_kv

d.tone(BAR_X, Y_R1, w1_wt, BAR_H, INFO, r=4, op="18", sw=1.2)
d.t(BAR_X + w1_wt / 2, Y_R1 + 26, "가중치 약 140GB", 13, INFO, KR, "middle", 600)

d.tone(BAR_X + w1_wt + 4, Y_R1, w1_kv - 4, BAR_H, ACC, r=4, op="18", sw=1.4)
d.t(BAR_X + w1_wt + w1_kv / 2, Y_R1 + 26, "KV 캐시", 13, ACC, KR, "middle", 600)

d.box(BAR_X + w1_wt + w1_kv + 4, Y_R1, w1_ov - 4, BAR_H, PAPER2, RULE, 1.0, r=4)
d.t(BAR_X + w1_wt + w1_kv + w1_ov / 2, Y_R1 + 26, "오버헤드", 13, MUTED, KR, "middle")

# 행 2: FP8 (70B 기준 가중치 ~70GB -> KV 캐시 공간 급증)
Y_R2 = 212
d.t(40, Y_R2 + 20, "70B FP8 (동일)", 13, INK, MONO, "start", 600)
d.t(40, Y_R2 + 38, "가중치 50% 절감", 13, OK, KR, "start")

w2_wt = 258
w2_kv = 370
w2_ov = BAR_W - w2_wt - w2_kv

d.tone(BAR_X, Y_R2, w2_wt, BAR_H, OK, r=4, op="18", sw=1.2)
d.t(BAR_X + w2_wt / 2, Y_R2 + 26, "가중치 약 70GB", 13, OK, KR, "middle", 600)

KV_X = BAR_X + w2_wt + 4
KV_W = w2_kv - 4
d.tone(KV_X, Y_R2, KV_W, BAR_H, ACC, r=4, op="22", sw=1.5)
d.t(KV_X + KV_W / 2, Y_R2 + 20, "KV 캐시 여유 (PagedAttention)", 13, ACC, KR, "middle", 600)
d.t(KV_X + KV_W / 2, Y_R2 + 38, "동시 접속 x 컨텍스트", 13, MUTED, KR, "middle")

d.box(BAR_X + w2_wt + w2_kv + 4, Y_R2, w2_ov - 4, BAR_H, PAPER2, RULE, 1.0, r=4)
d.t(BAR_X + w2_wt + w2_kv + w2_ov / 2, Y_R2 + 26, "오버헤드", 13, MUTED, KR, "middle")

# 2. 하단 존: 추론 두 단계 (Prefill vs Decode) 및 KV 캐시 상호작용
Z2_X, Z2_Y, Z2_W, Z2_H = 24, 336, 912, 132
d.zone(Z2_X, Z2_Y, Z2_W, Z2_H, "추론 두 단계 · KV 캐시 병목", size=13)

BOX_Y = 372
BOX_H = 68

B1_X, B1_W = 44, 152
B2_X, B2_W = 244, 240
B3_X, B3_W = 532, 240
B4_X, B4_W = 820, 96

# 직교 연결선 먼저 (z-order)
d.arrow([(B1_X + B1_W, BOX_Y + 34), (B2_X, BOX_Y + 34)], MUTED, "ar", 1.4)
d.arrow([(B2_X + B2_W, BOX_Y + 34), (B3_X, BOX_Y + 34)], ACC, "acc", 1.5)
d.arrow([(B3_X + B3_W, BOX_Y + 34), (B4_X, BOX_Y + 34)], OK, "ok", 1.4)

# KV 캐시 <-> Prefill / Decode 직교 연결 (모두 KV 캐시 영역 x=462..828 에 닿도록 배치)
P_OUT_X = B2_X + B2_W - 8   # x=476 (KV_X=462 안쪽!)
D_IN_X = B3_X + B3_W // 2   # x=652 (KV_X=462..828 안쪽!)
KV_BOT_Y = Y_R2 + BAR_H

d.arrow([(P_OUT_X, BOX_Y), (P_OUT_X, KV_BOT_Y)], ACC, "acc", 1.3, dash="4 3")
d.chip(P_OUT_X + 68, 308, "초기 KV 기록", ACC, 13)

d.arrow([(D_IN_X, KV_BOT_Y), (D_IN_X, BOX_Y)], WARN, "warn", 1.3, dash="4 3")
d.chip(D_IN_X + 60, 308, "매 토큰 읽기", WARN, 13)

# 노드 박스 그리기
d.box(B1_X, BOX_Y, B1_W, BOX_H, PAPER2, RULE, 1.1)
d.t(B1_X + B1_W / 2, BOX_Y + 26, "프롬프트 입력", 13, INK, KR, "middle", 600)
d.t(B1_X + B1_W / 2, BOX_Y + 48, "입력 토큰 전달", 13, MUTED, KR, "middle")

d.tone(B2_X, BOX_Y, B2_W, BOX_H, INFO, r=6, op="14", sw=1.3)
d.t(B2_X + B2_W / 2, BOX_Y + 26, "1. Prefill (연산 병목)", 14, INFO, KR, "middle", 600)
d.t(B2_X + B2_W / 2, BOX_Y + 48, "TTFT · SM 연산량 지배", 13, INK, KR, "middle")

d.tone(B3_X, BOX_Y, B3_W, BOX_H, WARN, r=6, op="14", sw=1.3)
d.t(B3_X + B3_W / 2, BOX_Y + 26, "2. Decode (대역폭 병목)", 14, WARN, KR, "middle", 600)
d.t(B3_X + B3_W / 2, BOX_Y + 48, "TPOT · HBM 대역폭 지배", 13, INK, KR, "middle")

d.tone(B4_X, BOX_Y, B4_W, BOX_H, OK, r=6, op="14", sw=1.2)
d.t(B4_X + B4_W / 2, BOX_Y + 26, "응답", 13, OK, KR, "middle", 600)
d.t(B4_X + B4_W / 2, BOX_Y + 48, "토큰 출력", 13, MUTED, KR, "middle")

Y_LEG = 492
d.legend(Y_LEG, [
    ("KV 캐시 (focal)", ACC),
    ("Prefill 연산 구간", INFO),
    ("Decode 대역폭 구간", WARN),
    ("메모리 절감 · 출력", OK),
])

d.save(str(_HERE.parent / "01-01.vram-layout-and-slo.svg"))
