# 03-02 §1 「드문 쪽」 — SYN 과 SYN,ACK 뒤 세 번째 자리에 ACK 대신 RST 가 오는 흐름.
# 하단 원인 3갈래를 본문 분류와 일치시키고 Linux ESTABLISHED 직후 RST, ACK 구분을 적는다.
# 타입 스펙: type-sequence — 주체 둘 사이의 시간순 메시지 + 하단 원인 3갈래.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, BAD, INFO, PAPER, PAPER2, RULE, KR, MONO

def _kr(t): return KR if any("가" <= c <= "힣" for c in str(t)) else MONO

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

W, H = 900, 640
d = SeqKR(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §1",
          "세 번째 자리에 RST 가 오면",
          "SYN 과 SYN,ACK 뒤 ACK 자리에 RST 가 온 흐름이다. 원인은 커널 미등록·번호 변조, 앞단·스캐너·비대칭 NAT, 클라이언트 조기 종료 세 갈래로 나뉜다. ESTABLISHED 직후 SO_LINGER {1,0}·미읽음 close() 에서는 Linux 가 RST, ACK 를 보낸다.",
          "앞단 개입뿐 아니라 클라이언트 조기 종료(정상 소켓 API 포함)도 함께 의심합니다")

d.lanes([("클라이언트", "122.167.84.137"), ("서버", "LISTEN :8082")], y0=104, lane_w=272)
d.rails(372)

d.msg("클라이언트", "서버", "1  SYN (Seq=0)", 196, INFO, "info")
d.msg("서버", "클라이언트", "2  SYN, ACK (Seq=0, Ack=1)", 244, INFO, "info")
d.msg("클라이언트", "서버", "ACK (Seq=1, Ack=1)", 296, SOFT, "soft", dash="4,4", sub="정상 흐름 예상 자리")
d.msg("클라이언트", "서버", "3  RST (Seq=1)", 352, BAD, "bad", sub="실제 패킷 (RST-01.pcap) · 연결 즉시 제거")

d.line(24, 404, W - 48, 404, RULE, 0.8, "4 6")
d.t(24, 430, "주요 원인 후보 세 갈래", 12, MUTED, KR, "start", 600)

BW, GAP = 264, 30
CARDS = [
    ("커널 미등록 · 번호 변조", "RAW 소켓 · 시퀀스 위조", False),
    ("앞단 · 스캐너 · 비대칭 NAT", "프록시 · LB · 주소 불일치", False),
    ("클라이언트 조기 종료", "connect 타임아웃 뒤 늦은 SYN, ACK", True),
]
for i, (title, sub, foc) in enumerate(CARDS):
    x = 24 + i * (BW + GAP)
    if foc:
        d.o.append(f'<rect x="{x}" y="444" width="{BW}" height="72" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, 444, BW, 72, PAPER2, RULE, 1.0, 8)
    d.t(x + BW / 2, 472, title, 13, ACC if foc else INK, KR, "middle", 600)
    d.t(x + BW / 2, 496, sub, 12, MUTED, KR)

d.t(24, 546, "ESTABLISHED 직후 SO_LINGER {1,0} · 미읽음 close() → Linux 는 RST, ACK 송신", 12, ACC, KR, "start", 600)

d.legend(H - 48, [("실제 RST 패킷", BAD), ("정상 예상 ACK", SOFT), ("정상 handshake", INFO), ("정상 소켓 API 경로", ACC)])
d.save("03-02.rst-after-handshake.svg")
