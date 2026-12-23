# 05-01 §3 Flagger 가 옮긴 카나리 가중치의 시간 추이 — 책 5.3.1 의 kubectl get canary -w 출력 11행.
# 본문 근거: 05-01 §3 카나리 진행 감시와 승격.
# 값 근거: ch05 §5.3.1 kubectl get canary catalog-release -w 출력 11행 (22:50:16 ~ 23:04:41, 0→10→20→30→40→50→0).
# 타입 스펙: type-line — 시간에 따른 계단 추이(step-after). 점 11개(≤12), 시간축은 실제 타임스탬프 간격 그대로, y 축은 0 포함.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, ACC, INFO, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += round(w) + 48


W, H = 1000, 624
d = D13(
    W, H, "ISTIO IN ACTION · 05-01 §3",
    "Flagger가 옮긴 카나리 가중치의 시간 추이",
    "2021-01-20 22:50:16 부터 23:04:41 까지 kubectl get canary catalog-release -w 가 찍은 11개 행. y 값은 kubectl 이 표시한 canary 가중치(%)이며 Promoting 의 0 은 책 2021 출력(v1.6.1 기준)의 표시 초기화 값이고 실제 라우팅은 Finalising 부터 전체가 새 버전으로 넘어간다.",
    "45초마다 10%씩 계단으로 오르고, Promoting 의 0 은 표시 초기화 값이다",
)

rows = [
    ("22:50:16", "Initializing", 0),
    ("22:51:11", "Initialized", 0),
    ("22:58:41", "Progressing", 0),
    ("22:59:26", "Progressing", 10),
    ("23:00:11", "Progressing", 20),
    ("23:00:56", "Progressing", 30),
    ("23:01:41", "Progressing", 40),
    ("23:02:26", "Progressing", 50),
    ("23:03:11", "Promoting", 0),
    ("23:03:56", "Finalising", 0),
    ("23:04:41", "Succeeded", 0),
]


def sec(t):
    h, m, s = map(int, t.split(":"))
    return h * 3600 + m * 60 + s


t0, t1 = sec(rows[0][0]), sec(rows[-1][0])
PL, PR, PT, PB = 76, 944, 116, 476   # PB - PT = 360 -> 10% 당 정확히 60px (116, 176, 236, 296, 356, 416, 476)
GAP_W = 84
ga, gb = sec(rows[1][0]), sec(rows[2][0])
K = (PR - PL - GAP_W) / ((t1 - t0) - (gb - ga))


def X(t):
    s = sec(t)
    if s <= ga:
        return PL + (s - t0) * K
    if s >= gb:
        return PL + (ga - t0) * K + GAP_W + (s - gb) * K
    return PL + (ga - t0) * K + (s - ga) / (gb - ga) * GAP_W


def Yv(v):
    return PB - v / 60 * (PB - PT)


# 그리드 0..60 step 10 (11px MUTED MONO -> soft-small 해소)
for v in range(0, 61, 10):
    d.line(PL, Yv(v), PR, Yv(v), RULE, 0.8 if v else 1.0)
    d.t(PL - 10, Yv(v) + 4, f"{v}%", 11, MUTED, MONO, "end")
d.t(12, PT - 16, "표시 canary 가중치 (%)", 13, MUTED, KR, "start")

# 시간 눈금 — 11px MONO, 짝/홀 2행 교대
for t, st, v in rows:
    d.line(X(t), PB, X(t), PB + 6, RULE, 0.8)
for i, (t, st, v) in enumerate(rows):
    d.t(X(t), PB + 20 if i % 2 == 0 else PB + 38, t, 11, MUTED, MONO)

# 계단선 (step-after): 0..7 진행 구간(ACC 실선) + 7..10 승격·종료 표시 0 구간(INFO 점선)
prog_pts = []
for i in range(0, 8):
    x0, y0 = X(rows[i][0]), Yv(rows[i][2])
    prog_pts.append((x0, y0))
    if i < 7:
        x1 = X(rows[i + 1][0])
        prog_pts.append((x1, y0))
# 23:02:26(50%) ~ 23:03:11(Promoting 진입 직전)까지 50% 유지
x_prom = X(rows[8][0])
prog_pts.append((x_prom, Yv(50)))

area_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in prog_pts)
d.o.append(f'<polygon points="{area_pts} {x_prom:.1f},{PB} {X(rows[0][0]):.1f},{PB}" fill="{ACC}" opacity="0.08"/>')
d.o.append(f'<polyline points="{area_pts}" fill="none" stroke="{ACC}" stroke-width="2.0" stroke-linejoin="miter"/>')

# 50% -> 0% 표시 전환 점선 (INFO): 23:03:11 수직 하강 + Promoting..Succeeded 0% 유지
drop_d = f"M {x_prom:.1f} {Yv(50):.1f} V {Yv(0):.1f} H {X(rows[10][0]):.1f}"
d.path(drop_d, INFO, 1.8, dash="5 4")

# 점 마커 (진행 구간 ACC, 승격 이후 INFO)
for i, (t, st, v) in enumerate(rows):
    col = ACC if i <= 7 else INFO
    d.o.append(f'<circle cx="{X(t):.1f}" cy="{Yv(v):.1f}" r="4.5" fill="{col}"/>')

# 상태 라벨 — 모두 10%(y=416) 아래 구간(432..464)에 배치해 그리드선 비접촉
d.t(X(rows[0][0]), 442, "Initializing", 11, MUTED, MONO, "start", 600)
d.line(X(rows[0][0]), PB - 7, X(rows[0][0]), 448, SOFT, 0.8)

d.t(X(rows[1][0]) - 2, 460, "Initialized", 11, MUTED, MONO, "middle", 600)

d.t(X(rows[2][0]), 442, "Progressing", 11, INK, MONO, "middle", 600)
d.line(X(rows[2][0]), PB - 7, X(rows[2][0]), 448, SOFT, 0.8)

d.t(X(rows[8][0]) + 8, 464, "Promoting", 11, INFO, MONO, "start", 600)
d.t(X(rows[9][0]) + 8, 448, "Finalising", 11, INFO, MONO, "start", 600)
d.t(X(rows[10][0]) - 6, 432, "Succeeded", 11, INK, MONO, "end", 600)
for r, ty in ((8, 460), (9, 444), (10, 428)):
    d.line(X(rows[r][0]), PB - 7, X(rows[r][0]), ty, SOFT, 0.8)

# 축 생략 표지와 가까운 위치의 대기 주석 — 20%(356)와 10%(416) 사이에 배치해 그리드선 비접촉
gx = (X(rows[1][0]) + X(rows[2][0])) / 2
d.line(gx - 7, PB + 7, gx - 1, PB - 7, INK, 1.3)
d.line(gx + 1, PB + 7, gx + 7, PB - 7, INK, 1.3)
d.line(gx, PB - 12, gx, 412, SOFT, 0.8, "2 3")
d.t(gx, 382, "v2 배포 대기", 13, MUTED, KR, "middle", 600)
d.t(gx, 404, "7분 30초 (축 생략)", 13, MUTED, KR, "middle")

# 승격 시작 및 Promoting 0 해설 주석 — 그리드선(176, 236, 296) 사이 공간에 배치 + 우측 988 이하 유지
d.t(X(rows[7][0]) - 8, 154, "maxWeight 50 → 승격 시작", 13, ACC, KR, "end", 600)

NX = x_prom + 14
d.t(NX, 200, "Promoting 0 = 표시값", 13, INFO, KR, "start", 600)
d.t(NX, 224, "Finalising 부터 전체 새 버전", 13, MUTED, KR, "start")
d.t(NX, 266, "(책 2021 출력 기준)", 13, MUTED, KR, "start")

LGY = 564
d.legend(LGY, [
    ("kubectl 이 표시한 canary 가중치", ACC),
    ("승격 단계 표시 초기화 0 (롤백 아님)", INFO),
])
assert LGY + 24 + 16 <= H, (LGY, H)
d.save(os.path.join(ASSETS, "05-01.flagger-weight.svg"))
