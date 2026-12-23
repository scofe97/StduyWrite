# 05-01 §1 릴리스가 지나는 상태와 되돌아가는 길.
# 본문 근거: 05-01 §1 ("배포된 상태에서 내부 직원에게만 열고, 관찰 결과가 좋으면 예: 비유료·실버 고객으로 넓히고, 결국 전체").
# 값 근거: ch05 §5.1.1 (배포=트래픽 0·스모크 테스트, 내부 직원 → 예: 비유료·실버 고객 → 전체 고객, 롤백).
# 타입 스펙: type-state — 주체 하나(릴리스)의 상태 전이. 시작점 · 상태 4 · 롤백 전이 · 종료점. 전이 라벨은 event [guard].
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, ACC, WARN, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += round(w) + 48


W, H = 960, 472
d = D13(
    W, H, "ISTIO IN ACTION · 05-01 §1",
    "릴리스가 지나는 상태와 되돌아가는 길",
    "새 코드는 트래픽 없이 배포돼 스모크 테스트를 거친 뒤, 내부 직원 → 예: 비유료·실버 고객 → 전체로 릴리스가 넓어진다. 트래픽을 연 뒤 어느 상태에서든 관찰 결과가 나쁘면 이전 버전으로 롤백한다.",
    "옛 버전이 대부분을 받고 새 버전이 작은 몫을 받는 단계가 카나리다",
)

SW, SH, Y = 184, 72, 140
xs = [44, 272, 500, 728]          # stride 228, 사이 44px 간격
states = [
    ("배포됨", "트래픽 0 · 스모크 테스트", False),
    ("내부 직원", "작은 몫 · 집중 관찰", True),
    ("예: 비유료 · 실버", "단계적 노출 확대", False),
    ("전체 고객", "릴리스 완료", False),
]
guards = ["통과", "양호", "양호"]

# 시작점
d.o.append(f'<circle cx="16" cy="{Y + SH / 2}" r="6" fill="{INK}"/>')
d.path(f"M 24 {Y + SH / 2} H {xs[0] - 2}", MUTED, 1.4, m="ar")

for i, (name, sub, focal) in enumerate(states):
    x = xs[i]
    if focal:
        d.o.append(f'<rect x="{x}" y="{Y}" width="{SW}" height="{SH}" rx="8" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, Y, SW, SH, PAPER2, RULE, 1.0, 8)
    d.t(x + SW / 2, Y + 28, name, 14, ACC if focal else INK, KR, "middle", 600)
    d.t(x + SW / 2, Y + 52, sub, 13, MUTED, KR)
    if i < 3:
        d.path(f"M {x + SW} {Y + SH / 2} H {xs[i + 1] - 2}", MUTED, 1.4, m="ar")
        d.t((x + SW + xs[i + 1]) / 2, Y + SH / 2 - 12, guards[i], 13, MUTED, KR)

# 종료점
ex = xs[3] + SW + 32
d.path(f"M {xs[3] + SW} {Y + SH / 2} H {ex - 10}", MUTED, 1.4, m="ar")
d.o.append(f'<circle cx="{ex}" cy="{Y + SH / 2}" r="8" fill="none" stroke="{INK}" stroke-width="1.4"/><circle cx="{ex}" cy="{Y + SH / 2}" r="5" fill="{INK}"/>')

# 롤백 — 트래픽을 연 세 상태에서 이전 버전으로 되돌린다.
RY = Y + SH + 72
RX0, RW0, RH0 = xs[1], xs[3] + SW - xs[1], 56
d.o.append(f'<rect x="{RX0}" y="{RY}" width="{RW0}" height="{RH0}" rx="8" fill="{WARN}12" stroke="{WARN}" stroke-width="1.2"/>')
for i in (1, 2, 3):
    cx = xs[i] + SW / 2
    d.path(f"M {cx} {Y + SH} V {RY - 2}", WARN, 1.2, m="warn", dash="4 3")
d.t(RX0 + RW0 / 2, RY + 24, "이전 버전 복귀", 14, WARN, KR, "middle", 600)
d.t(RX0 + RW0 / 2, RY + 45, "롤백 [오류·지연·반응 이상] — 트래픽 되돌림", 13, WARN, KR)

d.t(xs[0], RY + RH0 + 30, "전진 가드: 통과(스모크 테스트) · 양호(메트릭·로그·실사용자 반응 확인)", 13, MUTED, KR, "start")
LGY = RY + RH0 + 56
d.legend(LGY, [("카나리 시작 — 작은 몫 관찰", ACC), ("롤백 — 트래픽을 연 뒤 어느 상태에서든", WARN)])
assert LGY + 24 + 16 <= H, (LGY, H)
d.save(os.path.join(ASSETS, "05-01.release-ladder.svg"))
