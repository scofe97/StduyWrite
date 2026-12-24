# 04-02 §1·§2 공용 골격 — 슬롯마다 "도착 → 패브릭 통과 → 입력 큐 잔류" 를 한 칸에 담아 세 슬롯을 가로로 편다.
# 왼쪽에 입력 포트 셋(모두 같은 출력 1로 몰리는 최악 상황), 슬롯 칸마다 통과분(초록)과 잔류분(노랑/강조)을 패킷 단위로 세워
# 줄의 누적과 소멸이 눈에 보이게 한다. 두 장이 같은 stride·여백을 쓰도록 좌표를 여기 한 곳에 둔다.
from dd import D, ACC, MUTED, SOFT, INK, OK, WARN, BAD, INFO, PAPER, PAPER2, RULE, KR, MONO

W, H = 1000, 444

IN_X, IN_W, IN_H = 16, 128, 40      # 입력 포트 상자 셋
IN_Y0, IN_STRIDE = 148, 52

SX, SW, SGAP = 188, 204, 20         # 슬롯 칸 (끝 x = 188 + 2*224 + 204 = 840)
SY, SH = 128, 208
SLOTS = 3

OUT_X, OUT_W = 876, 112             # 출력 포트 (슬롯 3과 36px 간격, 끝 x = 988)
OUT_Y, OUT_H = 192, 72

PW, PH, PGAP = 24, 20, 5            # 패킷 한 개
BANNER_Y, BANNER_H = 352, 34
LEGEND_Y = H - 44


def slot_x(i):
    return SX + (SW + SGAP) * i


def frame(eyebrow, title, lead, desc, speed_label, out_sub="R_line", speed_color=MUTED, out_color=INFO):
    """입력 포트 셋 · 슬롯 칸 셋 · 출력 포트까지 그린 캔버스."""
    d = D(W, H, eyebrow, title, desc, lead)

    # 입력 포트
    d.t(IN_X, IN_Y0 - 24, "입력 포트", 13, SOFT, KR, "start", 600)
    for k in range(3):
        y = IN_Y0 + IN_STRIDE * k
        d.box(IN_X, y, IN_W, IN_H, PAPER2, RULE, 1.0, 6)
        d.t(IN_X + IN_W / 2, y + 25, f"입력 {k + 1}", 13, INK, KR, "middle", 600)
    d.t(IN_X + IN_W / 2, IN_Y0 + IN_STRIDE * 3 + 16, "모두 출력 1로", 13, SOFT, KR)
    d.t(IN_X + IN_W / 2, IN_Y0 + IN_STRIDE * 3 + 36, "슬롯당 1개 도착", 13, SOFT, KR)

    # 입력 → 첫 슬롯
    my = IN_Y0 + IN_STRIDE + IN_H / 2
    d.path(f"M {IN_X + IN_W + 4} {my} L {SX - 8} {my}", MUTED, 1.3, m="ar")

    # 패브릭 속도 표시 (우상단 슬롯 위)
    d.t(slot_x(2) + SW, SY - 32, speed_label, 13, speed_color, KR, "end", 600)

    # 슬롯 칸
    for i in range(SLOTS):
        x = slot_x(i)
        d.box(x, SY, SW, SH, PAPER2, RULE, 1.0, 6)
        d.t(x + SW / 2, SY - 12, f"슬롯 {i + 1}", 13, MUTED, KR, "middle", 600)
        if i:
            d.path(f"M {x - SGAP + 4} {SY + SH / 2} L {x - 6} {SY + SH / 2}", MUTED, 1.2, m="ar")

    # 출력 포트 (패브릭 통과 후 도착지 — 중립 INFO 테두리로 입력 잔류 색과 분리)
    d.box(OUT_X, OUT_Y, OUT_W, OUT_H, PAPER2, out_color, 1.2, 6)
    d.t(OUT_X + OUT_W / 2, OUT_Y + 30, "출력 1", 14, out_color, KR, "middle", 600)
    d.t(OUT_X + OUT_W / 2, OUT_Y + 52, out_sub, 13 if any("가" <= c <= "힣" for c in out_sub) else 12,
        SOFT, KR if any("가" <= c <= "힣" for c in out_sub) else MONO)
    return d


def _row(d, x, y, n, c, per=4, rows=2):
    """패킷 n 개를 가로로 편다. per 개마다 줄을 바꾼다(6개 = 4+2)."""
    shown = min(n, per * rows)
    for i in range(shown):
        r, c_i = divmod(i, per)
        d.tone(x + c_i * (PW + PGAP), y + r * (PH + 4), PW, PH, c, 3, "22", 1.1)
    if n > shown:
        r, c_i = divmod(shown, per)
        d.t(x + c_i * (PW + PGAP) + 4, y + r * (PH + 4) + 15,
            f"+{n - shown}", 12, c, MONO, "start", 600)


def slot(d, i, crossed, left, focal=False):
    """슬롯 i 의 장면 — 도착 3개 · 패브릭 통과 crossed 개 · 입력 큐 잔류 left 개."""
    x = slot_x(i) + 12
    inner = SW - 24

    d.t(x, SY + 26, "도착", 13, SOFT, KR, "start")
    _row(d, x + 46, SY + 12, 3, MUTED)

    d.t(x, SY + 72, "통과", 13, OK, KR, "start")
    _row(d, x + 46, SY + 58, crossed, OK)

    cq = ACC if focal else (OK if left == 0 else WARN)
    d.t(x, SY + 118, "잔류", 13, cq, KR, "start")
    if left == 0:
        d.t(x + 46, SY + 118, "없음", 13, OK, KR, "start", 600)
    else:
        _row(d, x + 46, SY + 102, left, cq)

    # 슬롯 끝 입력 큐 합계
    by = SY + SH - 42
    if focal:
        d.tone(x - 4, by, inner + 8, 34, ACC, 5, "14", 1.4)
    else:
        d.line(x - 4, by - 4, x + inner + 4, by - 4, RULE, 0.8)
    d.t(x + inner / 2, by + 22, f"슬롯 끝 입력 큐 {left}개", 13, cq, KR, "middle", 600)


def out_arrow(d, i, c=OK):
    """슬롯 i 의 통과분이 출력으로 나가는 화살표 — 슬롯 오른쪽에서 출력 왼쪽으로 수평."""
    y = OUT_Y + OUT_H / 2
    d.path(f"M {slot_x(i) + SW + 6} {y} L {OUT_X - 6} {y}", c, 1.4, m="ok")


def bottom_banner(d, text, c=ACC, focal=True):
    """슬롯 3칸 아래 요약 띠."""
    bx, bw = SX, slot_x(2) + SW - SX
    if focal:
        d.tone(bx, BANNER_Y, bw, BANNER_H, c, 6, "14", 1.4)
    else:
        d.box(bx, BANNER_Y, bw, BANNER_H, PAPER2, RULE, 1.0, 6)
    d.t(bx + bw / 2, BANNER_Y + 22, text, 13, c, KR, "middle", 600)
