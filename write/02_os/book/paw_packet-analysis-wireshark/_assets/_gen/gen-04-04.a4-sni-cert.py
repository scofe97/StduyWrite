# 04-04 A4 — 같은 a.test:4433 에 SNI 만 바꿔 두 번 붙었을 때 갈리는 것. a3-sni.pcap·s_client 실측값만 쓴다.
# 타입 스펙: type-flowchart — 평문 ClientHello 전송 후 서버 내부에서 SNI 값으로 인증서를 가르는 판단 하나. focal 은 그 판단(마름모).
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import W, EYEBROW, Flow, ACC, OK, INFO, MUTED, RULE, KR, MONO

H = 456
d = Flow(
    W, H, EYEBROW + "A4", "A4 · SNI 가 인증서를 고른다",
    "접속 주소와 포트는 a.test:4433 하나로 같고 s_client 의 -servername(SNI) 만 a.test·b.test 로 바꾼다. 평문 ClientHello 를 받은 s_server 가 내부에서 SNI 값으로 인증서를 고르며 cipher suite(0xc030) 는 두 연결이 같다.",
    "SNI 는 ClientHello 평문으로 전달되고 인증서 선택은 서버 내부에서 분기됩니다",
)

# 왼쪽 존: 암호화 시작 전 평문 ClientHello
d.tone(24, 108, 240, 276, INFO, 8, "0a", 1.0)
d.t(40, 130, "암호화 시작 전 · 평문 전송", 12, INFO, KR, "start", 600)
d.step(144, 212, 212, 76, "1 ClientHello (s_client)", "-servername · -tls1_2")

# 오른쪽 존: 서버 내부 분기 영역
d.o.append(f'<rect x="284" y="108" width="572" height="276" rx="8" fill="rgba(245,245,245,0.02)" stroke="{RULE}" stroke-width="1" stroke-dasharray="4 4"/>')
d.t(300, 130, "tls-server 내부 처리 (s_server :4433)", 12, MUTED, KR, "start", 600)

# 평문 → 서버 마름모 (길이 62px)
d.arrow([(250, 250), (312, 250)], INFO, "info", 1.5)

d.diamond(408, 206, 96, 44, "2 SNI 값 분기", focal=True)

# 두 갈래 — 오른쪽으로 나가 위·아래로 꺾음 (충분한 수평 여백 72px 확보)
d.arrow([(504, 250), (540, 250), (540, 184), (612, 184)], MUTED, "ar", 1.4)
d.arrow([(540, 250), (540, 316), (612, 316)], MUTED, "ar", 1.4)
d.t(572, 172, "a.test", 12, MUTED, MONO, "middle", 600)
d.t(572, 338, "b.test", 12, MUTED, MONO, "middle", 600)

d.step(730, 146, 232, 76, "3a CN = a.test", "기본 -cert a.test.crt", c=OK)
d.step(730, 278, 232, 76, "3b CN = b.test", "-servername b.test · -cert2", c=OK)
d.t(730, 254, "cipher suite 0xc030 동일", 12, MUTED, KR, "middle", 600)

d.legend(H - 48, [("서버 내부 인증서 분기", ACC), ("내보낸 인증서", OK), ("평문 전송 구간", INFO)])
d.save("04-04.a4-sni-cert.svg")
