# 타입 스펙: type-architecture — MPLS 구간의 진입 라벨 부착(R4)·교체(R3·R2)·제거(R1)와 포트별 포워딩 표.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.5.1 Figure 6.29 —
#   토폴로지(R5·R6 일반 IP, R1~R4 MPLS, D는 R3, A는 R1 연결)와 네 라우터 표 값 그대로
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, KR, MONO

W, H = 1000, 548
d = D(W, H, "SECTION 6.5.1 · MPLS-ENHANCED FORWARDING",
      "라벨을 붙이고 갈아 끼우며 경로를 나눕니다",
      "진입 라우터 R4가 정책별로 라벨을 붙이고, 중간 R3·R2가 교체하며, 출구 R1이 제거해 목적지 A로 넘긴다.",
      "링크 기점의 p0·p1은 출력 포트 번호입니다. R4는 목적지 A로 가는 경로를 포트 0(라벨 10)과 포트 1(라벨 8)로 나눕니다.")

# MPLS zone box (drawn BEFORE links and nodes; right edge 784 leaves clean gap before p0 & IP(뗌))
ZX, ZY, ZW, ZH = 168, 108, 616, 196
d.o.append(f'<rect x="{ZX}" y="{ZY}" width="{ZW}" height="{ZH}" rx="8" '
           f'fill="{INFO}08" stroke="{INFO}66" stroke-width="1.1" stroke-dasharray="5 4"/>')
d.t(ZX + 16, ZY + 22, "MPLS 구간 (LSR: R4 · R3 · R2 · R1)", 13, INFO, KR, "start", 600)

# Links (orthogonal, drawn BEFORE nodes)
# R6 -> R4, R5 -> R4
d.path("M 112 172 L 144 172 L 144 184 L 188 184", MUTED, 1.3, m="ar")
d.path("M 112 248 L 144 248 L 144 204 L 188 204", MUTED, 1.3, m="ar")

# R4 (p0) -> R3: y=194
d.path("M 288 194 L 436 194", INFO, 1.5, m="info")
d.t(304, 184, "p0", 12, ACC, MONO, "start", 600)
d.t(372, 180, "10(→A)", 12, ACC, MONO, "middle", 600)
d.t(372, 214, "12(→D)", 12, INFO, MONO, "middle", 600)

# R4 (p1) -> R2: down from (240, 220) to y=266 then right to 436
d.path("M 240 220 L 240 266 L 436 266", INFO, 1.5, m="info")
d.t(252, 240, "p1", 12, ACC, MONO, "start", 600)
d.t(344, 254, "8(→A)", 12, ACC, MONO, "middle", 600)

# R3 (p1) -> R1: right from (536, 194) to x=728 then down to 236
d.path("M 536 194 L 728 194 L 728 236", INFO, 1.5, m="info")
d.t(548, 212, "p1", 12, INFO, MONO, "start", 600)
d.t(632, 182, "6(→A)", 12, INFO, MONO, "middle", 600)

# R2 (p0) -> R1: straight y=266
d.path("M 536 266 L 676 266", INFO, 1.5, m="info")
d.t(548, 256, "p0", 12, INFO, MONO, "start", 600)
d.t(612, 286, "6(→A)", 12, INFO, MONO, "middle", 600)

# R3 (p0) -> D: up from (488, 168) to y=144 then right to 920 then down to 164
d.path("M 488 168 L 488 144 L 920 144 L 920 164", OK, 1.5, m="ok")
d.t(500, 160, "p0", 12, OK, MONO, "start", 600)
d.t(636, 134, "9(→D · 다음 홉 출구 LSR 생략)", 13, OK, KR, "middle", 600)

# R1 (p0) -> A: straight y=266 (clear of zone right edge x=784)
d.path("M 776 266 L 872 266", OK, 1.5, m="ok")
d.t(796, 254, "p0", 12, OK, MONO, "start", 600)
d.t(828, 288, "IP(뗌)", 13, OK, KR, "middle", 600)

# Nodes
NODES = [
    ("R6", "일반 IP", 28, 148, 84, 48, MUTED),
    ("R5", "일반 IP", 28, 224, 84, 48, MUTED),
    ("R4", "붙임(push)", 192, 168, 96, 52, ACC),
    ("R3", "교체(swap)", 440, 168, 96, 52, INFO),
    ("R2", "교체(swap)", 440, 240, 96, 52, INFO),
    ("R1", "뗌(pop)", 680, 240, 96, 52, INFO),
    ("D", "목적지", 876, 168, 92, 52, OK),
    ("A", "목적지", 876, 240, 92, 52, OK),
]
for name, role, x, y, w, h, c in NODES:
    d.tone(x, y, w, h, c, 6, "1E" if c is ACC else "14", 1.5 if c is ACC else 1.2)
    d.t(x + w // 2, y + 21, name, 13, c, MONO, "middle", 600)
    d.t(x + w // 2, y + 41, role, 13, INK if c is ACC else MUTED, KR, "middle")

# 4 Forwarding tables (y=328..472)
TABLES = [
    (24, "R4 표 (붙임 · 분기)", [("—", "10", "A", "0"), ("—", "12", "D", "0"), ("—", "8", "A", "1")], ACC),
    (268, "R3 표 (교체)", [("10", "6", "A", "1"), ("12", "9", "D", "0")], INFO),
    (512, "R2 표 (교체)", [("8", "6", "A", "0")], INFO),
    (756, "R1 표 (뗌)", [("6", "—", "A", "0")], INFO),
]
TY, TW, TH = 328, 224, 144
COL_X = [34, 96, 152, 198]
for x, title, rows, c in TABLES:
    d.box(x, TY, TW, TH, PAPER2, f"{c}66", 1.4 if c is ACC else 1.0, 6)
    d.t(x + 14, TY + 24, title, 13, c, KR, "start", 600)
    d.line(x + 14, TY + 34, x + TW - 14, TY + 34, RULE, 0.8)
    for j, head in enumerate(["입 라벨", "출 라벨", "목적지", "포트"]):
        d.t(x + COL_X[j], TY + 56, head, 13, SOFT, KR, "middle", 600)
    for i, row in enumerate(rows):
        y = TY + 82 + i * 24
        for j, v in enumerate(row):
            d.t(x + COL_X[j], y, v, 12, INK if j < 2 else MUTED, MONO, "middle", 600 if j < 2 else 400)

d.legend(496, [("진입·경로 분기 (R4)", ACC), ("MPLS LSR (R3·R2·R1)", INFO), ("목적지 (A · D)", OK), ("일반 IP 라우터", MUTED)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.mpls-labels.svg"
d.save(out)
print("→", out)
