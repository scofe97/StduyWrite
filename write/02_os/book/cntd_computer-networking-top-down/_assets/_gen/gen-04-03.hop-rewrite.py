# 04-03 §1 · 홉마다 바뀌는 세 바이트 — 같은 20바이트를 홉마다 한 행으로 쌓아 대조한다.
# 실측 ping 은 첫 홉 NAT(192.168.0.1)를 지나므로, 라우터 행은 NAT 를 뺀 가상 경로로 표시한다.
# 타입 스펙: type-dp-security-matrix — 격자 문법을 비교 행렬로 쓴다.
#           행 = 홉, 열 = 바이트 오프셋(0~19). 바뀌는 3칸만 색칠하고 불변 17바이트(0–7 · 9 · 12–19)를 브래킷으로 보인다.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, OK, KR, MONO

W, H = 940, 488
d = D(W, H, "IPV4 HEADER · HOP BY HOP · RFC 791 · RFC 1624",
      "평범한 홉에서 바뀌는 세 바이트",
      "NAT 를 빼고 본 가상의 경로에서 ping 의 IP 헤더 20바이트(바이트 0~19)를 홉마다 한 행으로 쌓아 대조한 격자. "
      "0–7(8B)·9(1B)·12–19(8B) 총 17바이트는 그대로이고 TTL(8) 1바이트와 헤더 체크섬(10–11) 2바이트만 바뀐다.",
      "NAT 를 뺀 가상 경로 · 불변 17칸(8+1+8B)은 그대로, 색칠한 3칸만 라우터가 고쳐 씀")

# ── 격자: 20열 × 3행. 열 폭 38, 간격 2, stride 40 ──
X0, Y0 = 132, 132
CW, RH, G = 38, 44, 2
STRIDE = CW + G

# 0~19 전체 바이트 오프셋 눈금
d.t(X0 - 12, Y0 - 14, "byte", 11, MUTED, MONO, "end")
for i in range(20):
    x = X0 + i * STRIDE
    hot = i in (8, 10, 11)
    d.t(x + CW / 2, Y0 - 14, str(i), 10, WARN if hot else MUTED, MONO, "middle", 600 if hot else 400)

ROWS = [
    ("출발 · 이 기계", "tcpdump 실측", "40", ("c1", "00"), OK),
    ("가상 라우터 1", "TTL 64 → 63", "3f", ("c2", "00"), WARN),
    ("가상 라우터 2", "TTL 63 → 62", "3e", ("c3", "00"), WARN),
]

FIXED = {0: "45", 1: "00", 2: "00", 3: "54", 4: "f6", 5: "82", 6: "00", 7: "00",
         9: "01", 12: "c0", 13: "a8", 14: "00", 15: "7c",
         16: "01", 17: "01", 18: "01", 19: "01"}

for r, (name, sub, ttl, (ck_hi, ck_lo), tint) in enumerate(ROWS):
    y = Y0 + r * (RH + G)
    d.t(X0 - 12, y + 18, name, 13, INK, KR, "end", 600)
    d.t(X0 - 12, y + 36, sub, 13, MUTED, KR, "end")
    for i in range(20):
        x = X0 + i * STRIDE
        if i == 8:
            val, col = ttl, tint
        elif i == 10:
            val, col = ck_hi, tint
        elif i == 11:
            val, col = ck_lo, tint
        else:
            val, col = FIXED[i], None
        if col:
            d.tone(x, y, CW, RH, col, 3, "1E", 1.3)
            d.t(x + CW / 2, y + 27, val, 12, col, MONO, "middle", 600)
        else:
            d.box(x, y, CW, RH, PAPER2, f"{INK}33", 0.9, 3)
            d.t(x + CW / 2, y + 27, val, 11, MUTED, MONO, "middle")

YBOT = Y0 + 3 * (RH + G)  # 270


def brace(i0, i1, label, col, ly=306):
    xa = X0 + i0 * STRIDE + 2
    xb = X0 + i1 * STRIDE + CW - 2
    cx = (xa + xb) / 2
    d.path(f"M {xa} {YBOT + 8} L {xa} {YBOT + 16} L {xb} {YBOT + 16} L {xb} {YBOT + 8}", col, 1.2)
    d.t(cx, ly, label, 13, col, KR, "middle", 600 if col == WARN else 400)


# Tier 1 브래킷: 0–7(8B), 8(TTL), 10–11(체크섬), 12–19(8B)
brace(0, 7, "0–7 · 불변 8B", MUTED, 308)
brace(8, 8, "TTL", WARN, 308)
brace(10, 11, "체크섬", WARN, 308)
brace(12, 19, "12–19 · 주소 8B (가상 불변)", MUTED, 308)

# 바이트 9(1B 프로토콜)은 TTL(col 8)과 체크섬(col 10–11) 사이 틈으로 내려 표시
x9 = X0 + 9 * STRIDE + CW / 2
d.path(f"M {x9} {YBOT + 8} L {x9} 342", MUTED, 1.2)
d.t(x9, 360, "9 · 프로토콜 1B (불변)", 13, MUTED, KR, "middle")

# 하단 요약선
d.line(40, 384, W - 40, 384, RULE, 0.8)
d.t(W // 2, 412, "불변 17B = 0–7(8B) + 9(1B) + 12–19(8B) · TTL −1 → 체크섬 +0x0100",
    13, INK, KR, "middle")

d.legend(436, [("출발 실측값 (3B)", OK), ("라우터 변경 (TTL · 체크섬)", WARN), ("가상 경로 불변 17B", MUTED)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.hop-rewrite.svg"
d.save(out)
print("ok →", out)
