# 타입 스펙: type-architecture — 두 칸이 같은 망 조각(출발지 · 라우터 · 1500 링크 · 목적지)을 되풀이하고
#       칸마다 조각 하나가 닿는지만 바꾼다. 순서는 번호 배지(1~4 / 1~5)로 보인다.
#       축약: 조각 막대 폭은 데이터 바이트 수에 비례한다(0.05 px/B 를 4 의 배수로 반올림). 헤더 20 B 칸은 비례가 아니다.
# 출처: RFC 791 §2.3 · §3.1 · §3.2 (4,000 B 데이터그램, DF 0, MTU 1500, 식별자 0x4d2a)
# 2026-12-25 수정: 오프셋 ×8B 힌트 추가, 5 전부 버림 BAD 대비 보강, 화살표 선을 박스 경계에서 끊어 text-line 제거.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 1000, 648
d = D(W, H, "IPV4 · FRAGMENTATION · RFC 791 §2.3 · §3.1 · §3.2",
      "조각 셋이 다 와야 되붙고, 하나가 빠지면 전부 버립니다",
      "헤더 20 바이트와 데이터 3,980 바이트인 IPv4 데이터그램이 MTU 1500 링크 앞 라우터에서 조각 셋으로 갈린다. "
      "위 칸에서는 셋이 모두 닿아 오프셋 ×8 바이트 자리에 되붙고, 아래 칸에서는 조각 2가 사라져 타이머 만료 후 전부 버린다.",
      "위는 조각 셋이 모두 닿을 때(1~4), 아래는 조각 2가 사라질 때(1~5)입니다")

PANEL_Y0, PANEL_H, PANEL_STRIDE = 96, 228, 244
ROW_DY = (76, 124, 172)                    # 조각 세 줄의 중심 y 오프셋 (stride 48)
SRC_X, SRC_W = 36, 92                      # 출발지
RT_X, RT_W = 376, 96                       # 라우터
DST_X, DST_W = 740, 228                    # 목적지
HDR_W, BAR_H = 16, 20                      # 헤더 칸 · 막대 높이
FRAG_X = 486                               # 조각이 링크 위에 놓이는 자리
CHIP_CX = 648

# 조각: (데이터 폭 px, 데이터 B, 오프셋, MF, 목적지 줄 위 시작 바이트)
FRAGS = [(72, "1,480", 0, 1, "0"), (72, "1,480", 185, 1, "1,480"), (52, "1,020", 370, 0, "2,960")]
ORIG_W = sum(f[0] for f in FRAGS)          # 196


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.6 for ch in txt)


def badge(cx, cy, n, c):
    d.box(cx - 10, cy - 10, 20, 20, PAPER, c, 1.3, 4)
    d.t(cx, cy + 5, str(n), 12, c, MONO, "middle", 600)


def step(x, y, n, label, c=MUTED, label_c=None):
    badge(x, y, n, c)
    d.t(x + 16, y + 5, label, 13, label_c or c, KR, "start", 600)


def cross(x, y, c):
    d.line(x - 7, y - 7, x + 7, y + 7, c, 2.2)
    d.line(x - 7, y + 7, x + 7, y - 7, c, 2.2)


def datagram(x, cy, data_w, label, c=INFO, lost=False):
    top = cy - BAR_H / 2
    d.box(x, top, HDR_W + data_w, BAR_H, PAPER, "none", 0, 3)
    if lost:
        d.path(f"M {x} {top} L {x + HDR_W + data_w} {top} L {x + HDR_W + data_w} {top + BAR_H} "
               f"L {x} {top + BAR_H} L {x} {top}", c, 1.5, dash="4 3")
    else:
        d.tone(x, top, HDR_W, BAR_H, c, 2, "33", 1.1)
        d.tone(x + HDR_W, top, data_w, BAR_H, c, 2, "18", 1.1)
    d.t(x + HDR_W / 2, cy + 4, "H", 11, c, MONO, "middle", 600)
    d.t(x + HDR_W + data_w / 2, cy + 5, label, 12, c, MONO, "middle", 600)


def field_chip(cy, txt, c=INFO):
    w = text_w(txt, 13) + 14
    x0 = CHIP_CX - w / 2
    d.box(x0, cy - 11, w, 22, PAPER, c, 0.9, 4)
    d.t(CHIP_CX, cy + 5, txt, 13, c, KR, "middle")
    return x0, x0 + w


def panel(i, title, lost_row=None):
    y0 = PANEL_Y0 + i * PANEL_STRIDE
    if lost_row is None:
        d.box(24, y0, 952, PANEL_H, f"{INK}05", RULE, 1.0, 10)
    else:
        d.tone(24, y0, 952, PANEL_H, ACC, 10, "08", 1.4)
    d.t(40, y0 + 24, title, 13, INK, KR, "start", 600)
    rows = [y0 + dy for dy in ROW_DY]
    mid = rows[1]

    # 1 · 출발지 → 라우터 · 원본 데이터그램 (선을 막대 좌우로 끊어 글자 겹침 방지)
    orig_x = 148
    d.line(SRC_X + SRC_W, mid, orig_x - 2, mid, MUTED, 1.4)
    datagram(orig_x, mid, ORIG_W, "3,980")
    d.arrow([(orig_x + HDR_W + ORIG_W + 2, mid), (RT_X - 4, mid)], MUTED, "ar", 1.4)
    step(160, mid - 32, 1, "원본 4,000 B · DF 0")
    d.box(SRC_X, mid - 28, SRC_W, 56, PAPER2, RULE, 1.0, 6)
    d.t(SRC_X + SRC_W / 2, mid - 4, "출발지", 13, INK, KR, "middle", 600)
    d.t(SRC_X + SRC_W / 2, mid + 16, "호스트", 13, MUTED, KR)

    # 2 · 라우터가 쪼갬
    top, bot = rows[0] - 28, rows[2] + 28
    d.box(RT_X, top, RT_W, bot - top, PAPER2, MUTED, 1.2, 6)
    badge(RT_X + 26, top + 20, 2, MUTED)
    d.t(RT_X + 42, top + 25, "쪼갬", 13, MUTED, KR, "start", 600)
    d.t(RT_X + RT_W / 2, top + 64, "라우터", 13, INK, KR, "middle", 600)
    d.t(RT_X + RT_W / 2, top + 92, "다음 링크", 13, MUTED, KR)
    d.t(RT_X + RT_W / 2, top + 114, "MTU 1500", 12, INFO, MONO)

    # 3 · 조각마다 따로 전달 (선을 막대/칩 경계에서 끊음)
    for k, (fw, fb, off, mf, _) in enumerate(FRAGS):
        cy = rows[k]
        bar_end = FRAG_X + HDR_W + fw
        if k == lost_row:
            d.line(RT_X + RT_W, cy, FRAG_X - 2, cy, ACC, 1.4, "5 4")
            datagram(FRAG_X, cy, fw, fb, ACC, lost=True)
            d.path(f"M {bar_end + 2} {cy} L 696 {cy}", ACC, 1.4, dash="5 4")
            cross(708, cy, ACC)
        else:
            d.line(RT_X + RT_W, cy, FRAG_X - 2, cy, MUTED, 1.4)
            datagram(FRAG_X, cy, fw, fb, INFO, lost=False)
            c_left, c_right = field_chip(cy, f"오프셋 {off} · MF {mf}")
            d.line(bar_end + 2, cy, c_left - 2, cy, MUTED, 1.4)
            d.arrow([(c_right + 2, cy), (DST_X - 2, cy)], MUTED, "ar", 1.4)

    if lost_row is None:
        step(FRAG_X + 8, y0 + 44, 3, "조각마다 따로 전달")
    else:
        step(FRAG_X + 8, y0 + 44, 3, f"조각 {lost_row + 1} 사라짐", ACC)
    d.t(FRAG_X, y0 + 214, "식별자 0x4d2a · 오프셋 ×8B 단위", 13, MUTED, KR, "start")

    # 4 · 목적지에서만 되붙임
    d.box(DST_X, top, DST_W, y0 + 220 - top, PAPER2, RULE, 1.0, 6)
    d.t(DST_X + DST_W / 2, top + 22, "목적지", 13, INK, KR, "middle", 600)
    d.t(DST_X + DST_W / 2, top + 42, "재조립은 여기서만", 13, MUTED, KR)
    sx, sy = DST_X + 10, y0 + 108
    c_done = OK if lost_row is None else INFO
    d.tone(sx, sy, HDR_W, 24, c_done, 2, "33", 1.1)
    d.t(sx + HDR_W / 2, sy + 16, "H", 11, c_done, MONO, "middle", 600)
    for k, (fw, _, _, _, start) in enumerate(FRAGS):
        x = sx + HDR_W + sum(f[0] for f in FRAGS[:k])
        if k == lost_row:
            d.path(f"M {x} {sy} L {x + fw} {sy} L {x + fw} {sy + 24} L {x} {sy + 24} L {x} {sy}", ACC, 1.6, dash="4 3")
            d.t(x + fw / 2, sy + 17, "빈칸", 13, ACC, KR, "middle", 600)
        else:
            d.tone(x, sy, fw, 24, c_done, 2, "22", 1.1)
        d.t(x + 2, sy + 40, start, 11, SOFT, MONO, "start")
    if lost_row is None:
        step(DST_X + 20, y0 + 176, 4, "오프셋 ×8B 자리 붙임", MUTED)
        d.t(DST_X + 36, y0 + 206, "데이터 3,980 B 복원", 13, OK, KR, "start", 600)
    else:
        step(DST_X + 20, y0 + 172, 4, "빈칸 · 못 맞춤", ACC)
        # 5 전부 버림 — BAD 강조 박스로 색 대비 보강
        d.tone(DST_X + 8, y0 + 190, DST_W - 16, 26, BAD, 5, "28", 1.6)
        badge(DST_X + 24, y0 + 203, 5, BAD)
        d.t(DST_X + 40, y0 + 208, "타이머 끝 · 전부 버림", 13, INK, KR, "start", 600)


panel(0, "1. 조각 셋이 모두 닿을 때")
panel(1, "2. 조각 하나가 사라질 때", lost_row=1)

d.legend(596, [("데이터그램 · 조각", INFO), ("되붙은 데이터", OK), ("모은 조각 전부 버림", BAD), ("사라진 조각 (focal)", ACC)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.fragmentation.svg"
d.save(out)
print("→", out)
