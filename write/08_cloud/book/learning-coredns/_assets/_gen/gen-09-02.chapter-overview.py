# 09-02 학습 목표 뒤 전체 지도 — 절 일곱을 읽는 순서로 잇는다.
# 타입 스펙: type-process — 절마다 같은 의미 슬롯(번호 · 이름 · 값)이 반복되고 화살표가 읽는 순서를 나른다.
#           축약: 주체(lane)가 없는 단계 지도라 한 열 카드 stride 로 놓고, 노트가 가르는 길(그룹)마다 머리말을 둔다.
#           2026-11-29 카드 격자 + 문장 캡션 + 바닥 문장 둘에서 한 열 + 명사구 값으로 다시 그렸다(문장은 한 줄 요약으로 올림).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W = 880
CW, CH, X0 = 840, 56, 20
GAP_IN, GAP_GROUP = 24, 44
FOCAL = 4
GROUPS = [
    ("뼈대 · 1~3절", [
        ("§1", "세 갈래", "백엔드 · 뮤테이터 · 설정자"),
        ("§2", "네 함수와 시점", "프로세스 · 블록 · 요청마다"),
        ("§3", "훅 여섯", "재시작에 겹치는 두 인스턴스"),
    ]),
    ("예제 플러그인 · 4~6절", [
        ("§4", "가짜 소켓", "nonwriter 로 응답 가로채기"),
        ("§5", "참·거짓 하나", "ClientWrite 의 거꾸로 읽히는 규약"),
        ("§6", "파싱 루프와 ErrOnce", "체인을 알려면 OnStartup"),
    ]),
    ("운영 · 7절", [
        ("§7", "운영에 붙이기", "지표 · 추적 · metadata"),
    ]),
]

# 카드 위치를 먼저 산출한다(y 는 위 내용의 높이에서 나온다).
pos, heads = [], []
y = 128
for gi, (gname, items) in enumerate(GROUPS):
    heads.append((y - 16, gname))
    for k, it in enumerate(items):
        pos.append(y)
        y += CH + (GAP_IN if k < len(items) - 1 else GAP_GROUP)
LEGEND_Y = pos[-1] + CH + 40
H = LEGEND_Y + 62
cards = [it for _, items in GROUPS for it in items]

d = D(W, H, "LEARNING COREDNS · 09-02",
      "네 함수를 구현하면 체인의 한 칸이 된다",
      "9장 후반부의 절 일곱입니다. 1~3절이 뼈대, 4~6절이 예제 플러그인, 7절이 운영에 붙이는 일입니다.",
      "주황이 참·거짓을 거꾸로 읽기 쉬운 자리입니다")

for i in range(len(cards) - 1):
    d.arrow([(X0 + 40, pos[i] + CH), (X0 + 40, pos[i + 1] - 2)], MUTED, "ar", 1.4)

for hy, gname in heads:
    d.t(X0 + 64, hy, gname, 12, SOFT, KR, "start", 600)

for i, (n, title, val) in enumerate(cards):
    y = pos[i]
    focal = (i == FOCAL)
    if focal:
        d.tone(X0, y, CW, CH, ACC, 8, "12", 1.4)
    else:
        d.box(X0, y, CW, CH, PAPER2, RULE, 1.0, 8)
    d.t(X0 + 18, y + 34, n, 12, ACC if focal else SOFT, MONO, "start", 600)
    d.t(X0 + 64, y + 34, title, 16, ACC if focal else INK, KR, "start", 600)
    d.t(X0 + 360, y + 34, val, 13, ACC if focal else MUTED, KR, "start")

d.legend(LEGEND_Y, [("규약이 뒤집힌 자리", ACC)])
d.save("09-02.chapter-overview.svg")
