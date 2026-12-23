# 04-02.connection-bias — Pod X 교체 직후 장수 연결이 살아남은 Pod Y 로 쏠리는 과정
# 본문 요구: "1단은 Pod X 와 Y 가 연결을 50 씩 … 2단에서 X 하나만 Z 로 교체되고 그 50 이 끊깁니다 … 남은 둘로 기댓값 25 씩 …
#           Y 가 쥐고 있던 파란 막대 50 은 규칙을 다시 지나지 않습니다 … 3단(X 교체 직후)에서 Y 는 75, Z 는 25"
# 타입 스펙: type-bar — 가로 막대, 길이 = 연결 수(1 연결 = 6px, 0 기준). 같은 막대를 세 단에 다시 그려
#           어느 몫이 규칙을 지나고 어느 몫이 안 지나는지를 막대 조각으로 보인다(stacked 변형).
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, PAPER2, KR, MONO

W, H = 1000, 568
d = D(W, H, "iptables MODE · WHY LONG-LIVED CONNECTIONS SKEW",
      "확률은 새 연결에만 걸린다",
      "기존 연결은 확률 규칙을 다시 지나지 않으므로 살아남은 Pod Y 에 그대로 남고, Pod X 교체로 끊겨 재접속한 50 만 "
      "확률 규칙을 지나 기댓값 25 씩 Y 와 Z 로 나뉜다. 그래서 X 교체 직후에는 Y 75 대 Z 25 가 된다.",
      lead="막대 길이 = 연결 수 · 기댓값은 반반인데 X 교체 직후 3 대 1")

PX0, UNIT, BARH = 256, 6, 24        # 막대 시작 x, 1 연결 폭, 막대 높이
STAGE_X = 28
POD_X = 236                         # Pod 이름 오른쪽 정렬 x


def bar(y, n, c, x0=PX0, dash=None, op="22"):
    w = n * UNIT
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    d.o.append(f'<rect x="{x0}" y="{y}" width="{w}" height="{BARH}" rx="3" fill="{c}{op}" stroke="{c}" stroke-width="1.1"{ds}/>')
    return x0 + w


def stage(y0, title, c):
    d.t(STAGE_X, y0 + 30, title, 13, c, KR, "start", 600)


# 1단 — 교체 전
Y1 = 104
stage(Y1, "1 · 교체 전", MUTED)
for i, pod in enumerate(["Pod X", "Pod Y"]):
    y = Y1 + 16 + i * 36
    d.t(POD_X, y + 17, pod, 12, MUTED, MONO, "end")
    e = bar(y, 50, INFO)
    d.t(e + 12, y + 17, "50", 12, INFO, MONO, "start", 600)
d.line(28, 196, 972, 196, RULE, 0.8)

# 2단 — Pod X 교체
Y2 = 208
stage(Y2, "2 · Pod X 교체", MUTED)
yx = Y2 + 16
d.t(POD_X, yx + 17, "Pod X", 12, BAD, MONO, "end")
bar(yx, 50, BAD, dash="5 4", op="0A")
d.t(PX0 + 25 * UNIT, yx + 17, "종료 · 50 끊김", 13, BAD, KR, "middle", 600)
yy = Y2 + 52
d.t(POD_X, yy + 17, "Pod Y", 12, MUTED, MONO, "end")
e = bar(yy, 50, INFO)
d.t(e + 12, yy + 17, "50 · 규칙 안 지남", 13, INFO, KR, "start", 600)

# 확률 규칙 — 끊긴 50 만 지난다
RX, RY, RW, RH = 256, 312, 464, 44
d.box(RX, RY, RW, RH, PAPER2, WARN, 1.2, 6)
d.t(RX + 18, RY + 27, "KUBE-SVC 확률 규칙", 13, WARN, KR, "start", 600)
d.t(RX + RW - 18, RY + 27, "재접속(기댓값) 25 · 25", 13, MUTED, KR, "end")

# 끊긴 막대 오른쪽 끝에서 나와 Pod Y 막대를 비껴 규칙 상자 오른쪽 변으로
XJ = 768
d.arrow([(PX0 + 50 * UNIT + 8, yx + BARH // 2), (XJ, yx + BARH // 2), (XJ, RY + RH // 2), (RX + RW + 8, RY + RH // 2)],
        BAD, "bad", 1.3, "5 4")
d.line(28, 380, 972, 380, RULE, 0.8)

# 3단 — X 교체 직후 (Pod Z 가 X 자리(위), Pod Y 는 제자리(아래) → 두 노란 화살표가 교차 없이 직하강)
Y3 = 392
stage(Y3, "3 · X 교체 직후", MUTED)
yz = Y3 + 16
d.t(POD_X, yz + 17, "Pod Z", 12, MUTED, MONO, "end")
ez = bar(yz, 25, WARN)
d.t(ez + 12, yz + 17, "25 · 새 연결(기댓값)", 13, WARN, KR, "start", 600)

yy3 = Y3 + 64
d.t(POD_X, yy3 + 17, "Pod Y", 12, ACC, MONO, "end")
e1 = bar(yy3, 50, INFO)
e2 = bar(yy3, 25, WARN, x0=e1)
d.o.append(f'<rect x="{PX0-4}" y="{yy3-4}" width="{e2-PX0+8}" height="{BARH+8}" rx="5" fill="none" stroke="{ACC}" stroke-width="1.4"/>')
d.t(e2 + 14, yy3 + 17, "75 · 기존 50 + 새 25", 13, ACC, KR, "start", 600)

# 노란 분기 화살표 둘: 규칙 상자 → Pod Z(25) 및 규칙 상자 → Pod Y(+25)
d.arrow([(PX0 + 12 * UNIT, RY + RH + 4), (PX0 + 12 * UNIT, yz - 8)], WARN, "warn", 1.4)
d.arrow([(e1 + 12 * UNIT, RY + RH + 4), (e1 + 12 * UNIT, yy3 - 10)], WARN, "warn", 1.4)

d.legend(512, [("규칙을 안 지나는 기존 연결", INFO), ("규칙을 지나는 새 연결", WARN), ("끊긴 연결", BAD), ("쏠린 결과", ACC)])
d.save("04-02.connection-bias.svg")
print("ok connection-bias")
