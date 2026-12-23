# 05-01 §2 콜 그래프 내부의 헤더 전파 성공 vs 누락 대조.
# 본문 근거: 05-01 §2 콜 그래프 내부의 사이드카 적용 ("webapp 앱 코드가 들어온 x-istio-cohort 헤더를 catalog 호출에 다시 실어 보내야 합니다").
# 값 근거: ch05 §5.2.6 (x-istio-cohort: internal, gateways: mesh, subset version-v2 vs version-v1).
# 타입 스펙: type-sequence — 참여자 5(≤5), 메시지 7(≤12), alt 결합 프래그먼트 1개(2구간), focal coral 은 헤더 복사 성공 경로 1곳.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, ACC, WARN, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class Seq13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(s, names, y0=104, lane_w=172):
        s.LX = {}
        n = len(names)
        span = (s.w - 48) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0, 6)
            s.t(x, y0 + 21, nm, 13, INK, KR if is_kr(nm) else MONO, "middle", 600)
            s.t(x, y0 + 40, sub, 13 if is_kr(sub) else 11, MUTED, KR if is_kr(sub) else MONO)
        s.lane_top = y0 + 48
        return s.LX

    def rails(s, ybot):
        for x in s.LX.values():
            s.line(x, s.lane_top + 4, x, ybot, RULE, 1.0, "3 6")

    def act(s, nm, y1, y2):
        x = s.LX[nm]
        s.o.append(f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" fill="rgba(245,245,243,0.06)" stroke="{MUTED}" stroke-width="0.8"/>')

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None):
        x1, x2 = s.LX[a], s.LX[b]
        dr = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * dr} {y} L {x2 - 10 * dr} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        s.t(mx, y - 10, label, 13 if is_kr(label) else 12, c, KR if is_kr(label) else MONO, "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 13 if is_kr(sub) else 11, MUTED, KR if is_kr(sub) else MONO)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += round(w) + 48


W, H = 1000, 688
d = Seq13(
    W, H, "ISTIO IN ACTION · 05-01 §2",
    "콜 그래프 내부에서 헤더 복사가 경로를 가른다",
    "게이트웨이에서 x-istio-cohort: internal 헤더가 들어와도 webapp 이 내부 호출에 헤더를 복사해야 webapp 사이드카가 catalog v2 로 보낸다. 복사가 빠지면 사이드카가 헤더를 보지 못해 catalog v1 으로 폴백한다.",
    "사이드카는 앞뒤 요청을 연결하지 못해 앱이 헤더를 복사해야 v2 로 간다",
)

# 5 레인: x = 110, 305, 500, 695, 890 (stride 195)
d.lanes([
    ("게이트웨이", "ingress"),
    ("webapp", "앱 코드"),
    ("webapp 사이드카", "gateways: mesh"),
    ("catalog v2", "subset v2"),
    ("catalog v1", "subset v1"),
], y0=100, lane_w=172)
d.rails(612)

# 시작 요청 (1)
d.act("webapp", 172, 224)
d.msg("게이트웨이", "webapp", "1 시작: 헤더 포함 요청", 196, MUTED, "ar", sub="x-istio-cohort: internal")

# ALT 결합 프래그먼트 (webapp ~ catalog v1, x=268..960, y=236..600)
FX, FY, FW, FH = 268, 236, 692, 364
DIV_Y = 420
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="rgba(245,245,243,0.03)" stroke="{RULE}" stroke-width="1"/>')
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>')
d.t(FX + 22, FY + 13, "ALT", 8, MUTED, MONO, "middle", 600)
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# Region 1: 헤더 복사 성공 (focal ACC)
d.t(FX + 56, FY + 16, "[webapp 이 헤더를 복사해 전달]", 13, ACC, KR, "start", 600)
d.act("webapp", 268, 404)
d.act("webapp 사이드카", 280, 396)
d.msg("webapp", "webapp 사이드카", "2a 헤더 복사 호출", 292, ACC, "acc", sub="x-istio-cohort: internal")
d.msg("webapp 사이드카", "catalog v2", "3a exact 매칭 → v2", 344, ACC, "acc", sub="subset: version-v2")
# 응답 라벨은 빈 구간(500..695 중앙 598)에 두어 사이드카 라이프라인 침범 방지
d.msg("catalog v2", "webapp", "4a v2 응답 반환", 396, ACC, "acc", dash="4 3", lx=598)

# Region 2: 헤더 복사 누락 (WARN)
d.t(FX + 14, DIV_Y + 20, "[webapp 이 헤더 복사를 누락]", 13, WARN, KR, "start", 600)
d.act("webapp", 452, 588)
d.act("webapp 사이드카", 464, 580)
d.msg("webapp", "webapp 사이드카", "2b 헤더 없이 호출", 476, WARN, "warn", sub="x-istio-cohort 없음")
# 3b·4b 라벨은 빈 구간(695..890 중앙 792)에 두어 catalog v2 라이프라인 침범 방지
d.msg("webapp 사이드카", "catalog v1", "3b 불일치 → v1 폴백", 528, WARN, "warn", sub="두 번째 규칙 (v1)", lx=792)
d.msg("catalog v1", "webapp", "4b v1 응답 반환", 580, WARN, "warn", dash="4 3", lx=792)

LGY = 632
d.legend(LGY, [
    ("헤더 복사 성공 — v2 라우팅", ACC),
    ("헤더 복사 누락 — v1 폴백", WARN),
    ("게이트웨이 진입 요청", MUTED),
])
assert LGY + 24 + 16 <= H, (LGY, H)
d.save(os.path.join(ASSETS, "05-01.header-propagation-sequence.svg"))
