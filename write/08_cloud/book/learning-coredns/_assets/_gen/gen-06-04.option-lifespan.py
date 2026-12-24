# 06-04 §1 — 원서가 싣는 kubernetes 플러그인 문법 항목이 어느 릴리스까지 살았는가.
# 원문 근거: 원서 6장 p.34, p.35-36. resyncperiod 는 "The default is 5 minutes in versions before 1.5.0,
#            and never in 1.5.0 and later. This option will be eliminated in later versions." (p.35-36) /
#            upstream 은 "obsolete in CoreDNS 1.3.0 and later" (p.36, p.34 는 1.4).
# 릴리스 노트 근거(2026-12-24 확인): 1.5.0 "The resyncperiod option ... is deprecated ... no-op in 1.6.0
#            and removed in 1.7.0", 1.3.1 upstream 기본화 예고(다음 1.4.0 부터 CoreDNS 자신을 기본으로),
#            1.4.0 "announced deprecations have been enacted", 1.5.2 "set upstream unconditionally (#2956)",
#            1.7.0 "Remove already-deprecated options resyncperiod and upstream", 1.8.0 transfer 플러그인.
#            현재 setup.go 는 세 항목을 모르는 속성으로 거부한다.
# 소스 근거(2026-11-02 확인): resyncperiod 는 v1.6.0 setup.go:215 · v1.6.9 :202 에서 `case "resyncperiod": continue`
#            (받고 무시)이고 1.7.0 에서 문법에서 빠졌다. 1.5.0 노트 L41-42 도 "no-op in 1.6.0 and removed in 1.7.0".
#            그래서 1.5·1.6 칸이 노랑(효과 없음)이고 막대는 1.7.0 에서 끝난다.
# 타입 스펙: type-gantt — 막대의 시작·끝이 곧 그 항목이 살아 있던 버전 구간이다.
#           축약: 가로축이 날짜가 아니라 CoreDNS 버전 구간이다(같은 폴더 05-01 과 같은 축약).
#           원서 이후 붙은 항목은 도입 버전을 확인하지 못해 마지막 칸에만 점선으로 둔다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 624
d = D(W, H, "LEARNING COREDNS · 06-04 §1",
      "kubernetes 문법 항목이 어느 릴리스까지 살았나",
      "가로축은 CoreDNS 버전 구간이다. 초록은 뜻대로 동작하던 구간, 노랑은 남아 있지만 효과가 없거나 폐기 예고를 받은 구간이고, "
      "막대가 끝나는 자리가 릴리스 노트가 적은 제거·이전 시점이다. 맨 오른쪽 칸은 v1.9~v1.15.0 압축 구간이다.",
      "주황 점선이 v1.5.0 경계입니다")

LX, TX, TW = 20, 264, 704
COLS = ["~v1.2", "v1.3", "v1.4", "v1.5", "v1.6", "v1.7", "v1.8", "v1.9~v1.15"]
PITCH = TW // len(COLS)

d.t(TX, 104, "CoreDNS 버전", 13, MUTED, KR, "start", 600)
d.t(TX + PITCH * 7 + PITCH / 2, 104, "압축 구간", 13, SOFT, KR)
for i, nm in enumerate(COLS):
    d.t(TX + PITCH * i + PITCH / 2, 126, nm, 12, SOFT, MONO)
d.line(TX, 136, TX + TW, 136, RULE, 1.0)

# (이름, 메모, [(시작칸, 칸수, 색, 점선)], 제거 라벨 칸)
rows = [
    ("resyncperiod", "v1.5 예고 · v1.6 no-op", [(0, 3, OK, None), (3, 2, WARN, None)], (5, "v1.7.0 제거")),
    ("upstream", "v1.4 기본 · v1.5.2 no-op", [(0, 2, OK, None), (2, 3, WARN, None)], (5, "v1.7.0 제거")),
    ("transfer to", "transfer 플러그인 이전", [(0, 6, OK, None)], (6, "v1.8.0 이전")),
    ("나머지 항목", "endpoint · tls · pods · ttl …", [(0, 8, OK, None)], None),
    ("새로 붙은 것들", "apiserver_qps · zonal …", [(7, 1, INFO, "5 4")], None),
]


def row_y(k):
    return 156 + k * 60


for k, (nm, note, segs, cut) in enumerate(rows):
    ry = row_y(k)
    d.t(LX, ry + 18, nm, 14, INK, MONO if k < 3 else KR, "start", 600)
    is_kr = any("가" <= ch <= "힣" for ch in note)
    d.t(LX, ry + 40, note, 13 if is_kr else 12, MUTED, KR if is_kr else MONO, "start")
    for s in range(1, len(COLS)):
        c = ACC if s == 3 else RULE
        sw = 1.2 if s in (3, 7) else 0.8
        dash = "3 5" if s != 7 else "6 3"
        d.line(TX + PITCH * s, ry - 4, TX + PITCH * s, ry + 46, c, sw, dash)
    for start, span, color, dash in segs:
        x = TX + PITCH * start
        w = PITCH * span
        if dash:
            d.o.append(f'<rect x="{x + 6}" y="{ry + 6}" width="{w - 12}" height="32" rx="4" '
                       f'fill="{color}16" stroke="{color}" stroke-width="1.2" stroke-dasharray="{dash}"/>')
            d.t(x + w / 2, ry + 26, "v1.15.0", 12, INFO, MONO)
        else:
            d.tone(x + 6, ry + 6, w - 12, 32, color, 4, "16", 1.2)
    if cut:
        cx = TX + PITCH * cut[0]
        d.t(cx + 8, ry + 27, cut[1], 13, BAD, KR, "start", 600)

d.t(TX + PITCH * 3, 476, "v1.5.0 · resyncperiod 기본 5분 → 비활성 · v1.6.0 no-op", 13, ACC, KR)
d.t(LX, 508, "제거·이전 · v1.7.0(resyncperiod · upstream: v1.3.1 예고) · v1.8.0(transfer to) · 지금 쓰면 오류", 13, MUTED, KR, "start")
d.t(LX, 532, "압축 구간(v1.9~v1.15) · v1.9.0 와일드카드 제거 · v1.12.2~v1.14.7 신규 항목 추가 · v1.15.0 확인", 13, MUTED, KR, "start")

d.legend(564, [("뜻대로 동작", OK), ("효과 없음 · 폐기 예고", WARN), ("제거 · 이전", BAD), ("새로 추가", INFO), ("v1.5.0 경계", ACC)])
d.save("06-04.option-lifespan.svg")
