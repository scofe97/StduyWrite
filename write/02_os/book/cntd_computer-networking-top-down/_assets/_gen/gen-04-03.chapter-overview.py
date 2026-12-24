# 04-03.chapter-overview — 이 편을 "헤더 20B → 인터페이스·서브넷 → CIDR → DHCP → NAT·방어" 다섯 박자로 읽는 지도
# 카드의 절 번호·이름·한 줄·항목 셋은 본문 각 절의 `>` 요약과 핵심 요약에서 가져왔다. 없는 사실은 넣지 않았다.
# 타입 스펙: type-process — 단계마다 같은 의미 슬롯(절 번호 · 이름 · 한 줄 · 항목 셋)이 같은 자리에 반복된다
#           (semantic-patterns 의 "Stage framework with semantic slots"). 화살표는 읽는 순서다.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, ACC, INK, MUTED, SOFT, RULE, OK, INFO, KR, MONO

W, H = 1000, 424
X0, GAP, CARD_Y, CARD_H = 16, 16, 132, 200
N = 5
CARD_W = 180  # 16 + 5*180 + 4*16 = 980 (좌 16 · 우 20)

d = D(W, H, "CHAPTER MAP · 04-03",
      "IP — 데이터그램과 주소 — 다섯 박자로 읽는 지도",
      "04-03 편의 전체 구조. IPv4 헤더 20바이트와 단편화에서 출발해 인터페이스·서브넷 판정, CIDR 주소 집약, DHCP 자동 임대를 거쳐 NAT과 경계 검사 장치에 닿는다.",
      lead="헤더 20B → 인터페이스·서브넷 → CIDR 집약 → DHCP 임대 → NAT · 경계 방어")

CARDS = [
    ("§1", "헤더 20바이트", "누가 읽고 고치나", INFO,
     ["TTL · 체크섬 3B", "MTU 초과 시 단편화", "DF=1 이면 즉시 폐기"]),
    ("§2", "인터페이스·서브넷", "주소는 어디 붙나", ACC,
     ["호스트 아닌 인터페이스", "떼어 내 고립망 세기", "/23 경계 · 전달 방식 넷"]),
    ("§3", "CIDR 집약", "테이블을 줄이는 법", INFO,
     ["/20 → /23 여덟 분할", "예외는 최장 접두어 일치", "클래스 B 낭비 해소"]),
    ("§4", "DHCP 임대", "주소를 빌리는 절차", INFO,
     ["4단계 메시지 왕복", "T1 0.5 · T2 0.875 갱신", "이동 시 TCP 연결 끊김"]),
    ("§5", "NAT · 경계 방어", "사설 주소 나눠 쓰기", OK,
     ["WAN:포트 ↔ LAN:포트", "CGNAT 100.64.0.0/10", "방화벽 · IDS · IPS"]),
]

for i, (tag, title, sub, c, items) in enumerate(CARDS):
    x = X0 + (CARD_W + GAP) * i
    cx = x + CARD_W / 2
    d.t(cx, 118, tag, 11, SOFT, MONO)
    d.tone(x, CARD_Y, CARD_W, CARD_H, c, 6, "10", 1.4)
    d.t(cx, 166, title, 14, c, KR, "middle", 600)
    d.line(x + 14, 182, x + CARD_W - 14, 182, f"{c}44", 0.9)
    d.t(cx, 208, sub, 13, INK, KR, "middle", 600)
    for j, item in enumerate(items):
        d.t(cx, 240 + j * 28, item, 13, MUTED, KR, "middle")
    if i < N - 1:
        ay = CARD_Y + CARD_H / 2
        d.path(f"M {x + CARD_W + 2} {ay} L {x + CARD_W + GAP - 3} {ay}", MUTED, 1.4, m="ar")

d.t(W / 2, 356, "주소는 인터페이스에 붙고, 계층 집약이 포워딩 표 크기를 정함", 13, MUTED, KR)
d.legend(380, [("단계 전개", INFO), ("이 편의 중심", ACC), ("공유 · 경계 방어", OK)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.chapter-overview.svg"
d.save(out)
print("→", out)
