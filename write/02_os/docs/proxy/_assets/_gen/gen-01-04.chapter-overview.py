#!/usr/bin/env python3
# 인증서 블록이 결합·로드·핸드셰이크·검증을 건너가는 흐름과 역순·누락 분기
# 타입 스펙: type-data-flow
# 축약: 레인(주체)은 단계 머리가 겸하고, 위 줄은 정상 흐름 · 아래 줄은 실패 분기
# Layout: n_steps=4, step_slot_w=240 -> W=960, bar_w=176, bar_h=32, row stride=52
# 사실 출처: 01-04.SSL certificate chains·crt.md (§1 RFC 8446 §4.4.2, §2 Nginx, §4 OpenSSL)
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dd import D, PAPER, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 532
CX = [120 + j * 240 for j in range(4)]
BAR_W, BAR_H, STRIDE = 176, 32, 52
Y_LEAF = 152
Y_INT = Y_LEAF + STRIDE
Y_ROOT = Y_INT + STRIDE
Y_F0 = 392
Y_F1 = Y_F0 + 40
PAIR_W, KEY_W = 104, 56  # 02 단계: 첫 블록 + 개인키
INT_W = 80  # 02 단계 중간 CA: leaf 아랫변에서 내려오는 누락 분기의 통로를 비운다

d = D(
    W, H,
    "02_OS / REVERSE-PROXY · 01-04 · DATA-FLOW",
    "TLS 인증서 체인 결합·전송·검증 흐름",
    "leaf 와 중간 CA 블록이 결합, 프록시 로드, Certificate 메시지, 클라이언트 검증을 건너간다. "
    "역순 결합은 프록시 로드에서, 중간 CA 누락은 클라이언트 검증에서 실패한다",
    lead="초록 블록 = leaf · 파랑 블록 = 중간 CA",
)


def bar(x, y, c, label=None, w=BAR_W, dashed=False, fam=KR):
    ds = ' stroke-dasharray="4 3"' if dashed else ""
    fill = PAPER if dashed else f"{c}22"
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{BAR_H}" rx="4" '
               f'fill="{fill}" stroke="{c}" stroke-width="1.1"{ds}/>')
    if label:
        d.t(x + w // 2, y + 21, label, 12, c, fam, "middle", 600)


def left(j):
    return CX[j] - BAR_W // 2


def key_pair(y, ok):
    """첫 블록(y 행)과 개인키의 대조. 불일치는 선 위 X."""
    x0 = left(1) + PAIR_W
    x1 = left(1) + BAR_W - KEY_W
    mid, cy = (x0 + x1) // 2, y + BAR_H // 2
    c = ACC if ok else BAD
    d.line(x0, cy, x1, cy, c, 1.6)
    if not ok:
        d.line(mid - 4, cy - 4, mid + 4, cy + 4, c, 1.6)
        d.line(mid - 4, cy + 4, mid + 4, cy - 4, c, 1.6)
    bar(x1, y, c, "개인키", w=KEY_W)


# ── 단계 머리·구획 ──────────────────────────────────────────────────────────
for j, lab in enumerate(["1 · cat 결합", "2 · 프록시 로드", "3 · 핸드셰이크", "4 · 클라이언트 검증"]):
    d.t(CX[j], 108, lab, 14, ACC if j == 1 else INK, KR, "middle", 600)
d.line(12, 124, W - 12, 124, RULE, 0.8)
d.line(12, 332, W - 12, 332, RULE, 0.8)
for j, cap in enumerate(["www.example.com.chained.crt", "ssl_certificate · crt", "certificate_list"]):
    d.t(CX[j], 140, cap, 12, MUTED, MONO, "middle")

# ── 화살표 (상자보다 먼저) ──────────────────────────────────────────────────
Y_FLOW = Y_LEAF + BAR_H + (STRIDE - BAR_H) // 2  # 두 블록 사이
for j in range(3):
    d.arrow([(left(j) + BAR_W, Y_FLOW), (left(j + 1), Y_FLOW)], OK, "ok", 1.6)

# 역순: 02 에서 아래로 이탈해 끝난다
X_REV = CX[1] - 32
d.arrow([(X_REV, Y_INT + BAR_H), (X_REV, Y_F0)], BAD, "bad", 1.4)
d.t(X_REV - 12, 316, "역순 결합", 13, BAD, KR, "end", 600)

# 누락: 02 의 서버 인증서에서 갈라져 03 -> 04 로 간다 (개인키는 전송되지 않는다)
X_MISS = left(1) + (INT_W + PAIR_W) // 2
d.arrow([(X_MISS, Y_LEAF + BAR_H), (X_MISS, 364), (CX[2], 364), (CX[2], Y_F0)], WARN, "warn", 1.4, dash="4 3")
d.t((X_MISS + CX[2]) // 2, 356, "중간 CA 누락 · 로드 통과", 12, WARN, KR, "middle", 600)
d.arrow([(left(2) + BAR_W, Y_F0 + BAR_H // 2), (left(3), Y_F0 + BAR_H // 2)], WARN, "warn", 1.4, dash="4 3")

# ── 정상 흐름 블록 ──────────────────────────────────────────────────────────
bar(left(0), Y_LEAF, OK, "www.example.com.crt")
bar(left(0), Y_INT, INFO, "bundle.crt")

bar(left(1), Y_LEAF, OK, w=PAIR_W)
key_pair(Y_LEAF, True)
bar(left(1), Y_INT, INFO, w=INT_W)

bar(left(2), Y_LEAF, OK)
bar(left(2), Y_INT, INFO)
bar(left(2), Y_ROOT, MUTED, "루트 CA 생략 가능", dashed=True)

bar(left(3), Y_LEAF, OK)
bar(left(3), Y_INT, INFO)
bar(left(3), Y_ROOT, INFO, "루트 CA · 신뢰 저장소", dashed=True)
# 서명 확인: 위쪽 인증서의 공개키로 아래(문서상 하위) 인증서를 확인 (§1 도식 방향)
for y in (Y_INT, Y_ROOT):
    d.arrow([(CX[3], y), (CX[3], y - (STRIDE - BAR_H))], INFO, "info", 1.4)
d.t(CX[3] + 12, Y_INT + BAR_H + 14, "서명 확인", 12, INFO, KR, "start")
d.t(CX[3], 316, "Verify return code: 0", 12, OK, MONO, "middle", 600)

# ── 실패: 역순 (02) ─────────────────────────────────────────────────────────
bar(left(1), Y_F0, INFO, w=PAIR_W)
key_pair(Y_F0, False)
bar(left(1), Y_F1, OK, w=PAIR_W)
d.t(CX[1], 488, "key values mismatch", 12, BAD, MONO, "middle", 600)
d.t(CX[1], 506, "Nginx 기동 실패", 13, BAD, KR, "middle", 600)

# ── 실패: 누락 (03 -> 04) ───────────────────────────────────────────────────
for j in (2, 3):
    bar(left(j), Y_F0, OK)
    bar(left(j), Y_F1, MUTED, dashed=True)
d.t(CX[3], 484, "unable to get local", 12, BAD, MONO, "middle", 600)
d.t(CX[3], 500, "issuer certificate", 12, BAD, MONO, "middle", 600)
d.t(CX[3], 516, "캐시 있는 브라우저는 통과 가능", 12, MUTED, KR, "middle")

out_path = os.path.join(os.path.dirname(__file__), "..", "01-04.chapter-overview.svg")
d.save(out_path)
print("ok generated 01-04.chapter-overview.svg")
