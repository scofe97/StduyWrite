# 02-01 §1 — egress 기본 거부 + DNS(53) 허용 시 정책이 고른 파드와 고르지 않은 파드의 평가 경로 대조.
# 본문 근거: 이 노트 §1 「egress 기본 거부와 DNS」 (특정 연습 파드 이름 비노출).
# 타입 스펙: type-flowchart — Paired policy-evaluation traces(규칙 두 갈래 통과·차단 + 정책 미적용 경로 대조).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, PAPER, PAPER2, RULE, OK, BAD, INFO, KR, MONO

W, H = 920, 516
d = D(W, H, "CKS STUDY GUIDE · 02-01 §1",
      "egress 기본 거부 시 DNS 통과와 외부 HTTP 차단",
      "egress 정책이 고른 파드에서는 UDP/TCP 53 → CoreDNS 조회만 통과하고 "
      "TCP 80 → 외부 IP 호출은 차단되는 반면, egress 정책이 고르지 않은 파드는 모두 통과하는 경로를 대조한다.",
      "egress 기본 거부를 걸면 DNS 53 포트를 따로 열어야 이름 해석이 살아남습니다")


def oval(x, y, w, h, line1, line2, c, font2=KR):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{c}14" stroke="{c}" stroke-width="1.2"/>')
    if line2:
        d.t(x + w / 2, y + 24, line1, 13, c, KR, "middle", 600)
        d.t(x + w / 2, y + 44, line2, 12, MUTED, font2)
    else:
        d.t(x + w / 2, y + h / 2 + 5, line1, 13, c, KR, "middle", 600)


def step(x, y, w, h, title, sub, font1=KR, font2=KR):
    d.box(x, y, w, h, PAPER2, RULE, 1.0)
    d.t(x + w / 2, y + 22, title, 13, INK, font1, "middle", 600)
    d.t(x + w / 2, y + 42, sub, 12, MUTED, font2)


# 경로 A: egress 정책이 고른 파드
d.box(16, 96, 888, 216, INFO + "08", INFO + "55", 0.9)
d.t(32, 118, "경로 A · egress 정책이 고른 파드", 13, INFO, KR, "start", 600)

oval(28, 184, 168, 60, "A1 고른 파드", "egress 격리", INFO)
d.path("M 196 214 L 236 214", MUTED, 1.4, m="ar")

# 판단 마름모 (유일한 ACC focal — 내부 글자 여백을 넉넉히 확보)
DX, DY, DW, DH = 336, 214, 200, 88
d.o.append(f'<path d="M {DX} {DY - DH / 2} L {DX + DW / 2} {DY} L {DX} {DY + DH / 2} L {DX - DW / 2} {DY} Z" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(DX, DY - 4, "A2 목적지가 파드", 13, ACC, KR, "middle", 600)
d.t(DX, DY + 16, "UDP/TCP 53?", 13, ACC, MONO, "middle", 600)

# A-상단: DNS 통과
d.path(f"M {DX} {DY - DH / 2} L {DX} 152 L 516 152", OK, 1.6, m="ok")
d.t(426, 142, "예 · UDP/TCP 53", 12, OK, KR, "middle")
step(520, 126, 180, 52, "UDP/TCP 53 → CoreDNS", "53 허용", KR, KR)
d.path("M 700 152 L 748 152", OK, 1.6, m="ok")
oval(752, 128, 136, 48, "통과", None, OK)

# A-하단: HTTP 차단
d.path(f"M {DX} {DY + DH / 2} L {DX} 276 L 516 276", BAD, 1.6, m="bad")
d.t(426, 266, "아니오 · TCP 80", 12, BAD, KR, "middle")
step(520, 250, 180, 52, "TCP 80 → 외부 IP", "허용 규칙 없음", KR, KR)
d.path("M 700 276 L 748 276", BAD, 1.6, m="bad")
oval(752, 252, 136, 48, "차단", None, BAD)

# 경로 B: egress 정책이 고르지 않은 파드
d.box(16, 328, 888, 116, PAPER, RULE, 0.9)
d.t(32, 350, "경로 B · egress 정책이 고르지 않은 파드", 13, INK, KR, "start", 600)

oval(28, 368, 168, 60, "B1 고르지 않은 파드", "기본 비격리", INFO)
d.path("M 196 398 L 244 398", MUTED, 1.4, m="ar")
step(248, 372, 176, 52, "B2 정책 미적용", "셀렉터 불일치")
d.path("M 424 398 L 516 398", OK, 1.6, m="ok")
step(520, 372, 180, 52, "UDP/TCP 53 → CoreDNS", "TCP 80 → 외부 IP", KR, KR)
d.path("M 700 398 L 748 398", OK, 1.6, m="ok")
oval(752, 374, 136, 48, "모두 통과", None, OK)

d.legend(468, [("출발 파드", INFO), ("egress 판정", ACC), ("통과", OK), ("차단", BAD)])
d.save("02-01.egress-dns-trace.svg")
