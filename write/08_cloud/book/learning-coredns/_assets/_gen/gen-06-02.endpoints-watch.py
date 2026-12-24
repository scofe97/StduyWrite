# 06-02 §3 — 파드 하나의 상태 변화가 옛 Endpoints 객체 전체 전송을 부른다.
# 본문 근거: 이 노트 §3 「Endpoints 비용과 Slice」.
# 원문 근거: 원서 6장 p.17 "a single Endpoints resource contains all of the endpoint addresses, both ready and not,
#            for a single service" / "watch will send the resource data whenever the resource changes.
#            For Endpoints, this means that every time a pod for the specific service is create,
#            destroyed, or transitions between ready and not ready, the entire Endpoints object will
#            be sent." / "larger Endpoints are sent to watchers more often than smaller Endpoints" /
#            규모는 "very large services containing several thousand backends" (p.17).
# 현행 근거: Kubernetes 문서 service.md Over-capacity endpoints (1000개 초과 시 truncated), EndpointSlice 로 전환.
# 타입 스펙: type-sequence — 세 주체 사이의 시간순 전달이고, 되풀이되는 전체 전송이 논지다.
#           프리미티브의 mono 하드코딩을 SeqKR 로 덮는다(계약 §프리미티브가 한글을 mono 로 내보내는 자리).
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, BAD, WARN, INK, PAPER2, RULE, KR, MONO, PAPER


def _kr(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


class SeqKR(Seq):
    def lanes(s, names, y0=104, lane_w=210):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 46, PAPER2, RULE, 1.0)
            s.t(x, y0 + 20, nm, 13, INK, KR, "middle", 600)
            s.t(x, y0 + 38, sub, 12, MUTED, _kr(sub))
        s.lane_top = y0 + 46
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        dr = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dr} {y} L {x2 - 12 * dr} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 10, label, 13, c, _kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 17, sub, 12, MUTED, _kr(sub))

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = len(txt) * 14.0 + 26
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 5, txt, 13, c, _kr(txt))


W, H = 880, 700
d = SeqKR(W, H, "LEARNING COREDNS · 06-02 §3",
          "하나가 바뀌면 객체가 통째로 온다",
          "옛 Endpoints 자원 하나가 서비스 하나의 주소를 준비 여부와 무관하게 전부 담는다. "
          "그 안의 파드가 하나만 바뀌어도 watch 는 객체 전체를 다시 보낸다.",
          "붉은 화살표 하나가 객체 전체입니다")

d.tone(672, 24, 188, 28, WARN, 6, "18", 1.1)
d.t(766, 43, "옛 Endpoints API 기준", 12, WARN, KR, "middle", 600)


# dd.state 는 상자 폭을 ASCII 기준(len*7px)으로 잡아 한글이 넘치고,
# 채움이 반투명이라 레인 점선이 글자 사이로 비친다. 12px 한글 폭으로 가린다.
def chip(a, txt, y, c):
    x = d.LX[a]
    w = sum(12.0 if "\uac00" <= ch <= "\ud7a3" else 7.4 for ch in txt) + 24
    for f, st, sw in ((PAPER, "none", 0), (c + "22", c, 1.1)):
        d.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
                   f'fill="{f}" stroke="{st}" stroke-width="{sw}"/>')
    d.t(x, y + 5, txt, 12, c, KR, "middle", 600)


d.lanes([("백엔드 파드 하나", "backend #1"),
         ("API 서버", "Endpoints 객체"),
         ("CoreDNS", "kubernetes plugin")], y0=104, lane_w=240)
d.rails(512)

d.msg("백엔드 파드 하나", "API 서버", "ready 로 바뀜", 196, MUTED, sub="단일 주소 상태 변경")
chip("API 서버", "Endpoints 객체 갱신", 252, WARN)
d.msg("API 서버", "CoreDNS", "전체 주소 목록 전송", 312, BAD, mk="bad",
      sub="watch · 바뀐 하나가 아니라 객체 전체")
d.msg("백엔드 파드 하나", "API 서버", "다른 파드가 또 바뀜", 376, MUTED, dash="5 4",
      sub="백엔드가 많을수록 잦아짐")
d.msg("API 서버", "CoreDNS", "객체 전체 재전송 반복", 432, BAD, mk="bad", dash="5 4",
      sub="바뀔 때마다 전체 전송 되풀이")
chip("CoreDNS", "메모리 · CPU 사용량 증가", 488, BAD)

d.t(20, 552, "객체 크기 · 변경 빈도 · 두 축이 함께 커짐 · 현행은 EndpointSlice 로 완화", 13, MUTED, KR, "start")
d.t(20, 576, "현행 Endpoints · 1000개 초과 시 잘림 · 헤드리스 미사용 시 noendpoints", 13, MUTED, KR, "start")
d.t(20, 600, "경로 단순화 · 실제 흐름은 파드 → kubelet → API 서버 → Endpoints 컨트롤러 → watch", 12, SOFT, KR, "start")

d.legend(648, [("객체가 다시 쓰이는 지점", WARN), ("전체가 전송되는 경로", BAD)])
d.save("06-02.endpoints-watch.svg")
