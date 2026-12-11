# 00-03 §6 토큰 하나가 인증서가 되기까지.
# 값 근거(본문 00-03 §6, Istio 보안 문서 Identity provisioning·1.32.0 소스 secretcache.go·ca/server.go):
#   - 경로: /var/run/secrets/kubernetes.io/serviceaccount/ (토큰 페이로드 sub: system:serviceaccount:istioinaction:default, 본문 §6 JSON 과 같은 글자).
#   - 개인 키: 파일럿 에이전트가 시작할 때 만든다(Istio 보안 문서 Identity provisioning). 토큰은 파드 볼륨에 마운트된 파일이지 API 호출이 아니다.
#   - 다섯 걸음: 1. SA 토큰 할당 → 2. token + CSR (SAN URI = spiffe://cluster.local/ns/istioinaction/sa/default) 전송 →
#     3. Istio CA 가 TokenReview API 검증 → 4. 서명된 X.509 인증서 응답 → 5. 파일럿 에이전트가 Envoy SDS 로 전달.
# 타입 스펙: type-sequence — 참여자 사이 시간 순 주고받기가 논점이다. 레인 + 메시지, 상태는 칩으로.
#           축약: Seq 서브클래스로 한글 폰트와 크기를 분기하고, 호출자를 확인하는 걸음(CA 의 TokenReview)에 accent 를 건다.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, INFO, PAPER, PAPER2, RULE, KR, MONO

W, H = 1000, 732


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


class KrSeq(Seq):
    def lanes(s, names, y0=104, lane_w=216):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 50, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 14, INK, kr(nm), "middle", 600)
            s.t(x, y0 + 41, sub, 13, MUTED, kr(sub))
        s.lane_top = y0 + 50
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        d_dir = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * d_dir} {y} L {x2 - 12 * d_dir} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.mask(mx, y - 9, label)
        s.t(mx, y - 9, label, 13, c, kr(label), "middle", 600)
        if sub:
            s.mask(mx, y + 18, sub)
            s.t(mx, y + 18, sub, 13, MUTED, kr(sub))

    def mask(s, cx, ty, txt, anchor="middle"):
        w = sum(13 if "가" <= ch <= "힣" else 8 for ch in txt) + 12
        x0 = cx - w / 2 if anchor == "middle" else cx - 6
        s.o.append(f'<rect x="{x0}" y="{ty - 14}" width="{w}" height="20" fill="{PAPER}"/>')

    def selfmsg(s, a, label, y, c=MUTED, sub=None):
        x = s.LX[a]
        s.path(f"M {x + 10} {y - 10} L {x + 58} {y - 10} L {x + 58} {y + 10} L {x + 13} {y + 10}", c, 1.4, m="ar")
        s.t(x + 68, y - 4, label, 13, c, kr(label), "start", 600)
        if sub:
            s.mask(x + 68, y + 16, sub, "start")
            s.t(x + 68, y + 16, sub, 13, MUTED, kr(sub), "start")

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = sum(13 if "가" <= ch <= "힣" else 8 for ch in txt) + 22
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 5, txt, 13, c, kr(txt))


d = KrSeq(W, H, "ISTIO IN ACTION · 00-03 §6",
          "쿠버네티스가 준 토큰이 SPIFFE 신원이 된다",
          "파드에 마운트된 토큰이 CA 까지 따라가고, 에이전트는 설정된 네임스페이스·서비스 어카운트로 SPIFFE ID 를 만들어 CSR 에 담는다. "
          "CA 가 토큰에서 확인한 ns·sa 로 SAN 을 정해 서명하고, Envoy 가 SDS 로 인증서를 받아 간다.",
          "색이 붙은 걸음이 CA 가 토큰으로 호출자를 확인하는 자리입니다")

d.lanes([("쿠버네티스", "API 서버"),
         ("파일럿 에이전트", "사이드카 안"),
         ("Istio CA", "istiod 안"),
         ("Envoy 프록시", "service proxy")], y0=104, lane_w=216)
d.rails(594)

d.msg("쿠버네티스", "파일럿 에이전트", "1. 토큰 파일 마운트", 200, MUTED, "ar", sub="/var/run/secrets/tokens/istio-token")
d.selfmsg("파일럿 에이전트", "개인 키 · CSR 조립", 262, MUTED, sub="SPIFFE ID 는 설정된 ns·sa 로")
d.msg("파일럿 에이전트", "Istio CA", "2. token + CSR", 328, MUTED, "ar", sub="SAN URI: .../sa/default")
d.msg("Istio CA", "쿠버네티스", "3. TokenReview API", 388, ACC, "acc", sub="토큰의 ns·sa 로 SAN 확정")
d.msg("쿠버네티스", "Istio CA", "유효", 448, MUTED, "ar", dash="5 4")
d.msg("Istio CA", "파일럿 에이전트", "4. X.509 SVID", 506, MUTED, "ar", sub="검증 성공 뒤 서명 응답")
d.msg("파일럿 에이전트", "Envoy 프록시", "5. SDS 로 전달", 568, MUTED, "ar", sub="Envoy 가 요청 · 인증서와 키 전달")

d.state("Envoy 프록시", "mTLS 가능", 620, INFO)

d.t(24, 660, "토큰의 페이로드는 고칠 수 없다 — 고치면 서명 검증에 실패한다", 13, SOFT, KR, "start")
d.legend(680, [("호출자를 확인하는 걸음", ACC), ("부트스트랩이 끝난 상태", INFO)])
d.save("00-03.bootstrap-steps.svg")
print("ok bootstrap-steps")
