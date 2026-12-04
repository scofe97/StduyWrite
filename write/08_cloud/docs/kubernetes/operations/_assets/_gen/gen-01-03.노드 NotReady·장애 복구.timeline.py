# 타입 스펙: type-timeline
# 노드 NotReady·장애 복구 — kubelet 중지 실측(장애 A) 타임라인
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 500
X0, X1 = 170, 900          # 시간축 0초 ~ 380초
T_MAX = 380
def X(t):
    return X0 + (X1 - X0) * t / T_MAX

d = D(W, H, "KUBERNETES · OPERATIONS",
      "kubelet 중지 뒤 NotReady 와 파드 축출 타임라인",
      "마지막 lease 갱신 뒤 50초에 taint 가 붙고, toleration 이 끝나면 축출되며, StatefulSet 파드는 kubelet 이 돌아온 뒤에야 다시 만들어집니다",
      lead="장애 A 실측: 시험 파드 toleration 30초, 다른 파드는 기본 300초")

# 시간축
AX_Y = 120
d.line(X0, AX_Y, X1, AX_Y, MUTED, 1.0)
for t in range(0, T_MAX + 1, 60):
    d.line(X(t), AX_Y - 4, X(t), AX_Y + 4, MUTED, 1.0)
    d.t(X(t), AX_Y - 10, f"{t}s", 11, MUTED, MONO)
d.t(24, AX_Y + 4, "마지막 lease 갱신 기준", 11, SOFT, KR, "start")

# 사건 세로선
EVENTS = [
    (0,   "kubelet 중지", MUTED),
    (50,  "NotReady·taint", BAD),
    (86,  "30초 축출", WARN),
    (175, "kubelet 재시작", OK),
    (357, "기본 300초 축출", SOFT),
]
ROW_TOP, ROW_BOT = 150, 400
for i, (t, lab, c) in enumerate(EVENTS):
    dash = "4 4" if t == 357 else None
    d.line(X(t), ROW_TOP - 8, X(t), ROW_BOT, c, 1.1, dash)
    d.chip(X(t), ROW_BOT + 22 + (i % 2) * 26, lab, c)

# 레인
ROWS = [
    ("노드 Ready", 170),
    ("web (Deployment)", 245),
    ("db-0 (StatefulSet)", 320),
]
for name, y in ROWS:
    d.t(24, y + 22, name, 12, INK, KR, "start", 600)

def seg(t1, t2, y, c, txt, op="22"):
    d.box(X(t1), y, X(t2) - X(t1), 36, PAPER, PAPER, 0.1, 4)
    d.tone(X(t1), y, X(t2) - X(t1), 36, c, 4, op, 1.1)
    if txt:
        d.t((X(t1) + X(t2)) / 2, y + 23, txt, 11, c, KR)

y = ROWS[0][1]
seg(0, 50, y, OK, "True")
seg(50, 175, y, BAD, "Unknown · unreachable taint")
seg(175, T_MAX, y, OK, "True · taint 제거")

y = ROWS[1][1]
seg(0, 86, y, OK, "node-1 에서 Running")
seg(86, T_MAX, y, INFO, "다른 노드에 새 파드 2개 Running")

y = ROWS[2][1]
seg(0, 86, y, OK, "Running")
seg(86, 175, y, WARN, "삭제 표시만, 새 파드 없음")
seg(182, T_MAX, y, INFO, "새 db-0 Running")

d.legend(462, [
    ("정상", OK),
    ("장애 판정", BAD),
    ("축출 대기", WARN),
    ("새로 뜬 파드", INFO),
])

d.save("01-03.노드 NotReady·장애 복구.timeline.svg")
