# 03-02 §5 「ZeroWindowProbe와 창 갱신」 — Window Update 유실 시 교착과
# 창 탐침(1B ZeroWindowProbe 및 Linux 0B SND.UNA-1 Keep-Alive) 응답 두 분기를 보인다.
# 타입 스펙: type-sequence — 주체 둘 사이의 시간순 메시지 + 하단 분기 결과 2칸.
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
    def selfmsg(s, a, label, y, c=MUTED, sub=None):
        x = s.LX[a]
        s.path(f"M {x + 10} {y - 10} L {x + 56} {y - 10} L {x + 56} {y + 10} L {x + 13} {y + 10}", c, 1.4, m="ok")
        s.t(x + 66, y - 3, label, 12, c, _kr(label), "start", 600)
        if sub: s.t(x + 66, y + 15, sub, 12, MUTED, _kr(sub), "start")
    def state(s, a, txt, y, c):
        x = s.LX[a]; w = _w(txt, 12)
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{PAPER}"/>')
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 4, txt, 12, c, _kr(txt))

W, H = 900, 772
d = SeqKR(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §5",
          "창이 열린 소식이 사라져도 풀리는 이유",
          "Window Update 는 데이터 없는 ACK 라 유실돼도 재전송되지 않는다. 보내는 쪽이 창 탐침(1바이트 ZeroWindowProbe 또는 Linux 0바이트 SND.UNA-1 Keep-Alive)을 되풀이해 win=0 이면 재탐침, win>0 이면 송신을 재개한다.",
          "알림에 기대지 않고 보내는 쪽이 탐침(1B 또는 Linux 0B)으로 떠보아 win>0 일 때 재개합니다")

d.lanes([("보내는 쪽", "SND"), ("받는 쪽", "RCV")], y0=104, lane_w=272)
d.rails(572)
LX_S, LX_R = d.LX["보내는 쪽"], d.LX["받는 쪽"]
MX = (LX_S + LX_R) / 2

d.msg("받는 쪽", "보내는 쪽", "1  ACK · win=0", 192, BAD, "bad", sub="수신 버퍼 포화")
d.state("보내는 쪽", "송신 멈춤", 236, BAD)

d.selfmsg("받는 쪽", "2  read()", 292, OK, sub="버퍼 여유 회복")

# 3. Window Update 유실
d.path(f"M {LX_R - 10} 356 L {MX + 14} 356", SOFT, 1.5, m="soft", dash="4,4")
d.t(MX + 28, 346, "3  Window Update · win=64240", 12, SOFT, KR, "start", 600)
d.line(MX, 340, MX, 372, BAD, 1.5, "5 5")
d.t(MX - 12, 360, "유실", 12, BAD, KR, "end", 600)
d.t(MX + 28, 374, "데이터 없는 ACK · 재전송 안 함", 12, MUTED, KR, "start")

d.state("보내는 쪽", "알림 대기", 420, WARN)
d.state("받는 쪽", "데이터 대기", 420, WARN)
d.t(MX, 424, "상호 대기 (교착)", 12, WARN, KR, "middle", 600)

d.msg("보내는 쪽", "받는 쪽", "4  창 탐침 (1B Probe / Linux 0B)", 484, ACC, "acc",
      sub="1B→ZeroWindowProbe · Linux SND.UNA-1→Keep-Alive")
d.msg("받는 쪽", "보내는 쪽", "5  ACK · 현재 창 응답", 548, OK, "ok",
      sub="창이 0 이어도 현재 창으로 반드시 응답")

# 하단 분기 — win=0 유지 vs win>0 회복
d.line(24, 592, W - 48, 592, RULE, 0.8, "4 6")
d.t(24, 616, "5번 응답의 창 크기에 따른 분기", 12, MUTED, KR, "start", 600)

BW, GAP = 408, 36
d.tone(24, 632, BW, 68, WARN, 8)
d.t(24 + BW / 2, 658, "응답이 win=0 (아직 포화)", 13, WARN, KR, "middle", 600)
d.t(24 + BW / 2, 682, "송신 중단 유지 · 지수 간격으로 4번 탐침 반복", 12, MUTED, KR)

RX_B = 24 + BW + GAP
d.tone(RX_B, 632, BW, 68, OK, 8)
d.t(RX_B + BW / 2, 658, "응답이 win>0 (예: win=64240)", 13, OK, KR, "middle", 600)
d.t(RX_B + BW / 2, 682, "교착 해소 · 정상 데이터 송신 재개", 12, MUTED, KR)

d.legend(H - 48, [("교착 해소 탐침", ACC), ("송신 중단·유실", BAD), ("대기·재탐침", WARN), ("정상 재개", OK)])
d.save("03-02.zero-window-probe.svg")
