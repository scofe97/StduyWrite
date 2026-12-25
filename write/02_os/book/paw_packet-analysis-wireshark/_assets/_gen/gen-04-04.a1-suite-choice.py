# 04-04 A1 — 클라이언트가 제안한 27개 suite(+SCSV 1개) 중 서버가 무엇을 고르나. 실측값(a1-handshake.pcap)만 쓴다.
# 타입 스펙: type-sequence — 두 주체 사이의 시간순 메시지. focal 은 1순위를 건너뛴 ServerHello 선택 하나.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import seq, text_w, kr, ACC, INFO, WARN

d = seq("A1", "A1 · 서버는 1순위를 고르지 않는다",
        "ClientHello 가 cipher suite 27개와 SCSV(0x00ff) 1개를 제안하며 1순위는 ECDHE_ECDSA 계열이다. 서버 인증서가 RSA 키라 ECDSA 서명을 할 수 없어, 서버는 그 계열을 건너뛰고 0xc030 을 고른다.",
        "시작: s_client -tls1_2 접속 · 서버 선택 범위는 인증서 키 종류가 좁힙니다", 476)
d.rails(408)

def state12(a, txt, y, c):
    x = d.LX[a]; w = text_w(txt, 12) + 24
    d.o.append(f'<rect x="{x - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
    d.t(x, y + 4, txt, 12, c, kr(txt), "middle", 600)

d.msg("클라이언트", "서버", "1 ClientHello", 200, INFO, "info",
      sub="프레임 5 · cipher suite 27개 + SCSV 1개 · 1순위 ECDHE_ECDSA")
state12("서버", "2a 인증서 키 = RSA", 256, WARN)
state12("서버", "2b ECDSA 계열 건너뜀", 292, WARN)
d.msg("서버", "클라이언트", "3 ServerHello · 0xc030", 360, ACC, "acc",
      sub="프레임 7 · TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384")
d.legend(428, [("서버가 고른 cipher suite", ACC), ("클라이언트 제안", INFO), ("선택을 좁히는 조건", WARN)])
d.save("04-04.a1-suite-choice.svg")
