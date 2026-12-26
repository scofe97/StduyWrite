# 03-02 §2 「CLOSE_WAIT 발생 과정」 — 서버 FIN 뒤 클라이언트 커널 자동 ACK 와
# 클라이언트 앱 close() 누락 경계를 레인으로 분리해 보인다.
# 타입 스펙: type-swimlane — 서버 · 클라이언트 커널 · 클라이언트 앱 3레인 횡단 인계 절차.
#           focal 은 앱의 close() 누락으로 만료 타이머 없이 고착되는 지점 하나다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, WARN, BAD, INFO, PAPER, PAPER2, RULE, KR, MONO

class D12(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")
    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 44 + len(lab) * 13

W, H = 900, 560
d = D12(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §2",
      "CLOSE_WAIT — 커널과 앱의 경계",
      "서버가 FIN(Seq=2131384057)을 보내면 클라이언트 커널이 자동으로 ACK(Ack=2131384058)를 답하고 CLOSE_WAIT 로 들어간다. 이후 앱이 close() 를 부르지 않으면 만료 타이머 없이 소켓이 고착된다.",
      "커널은 ACK 로 할 일을 마쳤고, 남은 일은 앱의 close() 호출 하나입니다")

LABEL_W = 140
LANES = [
    ("서버", ":8082", 104, 112),
    ("클라이언트 커널", "TCP 스택", 216, 112),
    ("클라이언트 앱", "User Space", 328, 168),
]

for name, sub, y, h in LANES:
    d.line(12, y, W - 24, y, RULE, 0.8)
    d.t(20, y + h / 2 - 4, name, 12, INK, KR, "start", 600)
    d.t(20, y + h / 2 + 16, sub, 12, MUTED, KR if any("가" <= c <= "힣" for c in sub) else MONO, "start")
d.line(12, 496, W - 24, 496, RULE, 0.8)
d.line(LABEL_W, 104, LABEL_W, 496, RULE, 0.8)

def box_node(x, y, w, h, title, sub, c=None, focal=False):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    elif c:
        d.tone(x, y, w, h, c, 8)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    col = ACC if focal else (c if c else INK)
    d.t(x + w / 2, y + 26, title, 13, col, KR, "middle", 600)
    fam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
    d.t(x + w / 2, y + 48, sub, 12, MUTED, fam)

# 좌표 — 4열 배치 (x=156, 332, 536, 724)
X0, W0 = 156, 152
X1, W1 = 332, 168
X2, W2 = 536, 164
X3, W3 = 724, 152

Y_L0 = 128   # h=64 (mid 160)
Y_L1 = 240   # h=64 (mid 272)
Y_L2_TOP = 344  # h=64 (mid 376)
Y_L2_BOT = 420  # h=64 (mid 452)
Y_L2_MID = 380  # h=64 (mid 412)

# 화살표 먼저 (상자 뒤가 아닌 경계 정지)
# 1 -> 2 (서버 FIN -> 커널 자동 ACK)
d.arrow([(X0 + W0 / 2, Y_L0 + 64), (X0 + W0 / 2, Y_L1 + 32), (X1 - 4, Y_L1 + 32)], INFO, "info", 1.5)
# 2 -> 서버 FIN_WAIT_2
d.arrow([(X1 + W1 / 2, Y_L1), (X1 + W1 / 2, Y_L0 + 68)], INFO, "info", 1.5)
# 2 -> 앱 read()==-1
d.arrow([(X1 + W1 / 2, Y_L1 + 64), (X1 + W1 / 2, Y_L2_MID - 4)], MUTED, "ar", 1.5)
# 앱 read()==-1 -> 3b close() 호출 (위 분기)
d.arrow([(X1 + W1, Y_L2_MID + 20), (X1 + W1 + 16, Y_L2_MID + 20), (X1 + W1 + 16, Y_L2_TOP + 32), (X2 - 4, Y_L2_TOP + 32)], OK, "ok", 1.5)
# 앱 read()==-1 -> 3a close() 누락 (아래 분기, focal)
d.arrow([(X1 + W1, Y_L2_MID + 44), (X1 + W1 + 16, Y_L2_MID + 44), (X1 + W1 + 16, Y_L2_BOT + 32), (X2 - 4, Y_L2_BOT + 32)], ACC, "acc", 1.5)
# 3b close() 호출 -> 4 커널 FIN 송신 (LAST_ACK)
d.arrow([(X2 + W2, Y_L2_TOP + 32), (X3 + W3 / 2, Y_L2_TOP + 32), (X3 + W3 / 2, Y_L1 + 68)], OK, "ok", 1.5)
# 4 커널 FIN -> 5 서버 ACK · TIME_WAIT
d.arrow([(X3 + W3 / 2, Y_L1), (X3 + W3 / 2, 204)], OK, "ok", 1.5)

# 노드 배치
box_node(X0, Y_L0, W0, 64, "1 FIN, ACK 송신", "Seq=2131384057", c=INFO)
box_node(X1, Y_L0, W1, 64, "FIN_WAIT_2 대기", "클라이언트 FIN 기다림", c=INFO)
d.tone(X3, 120, W3, 80, OK, 8)
d.t(X3 + W3 / 2, 144, "5 ACK 응답", 13, OK, KR, "middle", 600)
d.t(X3 + W3 / 2, 166, "서버 TIME_WAIT", 12, MUTED, KR)
d.t(X3 + W3 / 2, 186, "클라이언트 CLOSED", 12, MUTED, KR)

box_node(X1, Y_L1, W1, 64, "2 ACK · CLOSE_WAIT", "Ack=2131384058", c=INFO)
box_node(X3, Y_L1, W3, 64, "4 FIN 송신", "LAST_ACK 진입", c=OK)

box_node(X1, Y_L2_MID, W1, 64, "종료 감지", "read() == -1")
box_node(X2, Y_L2_TOP, W2, 64, "3b close() 호출", "try-with-resources", c=OK)
box_node(X2, Y_L2_BOT, W2, 64, "3a close() 누락", "타이머 없음 · FD 고갈", focal=True)

d.legend(H - 48, [("서버 종료·커널 자동 응답", INFO), ("고착 지점 (CLOSE_WAIT)", ACC), ("정상 종료 경로", OK)])
d.save("03-02.close-wait.svg")
