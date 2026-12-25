# 04-04 A3 — 프레임 9 안의 레코드 셋과 보호가 걸리는 경계. content_type 22·20·22, handshake.type 16 하나만 읽힌 실측.
# 타입 스펙: type-nested — 세그먼트(바깥)가 레코드 셋(안)을 품는 포함 관계. focal 은 처음 보호되는 셋째 레코드.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import W, EYEBROW, D, kr, ACC, OK, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

H = 424
d = D(
    W, H, EYEBROW + "A3", "A3 · 프레임 9 의 레코드 셋",
    "프레임 9 한 세그먼트에 ClientKeyExchange(37B)·ChangeCipherSpec(1B)·암호화된 Finished(40B) 세 레코드가 들어 있다. ChangeCipherSpec 까지는 평문이고, 그 다음 레코드부터 보호가 걸려 셋째 레코드의 핸드셰이크 번호가 읽히지 않는다.",
    "전환을 알리는 ChangeCipherSpec 자체는 평문이고, 암호화는 그 다음 레코드부터입니다",
)

# 바깥 고리 — 세그먼트 (D.zone 스타일 12px MUTED, 테두리 안쪽 상단 배치)
d.o.append(f'<rect x="24" y="108" width="832" height="224" rx="8" fill="rgba(245,245,245,0.015)" stroke="rgba(191,192,192,0.40)" stroke-width="1"/>')
d.t(40, 132, "FRAME 9 · TCP 세그먼트 1개", 12, MUTED, KR, "start", 600)

recs = [
    ("레코드 종류 22", "ClientKeyExchange", "핸드셰이크 번호 16", "record.length 37B", "평문", False),
    ("레코드 종류 20", "ChangeCipherSpec", "핸드셰이크 아님", "record.length 1B", "평문", False),
    ("레코드 종류 22", "Finished (절차상 자리)", "핸드셰이크 번호 미식별", "record.length 40B", "암호화", True),
]
BW, GAP, X0, Y = 248, 20, 56, 152
for i, (ct, name, ht, ln, tag, focal) in enumerate(recs):
    x = X0 + i * (BW + GAP)
    if focal:
        d.o.append(f'<rect x="{x}" y="{Y}" width="{BW}" height="156" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, Y, BW, 156, PAPER2, RULE, 1.0, 6)
    c = ACC if focal else INK
    d.t(x + 16, Y + 24, ct, 12, MUTED, KR, "start")
    d.t(x + BW / 2, Y + 60, name, 14, c, kr(name), "middle", 600)
    d.t(x + BW / 2, Y + 86, ht, 12, MUTED, KR)
    d.t(x + BW / 2, Y + 108, ln, 12, MUTED, MONO)
    tc = ACC if focal else OK
    d.o.append(f'<rect x="{x + BW / 2 - 36}" y="{Y + 120}" width="72" height="24" rx="4" fill="{tc}22" stroke="{tc}" stroke-width="1"/>')
    d.t(x + BW / 2, Y + 136, tag, 12, tc, KR, "middle", 600)

# 경계선 — 둘째와 셋째 레코드 사이
bx = X0 + 2 * BW + GAP + GAP / 2
d.line(bx, 136, bx, 316, ACC, 1.4, "5 4")
d.t(bx, 354, "여기부터 암호화 시작", 12, ACC, KR, "middle", 600)
d.legend(376, [("처음 보호되는 레코드", ACC), ("평문 레코드", OK)])
d.save("04-04.a3-cipher-boundary.svg")
