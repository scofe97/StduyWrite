# 12-02 §1 — cert-manager 발급 흐름: annotation 한 줄이 TLS Secret 이 되기까지
# 타입 스펙: type-sequence
# 레인 x 는 라벨 폭에 맞춰 직접 고정한다. 인접 레인 왕복이 많도록 API 서버를 cert-manager 왼쪽에 둔다.
# 축약: cert-manager 컨트롤러 여러 개와 ingress-shim 은 한 레인, 임시 solver 파드는 라벨로만 둔다.
# 근거: cert-manager docs usage/ingress·concepts/acme-orders-challenges·configuration/acme/http01, RFC 8555 §7.4·§8.3
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W = 1000
d = D(W, 936, "KUBERNETES IN ACTION · 12-02",
      "cert-manager 가 인증서를 발급하는 흐름",
      "Ingress kiada 의 annotation 에서 Certificate, CertificateRequest, Order, Challenge 가 차례로 생기고 "
      "ACME 서버가 HTTP-01 로 도메인을 확인한 뒤 Secret kiada-tls 가 만들어져 Ingress 컨트롤러가 TLS 를 종료한다.",
      "전제: ClusterIssuer letsencrypt (ACME · HTTP-01) 가 이미 있다")

def font(s):
    return KR if any('가' <= c <= '힣' for c in s) else MONO

LANES = [("op", 76, "운영자", "kubectl"), ("api", 332, "API 서버", "리소스"),
         ("cm", 562, "cert-manager", "ingress-shim 포함"), ("acme", 730, "ACME 서버", "Let's Encrypt"),
         ("ic", 912, "Ingress", "컨트롤러")]
X = {k: x for k, x, _, _ in LANES}
TOP, BOT = 92, 868
for k, x, name, sub in LANES:
    d.box(x - 68, TOP, 136, 48, PAPER2, RULE, 1.0)
    d.t(x, TOP + 21, name, 13, INK, font(name), "middle", 600)
    d.t(x, TOP + 39, sub, 13 if font(sub) == KR else 12, MUTED, font(sub))
    d.line(x, TOP + 54, x, BOT, RULE, 1.0, "3 6")

def msg(a, b, y, label, subs=(), c=MUTED, mk="ar", dash=None, at=None):
    x1, x2 = X[a], X[b]; s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 4 * s} {y} L {x2 - 4 * s} {y}", c, 1.5, m=mk, dash=dash)
    mx = at if at is not None else (x1 + x2) / 2
    d.t(mx, y - 8, label, 13, INK if c == MUTED else c, font(label), "middle", 600)
    for i, t in enumerate(subs):
        d.t(mx, y + 17 + i * 16, t, 13 if font(t) == KR else 12, MUTED, font(t))

msg("op", "api", 176, "Ingress kiada", ("cert-manager.io/cluster-issuer:", "letsencrypt", "secretName: kiada-tls", "hosts: kiada.example.com"))
msg("cm", "api", 252, "Certificate kiada-tls", ("dnsNames: kiada.example.com",))
msg("cm", "api", 304, "CertificateRequest", ("spec.request: CSR",))
msg("cm", "api", 356, "Order")
msg("cm", "acme", 396, "새 주문", ("kiada.example.com",), INFO, "info")
msg("acme", "cm", 456, "토큰", ("authorization 조회 뒤",), INFO, "info", "6 4")
msg("cm", "api", 508, "Challenge (HTTP-01)", ("임시 Ingress → solver",))
msg("cm", "acme", 568, "검증 요청", ("self check 통과 뒤",), INFO, "info")
msg("acme", "ic", 628, "GET :80", ("/.well-known/", "acme-challenge/<토큰>"), INFO, "info")
msg("acme", "cm", 712, "서명된 인증서", ("CSR 제출 뒤",), INFO, "info", "6 4")
msg("cm", "api", 772, "Secret kiada-tls", ("tls.crt · tls.key",), ACC, "acc")
msg("api", "ic", 832, "Secret kiada-tls", ("watch 로 읽음",), MUTED, "ar", None, 447)

d.o.append(f'<rect x="{X["ic"] - 44}" y="850" width="88" height="24" rx="4" fill="{PAPER}" stroke="{MUTED}" stroke-width="0.9"/>')
d.t(X["ic"], 867, "TLS 종료", 13, INK, KR, "middle", 600)

d.legend(888, [("ACME 서버와 주고받음", INFO), ("발급 결과", ACC)])
d.save("12-02-cert-manager-issuance-flow.svg")
print("ok")
