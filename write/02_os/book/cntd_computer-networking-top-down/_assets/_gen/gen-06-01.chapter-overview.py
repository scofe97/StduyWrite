# 타입 스펙: type-process — 단계마다 같은 의미 슬롯이 같은 자리에 반복된다("Stage framework with semantic slots").
# 06-01.chapter-overview — 여섯 링크 경로(§1) → 국소 복구(§2) → HW·SW 경계(§3) → 패리티·FEC(§4) → 체크섬·CRC(§5) 지도
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, INFO, KR, MONO

W, H = 1000, 384
X0, GAP, CARD_Y, CARD_H = 20, 20, 128, 184
N = 5
CARD_W = 172

d = D(W, H, "CHAPTER MAP · 06-01",
      "한 칸을 건너는 데 무엇이 필요한가 — 다섯 절의 전개 지도",
      "06-01 편의 전체 구조. 여섯 링크 경로에서 출발해 국소 복구 선택과 어댑터·CPU 경계를 지나 패리티·FEC와 계층별 체크섬·CRC 비교로 이어진다.",
      lead="경로 구조(§1) → 국소 복구(§2) → HW·SW 경계(§3) → 패리티·FEC(§4) → 체크섬·CRC(§5)")

CARDS = [
    ("§1", "여섯 링크 경로", "경계별 프레임 교체", INFO,
     ["노드 · 링크 · 프레임", "라우터·AP 재작성", "스위치 그대로 전달"]),
    ("§2", "국소 복구 선택", "1링크 vs 6링크", ACC,
     ["다섯 링크 서비스", "무선 ARQ 재전송", "많은 유선 생략"]),
    ("§3", "HW · SW 경계", "NIC 칩과 CPU 분담", INFO,
     ["NIC: 프레이밍·CRC", "CPU: 주소·인터럽트", "캡처 · 필터 경계"]),
    ("§4", "패리티 · FEC", "검출에서 정정으로", INFO,
     ["버스트 미검출 ~50%", "2D: 1비트 정정", "FEC 왕복 지연 절감"]),
    ("§5", "체크섬 · CRC", "구현과 보호 범위", INFO,
     ["체크섬 (오프로드)", "NIC: mod-2 CRC", "라우터 메모리 틈"]),
]

for i, (tag, title, sub, c, rows) in enumerate(CARDS):
    x = X0 + (CARD_W + GAP) * i
    cx = x + CARD_W / 2
    d.t(cx, 114, tag, 11, MUTED, MONO, "middle", 600)
    d.tone(x, CARD_Y, CARD_W, CARD_H, c, 6, "12" if c == ACC else "10", 1.5 if c == ACC else 1.2)
    d.t(cx, CARD_Y + 32, title, 14, c, KR, "middle", 600)
    d.line(x + 12, CARD_Y + 46, x + CARD_W - 12, CARD_Y + 46, f"{c}44", 0.9)
    d.t(cx, CARD_Y + 72, sub, 13, INK, KR, "middle", 600)
    for j, row in enumerate(rows):
        d.t(cx, CARD_Y + 104 + j * 28, row, 13, MUTED, KR, "middle")
    if i < N - 1:
        y_mid = CARD_Y + CARD_H / 2
        d.path(f"M {x + CARD_W + 2} {y_mid} L {x + CARD_W + GAP - 3} {y_mid}", MUTED, 1.4, m="ar")

d.legend(336, [("장 전개 단계", INFO), ("핵심 축 · 국소 복구", ACC)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-01.chapter-overview.svg"
d.save(out)
print("→", out)
