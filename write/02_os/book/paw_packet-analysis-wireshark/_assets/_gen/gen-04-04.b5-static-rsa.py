# 04-04 B5 — 정적 RSA(AES128-SHA)로 붙은 캡처(b5-static-rsa.pcap)의 메시지 구성. 실측값만 쓴다.
# 타입 스펙: type-sequence — 프레임 단위 왕복. focal 은 오지 않은 ServerKeyExchange(12) 자리 하나.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import seq, text_w, kr, ACC, INFO, MUTED

d = seq("B5", "B5 · 정적 RSA 에서 빠지는 메시지",
        "curl --ciphers AES128-SHA 로 정적 RSA 키 교환을 고정하면 서버 메시지가 handshake.type 2·11·14 로 끝나 ServerKeyExchange(12) 가 없다. 대신 ClientKeyExchange(16) 가 RSA 암호문을 실어 262B 로 커진다.",
        "시작: curl --ciphers AES128-SHA 접속 · 새로 보낼 공개값이 없어 12번 메시지가 빠집니다", 516)
d.rails(448)

def ghost12(cx, y, txt, c=ACC):
    w = text_w(txt, 12) + 28
    d.o.append(f'<rect x="{cx - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="4" fill="{c}12" stroke="{c}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    d.t(cx, y + 4, txt, 12, c, kr(txt), "middle", 600)

d.msg("클라이언트", "서버", "1 ClientHello · 프레임 5", 200, INFO, "info",
      sub="curl --ciphers AES128-SHA · record.length 136B")
d.msg("서버", "클라이언트", "2 handshake.type 2 · 11 · 14", 276, MUTED, "ar",
      sub="프레임 7 · ServerHello(89B) · Cert(796B) · Done(4B)")
ghost12(428, 332, "ServerKeyExchange(12) 생략", ACC)
d.msg("클라이언트", "서버", "3 ClientKeyExchange(16) · 262B", 404, INFO, "info",
      sub="프레임 9 · RSA 암호문 256B · ECDHE(A1)는 37B")
d.legend(468, [("생략된 메시지", ACC), ("클라이언트 전송", INFO), ("서버 응답", MUTED)])
d.save("04-04.b5-static-rsa.svg")
