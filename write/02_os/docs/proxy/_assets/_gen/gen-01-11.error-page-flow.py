#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""error_page 내부 리다이렉트 정상 경로와 실패 3갈래 (Paired policy-evaluation traces).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 720
LEG_Y = 672
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-11 · ERROR_PAGE FLOW",
    "error_page 내부 리다이렉트 정상 경로와 실패 3갈래",
    "Nginx 자체 301·400·414·494·497·505 응답 시 return 301 빈 문자열(실패 1: error_page 301 미적용 시 162B 잔존), "
    "server 블록 error_page 중복 선언(실패 2: 상위 상속 교체), @named 위치 지정(실패 3: early 오류 500 회귀)을 "
    "통과해 http 통합 error_page(494~497 =400)와 location = /_empty(return 200 빈 본문)를 거쳐 "
    "원래 r->err_status 와 0B 로 응답하는 정상 경로를 대조한다.",
    lead="시작: 자체 301·4xx·494·497·505 발생 시 설정 분기에 따라 0B 정상 응답과 HTML 잔존·500 회귀로 갈립니다.",
)


def oval(x, y, w, h, title, sub=None, c=INFO, fill=PAPER2, sw=1.2, title_c=INK):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if sub is None:
        d.t(x + w / 2, y + h / 2 + 5, title, 13 if is_kr(title) else 12, title_c, KR if is_kr(title) else MONO, "middle", 600)
    else:
        d.t(x + w / 2, y + 22, title, 13 if is_kr(title) else 12, title_c, KR if is_kr(title) else MONO, "middle", 600)
        d.t(x + w / 2, y + 43, sub, 12, MUTED, KR if is_kr(sub) else MONO, "middle")


def diamond(cx, cy, hw, hh, line1, line2=None, c=ACC, fill=PAPER2, sw=1.3, title_c=INK):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
    if line2 is None:
        d.t(cx, cy + 5, line1, 12, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        d.t(cx, cy - 3, line1, 12, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(cx, cy + 16, line2, 12, MUTED, KR if is_kr(line2) else MONO, "middle")


# Spine x = 312 (diamond hw=124 -> left 188, right 436)
# Left stage tags: x=24..120
# Fail / Happy end column: x=560..900 (w=340), gap 436..560 = 124px
CX = 312
HW, HH = 124, 36
RX, RW = 560, 340

# 1. Subtle stage labels on left margin (clear of diamonds and boxes)
for y_lbl, tag in ((216, "규칙 1"), (324, "규칙 2"), (432, "규칙 3"), (532, "http {}"), (624, "server {}")):
    d.t(64, y_lbl, tag, 12, MUTED, KR if is_kr(tag) else MONO, "middle", 600)

# 2. Orthogonal connectors (drawn before shapes; every arrow >= 36px, max 124px -> ratio <= 3.44 < 4)
# Vertical spine (INFO -> OK)
d.arrow([(CX, 140), (CX, 176)], INFO, "info", 1.5)
d.arrow([(CX, 248), (CX, 284)], OK, "ok", 1.5)
d.arrow([(CX, 356), (CX, 392)], OK, "ok", 1.5)
d.arrow([(CX, 464), (CX, 500)], OK, "ok", 1.5)
d.arrow([(CX, 556), (CX, 592)], OK, "ok", 1.5)

# Right failure exits from Diamonds 1, 2, 3
d.arrow([(CX + HW, 212), (RX, 212)], BAD, "bad", 1.5, dash="5 3")
d.arrow([(CX + HW, 320), (RX, 320)], WARN, "warn", 1.5, dash="5 3")
d.arrow([(CX + HW, 428), (RX, 428)], BAD, "bad", 1.5, dash="5 3")

# Bottom happy arrow: /_empty box (right edge 464) -> Happy End Oval (left edge 560), len=96px
d.arrow([(464, 620), (RX, 620)], OK, "ok", 1.6)

# 3. Shapes
# Start oval (y=100..140)
oval(128, 100, 368, 40, "시작: 자체 301·400·414·494·497·505", c=INFO, sw=1.2)

# Decision 1 (cy=212, y=176..248)
diamond(CX, 212, HW, HH, 'return 301 "" 사용?', "URL 인자 해석", c=ACC)
oval(RX, 184, RW, 56, "실패 1: 301 · 162B 잔존", "error_page 301 미적용 · 빈 Location", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# Decision 2 (cy=320, y=284..356)
diamond(CX, 320, HW, HH, "server {} 중복 선언?", "error_page 상속", c=ACC)
oval(RX, 292, RW, 56, "실패 2: 상위 상속 통째 교체", "400 · 414 · 494 150~226B 회귀", c=WARN, fill=f"{WARN}14", sw=1.2, title_c=WARN)

# Decision 3 (cy=428, y=392..464) — FOCAL 1 (ACC)
diamond(CX, 428, HW, HH, "대상 @named 인가?", "early 오류 uri.len=0", c=ACC, fill=f"{ACC}14", sw=1.6)
oval(RX, 400, RW, 56, "실패 3: early 400·414·505 → 500", "named 거부 · nginx HTML 노출", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# Step 1: http {} error_page (y=500..556, h=56, rx=6)
d.box(140, 500, 344, 56, PAPER2, OK, 1.2)
d.t(312, 522, "http {} 통합 error_page", 12, INK, KR, "middle", 600)
d.t(312, 543, "301·4xx·5xx · 494~497 =400 → /_empty", 12, OK, MONO, "middle", 600)

# Step 2: server {} location = /_empty (y=592..648, h=56, rx=6)
d.tone(160, 592, 304, 56, OK, r=6, op="14", sw=1.3)
d.t(312, 614, "location = /_empty (internal)", 12, INK, MONO, "middle", 600)
d.t(312, 635, 'return 200 "" (빈 본문만 생성)', 12, OK, KR, "middle", 600)

# Happy end oval (y=592..648, h=56, rx=20)
oval(RX, 592, RW, 56, "정상: 원래 r->err_status + 0B", "301 Location 보존 · 494~497→400", c=OK, fill=f"{OK}14", sw=1.4, title_c=OK)

# 4. Connector labels (vertical labels right aligned clear of line; horizontal labels above line)
d.t(CX + 12, 162, "1 r->err_status 기록", 12, INFO, KR, "start", 600)
d.t(CX + 12, 270, "2 아니오 (PASS)", 12, OK, KR, "start", 600)
d.t(CX + 12, 378, "3 아니오 (PASS)", 12, OK, KR, "start", 600)
d.t(CX + 12, 486, "4 아니오 (PASS)", 12, OK, KR, "start", 600)
d.t(CX + 12, 578, "5 내부 리다이렉트", 12, OK, KR, "start", 600)

d.t(498, 200, "1b 예 (FAIL)", 12, BAD, KR, "middle", 600)
d.t(498, 308, "2b 예 (FAIL)", 12, WARN, KR, "middle", 600)
d.t(498, 416, "3b 예 (FAIL)", 12, BAD, KR, "middle", 600)
d.t(512, 608, "6 상태 복원", 12, OK, KR, "middle", 600)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("시작", INFO),
        ("핵심 분기", ACC),
        ("정상 0B", OK),
        ("상속 회귀", WARN),
        ("HTML·500 실패", BAD),
    ],
)

out_path = ASSETS / "01-11.error-page-flow.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
