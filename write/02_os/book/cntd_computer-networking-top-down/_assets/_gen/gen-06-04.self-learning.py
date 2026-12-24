# 타입 스펙: type-loop — 빈 표에서 시작해 출발지 학습·판정·만료 삭제로 도는 시계 방향 순환.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.4.3 Self-Learning과 Figure 6.23 값
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, BAD, KR, MONO

W, H = 960, 480
d = D(W, H, "SECTION 6.4.3 · SELF-LEARNING",
      "표는 스스로 채워지고 스스로 비워집니다",
      "빈 스위치 표에서 시작해 출발지 MAC 학습, 다음 프레임 판정, aging time 경과 삭제로 이어지는 시계 방향 순환이다.",
      "시계 방향 1→2→3→4가 본문 네 단계와 대응합니다. 리눅스 커널 브리지 기본 aging time은 300초(5분)입니다.")

# 4 stage boxes in clockwise order (TL -> TR -> BR -> BL)
STEPS = [
    ("1", 32, 100, "빈 표에서 시작", ["초기 항목 0건", "관리자 설정 불필요"], INFO),
    ("2", 664, 100, "출발지 MAC 학습", ["출발지 MAC · 포트 · 시각", "포트 이동 시 덮어씀"], OK),
    ("3", 664, 320, "다음 프레임 판정", ["목적지 MAC 조회 근거", "필터링 · 포워딩 수행"], ACC),
    ("4", 32, 320, "만료 시간(aging time)", ["미수신 시 자동 삭제", "예시 60분 · 리눅스 300초"], BAD),
]
SW, SH = 264, 92
for num, x, y, title, lines, c in STEPS:
    d.box(x, y, SW, SH, PAPER2, f"{c}77", 1.3, 6)
    bcx, bcy = x + 22, y + 24
    d.o.append(f'<circle cx="{bcx}" cy="{bcy}" r="12" fill="{c}" stroke="none"/>')
    d.t(bcx, bcy + 4, num, 11, PAPER, MONO, "middle", 600)
    d.t(x + 42, y + 28, title, 13, c, KR, "start", 600)
    for j, line in enumerate(lines):
        d.t(x + 16, y + 54 + j * 22, line, 13, MUTED, KR, "start")

# Central switch table (exact coordinates: x=328..632, y=176..332)
TX, TY, TW, TH = 328, 176, 304, 156
d.box(TX, TY, TW, TH, PAPER, ACC, 1.4, 7)
d.t(TX + TW // 2, TY + 24, "스위치 표 (학습 · 만료 상태)", 13, ACC, KR, "middle", 600)
d.line(TX + 16, TY + 34, TX + TW - 16, TY + 34, RULE, 0.8)
d.t(TX + 16, TY + 54, "MAC 주소", 13, SOFT, KR, "start")
d.t(TX + 204, TY + 54, "포트", 13, SOFT, KR, "middle")
d.t(TX + TW - 16, TY + 54, "시각", 13, SOFT, KR, "end")
for i, (mac, itf, tm, c) in enumerate([
    ("02-12-23-34-45-56", "2", "9:39", OK),
    ("62-FE-F7-11-89-A3", "1", "9:32", BAD),
    ("7C-BA-B2-B4-91-10", "3", "9:36", MUTED),
]):
    y = TY + 78 + i * 22
    d.t(TX + 16, y, mac, 12, c, MONO, "start", 600 if c in (OK, BAD) else 400)
    d.t(TX + 204, y, itf, 12, c, MONO, "middle")
    d.t(TX + TW - 16, y, tm, 12, c, MONO, "end")
d.t(TX + TW // 2, TY + TH - 10, "62-FE… 9:32 기록 · 10:32 만료 삭제", 12, MUTED, KR)

# Outer clockwise cycle arrows (exact border contact)
# 1 -> 2 (top horizontal)
d.path("M 296 144 L 660 144", INFO, 1.4, m="info")
d.t(480, 132, "첫 프레임 도착", 13, INFO, KR, "middle", 600)
# 2 -> 3 (right vertical)
d.path("M 824 192 L 824 316", OK, 1.4, m="ok")
d.t(840, 260, "표 갱신 완료", 13, OK, KR, "start", 600)
# 3 -> 4 (bottom horizontal)
d.path("M 664 368 L 300 368", ACC, 1.4, m="acc")
d.t(480, 392, "유휴 시간 경과", 13, ACC, KR, "middle", 600)
# 4 -> 1 (left vertical)
d.path("M 136 320 L 136 196", BAD, 1.4, m="bad")
d.t(120, 250, "해당 행만 삭제", 13, BAD, KR, "end", 600)
d.t(120, 270, "(전체 비움 아님)", 12, MUTED, KR, "end")

# Direct border-touching orthogonal table connectors (ZERO 24px gap!)
# Step 1 bottom (248, 192) -> Table left (324, 224)
d.path("M 248 192 L 248 224 L 324 224", INFO, 1.3, m="info")
# Step 2 bottom (712, 192) -> Table right (636, 224)
d.path("M 712 192 L 712 224 L 636 224", OK, 1.3, m="ok")
# Table right (632, 288) -> Step 3 top (712, 316)
d.path("M 632 288 L 712 288 L 712 316", ACC, 1.3, m="acc")
# Step 4 top (248, 320) -> Table left (324, 288)
d.path("M 248 320 L 248 288 L 324 288", BAD, 1.3, m="bad")

d.legend(432, [("빈 표 시작 (1)", INFO), ("출발지 학습 (2)", OK), ("표 조회·판정 (3)", ACC), ("만료 삭제 (4)", BAD)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.self-learning.svg"
d.save(out)
print("→", out)
