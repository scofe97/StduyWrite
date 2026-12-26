# 03-03 학습 목표 뒤 전체 지도 — 3장 뒷부분(자동화 축)을 읽는 순서로 잇는다.
# 원문 3장 "Scripting" 이후 구간. 반복 작업을 자동화하는 시점부터 조기 실패 방어,
# 관례, 린트·테스트, 완성 예제, 예약 실행까지를 여덟 절의 흐름으로 정리한다.
# 타입 스펙: type-process — 절마다 같은 의미 슬롯(번호 · 이름 · 핵심 주제)이 반복되고
#           화살표가 읽는 순서를 나른다. 축약: 주체(lane)가 없는 단계 지도라 카드 격자 stride 로 놓는다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO


class LD(D):
    """공용 dd.py 를 수정하지 않고 lead·legend 한글 12px(폭 880 기준 1.36%)를 적용한다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 20, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            lw = sum(12.5 if "가" <= ch <= "힣" else 7.6 for ch in lab)
            x += int(lw) + 46


W, H = 880, 600
d = LD(W, H, "LEARNING MODERN LINUX · 03-03",
       "bash 스크립트와 실패 방어",
       "3장 뒷부분 노트의 절 여덟을 읽는 순서로 이은 지도. 1~3절이 스크립트를 쓸 수 있게 만드는 조건이고, "
       "4~6절이 그 스크립트를 믿을 수 있게 만드는 장치, 7절이 완성 예제, 8절이 예약 실행이다.",
       "핵심 방어: 4절 엄격 모드 4층과 조기 실패")

CW, CH, GAP, X0 = 400, 88, 24, 28
ROWS = [104, 212, 320, 428]
cards = [
    ("§1", "언제 스크립트로 넘어가나", "반복 자동화 신호 · 범용 언어 전환 기준"),
    ("§2", "텍스트 파일이 스크립트가 되려면", "해시뱅(#!) 한 줄과 실행 권한(750)"),
    ("§3", "스크립트가 쓰는 문법", "배열 · 분기 · 반복 · 함수 · 입출력"),
    ("§4", "조용한 실패를 시끄럽게", "errexit · pipefail · nounset · trap · flock"),
    ("§5", "스크립트 좋은 관례 여덟", "시크릿 · 의존성 · 실행 가능한 오류 메시지"),
    ("§6", "린트·포맷·테스트", "bash -n/-x · shellcheck · shfmt · bats"),
    ("§7", "끝까지 만들어 본 예제", "jq 의존성 검사 · 남은 실무 과제 넷"),
    ("§8", "예약 실행", "cron 환경 함정과 systemd timer 비교"),
]


def pos(i):
    return X0 + (i % 2) * (CW + GAP), ROWS[i // 2]


for i in range(7):
    x1, y1 = pos(i); x2, y2 = pos(i + 1)
    if y1 == y2:
        d.arrow([(x1 + CW, y1 + CH / 2), (x2 - 2, y2 + CH / 2)], MUTED, "ar", 1.4)
    else:
        bus = y1 + CH + 10
        d.path(f"M {x1 + CW / 2} {y1 + CH} L {x1 + CW / 2} {bus} "
               f"L {x2 + CW / 2} {bus} L {x2 + CW / 2} {y2 - 2}", MUTED, 1.4, m="ar")

for i, (n, title, q) in enumerate(cards):
    x, y = pos(i)
    focal = (i == 3)
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, CW, CH, PAPER2, RULE, 1.0, 8)
    d.t(x + 18, y + 24, n, 12, ACC if focal else SOFT, MONO, "start", 600)
    d.t(x + 18, y + 50, title, 15, ACC if focal else INK, KR, "start", 600)
    d.t(x + 18, y + 74, q, 12, MUTED, KR, "start")

d.legend(544, [("조용한 실패를 막는 핵심 절", ACC)])
d.save("03-03.chapter-overview.svg")
print("ok 03-03.chapter-overview")
