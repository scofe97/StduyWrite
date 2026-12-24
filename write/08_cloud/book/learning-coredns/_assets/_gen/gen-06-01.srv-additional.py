# 06-01 §6 — 원서 SRV 응답에 ADDITIONAL 이 있어 뒤따를 A 조회를 아낀 예.
# 본문 근거: 이 노트 §6 「원서 예제는 A 조회를 함께 끝냅니다」.
# 원서 쪽: p.9 "The ADDITIONAL SECTION of the result from the SRV query contains the A records referred
#          to by the SRV record's targets. This allows them to be used immediately without any
#          additional lookups for those names." / Example 6-5 (엔드포인트 넷 · SRV 넷 · A 넷).
# 타입 스펙: type-sequence — 두 주체 사이의 시간순 왕복이고, 없어진 왕복 넷이 논지다.
#           프리미티브의 mono 하드코딩을 SeqKR 로 덮는다(계약 §프리미티브가 한글을 mono 로 내보내는 자리).
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, BAD, OK, INK, PAPER2, RULE, KR, MONO, PAPER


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
            s.box(x - lane_w / 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            s.t(x, y0 + 20, nm, 13, INK, KR, "middle", 600)
            s.t(x, y0 + 38, sub, 12, MUTED, _kr(sub))
        s.lane_top = y0 + 44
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


W, H = 880, 668
d = SeqKR(W, H, "LEARNING COREDNS · 06-01 §6",
          "SRV 응답은 A 도 함께 준다",
          "이 예제에서는 응답 1건에 ANSWER 의 SRV 와 ADDITIONAL 의 A 가 함께 실려 추가 조회 없이 바로 접속한다. "
          "아래 구분선 뒤는 ADDITIONAL 이 비어 있을 때 필요한 대안 경로다.",
          "주황 묶음이 응답 1건 · 붉은 점선은 ADDITIONAL 부재 시 대안 경로입니다")


# dd.state 는 상자 폭을 ASCII 기준(len*7px)으로 잡아 한글(11px)이 상자를 넘치고,
# 채움이 반투명이라 레인 점선이 글자 사이로 비친다. 이 책에서는 아래로 대신한다.
def chip(a, txt, y, c):
    x = d.LX[a]
    w = sum(12.0 if "\uac00" <= ch <= "\ud7a3" else 7.2 for ch in txt) + 24
    for f, st, sw in ((PAPER, "none", 0), (c + "22", c, 1.1)):
        d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="22" rx="4" '
                   f'fill="{f}" stroke="{st}" stroke-width="{sw}"/>')
    d.t(x, y + 5, txt, 12, c, KR)


d.lanes([("파드 안 클라이언트", "dnstools"),
         ("클러스터 DNS", "CoreDNS")], y0=104, lane_w=300)
d.rails(556)

d.msg("파드 안 클라이언트", "클러스터 DNS", "SRV 질의 (1회)", 188, MUTED,
      sub="_http._tcp.headless.default.svc.cluster.local")

# ANSWER + ADDITIONAL 을 응답 1건 묶음으로 표시 (레인 x=174, x=682 대칭)
d.tone(200, 224, 456, 148, ACC, 6, "0c", 1.2)
d.t(214, 244, "DNS 응답 1건 (ANSWER + ADDITIONAL 동봉)", 12, ACC, KR, "start", 600)
d.msg("클러스터 DNS", "파드 안 클라이언트", "ANSWER 구간 · SRV 4건", 280, MUTED,
      sub="우선순위 0 · 가중치 25 · 포트 80 · 대상 이름")
d.msg("클러스터 DNS", "파드 안 클라이언트", "ADDITIONAL 구간 · A 4건 동봉", 336, ACC, mk="acc",
      sub="대상 이름별 IP 주소 (10.5.104.3 외 셋)")

# 주황 응답 수신 직후 클라이언트 레인에 결합
chip("파드 안 클라이언트", "즉시 엔드포인트 접속", 404, OK)

# 구분선 및 대안 경로 영역 분리
d.line(24, 444, W - 24, 444, RULE, 1.0, "6 4")
d.t(428, 468, "대안 경로 · ADDITIONAL 구간 부재 시 (명세상 선택 사항)", 12, BAD, KR, "middle", 600)
d.msg("파드 안 클라이언트", "클러스터 DNS", "추가 A 질의 (엔드포인트별 4회)", 516, BAD, mk="bad", dash="5 4",
      sub="대상 이름 → IP 주소 개별 재조회 필요")

d.t(20, 588, "ADDITIONAL 동봉 시 추가 질의 왕복 절약 · 미동봉 시 대상별 A/AAAA 재조회", 13, MUTED, KR, "start")

d.legend(612, [("응답 1건 · ADDITIONAL 동봉", ACC), ("ADDITIONAL 부재 시 추가 질의", BAD), ("즉시 접속 가능 상태", OK)])
d.save("06-01.srv-additional.svg")
