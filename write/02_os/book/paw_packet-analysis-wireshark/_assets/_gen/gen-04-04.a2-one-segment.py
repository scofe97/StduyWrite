# 04-04 A2 — 서버의 네 메시지가 프레임 7 한 세그먼트에 레코드 넷으로 담겨 온다. a1-handshake.pcap 실측값만 쓴다.
# 타입 스펙: type-sequence — 프레임 단위 왕복. focal 은 레코드 넷을 실은 프레임 7 하나.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import seq, text_w, ACC, INFO, MUTED, PAPER, KR, MONO

d = seq("A2", "A2 · 메시지 넷, 프레임 하나",
        "프레임 5(198B) ClientHello 뒤, ServerHello(65B)·Certificate(796B)·ServerKeyExchange(300B)·ServerHelloDone(4B) 네 핸드셰이크 메시지가 프레임 7 한 세그먼트 안에 레코드 넷으로 실려 온다.",
        "시작: TLS 1.2 핸드셰이크 · 화살표 하나가 TCP 세그먼트 하나, 안쪽 칸이 TLS 레코드입니다", 540)
d.rails(472)

d.msg("클라이언트", "서버", "1 ClientHello · 프레임 5", 196, INFO, "info",
      sub="레코드 1개 · record.length 198B")
d.msg("서버", "클라이언트", "2 프레임 7 · TCP 세그먼트 하나", 268, ACC, "acc")

# 프레임 7 바깥 세그먼트 틀 + 안쪽 레코드 4개
recs = ["ServerHello 65B", "Certificate 796B", "ServerKeyExchange 300B", "ServerHelloDone 4B"]
ws = [text_w(r, 11) + 16 for r in recs]; gap = 8
total_w = sum(ws) + gap * (len(ws) - 1)
fx = 428 - total_w / 2 - 14
d.o.append(f'<rect x="{fx:.1f}" y="284" width="{total_w + 28:.1f}" height="80" rx="6" fill="rgba(240,138,89,0.06)" stroke="{ACC}" stroke-width="1.2" stroke-dasharray="4 3"/>')
d.t(fx + 14, 302, "TCP 세그먼트 1개 안에 TLS 레코드 4개 적재", 12, ACC, KR, "start", 600)
x = 428 - total_w / 2
for r, w in zip(recs, ws):
    d.o.append(f'<rect x="{x:.1f}" y="312" width="{w:.1f}" height="24" rx="4" fill="{PAPER}" stroke="{ACC}" stroke-width="1"/>')
    d.t(x + w / 2, 328, r, 11, ACC, MONO)
    x += w + gap
d.t(428, 356, "handshake.type 2 · 11 · 12 · 14 · 단위 바이트(B)", 12, MUTED, KR)

d.msg("클라이언트", "서버", "3 프레임 9 (A3 경계 확인)", 424, INFO, "info",
      sub="레코드 3개 · 37B · 1B · 40B")
d.legend(492, [("레코드 넷을 실은 세그먼트", ACC), ("클라이언트 쪽 세그먼트", INFO)])
d.save("04-04.a2-one-segment.svg")
