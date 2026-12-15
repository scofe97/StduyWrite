# 16-03 전체 지도 — 교체의 주도권을 누가 쥐는가
# 본문이 "색이 붙은 곳은 두 군데뿐"이라 서술하고 앰버는 maxSurge 부재, 붉은은 OnDelete 의
# ready 판단 책임이라고 적는다. 세 절이 주도권을 사용자 쪽으로 한 칸씩 옮기는 축이고,
# 점선 아래 §4 Operator 는 층위가 다른 도메인 자동화다.
# 타입 스펙: type-process.md — 절마다 같은 의미 슬롯이 세로로 반복된다.
import sys; sys.path.insert(0, ".")
from dd import D, INK, WARN, BAD, MUTED, SOFT, RULE, KR
import ddx

d = D(960, 560, "KUBERNETES IN ACTION · 16-03",
      "교체의 주도권을 누가 쥐는가",
      "순서와 시점을 컨트롤러가 쥔 상태에서 시작해 범위와 시점을 사용자에게 옮기고, 점선 아래 Operator 는 도메인 자동화로 층위를 바꾼다.",
      "§1 RollingUpdate · §2 partition · §3 OnDelete  |  §4 Operator")

ROWS = [
    ("§1  RollingUpdate", "컨트롤러가 순서·시점 결정", "maxSurge 없음 · 역순 1개씩", WARN),
    ("§2  partition", "사용자가 교체 범위 지정", "ordinal 경계 · canary·staging", None),
    ("§3  OnDelete", "사용자가 순서·시점·판단 담당", "ready 확인 책임 사용자 이관", BAD),
]

y0, h, gap = 104, 76, 12
for i, (sec, point, note, c) in enumerate(ROWS):
    yy = y0 + i * (h + gap)
    ddx.band(d, yy, yy + h, "", x=24, w=912, focal=c is not None, bar=c)
    d.t(52, yy + 32, sec, 14, c or INK, KR, "start", 600)
    d.t(52, yy + 56, point, 13, MUTED, KR, "start")
    if note:
        d.t(912, yy + 44, note, 13, c or SOFT, KR, "end")

sep_y = y0 + len(ROWS) * (h + gap) + 12
d.line(24, sep_y, 936, sep_y, RULE, 1.2, "6 5")
d.t(480, sep_y + 20, "층위 전환 — StatefulSet 밖 앱 전용 컨트롤러", 12, SOFT, KR)

op_y = sep_y + 32
ddx.band(d, op_y, op_y + h, "", x=24, w=912, focal=False, bar=None)
d.t(52, op_y + 32, "§4  Operator", 14, INK, KR, "start", 600)
d.t(52, op_y + 56, "CRD·커스텀 오브젝트로 상태 앱 관리 위임", 13, MUTED, KR, "start")
d.t(912, op_y + 44, "StatefulSet 생성·도메인 규칙 실행", 13, SOFT, KR, "end")

d.legend(504, [("maxSurge 부재", WARN), ("ready 판단 사용자 이관", BAD)])
d.save("16-03.chapter-overview.svg")
print("ok")
