# 03-02 §5 「재전송」 — 재전송 큐, RTO 타이머, 지수 증가 루프, 상한 초과 종료 출구.
# 타입 스펙: type-flowchart — 조건에 따라 갈라지는 판단 논리.
#           focal 은 화면에 TCP Retransmission 으로 찍히는 재송신 칸 하나.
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

W, H = 920, 560
d = D12(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §5",
      "재전송 큐가 도는 한 바퀴",
      "세그먼트를 보내면 사본을 재전송 큐에 보관하고 RTO 타이머를 시작한다. ACK 가 오면 지우고, 만료되면 같은 SEQ 로 다시 보내며 RTO 를 두 배로 늘린다. 재시도 상한을 넘으면 연결이 실패한다.",
      "같은 SEQ 번호가 RTO 뒤 되풀이되면 그것이 재전송입니다")

NW, NH = 184, 72
CX = [116, 336, 572, 804]
Y_TOP, Y_LOOP = 156, 324

def node(cx, y, title, sub, c=None, focal=False, w=NW):
    x = cx - w / 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{NH}" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    elif c:
        d.tone(x, y, w, NH, c, 8)
    else:
        d.box(x, y, w, NH, PAPER2, RULE, 1.0, 8)
    col = ACC if focal else (c if c else INK)
    d.t(cx, y + 28, title, 13, col, KR, "middle", 600)
    fam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
    d.t(cx, y + 50, sub, 12, MUTED, fam)

def diamond(cx, y, hw, hh, txt):
    cy = y + hh
    d.o.append(f'<polygon points="{cx},{y} {cx + hw},{cy} {cx},{y + 2 * hh} {cx - hw},{cy}" '
               f'fill="{PAPER2}" stroke="{INK}" stroke-width="1.1"/>')
    d.t(cx, cy + 5, txt, 13, INK, KR, "middle", 600)

MID = Y_TOP + NH / 2
# 상단 줄기
d.arrow([(CX[0] + NW / 2, MID), (CX[1] - NW / 2 - 4, MID)], MUTED, "ar", 1.5)
d.arrow([(CX[1] + NW / 2, MID), (CX[2] - 108 - 4, MID)], MUTED, "ar", 1.5)
d.arrow([(CX[2] + 108, MID), (CX[3] - NW / 2 - 4, MID)], OK, "ok", 1.5)
# 아니오 -> 아래 재시도 판단 (RTO 만료) -> 왼쪽 재송신 / 오른쪽 상한 초과 종료
Y_D2 = Y_LOOP + NH / 2
d.arrow([(CX[2], Y_TOP + 84), (CX[2], Y_D2 - 36 - 4)], ACC, "acc", 1.5)
d.arrow([(CX[2] - 104, Y_D2), (CX[1] + NW / 2 + 4, Y_D2)], ACC, "acc", 1.5)
d.arrow([(CX[2] + 104, Y_D2), (CX[3] - NW / 2 - 4, Y_D2)], BAD, "bad", 1.5)
# 재송신 -> 큐·타이머 재시작
d.arrow([(CX[1], Y_LOOP), (CX[1], Y_TOP + NH + 4)], ACC, "acc", 1.5)

node(CX[0], Y_TOP, "1 세그먼트 송신", "Seq=1870089183")
node(CX[1], Y_TOP, "2 사본 보관 · RTO 시작", "재전송 큐에 적재")
diamond(CX[2], Y_TOP - 6, 108, 42, "3 RTO 전 ACK?")
node(CX[3], Y_TOP, "큐에서 사본 삭제", "정상 전송 완료", c=OK)

diamond(CX[2], Y_D2 - 36, 104, 36, "재시도 상한 이내?")
node(CX[1], Y_LOOP, "4 같은 SEQ 로 재송신", "Seq=1870089183", focal=True)
node(CX[3], Y_LOOP, "연결 타임아웃 종료", "ETIMEDOUT 반환", c=BAD)

# 라벨
d.t((CX[2] + 108 + CX[3] - NW / 2) / 2, MID - 14, "예", 12, OK, KR, "middle", 600)
d.t(CX[2] + 14, Y_TOP + 104, "아니오 (만료)", 12, ACC, KR, "start", 600)
d.t((CX[1] + NW / 2 + CX[2] - 104) / 2, Y_D2 - 14, "예", 12, ACC, KR, "middle", 600)
d.t((CX[2] + 104 + CX[3] - NW / 2) / 2, Y_D2 - 14, "초과", 12, BAD, KR, "middle", 600)
d.t(CX[1] - 12, Y_TOP + NH + 48, "RTO 2배 증가 · 재시작", 12, ACC, KR, "end", 600)

d.chip(CX[1], Y_LOOP + NH + 28, "TCP Retransmission", ACC)
d.t(CX[1], Y_LOOP + NH + 56, "Wireshark 판정 부착 위치", 12, MUTED, KR)

d.legend(H - 48, [("재전송 판정 구간", ACC), ("정상 완료", OK), ("재시도 초과 실패", BAD)])
d.save("03-02.retransmission-queue.svg")
