# 03-03 §6 — 스크립트를 저장소에 넣기까지 거치는 손과 도구.
# 타입 스펙: type-swimlane — 역할을 가로지르며 넘겨받는 절차. 레인은 사람 · 로컬 도구 · 저장소와 CI.
#           accent 는 저장소에 넣기 전에 단위 테스트를 두는 단계(bats).
#           축약: 가로 슬롯을 넷으로 두어 각 단계 라벨이 12px 이상으로 뭉개지지 않게 한다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, INFO, OK, PAPER, PAPER2, RULE, KR, MONO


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


W, H = 880, 524
LANE_X, LANE_W = 16, 144
TRACK_X = LANE_X + LANE_W + 16
LANE_H, LANE_GAP, LANE_Y0 = 104, 16, 112
SLOT_W, SLOT_GAP, SLOT_H = 152, 26, 76

lanes = [
    ("사람", "스크립트 작성", INFO),
    ("로컬 도구", "커밋 전 사전 검증", MUTED),
    ("저장소 · CI", "푸시 후 자동 검증", OK),
]
steps = [
    (0, 0, "1 스크립트 작성", ["시작: 코드 수정", "bash -n · bash -x"], False),
    (1, 1, "2 정적 분석·포맷", ["shellcheck · shfmt", "서식·결함 사전 검사"], False),
    (1, 2, "3 bats 단위 테스트", ["종료 코드·출력 단언", "저장소 전 필수 검증"], True),
    (2, 3, "4 저장소 · CI 실행", ["GitHub Actions", "자동 회귀 검증"], False),
]

d = LD(W, H, "LEARNING MODERN LINUX · 03-03 §6",
       "작성부터 CI 까지 거치는 검증 도구",
       "스크립트 작성부터 문법 확인, 정적 분석·포맷(shellcheck·shfmt), bats 단위 테스트, "
       "저장소 CI 회귀 검증까지 4단계 역할 인계를 보인다.",
       "shfmt 로 서식을 맞추고 shellcheck·bats 로 결함과 회귀를 거릅니다")


def slot_x(i):
    return TRACK_X + i * (SLOT_W + SLOT_GAP)


for li, (name, sub, c) in enumerate(lanes):
    y = LANE_Y0 + li * (LANE_H + LANE_GAP)
    d.box(LANE_X, y, LANE_W, LANE_H, PAPER2, c, 1.0, 6)
    d.t(LANE_X + 14, y + 44, name, 14, c, KR, "start", 600)
    d.t(LANE_X + 14, y + 66, sub, 12, MUTED, KR, "start")
    if li < len(lanes) - 1:
        d.line(TRACK_X - 4, y + LANE_H + LANE_GAP / 2, W - 20,
               y + LANE_H + LANE_GAP / 2, RULE, 0.8)

for li, si, title, subs, focal in steps:
    y = LANE_Y0 + li * (LANE_H + LANE_GAP) + 14
    x = slot_x(si)
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{SLOT_W}" height="{SLOT_H}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, SLOT_W, SLOT_H, PAPER, RULE, 1.0, 6)
    d.t(x + SLOT_W / 2, y + 26, title, 13, ACC if focal else INK, KR, "middle", 600)
    for k, part in enumerate(subs):
        is_ascii = all(ord(ch) < 128 or ch in " ·-" for ch in part)
        d.t(x + SLOT_W / 2, y + 48 + k * 18, part, 12, MUTED, MONO if is_ascii else KR)

for a, b in zip(steps, steps[1:]):
    ya = LANE_Y0 + a[0] * (LANE_H + LANE_GAP) + 52
    yb = LANE_Y0 + b[0] * (LANE_H + LANE_GAP) + 52
    xa = slot_x(a[1]) + SLOT_W
    xb = slot_x(b[1])
    c = ACC if b[4] else MUTED
    mk = "acc" if b[4] else "ar"
    if a[0] == b[0]:
        d.path(f"M {xa + 2} {ya} L {xb - 4} {yb}", c, 1.4, m=mk)
    else:
        mid = xa + SLOT_GAP / 2
        d.path(f"M {xa + 2} {ya} L {mid} {ya} L {mid} {yb} L {xb - 4} {yb}", c, 1.4, m=mk)

d.legend(476, [("사람 작성", INFO), ("로컬 도구", MUTED), ("커밋 전 핵심 테스트", ACC), ("저장소 · CI", OK)])
d.save("03-03.lint-pipeline.svg")
print("ok 03-03.lint-pipeline")
