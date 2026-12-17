# 12-02 §2 — 서로가 서로를 기다린다
# 순환 의존이 주제라 사슬이 아니라 고리로 그려야 한다. 고리 옆에 푸는 수를 따로 두어
# '순서를 앞으로 당겼다'가 보이게 한다.
# 타입 스펙: type-dependency — 세 노드가 서로를 필요로 해 고리가 닫힌다 — 트리로 못 그리는 순환이다.
#           오른쪽 칸이 그 고리를 푸는 자리(focal)다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, BAD, MUTED, SOFT, PAPER2, KR, MONO
import ddx

W, H = 920, 488
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-02",
    "인증서를 고르려면 목적지를, 목적지를 읽으려면 인증서를",
    "한 IP 에 도메인이 여럿 얹히면서 생긴 문제다. 접속만 보고는 어느 인증서를 내밀지 알 수 없는데, "
    "그 답이 적힌 Host 헤더는 암호화된 본문 안에 있다.",
    "203.0.113.10 에 api · admin · shop 이 함께 얹혀 있다",
)

def node(cx, cy, title, sub, w, h, c=None, focal=False):
    x, y = cx - w // 2, cy - h // 2
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
        tc, sc = ACC, ACC
    else:
        d.box(x, y, w, h, PAPER2, c, 1.1, 6)
        tc, sc = c, MUTED
    d.t(cx, cy - 4, title, 14, tc, KR, "middle", 600)
    fam = MONO if all(ord(ch) < 128 for ch in sub) else KR
    d.t(cx, cy + 18, sub, 12, sc, fam, "middle")

# 왼쪽: 닫힌 순환 고리
ddx.band(d, 100, 412, "닫힌 고리", x=24, w=516)
CY = [
    ("인증서 선택", "목적지 필요", 282, 184),
    ("암호 해독", "인증서 필요", 424, 308),
    ("Host 읽기", "본문 암호화", 140, 308),
]
for t, s, cx, cy in CY:
    node(cx, cy, t, s, 184, 76, BAD)

# 박스 경계에서 출발·도착하는 직각 화살표 ('기다린다')
# A(190..374, 146..222) · B(332..516, 270..346) · C(48..232, 270..346)
d.path("M 224 222 L 224 244 L 140 244 L 140 264", BAD, 1.5, m="bad")   # A -> C
d.path("M 236 308 L 324 308", BAD, 1.5, m="bad")                       # C -> B
d.path("M 424 270 L 424 244 L 340 244 L 340 228", BAD, 1.5, m="bad")   # B -> A
d.t(282, 260, "화살표: 기다림", 12, SOFT, KR, "middle")
d.t(282, 388, "순환 의존으로 핸드셰이크 교착", 13, BAD, KR, "middle", 600)

# 오른쪽: 푸는 수 (focal)
ddx.band(d, 100, 412, "해법 — 암호화 전 평문 선전달", x=556, w=340)
d.t(726, 176, "핸드셰이크 첫 메시지 평문", 13, MUTED, KR, "middle")
node(726, 248, "SNI", "server_name: api.example.com", 296, 80, focal=True)
d.t(726, 324, "목적지 선전달 → 인증서 선택", 13, ACC, KR, "middle", 600)
d.t(726, 356, "봉투 안 첫 장의 수취인 도메인", 12, MUTED, KR, "middle")

d.legend(H - 52, [("닫힌 고리", BAD), ("고리를 푸는 자리 (focal)", ACC)])
d.save("12-02-sni-chicken-and-egg.svg")
print("ok")
