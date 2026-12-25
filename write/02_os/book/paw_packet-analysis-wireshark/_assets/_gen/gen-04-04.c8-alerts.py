# 04-04 C8 — 협상 조건을 두 번 어긋나게 했을 때 선에 남는 것. c8-alerts.pcap 의 Alert 두 줄 실측값만 쓴다.
# 타입 스펙: type-sequence — alt 결합 조각 두 구역(연결 1 cipher 불일치 · 연결 2 버전 불일치). focal 은 "ServerHello 없음".
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import seq, text_w, kr, ACC, INFO, BAD

d = seq("C8", "C8 · 협상이 서지 못한 두 연결",
        "연결 1에서 서버에 없는 cipher suite 만 제안하면 desc 40(handshake_failure), 연결 2에서 TLS 1.1 을 제안하면 desc 70(protocol_version)이 온다. 두 연결 모두 ServerHello(2) 없이 암호화 전 평문 2B Alert 레코드 하나로 끝난다.",
        "시작: s_client 조건 불일치 접속 2회 · 암호화 전 Alert 라 평문 2B 로 읽힙니다", 640)
d.rails(572)

def ghost12(cx, y, txt, c=ACC):
    w = text_w(txt, 12) + 28
    d.o.append(f'<rect x="{cx - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="4" fill="{c}12" stroke="{c}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    d.t(cx, y + 4, txt, 12, c, kr(txt), "middle", 600)

FX, FW = 104, 648
d.frame(FX, 172, FW, 320, "ALT", "[연결 1 · cipher 불일치 · s_client -cipher ECDHE-...]")
d.msg("클라이언트", "서버", "1a ClientHello (TLS 1.2)", 232, INFO, "info",
      sub="프레임 5 · 서버는 AES128-SHA 만 허용")
d.msg("서버", "클라이언트", "2a Alert · 프레임 7", 300, BAD, "bad",
      sub="level 2(fatal) · desc 40 handshake_failure · 평문 2B")
d.divider(FX, 338, FW, "[연결 2 · 버전 불일치 · s_client -tls1_1 · SECLEVEL=0]")
d.msg("클라이언트", "서버", "1b ClientHello (TLS 1.1)", 396, INFO, "info",
      sub="프레임 15 · 서버는 TLS 1.2 만 허용")
d.msg("서버", "클라이언트", "2b Alert · 프레임 17", 460, BAD, "bad",
      sub="level 2(fatal) · desc 70 protocol_version · 평문 2B")
ghost12(428, 532, "두 연결 모두 ServerHello(2) 없음 · 암호화 전 중단", ACC)
d.legend(592, [("공통 단서", ACC), ("평문 Alert 레코드", BAD), ("클라이언트 제안", INFO)])
d.save("04-04.c8-alerts.svg")
