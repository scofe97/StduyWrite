# 타입 스펙: type-layers — 세 장비가 어느 프로토콜 계층 헤더까지 열어 읽는지 나란히 비교한다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.4.3 Figure 6.24 와 Table 6.1
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, KR, MONO

W, H = 920, 492
d = D(W, H, "SECTION 6.4.3 · HOW FAR UP EACH DEVICE READS",
      "어디까지 올라가 읽느냐가 장비를 가릅니다",
      "스위치는 2계층 MAC 헤더까지, 라우터는 3계층 IP 헤더까지, 호스트는 5계층 애플리케이션까지 처리한다.",
      "L2·L3 경계선이 스위치와 라우터의 처리 속도, 설정 방식, 브로드캐스트 격리를 가릅니다.")

LAYERS = [
    ("5 · 애플리케이션", 116),
    ("4 · 트랜스포트", 176),
    ("3 · 네트워크", 236),
    ("2 · 링크", 316),
    ("1 · 물리", 376),
]
LX, LW, LH = 28, 192, 48

d.t(LX, 104, "프로토콜 스택", 13, SOFT, KR, "start", 600)
for name, y in LAYERS:
    d.box(LX, y, LW, LH, PAPER2, RULE, 1.0, 6)
    d.t(LX + LW // 2, y + 29, name, 13, INK, KR, "middle", 600)

# L2 / L3 focal boundary line (in 32px gap y=284..316 -> line at y=300)
d.t(LX + LW // 2, 304, "L2 · L3 경계", 13, ACC, KR, "middle", 600)
d.line(236, 300, 892, 300, ACC, 1.4, "6 4")

DEVICES = [
    (244, "스위치 (2계층)", OK, [
        (False, "안 봄"),
        (False, "안 봄"),
        (False, "안 봄"),
        (True, "읽음 · MAC 헤더"),
        (True, "읽음 · 비트 · 신호"),
    ]),
    (468, "라우터 (3계층)", INFO, [
        (False, "안 봄"),
        (False, "안 봄"),
        (True, "읽음 · IP 헤더"),
        (True, "읽음 · MAC 교체"),
        (True, "읽음 · 비트 · 신호"),
    ]),
    (692, "호스트 (전 계층)", INK, [
        (True, "읽음 · HTTP · DNS"),
        (True, "읽음 · TCP · UDP 포트"),
        (True, "읽음 · IP 헤더"),
        (True, "읽음 · MAC 헤더"),
        (True, "읽음 · 비트 · 신호"),
    ]),
]

CW = 200
for x, dev, c, cells in DEVICES:
    d.t(x + CW // 2, 104, dev, 13, c, KR, "middle", 600)
    for (_, y), (reads, label) in zip(LAYERS, cells):
        if reads:
            op = "14" if c is not INK else "12"
            d.tone(x, y, CW, LH, c, 6, op, 1.3)
            d.t(x + CW // 2, y + 29, label, 13, c, KR, "middle", 600 if c is not INK else 500)
        else:
            d.box(x, y, CW, LH, PAPER, RULE, 0.7, 6)
            d.t(x + CW // 2, y + 29, label, 13, SOFT, KR, "middle")

d.legend(444, [("스위치 (2계층)", OK), ("라우터 (3계층)", INFO), ("호스트 (전 계층)", INK), ("L2 · L3 경계", ACC)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.processing-depth.svg"
d.save(out)
print("→", out)
