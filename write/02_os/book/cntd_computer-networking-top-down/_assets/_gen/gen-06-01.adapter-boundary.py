# 타입 스펙: type-deployment — 소프트웨어가 어디서 도는가. 호스트 CPU 와 어댑터 칩(NIC)에 계층을 배치한다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.1.2 Figure 6.2
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, INFO, OK, KR

W, H = 940, 520
d = D(W, H, "SECTION 6.1.2 · WHERE THE LINK LAYER RUNS",
      "링크 계층은 칩과 CPU 에 걸쳐 있습니다",
      "프로토콜 스택에서 링크 계층 상위 일부는 호스트 CPU 소프트웨어로, 링크 계층 대부분과 물리 계층은 네트워크 어댑터(NIC) 하드웨어로 구현된다.",
      lead="프로토콜 스택에서 소프트웨어가 하드웨어를 만나는 경계")

# 왼쪽 — 프로토콜 스택
SX, SW, LH = 24, 148, 40
d.t(SX, 102, "프로토콜 스택", 13, MUTED, KR, "start", 600)
for name, y, c in [
    ("애플리케이션", 114, INFO),
    ("트랜스포트", 158, INFO),
    ("네트워크", 202, INFO),
    ("링크 (SW)", 246, INFO),
    ("링크 (HW)", 340, OK),
    ("물리", 384, OK),
]:
    d.tone(SX, y, SW, LH, c, 6, "14", 1.1)
    d.t(SX + SW / 2, y + 25, name, 13, c, KR, "middle", 600)

# SW · HW 경계 (초점 1곳)
d.line(SX, 296, SX + SW, 296, ACC, 1.4)
d.chip(SX + SW / 2, 314, "SW · HW 경계", ACC, 12)

# 가운데 — 호스트 (화살표보다 먼저 그려 화살표 끝이 호스트 배경에 가리지 않게 한다)
d.box(224, 106, 320, 348, PAPER2, RULE, 1.0)
d.t(384, 128, "호스트", 13, INK, KR, "middle", 600)

d.tone(248, 144, 130, 48, INFO, 6, "14", 1.1)
d.t(313, 173, "CPU", 13, INFO, KR, "middle", 600)
d.tone(392, 144, 128, 48, INFO, 6, "14", 1.1)
d.t(456, 173, "메모리", 13, INFO, KR, "middle", 600)

# 마더보드 버스 — 두 세로선(313, 456) 중앙에 라벨을 두어 선 교차를 피한다
d.line(313, 192, 313, 230, RULE, 1.1)
d.line(456, 192, 456, 230, RULE, 1.1)
d.line(248, 230, 520, 230, RULE, 1.3)
d.t(384, 214, "마더보드 버스", 13, MUTED, KR, "middle")
d.line(384, 230, 384, 258, RULE, 1.1)

d.box(248, 258, 272, 158, PAPER, f"{OK}66", 1.4, 7)
d.t(384, 280, "네트워크 어댑터 (NIC)", 13, OK, KR, "middle", 600)
d.tone(272, 294, 224, 44, OK, 6, "14", 1.1)
d.t(384, 321, "컨트롤러", 13, OK, KR, "middle", 600)
d.tone(272, 354, 224, 44, OK, 6, "14", 1.1)
d.t(384, 381, "물리 전송", 13, OK, KR, "middle", 600)
d.line(384, 338, 384, 354, RULE, 1.1)

# 스택 ↔ 실행 위치 대응 (호스트 상자 위에 그려 화살표 끝을 또렷하게 노출)
d.path("M 176 266 L 200 266 L 200 170 L 246 170", INFO, 1.4, m="info", dash="4 4")
d.path("M 176 348 L 184 348 L 184 416 L 176 416", OK, 1.2)
d.path("M 184 382 L 204 382 L 204 334 L 246 334", OK, 1.4, m="ok", dash="4 4")

# 오른쪽 — 역할 분담 (불릿 기호 없이 깔끔한 행 배치)
CX, CW = 580, 336
for title, c, y, h, items in [
    ("호스트 CPU · 소프트웨어", INFO, 106, 154, [
        "링크 계층 주소 정보 조립",
        "컨트롤러 하드웨어 활성화",
        "컨트롤러 인터럽트 응답",
        "데이터그램을 상위 계층에 전달",
    ]),
    ("어댑터 칩 · 하드웨어", OK, 278, 176, [
        "데이터그램 프레이밍 · MAC 접속",
        "CRC 오류 검출 계산 · 폐기",
        "목적지 MAC 주소 필터링",
        "수신 프레임에서 데이터그램 추출",
        "TCP·UDP 체크섬 오프로드 (선택)",
    ]),
]:
    d.box(CX, y, CW, h, PAPER2, f"{c}55", 1.2, 7)
    d.t(CX + 18, y + 26, title, 13, c, KR, "start", 600)
    d.line(CX + 18, y + 38, CX + CW - 18, y + 38, RULE, 0.8)
    for i, it in enumerate(items):
        d.t(CX + 18, y + 62 + i * 24, it, 13, MUTED, KR, "start")

d.legend(472, [("호스트 CPU 소프트웨어", INFO), ("어댑터 칩 하드웨어", OK), ("SW·HW 경계", ACC)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-01.adapter-boundary.svg"
d.save(out)
print("→", out)
