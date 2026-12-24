# 04-02 §5 — 버퍼블로트 시간 추이. 상단 Gantt(패킷 전송·첫 ACK·새 유입)와 하단 독립 y축(0~25) 큐 길이 밴드를 분리한다.
# 가정: 윈도 25개 고정(t=0 버스트) · 전송 20 ms/패킷 · 기준 RTT 400 ms(BDP 20개) → t=400 ms 첫 ACK 이후 큐 5개(+100 ms) 고정.
# 타입 스펙: type-gantt — 왼쪽 라벨 열 + 공유 시간 축 + 상단 구간 막대 + 하단 독립 y축 상태 밴드.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, PAPER, PAPER2, RULE, KR, MONO

W, H = 1000, 620
LX, TX0, TX1 = 20, 224, 944   # 시간 축 폭 720px → 80 ms = 120px, 1 ms = 1.5px
TMAX = 480

d = D(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §5",
      "첫 ACK 이후 큐가 5개에서 멈춥니다",
      "고정 윈도 25개 조건에서 t=0에 패킷 25개가 버스트로 들어온 뒤 20 ms마다 하나씩 전송되어 t=400 ms에 5개가 남는다. "
      "그 시각 첫 ACK가 도착하면서 나간 만큼 새 패킷이 유입되어 큐 5개와 +100 ms 지연이 고정된다.",
      "가정: 윈도 25개 고정 · 전송 20 ms/패킷 · 기준 RTT 400 ms · 손실 0건")


def xp(t):
    return TX0 + t / TMAX * (TX1 - TX0)


# ── 밴드 1: 시간 구간 막대 (y = 112..276) ──
Y0, ROW_H, BAR_H = 144, 42, 24
for g in range(0, TMAX + 1, 80):
    x = xp(g)
    d.line(x, 132, x, Y0 + 3 * ROW_H, RULE, 0.7)
    d.t(x, 122, f"{g} ms", 12, MUTED, MONO)
d.line(TX0, 132, TX1, 132, RULE, 1.0)

ROWS = [
    ("패킷 1~20 전송", 0, 400, MUTED, False, "20 ms × 20개 완료"),
    ("첫 ACK 도착", 400, 420, OK, False, "패킷 21 전송 시작"),
    ("ACK 유입 패킷", 400, 480, ACC, True, "20 ms마다 1개 유입"),
]
for i, (name, s, e, c, focal, note) in enumerate(ROWS):
    y = Y0 + i * ROW_H
    d.t(LX, y + 25, name, 13, INK, KR, "start", 600)
    x0, x1 = xp(s), xp(e)
    if focal:
        d.tone(x0, y + 8, max(x1 - x0, 16), BAR_H, c, 4, "18", 1.5)
    elif c == OK:
        d.tone(x0, y + 8, max(x1 - x0, 16), BAR_H, c, 4, "20", 1.2)
    else:
        d.box(x0, y + 8, x1 - x0, BAR_H, PAPER2, c, 1.0, 4)
    if i == 0:
        d.t((x0 + x1) / 2, y + 25, note, 13, INK, KR, "middle")
    else:
        d.t(x0 - 14, y + 25, note, 13, c, KR, "end", 600 if focal else 400)

# ── 밴드 2: 독립 y축 큐 길이 그래프 (y = 304..488, 밴드 1과 34px 분리) ──
QT, QB = 324, 464   # 높이 140px → 25개 = 140px (5.6 px/개)


def qy(q):
    return QB - q * (QB - QT) / 25.0


d.t(LX, 386, "큐 길이", 13, INK, KR, "start", 600)
d.t(LX, 408, "(0~25개)", 13, SOFT, KR, "start")

# 수평 격자 & 독립 y축 눈금
for qv in (0, 5, 10, 15, 20, 25):
    y = qy(qv)
    d.line(TX0, y, TX1, y, RULE, 0.7 if qv else 1.0, "2 5" if qv else None)
    d.t(TX0 - 12, y + 4, str(qv), 12, ACC if qv == 5 else MUTED, MONO, "end", 600 if qv == 5 else 400)

# 수직 시간 눈금 (밴드 2)
for g in range(0, TMAX + 1, 80):
    x = xp(g)
    d.line(x, QT, x, QB, RULE, 0.7)
    d.t(x, QB + 20, f"{g} ms", 12, MUTED, MONO)

# 첫 ACK 수직선 (t=400 ms, 밴드 1과 밴드 2로 나눠 라벨 관통 방지)
X_ACK = xp(400)
d.line(X_ACK, 132, X_ACK, Y0 + 3 * ROW_H, OK, 1.3, "4 4")
d.line(X_ACK, 316, X_ACK, QB, OK, 1.3, "4 4")
d.t(X_ACK, 304, "첫 ACK (400 ms)", 13, OK, KR, "middle", 600)

# 큐 길이 추이 꺾은선 (감소 구간 MUTED + 고정 구간 ACC)
DECAY = [(0, 25), (80, 21), (160, 17), (240, 13), (320, 9), (400, 5)]
HOLD = [(400, 5), (480, 5)]
p_dec = " ".join(f"{xp(t):.1f},{qy(q):.1f}" for t, q in DECAY)
p_hld = " ".join(f"{xp(t):.1f},{qy(q):.1f}" for t, q in HOLD)
d.o.append(f'<polyline points="{p_dec}" fill="none" stroke="{MUTED}" stroke-width="1.8" stroke-linejoin="round"/>')
d.o.append(f'<polyline points="{p_hld}" fill="none" stroke="{ACC}" stroke-width="2.4" stroke-linejoin="round"/>')

PTS_LAB = [
    (0,   25,  10, -10, "start"),
    (80,  21,  10,  -4, "start"),
    (160, 17,  10,  -1, "start"),
    (240, 13, -10,  11, "end"),
    (320,  9, -10,  14, "end"),
    (400,  5,  10, -10, "start"),
    (480,  5, -10, -10, "end"),
]
for t, q, dx, dy, anc in PTS_LAB:
    c = ACC if t >= 400 else MUTED
    cx, cy = xp(t), qy(q)
    d.o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{c}"/>')
    d.t(cx + dx, cy + dy, str(q), 12, c, MONO, anc, 600 if t >= 400 else 400)

d.t(xp(440), qy(5) + 20, "5개 고정", 13, ACC, KR, "middle", 600)

# 하단 요약 띠
d.tone(224, 504, 720, 44, ACC, 6, "14", 1.3)
d.t(584, 531, "고정 윈도 25 기준: 큐 5개 = +100 ms 상시 지연 · 관측 RTT 500 ms (기준 400 + 큐 100)",
    13, ACC, KR, "middle", 600)

d.legend(H - 44, [("ACK 유입 · 큐 5개 고정", ACC), ("첫 ACK 시점 (t=400 ms)", OK), ("초기 버스트 소진", MUTED)])
d.save("04-02.bufferbloat.svg")
