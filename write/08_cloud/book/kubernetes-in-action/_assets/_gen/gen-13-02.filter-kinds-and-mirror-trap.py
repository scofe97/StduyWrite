# 13-02 §4 — weight 카나리와 RequestMirror의 공유 DB 쓰기 부수효과 비교 시퀀스
# 타입 스펙: type-sequence
# ALT 결합 프래그먼트 안에서 카나리(1회 쓰기·신버전 응답 수신)와 미러링(복제본 응답 폐기·이중 쓰기 함정)을 대조한다.
# 비동기 fire-and-forget 미러 전송은 open arrowhead(arrow-open)와 점선으로 구분했다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 660
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-02 §4",
    "weight 카나리 vs RequestMirror 쓰기 부수효과",
    "POST /orders 쓰기 요청이 weight 카나리에서는 신버전이 1회만 처리해 응답을 반환하지만, "
    "RequestMirror에서는 원본과 복제본이 공유 DB에 각각 쓰기를 실행해 주문이 중복 생성되는 차이를 보여 주는 시퀀스 도식입니다.",
    lead="RequestMirror는 복제본 응답만 버릴 뿐 신버전 앱의 DB 쓰기·외부 호출은 막지 못합니다",
)

# 비동기 fire-and-forget용 open arrowhead 추가
d.o.insert(
    d.o.index("</defs>"),
    f'<marker id="open-acc" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
    f'<polyline points="1 1, 7 4, 1 7" fill="none" stroke="{ACC}" stroke-width="1.4"/></marker>',
)

def font(s):
    return KR if any("가" <= c <= "힣" for c in s) else MONO

LANES = [
    ("cli",  96, "클라이언트", "POST /orders"),
    ("gw",  284, "Gateway", "HTTPRoute"),
    ("st",  472, "kiada-stable", "원본 v1"),
    ("nw",  660, "kiada-new", "신버전 v2"),
    ("db",  852, "공유 DB", "orders 테이블"),
]
X = {k: x for k, x, _, _ in LANES}
TOP, BOT = 96, 588

for k, x, name, sub in LANES:
    d.box(x - 68, TOP, 136, 48, PAPER2, RULE, 1.0, 6)
    d.t(x, TOP + 21, name, 13, INK, font(name), "middle", 600)
    d.t(x, TOP + 39, sub, 12, MUTED, font(sub), "middle")
    d.line(x, TOP + 52, x, BOT, RULE, 1.0, "3 6")

# ALT combined fragment frame
FX, FY, FW, FH = 24, 164, 912, 412
DIV_Y = 332
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="{INK}" fill-opacity="0.03" stroke="{RULE}" stroke-width="1.0"/>')
# ALT operator tab
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="20" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>')
d.t(FX + 22, FY + 14, "ALT", 10, MUTED, MONO, "middle", 600)
# Guard 1
d.t(FX + 56, FY + 15, "[A. weight 카나리 90:10 — 10% 경로]", 13, INFO, KR, "start", 600)

# Divider between ALT regions
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "5 4")
# Guard 2
d.t(FX + 16, DIV_Y + 20, "[B. RequestMirror — 응답 0 · 쓰기 2회]", 13, ACC, KR, "start", 600)

def msg(a, b, y, label, c=MUTED, mk="ar", dash=None, lx=None):
    x1, x2 = X[a], X[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - 6 * s} {y}", c, 1.5, m=mk, dash=dash)
    mx = lx if lx is not None else (x1 + x2) / 2
    d.t(mx, y - 8, label, 13, c if c != MUTED else INK, font(label), "middle", 600)

# ---- Region A: weight 카나리 ----
msg("cli", "gw", 216, "A1. POST /orders", INFO, "info")
msg("gw", "nw", 248, "A2. 10% 배정 전달", INFO, "info", lx=378)
msg("nw", "db", 280, "A3. INSERT 주문 (1회)", OK, "ok")
msg("nw", "cli", 312, "A4. 201 Created (신버전 응답 수신)", OK, "ok", dash="5 4", lx=378)

# ---- Region B: RequestMirror ----
msg("cli", "gw", 384, "B1. POST /orders", INFO, "info")
msg("gw", "st", 416, "B2a. 원본 전달", OK, "ok")
msg("st", "db", 448, "B3a. INSERT 주문 #1", OK, "ok", lx=756)
msg("st", "cli", 480, "B4a. 201 Created (원본 응답)", OK, "ok", dash="5 4", lx=378)

# 비동기 복제본 + 중복 쓰기 함정 (focal ACC)
msg("gw", "nw", 512, "B2b. 비동기 복제본", ACC, "open-acc", dash="5 4", lx=378)
msg("nw", "db", 544, "B3b. INSERT 주문 #2 (중복 쓰기)", ACC, "acc")
msg("nw", "gw", 568, "B4b. 복제본 응답 폐기", WARN, "warn", dash="5 4", lx=566)

d.legend(604, [
    ("요청 · 카나리 경로", INFO),
    ("원본 처리 · 정상 응답", OK),
    ("복제 · 중복 쓰기 함정 (focal)", ACC),
    ("복제본 응답 폐기", WARN),
])

d.save("13-02-filter-kinds-and-mirror-trap.svg")
print("ok")
