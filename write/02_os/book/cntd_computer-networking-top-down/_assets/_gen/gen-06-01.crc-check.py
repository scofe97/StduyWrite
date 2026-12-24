# 타입 스펙: type-flowchart — 판정을 물어 가며 좁히는 결정 흐름. 마름모가 수신 판정이고 사각이 단계·결과다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.2.3 Figure 6.6 · Figure 6.7 (D=101110, G=1001, r=3)
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D as Dg, PAPER2, INK, MUTED, RULE, ACC, INFO, OK, BAD, WARN, KR, MONO

DATA, GEN = "101110", "1001"
R = len(GEN) - 1


def mod2(dividend, gen):
    b = list(dividend); n = len(gen); q = []
    for i in range(len(b) - n + 1):
        if b[i] == "1":
            q.append("1")
            for j in range(n):
                b[i + j] = "0" if b[i + j] == gen[j] else "1"
        else:
            q.append("0")
    return "".join(q), "".join(b[-(n - 1):])


QUOT, REM = mod2(DATA + "0" * R, GEN)
SENT = DATA + REM
assert mod2(SENT, GEN)[1] == "0" * R, "보내는 비트는 G 로 나누어떨어져야 합니다"

W, H = 940, 640
d = Dg(W, H, "SECTION 6.2.3 · CYCLIC REDUNDANCY CHECK",
       "나머지가 0 이면 통과시킵니다",
       "송신이 modulo-2 나눗셈 나머지를 붙여 부호어를 보내고, 수신이 같은 생성기로 나누어 나머지가 0 인지 판정한다.",
       lead=f"D={DATA}, G={GEN}, r={R} · modulo-2(XOR) 나눗셈 절차")

FX, FW = 24, 324
CX = FX + FW / 2

# 시작 트리거
d.t(FX, 106, "시작: 송신 데이터 D 준비", 13, INFO, KR, "start", 600)

STEPS = [
    (118, "1", "D 와 생성기 G 합의", f"D = {DATA} · G = {GEN} · r = {R}"),
    (184, "2", "modulo-2 (XOR) 나눗셈", f"{DATA}{'0' * R} ÷ {GEN} → R = {REM}"),
    (250, "3", "부호어 D + R 전송", f"전송 {len(SENT)}비트 = {SENT}"),
]
for y, num, title, sub in STEPS:
    d.box(FX, y, FW, 52, PAPER2, RULE, 0.9)
    d.t(FX + 18, y + 22, num, 12, INFO, MONO, "start", 600)
    d.t(FX + 38, y + 22, title, 13, INK, KR, "start", 600)
    d.t(FX + 38, y + 42, sub, 11, MUTED, MONO, "start")

d.arrow([(CX, 170), (CX, 182)], MUTED, "ar", 1.3)
d.arrow([(CX, 236), (CX, 248)], MUTED, "ar", 1.3)

# 송신 / 링크 전송(오류 가능) / 수신 경계선 (세로 화살표와 겹치지 않게 좌우 분할)
BY = 328
d.line(FX, BY, CX - 14, BY, WARN, 1.2, "5 4")
d.line(CX + 14, BY, FX + FW, BY, WARN, 1.2, "5 4")
d.t(FX + FW, BY - 10, "링크 전송 (오류 가능)", 13, WARN, KR, "end", 600)
d.arrow([(CX, 302), (CX, 350)], WARN, "warn", 1.4)

# 단계 4: 수신 마름모 판정 (초점 1곳)
CYD, HWD, HHD = 402, 156, 50
d.o.append(
    f'<path d="M {CX - HWD} {CYD} L {CX} {CYD - HHD} L {CX + HWD} {CYD} L {CX} {CYD + HHD} Z" '
    f'fill="{ACC}14" stroke="{ACC}" stroke-width="1.5"/>'
)
d.t(CX, CYD - 6, f"4  수신 {len(SENT)}비트 ÷ G", 13, ACC, KR, "middle", 600)
d.t(CX, CYD + 16, "나머지가 0 인가?", 13, ACC, KR, "middle", 600)

# 분기 화살표 (좌/우 결과 상자 간격 28px 확보: 24..172 와 200..348)
d.path(f"M {CX} {CYD + HHD} L {CX} 474 L 98 474 L 98 494", OK, 1.4, m="ok")
d.path(f"M {CX} {CYD + HHD} L {CX} 474 L 274 474 L 274 494", BAD, 1.4, m="bad")
d.t(84, 466, "예", 13, OK, KR, "end", 600)
d.t(288, 466, "아니오", 13, BAD, KR, "start", 600)

d.tone(24, 496, 148, 60, OK, 6, "14", 1.2)
d.t(98, 520, "받아들임", 13, OK, KR, "middle", 600)
d.t(98, 542, "상위 계층 전달", 13, MUTED, KR)

d.tone(200, 496, 148, 60, BAD, 6, "14", 1.2)
d.t(274, 520, "오류 검출함", 13, BAD, KR, "middle", 600)
d.t(274, 542, "프레임 폐기", 13, MUTED, KR)

# 오른쪽 요약 카드 (불릿 없이 키-값 표로 축약)
PX, PW = 384, 532


def kv_card(y, h, title, title_c, border_c, rows):
    d.box(PX, y, PW, h, PAPER2, border_c, 1.2, 7)
    d.t(PX + 18, y + 26, title, 13, title_c, KR, "start", 600)
    d.line(PX + 18, y + 38, PX + PW - 18, y + 38, RULE, 0.8)
    for i, (k, v, vc, vfam) in enumerate(rows):
        yy = y + 64 + i * 26
        d.t(PX + 18, yy, k, 13, MUTED, KR, "start")
        d.t(PX + PW - 18, yy, v, 13 if vfam == KR else 12, vc, vfam, "end", 600)


kv_card(118, 184, "예시 값 (modulo-2 · XOR)", INFO, f"{INFO}55", [
    ("데이터 D (6비트)", DATA, INK, MONO),
    ("생성기 G (맨 앞 1)", GEN, INK, MONO),
    ("부가 비트 수 r", str(R), INK, MONO),
    ("나눗셈 몫", QUOT, INK, MONO),
    ("나머지 R (CRC)", REM, ACC, MONO),
])

kv_card(318, 106, "modulo-2 검산", INFO, f"{INFO}55", [
    (f"({QUOT} × {GEN}) XOR {REM}", DATA + "0" * R, INK, MONO),
    (f"수신 {SENT} ÷ {GEN} 나머지", "0" * R, OK, MONO),
])

kv_card(440, 134, "검출 보장과 한계", INK, RULE, [
    ("길이 r 이하 버스트", "100% 검출", OK, KR),
    ("길이 r+1 버스트", "1 - 0.5^(r-1)", INFO, MONO),
    ("오류 E 가 G 의 배수", "미검출 (나머지 0)", BAD, KR),
])

d.legend(592, [
    ("수신 판정", ACC),
    ("통과 · 보장", OK),
    ("오류 검출 · 한계", BAD),
    ("링크 전송 경계", WARN),
    ("단계 · 값", INFO),
])

out = pathlib.Path(__file__).resolve().parent.parent / "06-01.crc-check.svg"
d.save(out)
print("→", out, "| R =", REM, "| 몫 =", QUOT, "| 전송 =", SENT)
