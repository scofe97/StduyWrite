# 03-02 §5 — ZeroWindow 가 어디서 생기는가. 수신 버퍼가 차는 지점을 파이프라인 위에 놓는다.
# 타입 스펙: type-data-flow — 단계마다 *누가* 무엇을 하는지. 레인은 송신자·네트워크·수신자.
#           축약: §2 공식의 label_col_w 140 · right_pad 28 유지, step_slot_w 184, lane_h 112.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, BAD, WARN, INFO, PAPER, PAPER2, RULE, KR, MONO

LABEL_W, SLOT_W, RIGHT_PAD = 140, 184, 28
HEADER_TOP, HEADER_H, LANE_H, LEGEND_H = 96, 36, 112, 92
STEPS = [("1", "송신"), ("2", "전달"), ("3", "버퍼 포화"), ("4", "앱 읽기")]
LANES = [("송신자", "SND"), ("네트워크", "NET"), ("수신자", "RCV")]
NODE_W, NODE_H = 166, 78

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

W = LABEL_W + len(STEPS) * SLOT_W + RIGHT_PAD
H = HEADER_TOP + HEADER_H + len(LANES) * LANE_H + LEGEND_H
d = D12(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §5",
      "ZeroWindow 가 생기는 자리",
      "세그먼트가 수신 버퍼에 적재되는 속도가 앱의 read() 속도보다 빠르면 버퍼가 찬다. 그때 수신 커널이 tcp.window_size=0 을 광고해 송신을 멈춘다.",
      "막힌 곳은 네트워크가 아니라 수신자의 읽기 속도입니다")

def step_cx(j): return LABEL_W + 10 + j * SLOT_W + NODE_W / 2
def lane_top(k): return HEADER_TOP + HEADER_H + k * LANE_H
def lane_mid(k): return lane_top(k) + LANE_H / 2

for j, (num, label) in enumerate(STEPS):
    cx = step_cx(j)
    foc = (j == 2)
    d.o.append(f'<rect x="{cx - 56}" y="{HEADER_TOP + 5}" width="22" height="22" rx="11" '
               f'fill="{ACC if foc else PAPER2}" stroke="{ACC if foc else RULE}" stroke-width="1"/>')
    d.t(cx - 45, HEADER_TOP + 20, num, 11, PAPER if foc else INK, MONO, "middle", 600)
    d.t(cx - 26, HEADER_TOP + 20, label, 12, ACC if foc else MUTED, KR, "start", 600)

for k, (name, key) in enumerate(LANES):
    d.line(0, lane_top(k), W - RIGHT_PAD, lane_top(k), RULE, 0.8)
    d.t(16, lane_mid(k) - 4, name, 12, INK, KR, "start", 600)
    d.t(16, lane_mid(k) + 16, key, 11, MUTED, MONO, "start")
d.line(0, lane_top(len(LANES)), W - RIGHT_PAD, lane_top(len(LANES)), RULE, 0.8)
d.line(LABEL_W, lane_top(0), LABEL_W, lane_top(len(LANES)), RULE, 0.8)

def node(j, k, title, sub, tool, focal=False, c=None):
    x, y = step_cx(j) - NODE_W / 2, lane_mid(k) - NODE_H / 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    elif c:
        d.tone(x, y, NODE_W, NODE_H, c, 8)
    else:
        d.box(x, y, NODE_W, NODE_H, PAPER2, RULE, 1.0, 8)
    col = ACC if focal else (c if c else INK)
    d.t(x + NODE_W / 2, y + 24, title, 13, col, KR, "middle", 600)
    d.t(x + NODE_W / 2, y + 45, sub, 12, MUTED, KR)
    d.t(x + NODE_W / 2, y + 64, tool, 11, MUTED, MONO)

d.arrow([(step_cx(0), lane_mid(0) + NODE_H / 2), (step_cx(0), lane_mid(1)),
         (step_cx(1) - NODE_W / 2 - 4, lane_mid(1))], MUTED, "ar", 1.5)
d.arrow([(step_cx(1) + 44, lane_mid(1) + NODE_H / 2), (step_cx(1) + 44, lane_mid(2)),
         (step_cx(2) - NODE_W / 2 - 4, lane_mid(2))], MUTED, "ar", 1.5)
d.arrow([(step_cx(2) + NODE_W / 2, lane_mid(2)), (step_cx(3) - NODE_W / 2 - 4, lane_mid(2))],
        WARN, "warn", 1.5)
# 윈도우 0 광고가 거슬러 올라가 송신을 멈춘다
d.arrow([(step_cx(2), lane_mid(2) - NODE_H / 2), (step_cx(2), lane_mid(0) + 8),
         (step_cx(0) + NODE_W / 2 + 4, lane_mid(0) + 8)], BAD, "bad", 1.5, dash="4,3")
d.t(step_cx(1) + 20, lane_mid(0) + 26, "ACK · win=0 광고 · 송신 중단", 12, BAD, KR, "middle", 600)

node(0, 0, "세그먼트 송신", "창 허용량만큼 전송", "tcp.len > 0")
node(1, 1, "네트워크 통과", "대개 병목 아님", "RTT")
node(2, 2, "수신 버퍼", "수신 적재 > 읽기", "tcp.window_size=0", focal=True)
node(3, 2, "애플리케이션 읽기", "이 속도가 상한", "read()", c=WARN)

d.legend(H - LEGEND_H + 24,
         [("버퍼 포화 지점", ACC), ("실제 상한 결정", WARN), ("송신 중단 신호", BAD)])
d.save("03-02.zero-window.svg")
