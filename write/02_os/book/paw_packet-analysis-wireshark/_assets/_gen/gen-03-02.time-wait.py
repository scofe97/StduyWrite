# 03-02 §3 「TIME_WAIT」 — 마지막 ACK 가 유실됐을 때 TIME_WAIT(TCB 2×MSL 유지)와
# 조기 CLOSED(TCB 즉시 삭제) 두 갈래를 상하 대조한다.
# 타입 스펙: type-sequence — 주체 둘 사이의 시간순 메시지 상하 대조 트랙.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, OK, WARN, BAD, INFO, PAPER, PAPER2, RULE, KR, MONO

def _has_kr(t): return any("가" <= c <= "힣" for c in str(t))
def _kr(t): return KR if _has_kr(t) else MONO
def _w(txt, sz=12):
    return sum(sz * 1.0 if "가" <= c <= "힣" else sz * 0.62 for c in str(txt)) + 20

class SeqKR(Seq):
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

W, H = 900, 748
d = SeqKR(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §3",
          "TIME_WAIT — 마지막 ACK 유실 방어",
          "마지막 ACK 가 사라져 상대가 FIN 을 재전송할 때, TCB 를 2×MSL 동안 유지하면 정상 ACK 로 다시 닫지만 즉시 지우면 RST 로 깨진다.",
          "TCB 를 잠시 남겨 두어야 재전송된 FIN 에 정상 ACK 로 답합니다")

d.lanes([("먼저 닫은 쪽", "Active Close"), ("나중에 닫은 쪽", "LAST_ACK")], y0=104, lane_w=272)
LX_A, LX_B = d.LX["먼저 닫은 쪽"], d.LX["나중에 닫은 쪽"]
MX = (LX_A + LX_B) / 2

# A · TIME_WAIT 유지 (정상)
d.t(24, 176, "A · TIME_WAIT 유지 (정상 · 2×MSL 동안 TCB 보관)", 13, OK, KR, "start", 600)
for x in (LX_A, LX_B):
    d.line(x, 196, x, 464, RULE, 1.0, "3 6")

d.msg("나중에 닫은 쪽", "먼저 닫은 쪽", "1  FIN (Seq=100)", 224, INFO, "info")

# 마지막 ACK 유실
d.path(f"M {LX_A + 10} 276 L {MX - 14} 276", SOFT, 1.5, m="soft", dash="4,4")
d.t((LX_A + MX) / 2, 267, "2  마지막 ACK (Ack=101)", 12, SOFT, KR, "middle", 600)
d.line(MX, 260, MX, 292, BAD, 1.5, "5 5")
d.t(MX + 12, 280, "유실", 12, BAD, KR, "start", 600)

d.state("먼저 닫은 쪽", "TIME_WAIT (TCB 유지 · 2×MSL)", 324, OK)
d.msg("나중에 닫은 쪽", "먼저 닫은 쪽", "3  FIN 재전송 (Seq=100)", 380, WARN, "warn", sub="ACK 미도착으로 재전송")
d.msg("먼저 닫은 쪽", "나중에 닫은 쪽", "4  ACK 재응답 (Ack=101)", 436, OK, "ok", sub="TCB 존재 · 정상 종료")

d.line(24, 480, W - 48, 480, RULE, 0.8, "4 6")

# B · TCB 조기 삭제 가정
d.t(24, 508, "B · TCB 조기 삭제 가정 (TIME_WAIT 없음)", 13, BAD, KR, "start", 600)
for x in (LX_A, LX_B):
    d.line(x, 524, x, 668, RULE, 1.0, "3 6")

d.state("먼저 닫은 쪽", "즉시 CLOSED (TCB 삭제)", 552, BAD)
d.msg("나중에 닫은 쪽", "먼저 닫은 쪽", "1  FIN 재전송 (Seq=100)", 604, WARN, "warn")
d.msg("먼저 닫은 쪽", "나중에 닫은 쪽", "2  RST (Seq=FIN 의 Ack 값)", 656, BAD, "bad", sub="RFC 9293 §3.5.2 · 비정상 종료")

d.legend(H - 48, [("정상 보호·재응답", OK), ("FIN 재전송", WARN), ("유실·RST 오류", BAD), ("초기 FIN", INFO)])
d.save("03-02.time-wait.svg")
