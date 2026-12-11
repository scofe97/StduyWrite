# 00-04 §3 istioctl 이 15012 로 곧장 묻는 길.
# 본문: istioctl proxy-status·x internal-debug 는 에이전트를 거치지 않고 istiod 의 xDS 포트(15012)로
#       istio.io/debug/<이름> 요청을 보낸다. syncz·config_dump 는 StatusGen 이 답해 HTTP 디버그(ENABLE_DEBUG_ON_HTTP)를
#       꺼도 계속 되고, edsz·adsz·authorizationz 는 DebugGen 이 답해 끄면 xDS 로도 404 본문만 돌려준다(Istio 1.32.0 소스).
# 타입 스펙: type-sequence — 참여자 사이 시간 순 주고받기. 한글은 KR 스택, 응답은 점선 화살표.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, INFO, OK, KR, MONO

def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO

class KrSeq(Seq):
    def lanes(s, names, y0=104, lane_w=228):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, "#161B22", "rgba(191,192,192,0.22)", 1.0)
            s.t(x, y0 + 21, nm, 13, INK, KR, "middle", 600)
            s.t(x, y0 + 39, sub, 11, MUTED, fam_of(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 10, label, 13, c, fam_of(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 13, MUTED, fam_of(sub))

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = sum(13 if "가" <= ch <= "힣" else 7.5 for ch in txt) + 24
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 5, txt, 13, c, fam_of(txt), "middle", 600)

W, H = 960, 472
d = KrSeq(W, H, "ISTIO IN ACTION · 00-04 §3",
          "istioctl 은 15012 로 곧장 묻는다",
          "istioctl 이 istiod 의 15012 로 syncz 를 묻고 프록시별 configStatus 를 받는 순서와, "
          "edsz 질의가 HTTP 디버그를 끈 뒤 404 본문만 돌려받는 경우를 함께 보인다.",
          lead="파드 안 에이전트를 거치지 않고 istiod 의 xDS 포트로 곧장 갑니다")

d.lanes([("istioctl", "proxy-status · x internal-debug"),
         ("istiod", "xDS · 15012")], y0=104, lane_w=228)
d.rails(392)

d.msg("istioctl", "istiod", "xDS 요청 istio.io/debug/syncz", 200, ACC, "acc", sub="TLS 로 인증된 xDS 연결")
d.msg("istiod", "istioctl", "genericXdsConfigs", 264, MUTED, "ar", dash="5 3", sub="프록시별 configStatus · 보낸 nonce 와 확인받은 nonce")
d.state("istioctl", "모두 SYNCED 면 최신", 304, OK)
d.msg("istioctl", "istiod", "xDS 요청 istio.io/debug/edsz", 352, MUTED, "ar", sub="ENABLE_DEBUG_ON_HTTP=false 이면 404 본문뿐")

d.legend(424, [("끈 뒤에도 답하는 질의", ACC), ("최신 동기화 판정", OK), ("끄면 404 본문만 받는 질의", MUTED)])
d.save("00-04.agent-to-pilot.svg")
print("ok 00-04.agent-to-pilot")
