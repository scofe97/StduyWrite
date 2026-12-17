#!/usr/bin/env python3
# 타입 스펙: type-gantt
# 01-05 §3 — TCP 기반 readinessProbe 가 만드는 가짜 Healthy 창과 실제 초기화 검증 probe·Job 의 시간축 비교.
# 본문 근거: 01-05 §3, Kubernetes Probes 공식 문서(tcpSocket), PostgreSQL pg_isready, Redis LOADING, Keycloak /health/ready.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 920
LX = 20
TX = 208
TW = 672  # 60s 기준 10s당 112px (4px 격자)
TOTAL_S = 60


def sx(sec):
    return TX + round(TW * sec / TOTAL_S)


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


LEG = 476
H = LEG + 44  # 520

d = D(
    W,
    H,
    "GITOPS · 01-05 · GANTT",
    "가짜 Healthy 창과 실제 초기화 검증 비교",
    "미들웨어 포트가 10초에 열리지만 유저·스키마·Realm 초기화는 45초에 끝나는 예시 시간축. TCP readinessProbe 는 10초에 Ready 를 반환해 10~45초 가짜 Healthy 창에서 wave 1 앱이 CrashLoop 에 빠지지만, 실제 초기화 검증 probe·Job 은 45초까지 Progressing 을 유지해 앱을 안전하게 기동한다.",
    "초 단위는 원리 설명용 예시입니다. 포트 열림(10s)과 실제 초기화 완료(45s) 사이가 가짜 Healthy 구간입니다.",
)

# 시간축 헤더와 눈금선 (y=116..456)
AXIS_Y = 120
GRID_BOT = 456
d.line(TX, AXIS_Y, TX + TW, AXIS_Y, RULE, 1.0)
for sec in range(0, 61, 10):
    x = sx(sec)
    d.t(x, 112, f"{sec}s", 11, MUTED, MONO, "middle", 600)
    if 0 < sec < 60:
        d.line(x, AXIS_Y, x, GRID_BOT, RULE, 0.7, "3 4")
d.line(TX + TW, AXIS_Y, TX + TW, GRID_BOT, RULE, 0.7, "3 4")

# 핵심 마일스톤 세로선 (10s TCP 열림, 45s 실제 초기화 완료)
X_PORT = sx(10)   # 320
X_INIT = sx(45)   # 712
d.line(X_PORT, AXIS_Y, X_PORT, GRID_BOT, ACC, 1.1, "4 3")
d.line(X_INIT, AXIS_Y, X_INIT, GRID_BOT, OK, 1.1, "4 3")
d.t(X_PORT, 96, "TCP 포트 열림", 12, ACC, KR, "middle", 600)
d.t(X_INIT, 96, "실제 초기화 완료", 12, OK, KR, "middle", 600)

# Zone 1: 위험 경로 (TCP probe / 미검증)
Z1_Y, Z1_H = 132, 180
d.box(LX - 4, Z1_Y, W - 2 * LX + 8, Z1_H, f"{BAD}06", RULE, 0.8, 6)
d.t(LX + 4, Z1_Y + 20, "위험 경로 — TCP probe · 내장 Health 부재", 12, BAD, KR, "start", 600)

# Zone 2: 안전 경로 (실제 초기화 검증)
Z2_Y, Z2_H = 324, 132
d.box(LX - 4, Z2_Y, W - 2 * LX + 8, Z2_H, f"{OK}06", RULE, 0.8, 6)
d.t(LX + 4, Z2_Y + 20, "안전 경로 — 실제 초기화 검증 (SQL · PING · 검증 Job)", 12, OK, KR, "start", 600)


def draw_row_label(y, name, sub, col=INK):
    d.t(LX + 4, y + 14, name, 13, col, fam(name), "start", 600)
    d.t(LX + 4, y + 32, sub, 12, MUTED, fam(sub), "start")


def draw_bar(y, s0, s1, label, col, focal=False):
    x1 = sx(s0) + 2
    x2 = sx(s1) - 2
    bw = x2 - x1
    # 불투명 밑판으로 세로 눈금선 차단
    d.box(x1, y + 4, bw, 30, PAPER, PAPER, 0, 5)
    d.box(x1, y + 4, bw, 30, f"{col}24" if focal else f"{col}16", col, 1.6 if focal else 1.0, 5)
    d.t((x1 + x2) // 2, y + 23, label, 12, col if focal else INK, fam(label), "middle", 600 if focal else 500)


# Zone 1 행 (stride = 48)
R0, R1, R2 = 164, 212, 260
draw_row_label(R0, "미들웨어 Pod", "wave 0 (DB·Redis)")
draw_bar(R0, 0, 10, "포트 열림", INFO)
draw_bar(R0, 10, 45, "유저·스키마·데이터 적재 중", WARN)

draw_row_label(R1, "TCP readiness", "가짜 Healthy", ACC)
draw_bar(R1, 10, 45, "가짜 Healthy 창 · 10s 즉시 Ready", ACC, focal=True)

draw_row_label(R2, "앱 서비스 Pod", "wave 1")
draw_bar(R2, 12, 45, "조기 기동 · 인증·테이블 오류 CrashLoop", BAD)

# Zone 2 행 (stride = 48)
R3, R4 = 356, 404
draw_row_label(R3, "검증 probe·Job", "wave 0~5")
draw_bar(R3, 0, 45, "SQL · PING · Realm 검증 (Progressing)", INFO)
draw_bar(R3, 45, 60, "Healthy 확정", OK)

draw_row_label(R4, "앱 서비스 Pod", "wave 10")
draw_bar(R4, 47, 60, "안전 기동", OK)

d.legend(
    LEG,
    [
        ("기동·검증", INFO),
        ("초기화 중", WARN),
        ("가짜 Healthy", ACC),
        ("조기 실패", BAD),
        ("안전 기동", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-05.false-healthy-gap.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
