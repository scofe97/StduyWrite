# 타입 스펙: type-dp-security-matrix — 행·열 두 축의 교차 격자로 뒤집힌 비트 자리를 특정한다.
#   축약: 역할×대상 권한 격자가 아니라 3행 5열 비트 격자다. 행·열 교차가 답을 낸다는 구조는 같다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.2.1 Figure 6.5
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, BAD, OK, KR, MONO

W, H = 940, 444
d = D(W, H, "SECTION 6.2.1 · TWO-DIMENSIONAL EVEN PARITY",
      "행과 열이 동시에 어긋나면 자리가 나옵니다",
      "짝수 패리티를 행과 열 양쪽에 걸면 한 비트가 뒤집혔을 때 어긋난 행과 열의 교차점이 그 비트의 자리가 된다.",
      lead="3행 5열 + 패리티 9비트(i+j+1) · 모서리는 패리티의 패리티")

CLEAN = [[1, 0, 1, 0, 1], [1, 1, 1, 1, 0], [0, 1, 1, 1, 0]]
ROWP = [1, 0, 1]
COLP = [0, 0, 1, 0, 1]
CORNER = 0
CW, PW, RH = 38, 66, 34
GY = 152


def panel(px, title, flip):
    d.t(px + 188, 114, title, 13, INK, KR, "middle", 600)
    for j in range(5):
        d.t(px + 68 + j * CW + CW / 2, GY - 10, str(j + 1), 11, MUTED, MONO)
    d.t(px + 260 + PW / 2, GY - 10, "행 패리티", 13, MUTED, KR)

    for i in range(3):
        y = GY + i * RH
        d.t(px + 58, y + 22, str(i + 1), 11, MUTED, MONO, "end")
        for j in range(5):
            v = CLEAN[i][j]
            hot = flip and i == 1 and j == 1
            if hot:
                v = 0
            x = px + 68 + j * CW
            bad = flip and (i == 1 or j == 1)
            d.box(x, y, CW, RH, PAPER2 if not bad else PAPER, f"{BAD}66" if bad else RULE, 1.1 if bad else 0.8, 3)
            if hot:
                d.tone(x + 3, y + 3, CW - 6, RH - 6, ACC, 3, "24", 1.5)
            d.t(x + CW / 2, y + 22, str(v), 13, ACC if hot else INK, MONO, "middle", 600 if hot else 400)
        x = px + 260
        bad = flip and i == 1
        d.box(x, y, PW, RH, PAPER, f"{BAD}66" if bad else RULE, 1.1 if bad else 0.8, 3)
        d.t(x + PW / 2, y + 22, str(ROWP[i]), 13, BAD if bad else MUTED, MONO, "middle", 600 if bad else 400)
        if bad:
            d.t(x + PW + 10, y + 22, "홀수!", 13, BAD, KR, "start", 600)

    y = GY + 3 * RH + 8
    d.t(px + 58, y + 22, "열 패리티", 13, MUTED, KR, "end")
    for j in range(5):
        x = px + 68 + j * CW
        bad = flip and j == 1
        d.box(x, y, CW, RH, PAPER, f"{BAD}66" if bad else RULE, 1.1 if bad else 0.8, 3)
        d.t(x + CW / 2, y + 22, str(COLP[j]), 13, BAD if bad else MUTED, MONO, "middle", 600 if bad else 400)
        if bad:
            d.t(x + CW / 2, y + RH + 20, "홀수!", 13, BAD, KR, "middle", 600)
    # 우측 하단 모서리 — 패리티의 패리티
    d.box(px + 260, y, PW, RH, PAPER, f"{OK}55" if not flip else RULE, 1.0, 3)
    d.t(px + 260 + PW / 2, y + 22, str(CORNER), 13, OK if not flip else MUTED, MONO, "middle", 600)
    d.t(px + 260 + PW / 2, y + RH + 20, "패리티의 패리티", 13, MUTED, KR, "middle")
    return y + RH


bot = panel(36, "오류 없음 — 모든 행·열 짝수", False)
panel(488, "(2,2) 비트 1 → 0 반전", True)

d.t(196, bot + 20, "모든 행·열 1 개수 짝수", 13, OK, KR, "middle", 600)

d.line(24, 348, W - 24, 348, RULE, 0.8)
d.t(24, 376, "1비트 정정 가능 · 2비트 검출만 가능 · 4비트 사각형 미검출", 13, MUTED, KR, "start")

d.legend(396, [
    ("정상 (짝수 유지)", OK),
    ("짝수 패리티 위반 (홀수)", BAD),
    ("교차점 (뒤집힌 비트)", ACC),
])

out = pathlib.Path(__file__).resolve().parent.parent / "06-01.two-dim-parity.svg"
d.save(out)
print("→", out)
