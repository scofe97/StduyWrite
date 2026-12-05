# 12-02 §1 — 암호가 어디서 풀리는가
# 구간마다 실린 것이 다르다는 게 요점이라, 경로 위에 구간별 라벨을 얹고 암호화 범위를
# 대괄호로 묶는다. 파드가 HTTPS 를 몰라도 되는 이유가 그 범위의 끝에서 나온다.
# 타입 스펙: type-architecture.md — 클라이언트 · L7 프록시 · 백엔드 파드 구성도. 구간 라벨이 암호 범위를 나눈다.
#           2026-08-29 정정: type-data-flow 로 적었으나 그 정본은 역할 레인 1~4 × 단계 열 ×
#           타입 있는 페이로드 칩이 입력 계약인 데이터 플랫폼 전용 타입이다. 이 그림에 레인은 없다.
#           type-architecture 의 Best for 에 "data-flow diagrams" 가 그대로 들어 있다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, SOFT, INK, KR, MONO
import ddx

d = D(1000, 560, "KUBERNETES IN ACTION · 12-02",
      "프록시가 TLS 를 끝낸다",
      "클라이언트와 프록시 사이만 암호화되고, 프록시는 복호화한 HTTP 를 백엔드로 보낸다. "
      "인증서와 개인 키를 쥔 것이 프록시라서 그 자리에서 풀린다.",
      "spec.tls 에 붙인 Secret 하나가 이 구간을 덮는다")

ddx.node(d, 106, 300, "클라이언트", "브라우저", 164, 84, INFO)
ddx.node(d, 500, 300, "L7 프록시", "인증서·개인 키를 쥔다", 216, 84, focal=True)
ddx.node(d, 894, 300, "백엔드 파드", "HTTPS 를 몰라도 된다", 164, 84, OK)
d.path("M 192 300 L 386 300", ACC, 1.6, m="acc")
d.path("M 612 300 L 806 300", OK, 1.6, m="ok")
d.chip(290, 272, "HTTPS  ·  암호문", ACC, 11)
d.chip(710, 272, "HTTP  ·  평문", OK, 11)

d.path("M 106 358 L 106 366 L 500 366 L 500 358", ACC, 1.3)
d.t(303, 386, "여기까지가 암호화 구간", 11, ACC, KR)
d.t(24, 424, "TLS 의 보장 셋: 암호화 · 무결성 · 신원 확인 · 신원 확인은 인증서의 몫 → Secret 에 인증서와 개인 키 둘 다 필요",
     11, MUTED, KR, "start")
d.t(24, 446, "Ingress 하나의 여러 서비스 → Secret 하나로 전부 HTTPS 보호 · 백엔드는 평문만 처리해도 충분",
     11, MUTED, KR, "start")
d.legend(482, [("암호문 구간", ACC), ("평문 구간", OK), ("양 끝", INFO)])
d.save("12-02-tls-termination.svg")
print("ok")
