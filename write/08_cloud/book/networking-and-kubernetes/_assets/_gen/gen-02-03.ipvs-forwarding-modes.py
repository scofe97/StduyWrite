# 02-03.ipvs-forwarding-modes — IPVS 세 포워딩 방식이 패킷의 어느 부분을 바꾸는가
# 본문 요구: NAT 는 IP 주소 재작성, DR 은 IP 그대로 목적지 MAC 만 재작성,
#           IP 터널링(IPIP)은 원본 IP 데이터그램(IP 헤더·페이로드, MAC 미포함)을 새 IP 헤더로 감싼다.
# 타입 스펙: type-dp-security-matrix — 행 = 포워딩 방식, 열 = 패킷 구성부.
import sys; sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, PAPER2, KR, MONO

W, H = 920, 572
d = D(W, H, "IPVS · FORWARDING MODES",
      "세 포워딩 방식은 패킷의 어느 부분을 바꾸는가",
      "NAT 는 IP 헤더를, DR 은 목적지 MAC 헤더만 바꾸고, "
      "IP 터널링(IPIP)은 원본 IP 데이터그램(IP 헤더·페이로드)에 새 IP 헤더를 덧씌운다.",
      lead="바꾸는 층이 다르다 — NAT 는 L3 IP, DR 은 L2 MAC, IP 터널링은 L3 캡슐화")

X0, TXTX, CELLX = 20, 40, 344
CW, GAP, CH = 164, 16, 56
BANDS = [108, 244, 380]
BH = 120

ROWS = [
    ("NAT (kube-proxy 기본)", ["목적지 IP·포트 재작성", "응답도 로드밸런서 경유"],
     [("MAC 헤더", "IPVS 직접 변경 없음", INFO, CW),
      ("IP 헤더", "목적지 재작성", WARN, CW),
      ("페이로드", "그대로", INFO, CW)]),
    ("DR — Direct Routing", ["IP 그대로 · 목적지 MAC 만 교체", "응답은 클라이언트로 직행"],
     [("MAC 헤더", "목적지 MAC 재작성", ACC, CW),
      ("IP 헤더", "그대로", INFO, CW),
      ("페이로드", "그대로", INFO, CW)]),
    ("IP 터널링 (IPIP)", ["원본 IP 데이터그램에", "새 IP 헤더를 감싸 전송"],
     [("새 IP 헤더", "바깥에 캡슐화", WARN, CW),
      ("원본 IP 데이터그램", "IP 헤더 · 페이로드", INFO, CW * 2 + GAP)]),
]

for y0, (name, lines, cells) in zip(BANDS, ROWS):
    ddx.band(d, y0, y0 + BH, name, x=X0, w=W - 2 * X0, focal=False)
    for i, ln in enumerate(lines):
        d.t(TXTX, y0 + 64 + i * 24, ddx.fit(ln, 12, CELLX - TXTX - 20, ln), 12, MUTED, KR, "start")
    x = CELLX
    for label, note, c, w in cells:
        y = y0 + 44
        if c is ACC:
            d.tone(x, y, w, CH, ACC, 6, "12", 1.4)
        else:
            d.box(x, y, w, CH, PAPER2, c, 1.1, 6)
        d.t(x + w // 2, y + 24, ddx.fit(label, 12, w - 16, label), 12, c, KR, "middle", 600)
        d.t(x + w // 2, y + 44, ddx.fit(note, 12, w - 16, note), 12,
            ACC if c is ACC else MUTED, KR)
        x += w + GAP

d.legend(516, [("IPVS 미변경 · 유지", INFO), ("L3 재작성 · 캡슐화 (NAT · IPIP)", WARN), ("L2 MAC 만 재작성 (DR)", ACC)])
d.save("02-03.ipvs-forwarding-modes.svg")
print("ok ipvs-forwarding-modes")
