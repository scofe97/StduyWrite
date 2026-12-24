# 06-04 §4 — ndots:5 때문에 외부 이름 하나에 질의가 여섯 번 나간다.
# 원문 근거: 원서 6장 p.39-40 Example 6-26 의 여섯 줄을 그대로 옮긴다 — example.com.default.svc.cluster.local /
#            .svc.cluster.local / .cluster.local / .c.belamaric-com.internal / .google.internal /
#            example.com. "five failed queries were made before the final successful sixth query.
#            Each one of these was initiated by the client, sent over the network, processed, and
#            responded to by CoreDNS." (p.40)
# 타입 스펙: type-sequence — 두 주체 사이의 시간순 왕복이고, 되풀이되는 실패 다섯이 논지다.
#           프리미티브의 mono 하드코딩을 SeqKR 로 덮는다(계약 §프리미티브가 한글을 mono 로 내보내는 자리).
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, BAD, OK, INK, PAPER2, RULE, KR, MONO


def _kr(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


class SeqKR(Seq):
    def lanes(s, names, y0=104, lane_w=220):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 13, INK, KR, "middle", 600)
            s.t(x, y0 + 40, sub, 12, MUTED, _kr(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        dr = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dr} {y} L {x2 - 12 * dr} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 8, label, 12, c, _kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 16, sub, 12, MUTED, _kr(sub))


W, H = 880, 744
d = SeqKR(W, H, "LEARNING COREDNS · 06-04 §4",
          "외부 이름 하나에 질의가 여섯 번 나간다",
          "kubelet 이 ndots 를 5 로 두어 점이 다섯보다 적은 이름에 검색 경로를 붙인다. "
          "example.com 은 점이 하나라 다섯 번 NXDOMAIN 을 받고 여섯 번째에 성공한다.",
          "실선은 질의 요청, 점선은 CoreDNS 응답 — 여섯 번 모두 네트워크 왕복입니다")

d.lanes([("파드 안 클라이언트", "ndots:5"),
         ("클러스터 DNS", "CoreDNS")], y0=104, lane_w=224)
d.rails(620)

tries = [
    ("1 · example.com.default.svc.cluster.local", BAD, "NXDOMAIN · 실패"),
    ("2 · example.com.svc.cluster.local", BAD, "NXDOMAIN · 실패"),
    ("3 · example.com.cluster.local", BAD, "NXDOMAIN · 실패"),
    ("4 · example.com.c.belamaric-com.internal (호스트 도메인)", BAD, "NXDOMAIN · 실패"),
    ("5 · example.com.google.internal (호스트 도메인)", BAD, "NXDOMAIN · 실패"),
    ("6 · example.com", ACC, "NOERROR · 성공"),
]
for i, (name, color, result) in enumerate(tries):
    y_req = 184 + i * 76
    y_res = y_req + 32
    mk = "acc" if color is ACC else "bad"
    d.msg("파드 안 클라이언트", "클러스터 DNS", name, y_req, color, mk=mk)
    d.msg("클러스터 DNS", "파드 안 클라이언트", result, y_res, color, mk=mk, dash="5 4")

d.t(20, 650, "검색 경로 네 항목 · 4~5번은 GCP 호스트 도메인 · 접미사 다섯", 13, MUTED, KR, "start")
d.t(20, 674, "짧은 이름의 편의 · 외부 호출 워크로드의 CoreDNS · 네트워크 부하 급증", 13, MUTED, KR, "start")

d.legend(696, [("헛도는 왕복 다섯 (NXDOMAIN)", BAD), ("성공하는 여섯째 (NOERROR)", ACC)])
d.save("06-04.ndots-fanout.svg")
