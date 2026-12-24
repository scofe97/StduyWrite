# 타입 스펙: type-flowchart — 목적지 MAC 조회 후 플러딩·필터링·포워딩 세 갈래 판정 흐름.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.4.3 — 필터링·포워딩 세 경우와
#   Figure 6.22 · Figure 6.23 의 스위치 표 값 그대로
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, BAD, KR, MONO

W, H = 960, 504
d = D(W, H, "SECTION 6.4.3 · FILTERING AND FORWARDING",
      "표를 한 번 조회하고 셋 중 하나를 판정합니다",
      "입력 포트 x로 들어온 프레임의 목적지 MAC을 스위치 표에서 조회해 플러딩, 필터링, 포워딩 셋 중 하나로 판정한다.",
      "번호 1·2·3은 본문 판정 세 경우와 대응합니다. 브로드캐스트(FF-FF-FF-FF-FF-FF)는 표와 무관하게 전 포트로 나갑니다.")

# Start trigger
d.box(32, 100, 360, 64, PAPER2, RULE, 1.0, 6)
d.t(212, 124, "시작: 입력 포트 x로 프레임 도착", 13, INK, KR, "middle", 600)
d.t(212, 148, "예: 등록 62-FE-… · 미등록 AA-BB-…", 12, MUTED, KR)
d.arrow([(212, 164), (212, 188)], MUTED, "ar", 1.4)

# Decision diamond (focal ACC)
CXD, CYD, HWD, HHD = 212, 236, 156, 44
d.o.append(f'<path d="M {CXD - HWD} {CYD} L {CXD} {CYD - HHD} L {CXD + HWD} {CYD} L {CXD} {CYD + HHD} Z" '
           f'fill="{ACC}18" stroke="{ACC}" stroke-width="1.5"/>')
d.t(CXD, CYD - 4, "표에 목적지 MAC 조회", 13, ACC, KR, "middle", 600)
d.t(CXD, CYD + 16, "등록 여부 · 입력 포트 일치", 13, ACC, KR, "middle", 400)

# Dashed lookup link: diamond ↔ switch table
d.path(f"M {CXD + HWD} {CYD} L 456 {CYD}", ACC, 1.3, m="acc", dash="5 4")
d.t(412, CYD - 10, "표 조회", 13, ACC, KR, "middle", 600)

# Switch table (expanded height for crisp 2-line incoming-port example)
TX, TY, TW, TH = 460, 100, 468, 196
d.box(TX, TY, TW, TH, PAPER2, RULE, 1.0, 6)
d.t(TX + 16, TY + 24, "스위치 표 (MAC · 인터페이스 · 시각)", 13, INK, KR, "start", 600)
d.line(TX + 16, TY + 36, TX + TW - 16, TY + 36, RULE, 0.8)
ROWS = [
    ("02-12-23-34-45-56", "포트 2", "9:39", INK),
    ("62-FE-F7-11-89-A3", "포트 1", "9:32", OK),
    ("7C-BA-B2-B4-91-10", "포트 3", "9:36", INK),
]
for i, (mac, itf, tm, rc) in enumerate(ROWS):
    y = TY + 60 + i * 24
    d.t(TX + 16, y, mac, 12, rc, MONO, "start", 600 if rc is OK else 400)
    d.t(TX + 304, y, itf, 13, rc if rc is OK else MUTED, KR, "middle")
    d.t(TX + TW - 16, y, tm, 12, MUTED, MONO, "end")
d.line(TX + 16, TY + 124, TX + TW - 16, TY + 124, RULE, 0.8)
d.t(TX + 16, TY + 148, "예: 목적지 62-FE-F7-11-89-A3 (표 등록: 포트 1)", 13, OK, KR, "start", 600)
d.t(TX + 16, TY + 174, "입력 포트 1 → 폐기 · 입력 포트 2 → 포트 1 전달", 13, MUTED, KR, "start")

# Neutral stem from diamond bottom, then 3 non-overlapping colored branches
d.path(f"M {CXD} {CYD + HHD} L {CXD} 324", ACC, 1.3)
# Branch 1 (left, y=312), Branch 2 (middle, y=324), Branch 3 (right, y=312)
BRANCHES = [
    ("1", 32, f"M {CXD} 312 L 172 312 L 172 348",
     "표에 항목 없음 (AA-BB-…)", "입력 x 제외 전 포트 복사", "플러딩 (미지 유니캐스트)", INFO, "info"),
    ("2", 340, f"M {CXD} 324 L 480 324 L 480 348",
     "항목이 입력 x와 일치", "같은 세그먼트 수신 완료", "폐기 · 필터링", BAD, "bad"),
    ("3", 648, f"M {CXD} 312 L 788 312 L 788 348",
     "항목이 다른 포트 y", "y 출력 버퍼로만 전달", "전달 · 포워딩", OK, "ok"),
]
BW, BH = 280, 92
for num, x, path_d, cond, body, verdict, c, mk in BRANCHES:
    d.path(path_d, c, 1.4, m=mk)
    d.tone(x, 352, BW, BH, c, 6, "14", 1.2)
    # Circle number badge (r=12 completely encloses 11px digit)
    bcx, bcy = x + 22, 374
    d.o.append(f'<circle cx="{bcx}" cy="{bcy}" r="12" fill="{c}" stroke="none"/>')
    d.t(bcx, bcy + 4, num, 11, PAPER, MONO, "middle", 600)
    d.t(x + 42, 378, cond, 13, c, KR, "start", 600)
    d.t(x + BW // 2, 404, body, 13, MUTED, KR, "middle")
    d.t(x + BW // 2, 430, verdict, 13, c, KR, "middle", 600)

d.legend(460, [("표 조회 (초점)", ACC), ("플러딩 (미지 MAC)", INFO), ("필터링 (폐기)", BAD), ("포워딩 (전달)", OK)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.switch-decision.svg"
d.save(out)
print("→", out)
