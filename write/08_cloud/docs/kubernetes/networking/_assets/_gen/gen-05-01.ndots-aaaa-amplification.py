#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — Pod의 getaddrinfo(AF_UNSPEC) 호출이 /etc/resolv.conf의 search 목록과 ndots:5를 읽고, 끝 점(.) 유무(2→2a 즉시 2건 종료 / 2b)와 점 수 >= ndots 판정(3, focal → 3a 절대 우선 후 실패 시 glibc search·musl 실패 / 3b search 순회)의 세 갈래로 나뉘며, 클러스터 접미사 일치 시 내부 축약 해석(5a 최대 6건), 미일치 시 호스트 search 후 외부 도메인 응답(6a 10~12건)과 미등록 .svc 상류 누수(6b)로 갈리는 의사결정 흐름을 보인다.
"""ndots:5·AAAA 병렬 이중 질의 증폭과 3갈래(끝 점 / 점>=ndots / 점<ndots) 분기 흐름 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 900
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "KUBERNETES DNS · NDOTS:5 & AAAA AMPLIFICATION",
    "ndots:5 와 A·AAAA 병렬 질의 증폭 분기 흐름",
    "Pod가 getaddrinfo(AF_UNSPEC)로 이름을 조회할 때 /etc/resolv.conf의 search와 ndots:5를 읽고(1), 끝 점(.)이 있으면 search 없이 즉시 절대 질의 2건으로 끝나며(2a), 끝 점이 없고 점 수가 ndots 이상이면 절대 질의를 먼저 시도하고 실패 시 glibc는 search로 폴백하고 musl은 search 없이 실패한다(3a). 점 수가 ndots 미만이면 클러스터 접미사 3단계를 A+AAAA 병렬 순회해 app-api.app.svc는 최대 6건(5a), 외부 api.example.com은 호스트 search까지 거쳐 10~12건(6a)으로 증폭되며 미등록 .svc는 절대 질의로 forward에 누수(6b)되는 흐름.",
    lead=None,
)
d.t(
    12,
    74,
    "끝 점(.)은 즉시 2건, 점 수>=ndots는 절대 우선(실패 시 glibc search·musl 실패), 미만은 search 순회로 최대 12건입니다",
    13,
    MUTED,
    KR,
    "start",
)


def has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


def draw_step(x, y, w, h, title, sub, col, op="14", sw=1.2, r=6):
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{PAPER}"/>')
    d.tone(x, y, w, h, col, r=r, op=op, sw=sw)
    fit(title, 13, w - 18)
    f_sub = KR if has_kr(sub) else MONO
    s_sub = 13 if f_sub == KR else 12
    fit(sub, s_sub, w - 18)
    d.t(cx, y + 22, title, 13, INK, KR, weight=600)
    d.t(cx, y + 44, sub, s_sub, MUTED, f_sub)


def draw_oval_end(x, y, w, h, title, sub, col):
    cx = x + w // 2
    r = h // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{PAPER}"/>')
    d.tone(x, y, w, h, col, r=r, op="16", sw=1.3)
    fit(title, 13, w - 28)
    f_sub = KR if has_kr(sub) else MONO
    s_sub = 13 if f_sub == KR else 12
    fit(sub, s_sub, w - 28)
    d.t(cx, y + 22, title, 13, col, KR, weight=600)
    d.t(cx, y + 42, sub, s_sub, MUTED, f_sub)


def draw_diamond(cx, cy, hw, hh, label, col, is_focal=False):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    fill = f"{ACC}1A" if is_focal else PAPER2
    sw = 1.6 if is_focal else 1.3
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>')
    fit(label, 13, int(hw * 1.45))
    d.t(cx, cy + 5, label, 13, col if is_focal else INK, KR, weight=600)


# Left main column (x=48..464, w=416, cx=256)
LX, LW = 48, 416
LCX = LX + LW // 2  # 256
# Right branch column (x=576..920, w=344, cx=748)
RX, RW = 576, 344
RCX = RX + RW // 2  # 748

# Diamond half-width=200 (right tip=456 -> arrow to RX-4=572 is 116px)
# Vertical arrow gap=36 (arrow length 32px -> 32*4=128 >= 116, zero short advice)
DHW, DHH = 200, 36
S_H = 56

# Start Oval (y=96..136)
SY, SH = 96, 40
d.box(LCX - 168, SY, 336, SH, PAPER2, RULE, sw=1.2, r=20)
d.t(LCX, SY + 25, "시작: Pod getaddrinfo (A + AAAA)", 13, INK, KR, weight=600)

# Step 1: Read resolv.conf (y=172..228)
S1Y = 172
draw_step(LX, S1Y, LW, S_H, "1. /etc/resolv.conf 읽기", "search 4~5개 · options ndots:5", INFO)

# Decision 2: Trailing dot check (cy=300, top=264, bot=336)
D2_CY = 300
draw_diamond(LCX, D2_CY, DHW, DHH, "2. 끝 점(.) 있음?", INFO)

# Exit 2a (Right of D2, terminal oval: y=272..328)
draw_oval_end(
    RX,
    D2_CY - 28,
    RW,
    S_H,
    "2a. 즉시 절대 질의 (총 2건)",
    "search 생략 · 즉시 종료",
    OK,
)

# Decision 3: ndots check (focal, cy=408, top=372, bot=444)
D3_CY = 408
draw_diamond(LCX, D3_CY, DHW, DHH, "3. 점 수 >= ndots?", ACC, is_focal=True)

# Branch 3a (Right of D3, conditional box: y=380..436)
draw_step(
    RX,
    D3_CY - 28,
    RW,
    S_H,
    "3a. 절대 질의 우선 (2건)",
    "실패 시 glibc search · musl 실패",
    WARN,
)

# Step 4: Cluster search loop (y=480..536)
S4Y = 480
draw_step(
    LX,
    S4Y,
    LW,
    S_H,
    "4. 클러스터 search 순회 (각 A+AAAA)",
    "app.svc.cluster.local 등 3단계",
    WARN,
)

# Decision 5: Cluster suffix match (cy=608, top=572, bot=644)
D5_CY = 608
draw_diamond(LCX, D5_CY, DHW, DHH, "5. 클러스터 접미사 일치?", WARN)

# Exit 5a (Right of D5, terminal oval: y=580..636)
draw_oval_end(
    RX,
    D5_CY - 28,
    RW,
    S_H,
    "5a. 내부 축약 일치 (최대 6건)",
    "app-api.app.svc.cluster.local.",
    OK,
)

# Step 6: Host search + absolute fallback (y=680..736)
S6Y = 680
draw_step(
    LX,
    S6Y,
    LW,
    S_H,
    "6. 호스트 search 후 절대 질의",
    "search 소진 뒤 원 이름 1회 추가",
    BAD,
)

# End Oval 6a (Below Step 6: y=772..828)
E6A_Y = 772
draw_oval_end(
    LX,
    E6A_Y,
    LW,
    S_H,
    "6a. 외부 도메인 응답 (10~12건)",
    "api.example.com (A+AAAA 증폭)",
    BAD,
)

# End Oval 6b (Right of Step 6: y=680..736)
draw_oval_end(
    RX,
    S6Y,
    RW,
    S_H,
    "6b. 미등록 .svc 상류 누수",
    "절대 질의 forward 유출",
    BAD,
)

# Vertical Arrows (x = LCX = 256, length = 32px each)
d.arrow([(LCX, SY + SH), (LCX, S1Y - 4)], INFO, "info", 1.4)
d.arrow([(LCX, S1Y + S_H), (LCX, D2_CY - DHH - 4)], INFO, "info", 1.4)

d.arrow([(LCX, D2_CY + DHH), (LCX, D3_CY - DHH - 4)], ACC, "acc", 1.6)
d.t(LCX + 12, D2_CY + DHH + 22, "2b 아니오", 13, ACC, KR, "start", 600)

d.arrow([(LCX, D3_CY + DHH), (LCX, S4Y - 4)], WARN, "warn", 1.4)
d.t(LCX + 12, D3_CY + DHH + 22, "3b 아니오", 13, WARN, KR, "start", 600)

d.arrow([(LCX, S4Y + S_H), (LCX, D5_CY - DHH - 4)], WARN, "warn", 1.4)

d.arrow([(LCX, D5_CY + DHH), (LCX, S6Y - 4)], BAD, "bad", 1.4)
d.t(LCX + 12, D5_CY + DHH + 22, "5b 아니오", 13, BAD, KR, "start", 600)

d.arrow([(LCX, S6Y + S_H), (LCX, E6A_Y - 4)], BAD, "bad", 1.4)
d.t(LCX + 12, S6Y + S_H + 22, "6a 외부", 13, BAD, KR, "start", 600)

# Horizontal Arrows
mid_d = (LCX + DHW + RX) // 2  # (456 + 576) // 2 = 516
d.arrow([(LCX + DHW, D2_CY), (RX - 4, D2_CY)], OK, "ok", 1.4)
d.t(mid_d, D2_CY - 12, "2a 예", 13, OK, KR, "middle", 600)

d.arrow([(LCX + DHW, D3_CY), (RX - 4, D3_CY)], WARN, "warn", 1.4)
d.t(mid_d, D3_CY - 12, "3a 예", 13, WARN, KR, "middle", 600)

d.arrow([(LCX + DHW, D5_CY), (RX - 4, D5_CY)], OK, "ok", 1.4)
d.t(mid_d, D5_CY - 12, "5a 예", 13, OK, KR, "middle", 600)

s6_mid_y = S6Y + S_H // 2  # 708
mid_s6 = (LX + LW + RX) // 2  # (464 + 576) // 2 = 520
d.arrow([(LX + LW, s6_mid_y), (RX - 4, s6_mid_y)], BAD, "bad", 1.4)
d.t(mid_s6, s6_mid_y - 12, "6b .svc", 13, BAD, KR, "middle", 600)

# Legend (y=852, H=900 -> bottom margin 900 - (852 + 22) = 26px >= 16px)
LEGEND_Y = 852
d.line(12, LEGEND_Y, W - 24, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 88
for lab, c in [
    ("ndots 판정 핵심", ACC),
    ("설정 · 끝 점 확인", INFO),
    ("검색 · 조건부 분기", WARN),
    ("증폭 · 누수", BAD),
    ("단축 · 일치", OK),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 36 + int(text_w(lab, 13))

out = ASSETS / "05-01.ndots-aaaa-amplification.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
