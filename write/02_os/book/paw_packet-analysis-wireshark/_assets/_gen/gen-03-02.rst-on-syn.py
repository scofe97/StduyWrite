# 03-02 §1 「흔한 쪽」 — 첫 SYN 에 RST 가 오는 경우(A1~A2)와 방화벽·서버 OUTPUT DROP 으로
# 아무것도 돌아오지 않는 경우(B1~B3)를 갈라 놓는다. Linux 6.5+ 선형 4회 + 지수 6회 = 총 10회 기준.
# 타입 스펙: type-sequence — 주체 둘 사이의 시간순 메시지. 레일 점선은 구획마다 끊어
#           구획 머리글과 겹치지 않게 한다.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, OK, WARN, BAD, INFO, PAPER, PAPER2, RULE, KR, MONO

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

W, H = 900, 816
d = SeqKR(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §1",
          "거부와 차단은 선 위에서 갈립니다",
          "위는 포트에 LISTEN 이 없어 첫 SYN 에 곧바로 RST, ACK 가 돌아오는 경우(A1~A2)이고, 아래는 방화벽 또는 서버 OUTPUT DROP 이 응답을 버려 커널이 SYN 을 총 10회(선형 4회 t=1~4s + 지수 6회 t=5·7·11·19·35·67s) 되풀이한 뒤 131초에 타임아웃되는 경우(B1~B3)다.",
          "돌아오는 것이 RST 인가 무응답인가 — 애플리케이션 로그로는 못 가릅니다")

d.lanes([("클라이언트", "connect() :54174"), ("서버", "host :8082")], y0=104, lane_w=272)
LX_C, LX_S = d.LX["클라이언트"], d.LX["서버"]
MX = (LX_C + LX_S) / 2

# 경우 A — 포트에 LISTEN 이 없음
d.t(24, 176, "A · 닫힌 포트 (LISTEN 없음)", 13, INK, KR, "start", 600)
d.t(24, 196, "RST-02-ServerSocketCLOSED.pcap · 위조 RST 예외는 TTL 대조", 12, MUTED, KR, "start")
for x in (LX_C, LX_S):
    d.line(x, 212, x, 356, RULE, 1.0, "3 6")

d.msg("클라이언트", "서버", "A1  SYN (Seq=0)", 236, INFO, "info", sub="연결 시도")
d.msg("서버", "클라이언트", "A2  RST, ACK (Seq=0, Ack=1)", 292, BAD, "bad", sub="연결 없음 · 즉시 거부")
d.state("클라이언트", "ECONNREFUSED", 340, WARN)

d.line(24, 376, W - 48, 376, RULE, 0.8, "4 6")

# 경우 B — 방화벽·서버 OUTPUT DROP
d.t(24, 404, "B · 응답 차단 (방화벽 DROP · 서버 OUTPUT --sport 8082)", 13, INK, KR, "start", 600)
d.t(24, 424, "Linux 6.5+ 기본 · linear=4 + retries=6 (총 10회 재전송)", 12, MUTED, KR, "start")
for x in (LX_C, LX_S):
    d.line(x, 440, x, 720, RULE, 1.0, "3 6")

d.msg("클라이언트", "서버", "B1  SYN (Seq=0)", 472, INFO, "info", sub="1차 시도 · t=0s")

WALL_X = LX_S - 160
d.line(WALL_X, 504, WALL_X, 548, BAD, 1.8, "5 4")
d.path(f"M {LX_S - 10} 526 L {WALL_X + 10} 526", BAD, 1.5, m="bad", dash="4,3")
d.t((LX_S + WALL_X) / 2, 516, "SYN, ACK", 12, BAD, MONO, "middle", 600)
d.t(WALL_X - 12, 522, "DROP 차단", 12, BAD, KR, "end", 600)
d.t(WALL_X - 12, 540, "무응답", 12, MUTED, KR, "end")

d.msg("클라이언트", "서버", "B2  SYN 재전송 (Seq=0)", 584, INFO, "info", sub="선형 4회(1~4s) · 지수(5·7·11·19·35s)")
d.t(MX, 628, "··· 간격 1 · 2 · 4 · 8 · 16 · 32s 지수 증가 ···", 12, MUTED, KR)
d.msg("클라이언트", "서버", "B3  SYN 마지막 재전송", 664, INFO, "info", sub="10회째 · t=67s (6+4회)")
d.state("클라이언트", "SYN_SENT · 131s 뒤 ETIMEDOUT", 716, ACC)

d.legend(H - 48, [("연결 시도 SYN", INFO), ("거부 패킷·차단", BAD), ("즉시 오류 반환", WARN), ("타임아웃 대기", ACC)])
d.save("03-02.rst-on-syn.svg")
