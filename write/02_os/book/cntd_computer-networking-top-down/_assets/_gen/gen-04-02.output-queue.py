# 04-02 §4 — 출력 포트의 줄. 패브릭이 회선의 N배로 빨라도 출력 링크가 하나뿐이라 슬롯마다 줄이 쌓인다.
# 세 슬롯을 가로로 펴서 "3 도착 · 1 나감 → 잔류 2·4·6개(4+2 래핑)" 가 §1·§2와 같은 규격으로 드러나게 했다.
# 타입 스펙: type-data-flow — semantic-patterns 의 "Fan-in queue / bottleneck".
#           출발지 여럿 · 보이는 큐 슬롯 · 병목 하나 · 넘치면 버림.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, BAD, WARN, PAPER2, RULE, KR, MONO

W, H = 1000, 480

IN_X, IN_W, IN_H = 16, 128, 40
IN_Y0, IN_STRIDE = 148, 52

TX, TW, TGAP = 188, 204, 20        # 슬롯 칸 (끝 x = 188 + 448 + 204 = 840)
TY, TH = 128, 212
SLOTS = 3

OUT_X, OUT_W = 876, 112            # 출력 링크 병목 (끝 x = 988)
OUT_Y, OUT_H = 192, 72

PW, PH, PGAP = 24, 20, 5


def slot_x(i):
    return TX + (TW + TGAP) * i


d = D(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §4",
      "패브릭이 빨라도 출력 포트의 줄은 쌓입니다",
      "패브릭이 회선 속도의 3배여도 출력 링크는 하나뿐이라 슬롯마다 하나만 내보낸다. "
      "셋이 도착하고 하나가 나가므로 슬롯마다 출력 큐가 2, 4, 6개로 쌓이고 메모리가 차면 버려야 한다.",
      "패브릭 속도와 무관합니다 — 외부 출력 링크 하나가 병목입니다")

# 입력 포트 셋 — 패브릭을 건너 같은 출력으로 몰린다
d.t(IN_X, IN_Y0 - 24, "패브릭 통과 입력", 13, SOFT, KR, "start", 600)
for k in range(3):
    y = IN_Y0 + IN_STRIDE * k
    d.box(IN_X, y, IN_W, IN_H, PAPER2, RULE, 1.0, 6)
    d.t(IN_X + IN_W / 2, y + 25, f"입력 {k + 1}", 13, INK, KR, "middle", 600)
d.t(IN_X + IN_W / 2, IN_Y0 + IN_STRIDE * 3 + 18, "모두 같은 출력으로", 13, SOFT, KR)

my = IN_Y0 + IN_STRIDE + IN_H / 2
d.path(f"M {IN_X + IN_W + 4} {my} L {TX - 8} {my}", MUTED, 1.3, m="ar")


def prow(x, y, n, c, per=4, rows=2):
    """§1·§2(_cc_04_02_slots)와 같은 4+2 2줄 래핑 규격."""
    shown = min(n, per * rows)
    for i in range(shown):
        r, c_i = divmod(i, per)
        d.tone(x + c_i * (PW + PGAP), y + r * (PH + 4), PW, PH, c, 3, "22", 1.1)
    if n > shown:
        r, c_i = divmod(shown, per)
        d.t(x + c_i * (PW + PGAP) + 4, y + r * (PH + 4) + 15,
            f"+{n - shown}", 12, c, MONO, "start", 600)


# 슬롯 칸 — 도착 3 · 나감 1 · 출력 큐 2·4·6 (4+2)
SCENE = [(3, 1, 2), (3, 1, 4), (3, 1, 6)]
for i, (arr, out, left) in enumerate(SCENE):
    x = slot_x(i)
    d.box(x, TY, TW, TH, PAPER2, RULE, 1.0, 6)
    d.t(x + TW / 2, TY - 12, f"슬롯 {i + 1}", 13, MUTED, KR, "middle", 600)
    if i:
        d.path(f"M {x - TGAP + 4} {TY + TH / 2} L {x - 6} {TY + TH / 2}", MUTED, 1.2, m="ar")

    ix = x + 12
    d.t(ix, TY + 26, "도착", 13, SOFT, KR, "start")
    prow(ix + 46, TY + 12, arr, MUTED)

    d.t(ix, TY + 72, "나감", 13, OK, KR, "start")
    prow(ix + 46, TY + 58, out, OK)

    d.t(ix, TY + 118, "잔류", 13, WARN, KR, "start")
    prow(ix + 46, TY + 102, left, WARN)

    by = TY + TH - 42
    d.line(ix - 4, by - 4, ix + TW - 20, by - 4, RULE, 0.8)
    d.t(x + TW / 2, by + 22, f"출력 큐 {left}개", 13, WARN, KR, "middle", 600)

# 출력 링크 — 유일한 focal(ACC) 병목
d.tone(OUT_X, OUT_Y, OUT_W, OUT_H, ACC, 6, "14", 1.5)
d.t(OUT_X + OUT_W / 2, OUT_Y + 30, "출력 링크", 14, ACC, KR, "middle", 600)
d.t(OUT_X + OUT_W / 2, OUT_Y + 52, "1개 / 슬롯", 13, ACC, KR)
d.path(f"M {slot_x(2) + TW + 6} {OUT_Y + OUT_H / 2} L {OUT_X - 6} {OUT_Y + OUT_H / 2}", OK, 1.4, m="ok")

# 넘치면 버림 — 슬롯 3 아래에서 오른쪽 폐기 상자로
DBX, DBY, DBW, DBH = 772, 368, 216, 42
d.path(f"M {slot_x(2) + TW / 2} {TY + TH + 4} L {slot_x(2) + TW / 2} {DBY + DBH / 2} L {DBX - 8} {DBY + DBH / 2}",
       BAD, 1.3, m="bad", dash="5 4")
d.tone(DBX, DBY, DBW, DBH, BAD, 6, "14", 1.2)
d.t(DBX + DBW / 2, DBY + 26, "버퍼 포화 시 패킷 폐기", 13, BAD, KR, "middle", 600)

d.legend(H - 44, [("출력 링크 병목", ACC), ("링크 전송", OK), ("출력 큐 잔류", WARN), ("포화 시 폐기", BAD)])
d.save("04-02.output-queue.svg")
