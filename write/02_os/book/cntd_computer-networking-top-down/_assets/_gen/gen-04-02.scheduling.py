# 04-02 §6 — 패킷 스케줄링 세 규율(FIFO · 비선점 우선순위 · 일 보존 라운드 로빈) 비교.
# 패킷 1~5 도착 시각: 1(t=0, H·C1), 2(t=1, L·C1), 3(t=2, L·C2), 4(t=4, H·C1), 5(t=14, L·C2). 전송 시간 = 3단위.
# 패킷 4를 t=4 도착으로 두어 우선순위에서 t=3에 2가 먼저 시작하고 t=4 도착 4가 비선점으로 대기(t=6 전송, 3 앞지름)하며,
# 세 규율의 전송 순서가 FIFO(1·2·3·4·5), 우선순위(1·2·4·3·5), RR(1·3·2·4·5)로 모두 갈린다.
# 타입 스펙: type-gantt — 왼쪽 규율 열 + 공유 시간 축(0..18) + 패킷별 전송 구간 막대.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, WARN, INFO, PAPER2, RULE, KR, MONO

W, H = 1000, 616
TX0, TX1, TMAX = 196, 952, 18   # 폭 756px → 1단위 = 42px
ROWS = [("도착 (등급·클래스)", 152), ("FIFO", 244), ("우선순위 (비선점)", 332), ("라운드 로빈", 420)]

d = D(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §6",
      "규율만 바꾸면 나가는 순서가 달라집니다",
      "같은 도착 시각(1:t=0, 2:t=1, 3:t=2, 4:t=4, 5:t=14)과 전송 시간 3단위 조건에서 "
      "FIFO(1-2-3-4-5), 비선점 우선순위(1-2-4-3-5), 일 보존 라운드 로빈(1-3-2-4-5)의 전송 구간을 비교한다.",
      "전송 시간 3단위 · 도착 1(t=0)·2(t=1)·3(t=2)·4(t=4)·5(t=14) · H=높음, L=낮음, C1/C2=클래스")


def xp(t):
    return TX0 + t / TMAX * (TX1 - TX0)


# 시간 눈금 격자 (0..18, 간격 3)
for g in range(0, TMAX + 1, 3):
    x = xp(g)
    d.line(x, 132, x, 476, RULE, 0.7)
    d.t(x, 122, f"t={g}", 12, MUTED, MONO)
d.line(TX0, 132, TX1, 132, RULE, 1.0)

# 패킷 4 도착 시각 t=4 수직 점선 (도착 라벨 아래부터 우선순위 막대 윗변까지 — 글자·막대 관통 방지)
d.line(xp(4), 226, xp(4), 338, ACC, 1.1, "4 4")

for name, y in ROWS:
    d.t(16, y + 26, name, 13, INK, KR, "start", 600)

# 도착 화살표 + 패킷 번호 + 등급/클래스 태그 (1:t=0, 2:t=1, 3:t=2, 4:t=4, 5:t=14)
ARRIVE = [
    (0, "1", "H·C1"),
    (1, "2", "L·C1"),
    (2, "3", "L·C2"),
    (4, "4", "H·C1"),
    (14, "5", "L·C2"),
]
for t, lab, tag in ARRIVE:
    x = xp(t)
    c = ACC if lab == "4" else MUTED
    mk = "acc" if lab == "4" else "ar"
    d.path(f"M {x} {ROWS[0][1] + 34} L {x} {ROWS[0][1] + 6}", c, 1.4, m=mk)
    d.t(x, ROWS[0][1] + 50, lab, 13, ACC if lab == "4" else INK, MONO, "middle", 600)
    d.t(x, ROWS[0][1] + 66, tag, 11, ACC if lab == "4" else SOFT, MONO, "middle")


def bar(row_y, s, lab, c, tone=False, focal=False):
    x, w = xp(s), xp(3) - xp(0)
    if focal:
        d.tone(x + 2, row_y + 6, w - 4, 30, c, 4, "18", 1.5)
    elif tone:
        d.tone(x + 2, row_y + 6, w - 4, 30, c, 4, "14", 1.1)
    else:
        d.box(x + 2, row_y + 6, w - 4, 30, PAPER2, c, 1.0, 4)
    d.t(x + w / 2, row_y + 26, lab, 13, c if (tone or focal) else INK, MONO, "middle", 600)


# FIFO: 1[0,3) 2[3,6) 3[6,9) 4[9,12) 유휴[12,14) 5[14,17)
for s, lab in [(0, "1"), (3, "2"), (6, "3"), (9, "4"), (14, "5")]:
    bar(ROWS[1][1], s, lab, MUTED)
d.t((xp(12) + xp(14)) / 2, ROWS[1][1] + 26, "유휴 구간", 13, SOFT, KR)

# 우선순위 (비선점): 1[0,3) 2[3,6) 4[6,9) 3[9,12) 5[14,17)
# t=3에 높은 등급 큐가 비어 2(L)가 시작, t=4에 4(H)가 도착해도 2 종료(t=6)까지 대기한 뒤 3(L)보다 먼저 전송
for s, lab, c, tone, focal in [
    (0, "1 (H)", WARN, True, False),
    (3, "2 (L)", MUTED, False, False),
    (6, "4 (H)", ACC, False, True),
    (9, "3 (L)", MUTED, False, False),
    (14, "5 (L)", MUTED, False, False),
]:
    bar(ROWS[2][1], s, lab, c, tone=tone, focal=focal)
d.t(xp(4) + 8, ROWS[2][1] - 6, "t=4 도착 4(H) 비선점 대기 · t=6 우선 전송", 13, ACC, KR, "start", 600)

# 일 보존 라운드 로빈: 1[0,3) 3[3,6) 2[6,9) 4[9,12) 5[14,17)
for s, lab, c1 in [(0, "1 (C1)", True), (3, "3 (C2)", False), (6, "2 (C1)", True), (9, "4 (C1)", True), (14, "5 (C2)", False)]:
    bar(ROWS[3][1], s, lab, INFO if c1 else OK, tone=True)
d.t(xp(9), ROWS[3][1] + 54, "t=9 C2 비어 일 보존으로 C1(4) 즉시 전송", 13, SOFT, KR, "middle")

d.t(20, 514, "FIFO: 1·2·3·4·5 · 우선순위: 1·2·4·3·5 (낮은 등급 기아 위험) · RR: 1·3·2·4·5 (C1↔C2 교대)",
    13, MUTED, KR, "start")
d.t(20, 540, "공통: [12, 14) 유휴 구간은 보낼 패킷이 없어 발생 · 일 보존 규율 충족",
    13, SOFT, KR, "start")

d.legend(H - 44, [("비선점 대기 후 전송 (H)", ACC), ("높은 등급 (H)", WARN), ("클래스 1 (C1)", INFO), ("클래스 2 (C2)", OK)])
d.save("04-02.scheduling.svg")
