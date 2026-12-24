# 타입 스펙: type-swimlane — IPv6 세상과 IPv4 터널이라는 두 레인을 오가는 하나의 흐름.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.3.4 Figure 4.27 (터널링) · RFC 2473 · RFC 4213
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, KR, MONO

W, H = 960, 668
d = D(W, H, "IPV4-TO-IPV6 TRANSITION · TUNNELING",
      "IPv6 를 IPv4 안에 넣어 건너보냅니다",
      "IPv6 노드 둘 사이에 IPv4 라우터가 끼어 있을 때 IPv6 데이터그램을 IPv4 데이터그램의 적재량 자리에 넣어 나르는 터널링. B→C→D→E 구간에 1~4 단계 배지를 붙이고, 아래 세 줄에 구간별 데이터그램 구성을 나란히 보였다.",
      "터널 안 라우터는 자기가 IPv4 데이터그램 하나를 나른다고만 압니다")

NH = 56
TOP = 132
MID = 252

d.t(28, 114, "IPv6 를 아는 구간", 13, MUTED, KR, "start", 600)


def node(x, y, w, name, sub, hot=False):
    c = ACC if hot else RULE
    d.box(x, y, w, NH, PAPER2, c, 1.4 if hot else 1.0, 7)
    d.t(x + w / 2, y + 24, name, 14, ACC if hot else INK, MONO, "middle", 600)
    d.t(x + w / 2, y + 44, sub, 12, MUTED, KR)


def step_badge(cx, cy, n, c=ACC):
    d.box(cx - 10, cy - 10, 20, 20, PAPER, c, 1.2, 9)
    d.t(cx, cy + 4, str(n), 12, c, MONO, "middle", 600)


# 터널 컨테이너 (노드가 위에 그려지도록 먼저 배치)
d.o.append(f'<rect x="334" y="102" width="286" height="224" rx="10" '
           f'fill="{INK}05" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="5 5"/>')
d.t(477, 126, "IPv4 터널 구간 (속은 모름)", 13, MUTED, KR, "middle", 600)

node(28, TOP, 126, "A", "IPv6 호스트")
node(186, TOP, 128, "B", "터널 입구", hot=True)
node(350, MID, 116, "C", "IPv4 라우터")
node(488, MID, 116, "D", "IPv4 라우터")
node(642, TOP, 128, "E", "터널 출구", hot=True)
node(804, TOP, 126, "F", "IPv6 호스트")

# 연결 화살표
d.arrow([(154, TOP + 28), (182, TOP + 28)], MUTED, "ar", 1.5)
d.arrow([(314, TOP + 28), (332, TOP + 28), (332, MID + 28), (346, MID + 28)], ACC, "acc", 1.6)
d.arrow([(466, MID + 28), (484, MID + 28)], MUTED, "ar", 1.5)
d.arrow([(604, MID + 28), (622, MID + 28), (622, TOP + 28), (638, TOP + 28)], ACC, "acc", 1.6)
d.arrow([(770, TOP + 28), (800, TOP + 28)], MUTED, "ar", 1.5)

# 1~4 단계 배지 (본문 §2 1~4 목록과 1:1)
step_badge(250, TOP + NH + 22, 1, ACC)
d.t(250, TOP + NH + 46, "적재량에 감쌈", 12, ACC, KR)

step_badge(368, TOP + 50, 2, ACC)
d.t(384, TOP + 54, "목적지 E · proto 41", 12, ACC, KR, "start")

step_badge(477, MID - 22, 3, MUTED)
d.t(477, MID - 40, "IPv4 일반 포워딩", 12, MUTED, KR)

step_badge(706, TOP + NH + 22, 4, ACC)
d.t(706, TOP + NH + 46, "41 확인 · 꺼냄", 12, ACC, KR)

# 구간별 데이터그램 구성
SY, SH = 368, 44
LBL_X, S0 = 28, 224


def strip(y, label, parts):
    d.t(LBL_X, y + 27, label, 13, MUTED, KR, "start")
    x = S0
    for name, w, hot in parts:
        c = ACC if hot else MUTED
        d.box(x, y, w, SH, PAPER2, f"{c}66", 1.4 if hot else 0.9, 5)
        d.t(x + w / 2, y + 27, name, 13, ACC if hot else INK, KR)
        x += w


strip(SY, "A에서 와 B가 감싸기 전", [("IPv6 헤더 40 B", 224, False), ("데이터", 484, False)])
strip(SY + 68, "터널 안에서 (B → E)", [("IPv4 헤더 20 B", 128, True), ("IPv6 헤더 40 B", 224, False),
                                      ("데이터", 356, False)])
strip(SY + 136, "E가 꺼내 F로 넘김", [("IPv6 헤더 40 B", 224, False), ("데이터", 484, False)])

d.t(288, SY + 62, "protocol = 41", 12, ACC, MONO, "middle", 600)

d.t(28, 578, "IPv4 프로토콜 번호 41 = \"적재량은 IPv6 데이터그램\" · 바꿀 장비는 터널 양 끝 B·E 둘뿐", 13, MUTED, KR, "start")

d.legend(604, [("터널 양 끝(B·E) 감싸기·꺼내기", ACC), ("그대로 지나는 구간", MUTED)])
d.t(932, 656, "KUROSE-ROSS 9E FIG 4.27 · IANA PROTO 41", 8, SOFT, MONO, "end")

out = pathlib.Path(__file__).resolve().parent.parent / "04-04.tunneling.svg"
d.save(out)
print("→", out)
