# 03-02 §5 「중복 ACK」 — seg 1 최초 정상 ACK 기준점부터 중복 ACK 3개 누적 후
# 빠른 재전송이 발동하는 인과 순서를 실제 SEQ/ACK 값과 함께 그린다.
# 타입 스펙: type-sequence — 주체 둘 사이의 시간순 메시지. focal(acc)은 빠른 재전송 1건.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, OK, BAD, WARN, INFO, PAPER, PAPER2, RULE, KR, MONO

def _has_kr(t): return any("가" <= c <= "힣" for c in str(t))
def _kr(t): return KR if _has_kr(t) else MONO
def _w(txt, sz=12):
    return sum(sz * 1.0 if "가" <= c <= "힣" else sz * 0.62 for c in str(txt)) + 20

class SeqKR(Seq):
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
    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]; dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dd} {y} L {x2 - 12 * dd} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 9, label, 12, c, _kr(label), "middle", 600)
        if sub: s.t(mx, y + 18, sub, 12, MUTED, _kr(sub))
    def state(s, a, txt, y, c):
        x = s.LX[a]; w = _w(txt, 12)
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{PAPER}"/>')
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 4, txt, 12, c, _kr(txt))

W, H = 900, 840
d = SeqKR(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §5",
          "중복 ACK 가 쌓여야 빠른 재전송이 걸립니다",
          "seg 1 에 대한 최초 정상 ACK=1001 뒤 seg 2(Seq=1001)가 사라지면, 뒤 세그먼트마다 같은 Ack=1001 이 되풀이된다. 중복 3개(RFC 5681)가 모이면 타이머를 기다리지 않고 seg 2 를 다시 보낸다.",
          "중복 ACK 는 빠른 재전송의 결과가 아니라 원인입니다")

d.lanes([("보내는 쪽", "SND"), ("받는 쪽", "RCV")], y0=104, lane_w=272)
d.rails(748)
LX_S, LX_R = d.LX["보내는 쪽"], d.LX["받는 쪽"]
MX = (LX_S + LX_R) / 2

# 1. seg 1 + 최초 정상 ACK (기준점)
d.msg("보내는 쪽", "받는 쪽", "1  seg 1 (Seq=1, Len=1000)", 192, MUTED, "ar")
d.msg("받는 쪽", "보내는 쪽", "2  ACK=1001 (최초 정상 ACK · 기준)", 236, OK, "ok")

# 3. seg 2 유실
d.path(f"M {LX_S + 10} 288 L {MX - 14} 288", BAD, 1.5, m="bad")
d.t((LX_S + MX) / 2, 279, "3  seg 2 (Seq=1001)", 12, BAD, MONO, "middle", 600)
d.line(MX, 272, MX, 304, BAD, 1.5, "5 5")
d.t(MX + 12, 292, "유실", 12, BAD, KR, "start", 600)

# 4~9. seg 3~5 도착 -> DupACK #1~#3
d.msg("보내는 쪽", "받는 쪽", "4  seg 3 (Seq=2001)", 344, MUTED)
d.msg("받는 쪽", "보내는 쪽", "5  DupACK #1 (Ack=1001)", 384, WARN, "warn")
d.state("보내는 쪽", "중복 1", 424, WARN)

d.msg("보내는 쪽", "받는 쪽", "6  seg 4 (Seq=3001)", 468, MUTED)
d.msg("받는 쪽", "보내는 쪽", "7  DupACK #2 (Ack=1001)", 508, WARN, "warn")
d.state("보내는 쪽", "중복 2", 548, WARN)

d.msg("보내는 쪽", "받는 쪽", "8  seg 5 (Seq=4001)", 592, MUTED)
d.msg("받는 쪽", "보내는 쪽", "9  DupACK #3 (Ack=1001)", 632, WARN, "warn")
d.state("보내는 쪽", "중복 3 (RFC 5681)", 672, ACC)

# 10. 빠른 재전송
d.msg("보내는 쪽", "받는 쪽", "10  seg 2 재송신 (Seq=1001)", 724, ACC, "acc",
      sub="RTO 미대기 · TCP Fast Retransmission")

d.legend(H - 48, [("빠른 재전송", ACC), ("중복 ACK", WARN), ("유실 세그먼트", BAD), ("최초 정상 ACK", OK)])
d.save("03-02.dupack-fast-retransmit.svg")
