# 12-02 §1 — 암호가 어디서 풀리는가
# 구간마다 실린 것이 다르다는 게 요점이라, 경로 위에 구간별 라벨을 얹고 암호화 범위를
# 대괄호로 묶는다. 파드가 HTTPS 를 몰라도 되는 이유가 그 범위의 끝에서 나온다.
# 타입 스펙: type-architecture — 클라이언트 · L7 프록시 · 백엔드 파드 구성도. 구간 라벨이 암호 범위를 나눈다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, INK, PAPER2, KR, MONO

W, H = 920, 344
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-02",
    "프록시가 TLS 를 끝낸다",
    "클라이언트와 프록시 사이만 암호화되고, 프록시는 복호화한 HTTP 를 백엔드로 보낸다. "
    "인증서와 개인 키를 쥔 것이 프록시라서 그 자리에서 풀린다.",
    "spec.tls 에 붙인 Secret 하나가 이 구간을 덮는다",
)

def node(cx, cy, title, sub, w, h, c=None, focal=False):
    x, y = cx - w // 2, cy - h // 2
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
        tc, sc = ACC, ACC
    else:
        d.box(x, y, w, h, PAPER2, c, 1.1, 6)
        tc, sc = c, MUTED
    d.t(cx, cy - 4, title, 14, tc, KR, "middle", 600)
    d.t(cx, cy + 18, sub, 12, sc, KR, "middle")

CY = 168
node(108, CY, "클라이언트", "브라우저", 164, 80, INFO)
node(460, CY, "L7 프록시", "tls-example-com 보유", 216, 80, focal=True)
node(812, CY, "백엔드 파드", "평문 HTTP 만 처리", 164, 80, OK)

d.path(f"M 196 {CY} L 346 {CY}", ACC, 1.6, m="acc")
d.path(f"M 572 {CY} L 722 {CY}", OK, 1.6, m="ok")

d.chip(272, CY - 28, "HTTPS · 암호문", ACC, 12)
d.chip(648, CY - 28, "HTTP · 평문", OK, 12)

# 클라이언트 ~ 프록시 수평 대괄호
d.path("M 108 224 L 108 232 L 460 232 L 460 224", ACC, 1.3)
d.t(284, 256, "여기까지가 TLS 암호화 구간", 13, ACC, KR, "middle", 600)

d.legend(H - 52, [("암호문 구간", ACC), ("평문 구간", OK), ("클라이언트", INFO)])
d.save("12-02-tls-termination.svg")
print("ok")
