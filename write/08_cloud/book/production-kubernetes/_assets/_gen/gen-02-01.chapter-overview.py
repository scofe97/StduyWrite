# 타입 스펙: type-process
# 02-01.chapter-overview — 2장 배포 모델 전체 지도
# 선언: 슬롯(번호·절 제목·결정할 것)이 카드마다 반복되는 단계 지도 → semantic-patterns "Stage framework with semantic slots".
# 칸 사이로 건너가는 데이터가 없고 화살표는 읽는 순서라 data-flow 가 아니라 process 다.
# 02-01 의 §1~§4 가 윗줄, 02-02 의 §1~§3 이 아랫줄이다. 절 제목은 두 문서의 현재 `##` 제목을 그대로 줄바꿈만 해서 쓴다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, INK, MUTED, SOFT, OK, INFO, KR, MONO

W = 1000
X0, GAP = 12, 28
CARD_W = (W - 48 - X0 - GAP * 3) / 4        # 214
CARD_H = 116
ROW1_Y, ROW2_Y = 108, 272
H = 456

d = D(W, H, "CHAPTER MAP · 02-01",
      "2장 배포 모델 전체 지도",
      "윗줄 §1~§4 는 이 편, 아랫줄 §1~§3 은 02-02 편이고 각 카드는 그 절에서 내릴 결정을 보인다.",
      lead="이 편은 무엇을 어디에 둘지, 다음 편은 그것을 어떻게 만들고 올릴지")

CARDS = [
    # (줄, 칸, 번호, 제목 줄들, 결정할 것, 색)
    (0, 0, "§1", ("매니지드와", "자체 구축"), "매니지드 대 직접 구축", INFO),
    (0, 1, "§2", ("배포 자동화 방식",), "기성 도구 대 맞춤 자동화", INFO),
    (0, 2, "§3", ("아키텍처와", "토폴로지 설계"), "etcd 배치 · 계층 · 연합", INFO),
    (0, 3, "§4", ("인프라 계층 설계와", "네트워크 분리"), "머신 유형 · LB 분리", INFO),
    (1, 0, "§1", ("인프라 자동화와", "머신 프로비저닝 전략"), "머신 이미지 · 노드 조인", MUTED),
    (1, 1, "§2", ("애드온과", "업그레이드"), "애드온 · 업그레이드 전략", MUTED),
    (1, 2, "§3", ("보강:", "API 주소 한 칸"), "kubeconfig server 한 칸", OK),
]


def pos(row, col):
    return X0 + (CARD_W + GAP) * col, (ROW1_Y if row == 0 else ROW2_Y)


for row, col, tag, title, sub, c in CARDS:
    x, y = pos(row, col)
    d.tone(x, y, CARD_W, CARD_H, c, 6, "10", 1.2)
    d.t(x + 16, y + 24, tag, 12, c, MONO, "start", 600)
    for k, line in enumerate(title):
        d.t(x + 16, y + 48 + k * 20, line, 14, INK, KR, "start", 600)
    d.t(x + 16, y + 100, sub, 13, MUTED, KR, "start")

# 같은 줄 화살표: 카드 사이 가로
for row, ncards in ((0, 4), (1, 3)):
    for col in range(ncards - 1):
        x, y = pos(row, col)
        d.path(f"M {x + CARD_W + 4} {y + CARD_H / 2} L {x + CARD_W + GAP - 4} {y + CARD_H / 2}", MUTED, 1.6, m="ar")

# §4 → 02-02 §1: 윗줄 끝에서 아랫줄 처음으로 ㄷ자
x4, y4 = pos(0, 3)
x5, y5 = pos(1, 0)
cx4, cx5 = x4 + CARD_W / 2, x5 + CARD_W / 2
mid = y4 + CARD_H + (y5 - y4 - CARD_H) / 2
d.path(f"M {cx4} {y4 + CARD_H + 2} L {cx4} {mid} L {cx5} {mid} L {cx5} {y5 - 4}", MUTED, 1.6, m="ar")

d.legend(416, [("02-01 (이 편)", INFO), ("02-02", MUTED), ("책 밖 보강(정본 링크)", OK)])
d.save(str(Path(__file__).resolve().parent.parent / "02-01.chapter-overview.svg"))
print("ok 02-01.chapter-overview")
