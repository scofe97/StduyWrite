# 04-02.chapter-overview — 이 편을 "입력 줄 → 출력 줄 → 버퍼 크기 → 전송 순서 → 정책 경계" 다섯 박자로 읽는 지도
# 박자마다 문제를 하나 세우고 그 해결과 남는 문제로 다음 박자에 넘긴다. 입력 줄 박자는 본문에서 세 절로 갈린다.
# 타입 스펙: type-process — 단계마다 같은 의미 슬롯이 같은 자리에 반복된다("Stage framework with semantic slots").
#           화살표는 읽는 순서다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INK, MUTED, SOFT, RULE, INFO, KR, MONO

W, H = 1000, 424
X0, GAP, CARD_Y, CARD_H = 18, 16, 136, 196
N = 5
CARD_W = (W - 36 - GAP * (N - 1)) / N  # 180px

d = D(W, H, "CHAPTER MAP · 04-02",
      "줄은 어디에 서고 누가 먼저 나가는가 — 다섯 박자 지도",
      "04-02 편의 전체 구조. 입력 큐와 출력 큐에서 출발해 버퍼 크기와 패킷 스케줄링을 거쳐 정책 경계에 닿는다.",
      lead="입력 줄 → 출력 줄 → 버퍼 크기 → 전송 순서 → 정책 경계")

CARDS = [
    ("§1–3", "입력 줄",  "패브릭 속도 한계",  INFO, ["N배면 누적 없음", "느리면 HOL 막힘", "VOQ로 목적지 분리"]),
    ("§4",   "출력 줄",  "가속해도 안 줄어듦", INFO, ["출력 링크는 하나", "꼬리 버리기", "AQM 선제 알림"]),
    ("§5",   "버퍼 크기", "버퍼는 소금",      ACC,  ["소수 흐름 RTT×C", "다수 흐름 ÷√N", "버퍼블로트 지연"]),
    ("§6",   "전송 순서", "스케줄링 4규율",   INFO, ["FIFO · 우선순위", "라운드 로빈 · WFQ", "일 보존 · 비선점"]),
    ("§7",   "정책 경계", "기술에서 정책으로", INFO, ["ISP 클래스 분류", "망 중립성 3원칙", "2025 명령 취소"]),
]

for i, (tag, title, sub, c, items) in enumerate(CARDS):
    x = X0 + (CARD_W + GAP) * i
    cx = x + CARD_W / 2
    d.t(cx, 120, tag, 12, MUTED, MONO, "middle", 600)
    d.tone(x, CARD_Y, CARD_W, CARD_H, c, 6, "12", 1.4 if c == ACC else 1.1)
    d.t(cx, 168, title, 15, c, KR, "middle", 600)
    d.line(x + 14, 184, x + CARD_W - 14, 184, f"{c}44", 0.9)
    d.t(cx, 208, sub, 13, INK, KR, "middle", 600)
    for j, item in enumerate(items):
        d.t(cx, 240 + j * 26, item, 13, MUTED, KR, "middle")
    if i < N - 1:
        d.path(f"M {x + CARD_W + 2} {CARD_Y + CARD_H / 2} L {x + CARD_W + GAP - 3} {CARD_Y + CARD_H / 2}",
               MUTED, 1.4, m="ar")

d.t(W / 2, 360, "핵심 균형 — 버퍼는 소금 · 적정량은 보호 · 과잉은 지연", 13, MUTED, KR)
d.legend(376, [("흐름 전개", INFO), ("핵심 균형점", ACC)])
d.save("04-02.chapter-overview.svg")
