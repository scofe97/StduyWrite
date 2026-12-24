# 타입 스펙: type-data-flow — 단계마다 누가 무엇을 처리하고 프레임이 어느 경계에서 재작성되는지 보인다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.1 Figure 6.1 과 여섯 링크 예시
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, INFO, WARN, OK, KR, MONO

W, H = 1000, 464
d = D(W, H, "SECTION 6.1 · SIX LINK-LAYER HOPS",
      "여섯 링크를 지나며 경계에서만 프레임이 바뀝니다",
      "무선 호스트에서 서버까지 데이터그램이 지나는 여섯 링크. 라우터와 WiFi AP 경계에서만 프레임 헤더가 새로 만들어지고 투명 L2 스위치는 그대로 전달한다.",
      lead="라우터·AP 경계에서 프레임 재작성 · 같은 이더넷 안 스위치는 그대로 전달")

NODES = [
    ("무선 호스트", "host", False),
    ("WiFi AP", "AP · 재작성", True),
    ("스위치", "L2 · 전달", False),
    ("라우터", "L3 · 재작성", True),
    ("라우터", "L3 · 재작성", True),
    ("스위치", "L2 · 전달", False),
    ("서버", "host", False),
]
LINKS = ["WiFi", "이더넷", "미지정", "미지정", "이더넷", "이더넷"]
LINK_C = [WARN, INFO, MUTED, MUTED, INFO, INFO]

BW, BH, STRIDE, X0, NY = 104, 52, 136, 32, 112
cx = [X0 + i * STRIDE + BW / 2 for i in range(7)]

for i, (name, kind, rewrite) in enumerate(NODES):
    x = X0 + i * STRIDE
    if rewrite:
        d.tone(x, NY, BW, BH, OK, 6, "12", 1.3)
    else:
        d.box(x, NY, BW, BH, PAPER2, RULE, 0.9)
    d.t(cx[i], NY + 22, name, 13, OK if rewrite else INK, KR, "middle", 600)
    is_kr = any("가" <= ch <= "힣" for ch in kind)
    d.t(cx[i], NY + 42, kind, 13 if is_kr else 11, OK if rewrite else MUTED, KR if is_kr else MONO)

for i in range(6):
    x1, x2 = cx[i] + BW / 2 + 4, cx[i + 1] - BW / 2 - 4
    dash = "4 3" if LINKS[i] == "미지정" else None
    d.arrow([(x1, NY + 26), (x2, NY + 26)], LINK_C[i], "ar", 1.5, dash=dash)
    mid = (cx[i] + cx[i + 1]) / 2
    d.line(mid, NY + 34, mid, NY + 64, RULE, 0.8, "3 4")
    d.t(mid, NY + 80, f"링크 {i + 1}", 13, MUTED, KR)
    d.t(mid, NY + 100, LINKS[i], 13, LINK_C[i], KR, "middle", 600)

d.line(32, 236, W - 32, 236, RULE, 0.8)
d.t(32, 266, "경계별 프레임 재작성과 불변 데이터그램", 14, INK, KR, "start", 600)

FY, FH = 288, 68
# Box 1: 링크 1 WiFi
d.tone(32, FY, 204, FH, WARN, 6, "10", 1.1)
d.t(44, FY + 22, "링크 1 · WiFi", 13, WARN, KR, "start", 600)
d.t(224, FY + 22, "802.11", 11, MUTED, MONO, "end")
d.tone(44, FY + 32, 180, 26, ACC, 4, "16", 1.2)
d.t(134, FY + 50, "같은 데이터그램", 13, ACC, KR, "middle", 600)

# Gap 1: AP 경계 재작성
d.arrow([(242, FY + 34), (302, FY + 34)], OK, "ok", 1.5)
d.t(272, FY + 88, "AP 재작성", 13, OK, KR, "middle", 600)

# Box 2: 링크 2 이더넷
d.tone(308, FY, 204, FH, INFO, 6, "10", 1.1)
d.t(320, FY + 22, "링크 2 · 이더넷", 13, INFO, KR, "start", 600)
d.t(500, FY + 22, "802.3", 11, MUTED, MONO, "end")
d.tone(320, FY + 32, 180, 26, ACC, 4, "16", 1.2)
d.t(410, FY + 50, "같은 데이터그램", 13, ACC, KR, "middle", 600)

# Gap 2: 링크 3·4 미지정 구간 (점선) + 라우터 경계 재작성
d.arrow([(518, FY + 34), (670, FY + 34)], MUTED, "ar", 1.5, dash="5 4")
d.t(594, FY + 20, "링크 3·4 미지정 구간", 13, MUTED, KR, "middle")
d.t(594, FY + 88, "라우터 경계 재작성", 13, OK, KR, "middle", 600)

# Box 3: 링크 5·6 이더넷 (L2 스위치 통과)
d.tone(676, FY, 288, FH, INFO, 6, "10", 1.1)
d.t(688, FY + 22, "링크 5·6 · 이더넷", 13, INFO, KR, "start", 600)
d.t(952, FY + 22, "802.3", 11, MUTED, MONO, "end")
d.tone(688, FY + 32, 264, 26, ACC, 4, "16", 1.2)
d.t(820, FY + 50, "같은 데이터그램", 13, ACC, KR, "middle", 600)
d.t(820, FY + 88, "L2 스위치: 헤더 그대로 전달", 13, INFO, KR, "middle", 600)

d.legend(416, [
    ("불변 데이터그램", ACC),
    ("경계 재작성 (AP·라우터)", OK),
    ("무선 링크", WARN),
    ("유선 이더넷", INFO),
])

out = pathlib.Path(__file__).resolve().parent.parent / "06-01.six-hops.svg"
d.save(out)
print("→", out)
