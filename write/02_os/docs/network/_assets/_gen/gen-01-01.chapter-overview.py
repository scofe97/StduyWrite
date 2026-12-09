# 사실 출처: RFC 5246 7.3, RFC 9846 2절, openssl s_client -msg 실측(2026-12-08)
# 타입 스펙: type-sequence
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, KR, MONO

W, H = 960, 560
d = D(W, H, "HANDSHAKE SEQUENCE", "전체 handshake: TLS 1.2 와 1.3",
      "TLS 1.2 는 두 번 왕복한 뒤, TLS 1.3 은 한 번 왕복한 뒤 애플리케이션 데이터를 보낸다.",
      "첫 연결, TCP 연결 뒤의 흐름")

def panel(x0, title, msgs):
    c, s = x0 + 72, x0 + 380
    for x, name in ((c, "클라이언트"), (s, "서버")):
        d.box(x - 60, 112, 120, 32)
        d.t(x, 133, name, 13, INK, KR, "middle", 600)
        d.line(x, 150, x, 470, RULE, 1.0, "3 6")
    d.t(x0 + 226, 100, title, 14, INK, KR, "middle", 600)
    for y, to_server, label, color, mk in msgs:
        a, b = (c + 8, s - 10) if to_server else (s - 8, c + 10)
        d.arrow([(a, y), (b, y)], color, mk)
        d.t((c + s) / 2, y - 8, label, 12, color, MONO)

panel(12, "TLS 1.2 · 2-RTT", [
    (188, True,  "ClientHello", WARN, "warn"),
    (240, False, "ServerHello · Certificate", WARN, "warn"),
    (264, False, "ServerKeyExchange · Done", WARN, "warn"),
    (316, True,  "ClientKeyExchange", WARN, "warn"),
    (340, True,  "ChangeCipherSpec · Finished", OK, "ok"),
    (392, False, "ChangeCipherSpec · Finished", OK, "ok"),
    (444, True,  "HTTP request", ACC, "acc"),
])
panel(496, "TLS 1.3 · 1-RTT", [
    (188, True,  "ClientHello + key_share", WARN, "warn"),
    (240, False, "ServerHello + key_share", WARN, "warn"),
    (264, False, "{EncryptedExtensions}", OK, "ok"),
    (288, False, "{Certificate · Verify}", OK, "ok"),
    (312, False, "{Finished}", OK, "ok"),
    (364, True,  "{Finished}", OK, "ok"),
    (392, True,  "HTTP request", ACC, "acc"),
])
d.line(480, 96, 480, 480, RULE, 1.0)
d.legend(500, [("평문 handshake", WARN), ("암호화된 handshake", OK), ("애플리케이션 데이터", ACC)])
d.save("01-01.chapter-overview.svg")
