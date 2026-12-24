# 04-02 §7 — 망 중립성 규제 변천(2005~2025). 실제 연·월 비례 좌표 위에 위반 사례(2005, 2007/2008/2010)와
# FCC 세 가지 금지 원칙 명령(2015), 폐지(2017), 복원(2024), 제6순회항소법원 취소(2025.01)를 배치한다.
# 타입 스펙: type-timeline — 사건이 실제 시간 비례 축 위에 놓인다. 라벨은 위아래 교대, 2015 명령에 focal.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, RULE, KR, MONO

W, H = 1000, 528
BY = 280


def xp(year):
    """2004.5~2025.5 범위를 x=76..937 로 실제 연·월 비례 매핑 (41px / 년)."""
    return round(76 + (year - 2004.5) * 41, 1)


d = D(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §7",
      "세 가지 금지 원칙은 그어졌다 지워지기를 반복했습니다",
      "2005년 VoIP 차단, 2007년 BitTorrent RST 간섭과 2008년 FCC 제재·2010년 법원 취소, "
      "2015년 FCC 세 가지 금지 원칙 명령, 2017년 폐지, 2024년 복원, 2025년 1월 제6순회항소법원 취소의 시간 흐름.",
      "눈금 간격은 실제 연·월에 비례합니다 (2005~2025)")

# 기준선과 5년 눈금
d.line(xp(2004.5), BY, xp(2025.5), BY, MUTED, 1.0)
for y in (2005, 2010, 2015, 2020, 2025):
    x = xp(y)
    d.line(x, BY - 6, x, BY + 6, MUTED, 1.0)
    d.t(x, BY + 26, str(y), 12, MUTED, MONO)

# (연.월, 위 여부, 제목, 부제, anchor, 텍스트 x, stem 높이 단계)
# 위·아래 교대 배치를 5년 눈금(아래 배치)과 엇갈리게 두어 모든 스템선이 연도 숫자를 비켜 간다.
EV = [
    (2005.17, True,  "2005 VoIP 차단 중단 합의", "경쟁 음성 서비스 차단 사례", "start", 32, 62),
    (2008.58, False, "2007 발각 · 2008 FCC 제재", "BitTorrent 위조 RST 간섭", "middle", 244, 74),
    (2010.25, True,  "2010.04 D.C. 법원 명령 취소", "2008년 제재 권한 부인", "middle", 336, 62),
    (2015.15, True,  "2015.02 FCC 망 중립성 명령", "차단·스로틀링·유료 우선처리 금지", "middle", 564, 62),
    (2017.95, False, "2017.12 FCC 명령 폐지", "정보 서비스 재분류", "middle", 628, 74),
    (2024.31, False, "2024.04 FCC 명령 복원", "통신 서비스 재분류", "end", 956, 74),
    (2025.01, True,  "2025.01 제6순회법원 취소", "정보 서비스 유지 · 효력 상실", "end", 956, 62),
]

for year, above, lab, sub, anchor, lx, dy in EV:
    x = xp(year)
    focal = (year == 2015.15)
    c = ACC if focal else MUTED
    r = 6 if focal else 4.5
    ly = BY - dy if above else BY + dy
    # 수직 스템선 (직각만 사용)
    if above:
        d.line(x, BY - r - 2, x, ly + 18, RULE, 1.0)
        d.t(lx, ly - 6, lab, 13, ACC if focal else INK, KR, anchor, 600)
        d.t(lx, ly + 14, sub, 13, SOFT, KR, anchor)
    else:
        d.line(x, BY + r + 2, x, ly - 16, RULE, 1.0)
        d.t(lx, ly + 2, lab, 13, ACC if focal else INK, KR, anchor, 600)
        d.t(lx, ly + 22, sub, 13, SOFT, KR, anchor)
    d.o.append(f'<circle cx="{x}" cy="{BY}" r="{r}" fill="{c}"/>')

d.t(20, 424, "스케줄링 = 순서를 정하는 기술 · 무엇을 허용할지는 법과 정책의 영역", 13, MUTED, KR, "start")
d.t(20, 450, "세 가지 금지 원칙: 차단 금지 · 스로틀링 금지 · 유료 우선처리 금지", 13, SOFT, KR, "start")

d.legend(H - 44, [("세 가지 금지 원칙 도입 (2015)", ACC), ("주요 규제·판결 사건", MUTED)])
d.save("04-02.net-neutrality.svg")
