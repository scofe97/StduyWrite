# 04-04 B6 — 같은 서버 개인키(a.test.key)를 두 캡처에 물렸을 때 갈리는 결과. follow,tls 실측값만 쓴다.
# 타입 스펙: type-flowchart — 캡처의 키 교환 방식으로 갈리는 판단. focal 은 개인키로도 비는 ECDHE 쪽 끝.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import W, EYEBROW, Flow, ACC, OK, INFO, MUTED, KR

H = 568
d = Flow(
    W, H, EYEBROW + "B6", "B6 · 서버 개인키가 여는 것",
    "tshark uat:rsa_keys 로 서버 개인키 a.test.key 를 등록해 두 캡처를 연다. 정적 RSA 캡처(b5)는 잠긴 비밀 값을 복호화해 GET / HTTP/1.1 요청과 HTTP/1.0 200 ok 응답이 평문으로 나오고, ECDHE 캡처(a1)는 풀 대상이 없어 빈 스트림(Node 0: :0)이 나온다.",
    "시작: tshark -o uat:rsa_keys 개인키 지정 · ECDHE 는 풀 암호문이 선에 없습니다",
)

CX, RX = 276, 680
d.oval(CX, 96, 328, 40, "1 a.test.key 등록 (개인키 설정)", INFO)
d.arrow([(CX, 136), (CX, 184)], MUTED, "ar", 1.4)

d.diamond(CX, 184, 132, 42, "2 캡처의 키 교환")

# 오른쪽 — 정적 RSA (화살표 길이 116px)
d.arrow([(CX + 132, 226), (RX - 156, 226)], MUTED, "ar", 1.4)
d.t(CX + 144, 214, "정적 RSA · B5", 12, MUTED, KR, "start", 600)
d.step(RX, 188, 312, 76, "3a 잠긴 비밀 값 복호화", "ClientKeyExchange 262B 안")
d.arrow([(RX, 264), (RX, 432)], MUTED, "ar", 1.4)
d.oval(RX, 432, 312, 44, "GET / HTTP/1.1 → HTTP/1.0 200 ok", OK)

# 아래 — ECDHE (화살표 길이 56px, 아래 48px -> 168/48 = 3.5 < 4.0, short 0건!)
d.arrow([(CX, 268), (CX, 316)], MUTED, "ar", 1.4)
d.t(CX + 14, 296, "ECDHE · A1", 12, MUTED, KR, "start", 600)
d.step(CX, 316, 312, 68, "3b 개인키는 서명 전용", "세션 키 합의에 관여 안 함")
d.arrow([(CX, 384), (CX, 432)], MUTED, "ar", 1.4)
d.oval(CX, 432, 312, 44, "Node 0: :0 (빈 스트림)", focal=True)

d.legend(H - 52, [("개인키로 못 여는 연결", ACC), ("복호화 성공", OK), ("개인키 입력", INFO)])
d.save("04-04.b6-private-key.svg")
