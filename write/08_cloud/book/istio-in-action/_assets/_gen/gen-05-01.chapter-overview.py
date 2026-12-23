# 05-01 학습 목표 뒤 전체 지도 — 세 릴리스 기법은 각자 다른 축(누가·얼마나·응답)을 통제하고, 아웃바운드 제어는 릴리스 축 밖에 있다.
# 본문 근거: 05-01 핵심 요약·새 버전이 사용자에게 닿기까지(릴리스 기법 비교)·§1~§5.
# 값 근거: ch05 §5.2.5 (x-istio-cohort: internal), §5.3 (weight 10/90, 45초 간격 승격·롤백), §5.4 (mirror:, mirrorPercentage, -shadow), §5.5 (ALLOW_ANY, REGISTRY_ONLY, ServiceEntry).
# 타입 스펙: type-heatmap — 행(§2·§3·§4) × 열(누가·얼마나·응답) 교차표. 칸 값이 수치가 아니라 범주라 농도 램프 대신 「행이 통제하는 축」 한 칸만 tone 으로 칠한다(info 1색, accent 는 쓰지 않는다). 위·아래 띠(§1·§5)는 표 밖 전제·경계다.
# 순서: 위→아래 화살표를 두지 않는다. 행 순서는 본문 절 번호일 뿐 노출 크기의 순서가 아니다.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, INFO, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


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


W, H = 960, 588
d = D13(
    W, H, "ISTIO IN ACTION · 05-01",
    "세 기법은 각자 다른 축을 통제한다",
    "다크 런치는 누가 받는지, 가중치 전환은 얼마나 받는지, 미러링은 v2 응답이 사용자에게 가는지를 통제한다. 배포와 릴리스 분리(§1)가 세 기법의 전제이고, 메시를 떠나는 통신(§5)은 릴리스 축 밖이다.",
    "행마다 통제하는 축이 다르다 · 칠한 칸이 그 행이 통제하는 축",
)

LX, LW = 24, 912
BAND_H = 48
TXT = 13

# ── 위 띠 — §1 전제
BY = 100
d.box(LX, BY, LW, BAND_H, PAPER2, RULE, 1.0, 8)
d.chip(LX + 34, BY + 24, "§1", INFO, 11)
d.t(LX + 64, BY + 29, "배포와 릴리스 분리", 15, INK, KR, "start", 600)
d.t(LX + 224, BY + 29, "— 아래 세 기법의 전제 (배포해도 노출 0)", 13, MUTED, KR, "start")

# ── 표 본체 (RLW=236, GX=272, CW=216, GAP=8 -> 272 + 3*216 + 16 = 936 = LX+LW)
RLW = 236
GX = 272
CW, GAP = 216, 8
HY, HH = 168, 28
RY0, RH, STRIDE = 208, 72, 80

cols = ["누가 받나", "얼마나 받나", "v2 응답이 사용자에게 가나"]
for j, c in enumerate(cols):
    d.t(GX + j * (CW + GAP) + CW / 2, HY + 19, c, 13, MUTED, KR, "middle", 600)
d.line(LX, HY + HH, LX + LW, HY + HH, RULE, 0.8)

rows = [
    ("§2", "다크 런치",
     [("요청 내용으로 고른 부류", "x-istio-cohort 헤더"), ("고른 부류 전부", None), ("간다", None)], 0),
    ("§3", "가중치 전환 · Flagger",
     [("가리지 않음", None), ("정한 비율", "지표로 자동 전진·롤백"), ("간다", None)], 1),
    ("§4", "미러링",
     [("규칙에 맞은 트래픽", "(복제본)"), ("기본 100% · 조절 가능", "mirrorPercentage"), ("버린다", "응답 영향 0 · 쓰기 주의")], 2),
]
for i, (sec, name, cells, ctl) in enumerate(rows):
    y = RY0 + i * STRIDE
    d.box(LX, y, RLW, RH, PAPER2, RULE, 1.0, 8)
    d.chip(LX + 30, y + RH / 2, sec, MUTED, 11)
    d.t(LX + 56, y + RH / 2 + 5, name, 13, INK, KR, "start", 600)
    for j, (val, sub) in enumerate(cells):
        x = GX + j * (CW + GAP)
        ctrl = (j == ctl)
        if ctrl:
            d.tone(x, y, CW, RH, INFO, 8, "1e", 1.4)
        else:
            d.box(x, y, CW, RH, PAPER2, RULE, 1.0, 8)
        vy = y + (30 if sub else 41)
        d.t(x + CW / 2, vy, val, TXT, INFO if ctrl else INK, KR, "middle", 600 if ctrl else 400)
        if sub:
            fam = MONO if not any("가" <= ch <= "힣" for ch in sub) else KR
            d.t(x + CW / 2, y + 54, sub, 12 if fam == MONO else 13, MUTED, fam, "middle")

# ── 아래 띠 — §5 릴리스 축 밖
TY = RY0 + 3 * STRIDE - (STRIDE - RH) + 24
d.o.append(f'<rect x="{LX}" y="{TY}" width="{LW}" height="{BAND_H}" rx="8" fill="{PAPER2}" stroke="{SOFT}" stroke-width="1.0" stroke-dasharray="4 3"/>')
d.chip(LX + 34, TY + 24, "§5", MUTED, 11)
d.t(LX + 64, TY + 29, "외부 통신과 ServiceEntry", 15, INK, KR, "start", 600)
d.t(LX + 296, TY + 29, "— 메시를 떠나는 통신 경계 · 릴리스 축 밖 (REGISTRY_ONLY)", 13, MUTED, KR, "start")

LGY = TY + BAND_H + 24
d.legend(LGY, [("행이 통제하는 축", INFO), ("나머지 축", MUTED)])
assert LGY + 24 + 16 <= H, (LGY, H)
d.save(os.path.join(ASSETS, "05-01.chapter-overview.svg"))
